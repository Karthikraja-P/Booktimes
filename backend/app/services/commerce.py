import time
from urllib.parse import urlparse
from .administration import audit
from .orders import final_allowed
from .personalization import RuleError


def initiate_payment(repo, order, provider):
    if order["state"] == "cancelled" or order["total_minor"] <= 0:
        raise RuleError("PAYMENT_UNAVAILABLE", "This order does not need a payment session.", 409)
    if order["payment_state"] == "paid":
        return {"state": "paid"}
    if order.get("payment_url") and order.get("payment_url_expires", 0) > time.time():
        return {"state": "pending", "url": order["payment_url"]}
    # Stable merchantOrderId plus a CAS claim prevents duplicate concurrent calls.
    if order.get("payment_claim_until", 0) > time.time():
        raise RuleError("PAYMENT_IN_PROGRESS", "A payment request is already being prepared. Verify status before retrying.", 409)
    claimed = repo.save({**order, "payment_claim_until": time.time() + 120}, order["version"])
    result = provider.create(claimed)
    url = result.get("redirectUrl", "")
    host = urlparse(url).hostname or ""
    if urlparse(url).scheme != "https" or not (host == "phonepe.com" or host.endswith(".phonepe.com")):
        raise RuleError("INVALID_PAYMENT_RESPONSE", "The provider did not return a valid PhonePe checkout URL.", 502)
    repo.save({**claimed, "payment_url": url, "payment_url_expires": time.time() + 1200, "payment_claim_until": 0, "provider_order_id": result.get("orderId")}, claimed["version"])
    audit(repo, "payment_initiated", order["id"])
    return {"state": "pending", "url": url}


def verify_payment(repo, order, provider):
    result = provider.status(order["id"])
    if result.get("state") == "COMPLETED":
        if type(result.get("amount")) is not int or result["amount"] != order["total_minor"] or not result.get("orderId"):
            raise RuleError("PAYMENT_MISMATCH", "Verified payment amount or provider order ID does not match this order.", 409)
        if order.get("provider_order_id") and result["orderId"] != order["provider_order_id"]:
            raise RuleError("PAYMENT_MISMATCH", "Payment belongs to a different provider order.", 409)
        paid_state = "paid" if getattr(provider, "environment", "sandbox") == "production" else "test_paid"
        if order["payment_state"] != "paid" and order["payment_state"] != paid_state:
            order = repo.save({**order, "payment_state": paid_state, "payment_environment": getattr(provider, "environment", "sandbox"), "provider_order_id": result["orderId"], "paid_at": time.time()}, order["version"])
            audit(repo, "payment_verified", order["id"])
    elif order["payment_state"] != "paid" and result.get("state") == "FAILED":
        order = repo.save({**order, "payment_state": "failed"}, order["version"])
    return order


def create_shipment(repo, order, provider, parcel):
    if order.get("shipment_id"):
        return order
    if not final_allowed(order) or order["format"] == "pdf" or order["state"] != "printed":
        raise RuleError("SHIPPING_GATES", "Only a paid, approved and printed physical book can be shipped.", 409)
    if order.get("shipment_claimed"):
        raise RuleError("SHIPMENT_RECONCILIATION", "A shipment request already exists. Check Shiprocket before retrying.", 409)
    claimed = repo.save({**order, "shipment_claimed": True}, order["version"])
    # A timeout may occur after provider acceptance. Never automatically repeat.
    result = provider.create(claimed, parcel)
    if not result.get("shipment_id") or not result.get("order_id"):
        raise RuleError("INVALID_SHIPMENT_RESPONSE", "Check Shiprocket to reconcile this shipment request.", 502)
    order = repo.save({**claimed, "state": "shipment_requested", "shipment_id": str(result["shipment_id"]), "shipping_order_id": str(result["order_id"]), "shipping_status": "Order created; courier/AWB assignment pending"}, claimed["version"])
    audit(repo, "shipment_created", order["id"])
    return order
