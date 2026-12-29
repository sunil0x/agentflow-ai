
from app.providers.ollama import OllamaProvider
from app.schema.email import EmailInput
from app.services.review import get_review_status

def main():

   
    email = EmailInput(
    sender="hr@company.com",
    recipient="student@gmail.com",
    subject="Interview Invitation",
    date="2026-12-24",
    body="Your application has been shortlisted."
)

    result = OllamaProvider().classify(email)

    print("\n========== EMAIL ANALYSIS ==========")

    print(f"Category: {result.category}")
    print(f"Priority: {result.priority}")
    print(f"Confidence: {result.confidence}")
    status = get_review_status(result)
    print("Review status:",status)
    print(f"Summary: {result.summary}")
    print(f"Suggested Reply: {result.suggested_reply}")


if __name__ == "__main__":
    main()
