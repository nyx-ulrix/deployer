"""The instance's GitHub App (docs/DEPLOYMENTS.md "GitHub App"): set up, status, forget, and its webhook."""

from __future__ import annotations

import json
from typing import Annotated, Any
from urllib.parse import quote

from fastapi import APIRouter, Query, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.deps import DbSession, InstanceOwner
from app.errors import ApiError
from app.models import Project, User
from app.routers.apps import WEBHOOK_MAX_BODY, _dispatch, read_body_capped
from app.services import audit, deployments, github_app, rate_limit
from app.services.instance_settings import public_url

router = APIRouter(tags=["integrations"])


@router.get("/instance/github-app")
def github_app_status(owner: InstanceOwner, db: DbSession) -> dict:
    return github_app.status_out(db)


@router.post("/instance/github-app/manifest")
def github_app_manifest(owner: InstanceOwner, db: DbSession) -> dict:
    out = github_app.begin(db, owner)
    db.commit()
    return out


@router.delete("/instance/github-app")
def github_app_forget(request: Request, owner: InstanceOwner, db: DbSession) -> dict:
    cfg = github_app.config(db)
    github_app.forget(db)
    if cfg is not None:
        audit.record(db, "github_app.forget", request=request, user_id=owner.id, app_slug=cfg.get("slug"))
    db.commit()
    where = cfg.get("html_url") if cfg else None
    where = f"{where} → Advanced → Delete GitHub App" if where else "Settings → Developer settings → GitHub Apps"
    return {"ok": True, "message": f"Deployer forgot the App. Delete it on GitHub too: {where}"}


@router.get("/integrations/github-app/created")
def github_app_created(
    request: Request,
    db: DbSession,
    code: Annotated[str, Query(max_length=200)] = "",
    state: Annotated[str, Query(max_length=200)] = "",
) -> RedirectResponse:
    """GitHub's redirect after "Create GitHub App" (no bearer auth; the single-use state proves it)."""
    try:
        cfg = github_app.finish(db, code, state)
    except ApiError as exc:
        db.commit()  # the used-up state stays deleted
        back = f"{public_url(db)}/settings/account?github_app_error={quote(exc.code)}"
        return RedirectResponse(back, status_code=302)
    audit.record(db, "github_app.create", request=request, app_slug=cfg.get("slug"), app_id=cfg.get("id"))
    db.commit()
    return RedirectResponse(github_app.install_url(cfg), status_code=302)  # straight on to "choose repositories"


@router.post("/hooks/github-app")
async def github_app_webhook(request: Request, db: DbSession) -> Any:
    body = await read_body_capped(request, WEBHOOK_MAX_BODY)
    if len(body) > WEBHOOK_MAX_BODY:
        raise ApiError(413, "payload_too_large", f"Webhook payloads are limited to {WEBHOOK_MAX_BODY // 2**20} MB")
    return await run_in_threadpool(_delivery, db, request.headers, body)


def _delivery(db: Session, headers: Any, body: bytes) -> Any:
    cfg = github_app.config(db)
    if cfg is None or not cfg.get("webhook_secret"):
        raise ApiError(404, "not_found", "No GitHub App is set up")
    if not deployments.verify_signature(cfg["webhook_secret"], body, headers.get("X-Hub-Signature-256")):
        raise ApiError(401, "bad_signature", "X-Hub-Signature-256 does not match")
    event = headers.get("X-GitHub-Event", "")
    if event != "push":
        return {"ignored": True} if event != "ping" else {"ok": True}  # installation events need nothing
    try:
        payload = json.loads(body or b"{}")
    except ValueError:
        raise ApiError(400, "invalid_payload", "The body is not JSON") from None
    payload = payload if isinstance(payload, dict) else {}
    full_name = str((payload.get("repository") or {}).get("full_name") or "")
    started, jobs_ = [], []
    for app in github_app.apps_for_repo(db, full_name) if "/" in full_name else []:
        allowed, _ = rate_limit.hit(f"rl:hook:{app.id}", deployments.WEBHOOK_LIMIT, deployments.WEBHOOK_WINDOW_S)
        project = db.get(Project, app.project_id)
        owner = db.get(User, project.owner_id) if project else None
        if not allowed or owner is None or not owner.is_active:
            continue
        dep, job = deployments.handle_push(db, app, payload)
        if dep is None:
            continue
        audit.record(
            db, "app.deploy", project_id=app.project_id, app_id=app.id, deployment_id=dep.id, trigger="github_app"
        )
        started.append(dep.id)
        jobs_.append(job)
    db.commit()
    for job in jobs_:
        _dispatch(job)
    return JSONResponse({"deployment_ids": started}, status_code=202 if started else 200)
