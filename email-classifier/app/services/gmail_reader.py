"""Read the connected account's inbox. Read-only."""

import logging
from collections.abc import Callable
from datetime import datetime

import requests
from cryptography.fernet import InvalidToken
from google.auth.exceptions import GoogleAuthError, RefreshError
from google.auth.transport.requests import AuthorizedSession
from google.oauth2.credentials import Credentials

from app import config
from app.database.gmail import get_account
from app.services.email_parser import parse_message
from app.services.gmail_auth import SCOPES, TOKEN_URI, GoogleRequestError, get_cipher

logger = logging.getLogger(__name__)

MESSAGES_URL = "https://gmail.googleapis.com/gmail/v1/users/me/messages"


class GmailNotConnectedError(Exception):
    pass


class GmailUnavailableError(Exception):
    pass


def _credentials() -> Credentials:
    cipher = get_cipher()
    account = get_account()
    if account is None:
        raise GmailNotConnectedError("Gmail is not connected, start at /auth/google/login")
    try:
        refresh_token = cipher.decrypt(bytes(account["refresh_token"])).decode()
    except InvalidToken:
        raise GmailNotConnectedError(
            "the saved token can't be decrypted, connect Gmail again"
        ) from None
    return Credentials(
        None,
        refresh_token=refresh_token,
        token_uri=TOKEN_URI,
        client_id=config.GOOGLE_CLIENT_ID,
        client_secret=config.GOOGLE_CLIENT_SECRET,
        scopes=SCOPES,
    )


def _list_ids(session, limit: int, since: datetime | None) -> list[str]:
    params = {"maxResults": limit, "labelIds": "INBOX"}
    if since:
        params |= {"maxResults": 500, "q": f"after:{int(since.timestamp())}"}

    ids = []
    while True:
        response = session.get(MESSAGES_URL, params=params, timeout=30)
        response.raise_for_status()
        page = response.json()
        ids += [item["id"] for item in page.get("messages", [])]
        if since is None or "nextPageToken" not in page:
            return ids
        params = {**params, "pageToken": page["nextPageToken"]}


def list_messages(
    limit: int,
    skip: Callable[[list[str]], set[str]] | None = None,
    since: datetime | None = None,
) -> list[dict]:
    """Return the newest `limit` inbox messages, or all of them after `since`.

    The newest comes first. `skip` gets the listed ids and returns those that need
    not be downloaded.
    """
    try:
        with AuthorizedSession(_credentials()) as session:
            ids = _list_ids(session, limit, since)
            skipped = skip(ids) if skip and ids else set()

            messages = []
            for message_id in ids:
                if message_id in skipped:
                    continue
                response = session.get(
                    f"{MESSAGES_URL}/{message_id}", params={"format": "full"}, timeout=30
                )
                if response.status_code == 404:  # deleted since it was listed
                    continue
                response.raise_for_status()
                messages.append(parse_message(response.json()))
            return messages
    except RefreshError as error:
        logger.warning("gmail token refresh failed (retryable=%s)", error.retryable)
        if error.retryable:
            raise GmailUnavailableError("Gmail is unavailable") from error
        raise GmailNotConnectedError(
            "Google no longer accepts the saved token, connect Gmail again"
        ) from error
    except requests.HTTPError as error:
        logger.warning("gmail request failed: status %s", error.response.status_code)
        raise GoogleRequestError("Gmail rejected the request") from error
    except (GoogleAuthError, requests.RequestException) as error:
        logger.warning("gmail unreachable: %s", type(error).__name__)
        raise GmailUnavailableError("Gmail is unavailable") from error
