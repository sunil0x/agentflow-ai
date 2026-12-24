
from classifier import classify_email,get_review_status
from schemas import EmailInput

def main():

   
    email = EmailInput(
    sender="hr@company.com",
    recipient="student@gmail.com",
    subject="Interview Invitation",
    date="2026-12-24",
    body="Your application has been shortlisted."
)

    result = classify_email(email)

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
