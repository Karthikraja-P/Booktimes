"""Business rules independent of HTTP, AWS and image providers."""
import time
import re
from uuid import uuid4
from .catalog import get_book
from ..repositories.records import Conflict


class RuleError(Exception):
    def __init__(self, code, message, status=422):
        self.code, self.message, self.status = code, message, status
        super().__init__(message)


def record(kind, owner, **fields):
    return {"id": uuid4().hex, "kind": kind, "owner": owner, "created_at": time.time(), **fields}


def owned(repo, key, owner, kind=None):
    item = repo.get(key)
    if not item or item["owner"] != owner or (kind and item["kind"] != kind):
        raise RuleError("NOT_FOUND", "This item is unavailable.", 404)
    return item


def create_draft(repo, owner, payload):
    book = get_book(payload.get("book_id"), repo)
    if not book or not book["available"]:
        raise RuleError("BOOK_UNAVAILABLE",
                        "This book is not ready for personalization.")
    name = re.sub(r"\s+", " ", str(payload.get("name", ""))).strip()
    if not 1 <= len(name) <= 50 or any(ord(c) < 32 or c in "<>" for c in name):
        raise RuleError(
            "INVALID_NAME", "Enter a child’s name of 1–50 characters.")
    if payload.get("language") not in book["languages"]:
        raise RuleError("INVALID_LANGUAGE", "Choose an available language.")
    if payload.get("style") not in book["styles"]:
        raise RuleError("INVALID_STYLE",
                        "Choose an available illustration style.")
    if payload.get("pronouns") not in ("he", "she", "they"):
        raise RuleError("INVALID_PRONOUNS", "Choose the story’s pronouns.")
    if payload.get("consent") is not True:
        raise RuleError("CONSENT_REQUIRED",
                        "Parent or guardian authorization is required.")
    photo = owned(repo, payload.get("photo_id", ""), owner, "asset")
    if photo.get("purpose") != "reference":
        raise RuleError("INVALID_PHOTO", "Upload a reference photo first.")
    dedication = str(payload.get("dedication", "")).strip()
    if len(dedication) > 400:
        raise RuleError("INVALID_DEDICATION",
                        "Keep your dedication within 400 characters.")
    return repo.save(record("draft", owner, book_id=book["id"], name=name, language=payload["language"], style=payload["style"], pronouns=payload["pronouns"], dedication=dedication, photo_id=photo["id"], consent_at=time.time(), state="draft", identity_id=None))


def request_identity(repo, owner, draft_id):
    draft = owned(repo, draft_id, owner, "draft")
    if draft["state"] == "identity_approved":
        raise RuleError("ALREADY_APPROVED",
                        "Your character is already approved.", 409)
    # Stable ID deduplicates double clicks and concurrent requests across processes.
    job_id = "identity_" + draft_id
    existing = repo.get(job_id)
    if existing:
        return existing
    if len(repo.list("job", owner)) >= 5:
        raise RuleError(
            "PREVIEW_LIMIT", "Your preview limit has been reached. Contact the studio.", 429)
    job = record("job", owner, draft_id=draft_id, state="queued",
                 stage="identity", attempts=0, output_id=None, error=None)
    job["id"] = job_id
    try:
        return repo.save(job)
    except Conflict:
        return repo.get(job_id)


def approve_identity(repo, owner, draft_id, asset_id):
    draft = owned(repo, draft_id, owner, "draft")
    job = repo.get("identity_" + draft_id)
    if not job or job["state"] != "completed" or job["output_id"] != asset_id:
        raise RuleError("REVISION_MISMATCH",
                        "Approve the latest completed character preview.", 409)
    owned(repo, asset_id, owner, "asset")
    if draft["state"] == "identity_approved" and draft["identity_id"] == asset_id:
        return draft
    return repo.save({**draft, "state": "identity_approved", "identity_id": asset_id, "approved_at": time.time()}, draft["version"])


def claim_job(repo):
    now = time.time()
    for job in sorted(repo.list("job"), key=lambda j: j["created_at"]):
        if job["state"] != "queued" and not (job["state"] == "processing" and job.get("lease_until", 0) < now):
            continue
        if job["attempts"] >= 3:
            try:
                repo.save({**job, "state": "failed",
                          "error": "PREVIEW_RETRY_LIMIT"}, job["version"])
            except Conflict:
                pass
            continue
        try:
            return repo.save({**job, "state": "processing", "attempts": job["attempts"] + 1, "lease_until": now + 900}, job["version"])
        except Conflict:
            continue
    return None
