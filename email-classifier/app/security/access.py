import hashlib
import hmac
import secrets
import time

from fastapi import HTTPException, Request, Security
from fastapi.security import APIKeyHeader

from app.config import APP_API_KEY

SESSION_COOKIE = "agentflow_session"
SESSION_SECONDS = 7 * 24 * 60 * 60

# auto_error=False lets require_api_key decide what a missing header means.
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def is_valid_key(key: str) -> bool:
    return secrets.compare_digest(key.encode(), APP_API_KEY.encode())


def _signature(expires: str) -> str:
    message = f"{SESSION_COOKIE}:{expires}".encode()
    return hmac.new(APP_API_KEY.encode(), message, hashlib.sha256).hexdigest()


def create_session() -> str:
    """Return a cookie value that proves sign-in without containing the key."""
    expires = str(int(time.time()) + SESSION_SECONDS)
    return f"{expires}.{_signature(expires)}"


def is_valid_session(cookie: str | None) -> bool:
    expires, _, signature = (cookie or "").partition(".")
    if not secrets.compare_digest(signature.encode(), _signature(expires).encode()):
        return False
    return int(expires) > time.time()


def require_api_key(
    request: Request, key: str | None = Security(api_key_header)
) -> None:
    """Raise 401 unless the request carries the configured key or a dashboard session."""
    if not APP_API_KEY:
        return
    if key is not None:
        if is_valid_key(key):
            return
    elif is_valid_session(request.cookies.get(SESSION_COOKIE)):
        # Browsers send cookies by themselves. Another site can't add this header, so
        # it can't change anything on the user's behalf.
        if request.method == "GET" or "x-dashboard" in request.headers:
            return
        raise HTTPException(403, "missing X-Dashboard header")
    raise HTTPException(401, "invalid or missing API key")
