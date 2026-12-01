from fastapi import APIRouter, Request, UploadFile, File, Depends
from ...core.security import owner, admin
import hashlib
import os
import secrets
import time
from fastapi.responses import JSONResponse
from ...services.personalization import record, RuleError

router = APIRouter(tags=["sessions"])


@router.post("/api/session")
def start_session(request: Request):
    try:
        owner(request)
        return {"active": True}
    except RuleError:
        pass
    token, owner_id = secrets.token_urlsafe(32), secrets.token_hex(16)
    item = record("session", owner_id, expires_at=time.time() + 7 * 86400)
    item["id"] = hashlib.sha256(token.encode()).hexdigest()
    request.app.state.repo.save(item)
    response = JSONResponse({"active": True})
    response.set_cookie("bt_session", token, httponly=True, secure=os.getenv(
        "SECURE_COOKIES", "false").lower() == "true", samesite="strict", max_age=7 * 86400, path="/")
    return response


@router.delete("/api/my-data")
def delete_data(request: Request, user=Depends(owner)):
    database = request.app.state.repo
    if any(o["payment_state"] == "paid" or o.get("shipment_id") for o in database.list("order", user)):
        raise RuleError("ORDER_RETENTION", "Contact the studio to remove data linked to paid or shipped orders.", 409)
    # Revoke sessions first: prevents new customer writes during deletion.
    for kind in ("session", "job", "draft", "order", "asset"):
        for item in database.list(kind, user):
            if kind == "asset":
                request.app.state.storage.delete(item["key"])
            database.delete(item["id"])
    response = JSONResponse({"deleted": True})
    response.delete_cookie("bt_session", path="/")
    return response
