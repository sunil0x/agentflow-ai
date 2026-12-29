from app.config import REVIEW_THRESHOLD
from app.schema.email import EmailAnalysis


def get_review_status(result: EmailAnalysis) -> str:
    if result.confidence >= REVIEW_THRESHOLD:
        return "accepted"

    return "need_review"
