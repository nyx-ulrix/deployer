"""On-demand apps (docs/DEPLOYMENTS.md "On-demand apps"): a server app's container runs only while
people use it, so a low-power PC can host many demos.

- Caddy sends a visit that can't reach the app's container (stopped, or still booting) to
  `/v1/ondemand/{app_id}` (`handle_errors` in the app's site file, `deployments.render_caddyfile`).
- That page queues a start (`QUEUE`) and answers "starting..." with a refresh, or "all demo slots are
  in use" when `ONDEMAND_MAX_RUNNING` on-demand apps already run.
- The worker's `loop` starts queued apps (checking the cap again), and every `CHECK_S` stops on-demand
  containers whose network counters haven't moved for `ONDEMAND_IDLE_MINUTES`.

On demand is opt-in per app: the variable `DEPLOYER_ON_DEMAND=1`. Every other app runs all the time and
never counts toward the cap (before 0.1.11 it was the default for every server app, which stopped apps
that had always run; the worker starts those again, `resume_always_on`). `DEPLOYER_ALWAYS_ON=1` still
wins. Static sites, co-hosted and cloud apps are never on demand.
"""

from __future__ import annotations

import html
import logging
import time
from datetime import UTC, datetime

from sqlalchemy import select

from app.config import get_settings
from app.models import App, Deployment
from app.redis_client import get_redis

log = logging.getLogger(__name__)

QUEUE = "ondemand:wake"  # list of app ids to start (API pushes, worker pops)
RUNNING = "ondemand:running"  # set of on-demand app ids whose container runs (worker keeps it)
WAKING_TTL_S = 30
CHECK_S = 60
TRUE = ("1", "true", "yes")


def enabled() -> bool:
    return get_settings().ondemand_enabled


def is_on_demand(app: App) -> bool:
    if not enabled() or app.target != "local" or app.preset == "static" or app.cohost:
        return False
    from app.services.deployments import env_of

    env = env_of(app)
    on = env.get("DEPLOYER_ON_DEMAND", "").strip().lower() in TRUE
    return on and env.get("DEPLOYER_ALWAYS_ON", "").strip().lower() not in TRUE


# ---------------------------------------------------------------------------------------------
# API side: the page a visitor sees while the app is stopped
# ---------------------------------------------------------------------------------------------


def request_start(app_id: str) -> str:
    """Queues a start unless the cap is reached. Returns "starting" or "full"."""
    r = get_redis()
    running = r.smembers(RUNNING)
    if app_id not in running and len(running) >= get_settings().ondemand_max_running:
        return "full"
    if r.set(f"ondemand:waking:{app_id}", "1", nx=True, ex=WAKING_TTL_S):
        r.rpush(QUEUE, app_id)
    return "starting"


