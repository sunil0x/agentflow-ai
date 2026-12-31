from contextlib import contextmanager

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse

from app.database.gmail import get_account
from app.providers.base import ProviderUnavailableError
from app.schema.classification import GmailMessage, ProviderName, SyncResult
from app.schema.dashboard import SyncStatus
from app.security.access import require_api_key
from app.services.app_settings import get_settings
from app.services.gmail_auth import (
    DASHBOARD_PREFIX,
    GmailLoginError,
    GmailNotConfiguredError,
    GoogleRequestError,
    disconnect,
    finish_login,
    start_login,
)
from app.services.gmail_reader import (
    GmailNotConnectedError,
    GmailUnavailableError,
    list_messages,
)
from app.services.gmail_sync import SyncInProgressError, is_syncing, sync_inbox

router = APIRouter(prefix="/auth/google", tags=["gmail"])
messages_router = APIRouter(prefix="/gmail", tags=["gmail"])

GMAIL_PAGE = "/app/settings/gmail"


@contextmanager
def inbox_errors():
    try:
        yield
    except (GmailNotConnectedError, SyncInProgressError) as error:
        raise HTTPException(409, str(error))
    except GoogleRequestError as error:
        raise HTTPException(502, str(error))
    except (GmailNotConfiguredError, GmailUnavailableError, ProviderUnavailableError) as error:
        raise HTTPException(503, str(error))


@messages_router.get("/messages", response_model=list[GmailMessage])
def messages(limit: int = Query(5, ge=1, le=20)):
    with inbox_errors():
        return list_messages(limit)


@messages_router.post("/sync", response_model=SyncResult)
def sync(limit: int = Query(10, ge=1, le=50), provider: ProviderName | None = None):
    with inbox_errors():
        return sync_inbox(limit, provider)


@messages_router.get("/sync-status", response_model=SyncStatus)
def sync_status():
    account = get_account()
    return {
        "connected": account is not None,
        "email": account and account["email"],
        "running": is_syncing(),
        "last_sync_at": account and account["last_sync_at"],
        "last_error": account and account["last_sync_error"],
        "interval_minutes": get_settings().sync_interval_minutes,
    }


@router.get("/login", dependencies=[Depends(require_api_key)])
def login(from_dashboard: bool = False):
    try:
        return {"auth_url": start_login(from_dashboard)}
    except GmailNotConfiguredError as error:
        raise HTTPException(503, str(error))


# Google redirects the browser here, so it can't send the API key.
# The one-time state value protects this route instead.
@router.get("/callback")
def callback(state: str, code: str | None = None):
    try:
        result = _finish_callback(state, code)
    except HTTPException as error:
        if not state.startswith(DASHBOARD_PREFIX):
            raise
        outcome = {400: "expired" if code else "cancelled"}.get(error.status_code, "failed")
        return RedirectResponse(f"{GMAIL_PAGE}?gmail={outcome}", 303)
    if state.startswith(DASHBOARD_PREFIX):
        return RedirectResponse(f"{GMAIL_PAGE}?gmail=connected", 303)
    return result


def _finish_callback(state: str, code: str | None):
    if code is None:
        raise HTTPException(400, "Google sign-in was cancelled")
    try:
        return {"connected": True, "email": finish_login(state, code)}
    except GmailNotConfiguredError as error:
        raise HTTPException(503, str(error))
    except GmailLoginError as error:
        raise HTTPException(400, str(error))
    except GoogleRequestError as error:
        raise HTTPException(502, str(error))


@router.delete("", dependencies=[Depends(require_api_key)])
def disconnect_gmail():
    return {"revoked": disconnect()}


@router.get("/status", dependencies=[Depends(require_api_key)])
def status():
    account = get_account()
    return {"connected": account is not None, "email": account and account["email"]}
