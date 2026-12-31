from app.config import REVIEW_THRESHOLD
from app.schema.email import EmailAnalysis


def get_review_status(result: EmailAnalysis, threshold: float = REVIEW_THRESHOLD) -> str:
    if result.confidence >= threshold:
        return "accepted"

    return "need_review"
