from fastapi import APIRouter, Request, UploadFile, File, Depends
from ...core.security import owner, admin
from fastapi.responses import Response
from fastapi.responses import RedirectResponse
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
    if item.get("purpose") in ("book_page", "book_final", "book_preview"):
        from ...services.orders import final_allowed
        order = owned(request.app.state.repo, item["order_id"], user, "order")
        if item["purpose"] != "book_preview" and not final_allowed(order):
            raise RuleError("DOWNLOAD_NOT_READY", "Payment and both current approvals are required.", 409)
        if item["purpose"] == "book_preview" and order.get("preview_pdf_id") != item["id"]:
            raise RuleError("REVISION_MISMATCH", "This preview has been replaced.", 409)
        if item["purpose"] == "book_final" and order.get("final_pdf_id") != item["id"]:
            raise RuleError("REVISION_MISMATCH", "This final PDF has been replaced.", 409)
    content_type = item.get("content_type", "image/png")
    if content_type == "application/pdf" and hasattr(request.app.state.storage, "download_url"):
        return RedirectResponse(request.app.state.storage.download_url(item["key"]))
    return Response(request.app.state.storage.get(item["key"]), media_type=content_type)
