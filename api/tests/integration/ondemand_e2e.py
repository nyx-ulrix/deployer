"""Manual end-to-end check of on-demand apps with real Docker, Caddy and Redis (not collected by pytest).

    ONDEMAND_IDLE_MINUTES=1 python tests/integration/ondemand_e2e.py   # from api/, on a Linux Docker host

It starts Redis, Caddy and six tiny app containers, routes them with the real code (`route_app`), runs
the API (the wake page) and the worker's on-demand loop, then checks through Caddy that: idle apps
stop, a visit shows "Starting..." and then the app, a 6th app gets "All demo slots are in use", and an
idle app frees its slot. It removes only the containers and network it created (`ode2e-*`).
"""

import base64
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

ROOT = "/tmp/od-e2e"
shutil.rmtree(ROOT, ignore_errors=True)
os.makedirs(f"{ROOT}/apps", exist_ok=True)
os.environ.update(
    DATABASE_URL_OVERRIDE=f"sqlite:///{ROOT}/od.db",
    REDIS_URL="redis://127.0.0.1:6390/0",
    JWT_SECRET="e2e-" + "x" * 40,
    MASTER_KEY=base64.b64encode(os.urandom(32)).decode(),
    CADDY_APPS_DIR=f"{ROOT}/apps",
    APP_NETWORK="ode2e_apps",
    MANAGED_MONGODB_ENABLED="false",
)
os.environ.setdefault("ONDEMAND_IDLE_MINUTES", "1")
sys.path.insert(0, os.getcwd())

T0 = time.monotonic()


def say(text: str) -> None:
    print(f"[{time.monotonic() - T0:6.1f}s] {text}", flush=True)


def sh(*args: str, check: bool = True) -> str:
    return subprocess.run(args, check=check, capture_output=True, text=True).stdout


def get(port: int) -> tuple[int, str]:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=10) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def running() -> list[str]:
    return sorted(sh("docker", "ps", "--filter", "label=deployer.app", "--format", "{{.Names}}").split())


CREATED = ["ode2e-redis", "ode2e-caddy", *(f"ode2e-app-{i}" for i in range(1, 7))]


def cleanup() -> None:
    """Removes exactly the containers and network this script creates, nothing else."""
    sh("docker", "rm", "-f", *CREATED, check=False)
    sh("docker", "network", "rm", "ode2e_apps", check=False)


cleanup()
sh("docker", "network", "create", "ode2e_apps")
sh("docker", "run", "-d", "--name", "ode2e-redis", "-p", "127.0.0.1:6390:6379", "redis:7-alpine")
with open(f"{ROOT}/Caddyfile", "w") as fh:
    fh.write("{\n\tadmin unix//run/caddy-admin.sock\n\tauto_https off\n}\nimport /etc/caddy/apps/*.caddy\n")
with open(f"{ROOT}/apps/_empty.caddy", "w") as fh:
    fh.write("# placeholder\n")

from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

from app.db import Base  # noqa: E402
from app.models import App, Deployment, Project, ProjectMember, User  # noqa: E402
from app.services import deployments, jobs, ondemand  # noqa: E402
from app.services.app_runner import DockerCli  # noqa: E402

engine = create_engine(os.environ["DATABASE_URL_OVERRIDE"])
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)
Session = sessionmaker(engine)
jobs.get_sessionmaker = lambda: Session  # the loop's factory

