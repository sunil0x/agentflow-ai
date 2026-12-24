from classifier import classify_email

# Test dataset: 2 emails per category
test_emails = [
    {
        "id": 1,
        "category": "work",
        "email": """
        Subject: Technical Interview Invitation

        Dear Candidate,

        We are pleased to invite you for a technical interview
        scheduled for tomorrow at 10 AM.
        Please confirm your availability.
        """,
    },
    {
        "id": 2,
        "category": "work",
        "email": """
        Subject: Project Meeting

        Hello Team,

        We need to discuss the project deadline and current
        development progress. Please attend tomorrow's meeting.
        """,
    },
    {
        "id": 3,
        "category": "personal",
        "email": """
        Subject: Weekend Plan

        Hey,

        Are you free this Saturday? Let's meet for lunch
        and catch up.
        """,
    },
    {
        "id": 4,
        "category": "personal",
        "email": """
        Subject: Family Gathering

        Hi,

        We are planning a family gathering this Sunday.
        Hope you can join us!
        """,
    },
    {
        "id": 5,
        "category": "promotional",
        "email": """
        Subject: Special Shopping Offer

        Get 30% OFF on all products this weekend.
        Shop now and enjoy exclusive discounts!
        """,
    },
    {
        "id": 6,
        "category": "promotional",
        "email": """
        Subject: Weekly Newsletter

        Check out this week's latest products, trends,
        and special offers. Subscribe to our newsletter.
        """,
    },
    {
        "id": 7,
        "category": "spam",
        "email": """
        Subject: You Won a Prize!

        Congratulations! You have won $10,000.
        Click this suspicious link immediately to claim
        your prize. Limited time only!
        """,
    },
    {
        "id": 8,
        "category": "spam",
        "email": """
        Subject: Urgent Account Verification

        Your account will be permanently closed.
        Send your password and banking details immediately
        to avoid losing access.
        """,
    },
]


def run_tests():

    correct = 0
    total = len(test_emails)

    print(f"Starting evaluation of {total} emails...")

    for item in test_emails:

        result = classify_email(item["email"])

        actual = result.category
        expected = item["category"]

        is_correct = actual == expected

        if is_correct:
            correct += 1

        print(f"\nEmail ID: {item['id']}")
        print(f"Expected: {expected}")
        print(f"Predicted: {actual}")
        print(f"Result: {'PASS' if is_correct else 'FAIL'}")

        # Final summary - outside the for loop
        accuracy = (correct / total) * 100

        print("\n" + "=" * 40)
        print("FINAL TEST SUMMARY")
        print("=" * 40)

        print(f"Total emails: {total}")
        print(f"Correct: {correct}")
        print(f"Incorrect: {total - correct}")
        print(f"Accuracy: {accuracy:.2f}%")

        print("\nTest IDs:", [item["id"] for item in test_emails])


if __name__ == "__main__":
    run_tests()
