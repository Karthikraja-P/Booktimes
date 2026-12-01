"""Customer credentials and revocable sessions; separate from studio access."""
import hashlib
import re
import secrets
import time
from .personalization import RuleError, record
from ..repositories.records import Conflict

ITERATIONS = 600000
SESSION_SECONDS = 7 * 86400


def normalize_email(value):
    value = value.strip().lower()
    if len(value) > 254 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
        raise RuleError("INVALID_EMAIL", "Enter a valid email address.")
    return value


def account_key(email):
    return "account_" + hashlib.sha256(email.encode()).hexdigest()


def hash_password(password, salt=None):
    if not 12 <= len(password) <= 128:
        raise RuleError("INVALID_PASSWORD", "Use a password with 12-128 characters.")
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), ITERATIONS).hex()
    return f"pbkdf2_sha256${ITERATIONS}${salt}${digest}"


def verify_password(password, encoded):
    try:
        algorithm, iterations, salt, expected = encoded.split("$")
        if algorithm != "pbkdf2_sha256" or int(iterations) != ITERATIONS:
            return False
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), int(iterations)).hex()
        return secrets.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def throttle(repo, key, limit=10):
    now = time.time()
    key = "auth_limit_" + hashlib.sha256(key.encode()).hexdigest()
    for _ in range(4):
        old = repo.get(key)
        current = old if old and old["expires_at"] > now else None
        if current and current["count"] >= limit:
            raise RuleError("AUTH_RATE_LIMIT", "Too many attempts. Try again in 15 minutes.", 429)
        item = {**(old or record("auth_limit", "system")), "id": key, "count": (current["count"] if current else 0) + 1, "expires_at": current["expires_at"] if current else now + 900}
        try:
            repo.save(item, old["version"] if old else None)
            return
        except Conflict:
            continue
    raise RuleError("AUTH_RATE_LIMIT", "Please wait before trying again.", 429)


def session(repo, token):
    item = repo.get(hashlib.sha256(token.encode()).hexdigest()) if token else None
    return item if item and item["kind"] == "session" and item["expires_at"] > time.time() else None


def current_account(repo, active):
    account = repo.get(active.get("account_id", "")) if active and active.get("account_id") else None
    return account if account and account["kind"] == "account" and account["owner"] == active["owner"] else None


def public_account(account):
    return {"name": account["name"], "email": account["email"], "email_verified": False} if account else None


def new_session(repo, account):
    token = secrets.token_urlsafe(32)
    item = record("session", account["owner"], account_id=account["id"], expires_at=time.time() + SESSION_SECONDS)
    item["id"] = hashlib.sha256(token.encode()).hexdigest()
    repo.save(item)
    return token


def register(repo, name, email, password, guest=None, *, mobile=""):
    email = normalize_email(email)
    throttle(repo, "email:" + email)
    mobile = re.sub(r"[\s()\-]", "", mobile)
    if re.fullmatch(r"[6-9][0-9]{9}", mobile):
        mobile = "+91" + mobile
    if not re.fullmatch(r"\+[1-9][0-9]{7,14}", mobile):
        raise RuleError("INVALID_MOBILE", "Enter a 10-digit Indian mobile number or an international number with its +country code.")
    name = re.sub(r"\s+", " ", name).strip()
    if not 1 <= len(name) <= 100 or any(ord(c) < 32 for c in name):
        raise RuleError("INVALID_NAME", "Enter your name (1-100 characters).")
    encoded = hash_password(password)
    if repo.get(account_key(email)):
        raise RuleError("ACCOUNT_EXISTS", "An account already uses this email. Please sign in.", 409)
    if current_account(repo, guest):
        raise RuleError("ALREADY_SIGNED_IN", "Sign out before creating another account.", 409)
    account_owner = guest["owner"] if guest else secrets.token_hex(16)
    # A guest owner can be attached to only one account, even during concurrent registration.
    claim_id = "account_owner_" + account_owner
    try:
        repo.save({**record("account_owner", account_owner), "id": claim_id})
    except Conflict:
        account_owner = secrets.token_hex(16)
        claim_id = "account_owner_" + account_owner
        repo.save({**record("account_owner", account_owner), "id": claim_id})
    account = {**record("account", account_owner), "id": account_key(email), "name": name, "email": email, "mobile": mobile, "password_hash": encoded}
    try:
        account = repo.save(account)
    except Conflict:
        repo.delete(claim_id)
        raise RuleError("ACCOUNT_EXISTS", "An account already uses this email. Please sign in.", 409)
    # Rotate all existing guest sessions before granting account access.
    for old in repo.list("session", account_owner):
        repo.delete(old["id"])
    return account, new_session(repo, account)


def login(repo, email, password, previous=None):
    email = normalize_email(email)
    throttle(repo, "email:" + email)
    account = repo.get(account_key(email))
    # Unknown emails still perform the password derivation to avoid a fast negative path.
    encoded = account["password_hash"] if account else f"pbkdf2_sha256${ITERATIONS}${'00'*16}${'00'*32}"
    valid = verify_password(password, encoded)
    if not account or not valid:
        raise RuleError("INVALID_CREDENTIALS", "Email or password is incorrect.", 401)
    if previous:
        repo.delete(previous["id"])
    return account, new_session(repo, account)
