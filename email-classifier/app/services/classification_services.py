import logging

from app.config import LLM_PROVIDER
from app.database.history import save_classification
from app.providers.base import LLMProvider, ProviderUnavailableError
from app.providers.factory import get_provider
from app.schema.classification import ClassifyRequest
from app.schema.email import EmailInput
from app.services.review import get_review_status

# Created at import so a wrong LLM_PROVIDER stops the app at startup.
provider = get_provider(LLM_PROVIDER)

logger = logging.getLogger(__name__)


def select_provider(name: str | None) -> LLMProvider:
    """Return the default provider, or the requested one."""
    if name is None or name == provider.name:
        return provider
    try:
        return get_provider(name)
    except ValueError as error:
        raise ProviderUnavailableError(f"{name} is not configured") from error


def classify_and_save(
    request: ClassifyRequest,
    provider_name: str | None = None,
    gmail_message_id: str | None = None,
):
    selected = select_provider(provider_name)
    email = request.model_dump()
    analysis = selected.classify(EmailInput(**email))
    saved = save_classification(
        **email,
        **analysis.model_dump(),
        review_status=get_review_status(analysis),
        provider=selected.name,
        model=selected.model,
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