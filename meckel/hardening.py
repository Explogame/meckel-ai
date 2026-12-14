"""P0 hardening: PHI-safe request logging + env-gated clinician access control."""
from __future__ import annotations

import hmac
import json
import logging
import os
import time
import uuid

PROTECTED_PREFIXES = ("/api/quality", "/api/predict", "/api/reviews", "/api/report", "/api/bone/analyze")

_log = logging.getLogger("meckel.request")


def _configure_logging() -> None:
    if _log.handlers:
        return
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    _log.addHandler(handler)
    _log.setLevel(logging.INFO)
    _log.propagate = False


def install_hardening(app) -> None:
    from starlette.responses import JSONResponse

    _configure_logging()
    token = os.environ.get("MECKEL_ACCESS_TOKEN", "")
    if not token:
        _log.warning(json.dumps({"event": "auth_disabled", "detail": "MECKEL_ACCESS_TOKEN unset; demo mode open"}))
    dsn = os.environ.get("SENTRY_DSN", "")
    if dsn:
        try:
            import sentry_sdk
            sentry_sdk.init(dsn=dsn, traces_sample_rate=0.0)
        except Exception:
            _log.warning(json.dumps({"event": "sentry_init_failed"}))

    @app.middleware("http")
    async def hardening_middleware(request, call_next):
        rid = uuid.uuid4().hex[:12]
        start = time.perf_counter()
        path = request.url.path
        if token and path.startswith(PROTECTED_PREFIXES):
            supplied = request.headers.get("x-meckel-token", "")
            if not supplied:
                auth = request.headers.get("authorization", "")
                if auth.lower().startswith("bearer "):
                    supplied = auth[7:].strip()
            if not hmac.compare_digest(supplied, token):
                return JSONResponse(
                    {"error": "unauthorized", "detail": "Clinician access token required."},
                    status_code=401,
                )
        try:
            response = await call_next(request)
        except Exception as exc:
            _log.error(json.dumps({
                "event": "request_error", "request_id": rid,
                "method": request.method, "path": path, "error": type(exc).__name__,
            }))
            raise
        _log.info(json.dumps({
            "event": "request", "request_id": rid, "method": request.method,
            "path": path, "status": response.status_code,
            "duration_ms": round((time.perf_counter() - start) * 1000, 1),
        }))
        response.headers["X-Request-ID"] = rid
        return response
