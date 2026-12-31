"""Run the Gmail sync every few minutes while the server is running."""

import logging
import threading

from app.services.gmail_sync import SYNC_ERRORS, SyncInProgressError, catch_up

logger = logging.getLogger(__name__)


def run_periodically(stop: threading.Event, interval_seconds: float) -> None:
    """Sync now, then after every interval, until `stop` is set."""
    while not stop.is_set():
        try:
            catch_up()
        except (*SYNC_ERRORS, SyncInProgressError) as error:
            logger.warning("automatic sync skipped: %s", error)
        except Exception as error:  # one failure must not end automatic sync
            logger.error("automatic sync failed: %s", type(error).__name__)
        stop.wait(interval_seconds)


def start_auto_sync(interval_minutes: float) -> threading.Event:
    """Start syncing in the background. Set the returned event to stop."""
    stop = threading.Event()
    threading.Thread(
        target=run_periodically,
        args=(stop, interval_minutes * 60),
        name="auto-sync",
        daemon=True,  # never delays server shutdown
    ).start()
    logger.info("automatic sync every %g minutes", interval_minutes)
    return stop
