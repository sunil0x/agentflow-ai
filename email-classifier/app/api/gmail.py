from fastapi import APIRouter, Depends, HTTPException

from app.database.gmail import get_account
from app.security.access import require_api_key
from app.services.gmail_auth import (
    GmailLoginError,
    GmailNotConfiguredError,
    GoogleRequestError,
    finish_login,
    start_login,
)

router = APIRouter(prefix="/auth/google", tags=["gmail"])


@router.get("/login", dependencies=[Depends(require_api_key)])
def login():
    try:
        return {"auth_url": start_login()}
    except GmailNotConfiguredError as error:
        raise HTTPException(503, str(error))


# Google redirects the browser here, so it can't send the API key.
# The one-time state value protects this route instead.
@router.get("/callback")
def callback(state: str, code: str | None = None):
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


@router.get("/status", dependencies=[Depends(require_api_key)])
def status():
    account = get_account()
    return {"connected": account is not None, "email": account and account["email"]}
