"""Versioned orders, server-side prices, approval gates and manual production."""
import time
from .administration import books, require, audit
from .personalization import RuleError, record, owned
from ..repositories.records import Conflict


def create_order(repo, user, payload):
    draft = owned(repo, payload["draft_id"], user, "draft")
    job = require(repo, "identity_" + draft["id"], "job")
    if draft["state"] != "identity_approved" or job["state"] != "completed" or job["output_id"] != draft["identity_id"]:
        raise RuleError("IDENTITY_NOT_APPROVED", "Approve the current character before requesting a book.", 409)
    book = next((b for b in books(repo) if b["id"] == draft["book_id"] and b["active"]), None)
    if not book or not book.get("template_id"):
        raise RuleError("TEMPLATE_REQUIRED", "This book's production template is not ready.", 409)
    template = require(repo, book["template_id"], "template")
    fmt = payload["format"]
    if fmt not in book["prices"]:
        raise RuleError("PRICE_REQUIRED", "Pricing is not yet available for this format.", 409)
    buyer = payload["buyer"]
    if not buyer.get("email") or "@" not in buyer["email"] or not buyer.get("name", "").strip():
        raise RuleError("BUYER_REQUIRED", "Enter your name and email.")
    if fmt != "pdf" and any(not str(buyer.get(k, "")).strip() for k in ("phone", "address", "city", "state", "pincode")):
        raise RuleError("ADDRESS_REQUIRED", "A complete Indian delivery address is required for printed books.")
    if fmt != "pdf" and (not str(buyer["pincode"]).isdigit() or len(str(buyer["pincode"])) != 6):
        raise RuleError("INVALID_PINCODE", "Use a six-digit Indian postal code.")
    key = "order_" + draft["id"] + "_" + fmt
    if repo.get(key):
        return owned(repo, key, user, "order")
    subtotal = book["prices"][fmt]
    shipping = book["shipping_minor"] if fmt != "pdf" else 0
    order = record("order", user, draft_id=draft["id"], identity_id=draft["identity_id"], book_id=book["id"], title=book["title"], template_id=template["id"], language=draft["language"], format=fmt, buyer=buyer, currency="INR", subtotal_minor=subtotal, shipping_minor=shipping, total_minor=subtotal + shipping, payment_state="free" if subtotal + shipping == 0 else "pending", state="processing", revision=1, pages={}, preview_pdf_id=None, final_pdf_id=None, customer_approved_revision=None, admin_approved_revision=None)
    order["id"] = key
    order.update(child_name=draft["name"], dedication=draft.get("dedication", ""), pronouns=draft.get("pronouns", "they"))
    try:
        result = repo.save(order)
    except Conflict:
        result = owned(repo, key, user, "order")
    audit(repo, "order_created", key)
    return result


def replace_page(repo, order, number, asset):
    if asset["owner"] != order["owner"] or asset.get("order_id") != order["id"] or asset.get("purpose") != "book_page":
        raise RuleError("INVALID_PAGE_ASSET", "This page does not belong to the order.")
    if order["state"] in ("printing", "printed", "shipment_requested", "shipped", "delivered", "fulfilled", "cancelled"):
        raise RuleError("ORDER_LOCKED", "Stop production before changing an approved book.", 409)
    template = require(repo, order["template_id"], "template")
    if number not in [p["number"] for p in template["pages"]]:
        raise RuleError("INVALID_PAGE", "This page is not in the order's template.")
    result = repo.save({**order, "pages": {**order["pages"], str(number): asset["id"]}, "revision": order["revision"] + 1, "state": "processing", "preview_pdf_id": None, "final_pdf_id": None, "customer_approved_revision": None, "admin_approved_revision": None}, order["version"])
    audit(repo, "order_page_replaced", order["id"])
    return result


def approve_book(repo, order, revision, operator=False):
    if revision != order["revision"] or not order.get("preview_pdf_id") or not order.get("final_pdf_id"):
        raise RuleError("REVISION_MISMATCH", "Approve the current completed PDF revision.", 409)
    key = "admin_approved_revision" if operator else "customer_approved_revision"
    if order.get(key) == revision:
        return order
    result = repo.save({**order, key: revision, key + "_at": time.time()}, order["version"])
    audit(repo, "admin_book_approved" if operator else "customer_book_approved", order["id"])
    return result


def final_allowed(order):
    return (order["state"] != "cancelled" and order["payment_state"] in ("paid", "free") and order.get("final_pdf_id") and order.get("customer_approved_revision") == order["revision"] and order.get("admin_approved_revision") == order["revision"])


def advance(repo, order, state):
    transitions = {"preview_ready": ("print_ready", "fulfilled", "cancelled"), "print_ready": ("printing", "cancelled"), "printing": ("printed",), "processing": ("cancelled",)}
    if state not in transitions.get(order["state"], ()):
        raise RuleError("INVALID_TRANSITION", "This production transition is not allowed.", 409)
    if state != "cancelled":
        if not final_allowed(order):
            raise RuleError("APPROVAL_PAYMENT_REQUIRED", "Verified payment and both approvals of the current revision are required.", 409)
        if state == "fulfilled" and order["format"] != "pdf":
            raise RuleError("PHYSICAL_ORDER", "Printed books must pass through printing and shipping.", 409)
        if state == "print_ready" and (order["format"] == "pdf" or order.get("minimum_dpi", 0) < 300):
            raise RuleError("PRINT_PREFLIGHT", "Printed books need at least 300 DPI on every page.", 409)
    result = repo.save({**order, "state": state, "updated_at": time.time()}, order["version"])
    audit(repo, "production_" + state, order["id"])
    return result


def request_book_correction(repo, order, reason):
    if not reason.strip() or order["state"] not in ("preview_ready", "processing", "print_ready"):
        raise RuleError("CORRECTION_UNAVAILABLE", "Corrections require a reason and an order not already in production.", 409)
    result = repo.save({**order, "state": "processing", "correction": reason.strip(), "revision": order["revision"] + 1, "preview_pdf_id": None, "final_pdf_id": None, "customer_approved_revision": None, "admin_approved_revision": None}, order["version"])
    audit(repo, "book_correction_requested", order["id"])
    return result


def public_order(order):
    # Full-resolution page/final PDF IDs are not disclosed before fulfillment gates.
    excluded = ("pages", "final_pdf_id", "preview_pdf_id", "owner", "provider_response")
    return {**{k: v for k, v in order.items() if k not in excluded}, "rendered_pages": len(order["pages"]), "preview_ready": bool(order.get("preview_pdf_id")), "download_ready": bool(final_allowed(order))}
