"""Apps & deployments - push-to-deploy orchestration (docs/DEPLOYMENTS.md).

The API side (routers/apps.py) creates `apps` / `deployments` rows and enqueues jobs; the worker
runs them through `app_runner.DockerCli`:

- `app.deploy {deployment_id}`: clone -> build -> run -> health wait -> route (Caddy) -> stop the
  previous container -> prune images. One deploy at a time per app: a deployment created while
  another one is active stays `queued` without a job and is started by `enqueue_next` when the
  active one ends (the scheduler sweep covers worker crashes).
- `app.remove {app_id, slug}`: containers, images and the Caddy file of a deleted app.
- `app.route {app_id}`: rewrite the Caddy file (hostname added/removed) and reload.

Secrets: env vars are `encrypt_json`, the repo token and webhook secret `encrypt_secret`; none of
them is ever written to a deployment log (git/docker output is redacted before it is stored).
"""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
import re
import shutil
import tempfile
import time
import unicodedata
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import quote, urlsplit

import redis
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.crypto import decrypt_json, decrypt_secret, encrypt_json, encrypt_secret, random_token
from app.errors import ApiError, conflict, not_found
from app.models import ApiKey, App, CloudConnection, DataSource, Deployment, Domain, Job, User, utcnow
from app.redis_client import get_redis
from app.serializers import iso
from app.services import cloud, cloud_secrets, github, github_actions, github_app, jobs
from app.services.app_runner import DockerCli, DockerError, cancel_check, get_docker
from app.services.connections import (
    RDS_CA_URL,
    device_removed,
    load_config,
    parse_mongo_uri,
    rds_ca,
    redact,
    sql_app_uri,
)
from app.services.instance_settings import public_url
from app.services.remote_access import domain_out

log = logging.getLogger(__name__)

PRESET_PORTS = {"static": 80, "node": 3000, "python": 8000}
PORT_MIN, PORT_MAX = 8100, 8199
IMAGE_PREFIX = "deployer-app"
KEEP_IMAGES = 5
LOG_CAP = 1024 * 1024
LOG_FLUSH_S = 2.0  # live tail to Redis (what the dashboard polls while a build runs)
LOG_SAVE_S = 15.0  # the row: every UPDATE rewrites the whole log into the ROW binlog (A-062)
LIVE_LOG_TTL_S = 86400
HEALTH_TIMEOUT_S = 60
ACTIVE_STATUSES = ("queued", "building", "deploying")
FINAL_STATUSES = ("live", "failed", "cancelled", "superseded")
LOGS_KEEP = 500
LOGS_POLL_S = 10
WEBHOOK_LIMIT, WEBHOOK_WINDOW_S = 6, 60
PUSH_DEDUPE_MIN = 10
PLACEHOLDER_FILE = "_empty.caddy"
# Caddy files of apps a co-host device runs for its main Deployer (services/device_apps.py): this
# installation's own cleanup leaves them alone.
COHOST_FILE_PREFIX = "cohost-"

_SLUG_MAX = 40  # container name = deployer-app-<slug>-<8 chars> stays well under Docker's limits


# =============================================================================================
# helpers
# =============================================================================================


def app_slug(db: Session, project_id: str, name: str) -> str:
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii").lower()
    base = re.sub(r"[^a-z0-9]+", "-", text).strip("-")[:_SLUG_MAX].rstrip("-") or "app"
    taken = set(db.scalars(select(App.slug).where(App.project_id == project_id)))
    candidate, n = base, 2
    while candidate in taken:
        candidate, n = f"{base}-{n}", n + 1
    return candidate


def allocate_port(db: Session) -> int:
    used = set(db.scalars(select(App.port)))
    for port in range(PORT_MIN, PORT_MAX + 1):
        if port not in used:
            return port
    raise conflict("no_ports_left", f"All app ports ({PORT_MIN}-{PORT_MAX}) are in use")


def internal_port(app: App) -> int:
    return PRESET_PORTS.get(app.preset) or int(app.container_port or 0)


def image_tag(app_id: str, deployment_id: str) -> str:
    return f"{IMAGE_PREFIX}/{app_id}:{deployment_id}"


def live_log_key(deployment_id: str) -> str:
    return f"deploy-log:{deployment_id}"


def container_name(app: App, deployment_id: str) -> str:
    return f"deployer-app-{app.slug}-{deployment_id[:8]}"


def logs_key(app_id: str) -> str:
    return f"apps:logs:{app_id}"


# --- secrets -------------------------------------------------------------------------------------


def env_of(app: App) -> dict[str, str]:
    value = decrypt_json(app.env_encrypted) if app.env_encrypted else {}
    return {str(k): str(v) for k, v in (value or {}).items()}


def set_env(app: App, env: dict[str, str]) -> None:
    app.env_encrypted = encrypt_json(dict(env))


def repo_token(app: App) -> str | None:
    return decrypt_secret(app.repo_token_encrypted) if app.repo_token_encrypted else None


def clone_token(db: Session, app: App) -> str | None:
    """The token git clones with: the app's own token, else (GitHub URLs only) a one-hour token of the
    instance's GitHub App when it is installed on the repository (docs/DEPLOYMENTS.md "GitHub App"), else
    the GitHub connection of the user who created it ("Connect a Git repository")."""
    if app.repo_token_encrypted:
        return repo_token(app)
    if github.parse_repo(app.repo_url) is None:
        return None
    if github_app.configured(db) and github_app.usable_for(db, app):
        if token := github_app.repo_token(db, app.repo_url):
            return token
    if not app.github_connection_user_id:
        return None
    conn = github.get_connection(db, app.github_connection_user_id)
    if conn is None:
        user = db.get(User, app.github_connection_user_id)
        who = user.email if user else "the user who created this app"
        raise jobs.JobError(
            f"The GitHub connection of {who} was removed; reconnect GitHub or add a token in the app's settings"
        )
    token = github.token_of(conn)
    if github.token_rejected(token):  # revoked at GitHub: a public repository still clones without it
        github.note_rejected(db, conn.user_id)
        return None
    return token


def webhook_secret(app: App) -> str:
    return decrypt_secret(app.webhook_secret_encrypted)


def rotate_webhook_secret(app: App) -> str:
    secret = random_token(32)
    app.webhook_secret_encrypted = encrypt_secret(secret)
    return secret


def webhook_url(db: Session, app: App) -> str:
    return f"{public_url(db)}/v1/hooks/github/{app.id}"


def resync_webhooks(db: Session) -> list[str]:
    """Points every automatic GitHub webhook at the current public URL (call after it changes).
    Returns warnings; the caller commits (`github_hook_id` may change)."""
    # ponytail: inline, one or two GitHub calls per connected app; move to a job if installs grow many.
    apps = db.scalars(select(App).where(App.github_connection_user_id.is_not(None))).all()
    if not apps:
        return []
    if problem := github.unreachable_reason(public_url(db)):
        return [problem]  # the hooks keep their old URL until a public one is set
    return [
        f"{app.name}: {w}" for app in apps for w in github.sync_hook(db, app, webhook_url(db, app), webhook_secret(app))
    ]


