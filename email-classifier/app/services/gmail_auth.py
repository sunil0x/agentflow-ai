import logging

import requests
from cryptography.fernet import Fernet
from google.auth.exceptions import GoogleAuthError
from google_auth_oauthlib.flow import Flow
from oauthlib.oauth2 import OAuth2Error

from app import config
from app.database.gmail import save_account

logger = logging.getLogger(__name__)

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
PROFILE_URL = "https://gmail.googleapis.com/gmail/v1/users/me/profile"
TOKEN_URI = "https://oauth2.googleapis.com/token"


class GmailNotConfiguredError(Exception):
    pass


class GmailLoginError(Exception):
    pass


class GoogleRequestError(Exception):
    pass


# The login waiting for Google to call back. A restart loses it: just log in again.
_pending: dict[str, Flow] = {}


def get_cipher() -> Fernet:
    if not (
        config.GOOGLE_CLIENT_ID
        and config.GOOGLE_CLIENT_SECRET
        and config.GOOGLE_REDIRECT_URI
    ):
        raise GmailNotConfiguredError("set the GOOGLE_* values in .env")
    try:
        return Fernet(config.TOKEN_ENCRYPTION_KEY)
    except ValueError:
        raise GmailNotConfiguredError("TOKEN_ENCRYPTION_KEY is missing or invalid") from None


def start_login() -> str:
    """Return the Google page where the user allows read access."""
    get_cipher()  # fail now rather than after the user has signed in
    client = {
        "client_id": config.GOOGLE_CLIENT_ID,
        "client_secret": config.GOOGLE_CLIENT_SECRET,
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": TOKEN_URI,
    }
    flow = Flow.from_client_config(
        {"web": client}, scopes=SCOPES, redirect_uri=config.GOOGLE_REDIRECT_URI
    )
    # "offline" and "consent" make Google send a refresh token every time.
    url, state = flow.authorization_url(access_type="offline", prompt="consent")
    _pending.clear()
    _pending[state] = flow
    return url


def finish_login(state: str, code: str) -> str:
    """Exchange Google's code for tokens, save the refresh token, return the address."""
    cipher = get_cipher()
    flow = _pending.pop(state, None)
    if flow is None:
        raise GmailLoginError("unknown or expired login, start again")
    try:
        flow.fetch_token(code=code, timeout=30)
        response = flow.authorized_session().get(PROFILE_URL, timeout=30)
        response.raise_for_status()
        email = response.json()["emailAddress"]
    # oauthlib raises Warning when the granted scope differs from the requested one.
    except (OAuth2Error, GoogleAuthError, requests.RequestException, Warning) as error:
        logger.warning("gmail login failed: %s: %s", type(error).__name__, error)
        raise GoogleRequestError(
            "Google sign-in failed. Check the client secret and that the Gmail API is enabled"
        ) from error

    refresh_token = flow.credentials.refresh_token
    if not refresh_token:
        raise GoogleRequestError("Google did not return a refresh token, start again")
    save_account(email, cipher.encrypt(refresh_token.encode()))
    logger.info("gmail account connected")
    return email
