"""The instance's GitHub App (docs/DEPLOYMENTS.md "GitHub App"): manifest setup, one-repo installation
tokens for clones, private repositories found through the App, its push webhook, and that only the
instance owner's projects can use it. GitHub is faked at `github._api` (tests.test_github_integration)."""

import hashlib
import hmac
import json
from urllib.parse import parse_qs, urlsplit

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from app.config import get_settings
from app.crypto import encrypt_secret
from app.models import App, Deployment, InstanceSetting
from app.services import app_runner, deployments, github, github_app, jobs
from tests.test_github_integration import FakeGitHub, TokenDocker, connect

BASE = "https://deploy.example.com"


@pytest.fixture
def gh(monkeypatch):
    fake = FakeGitHub()
    monkeypatch.setattr(github, "_api", fake)
    return fake


@pytest.fixture
def docker(tmp_path, monkeypatch):
    fake = TokenDocker()
    app_runner.set_docker(fake)
    monkeypatch.setattr(get_settings(), "caddy_apps_dir", str(tmp_path / "apps"))
    monkeypatch.setattr(get_settings(), "app_build_dir", str(tmp_path))
    yield fake
    app_runner.set_docker(None)


@pytest.fixture(scope="module")
def key():
    private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = private.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL, serialization.NoEncryption()
    ).decode()
    return pem, private.public_key()


@pytest.fixture
def installed(db, set_setting, key):
    """A stored App (as the manifest flow leaves it)."""
    set_setting("public_url", BASE)
    secret = "hook-" + "ab" * 16
    cfg = {
        "id": 99,
        "slug": "deployer-test",
        "name": "Deployer test",
        "html_url": "https://github.com/apps/deployer-test",
    }
    set_setting(github_app.SETTING, json.dumps({**cfg, "owner": "octo", "pem": key[0], "webhook_secret": secret}))
    return secret


def _app(db, project, url="https://github.com/acme/private-shop") -> App:
    app = App(
        project_id=project.id,
        name="Shop",
        slug="shop-" + project.id[:6],
        repo_url=url,
        preset="node",
        port=deployments.allocate_port(db),
        webhook_secret_encrypted=encrypt_secret("s"),
    )
    deployments.set_env(app, {})
    db.add(app)
    db.commit()
    return app


def _install(gh: FakeGitHub, repo="acme/private-shop", installation=7, token="ghs_" + "x1" * 18):
    gh.routes[("GET", f"/repos/{repo}/installation")] = (200, {"id": installation})
    gh.routes[("POST", f"/app/installations/{installation}/access_tokens")] = (201, {"token": token})
    return token


def test_manifest_flow_creates_the_app_and_goes_on_to_install(
    client, owner, owner_headers, make_user, auth_headers, gh, set_setting, db, key
):
    url = "/v1/instance/github-app/manifest"
    assert client.post(url, headers=auth_headers(make_user())).status_code == 403
    assert client.post(url, headers=owner_headers).json()["error"]["code"] == "public_url_required"  # localhost

    set_setting("public_url", BASE)
    out = client.post(url, headers=owner_headers).json()
    post = urlsplit(out["post_url"])
    assert (post.netloc, post.path) == ("github.com", "/settings/apps/new")
    state = parse_qs(post.query)["state"][0]
    manifest = json.loads(out["manifest"])
    assert manifest["hook_attributes"] == {"url": f"{BASE}/v1/hooks/github-app", "active": True}
    assert manifest["redirect_url"] == f"{BASE}/v1/integrations/github-app/created"
    assert manifest["default_permissions"] == {"contents": "read", "metadata": "read"}
    assert manifest["default_events"] == ["push"] and manifest["public"] is False
    assert len(manifest["name"]) <= github_app.NAME_MAX

    created = "/v1/integrations/github-app/created"
    bad = client.get(created, params={"code": "c0de", "state": "wrong"}, follow_redirects=False)
    assert bad.headers["location"] == f"{BASE}/settings/account?github_app_error=github_app_state_invalid"
    # The wrong guess used up the state too: start again.
    state = parse_qs(urlsplit(client.post(url, headers=owner_headers).json()["post_url"]).query)["state"][0]

    gh.routes[("POST", "/app-manifests/c0de/conversions")] = (
        201,
        {
            "id": 99,
            "slug": "deployer-test",
            "name": "Deployer test",
            "html_url": "https://github.com/apps/deployer-test",
            "owner": {"login": "octo"},
            "client_id": "Iv1.abc",
            "client_secret": "cs-" + "9" * 20,
            "pem": key[0],
            "webhook_secret": "wh-" + "8" * 20,
        },
    )
    resp = client.get(created, params={"code": "c0de", "state": state}, follow_redirects=False)
    assert resp.headers["location"] == "https://github.com/apps/deployer-test/installations/new"
    row = db.get(InstanceSetting, github_app.SETTING)
    assert row.is_secret and "BEGIN RSA" not in row.value
    assert github_app.config(db)["webhook_secret"] == "wh-" + "8" * 20
    replay = client.get(created, params={"code": "c0de", "state": state}, follow_redirects=False)
    assert "github_app_state_invalid" in replay.headers["location"]

    gh.routes[("GET", "/app/installations")] = (
        200,
        [{"id": 7, "account": {"login": "acme"}, "repository_selection": "selected", "suspended_at": None}],
    )
    status = client.get("/v1/instance/github-app", headers=owner_headers).json()
    assert status["configured"] is True and status["install_url"].endswith("/installations/new")
    assert status["installations"] == [
        {"id": 7, "account": "acme", "repository_selection": "selected", "suspended": False}
    ]
    assert "pem" not in status and "webhook_secret" not in json.dumps(status)
    _, _, app_jwt, _, _ = gh.calls[-1]
    claims = jwt.decode(app_jwt, key[1], algorithms=["RS256"])
    assert claims["iss"] == "99" and claims["exp"] - claims["iat"] <= 600

    gone = client.delete("/v1/instance/github-app", headers=owner_headers).json()
    assert gone["ok"] is True and "Delete GitHub App" in gone["message"]
    db.expire_all()
    assert github_app.config(db) is None