def check_api_key(db: Session, project_id: str, api_key_id: str | None) -> None:
    if api_key_id is None:
        return
    key = db.get(ApiKey, api_key_id)
    if key is None or key.project_id != project_id or key.revoked_at is not None:
        raise ApiError(422, "validation_error", "API key not found in this project", {"field": "api_key_id"})
    if not key.secret_encrypted:
        raise ApiError(
            422, "validation_error", "This API key has no stored secret; create a new key", {"field": "api_key_id"}
        )


# --- serializers ---------------------------------------------------------------------------------


def local_url(db: Session, app: App) -> str:
    """The app's direct port on this PC. A LAN/local public host is kept (other devices on the network
    reach the port); a public (Cloudflare) host is not, since the tunnel doesn't carry 81xx ports."""
    url = public_url(db)
    host = (urlsplit(url).hostname or "localhost").lower()
    if host in ("127.0.0.1", "::1") or github.unreachable_reason(url) is None:
        host = "localhost"
    return f"http://{f'[{host}]' if ':' in host else host}:{app.port}"


def app_domains(db: Session, app_id: str) -> list[Domain]:
    return list(db.scalars(select(Domain).where(Domain.app_id == app_id).order_by(Domain.created_at)))


def deployment_out(dep: Deployment, *, with_log: bool = False) -> dict:
    out = {
        "id": dep.id,
        "app_id": dep.app_id,
        "status": dep.status,
        "trigger": dep.trigger,
        "commit_sha": dep.commit_sha,
        "commit_message": dep.commit_message,
        "branch": dep.branch,
        "image_tag": dep.image_tag,
        "created_at": iso(dep.created_at),
        "started_at": iso(dep.started_at),
        "finished_at": iso(dep.finished_at),
        "error": dep.error,
        "rollback_of": dep.rollback_of,
        "job_id": dep.job_id,
        "target_url": dep.target_url,
    }
    if with_log:
        out["log"] = dep.log or ""
        try:  # a running build's newer tail lives in Redis until the job ends
            out["log"] = get_redis().get(live_log_key(dep.id)) or out["log"]
        except redis.RedisError:
            pass
    return out


def cloud_out(db: Session, app: App) -> dict | None:
    """docs/CLOUD.md: where a cloud app serves and what Deployer created for it (no secrets)."""
    from app.services import cloud_deploy

    if app.target == "local":
        return None
    conn = db.get(CloudConnection, app.cloud_connection_id) if app.cloud_connection_id else None
    provider = conn.provider if conn else None
    return {
        "provider": provider,
        "connection_name": conn.name if conn else None,
        "url": cloud_deploy.cloud_url(app),
        "resources": cloud_deploy.resources(app.target, app.cloud_state),
        # docs/CLOUD.md "G1": variables in the account's secret store (App Runner / Cloud Run only)
        "secrets": cloud_secrets.out(app, provider) if app.target in cloud.DATABASE_TARGETS else None,
    }


def app_out(db: Session, app: App) -> dict:
    from app.services import cohost_apps

    domains = app_domains(db, app.id)
    live = db.get(Deployment, app.live_deployment_id) if app.live_deployment_id else None
    connected_by = db.get(User, app.github_connection_user_id) if app.github_connection_user_id else None
    cloud = cloud_out(db, app)
    urls = [cloud["url"]] if cloud and cloud["url"] else []
    return {
        "id": app.id,
        "project_id": app.project_id,
        "name": app.name,
        "slug": app.slug,
        "repo_url": app.repo_url,
        "branch": app.branch,
        "root_dir": app.root_dir,
        "preset": app.preset,
        "install_command": app.install_command,
        "build_command": app.build_command,
        "start_command": app.start_command,
        "output_dir": app.output_dir,
        "container_port": app.container_port,
        "env_keys": sorted(env_of(app)),
        "has_repo_token": app.repo_token_encrypted is not None,
        "api_key_id": app.api_key_id,
        "database_access": bool(app.database_access),
        # docs/CLOUD.md "C2-6": App Runner + database access: also the internet, through a NAT gateway.
        "internet_access": bool((app.cloud_state or {}).get("internet_access")),
        "cohost": bool(app.cohost),
        "cohost_share_repo_access": bool(app.cohost_share_repo_access),
        "replicas": cohost_apps.replicas_out(db, app.id),
        "github": (
            {"connected_by_email": connected_by.email, "hook_active": app.github_hook_id is not None}
            if connected_by
            else None
        ),
        "port": app.port,
        "local_url": local_url(db, app) if app.target == "local" else None,
        "urls": urls + [f"https://{d.hostname}" for d in domains if d.status == "active"],
        "target": app.target,
        "cloud_connection_id": app.cloud_connection_id,
        "cloud": cloud,
        "build": github_actions.out(app),  # docs/CLOUD.md "C3": where it builds
        "live_deployment": deployment_out(live) if live else None,
        "domains": [domain_out(d) for d in domains],
        "created_at": iso(app.created_at),
        "updated_at": iso(app.updated_at),
    }


# =============================================================================================
# deployment lifecycle (API side)
# =============================================================================================


def get_app(db: Session, project_id: str, app_id: str) -> App:
    app = db.get(App, app_id)
    if app is None or app.project_id != project_id:
        raise not_found("App")
    return app


def get_deployment(db: Session, app: App, deployment_id: str) -> Deployment:
    dep = db.get(Deployment, deployment_id)
    if dep is None or dep.app_id != app.id:
        raise not_found("Deployment")
    return dep


def _enqueue_job(db: Session, app: App, dep: Deployment) -> Job:
    job = jobs.enqueue(
        db,
        type="app.deploy",
        params={"deployment_id": dep.id, "key": app.id},
        project_id=app.project_id,
        created_by_id=dep.created_by_id,
    )
    dep.job_id = job.id
    return job


def start_deployment(
    db: Session,
    app: App,
    *,
    trigger: str,
    user_id: str | None,
    branch: str | None = None,
    commit_sha: str | None = None,
    commit_message: str | None = None,
    rollback_of: Deployment | None = None,
) -> tuple[Deployment, Job | None]:
    """Adds a deployment; gives it a job unless another deploy of this app is active (then it waits
    in `queued` and `enqueue_next` starts it). Caller commits and dispatches the returned job."""
    dep = Deployment(
        app_id=app.id,
        status="queued",
        trigger=trigger,
        branch=branch or app.branch,
        commit_sha=commit_sha,
        commit_message=(commit_message or None) and commit_message[:200],
        created_by_id=user_id,
        log="",
    )
    if rollback_of is not None:
        dep.rollback_of = rollback_of.id
        dep.image_tag = rollback_of.image_tag
        dep.commit_sha, dep.commit_message, dep.branch = (
            rollback_of.commit_sha,
            rollback_of.commit_message,
            rollback_of.branch,
        )
    db.add(dep)
    db.flush()
    job = None
    if jobs.active_job(db, "app.deploy", key=app.id) is None:
        job = _enqueue_job(db, app, dep)
    return dep, job