apps: list[tuple[str, int, str]] = []  # (app id, port, container)
with Session() as db:
    user = User(email="e2e@example.com", is_instance_owner=True, is_active=True)
    db.add(user)
    db.flush()
    project = Project(name="E2E", slug="e2e", owner_id=user.id)
    db.add(project)
    db.flush()
    db.add(ProjectMember(project_id=project.id, user_id=user.id, role="owner"))
    for i in range(1, 7):
        app = App(
            project_id=project.id,
            name=f"Demo {i}",
            slug=f"demo-{i}",
            repo_url="https://github.com/acme/demo",
            preset="node",
            port=8100 + i,
        )
        deployments.set_env(app, {"DEPLOYER_ON_DEMAND": "1"})
        deployments.rotate_webhook_secret(app)
        db.add(app)
        db.flush()
        dep = Deployment(app_id=app.id, status="live", trigger="manual", branch="main")
        dep.container_name = f"ode2e-app-{i}"
        db.add(dep)
        db.flush()
        app.live_deployment_id = dep.id
        apps.append((app.id, app.port, dep.container_name))
        sh(
            "docker", "run", "-d", "--name", dep.container_name, "--network", "ode2e_apps",
            "--restart", "unless-stopped",
            "--label", f"deployer.app={app.id}", "--label", f"deployer.deployment={dep.id}", "busybox",
            "sh", "-c", f"mkdir -p /www && echo demo-{i} > /www/index.html && httpd -f -p 3000 -h /www",
        )  # fmt: skip
    db.commit()

sh(
    "docker", "run", "-d", "--name", "ode2e-caddy", "--network", "ode2e_apps", "--add-host", "api:host-gateway",
    "--label", "com.docker.compose.service=caddy", "-p", "127.0.0.1:8101-8106:8101-8106",
    "-v", f"{ROOT}/Caddyfile:/etc/caddy/Caddyfile:ro", "-v", f"{ROOT}/apps:/etc/caddy/apps", "caddy:2-alpine",
)  # fmt: skip
time.sleep(3)
cli = DockerCli()
with Session() as db:
    for app in db.query(App).all():
        deployments.route_app(cli, db, app, db.get(Deployment, app.live_deployment_id))
say("routed 6 apps; Caddy file of demo 1:\n" + open(f"{ROOT}/apps/{apps[0][0]}.caddy").read())

api = subprocess.Popen(
    [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--log-level", "warning"]
)
ondemand.CHECK_S = 10
stop = threading.Event()
threading.Thread(target=ondemand.loop, args=(stop,), daemon=True).start()
ok = True


def check(cond: bool, text: str) -> None:
    global ok
    ok &= cond
    say(("PASS " if cond else "FAIL ") + text)


try:
    time.sleep(4)
    check(len(running()) == 6, f"all six apps run right after deploy: {running()}")
    say("waiting for the idle check (no visits)...")
    deadline = time.monotonic() + 240
    while running() and time.monotonic() < deadline:
        stats = sh("docker", "stats", "--no-stream", "--format", "{{.Name}}={{.NetIO}}")
        say("net counters: " + stats.replace("\n", "  "))
        time.sleep(15)
    check(running() == [], "idle apps were stopped")

    for _app_id, port, name in apps[:5]:
        status, body = get(port)
        check(status == 503 and "Starting Demo" in body, f"visit {name} while stopped -> starting page ({status})")
        for _ in range(30):
            status, body = get(port)
            if status == 200:
                break
            time.sleep(1)
        check(status == 200 and body.strip() == f"demo-{name[-1]}", f"refresh -> the app itself ({body.strip()!r})")
    check(len(running()) == 5, f"five apps running: {running()}")

    status, body = get(apps[5][1])
    check(status == 503 and "All demo slots are in use" in body, "6th app -> 'All demo slots are in use' page")
    time.sleep(3)
    check("ode2e-app-6" not in running(), "6th app was not started")

    say("keeping demos 1-4 busy, letting demo 5 go idle...")
    deadline = time.monotonic() + 240
    while "ode2e-app-5" in running() and time.monotonic() < deadline:
        for _, port, _ in apps[:4]:
            get(port)
        time.sleep(5)
    check("ode2e-app-5" not in running() and len(running()) == 4, f"demo 5 stopped when idle: {running()}")
    get(apps[5][1])
    for _ in range(30):
        status, body = get(apps[5][1])
        if status == 200:
            break
        time.sleep(1)
    check(status == 200 and body.strip() == "demo-6", "the freed slot lets demo 6 start")
    say("worker events in demo 6's runtime log: " + str(deployments.runtime_logs(App(id=apps[5][0]), 10)))
finally:
    stop.set()
    api.terminate()
    cleanup()
say("ALL PASSED" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
