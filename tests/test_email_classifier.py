#test_email_classifer.py
from intelligence.email_classifier import EmailClassifier
import json

classifier = EmailClassifier()

test_cases = [
    {
        "name": "Work Email",
        "subject": "Project Status Update",
        "body": """
        Hi Team,
        Please share the latest project progress report
        before Friday's meeting.
        Regards,
        Manager
        """,
        "expected": {
            "category": "Work",
            "priority": "Medium",
            "requires_reply": True
        }
    },
    {
        "name": "Finance Email",
        "subject": "Payment Due Reminder",
        "body": """
        Your electricity bill payment of Rs. 2500
        is due on 15 January 2027.
        Please complete the payment before the deadline.
        """,
        "expected": {
            "category": "Finance",
            "priority": "Medium",
            "requires_reply": False
        }
    },
    {
        "name": "Promotional Email",
        "subject": "50% OFF - New Year Sale",
        "body": """
        Celebrate the New Year with our biggest sale!
        Get 50% off on selected products.
        Shop now and enjoy exclusive offers.
        """,
        "expected": {
            "category": "Promotion",
            "priority": "Low",
            "requires_reply": False
        }
    },
    {
        "name": "Personal Email",
        "subject": "Dinner This Weekend?",
        "body": """
        Hey!
        Are you free this Saturday?
        We are planning a dinner together.
        Let me know if you can make it.
        """,
        "expected": {
            "category": "Personal",
            "priority": "Medium",
            "requires_reply": True
        }
    },
    {
        "name": "Social Email",
        "subject": "Someone Mentioned You",
        "body": """
        Rahul mentioned you in a new post.
        Log in to see what they shared.
        """,
        "expected": {
            "category": "Social",
            "priority": "Low",
            "requires_reply": False
        }
    },
        {
        "name": "Misleading Urgency",
        "subject": "URGENT: Project Update - For Your Information",
        "body": """
        Hi Team,
        This is only an informational project update.
        No action or response is required from anyone.
        Regards,
        Manager
        """,
        "expected": {
            "category": "Work",
            "priority": "Low",
            "requires_reply": False
        }
    },
    {
        "name": "Overdue Payment",
        "subject": "Electricity Bill Overdue",
        "body": """
        Your electricity bill payment is overdue.
        Please complete the pending payment immediately
        to avoid service interruption.
        """,
        "expected": {
            "category": "Finance",
            "priority": "High",
            "requires_reply": False
        }
    },
    {
        "name": "Meeting Invitation Without Date",
        "subject": "Invitation to Project Discussion",
        "body": """
        Hi,
        We would like to invite you to a project discussion.
        Please let us know if you can attend.
        Regards,
        Team
        """,
        "expected": {
            "category": "Work",
            "priority": "Medium",
            "requires_reply": True,
            "important_dates": []
        }
    },
    {
        "name": "Promotional Email With Deadline",
        "subject": "New Year Sale Ends Soon",
        "body": """
        Enjoy 30% off on selected products.
        This promotional offer ends on 31 December 2026.
        Shop now!
        """,
        "expected": {
            "category": "Promotion",
            "priority": "Low",
            "requires_reply": False,
            "important_dates": ["31 December 2026"]
        }
    },
    {
        "name": "Informational Email - No Action Required",
        "subject": "Office Maintenance Completed",
        "body": """
        Hello Team,
        The scheduled office maintenance has been completed.
        All systems are operational.
        This is an informational update.
        No action or response is required.
        """,
        "expected": {
            "category": "Work",
            "priority": "Low",
            "requires_reply": False,
            "important_dates": []
        }
    }
]

total_passed = 0
total_failed = 0

for test in test_cases:

    print("\n" + "=" * 55)
    print("TEST:", test["name"])

    result = classifier.classify_email(test["subject"],test["body"])

    if "error" in result:
        print("ERROR:", result["error"])
        total_failed += len(test["expected"])
        continue

    print("\nGenerated Output:")
    print(json.dumps(result, indent=4))

    print("\nValidation:")

    for field, expected_value in test["expected"].items():
        actual_value = result.get(field)

        if actual_value == expected_value:
            print(f"PASS: {field}")
            total_passed += 1
        else:
            print(
                f"FAIL: {field} | "
                f"Expected: {expected_value} | "
                f"Actual: {actual_value}"
            )
            total_failed += 1

print("\n" + "=" * 55)
print("FINAL TEST SUMMARY")
print(f"Passed: {total_passed}")
print(f"Failed: {total_failed}")
print(f"Total:  {total_passed + total_failed}")