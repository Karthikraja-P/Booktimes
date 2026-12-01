from fastapi import APIRouter, Request, UploadFile, File, Depends
from ...core.security import owner, admin
from ...services.catalog import BOOKS, COLLECTIONS
from ...services.administration import books
from ...services.providers import capabilities
from fastapi.responses import Response
from ...services.personalization import RuleError
from ...services.administration import require

router = APIRouter(tags=["catalog"])


@router.get("/api/health")
def health():
    return {"status": "ok", "generation": "manual", "checkout": "configured" if capabilities()["phonepe"] else "not_configured", "admin": "enabled"}


@router.get("/api/catalog")
def catalog(request: Request):
    return {"books": [b for b in books(request.app.state.repo) if b["active"]], "collections": COLLECTIONS, "providers": capabilities()}


@router.get("/api/catalog/assets/{asset_id}")
def cover(asset_id: str, request: Request):
    if not any(b.get("cover_asset_id") == asset_id and b["active"] for b in books(request.app.state.repo)):
        raise RuleError("NOT_FOUND", "Cover unavailable.", 404)
    asset = require(request.app.state.repo, asset_id, "asset")
    return Response(request.app.state.storage.get(asset["key"]), media_type="image/png")