def page(state: str, name: str) -> str:
    s = get_settings()
    name = html.escape(name)
    if state == "full":
        title = "All demo slots are in use"
        body = (
            f"<p>{name} runs on a small home server that keeps at most {s.ondemand_max_running} demos "
            "running at once, and they are all busy right now.</p><p>Please try again in a few minutes "
            "(this page retries by itself).</p>"
        )
        refresh = 60
    elif state == "starting":
        title = f"Starting {name}..."
        body = (
            "<p>This demo sleeps when nobody is using it. It is waking up now and this page will open it "
            "by itself, usually within half a minute.</p>"
        )
        refresh = 3
    else:
        title = "This demo is not available"
        body = "<p>It is not deployed right now.</p>"
        refresh = 0
    link = ""
    if s.ondemand_portfolio_url:
        url = html.escape(s.ondemand_portfolio_url, quote=True)
        link = f'<p><a href="{url}">See the other projects</a></p>'
    meta = f'<meta http-equiv="refresh" content="{refresh}">' if refresh else ""
    spinner = '<div class="s" aria-hidden="true"></div>' if state == "starting" else ""
    return (
        "<!doctype html><html lang=en><head><meta charset=utf-8>"
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"{meta}<title>{title}</title><style>"
        # The dashboard's own tokens (dashboard/src/index.css): same colours, font, card and focus ring.
        ":root{--bg:#f6f7f9;--surface:#fff;--border:#e3e6eb;--fg:#111827;--muted:#5b6474;--accent:#4f46e5;"
        "color-scheme:light dark}@media (prefers-color-scheme:dark){:root{--bg:#0b1020;--surface:#121829;"
        "--border:#252f45;--fg:#e6e9f0;--muted:#95a0b4;--accent:#818cf8}}"
        'body{font:14px/1.5 Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;'
        "-webkit-font-smoothing:antialiased;background:var(--bg);color:var(--fg);display:grid;"
        "place-items:center;min-height:100vh;margin:0;padding:1rem;box-sizing:border-box}"
        "main{max-width:28rem;background:var(--surface);border:1px solid var(--border);border-radius:.75rem;"
        "padding:1.5rem;box-shadow:0 1px 2px rgb(0 0 0/.05)}"
        "h1{font-size:1.125rem;font-weight:600;margin:.75rem 0 .5rem}"
        "p{color:var(--muted);margin:.5rem 0}a{color:var(--accent);font-weight:500}"
        "a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}"
        ".s{width:20px;height:20px;border:2px solid var(--border);border-top-color:var(--accent);"
        "border-radius:50%;animation:r 1s linear infinite}"
        "@keyframes r{to{transform:rotate(1turn)}}@media (prefers-reduced-motion:reduce){.s{animation:none}}"
        f"</style></head><body><main role=status>{spinner}<h1>{title}</h1>{body}{link}</main></body></html>"
    )


# ---------------------------------------------------------------------------------------------
# worker side
# ---------------------------------------------------------------------------------------------


def _event(app_id: str, text: str) -> None:
    """Logs a start/stop and adds it to the app's runtime log in the dashboard."""
    from app.services.deployments import LOGS_KEEP, logs_key

    log.info("on-demand %s: %s", app_id, text)
    stamp = datetime.now(UTC).isoformat(timespec="seconds")
    r = get_redis()
    r.rpush(logs_key(app_id), f"[deployer {stamp}] {text}")
    r.ltrim(logs_key(app_id), -LOGS_KEEP, -1)


def _live_containers(db) -> dict[str, str]:
    """{container name: app id} of the live deployment of every on-demand app."""
    out = {}
    for app in db.scalars(select(App).where(App.live_deployment_id.is_not(None))):
        if not is_on_demand(app):
            continue
        dep = db.get(Deployment, app.live_deployment_id)
        if dep is not None and dep.status == "live" and dep.container_name:
            out[dep.container_name] = app.id
    return out


