"""Classify the inbox emails that have no classification yet."""

import logging
import threading
from datetime import datetime, timedelta, timezone

from app.database.gmail import (
    get_account,
    record_failure,
    save_sync_result,
    save_synced_at,
)
from app.database.history import classified_gmail_ids
from app.providers.base import ProviderResponseError, ProviderUnavailableError
from app.schema.classification import ClassifyRequest
from app.services.classification_services import classify_and_save, select_provider
from app.services.gmail_auth import GmailNotConfiguredError, GoogleRequestError
from app.services.gmail_reader import (
    GmailNotConnectedError,
    GmailUnavailableError,
    list_messages,
)

logger = logging.getLogger(__name__)

# Their messages are written by us and hold no email content.
SYNC_ERRORS = (
    GmailNotConfiguredError,
    GmailNotConnectedError,
    GmailUnavailableError,
    GoogleRequestError,
    ProviderUnavailableError,
)

# The first automatic sync has no earlier one to continue from.
FIRST_RUN_LIMIT = 50
# Look back a little further than needed, so failed emails are tried again for a day.
OVERLAP = timedelta(days=1)

# Two syncs at once would both classify the same new email.
_lock = threading.Lock()


class SyncInProgressError(Exception):
    pass


def sync_inbox(
    limit: int, provider_name: str | None = None, since: datetime | None = None
) -> dict:
    """Classify the new emails among the newest `limit`, or among all after `since`."""
    if not _lock.acquire(blocking=False):
        raise SyncInProgressError("a sync is already running")
    try:
        result = _sync(limit, provider_name, since)
        save_sync_result(result["stopped"])
        return result
    except SYNC_ERRORS as error:
        save_sync_result(str(error))
        raise
    finally:
        _lock.release()


def is_syncing() -> bool:
    return _lock.locked()


def catch_up() -> None:
    """Classify every email that arrived since the last complete catch-up."""
    started = datetime.now(timezone.utc)
    account = get_account()
    last = account["synced_at"] if account else None

    result = sync_inbox(FIRST_RUN_LIMIT, since=last - OVERLAP if last else None)

    # After an early stop, keep the old time so the next run covers the rest.
    if account and result["stopped"] is None:
        save_synced_at(account["email"], started)


def _sync(limit: int, provider_name: str | None, since: datetime | None) -> dict:
    provider = select_provider(provider_name)  # fail before reading any mail
    known: set[str] = set()

    def skip(message_ids):
        known.update(classified_gmail_ids(message_ids))
        return known

    classified, failed, stopped = [], 0, None
    # Oldest first: if a sync stops early, those would be the first to drop out of
    # the newest `limit` emails.
    for message in reversed(list_messages(limit, skip, since)):
        message_id = message.pop("id")
        try:
            request = ClassifyRequest.model_validate(message)
            classified.append(classify_and_save(request, provider.name, message_id))
        except ProviderResponseError as error:
            failed += 1  # not saved, so the next sync tries it again
            record_failure(message_id, provider.name, str(error))
        except ProviderUnavailableError as error:
            if not classified:
                raise
            stopped = str(error)
            break

    logger.info(
        "gmail sync: classified=%d already_classified=%d failed=%d",
        len(classified),
        len(known),
        failed,
    )
    return {
        "classified": classified[::-1],  # newest first, like the history
        "already_classified": len(known),
        "failed": failed,
        "stopped": stopped,
    }
