from classifier import MODEL, classify_email
from schemas import EmailInput

PROVIDER = "ollama"


def classify(email: EmailInput):
    return classify_email(email), PROVIDER, MODEL