"""On-demand apps: start on visit, idle stop, the running cap, routes and the wake page."""

import pytest

from app.config import get_settings
from app.models import Deployment
from app.services import deployments, jobs, ondemand, repo_detect
from tests.apps_support import make_app


@pytest.fixture
def project(make_user, make_project):
    return make_project(make_user())


class Clock:
    t = 1000.0

    def __call__(self):
        return self.t


def live_app(db, project, name, **kw):
    app = make_app(db, project, name, **kw)
    deployments.start_deployment(db, app, trigger="manual", user_id=None)
    db.commit()
    jobs.run_queued()
    db.refresh(app)
    return app, db.get(Deployment, app.live_deployment_id).container_name


def test_route_sends_stopped_app_to_wake_page(db, docker, project):
    app, name = live_app(db, project, "Api")
    text = (deployments.apps_dir() / f"{app.id}.caddy").read_text()
    assert f"rewrite * /v1/ondemand/{app.id}" in text and "handle_errors 502 503 504" in text
    site, _ = live_app(db, project, "Site", preset="static")
    assert "handle_errors" not in (deployments.apps_dir() / f"{site.id}.caddy").read_text()
    pinned, _ = live_app(db, project, "Bot", env={"DEPLOYER_ALWAYS_ON": "1"})
    assert "handle_errors" not in (deployments.apps_dir() / f"{pinned.id}.caddy").read_text()


def test_idle_stop_wake_and_cap(db, docker, project, monkeypatch):
    monkeypatch.setattr(get_settings(), "ondemand_max_running", 2)
    clock = Clock()
    mgr = ondemand.Manager(docker, jobs.get_sessionmaker(), clock=clock)
    a, na = live_app(db, project, "A")
    b, nb = live_app(db, project, "B")
    c, nc = live_app(db, project, "C")
    _site, ns = live_app(db, project, "Site", preset="static")
    # three server apps run right after deploy: the first check only records their counters
    assert mgr.stop_idle() == []
    docker.net[na] = "5kB / 1kB"  # A got traffic
    clock.t += 11 * 60
    assert sorted(mgr.stop_idle()) == sorted([nb, nc])  # idle ones stop, the static site never does
    assert docker.containers[ns].get("running", True)
    # the cap: A runs, B wakes, C is refused
    assert ondemand.request_start(b.id) == "starting"
    assert mgr.wake(b.id) == "started"
    assert ondemand.request_start(c.id) == "full"
    assert mgr.wake(c.id) == "full"
    assert not docker.containers[nc]["running"]
    assert mgr.wake(b.id) == "running"
    # B goes idle: a slot frees up and C can start
    clock.t += 11 * 60
    docker.net[na] = "9kB / 2kB"
    assert mgr.stop_idle() == [nb]
    assert ondemand.request_start(c.id) == "starting"
    assert mgr.wake(c.id) == "started"
    assert any("started on visit" in line for line in deployments.runtime_logs(c, 50))


def test_wake_endpoint(client, db, docker, project, monkeypatch):
    monkeypatch.setattr(get_settings(), "ondemand_portfolio_url", "https://example.com")
    app, _ = live_app(db, project, "Shop")
    r = client.get(f"/v1/ondemand/{app.id}")
    assert r.status_code == 503 and "Starting Shop" in r.text and 'http-equiv="refresh"' in r.text
    assert "https://example.com" in r.text
    assert client.post(f"/v1/ondemand/{app.id}").status_code == 503
    assert client.get("/v1/ondemand/nope").status_code == 502


def test_static_nginx_serves_unity_webgl():
    conf = deployments._NGINX_CONF
    assert "location ~ \\.wasm\\.br$ { types {} default_type application/wasm; add_header Content-Encoding br;" in conf
    assert "\\.js\\.gz$ { types {} default_type application/javascript; add_header Content-Encoding gzip;" in conf
    assert conf.index("wasm") < conf.index("location / {")


def test_manifest_overrides_detection():
    manifest = """{"apps": [
      {"name": "bingo", "type": "node", "build": "npm run build", "start": "node server.js",
       "port_env": "APP_PORT", "health": "/healthz", "byo_keys": ["OPENAI_API_KEY"],
       "env_needed": ["SUPABASE_URL", "OPENAI_API_KEY"]},
      {"name": "dashboard", "type": "webgl", "root": "dashboard/", "output": "Build"}]}"""
    tree = ["deploy/deployer.json", "package.json", ".env.example"]
    assert repo_detect.wanted_files(tree)[0] == "deploy/deployer.json"
    files = {"deploy/deployer.json": manifest, "package.json": "{}", ".env.example": "EXTRA=1\nOPENAI_API_KEY=\n"}
    d = repo_detect.detect(files, tree, name="social-bingo")
    assert (d["name"], d["preset"], d["start_command"], d["root_dir"]) == ("bingo", "node", "node server.js", ".")
    assert d["env_keys"] == ["SUPABASE_URL", "EXTRA"] and d["byo_keys"] == ["OPENAI_API_KEY"]
    assert any("APP_PORT" in w for w in d["warnings"]) and any("dashboard" in w for w in d["warnings"])
    webgl = repo_detect._from_manifest(repo_detect.manifest_apps(manifest)[1], {}, "x", "main", [])
    assert (webgl["preset"], webgl["root_dir"], webgl["output_dir"]) == ("static", "dashboard", "Build")
    assert repo_detect.manifest_apps("not json") == []
