"""Run the Gmail sync every few minutes while the server is running."""

import logging
import threading

from app.services.app_settings import get_settings
from app.services.gmail_sync import SYNC_ERRORS, SyncInProgressError, catch_up

logger = logging.getLogger(__name__)

RETRY_SECONDS = 60


class AutoSync:
    def __init__(self):
        self._wake = threading.Event()
        self._stopping = False

    def start(self) -> None:
        # A daemon thread never delays server shutdown.
        threading.Thread(target=self.run, name="auto-sync", daemon=True).start()

    def stop(self) -> None:
        self._stopping = True
        self._wake.set()

    def wake(self) -> None:
        """Read the settings again now, instead of after the current wait."""
        self._wake.set()

    def run(self) -> None:
        while True:
            # Cleared first, so a change made during a sync is not missed.
            self._wake.clear()
            if self._stopping:
                return
            self._wake.wait(self.run_once())

    def run_once(self) -> float | None:
        """Sync if it is turned on. Return the seconds to wait, or None if it is off."""
        try:
            minutes = get_settings().sync_interval_minutes
        except Exception as error:
            logger.warning("automatic sync can't read settings: %s", type(error).__name__)
            return RETRY_SECONDS
        if minutes is None:
            return None
        try:
            catch_up()
        except (*SYNC_ERRORS, SyncInProgressError) as error:
            logger.warning("automatic sync skipped: %s", error)
        except Exception as error:  # one failure must not end automatic sync
            logger.error("automatic sync failed: %s", type(error).__name__)
        return minutes * 60