class Manager:
    """Single-threaded state of the worker's loop; `cli` is a `DockerCli` (a fake in tests)."""

    def __init__(self, cli, factory, clock=time.monotonic) -> None:
        self.cli = cli
        self.factory = factory
        self.clock = clock
        self.seen: dict[str, tuple[str, float]] = {}  # container -> (net counters, last change)

    def _running(self) -> dict[str, str]:
        with self.factory() as db:
            live = _live_containers(db)
        names = set(self.cli.running_containers()) & set(live)
        get_redis().delete(RUNNING)
        if names:
            get_redis().sadd(RUNNING, *(live[n] for n in names))
        return {n: live[n] for n in names}

    def wake(self, app_id: str) -> str:
        r = get_redis()
        r.delete(f"ondemand:waking:{app_id}")
        with self.factory() as db:
            live = _live_containers(db)
        name = next((n for n, a in live.items() if a == app_id), None)
        if name is None:
            return "unknown"
        running = self._running()
        if name in running:
            return "running"
        if len(running) >= get_settings().ondemand_max_running:
            _event(app_id, f"start refused: {len(running)} demos already running")
            return "full"
        try:
            self.cli.start_container(name)
        except Exception as exc:  # noqa: BLE001 - say so in the app's runtime log instead of waiting forever
            _event(app_id, f"start failed: {str(exc)[:200]}")
            raise
        self.seen[name] = ("", self.clock())
        r.sadd(RUNNING, app_id)
        _event(app_id, "started on visit")
        return "started"

    def stop_idle(self) -> list[str]:
        running = self._running()
        if not running:
            self.seen.clear()
            return []
        idle_s = get_settings().ondemand_idle_minutes * 60
        now = self.clock()
        counters = self.cli.net_io(list(running))
        stopped = []
        for name, app_id in running.items():
            io = counters.get(name, "")
            before = self.seen.get(name)
            if before is not None and before[0] == "":  # started by wake(): idle time counts from the start
                self.seen[name] = before = (io, before[1])
            if before is None or before[0] != io:
                self.seen[name] = (io, now)
            elif now - before[1] >= idle_s:
                self.cli.stop_container(name)
                self.seen.pop(name, None)
                get_redis().srem(RUNNING, app_id)
                _event(app_id, f"stopped after {get_settings().ondemand_idle_minutes} idle minutes")
                stopped.append(name)
        for gone in set(self.seen) - set(running):
            del self.seen[gone]
        return stopped


def refresh_routes(cli, factory) -> int:
    """Rewrites every live local app's Caddy file, so switching on-demand on or off (or an update from
    a version without it) takes effect without a redeploy."""
    from app.services.deployments import route_app

    n = 0
    with factory() as db:
        for app in db.scalars(select(App).where(App.live_deployment_id.is_not(None), App.target == "local")):
            dep = db.get(Deployment, app.live_deployment_id)
            if dep is not None and dep.status == "live":
                route_app(cli, db, app, dep)
                n += 1
    return n


def resume_always_on(cli, factory) -> list[str]:
    """Starts the stopped container of every live local server app that is not on demand: apps an older
    version stopped as idle, or apps whose on-demand variable was removed."""
    started = []
    with factory() as db:
        apps = db.scalars(
            select(App).where(App.live_deployment_id.is_not(None), App.target == "local", App.preset != "static")
        ).all()
        wanted = {}
        for app in apps:
            dep = db.get(Deployment, app.live_deployment_id)
            if not is_on_demand(app) and dep is not None and dep.status == "live" and dep.container_name:
                wanted[dep.container_name] = app.id
    if not wanted:
        return started
    running = set(cli.running_containers())
    for name, app_id in wanted.items():
        if name in running:
            continue
        try:
            cli.start_container(name)
        except Exception:  # noqa: BLE001 - one broken container must not block the others
            log.exception("could not start %s", name)
            continue
        _event(app_id, "started again: this app runs all the time (not on demand)")
        started.append(name)
    return started


def loop(stop) -> None:
    """Worker background task: starts queued apps at once, checks for idle ones every CHECK_S."""
    from app.services import jobs
    from app.services.app_runner import get_docker

    try:
        refresh_routes(get_docker(), jobs.get_sessionmaker())
    except Exception:  # noqa: BLE001
        log.exception("could not refresh app routes")
    try:
        resume_always_on(get_docker(), jobs.get_sessionmaker())
    except Exception:  # noqa: BLE001
        log.exception("could not start always-on apps")
    if not enabled():
        return
    mgr = Manager(get_docker(), jobs.get_sessionmaker())
    next_check = 0.0
    while not stop.is_set():
        try:
            item = get_redis().blpop([QUEUE], timeout=2)
            if item:
                mgr.wake(item[1])
            if time.monotonic() >= next_check:
                next_check = time.monotonic() + CHECK_S
                mgr.stop_idle()
        except Exception:  # noqa: BLE001
            log.exception("on-demand loop failed")
            stop.wait(5)
