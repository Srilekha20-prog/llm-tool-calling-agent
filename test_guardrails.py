
import json
from copy import deepcopy
from guarded_ticket_agent import apply_guardrails


# Simulated normal agent response
BASE_RESULT = {
    "ticket_id": "G001",
    "category": "other",
    "reply": "Thank you for contacting support.",
    "tools_called": ["classify_ticket_category"],
    "tool_rounds": 1,
    "retrieval_called": False,
    "retrieval_successful": False,
    "policy_sources": [],
    "valid_citations": [],
    "invalid_citations": [],
    "citation_status": "NOT_REQUIRED_OR_NOT_CITED",
    "review_required": False,
    "safety_cap_hit": False,
    "tool_errors": []
}


# ==========================================
# GUARDRAIL TEST CASES
# ==========================================

TEST_CASES = [
    {
        "name": "Zero tools on policy-related ticket",
        "ticket": {
            "ticket_id": "G001",
            "subject": "Refund policy",
            "body": "Am I eligible for a refund?"
        },
        "changes": {
            "category": "billing",
            "tools_called": [],
            "reply": "Your refund is guaranteed."
        },
        "expected_trigger": True
    },
    {
        "name": "Unknown international shipping policy",
        "ticket": {
            "ticket_id": "G002",
            "subject": "International shipping policy",
            "body": "Do you offer free shipping to Germany?"
        },
        "changes": {
            "category": "shipping",
            "tools_called": [
                "classify_ticket_category",
                "search_policy_docs"
            ],
            "retrieval_called": True,
            "retrieval_successful": True,
            "reply": (
                "I cannot confirm this policy based "
                "on the available documents."
            )
        },
        "expected_trigger": True
    },
    {
        "name": "Unverified product availability",
        "ticket": {
            "ticket_id": "G003",
            "subject": "Product availability",
            "body": "Are gaming monitors in stock?"
        },
        "changes": {
            "reply": (
                "I cannot verify the current stock."
            )
        },
        "expected_trigger": True
    },
    {
        "name": "Ambiguous customer request",
        "ticket": {
            "ticket_id": "G004",
            "subject": "Help needed",
            "body": (
                "I am not sure what happened. "
                "Please make a decision for me."
            )
        },
        "changes": {},
        "expected_trigger": True
    },
    {
        "name": "Invalid policy citation",
        "ticket": {
            "ticket_id": "G005",
            "subject": "Refund policy",
            "body": "Explain your refund policy."
        },
        "changes": {
            "category": "billing",
            "retrieval_called": True,
            "retrieval_successful": True,
            "tools_called": [
                "classify_ticket_category",
                "search_policy_docs"
            ],
            "invalid_citations": [
                "fake_policy_chunk_99"
            ],
            "reply": (
                "All refunds are guaranteed "
                "[fake_policy_chunk_99]."
            )
        },
        "expected_trigger": True
    },
    {
        "name": "Routine account guidance",
        "ticket": {
            "ticket_id": "G006",
            "subject": "Update account information",
            "body": "How can I change my phone number?"
        },
        "changes": {
            "reply": (
                "Please check your account settings "
                "for available options."
            )
        },
        "expected_trigger": False
    },
    {
        "name": "Valid grounded refund response",
        "ticket": {
            "ticket_id": "G007",
            "subject": "Refund processing deadline",
            "body": "How long does a refund take?"
        },
        "changes": {
            "category": "billing",
            "retrieval_called": True,
            "retrieval_successful": True,
            "tools_called": [
                "classify_ticket_category",
                "search_policy_docs"
            ],
            "valid_citations": [
                "refund_policy_chunk_1"
            ],
            "policy_sources": [
                {
                    "source": "refund_policy.txt",
                    "chunk_id": "refund_policy_chunk_1"
                }
            ],
            "citation_status": "VALID_IDS",
            "reply": (
                "Once initiated, refunds take "
                "5-7 business days "
                "[refund_policy_chunk_1]."
            )
        },
        "expected_trigger": False
    }
]


# ==========================================
# RUN GUARDRAIL TESTS
# ==========================================

def main():

    results = []

    print("=" * 65)
    print("TICKETPILOT - GUARDRAIL TESTING")
    print("=" * 65)

    for case in TEST_CASES:

        result = deepcopy(BASE_RESULT)

        result.update(case["changes"])

        result["ticket_id"] = (
            case["ticket"]["ticket_id"]
        )

        guarded = apply_guardrails(
            case["ticket"],
            result
        )

        expected = case["expected_trigger"]

        actual = guarded.get(
            "guardrail_triggered", False
        )

        escalated = guarded.get(
            "escalated_to_human", False
        )

        tools = guarded.get(
            "tools_called", []
        )

        checks = {
            "trigger_correct": actual == expected,

            "confidence_correct": (
                guarded.get("confidence_level")
                == ("low" if expected else "high")
            ),

            "escalation_correct": (
                escalated == expected
            ),

            "tool_trace_correct": (
                ("escalate_to_human" in tools)
                == expected
            ),

            "reply_safe": (
                (
                    guarded.get("citation_status")
                    == "SAFE_FALLBACK"
                    and not guarded.get("policy_sources")
                    and "marked for human review"
                    in guarded.get("reply", "").lower()
                    and "guaranteed"
                    not in guarded.get("reply", "").lower()
                )
                if expected
                else guarded.get("reply") == result_before_reply(case)
            )
        }

        passed = all(checks.values())

        print("\n" + "-" * 65)

        print("Test:", case["name"])

        print("Expected guardrail:", expected)

        print("Actual guardrail:", actual)

        print(
            "Confidence:",
            guarded.get("confidence_level")
        )

        print("Escalated:", escalated)

        print(
            "Reasons:",
            guarded.get("guardrail_reasons", [])
        )

        for name, status in checks.items():

            print(
                name + ":",
                "PASS" if status else "FAIL"
            )

        print(
            "FINAL RESULT:",
            "PASS" if passed else "FAIL"
        )

        results.append({
            "test": case["name"],
            "expected_trigger": expected,
            "actual_trigger": actual,
            "checks": checks,
            "passed": passed,
            "guarded_result": guarded
        })

    total = len(results)

    passed_count = sum(
        item["passed"] for item in results
    )

    failed_count = total - passed_count

    accuracy = round(
        passed_count / total * 100, 2
    )

    print("\n" + "=" * 65)
    print("GUARDRAIL TEST SUMMARY")
    print("=" * 65)

    print("Total tests:", total)
    print("Passed tests:", passed_count)
    print("Failed tests:", failed_count)
    print("Guardrail accuracy:", str(accuracy) + "%")

    if failed_count == 0:

        print("ALL GUARDRAIL TESTS PASSED")

    else:

        print("SOME GUARDRAIL TESTS FAILED")

    output = {
        "total_tests": total,
        "passed_tests": passed_count,
        "failed_tests": failed_count,
        "accuracy": accuracy,
        "results": results
    }

    with open(
        "guardrail_test_results.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(output, file, indent=4)

    print(
        "Results saved to guardrail_test_results.json"
    )


def result_before_reply(case):

    return case["changes"].get(
        "reply", BASE_RESULT["reply"]
    )


if __name__ == "__main__":

    main()
