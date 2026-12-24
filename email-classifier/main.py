
from classifier import classify_email,get_review_status


def main():

    sample_email = """
    Dear Applicant, your application has been shortlisted.
    We would like to invite you for a technical interview next Monday at 10 AM.
    """

    result = classify_email(sample_email)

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
