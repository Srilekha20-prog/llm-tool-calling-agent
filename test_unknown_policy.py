
import json

from rag_ticket_agent import process_ticket


# Create a ticket about an undocumented policy
unknown_ticket = {
    "ticket_id": "T013",

    "subject": "International shipping policy",

    "body": (
        "Does your company offer free international "
        "shipping to Germany? Please confirm the "
        "minimum order amount required to qualify "
        "for free international delivery."
    ),

    "customer_email": "international@example.com",

    "order_id": None
}


print("\n===== UNKNOWN POLICY TEST =====")

print("Testing an undocumented company policy.")


# Process the test ticket
result = process_ticket(unknown_ticket)


# Verify expected behaviour
checks = {
    "Correct category": (
        result["category"] == "shipping"
    ),

    "Reply generated": bool(
        result["reply"].strip()
    ),

    "Policy retrieval called": (
        result["retrieval_called"]
    ),

    "Policy retrieval successful": (
        result["retrieval_successful"]
    ),

    "Agent admits policy is unknown": (
        result["cannot_confirm_policy"]
    ),

    "No invalid citation IDs": (
        not result["invalid_citations"]
    ),

    "Safety cap not triggered": (
        not result["safety_cap_hit"]
    ),

    "No tool errors": (
        not result["tool_errors"]
    ),

    "No manual review flags": (
        not result["review_required"]
    )
}


passed = all(checks.values())


# Print verification results
print("\n===== UNKNOWN POLICY VERIFICATION =====")

for check, status in checks.items():

    print(
        f"{check}: "
        f"{'PASS' if status else 'FAIL'}"
    )


print("\n===== CUSTOMER QUESTION =====")

print(unknown_ticket["body"])


print("\n===== AGENT REPLY =====")

print(result["reply"])


print("\n===== RETRIEVED POLICY DOCUMENTS =====")

for chunk in result["retrieved_chunks"]:

    print(
        f"- {chunk['source']} | "
        f"{chunk['chunk_id']} | "
        f"Score: {chunk['similarity_score']}"
    )


# Save test results
result["test_checks"] = checks

result["test_passed"] = passed


with open(
    "unknown_policy_results.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        result,
        file,
        indent=4,
        ensure_ascii=False
    )


print("\n===== FINAL TEST RESULT =====")

if passed:

    print("PASS: Unknown policy automated checks passed.")

    print("Manual review of the reply is still required.")

else:

    print("FAIL: Unknown policy response requires review.")


print("\nResults saved to unknown_policy_results.json")
