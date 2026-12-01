import hashlib
import os
import secrets
import time
from fastapi import Request
from ..services.personalization import RuleError
from .secrets import get_admin_token


def owner(request: Request):
    token = request.cookies.get("bt_session", "")
    key = hashlib.sha256(token.encode()).hexdigest()
    session = request.app.state.repo.get(key) if token else None
    if not session or session["kind"] != "session" or session["expires_at"] < time.time():
        raise RuleError("SESSION_REQUIRED",
                        "Start a session to continue.", 401)
    return session["owner"]


def admin(request: Request):
    expected = get_admin_token()
    supplied = request.headers.get("authorization", "").removeprefix("Bearer ")
    if len(expected) < 32 or not secrets.compare_digest(supplied, expected):
        raise RuleError("UNAUTHORIZED", "Studio access is required.", 401)
    return True
