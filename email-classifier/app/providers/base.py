from abc import ABC, abstractmethod

from app.schema.email import EmailAnalysis, EmailInput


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
        return self._send(email)

    @abstractmethod
    def _send(self, email: EmailInput) -> EmailAnalysis:
        """Call the LLM and return its validated analysis."""