def test_clone_uses_a_one_repo_token_for_owner_projects_only(db, owner, make_user, make_project, gh, installed, docker):
    token = _install(gh)
    mine = _app(db, make_project(owner))
    assert deployments.clone_token(db, mine) == token
    _, path, _, body, _ = gh.calls[-1]
    assert path == "/app/installations/7/access_tokens"
    assert body == {"permissions": {"contents": "read"}, "repositories": ["private-shop"]}

    docker.leak = token  # the token never reaches the deploy log
    dep, _ = deployments.start_deployment(db, mine, trigger="manual", user_id=None)
    db.commit()
    jobs.run_queued()
    db.expire_all()
    dep = db.get(Deployment, dep.id)
    assert dep.status == "live" and docker.tokens == [token] and token not in dep.log

    other = make_user()
    theirs = _app(db, make_project(other, "Theirs"))
    calls = len(gh.calls)
    assert deployments.clone_token(db, theirs) is None and len(gh.calls) == calls  # not even asked

    # Not installed on the repository: the creator's connection is used instead.
    gh.routes.pop(("GET", "/repos/acme/private-shop/installation"))
    mine.github_connection_user_id = owner.id
    conn_token = connect(db, owner)
    db.commit()
    assert deployments.clone_token(db, mine) == conn_token


def test_repos_and_detect_through_the_app(
    client, owner, owner_headers, make_user, auth_headers, make_project, gh, installed, db
):
    token = _install(gh)
    gh.routes[("GET", "/app/installations")] = (
        200,
        [{"id": 7, "account": {"login": "acme"}, "repository_selection": "selected", "suspended_at": None}],
    )
    repo = {
        "full_name": "acme/private-shop",
        "private": True,
        "default_branch": "main",
        "html_url": "https://github.com/acme/private-shop",
        "pushed_at": "2026-10-01T00:00:00Z",
    }
    gh.routes[("GET", "/installation/repositories")] = (200, {"total_count": 1, "repositories": [repo]})
    status = client.get("/v1/integrations/github", headers=owner_headers).json()
    assert status["connected"] is False and status["app"] is True
    repos = client.get("/v1/integrations/github/repos", headers=owner_headers).json()
    assert [(r["full_name"], r["private"]) for r in repos] == [("acme/private-shop", True)]
    assert gh.calls[-1][2] == token

    other = make_user()
    assert client.get("/v1/integrations/github", headers=auth_headers(other)).json()["app"] is False
    assert client.get("/v1/integrations/github/repos", headers=auth_headers(other)).status_code == 409

    project = make_project(owner)
    detect = f"/v1/projects/{project.id}/apps/detect"
    gh.routes[("GET", "/repos/acme/private-shop")] = (200, {**repo, "name": "private-shop"})
    gh.routes[("GET", "/repos/acme/private-shop/git/trees/main")] = (200, {"tree": []})
    out = client.post(detect, json={"repo_url": repo["html_url"]}, headers=owner_headers)
    assert out.status_code == 200, out.text
    assert out.json()["private"] is True and gh.calls[-1][2] == token

    # Not installed there: the error links to the App's install page.
    resp = client.post(detect, json={"repo_url": "https://github.com/acme/secret"}, headers=owner_headers)
    err = resp.json()["error"]
    assert (resp.status_code, err["code"]) == (422, "repo_not_accessible")
    assert err["details"]["install_url"] == "https://github.com/apps/deployer-test/installations/new"


def _sign(secret: str, body: bytes) -> str:
    return "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def test_app_webhook_deploys_matching_owner_apps_once(client, db, owner, make_user, make_project, installed):
    mine = _app(db, make_project(owner), url="https://github.com/Acme/Private-Shop.git")
    theirs = _app(db, make_project(make_user(), "Theirs"))
    body = json.dumps(
        {"ref": "refs/heads/main", "after": "a" * 40, "repository": {"full_name": "acme/private-shop"}}
    ).encode()
    url = "/v1/hooks/github-app"
    headers = {"X-GitHub-Event": "push", "Content-Type": "application/json"}
    assert client.post(url, content=body, headers={**headers, "X-Hub-Signature-256": "sha256=00"}).status_code == 401
    signed = {**headers, "X-Hub-Signature-256": _sign(installed, body)}
    resp = client.post(url, content=body, headers=signed)
    assert resp.status_code == 202, resp.text
    [dep_id] = resp.json()["deployment_ids"]
    assert db.get(Deployment, dep_id).app_id == mine.id
    assert db.query(Deployment).filter_by(app_id=theirs.id).count() == 0

    # The same push again (say through the repo's own webhook too) starts nothing new.
    db.get(Deployment, dep_id).status = "building"
    db.commit()
    assert client.post(url, content=body, headers=signed).json() == {"deployment_ids": []}
    dup, _ = deployments.handle_push(db, mine, json.loads(body))
    assert dup is None

    ping = {"X-GitHub-Event": "ping", "X-Hub-Signature-256": _sign(installed, b"{}")}
    assert client.post(url, content=b"{}", headers=ping).json() == {"ok": True}


def test_app_webhook_without_an_app(client):
    assert client.post("/v1/hooks/github-app", content=b"{}").status_code == 404
