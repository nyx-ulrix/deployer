"""The instance's own GitHub App (docs/DEPLOYMENTS.md "GitHub App").

The owner creates it in two clicks through GitHub's manifest flow: Deployer posts a manifest
(read-only `contents`, the `push` event, its own webhook URL) to github.com, GitHub sends back a
one-time code, and Deployer trades it for the App's id, private key and webhook secret, stored
encrypted in the `github_app` instance setting. The owner then installs the App on all or some
repositories.

From then on no token is stored: each clone asks GitHub for an installation token limited to that
one repository and to reading its contents, which expires after an hour. One App webhook delivers
the pushes of every installed repository (`POST /v1/hooks/github-app`).

Only apps in projects the instance owner owns use it: the App reads the owner's repositories, and
other users' projects must not reach them.

All HTTP goes through `github._api` so tests can monkeypatch it (no network in tests).
"""

from __future__ import annotations

import json
import logging
import secrets
import time
from typing import Any
from urllib.parse import quote, urlsplit

import jwt
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import ApiError
from app.models import App, Project, User
from app.services import github
from app.services.instance_settings import get_value, public_url, set_value

log = logging.getLogger(__name__)

SETTING = "github_app"
STATE_SETTING = "github_app_manifest_state"
STATE_TTL_S = 3600
NEW_APP_URL = "https://github.com/settings/apps/new"
HOOK_PATH = "/v1/hooks/github-app"
CREATED_PATH = "/v1/integrations/github-app/created"
PERMISSIONS = {"contents": "read", "metadata": "read"}
NAME_MAX = 34  # GitHub's limit for an App name


def config(db: Session) -> dict | None:
    """The stored App ({id, slug, name, html_url, owner, client_id, client_secret, pem, webhook_secret})."""
    raw = get_value(db, SETTING)
    if not raw:
        return None
    try:
        value = json.loads(raw) if isinstance(raw, str) else raw
    except ValueError:
        return None
    return value if isinstance(value, dict) and value.get("id") and value.get("pem") else None


def configured(db: Session) -> bool:
    return config(db) is not None


def install_url(cfg: dict) -> str:
    return f"https://github.com/apps/{quote(str(cfg['slug']))}/installations/new"


# --- creating the App (manifest flow) ------------------------------------------------------------


def manifest(db: Session) -> dict:
    base = public_url(db)
    host = urlsplit(base).hostname or "Deployer"
    return {
        "name": f"Deployer {host}"[:NAME_MAX].strip(),
        "url": base,
        "hook_attributes": {"url": base + HOOK_PATH, "active": True},
        "redirect_url": base + CREATED_PATH,
        "setup_url": base + "/settings/account?github_app=installed",
        "setup_on_update": True,
        "public": False,
        "default_permissions": PERMISSIONS,
        "default_events": ["push"],
    }


def begin(db: Session, user: User) -> dict:
    """What the dashboard posts to github.com as a form: `{post_url, manifest}`. The state is single
    use, tied to the owner who started it, and expires after an hour. Caller commits."""
    if problem := github.unreachable_reason(public_url(db)):
        raise ApiError(409, "public_url_required", problem.replace("to deploy on push", "first"))
    state = secrets.token_urlsafe(32)
    saved = {"state": state, "user_id": user.id, "exp": int(time.time()) + STATE_TTL_S}
    set_value(db, STATE_SETTING, json.dumps(saved))
    return {"post_url": f"{NEW_APP_URL}?state={quote(state)}", "manifest": json.dumps(manifest(db))}


def finish(db: Session, code: str, state: str) -> dict:
    """GitHub's redirect after "Create GitHub App": trades the code for the App's credentials and
    stores them. Returns the stored config. Caller commits."""
    raw = get_value(db, STATE_SETTING)
    set_value(db, STATE_SETTING, None)  # single use, whatever happens next
    try:
        saved = json.loads(raw) if raw else {}
    except ValueError:
        saved = {}
    if not (
        saved.get("state") and secrets.compare_digest(str(saved["state"]), state) and saved.get("exp", 0) > time.time()
    ):
        raise ApiError(400, "github_app_state_invalid", "This setup link expired; start again from Account settings")
    owner = db.get(User, saved.get("user_id"))
    if owner is None or not owner.is_instance_owner or not owner.is_active:
        raise ApiError(403, "forbidden", "Only the instance owner can set up the GitHub App")
    if not code or len(code) > 200:
        raise ApiError(400, "github_app_code_invalid", "GitHub sent no setup code")
    try:
        status, body = github._api("POST", f"/app-manifests/{quote(code, safe='')}/conversions")
    except github.GitHubError as exc:
        raise ApiError(502, "github_error", exc.message) from exc
    if status != 201 or not isinstance(body, dict) or not body.get("pem"):
        raise ApiError(502, "github_error", github._message(status, body))
    cfg = {
        "id": body.get("id"),
        "slug": body.get("slug"),
        "name": body.get("name"),
        "html_url": body.get("html_url"),
        "owner": (body.get("owner") or {}).get("login"),
        "client_id": body.get("client_id"),
        "client_secret": body.get("client_secret"),
        "pem": body.get("pem"),
        "webhook_secret": body.get("webhook_secret"),
    }
    set_value(db, SETTING, json.dumps(cfg))
    return cfg


def forget(db: Session) -> None:
    """Deletes the stored App. The App itself stays on GitHub until the owner deletes it there."""
    set_value(db, SETTING, None)
    set_value(db, STATE_SETTING, None)


# --- tokens --------------------------------------------------------------------------------------


