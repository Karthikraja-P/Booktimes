import hashlib
import os
import secrets
from fastapi import APIRouter, Request
from ...services.administration import require
from ...services.commerce import verify_payment
from ...services.providers import PhonePe
from ...services.personalization import RuleError

router = APIRouter(tags=["payments"])


@router.post("/api/payments/phonepe/webhook")
async def webhook(request: Request):
    username, password = os.getenv("PHONEPE_WEBHOOK_USERNAME"), os.getenv("PHONEPE_WEBHOOK_PASSWORD")
    if not username or not password:
        raise RuleError("WEBHOOK_NOT_CONFIGURED", "Webhook authentication is not configured.", 503)
    expected = hashlib.sha256((username + ":" + password).encode()).hexdigest()
    if not secrets.compare_digest(request.headers.get("authorization", ""), expected):
        raise RuleError("UNAUTHORIZED", "Invalid webhook authentication.", 401)
    value = await request.json()
    merchant_id = value.get("payload", {}).get("merchantOrderId", "")
    order = require(request.app.state.repo, merchant_id, "order")
    # A signed event is a reconciliation hint. Payment is accepted only after a
    # fresh provider status request validates the amount and provider order ID.
    verified = verify_payment(request.app.state.repo, order, PhonePe())
    return {"accepted": True, "payment_state": verified["payment_state"]}