def enqueue_next(factory: jobs.SessionFactory, app_id: str, *, finishing_job_id: str | None = None) -> str | None:
    """Starts the oldest waiting deployment of an app when no deploy job is active (other than the
    one that is just finishing and calls this from its handler). Commits."""
    with factory() as db:
        app = db.get(App, app_id)
        active = jobs.active_job(db, "app.deploy", key=app_id)
        if app is None or (active is not None and active.id != finishing_job_id):
            return None
        dep = db.scalar(
            select(Deployment)
            .where(Deployment.app_id == app_id, Deployment.status == "queued", Deployment.job_id.is_(None))
            .order_by(Deployment.created_at)
        )
        if dep is None:
            return None
        job = _enqueue_job(db, app, dep)
        db.commit()
    jobs.dispatch(job.id)
    return job.id


def cancel_deployment(db: Session, dep: Deployment) -> Deployment:
    if dep.status == "queued":
        dep.status, dep.finished_at = "cancelled", utcnow()
        if dep.job_id and (job := db.get(Job, dep.job_id)) is not None and job.status in jobs.ACTIVE_STATUSES:
            jobs.request_cancel(db, job)
    elif dep.status in ("building", "deploying"):
        job = db.get(Job, dep.job_id) if dep.job_id else None
        if job is not None and job.status in jobs.ACTIVE_STATUSES:
            jobs.request_cancel(db, job)  # the handler closes the deployment when it stops
        if job is None or job.status in jobs.FINAL_STATUSES:  # no job left to close it (crash, reboot)
            dep.status, dep.finished_at = "cancelled", utcnow()
    else:
        raise conflict("not_cancellable", f"This deployment is {dep.status}")
    return dep


def republish(db: Session, app: App, *, user_id: str | None) -> tuple[Deployment, Job | None] | None:
    """docs/CLOUD.md "G1": an App Runner / Cloud Run app's environment changed, so the live version is published
    again from this PC with today's variables (trigger `env`; no build) - also for apps whose pushes build on
    GitHub Actions, where nothing else would carry the change. None: nothing live to republish."""
    live = db.get(Deployment, app.live_deployment_id) if app.live_deployment_id else None
    if app.target not in cloud.DATABASE_TARGETS or live is None or not live.image_tag:
        return None
    return start_deployment(db, app, trigger="env", user_id=user_id, rollback_of=live)


def rollback(db: Session, app: App, old: Deployment, *, user_id: str) -> tuple[Deployment, Job | None]:
    if not old.image_tag or old.status not in ("live", "superseded"):
        raise conflict(
            "not_rollbackable", "Only a previous successful deployment whose image is still kept can be re-deployed"
        )
    return start_deployment(db, app, trigger="rollback", user_id=user_id, rollback_of=old)


# --- GitHub webhook ------------------------------------------------------------------------------


def verify_signature(secret: str, body: bytes, header: str | None) -> bool:
    if not header or not header.startswith("sha256="):
        return False
    digest = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(header[len("sha256=") :].strip().lower(), digest)


def _claim_push(app_id: str, sha: str) -> bool:
    """False when this push was already taken by another delivery (atomic, across transactions)."""
    try:
        return bool(get_redis().set(f"push:{app_id}:{sha}", "1", nx=True, ex=PUSH_DEDUPE_MIN * 60))
    except Exception:  # noqa: BLE001 - without Redis the DB check still dedupes sequential deliveries
        return True


def handle_push(db: Session, app: App, payload: dict) -> tuple[Deployment | None, Job | None]:
    """A `push` event: (deployment, job) for the app's branch, (None, None) when ignored. A push
    while a deployment is still queued replaces its commit instead of adding another."""
    if payload.get("ref") != f"refs/heads/{app.branch}" or payload.get("deleted"):
        return None, None
    if github_actions.builds_on_github(app):  # docs/CLOUD.md "C3": the workflow builds and deploys it
        return None, None
    sha = str(payload.get("after") or "").lower()
    sha = sha if re.fullmatch(r"[0-9a-f]{40}", sha) else None  # it reaches `git fetch` argv: hex only
    if sha and not _claim_push(app.id, sha):  # both deliveries at once: the DB check below can't see the other
        return None, None
    if sha and db.scalar(  # the same push through the repo's webhook and the GitHub App's
        select(Deployment.id).where(
            Deployment.app_id == app.id,
            Deployment.commit_sha == sha,
            Deployment.status != "failed",
            Deployment.created_at >= utcnow() - timedelta(minutes=PUSH_DEDUPE_MIN),
        )
    ):
        return None, None
    head = payload.get("head_commit") or {}
    message = str(head.get("message") or "").splitlines()[0][:200] if head.get("message") else None
    waiting = db.scalar(
        select(Deployment)
        .where(Deployment.app_id == app.id, Deployment.status == "queued")
        .order_by(Deployment.created_at.desc())
    )
    if waiting is not None:
        waiting.commit_sha, waiting.commit_message, waiting.branch = sha, message, app.branch
        waiting.trigger = "webhook"
        return waiting, None
    return start_deployment(db, app, trigger="webhook", user_id=None, commit_sha=sha, commit_message=message)


def runtime_logs(app: App, tail: int) -> list[str]:
    try:
        return list(get_redis().lrange(logs_key(app.id), -max(1, tail), -1))
    except Exception:  # noqa: BLE001
        return []


# =============================================================================================
# Caddy
# =============================================================================================


def apps_dir() -> Path:
    return Path(get_settings().caddy_apps_dir)


def render_caddyfile(
    app_id: str, port: int, container: str, upstream_port: int, hostnames: list[str], *, on_demand: bool = False
) -> str:
    upstream = f"\treverse_proxy {container}:{upstream_port}"
    if on_demand:  # a stopped (or still booting) container: the API's "starting..." page (services/ondemand.py)
        upstream += (
            f"\n\thandle_errors 502 503 504 {{\n\t\trewrite * /v1/ondemand/{app_id}\n\t\treverse_proxy api:8000\n\t}}"
        )
    lines = [f"# apps/{app_id}.caddy - generated by Deployer, do not edit", f":{port} {{", upstream, "}"]
    for host in hostnames:
        lines += [f"http://{host}:8081 {{", upstream, "}"]
    return "\n".join(lines) + "\n"


def write_caddy_file(app_id: str, text: str | None) -> None:
    """Writes (atomically) or removes `<apps_dir>/<app_id>.caddy`."""
    directory = apps_dir()
    target = directory / f"{app_id}.caddy"
    if text is None:
        target.unlink(missing_ok=True)
        return
    directory.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".app-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(tmp, target)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def ensure_apps_dir() -> None:
    """Worker startup: the directory (and a harmless placeholder so `import apps/*.caddy` always has a
    match, whatever the Caddy version does with an empty glob)."""
    try:
        directory = apps_dir()
        directory.mkdir(parents=True, exist_ok=True)
        placeholder = directory / PLACEHOLDER_FILE
        if not placeholder.exists():
            placeholder.write_text("# Deployer writes one <app_id>.caddy per deployed app here.\n", encoding="utf-8")
    except OSError:
        log.warning("Could not prepare %s (app routing unavailable)", get_settings().caddy_apps_dir, exc_info=True)


