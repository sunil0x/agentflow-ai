
from classifier import classify_email,get_review_status


def main():

    sample_email = """
    Subject: Weekend Plan
    Hey! Are you free this Saturday? Let's catch up over lunch.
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
