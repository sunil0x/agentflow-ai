
from classifier import classify_email

test_emails = [

    # WORK EMAILS (1-10)
    {
        "id": 1,
        "category": "work",
        "email": "Dear Applicant, your application has been shortlisted. We would like to invite you for a technical interview next Monday at 10 AM."
    },
    {
        "id": 2,
        "category": "work",
        "email": "Hello team, our weekly project meeting has been scheduled for Thursday. Please prepare your progress updates."
    },
    {
        "id": 3,
        "category": "work",
        "email": "Dear Student, your assignment submission deadline is Friday. Please upload your completed work through the university portal."
    },
    {
        "id": 4,
        "category": "work",
        "email": "Hi, I have reviewed the software proposal. Could you revise the estimated project cost and send me the updated version?"
    },
    {
        "id": 5,
        "category": "work",
        "email": "Your internship application has been received. Our recruitment team will contact you after reviewing your qualifications."
    },
    {
        "id": 6,
        "category": "work",
        "email": "Dear Manager, attached is the monthly sales report. Please review the figures before tomorrow's management meeting."
    },
    {
        "id": 7,
        "category": "work",
        "email": "Hello, the client has requested a demonstration of our application. Please confirm your availability for Wednesday."
    },
    {
        "id": 8,
        "category": "work",
        "email": "Your university examination schedule has been published. Please check the student portal for your examination dates."
    },
    {
        "id": 9,
        "category": "work",
        "email": "Dear Colleague, please review the attached research paper draft and share your feedback before submission."
    },
    {
        "id": 10,
        "category": "work",
        "email": "The company has updated its employee leave policy. Please read the attached document for the revised procedures."
    },

    # PERSONAL EMAILS (11-20)
    {
        "id": 11,
        "category": "personal",
        "email": "Hey! Are you free this Saturday? We are planning to meet at the coffee shop."
    },
    {
        "id": 12,
        "category": "personal",
        "email": "Dear cousin, we are having a family gathering this Sunday. It would be great if you could join us."
    },
    {
        "id": 13,
        "category": "personal",
        "email": "Hi Mom, I reached home safely. Thank you for checking on me."
    },
    {
        "id": 14,
        "category": "personal",
        "email": "Happy birthday! Wishing you a wonderful year ahead. Hope we can celebrate together soon."
    },
    {
        "id": 15,
        "category": "personal",
        "email": "Hey, I watched the movie you recommended yesterday. I really enjoyed it!"
    },
    {
        "id": 16,
        "category": "personal",
        "email": "Would you like to come over for dinner tomorrow evening? We haven't caught up in a while."
    },
    {
        "id": 17,
        "category": "personal",
        "email": "I found your notebook at my house. Let me know when you can collect it."
    },
    {
        "id": 18,
        "category": "personal",
        "email": "Congratulations on your graduation! Your hard work finally paid off."
    },
    {
        "id": 19,
        "category": "personal",
        "email": "Just wanted to check how you are doing. Hope everything is going well."
    },
    {
        "id": 20,
        "category": "personal",
        "email": "Our hiking plan is confirmed for next weekend. Don't forget to bring your camera!"
    },

    # PROMOTIONAL EMAILS (21-30)
    {
        "id": 21,
        "category": "promotional",
        "email": "Limited-time offer! Get 30% off all products in our online store this weekend."
    },
    {
        "id": 22,
        "category": "promotional",
        "email": "Subscribe to our weekly newsletter to receive the latest technology news, product updates, and special offers."
    },
    {
        "id": 23,
        "category": "promotional",
        "email": "Our summer collection has arrived! Explore the latest fashion trends and discover new arrivals."
    },
    {
        "id": 24,
        "category": "promotional",
        "email": "Thank you for being our customer. Enjoy an exclusive discount on your next purchase."
    },
    {
        "id": 25,
        "category": "promotional",
        "email": "Register for our upcoming online webinar about artificial intelligence and emerging technologies."
    },
    {
        "id": 26,
        "category": "promotional",
        "email": "Upgrade your subscription today and enjoy additional storage and premium features."
    },
    {
        "id": 27,
        "category": "promotional",
        "email": "This week's grocery deals are here. Browse our catalogue for discounts on selected products."
    },
    {
        "id": 28,
        "category": "promotional",
        "email": "Discover our new smartphone collection with improved cameras, displays, and performance."
    },
    {
        "id": 29,
        "category": "promotional",
        "email": "Your monthly reading newsletter is ready. Explore this month's recommended books and articles."
    },
    {
        "id": 30,
        "category": "promotional",
        "email": "Invite your friends to our service and receive reward points for every successful referral."
    },

    # SPAM EMAILS (31-40)
    {
        "id": 31,
        "category": "spam",
        "email": "Congratulations! You have won a prize in a competition you never entered. Send your personal details to claim it."
    },
    {
        "id": 32,
        "category": "spam",
        "email": "Your account will be permanently suspended unless you provide your password and banking information immediately."
    },
    {
        "id": 33,
        "category": "spam",
        "email": "You have been selected for an unexpected cash reward. Pay a processing fee to receive your prize."
    },
    {
        "id": 34,
        "category": "spam",
        "email": "This is an urgent notice from an unknown sender. Open the attached file to receive your unrequested reward."
    },
    {
        "id": 35,
        "category": "spam",
        "email": "You have inherited a large amount of money from an unknown person. Contact us and provide your identity documents."
    },
    {
        "id": 36,
        "category": "spam",
        "email": "Claim your guaranteed financial reward now. No application is required, but you must pay a small release fee."
    },
    {
        "id": 37,
        "category": "spam",
        "email": "Your email address has been selected randomly for a free luxury holiday. Send your payment details to confirm."
    },
    {
        "id": 38,
        "category": "spam",
        "email": "We are contacting you from an unverified account. Share your login credentials to prevent immediate account closure."
    },
    {
        "id": 39,
        "category": "spam",
        "email": "Earn thousands every day without working. Guaranteed income with no experience or qualifications required."
    },
    {
        "id": 40,
        "category": "spam",
        "email": "You have an unpaid delivery fee for a package you did not order. Make an immediate payment through this unknown link."
    }
]


def run_tests():
    correct = 0
    total = len(test_emails)

    print(f"Starting evaluation of {total} emails...")

    for item in test_emails:
        result = classify_email(item["email"])

        actual = result.category
        expected = item["category"]

        if actual == expected:
            correct += 1
            status = "PASS"
        else:
            status = "FAIL"

            print(f"\nEmail ID: {item['id']}")
            print(f"Expected: {expected}")
            print(f"Predicted: {actual}")
            print(f"Result: {status}")

            accuracy = (correct / total) * 100

            print("\n" + "=" * 40)
            print("FINAL TEST SUMMARY")
            print("=" * 40)
            print(f"Total emails: {total}")
            print(f"Correct: {correct}")
            print(f"Incorrect: {total - correct}")
            print(f"Accuracy: {accuracy:.2f}%")


if __name__ == "__main__":
    run_tests()