def route_app(cli: DockerCli, db: Session, app: App, live: Deployment | None) -> None:
    """Points the app's Caddy file at `live` (or removes it) and reloads Caddy."""
    if live is not None and live.container_name:
        hostnames = [d.hostname for d in app_domains(db, app.id) if d.status == "active"]
        from app.services import ondemand

        text = render_caddyfile(
            app.id,
            app.port,
            live.container_name,
            internal_port(app),
            hostnames,
            on_demand=ondemand.is_on_demand(app),
        )
        write_caddy_file(app.id, text)
    else:
        write_caddy_file(app.id, None)
    cli.caddy_reload()


# =============================================================================================
# Dockerfile generation
# =============================================================================================

# A-058: `npm ci` refuses to run without a lockfile, so a beginner repo without one fell over on its first deploy.
_NPM_INSTALL = "if [ -f package-lock.json ]; then npm ci; else npm install; fi"


def _precompressed(ext: str, mime: str, encoding: str) -> str:
    """Unity WebGL / pre-compressed files (`x.wasm.br`): the inner type plus Content-Encoding."""
    return (
        f"location ~ \\.{ext}$ {{ types {{}} default_type {mime}; "
        f"add_header Content-Encoding {encoding}; add_header Vary Accept-Encoding; }} "
    )


_NGINX_CONF = (
    "server { listen 80; root /usr/share/nginx/html; index index.html; "
    + "".join(
        _precompressed(f"{inner}\\.{suffix}", mime, encoding)
        for suffix, encoding in (("br", "br"), ("gz", "gzip"))
        for inner, mime in (
            ("wasm", "application/wasm"),
            ("js", "application/javascript"),
            ("json", "application/json"),
            ("(data|mem|symbols|unityweb)", "application/octet-stream"),
        )
    )
    # A sub-app with its own index.html (e.g. /dashboard/) gets its own SPA fallback.
    + "location ~ ^/([^/]+)/ { try_files $uri $uri/ /$1/index.html /index.html; } "
    + "location / { try_files $uri $uri/ /index.html; } }"
)


# Variables a front-end bundler bakes into the public bundle: they are public by design, so the build gets
# them (docs/DEPLOYMENTS.md "Build-time variables"). Every other variable stays runtime-only.
PUBLIC_BUILD_PREFIXES = ("VITE_", "NEXT_PUBLIC_", "EXPO_PUBLIC_", "REACT_APP_", "PUBLIC_")


def build_env_lines(app: App) -> list[str]:
    lines = []
    for key, value in sorted(env_of(app).items()):
        if key.upper().startswith(PUBLIC_BUILD_PREFIXES) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
            lines.append(f"ENV {key}={json.dumps(str(value)).replace('$', chr(92) + '$')}")
    return lines


# A python app whose build runs npm (a Flask API + a Vite front end): Node from the official image.
_NODE_IN_PYTHON = [
    "COPY --from=node:22-slim /usr/local/bin/node /usr/local/bin/node",
    "COPY --from=node:22-slim /usr/local/lib/node_modules /usr/local/lib/node_modules",
    "RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm"
    " && ln -s ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx",
]


def generate_dockerfile(app: App) -> str | None:
    """The build recipe for the static/node/python presets; None for `dockerfile` (the repo's own)."""
    if app.preset == "dockerfile":
        return None
    lines: list[str] = []
    build_env = build_env_lines(app)
    if app.preset == "static":
        install = app.install_command or f"if [ -f package.json ]; then {_NPM_INSTALL}; fi"
        build = app.build_command or (
            "if [ -f package.json ] && node -e \"process.exit(require('./package.json').scripts?.build ? 0 : 1)\"; "
            "then npm run build; fi"
        )
        if app.output_dir:
            collect = f"mkdir -p /out && cp -r {json.dumps(app.output_dir.rstrip('/') or '.')}/. /out/"
        else:
            collect = (
                "mkdir -p /out && for d in dist build out public .; "
                'do if [ -d "$d" ]; then cp -r "$d/." /out/; break; fi; done; '
                'if [ "$d" = . ]; then echo "Warning: no dist/build/out/public folder, publishing the whole '
                'repository (dotfiles excluded)"; fi'
            )
        # A-057: never publish dotfiles (.git, .env, ...) - an output of "." is the whole checkout. Only
        # .well-known survives. Stripped here, not in nginx, so cloud uploads of /out are covered too.
        collect += " && find /out -mindepth 1 -name '.*' ! -name .well-known -prune -exec rm -rf {} +"
        lines += [
            "FROM node:22-alpine AS build",
            "WORKDIR /app",
            "COPY . .",
            *build_env,
            f"RUN {install}",
            f"RUN {build}",
            f"RUN {collect}",
            "FROM nginx:1.27-alpine",
            f"RUN printf '%s\\n' {_shell_quote(_NGINX_CONF)} > /etc/nginx/conf.d/default.conf",
            "COPY --from=build /out /usr/share/nginx/html",
            "EXPOSE 80",
        ]
    elif app.preset == "node":
        lines += ["FROM node:22-alpine", "WORKDIR /app", "COPY . .", *build_env]
        lines.append(f"RUN {app.install_command or _NPM_INSTALL}")
        if app.build_command:
            lines.append(f"RUN {app.build_command}")
        lines += ["ENV PORT=3000", "EXPOSE 3000", f"CMD {json.dumps(['sh', '-c', app.start_command or 'npm start'])}"]
    elif app.preset == "python":
        commands = f"{app.install_command or ''} {app.build_command or ''}"
        lines += ["FROM python:3.12-slim"]
        if re.search(r"\bnp[mx]\b", commands):
            lines += _NODE_IN_PYTHON
        lines += [
            "WORKDIR /app",
            "COPY . .",
            *build_env,
            f"RUN {app.install_command or 'pip install --no-cache-dir -r requirements.txt'}",
        ]
        if app.build_command:
            lines.append(f"RUN {app.build_command}")
        lines += ["ENV PORT=8000", "EXPOSE 8000", f"CMD {json.dumps(['sh', '-c', app.start_command or ''])}"]
    return "\n".join(lines) + "\n"


def _shell_quote(text: str) -> str:
    return "'" + text.replace("'", "'\\''") + "'"


# =============================================================================================
# deploy job
# =============================================================================================


