"""Classify the inbox emails that have no classification yet."""

import logging
import threading

from app.database.history import classified_gmail_ids
from app.providers.base import ProviderResponseError, ProviderUnavailableError
from app.schema.classification import ClassifyRequest
from app.services.classification_services import classify_and_save, select_provider
from app.services.gmail_reader import list_messages

logger = logging.getLogger(__name__)

# Two syncs at once would both classify the same new email.
_lock = threading.Lock()


class SyncInProgressError(Exception):
    pass


def sync_inbox(limit: int, provider_name: str | None = None) -> dict:
    if not _lock.acquire(blocking=False):
        raise SyncInProgressError("a sync is already running")
    try:
        return _sync(limit, provider_name)
    finally:
        _lock.release()


def _sync(limit: int, provider_name: str | None) -> dict:
    provider = select_provider(provider_name)  # fail before reading any mail
    known: set[str] = set()

    def skip(message_ids):
        known.update(classified_gmail_ids(message_ids))
        return known

    classified, failed, stopped = [], 0, None
    # Oldest first, so the newest email ends up at the top of the history.
    for message in reversed(list_messages(limit, skip)):
        message_id = message.pop("id")
        try:
            request = ClassifyRequest.model_validate(message)
            classified.append(classify_and_save(request, provider.name, message_id))
        except ProviderResponseError:
            failed += 1  # not saved, so the next sync tries it again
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
        "classified": classified,
        "already_classified": len(known),
        "failed": failed,
        "stopped": stopped,
    }
