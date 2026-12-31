import logging
import time

from app.config import LLM_PROVIDER
from app.database.emails import get_email, replace_prediction
from app.database.history import save_classification
from app.providers.base import LLMProvider, ProviderUnavailableError
from app.providers.factory import get_provider
from app.schema.classification import ClassifyRequest
from app.schema.email import EmailInput
from app.services.app_settings import get_settings
from app.services.review import get_review_status

# Created at import so a wrong LLM_PROVIDER stops the app at startup.
provider = get_provider(LLM_PROVIDER)

logger = logging.getLogger(__name__)


def select_provider(name: str | None) -> LLMProvider:
    """Return the requested provider, or the default one from the settings."""
    name = name or get_settings().default_provider
    if name == provider.name:
        return provider
    try:
        return get_provider(name)
    except ValueError as error:
        raise ProviderUnavailableError(f"{name} is not configured") from error


def _analyze(selected: LLMProvider, email: dict) -> dict:
    """Classify the email and return the prediction's columns."""
    start = time.perf_counter()
    analysis = selected.classify(EmailInput(**email))
    return {
        **analysis.model_dump(),
        "review_status": get_review_status(analysis, get_settings().review_threshold),
        "provider": selected.name,
        "model": selected.model,
        "latency_ms": round((time.perf_counter() - start) * 1000),
    }


def classify_and_save(
    request: ClassifyRequest,
    provider_name: str | None = None,
    gmail_message_id: str | None = None,
):
    selected = select_provider(provider_name)
    email = request.model_dump()
    saved = save_classification(
        **email,
        **_analyze(selected, email),
        gmail_message_id=gmail_message_id,
    )
    logger.info(
        "saved classification id=%s category=%s priority=%s review_status=%s",
        saved["id"],
        saved["category"],
        saved["priority"],
        saved["review_status"],
    )
    return saved


def reclassify(email_id: int, provider_name: str | None = None):
    """Classify a saved email again. Return the updated row, or None if missing."""
    email = get_email(email_id)
    if email is None:
        return None
    selected = select_provider(provider_name)
    fields = {name: email[name] for name in EmailInput.model_fields}
    updated = replace_prediction(email_id, **_analyze(selected, fields))
    logger.info("reclassified id=%s with %s", email_id, selected.name)
    return updated
