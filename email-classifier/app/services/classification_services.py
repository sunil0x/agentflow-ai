from app.database.history import save_classification
from app.providers import ollama
from app.schema.classification import ClassifyRequest
from classifier import get_review_status
from schemas import EmailInput


def classify_and_save(request: ClassifyRequest):
    email = request.model_dump()
    analysis, provider, model = ollama.classify(EmailInput(**email))
    return save_classification(
        **email,
        **analysis.model_dump(),
        review_status=get_review_status(analysis),
        provider=provider,
        model=model,
    )