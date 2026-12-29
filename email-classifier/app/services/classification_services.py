from app.config import LLM_PROVIDER
from app.database.history import save_classification
from app.providers.factory import get_provider
from app.schema.classification import ClassifyRequest
from app.schema.email import EmailInput
from app.services.review import get_review_status

# Created at import so a wrong LLM_PROVIDER stops the app at startup.
provider = get_provider(LLM_PROVIDER)


def classify_and_save(request: ClassifyRequest):
    email = request.model_dump()
    analysis = provider.classify(EmailInput(**email))
    return save_classification(
        **email,
        **analysis.model_dump(),
        review_status=get_review_status(analysis),
        provider=provider.name,
        model=provider.model,
    )