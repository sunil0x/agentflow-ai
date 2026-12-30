import secrets

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

from app.config import APP_API_KEY

# auto_error=False lets require_api_key decide what a missing header means.
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_api_key(key: str | None = Security(api_key_header)) -> None:
    """Raise 401 unless the request carries the configured key."""
    if not APP_API_KEY:
        return
    if key is None or not secrets.compare_digest(key.encode(), APP_API_KEY.encode()):
        raise HTTPException(401, "invalid or missing API key")