from fastapi import APIRouter, Request, UploadFile, File, Depends
from ...core.security import owner, admin
from fastapi.responses import Response
from ...services.personalization import owned, record, RuleError
from ...services.images import normalize_image, MAX_BYTES

router = APIRouter(tags=["assets"])


@router.post("/api/assets")
async def upload(request: Request, file: UploadFile = File(...), user=Depends(owner)):
    database = request.app.state.repo
    if len(database.list("asset", user)) >= 15:
        raise RuleError(
            "UPLOAD_LIMIT", "Upload limit reached. Delete your drafts to start again.", 429)
    raw = await file.read(MAX_BYTES + 1)
    normalized = normalize_image(raw)
    key = request.app.state.storage.put(normalized)
    item = database.save(record("asset", user, key=key, purpose="reference"))
    return {"id": item["id"]}


@router.get("/api/assets/{asset_id}")
def asset(asset_id: str, request: Request, user=Depends(owner)):
    item = owned(request.app.state.repo, asset_id, user, "asset")
    return Response(request.app.state.storage.get(item["key"]), media_type="image/png")
