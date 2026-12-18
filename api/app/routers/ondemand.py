"""`/v1/ondemand/{app_id}`: what Caddy shows instead of a stopped on-demand app (services/ondemand.py).
No sign-in: it is a visitor of the app's own public address."""

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from app.deps import DbSession
from app.models import App
from app.services import ondemand

router = APIRouter(tags=["apps"])

_HEADERS = {"Cache-Control": "no-store", "Retry-After": "5"}


@router.api_route("/ondemand/{app_id}", methods=["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
def wake(app_id: str, db: DbSession) -> HTMLResponse:
    app = db.get(App, app_id)
    if app is None or not app.live_deployment_id or not ondemand.is_on_demand(app):
        return HTMLResponse(ondemand.page("missing", "This demo"), status_code=502, headers=_HEADERS)
    state = ondemand.request_start(app.id)
    return HTMLResponse(ondemand.page(state, app.name), status_code=503, headers=_HEADERS)