def _app_jwt(cfg: dict) -> str:
    now = int(time.time())
    # iat a minute back for clock drift; GitHub allows at most 10 minutes.
    return jwt.encode({"iat": now - 60, "exp": now + 540, "iss": str(cfg["id"])}, cfg["pem"], algorithm="RS256")


def _as_app(cfg: dict, method: str, path: str, **kwargs) -> tuple[int, Any]:
    return github._api(method, path, token=_app_jwt(cfg), **kwargs)


def installation_for(cfg: dict, owner: str, repo: str) -> int | None:
    """The installation that covers owner/repo, else None (not installed there)."""
    status, body = _as_app(cfg, "GET", f"/repos/{quote(owner)}/{quote(repo)}/installation")
    if status == 200 and isinstance(body, dict) and body.get("id"):
        return int(body["id"])
    return None


def mint_token(cfg: dict, installation_id: int, repo: str | None = None) -> str | None:
    """A one-hour installation token, read-only, limited to `repo` when given."""
    payload: dict[str, Any] = {"permissions": {"contents": "read"}}
    if repo:
        payload["repositories"] = [repo]
    status, body = _as_app(cfg, "POST", f"/app/installations/{installation_id}/access_tokens", json_body=payload)
    if status == 201 and isinstance(body, dict) and body.get("token"):
        return str(body["token"])
    log.info("GitHub App token for installation %s refused (HTTP %s)", installation_id, status)
    return None


def repo_token(db: Session, repo_url: str) -> str | None:
    """A token for this one repository when the App is installed on it, else None. Never raises."""
    cfg = config(db)
    parsed = github.parse_repo(repo_url)
    if cfg is None or parsed is None:
        return None
    try:
        installation = installation_for(cfg, *parsed)
        return mint_token(cfg, installation, parsed[1]) if installation else None
    except (github.GitHubError, ValueError, TypeError, jwt.PyJWTError) as exc:
        log.warning("GitHub App token for %s/%s failed: %s", parsed[0], parsed[1], type(exc).__name__)
        return None


def usable_for(db: Session, app: App) -> bool:
    """App tokens only serve apps in projects the instance owner owns (see the module docstring)."""
    project = db.get(Project, app.project_id)
    owner = db.get(User, project.owner_id) if project else None
    return bool(owner and owner.is_instance_owner and owner.is_active)


# --- status and repositories ---------------------------------------------------------------------


def installations(cfg: dict) -> list[dict]:
    status, body = _as_app(cfg, "GET", "/app/installations", params={"per_page": 100})
    if status == 401:
        raise ApiError(409, "github_app_rejected", "GitHub rejected the App's key; the App may have been deleted")
    if status != 200 or not isinstance(body, list):
        raise ApiError(502, "github_error", github._message(status, body))
    return [
        {
            "id": i.get("id"),
            "account": (i.get("account") or {}).get("login"),
            "repository_selection": i.get("repository_selection"),
            "suspended": bool(i.get("suspended_at")),
        }
        for i in body
        if isinstance(i, dict) and i.get("id")
    ]


def status_out(db: Session) -> dict:
    cfg = config(db)
    if cfg is None:
        return {"configured": False}
    out = {
        "configured": True,
        "name": cfg.get("name"),
        "slug": cfg.get("slug"),
        "html_url": cfg.get("html_url"),
        "install_url": install_url(cfg),
        "installations": [],
        "error": None,
    }
    try:
        out["installations"] = installations(cfg)
    except ApiError as exc:
        out["error"] = exc.message
    except (github.GitHubError, ValueError, TypeError, jwt.PyJWTError) as exc:
        out["error"] = getattr(exc, "message", "GitHub could not be reached")
    return out


def list_repos(db: Session, q: str = "") -> list[dict]:
    """Every repository the App is installed on (same shape as `github.list_repos`), most recently
    pushed first."""
    cfg = config(db)
    if cfg is None:
        return []
    needle = q.strip().lower()
    out: list[dict] = []
    try:
        for inst in installations(cfg):
            if inst["suspended"] or not (token := mint_token(cfg, inst["id"])):
                continue
            for page in range(1, 6):
                status, body = github._api(
                    "GET", "/installation/repositories", token=token, params={"per_page": 100, "page": page}
                )
                rows = (body or {}).get("repositories") if status == 200 and isinstance(body, dict) else None
                if not isinstance(rows, list):
                    break
                for r in rows:
                    if not isinstance(r, dict):
                        continue
                    item = {
                        "full_name": r.get("full_name"),
                        "private": bool(r.get("private")),
                        "default_branch": r.get("default_branch") or "main",
                        "html_url": r.get("html_url"),
                        "clone_url": r.get("clone_url"),
                        "pushed_at": r.get("pushed_at"),
                        "description": r.get("description"),
                    }
                    if not needle or needle in f"{item['full_name']} {item['description'] or ''}".lower():
                        out.append(item)
                if len(rows) < 100:
                    break
    except github.GitHubError as exc:
        raise ApiError(502, "github_error", exc.message) from exc
    out.sort(key=lambda r: r.get("pushed_at") or "", reverse=True)
    return out


# --- the App's webhook ---------------------------------------------------------------------------


def apps_for_repo(db: Session, full_name: str) -> list[App]:
    """Apps (in the instance owner's projects) that deploy github.com/<full_name>."""
    wanted = full_name.lower()
    candidates = db.scalars(select(App).where(App.repo_url.ilike(f"%github.com/{full_name}%"))).all()
    return [
        a
        for a in candidates
        if (p := github.parse_repo(a.repo_url)) and f"{p[0]}/{p[1]}".lower() == wanted and usable_for(db, a)
    ]