class _DeployLog:
    """Deployment log kept in memory (tail of LOG_CAP bytes). New lines reach Redis every
    LOG_FLUSH_S (appended, so the AOF grows with the output, not with the whole log each time);
    the row is saved at step boundaries, every LOG_SAVE_S and when the job ends."""

    def __init__(self, factory: jobs.SessionFactory, deployment_id: str, secrets: list[str | None]):
        self.factory, self.deployment_id, self.secrets = factory, deployment_id, secrets
        self.lines: list[str] = []
        self.size = 0
        self.pending: list[str] = []  # lines not yet in Redis
        self.live_size = 0  # characters in the Redis copy; 0 = rewrite it in full
        self.last_flush = self.last_save = 0.0

    def _add(self, line: str) -> None:
        line = redact(line, self.secrets, limit=None)
        self.lines.append(line)
        self.pending.append(line)
        self.size += len(line) + 1
        while self.size > LOG_CAP and len(self.lines) > 1:
            self.size -= len(self.lines.pop(0)) + 1

    def write(self, line: str) -> None:
        self._add(line)
        now = time.monotonic()
        if now - self.last_save >= LOG_SAVE_S:
            self.flush()
        elif now - self.last_flush >= LOG_FLUSH_S:
            self.publish()

    def step(self, title: str) -> None:
        self._add(f"==> {title}")
        self.flush()

    def publish(self) -> None:
        self.last_flush = time.monotonic()
        if not self.pending:
            return
        key, text = live_log_key(self.deployment_id), "\n".join(self.pending)
        self.pending = []
        try:
            r = get_redis()
            if self.live_size and self.live_size + len(text) + 1 <= 2 * LOG_CAP:
                r.append(key, "\n" + text)
                self.live_size += len(text) + 1
            else:  # first write, or the copy outgrew the cap: replace it with the capped tail
                full = "\n".join(self.lines)
                r.set(key, full, ex=LIVE_LOG_TTL_S)
                self.live_size = len(full)
        except redis.RedisError:
            self.live_size = 0  # the row still gets every line; readers fall back to it
            log.warning("could not publish the live log of deployment %s", self.deployment_id)

    def flush(self) -> None:
        self.publish()
        self.last_save = time.monotonic()
        with self.factory() as db:
            dep = db.get(Deployment, self.deployment_id)
            if dep is not None:
                dep.log = "\n".join(self.lines)
                db.commit()

    def close(self) -> None:
        self.flush()
        try:
            get_redis().delete(live_log_key(self.deployment_id))
        except redis.RedisError:
            pass  # expires after LIVE_LOG_TTL_S


def _update(factory: jobs.SessionFactory, deployment_id: str, **values) -> None:
    with factory() as db:
        dep = db.get(Deployment, deployment_id)
        if dep is not None:
            for key, value in values.items():
                setattr(dep, key, value)
            db.commit()


_NO_BRANCH = re.compile(r"Remote branch (\S+) not found|Could not find remote branch (\S+) to clone")
_NO_ACCESS = re.compile(
    r"could not read Username|Authentication failed|Repository not found|repository '[^']*' not found"
    r"|Invalid username or password|Permission to \S+ denied",
    re.IGNORECASE,
)


def _failure_hint(output: str) -> str:
    """A-060: a plain-language next step for the commonest clone failures, appended to git's own lines."""
    if match := _NO_BRANCH.search(output):
        branch = match.group(1) or match.group(2)
        return (
            f"The branch '{branch}' does not exist in this repository. Check the branch in the app's settings "
            "(the default branch is usually 'main' or 'master')."
        )
    if _NO_ACCESS.search(output):
        return (
            "Git could not read this repository. Check the repository URL; if the repository is private, "
            "connect GitHub or add an access token in the app's settings."
        )
    return ""


def listen_hint(app: App, port: int) -> str:
    """A-060: why a container never accepts connections (the static preset's nginx is ours, no hint)."""
    if app.preset == "static":
        return ""
    return (
        f" Your app must listen on 0.0.0.0 (not localhost or 127.0.0.1) and on the port in the PORT "
        f"environment variable (currently {port}), e.g. app.listen(process.env.PORT, '0.0.0.0')."
    )


# BuildKit reports a step killed by the kernel's OOM killer as "exit code: 137"; `docker run` as "exit 137".
_OOM = re.compile(r"exit(?: code:?)? 137\b")
_OOM_HINT = (
    "Out of memory (exit code 137). On Windows, WSL2 gives Deployer only about half of this PC's RAM: "
    "stop other apps or projects, or add RAM (8 GB is recommended)."
)


def _docker_failure(exc: DockerError, secrets: list[str | None]) -> str:
    tail = "\n".join(exc.output.strip().splitlines()[-5:])
    # Only git's own failures: a build's output (a private npm/pip git dependency) can hold the same
    # words, and "check the app's repository" would send the user the wrong way.
    if str(exc).startswith("git "):
        hint = _failure_hint(exc.output)
    elif "No such image" in exc.output:  # A-139: `--pull never` on an image that was pruned
        hint = "The image was removed; redeploy instead."
    else:  # A-070: an OOM-killed build otherwise shows only "exit code: 137"
        hint = _OOM_HINT if _OOM.search(f"{exc}\n{exc.output}") else ""
    # The hint comes before git's/docker's own lines so the 2000-character cap never cuts it off.
    text = f"{exc}" + (f"\n{hint}" if hint else "") + (f"\n{tail}" if tail else "")
    return redact(text, secrets, limit=2000)


def _checkout(ctx: jobs.JobContext, cli: DockerCli, app: App, dep: Deployment, workdir: str, log_: _DeployLog) -> str:
    with ctx.session_factory() as db:
        token = clone_token(db, app)
    log_.secrets.append(token)
    checkout = os.path.join(workdir, "src")
    log_.step("Cloning")
    log_.write(f"git clone --depth 1 --branch {dep.branch} {app.repo_url}")
    cli.git_clone(app.repo_url, dep.branch, checkout, token=token, on_line=log_.write)
    sha, message = cli.git_head(checkout)
    if dep.commit_sha and sha != dep.commit_sha:
        log_.write(f"Checking out {dep.commit_sha}")
        cli.git_checkout(checkout, dep.commit_sha, token=token, on_line=log_.write)
        sha, message = cli.git_head(checkout)
    log_.write(f"HEAD is {sha} {message}")
    _update(ctx.session_factory, dep.id, commit_sha=sha[:40], commit_message=message[:200] or None)
    return checkout


def _mib(text: str) -> int | None:
    m = re.fullmatch(r"(\d{1,5})([mg])", text.strip().lower())
    return int(m.group(1)) * (1024 if m.group(2) == "g" else 1) if m else None


def app_memory(app: App) -> str | None:
    """The app's own memory limit (`DEPLOYER_MEMORY`, e.g. `768m`, at least 64m), capped at `app_mem_max`;
    None: the default `app_mem_limit`."""
    size = _mib(env_of(app).get("DEPLOYER_MEMORY", ""))
    if not size or size < 64:
        return None
    ceiling = _mib(get_settings().app_mem_max) or size
    return f"{min(size, ceiling)}m"


def _on_demand(app: App) -> bool:
    from app.services import ondemand  # it imports this module

    return ondemand.is_on_demand(app)


DISK_PATH = re.compile(r"^/[A-Za-z0-9._/-]{1,200}$")


def disk_volume(app: App) -> str:
    """The Docker volume an app's `DEPLOYER_DISK` mounts: named after the app, so an app can only ever get
    its own. The instance owner creates it (a fixed-size filesystem, docs/DEPLOYMENTS.md "App disks")."""
    return f"deployer-disk-{app.id}"


def app_disk(cli: DockerCli, app: App) -> tuple[str, str] | None:
    """(volume, path) for `DEPLOYER_DISK=<path>`; None without it. Fails the deploy when the path is not
    absolute or the owner has not created the volume yet (an app must never write its data to the
    container layer believing it is capped)."""
    path = env_of(app).get("DEPLOYER_DISK", "").strip()
    if not path:
        return None
    if not DISK_PATH.match(path) or ".." in path.split("/") or path in ("/", "/proc", "/sys", "/dev"):
        raise jobs.JobError(f"DEPLOYER_DISK must be an absolute folder such as /data, not {path!r}")
    name = disk_volume(app)
    if not cli.volume_exists(name):
        raise jobs.JobError(
            f"DEPLOYER_DISK is set but the volume {name} doesn't exist yet: the instance owner creates it "
            '(docs/DEPLOYMENTS.md, "App disks")'
        )
    return name, path


