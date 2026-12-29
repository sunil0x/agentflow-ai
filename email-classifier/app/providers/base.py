import logging
import time
from abc import ABC, abstractmethod

from app.schema.email import EmailAnalysis, EmailInput

logger = logging.getLogger(__name__)


class ProviderUnavailableError(Exception):
    """The provider could not be reached."""


class ProviderResponseError(Exception):
    """The provider answered with an error or unusable output."""


class LLMProvider(ABC):
    name: str
    model: str

    def classify(self, email: EmailInput) -> EmailAnalysis:
        if not email.body.strip():
            raise ValueError("Email content cannot be empty.")

        start = time.perf_counter()
        try:
            result = self._send(email)
        except (ProviderUnavailableError, ProviderResponseError) as error:
            # Log only the cause's type and status: its message can quote the email.
            cause = error.__cause__
            status = getattr(cause, "status_code", None) or getattr(
                getattr(cause, "response", None), "status_code", None
            )
            logger.warning(
                "%s/%s failed after %.1fs: %s (cause=%s, status=%s)",
                self.name,
                self.model,
                time.perf_counter() - start,
                error,
                type(cause).__name__ if cause else None,
                status,
            )
            raise
        logger.info(
            "%s/%s answered in %.1fs", self.name, self.model, time.perf_counter() - start
        )
        return result

    @abstractmethod
    def _send(self, email: EmailInput) -> EmailAnalysis:
        """Call the LLM and return its validated analysis."""
