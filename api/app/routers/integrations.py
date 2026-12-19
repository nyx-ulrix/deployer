"""The signed-in user's GitHub connection (docs/DEPLOYMENTS.md "Connect a Git repository")."""

from typing import Annotated

from fastapi import APIRouter, Query, Request, Response

from app.deps import CurrentUser, DbSession
from app.errors import ApiError
from app.services import audit, github, github_app, oauth

router = APIRouter(tags=["integrations"])
REVOKED_MESSAGE = (
    "Deployer also revoked the token at GitHub. Review access any time at https://github.com/settings/applications."
)


@router.get("/integrations/github")
def github_status(user: CurrentUser, db: DbSession, check: bool = False) -> dict:
    out = github.status_out(db, user.id)
    out["app"] = user.is_instance_owner and github_app.configured(db)  # repositories through the GitHub App
    if check:  # one call to GitHub: is the saved token still accepted?
        conn = github.get_connection(db, user.id)
        out["rejected"] = github.token_rejected(github.token_of(conn)) if conn else False
        if out["rejected"]:
            github.note_rejected(db, user.id)
    return out


@router.post("/integrations/github/connect")
def github_connect(request: Request, response: Response, user: CurrentUser, db: DbSession) -> dict:
    url, nonce = oauth.begin(
        db, "github", intent="github_connect", redirect=None, user_id=user.id, scope=github.CONNECT_SCOPE
    )
    # Sent with this same-origin fetch; the browser presents it on GitHub's redirect back.
    oauth.set_browser_cookie(response, request, nonce)
    return {"url": url}


@router.delete("/integrations/github")
def github_disconnect(request: Request, user: CurrentUser, db: DbSession) -> dict:
    conn = github.get_connection(db, user.id)
    apps = github.apps_using(db, user.id)
    if conn is not None:
        github.revoke_token(db, github.token_of(conn))
        github.clear_rejected(user.id)
        db.delete(conn)
        audit.record(db, "github.disconnect", request=request, user_id=user.id, login=conn.github_login)
        db.commit()
    return {"ok": True, "apps_using_connection": apps, "message": REVOKED_MESSAGE}


@router.get("/integrations/github/repos")
def github_repos(
    user: CurrentUser,
    db: DbSession,
    q: Annotated[str, Query(max_length=100)] = "",
    page: Annotated[int, Query(ge=1, le=50)] = 1,
) -> list[dict]:
    # docs/DEPLOYMENTS.md "GitHub App": the App's repositories when the owner has no working connection.
    app_repos = user.is_instance_owner and github_app.configured(db)
    conn = github.get_connection(db, user.id)
    if conn is None and app_repos:
        return github_app.list_repos(db, q) if page == 1 else []
    try:
        return github.list_repos(github.require_token(db, user.id), q, page)
    except ApiError as exc:
        if exc.code == "github_not_connected" and app_repos:
            return github_app.list_repos(db, q) if page == 1 else []
        raise
