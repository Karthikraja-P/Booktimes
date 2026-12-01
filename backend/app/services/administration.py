"""Catalogue and immutable template revisions for the manual production workflow."""
import re
import time
from .catalog import BOOKS, COLLECTIONS
from .personalization import RuleError, record


def audit(repo, action, entity_id):
    repo.save(record("audit", "system", action=action, entity_id=entity_id, actor="studio_operator"))


def books(repo):
    merged = {b["id"]: {**b, "active": True, "version": 0, "prices": {}, "shipping_minor": 0, "template_id": None} for b in BOOKS}
    for saved in repo.list("book"):
        merged[saved["book_id"]] = {**saved, "record_id": saved["id"], "id": saved["book_id"]}
    return list(merged.values())


def require(repo, key, kind):
    if not isinstance(key, str) or not key:
        raise RuleError("NOT_FOUND", "This item is unavailable.", 404)
    item = repo.get(key)
    if not item or item["kind"] != kind:
        raise RuleError("NOT_FOUND", "This item is unavailable.", 404)
    return item


def save_book(repo, payload):
    book_id = payload["id"]
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,79}", book_id):
        raise RuleError("INVALID_BOOK_ID", "Use a lowercase book ID with letters, digits and hyphens.")
    if payload["collection"] not in {c["id"] for c in COLLECTIONS}:
        raise RuleError("INVALID_COLLECTION", "Choose an existing collection.")
    if not payload["title"].strip() or not payload["languages"] or not payload["styles"]:
        raise RuleError("INVALID_BOOK", "A title, language and style are required.")
    if any(v not in ("en", "ta") for v in payload["languages"]):
        raise RuleError("INVALID_LANGUAGE", "Books support English and Tamil.")
    if any(v not in ("semi-realistic", "photorealistic") for v in payload["styles"]):
        raise RuleError("INVALID_STYLE", "Choose an implemented character style.")
    for fmt, price in payload["prices"].items():
        if fmt not in ("pdf", "softcover", "hardcover") or type(price) is not int or not 0 <= price <= 10000000:
            raise RuleError("INVALID_PRICE", "Set supported format prices in whole paise, including zero for a free book.")
    if payload.get("cover_asset_id"):
        cover = require(repo, payload["cover_asset_id"], "asset")
        if cover["owner"] != "system" or cover.get("purpose") != "template":
            raise RuleError("INVALID_COVER", "Use a studio-uploaded cover image.")
    previous = repo.get("book_" + book_id)
    expected = payload.pop("version")
    if (previous or {}).get("version", 0) != expected:
        raise RuleError("CONFLICT", "This book changed. Refresh before saving.", 409)
    payload.pop("id")
    result = repo.save({**(previous or record("book", "system")), **payload, "id": "book_" + book_id, "book_id": book_id}, previous["version"] if previous else None)
    audit(repo, "book_saved", result["id"])
    return next(b for b in books(repo) if b["id"] == book_id)


def create_template(repo, payload):
    book = next((b for b in books(repo) if b["id"] == payload["book_id"]), None)
    if not book:
        raise RuleError("BOOK_UNAVAILABLE", "Save the book before creating a template.")
    if not payload["pages"] or len(payload["pages"]) > 80:
        raise RuleError("INVALID_PAGES", "A template needs 1–80 pages.")
    numbers = [p["number"] for p in payload["pages"]]
    if sorted(numbers) != list(range(1, len(numbers) + 1)):
        raise RuleError("INVALID_PAGE_ORDER", "Number pages consecutively from 1 without duplicates.")
    for page in payload["pages"]:
        image = require(repo, page["asset_id"], "asset")
        if image["owner"] != "system" or image.get("purpose") != "template":
            raise RuleError("INVALID_TEMPLATE_ASSET", "Use an uploaded template page.")
        for role, mask_id in page.get("masks", {}).items():
            if role not in ("MAIN_CHILD", "MOM", "DAD", "TEACHER", "FRIEND_1", "FRIEND_2"):
                raise RuleError("INVALID_CHARACTER", "Unknown character role.")
            mask = require(repo, mask_id, "asset")
            if mask["owner"] != "system" or mask.get("purpose") != "template":
                raise RuleError("INVALID_MASK", "Use an uploaded template mask.")
            if image.get("width") != mask.get("width") or image.get("height") != mask.get("height"):
                raise RuleError("MASK_DIMENSIONS", "Masks and their template pages must have the same dimensions.")
    result = repo.save(record("template", "system", **payload, immutable=True))
    audit(repo, "template_created", result["id"])
    return result


def activate_template(repo, template_id):
    template = require(repo, template_id, "template")
    book = next((b for b in books(repo) if b["id"] == template["book_id"]), None)
    if not book:
        raise RuleError("BOOK_UNAVAILABLE", "Book not found.")
    previous = repo.get("book_" + book["id"])
    fields = {k: book[k] for k in ("title", "ta", "collection", "age", "color", "symbol", "description", "languages", "styles", "available", "active", "prices", "shipping_minor")}
    result = repo.save({**(previous or record("book", "system")), **fields, "id": "book_" + book["id"], "book_id": book["id"], "template_id": template_id}, previous["version"] if previous else None)
    audit(repo, "template_activated", template_id)
    return result


def correction(repo, draft, reason):
    if not reason.strip():
        raise RuleError("REASON_REQUIRED", "Describe the correction.")
    job = require(repo, "identity_" + draft["id"], "job")
    if job["state"] != "completed":
        raise RuleError("INVALID_STATE", "Request a correction after a preview is ready.", 409)
    job = repo.save({**job, "state": "correction_requested", "correction": reason.strip(), "history": [*job.get("history", []), {"output_id": job["output_id"], "reason": reason.strip(), "at": time.time()}], "output_id": None, "revision": job.get("revision", 1) + 1}, job["version"])
    fresh = require(repo, draft["id"], "draft")
    repo.save({**fresh, "state": "draft", "identity_id": None, "approved_at": None}, fresh["version"])
    audit(repo, "correction_requested", job["id"])
    return job


def retry_job(repo, job_id, reason):
    job = require(repo, job_id, "job")
    if job["state"] not in ("failed", "correction_requested"):
        raise RuleError("INVALID_STATE", "Only failed or correction tasks can be requeued.", 409)
    if not reason.strip():
        raise RuleError("REASON_REQUIRED", "Record why this task is being requeued.")
    result = repo.save({**job, "state": "queued", "error": None, "retry_reason": reason.strip()}, job["version"])
    audit(repo, "job_requeued", job_id)
    return result
