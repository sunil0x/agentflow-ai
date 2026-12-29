from app.schema.email import EmailAnalysis


def get_review_status(result: EmailAnalysis) -> str:
    if result.confidence >= 0.8:
        return "accepted"

    return "need_review"
