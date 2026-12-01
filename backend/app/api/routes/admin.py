from io import BytesIO
from fastapi import APIRouter, Depends, Request, UploadFile, File
from fastapi.responses import Response
from PIL import Image
from ...core.security import admin
from ...models.admin import BookInput, TemplateInput, ReasonInput, RevisionInput, StateInput, ParcelInput
from ...services import administration as service
from ...services.orders import approve_book, advance, replace_page, final_allowed
from ...services.personalization import RuleError, record
from ...services.images import normalize_image, MAX_BYTES
from ...services.pdf import render_book
from ...services.providers import capabilities, PhonePe, Shiprocket
from ...services.commerce import verify_payment, create_shipment

router = APIRouter(prefix="/api/admin", tags=["admin"], dependencies=[Depends(admin)])


@router.get("/assets/{asset_id}")
def view_asset(asset_id: str, request: Request):
    asset = service.require(request.app.state.repo, asset_id, "asset")
    if asset.get("content_type") == "application/pdf" and hasattr(request.app.state.storage, "download_url"):
        return {"url": request.app.state.storage.download_url(asset["key"])}
    return Response(request.app.state.storage.get(asset["key"]), media_type=asset.get("content_type", "image/png"))


@router.get("/overview")
def overview(request: Request):
    repo = request.app.state.repo
    return {"books": service.books(repo), "templates": repo.list("template"), "orders": sorted(repo.list("order"), key=lambda x: x["created_at"], reverse=True), "jobs": repo.list("job"), "audit": sorted(repo.list("audit"), key=lambda x: x["created_at"], reverse=True)[:100], "providers": capabilities()}


@router.put("/books")
def save_book(payload: BookInput, request: Request):
    return service.save_book(request.app.state.repo, payload.model_dump())


async def image_asset(request, file, user="system", purpose="template", **fields):
    content = normalize_image(await file.read(MAX_BYTES + 1), max_dimension=4096)
    with Image.open(BytesIO(content)) as image:
        width, height = image.size
    key = request.app.state.storage.put(content)
    return request.app.state.repo.save(record("asset", user, key=key, purpose=purpose, width=width, height=height, size_bytes=len(content), **fields))


@router.post("/assets")
async def upload_template_asset(request: Request, file: UploadFile = File(...)):
    return await image_asset(request, file)


@router.post("/templates")
def create_template(payload: TemplateInput, request: Request):
    return service.create_template(request.app.state.repo, payload.model_dump())


@router.post("/templates/{template_id}/activate")
def activate(template_id: str, request: Request):
    return service.activate_template(request.app.state.repo, template_id)


@router.post("/jobs/{job_id}/retry")
def retry(job_id: str, payload: ReasonInput, request: Request):
    return service.retry_job(request.app.state.repo, job_id, payload.reason)


@router.post("/jobs/{job_id}/fail")
def fail(job_id: str, payload: ReasonInput, request: Request):
    repo = request.app.state.repo
    job = service.require(repo, job_id, "job")
    if job["state"] not in ("queued", "processing"):
        raise RuleError("INVALID_STATE", "Only an active task can be marked failed.", 409)
    result = repo.save({**job, "state": "failed", "error": payload.reason.strip()}, job["version"])
    service.audit(repo, "job_failed", job_id)
    return result


@router.post("/orders/{order_id}/pages/{number}")
async def upload_page(order_id: str, number: int, request: Request, file: UploadFile = File(...)):
    repo, storage = request.app.state.repo, request.app.state.storage
    order = service.require(repo, order_id, "order")
    asset = await image_asset(request, file, order["owner"], "book_page", order_id=order_id)
    try:
        return replace_page(repo, order, number, asset)
    except Exception:
        storage.delete(asset["key"])
        repo.delete(asset["id"])
        raise


@router.post("/orders/{order_id}/render")
def render(order_id: str, request: Request):
    return render_book(request.app.state.repo, request.app.state.storage, service.require(request.app.state.repo, order_id, "order"))


def pdf_url(request, order, final=False):
    asset = service.require(request.app.state.repo, order.get("final_pdf_id" if final else "preview_pdf_id", ""), "asset")
    storage = request.app.state.storage
    if hasattr(storage, "download_url"):
        return {"url": storage.download_url(asset["key"])}
    return {"url": "/api/assets/" + asset["id"]}


@router.get("/orders/{order_id}/pdf")
def admin_pdf(order_id: str, request: Request, final: bool = False):
    order = service.require(request.app.state.repo, order_id, "order")
    if not hasattr(request.app.state.storage, "download_url"):
        asset = service.require(request.app.state.repo, order.get("final_pdf_id" if final else "preview_pdf_id", ""), "asset")
        return Response(request.app.state.storage.get(asset["key"]), media_type="application/pdf")
    return pdf_url(request, order, final)


@router.post("/orders/{order_id}/approve")
def approve(order_id: str, payload: RevisionInput, request: Request):
    return approve_book(request.app.state.repo, service.require(request.app.state.repo, order_id, "order"), payload.revision, operator=True)


@router.post("/orders/{order_id}/state")
def production(order_id: str, payload: StateInput, request: Request):
    return advance(request.app.state.repo, service.require(request.app.state.repo, order_id, "order"), payload.state)


@router.post("/orders/{order_id}/verify-payment")
def payment(order_id: str, request: Request):
    return verify_payment(request.app.state.repo, service.require(request.app.state.repo, order_id, "order"), PhonePe())


@router.post("/orders/{order_id}/shipment")
def shipment(order_id: str, payload: ParcelInput, request: Request):
    return create_shipment(request.app.state.repo, service.require(request.app.state.repo, order_id, "order"), Shiprocket(), payload.model_dump())


@router.post("/orders/{order_id}/tracking")
def tracking(order_id: str, request: Request):
    repo = request.app.state.repo
    order = service.require(repo, order_id, "order")
    if not order.get("shipment_id"):
        raise RuleError("SHIPMENT_REQUIRED", "Create the provider shipment before refreshing tracking.", 409)
    result = Shiprocket().track(order["shipment_id"])
    track = result.get("tracking_data", {})
    activities = track.get("shipment_track", [])
    order = repo.save({**order, "shipping_status": str(activities[0].get("current_status", "Pending")) if activities else "Pending", "awb": str(activities[0].get("awb_code", "")) if activities else "", "tracking_url": track.get("track_url", "")}, order["version"])
    service.audit(repo, "tracking_refreshed", order_id)
    return order
