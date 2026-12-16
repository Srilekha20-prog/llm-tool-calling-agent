
import json

from rag_ticket_agent import process_ticket


# Load existing sample tickets
with open(
    "tickets.json",
    "r",
    encoding="utf-8"
) as file:

    tickets = json.load(file)


# Expected results for selected tickets
test_cases = {
    "T002": {
        "category": "billing",
        "sources": ["refund_policy.txt"]
    },

    "T004": {
        "category": "shipping",
        "sources": ["shipping_policy.txt"]
    },

    "T003": {
        "category": "billing",
        "sources": [
            "payment_policy.txt",
            "escalation_policy.txt"
        ]
    }
}


results = []

passed_count = 0


print("\n===== TICKETPILOT RAG INTEGRATION TEST =====")


for ticket_id, expected in test_cases.items():

    ticket = next(
        item for item in tickets
        if item["ticket_id"] == ticket_id
    )

    print("\n" + "=" * 65)

    print("TESTING TICKET:", ticket_id)

    try:

        result = process_ticket(ticket)

        cited_sources = [
            source["source"]
            for source in result["policy_sources"]
        ]

        checks = {
            "Correct category": (
                result["category"]
                == expected["category"]
            ),

            "Reply generated": bool(
                result["reply"].strip()
            ),

            "Retrieval tool called": (
                result["retrieval_called"]
            ),

            "Successful retrieval": (
                result["retrieval_successful"]
            ),

            "Expected policy cited": any(
                source in cited_sources
                for source in expected["sources"]
            ),

            "Valid citation IDs": bool(
                result["valid_citations"]
            ),

            "No invalid citations": not bool(
                result["invalid_citations"]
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

        # Preserve Week 2 duplicate payment improvement
        if ticket_id == "T003":

            checks["Human escalation called"] = (
                "escalate_to_human"
                in result["tools_called"]
            )

            checks["No unnecessary refund check"] = (
                "check_refund_eligibility"
                not in result["tools_called"]
            )

        passed = all(checks.values())

        if passed:
            passed_count += 1

        result["test_checks"] = checks

        result["test_passed"] = passed

        results.append(result)

        print("\n===== TEST VERIFICATION =====")

        for check, status in checks.items():

            print(
                f"{check}: "
                f"{'PASS' if status else 'FAIL'}"
            )

        print("\nCited policy documents:")

        for source in cited_sources:
            print("-", source)

        print(
            "\nFINAL TEST RESULT:",
            "PASS" if passed else "FAIL"
        )

    except Exception as error:

        print("\nTEST ERROR:", error)

        results.append({
            "ticket_id": ticket_id,
            "error": str(error),
            "test_passed": False
        })


# Save test results
with open(
    "rag_test_results.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        results,
        file,
        indent=4,
        ensure_ascii=False
    )


# Final summary
print("\n" + "=" * 65)

print("===== FINAL RAG TEST SUMMARY =====")

for result in results:

    print(
        result["ticket_id"],
        ":",
        "PASS" if result["test_passed"] else "FAIL"
    )

print("\nTotal test tickets:", len(test_cases))

print("Passed:", passed_count)

print("Failed:", len(test_cases) - passed_count)

print(
    "Pass percentage:",
    round(passed_count / len(test_cases) * 100, 2),
    "%"
)

print(
    "\nResults saved to rag_test_results.json"
)

if passed_count == len(test_cases):

    print("\nALL RAG INTEGRATION TESTS PASSED")

else:

    print("\nSOME TESTS REQUIRE REVIEW")