def build_image(
    cli: DockerCli,
    workdir: str,
    checkout: str,
    root_dir: str | None,
    generated: str | None,
    tag: str,
    on_line,
    dockerfile_path: str | None = None,
) -> None:
    """`docker build` of `root_dir` inside a checkout with a generated recipe (None: the repository's own
    Dockerfile). Shared by the deploy job and co-host devices (services/device_apps.py)."""
    # realpath: a symlink in the repository must not point the build context or the Dockerfile at
    # the worker's own filesystem.
    checkout = os.path.realpath(checkout)
    context = os.path.realpath(os.path.join(checkout, root_dir or "."))

    def inside(path: str) -> bool:
        return path == checkout or path.startswith(checkout + os.sep)

    if not inside(context):
        raise jobs.JobError("root_dir must stay inside the repository")
    if not os.path.isdir(context):
        raise jobs.JobError(f"root_dir '{root_dir}' does not exist in the repository")
    if generated is None:
        # `DEPLOYER_DOCKERFILE`: another Dockerfile in the repository (relative to its root).
        dockerfile = os.path.join(checkout, dockerfile_path) if dockerfile_path else os.path.join(context, "Dockerfile")
        if not os.path.isfile(dockerfile):
            raise jobs.JobError(f"No Dockerfile at '{dockerfile_path or root_dir}'")
        if not inside(os.path.realpath(dockerfile)):
            raise jobs.JobError("The Dockerfile must stay inside the repository")
    else:
        dockerfile = os.path.join(workdir, "Dockerfile.deployer")
        with open(dockerfile, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(generated)
        on_line("Generated Dockerfile:")
        for line in generated.rstrip().splitlines():
            on_line(f"    {line}")
    cli.build(context, dockerfile, tag, on_line=on_line)


def _build(
    ctx: jobs.JobContext, cli: DockerCli, app: App, dep: Deployment, workdir: str, checkout: str, log_: _DeployLog
) -> str:
    tag = image_tag(app.id, dep.id)
    log_.step("Building")
    dockerfile_path = env_of(app).get("DEPLOYER_DOCKERFILE", "").strip() or None
    build_image(cli, workdir, checkout, app.root_dir, generate_dockerfile(app), tag, log_.write, dockerfile_path)
    _update(ctx.session_factory, dep.id, image_tag=tag)
    return tag


def runtime_env(db: Session, app: App, *, api_key: bool = True) -> dict[str, str]:
    """The app's own variables + PORT, DEPLOYER_URL, DEPLOYER_PROJECT_ID (+ DEPLOYER_API_KEY)."""
    env = env_of(app)
    env["PORT"] = str(internal_port(app))
    env["DEPLOYER_URL"] = f"{public_url(db)}/v1"
    env["DEPLOYER_PROJECT_ID"] = app.project_id
    if api_key and app.api_key_id:
        key = db.get(ApiKey, app.api_key_id)
        if key is not None and key.secret_encrypted and key.revoked_at is None:
            env["DEPLOYER_API_KEY"] = decrypt_secret(key.secret_encrypted)
    return env


def env_prefix(source_name: str) -> str:
    return "DEPLOYER_DB_" + re.sub(r"[^A-Z0-9]", "_", source_name.upper()) + "_"


def database_env(db: Session, app: App) -> tuple[dict[str, str], list[str]]:
    """`DEPLOYER_DB_<NAME>_*` for the project's managed sources on this server (docs/DEPLOYMENTS.md
    "Database access"), plus log notes. Host/port are the in-network names the API itself uses."""
    env: dict[str, str] = {}
    notes: list[str] = []
    sources = db.scalars(
        select(DataSource)
        .where(
            DataSource.project_id == app.project_id,
            DataSource.mode == "managed",
            DataSource.deleted_at.is_(None),
        )
        .order_by(DataSource.name)
    )
    for ds in sources:
        if ds.device_id or device_removed(ds):
            notes.append(f"Data source '{ds.name}' is on a host device and is not reachable from apps")
            continue
        env.update(source_env(ds.name, ds.kind, ds.engine, load_config(ds), ds.database_name))
    return env, notes


def source_env(name: str, kind: str, engine: str, config: dict, database_name: str) -> dict[str, str]:
    """`DEPLOYER_DB_<NAME>_*` of one source from its connection config (also used on co-host devices
    with the device's own copy, services/device_apps.py)."""
    env: dict[str, str] = {}
    prefix = env_prefix(name)
    database = str(config.get("database") or database_name)
    if engine == "dynamodb":  # docs/CLOUD.md "C2-2": no credentials, App Runner's instance role is allowed
        tables = list(config.get("tables") or [])
        env[prefix + "TABLE"] = tables[0] if tables else ""
        env[prefix + "TABLES"] = ",".join(tables)
        env[prefix + "REGION"] = str(config.get("region") or "")
    elif engine == "firestore":  # docs/CLOUD.md "C2-3": Cloud Run signs in as its service account
        env[prefix + "PROJECT"] = str(config.get("project_id") or "")
    elif engine == "firebase_rtdb":  # "C2-4": the database URL; Cloud Run signs in as its service account
        env[prefix + "PROJECT"] = str(config.get("project_id") or "")
        env[prefix + "URL"] = str(config.get("url") or "")
    elif kind == "sql":
        env[prefix + "HOST"] = str(config.get("host") or "")
        env[prefix + "PORT"] = str(config.get("port") or 3306)
        env[prefix + "USER"] = str(config.get("username") or "")
        env[prefix + "PASSWORD"] = str(config.get("password") or "")
        env[prefix + "URL"] = sql_app_uri(engine, config)
        if rds_ca(config):  # docs/CLOUD.md "C2-1": where the app gets the CA to verify the RDS certificate
            env[prefix + "SSL_CA_URL"] = RDS_CA_URL
    else:
        parsed = parse_mongo_uri(config.get("uri", ""))
        user = quote(str(config.get("username") or parsed["username"] or ""), safe="")
        pw = quote(str(config.get("password") or ""), safe="")
        name_q = quote(database, safe="")
        env[prefix + "URL"] = (
            f"mongodb://{user}:{pw}@{parsed['host']}:{parsed['port']}/{name_q}"
            f"?authSource={name_q}&directConnection=true"
        )
    env[prefix + "DATABASE"] = database
    return env


def _prune_images(db: Session, cli: DockerCli, app: App, log_: _DeployLog) -> None:
    deps = list(
        db.scalars(
            select(Deployment)
            .where(Deployment.app_id == app.id, Deployment.image_tag.is_not(None))
            .order_by(Deployment.created_at.desc())
        )
    )
    # Only rollback targets hold a slot (A-059): the newest live/superseded ones, plus a queued
    # rollback that still needs its image. Failed and cancelled rows never do.
    kept = [d for d in deps if d.status in ("live", "superseded")][:KEEP_IMAGES]
    kept += [d for d in deps if d.status not in FINAL_STATUSES]
    keep = {d.image_tag for d in kept}
    for dep in deps:
        if dep in kept:
            continue
        if dep.image_tag not in keep:
            log_.write(f"Removing old image {dep.image_tag}")
            cli.remove_image(dep.image_tag)
        dep.image_tag = None


def _drop_build(factory: jobs.SessionFactory, cli: DockerCli, deployment_id: str, tag: str, log_: _DeployLog) -> None:
    """The image a failed or cancelled deployment built: nothing can roll back to it (A-059)."""
    log_.write(f"Removing image {tag}")
    try:
        cli.remove_image(tag)
    except DockerError:  # the tag stays on the row, so the next successful deploy's prune retries
        log.exception("could not remove image %s", tag)
        return
    with factory() as db:
        dep = db.get(Deployment, deployment_id)
        if dep is not None and dep.image_tag == tag:  # a cloud deploy may have stored its artifact already
            dep.image_tag = None
            db.commit()


@jobs.job_handler("app.deploy")
def _job_deploy(ctx: jobs.JobContext) -> dict:
    factory = ctx.session_factory
    deployment_id = str(ctx.params["deployment_id"])
    cli = get_docker()
    with factory() as db:
        dep = db.get(Deployment, deployment_id)
        app = db.get(App, dep.app_id) if dep is not None else None
        if dep is None or app is None:
            return {"skipped": "deployment missing"}
        if dep.status != "queued":
            return {"skipped": dep.status}
        dep.status, dep.started_at, dep.job_id = "building", utcnow(), ctx.job_id
        db.commit()
        secrets: list[str | None] = [repo_token(app), *env_of(app).values()]
    log_ = _DeployLog(factory, dep.id, secrets)
    workdir = tempfile.mkdtemp(prefix="deployer-build-", dir=get_settings().app_build_dir or None)
    new_container: str | None = None
    built: str | None = None  # the image this run builds, removed again if it never goes live
    routing = False
    cancel_token = cancel_check.set(ctx.cancelled)  # a cancel stops the running clone/build/push too
    try:
        try:
            if dep.trigger in ("rollback", "env") and dep.image_tag:
                tag = dep.image_tag
                what = "rollback of" if dep.trigger == "rollback" else "new environment for"
                log_.step(f"Reusing image {tag} ({what} {dep.rollback_of})")
            else:
                ctx.progress(0.05, "Cloning", force=True)
                checkout = _checkout(ctx, cli, app, dep, workdir, log_)
                ctx.check_cancelled()
                ctx.progress(0.2, "Building", force=True)
                built = image_tag(app.id, dep.id)
                tag = _build(ctx, cli, app, dep, workdir, checkout, log_)
            ctx.check_cancelled()
            if app.target != "local":  # docs/CLOUD.md: publish on the cloud target instead of running here
                from app.services import cloud_deploy

                cloud_deploy.go_live(ctx, cli, app, dep, tag, workdir, log_, secrets)
                log_.write("Done")
                return {"deployment_id": dep.id, "status": "live"}
            ctx.progress(0.7, "Starting", force=True)
            log_.step("Starting")
            name = container_name(app, dep.id)
            with factory() as db:
                db_env, notes = database_env(db, app) if app.database_access else ({}, [])
                env = {**db_env, **runtime_env(db, app)}  # the app's own variables win
                dep_row = db.get(Deployment, dep.id)
                dep_row.status, dep_row.container_name = "deploying", name
                db.commit()
            secrets.extend(v for k, v in db_env.items() if k.endswith(("_PASSWORD", "_URL")))
            for note in notes:
                log_.write(note)
            if db_env:
                log_.write("Database variables: " + ", ".join(sorted(db_env)))
            disk = app_disk(cli, app)
            if disk:
                log_.write(f"App disk: volume {disk[0]} at {disk[1]}")
            cli.remove_container(name)  # a stale container of the same name from an interrupted run
            cli.run_container(
                name,
                tag,
                labels={"deployer.app": app.id, "deployer.deployment": dep.id},
                env=env,
                memory=app_memory(app),
                volume=disk,
                clean_tmp=_on_demand(app),
            )
            new_container = name
            if app.database_access:
                cli.network_connect(get_settings().app_db_network, name)
                log_.write("Connected to the project's databases network")
            port = internal_port(app)
            log_.write(f"Waiting for {name}:{port} to accept connections")
            if not cli.wait_tcp(name, port, HEALTH_TIMEOUT_S):
                for line in cli.logs(name, since=None, tail=50):
                    log_.write(f"    {line}")
                raise jobs.JobError(
                    f"The container did not accept connections on port {port} within {HEALTH_TIMEOUT_S} s."
                    + listen_hint(app, port)
                )
            ctx.check_cancelled()
            ctx.progress(0.85, "Routing", force=True)
            log_.step("Routing")
            routing = True
            with factory() as db:
                app_row = db.get(App, app.id)
                dep_row = db.get(Deployment, dep.id)
                previous = db.get(Deployment, app_row.live_deployment_id) if app_row.live_deployment_id else None
                route_app(cli, db, app_row, dep_row)
                dep_row.status, dep_row.finished_at = "live", utcnow()
                app_row.live_deployment_id = dep_row.id
                if previous is not None and previous.id != dep_row.id:
                    previous.status = "superseded"
                old_container = previous.container_name if previous is not None else None
                db.commit()
            new_container = built = None  # live now: no longer ours to clean up on failure
            ctx.progress(0.95, "Cleaning up", force=True)
            log_.step("Cleaning up")
            if old_container and old_container != name:
                log_.write(f"Stopping {old_container}")
                cli.remove_container(old_container)
            with factory() as db:
                _prune_images(db, cli, db.get(App, app.id), log_)
                db.commit()
            log_.write("Done")
            try:
                from app.services import cohost_apps

                cohost_apps.replicate(factory, app.id)  # docs/COHOSTING.md: the co-host devices follow
            except Exception:  # noqa: BLE001 - the scheduler sweep retries
                log.exception("could not start the co-host copies of app %s", app.id)
        except DockerError as exc:
            ctx.check_cancelled()  # killed by the cancel watchdog: end as cancelled, not failed
            raise jobs.JobError(_docker_failure(exc, secrets)) from exc
    except jobs.JobCancelled:
        log_.write("Cancelled")
        cancel_check.set(None)  # the cleanup below must not be killed by the same cancel
        if new_container:
            cli.remove_container(new_container)
        _update(factory, dep.id, status="cancelled", finished_at=utcnow())
        if built:
            _drop_build(factory, cli, dep.id, built, log_)
        raise
    except Exception as exc:
        message = redact(jobs._error_text(exc), secrets, limit=2000)
        log_.write(f"ERROR: {message}")
        if new_container:
            cli.remove_container(new_container)
            if routing:  # the route may already point at the container just removed
                _reroute_live(factory, cli, app.id)
        _update(factory, dep.id, status="failed", error=message, finished_at=utcnow())
        if built:
            _drop_build(factory, cli, dep.id, built, log_)
        raise jobs.JobError(message) from exc
    finally:
        cancel_check.reset(cancel_token)
        log_.close()
        shutil.rmtree(workdir, ignore_errors=True)
        try:
            enqueue_next(factory, app.id, finishing_job_id=ctx.job_id)
        except Exception:  # noqa: BLE001 - the scheduler sweep retries
            log.exception("could not start the next deployment of app %s", app.id)
    return {"deployment_id": dep.id, "status": "live"}


def _reroute_live(factory: jobs.SessionFactory, cli: DockerCli, app_id: str) -> None:
    try:
        with factory() as db:
            app = db.get(App, app_id)
            live = db.get(Deployment, app.live_deployment_id) if app and app.live_deployment_id else None
            if app is not None:
                route_app(cli, db, app, live if live and live.status == "live" else None)
    except Exception:  # noqa: BLE001 - the failure itself is what gets reported
        log.exception("could not route app %s back to its live deployment", app_id)


@jobs.job_handler("app.route")
def _job_route(ctx: jobs.JobContext) -> dict:
    app_id = str(ctx.params["app_id"])
    with ctx.session_factory() as db:
        app = db.get(App, app_id)
        if app is None:
            return {"skipped": "app missing"}
        live = db.get(Deployment, app.live_deployment_id) if app.live_deployment_id else None
        route_app(get_docker(), db, app, live if live and live.status == "live" else None)
    return {"app_id": app_id}


@jobs.job_handler("app.remove")
def _job_remove(ctx: jobs.JobContext) -> dict:
    """Containers, images and the Caddy file of an app whose row is already gone."""
    app_id = str(ctx.params["app_id"])
    cli = get_docker()
    removed = 0
    for row in cli.list_containers():
        if row["app"] == app_id:
            cli.remove_container(row["name"])
            removed += 1
    for tag in cli.list_images(f"{IMAGE_PREFIX}/{app_id}"):
        cli.remove_image(f"{IMAGE_PREFIX}/{app_id}:{tag}")
    write_caddy_file(app_id, None)
    cli.caddy_reload()
    return {"containers": removed}


# =============================================================================================
# scheduler (worker leader)
# =============================================================================================


def scheduler_tick(factory: jobs.SessionFactory) -> None:
    _sweep_queued(factory)
    try:
        _remove_orphans(factory, get_docker())
    except DockerError as exc:
        log.warning("orphan cleanup skipped: %s", exc)


def _sweep_queued(factory: jobs.SessionFactory) -> None:
    """Queued deployments without a job get one; active ones whose job ended or vanished without
    closing them (worker crash, reboot: `jobs.recover_stale`) are closed, so the app is free again."""
    with factory() as db:
        active = list(db.scalars(select(Deployment).where(Deployment.status.in_(ACTIVE_STATUSES))))
        app_ids: set[str] = set()
        for dep in active:
            if dep.job_id is None and dep.status == "queued":
                app_ids.add(dep.app_id)
                continue
            job = db.get(Job, dep.job_id) if dep.job_id else None
            if job is None or job.status in jobs.FINAL_STATUSES:
                dep.status = "cancelled" if job is not None and job.status == "cancelled" else "failed"
                dep.error = (
                    dep.error
                    or (job.error if job is not None else None)
                    or "The deploy job stopped without finishing (worker restart?)"
                )
                dep.finished_at = utcnow()
                app_ids.add(dep.app_id)
        db.commit()
    for app_id in app_ids:
        enqueue_next(factory, app_id)


def _remove_orphans(factory: jobs.SessionFactory, cli: DockerCli) -> int:
    """Removes containers whose app or deployment is gone (or no longer live/deploying) and Caddy
    files of deleted apps."""
    containers = cli.list_containers()
    directory = apps_dir()
    files = (
        [
            p
            for p in directory.glob("*.caddy")
            if p.name != PLACEHOLDER_FILE and not p.name.startswith(COHOST_FILE_PREFIX)
        ]
        if directory.is_dir()
        else []
    )
    removed = 0
    with factory() as db:
        for row in containers:
            app = db.get(App, row["app"]) if row["app"] else None
            dep = db.get(Deployment, row["deployment"]) if row["deployment"] else None
            if app is None or dep is None or dep.app_id != app.id or dep.status not in ("deploying", "live"):
                log.info("removing orphan app container %s", row["name"])
                cli.remove_container(row["name"])
                removed += 1
        stale_files = [p for p in files if db.get(App, p.stem) is None]
    for path in stale_files:
        path.unlink(missing_ok=True)
    if stale_files:
        cli.caddy_reload()
    return removed + len(stale_files)


_last_poll: dict[str, str] = {}


def poll_logs(factory: jobs.SessionFactory, cli: DockerCli | None = None) -> int:
    """Copies new `docker logs` lines of every live container into Redis (`apps:logs:<app_id>`,
    last LOGS_KEEP lines). Returns the number of lines added."""
    cli = cli or get_docker()
    with factory() as db:
        live = [
            (app.id, dep.container_name)
            for app in db.scalars(select(App).where(App.live_deployment_id.is_not(None)))
            if (dep := db.get(Deployment, app.live_deployment_id)) is not None and dep.container_name
        ]
    r = get_redis()
    added = 0
    for gone in _last_poll.keys() - {name for _, name in live}:  # replaced/removed containers
        del _last_poll[gone]
    for app_id, name in live:
        since = _last_poll.get(name)
        now = datetime.now(UTC).isoformat(timespec="seconds")
        try:
            # ponytail: --since/--tail race can drop or repeat a line at the boundary; fine for a tail view
            lines = cli.logs(name, since=since, tail=LOGS_KEEP if since is None else 5000)
        except DockerError as exc:
            log.warning("docker logs %s failed: %s", name, exc)
            continue
        _last_poll[name] = now
        if lines:
            pipe = r.pipeline()
            pipe.rpush(logs_key(app_id), *lines)
            pipe.ltrim(logs_key(app_id), -LOGS_KEEP, -1)
            pipe.expire(logs_key(app_id), 7 * 86400)
            pipe.execute()
            added += len(lines)
    return added


# Where app containers ran before A-019, on networks the API listens on; the worker moves them to
# app_network (all apps) and app_db_network (apps with database access).
LEGACY_APP_NETWORK = "deployer_public"
LEGACY_APP_DB_NETWORK = "deployer_backend"
APP_CONTAINER_LABELS = ("deployer.app", "deployer.cohost_app")  # device_apps.LABEL_APP


def move_legacy_app_containers(cli: DockerCli) -> None:
    """Worker startup: app containers still on a network the API shares join the new one and leave
    the old one; Caddy and the databases (on both) keep being reachable by name."""
    s = get_settings()
    for old, new in ((LEGACY_APP_NETWORK, s.app_network), (LEGACY_APP_DB_NETWORK, s.app_db_network)):
        if new == old:  # an older compose file still names the old network
            continue
        try:
            for label in APP_CONTAINER_LABELS:
                for name in cli.move_network(label, old, new):
                    log.info("moved app container %s to %s", name, new)
        except DockerError as exc:
            log.warning("could not move app containers off %s: %s", old, exc)


def logs_loop(stop) -> None:
    """Worker background task: `poll_logs` every LOGS_POLL_S."""
    ensure_apps_dir()
    move_legacy_app_containers(get_docker())
    while not stop.wait(LOGS_POLL_S):
        try:
            poll_logs(jobs.get_sessionmaker())
        except Exception:  # noqa: BLE001
            log.exception("app log poll failed")
