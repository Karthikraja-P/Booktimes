import json
import logging
import os
from fastapi.responses import JSONResponse
from ..services.personalization import RuleError
from ..repositories.records import Conflict
from ..services.images import MAX_BYTES
log = logging.getLogger("booktimes")


def register_http_handlers(app):
    @app.exception_handler(RuleError)
    async def rule_error(request, exc):
        return JSONResponse({"code": exc.code, "message": exc.message}, status_code=exc.status)

    @app.exception_handler(Conflict)
    async def conflict_error(request, exc):
        return JSONResponse({"code": "CONFLICT", "message": "This item changed. Refresh and try again."}, status_code=409)

    @app.middleware("http")
    async def boundaries(request, call_next):
        # State-changing browser requests must originate from our own frontend.
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            if request.url.path != "/api/payments/phonepe/webhook" and request.headers.get("origin") != os.getenv("APP_ORIGIN", "http://localhost:3001"):
                return JSONResponse({"message": "Request origin is not allowed."}, status_code=403)
            if request.headers.get("content-length", "0").isdigit() and int(request.headers.get("content-length", "0")) > MAX_BYTES + 65536:
                return JSONResponse({"message": "Choose a file under 4 MB."}, status_code=413)
        try:
            response = await call_next(request)
        except Exception:
            # No raw exceptions, photos, tokens or payloads in logs/responses.
            log.error(json.dumps(
                {"event": "request_failed", "method": request.method}))
            return JSONResponse({"message": "Something went wrong. Please try again."}, status_code=500)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response
