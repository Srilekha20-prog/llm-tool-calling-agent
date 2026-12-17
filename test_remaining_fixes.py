
import json
import time
from evaluate import evaluate_ticket


with open(
    "eval_tickets.json",
    "r",
    encoding="utf-8"
) as file:

    tickets = json.load(file)


TARGET_TICKETS = [
    "E010",
    "E011",
    "E012"
]

results = []

for ticket in tickets:

    if ticket["ticket_id"] not in TARGET_TICKETS:
        continue

    if results:
        time.sleep(15)

    print("\n" + "=" * 65)
    print("TESTING:", ticket["ticket_id"])
    print("SUBJECT:", ticket["subject"])
    print("=" * 65)

    result = evaluate_ticket(ticket)

    results.append(result)

    agent = result.get("agent_result", {})

    print("\n===== TEST RESULT =====")

    print(
        "Expected category:",
        result.get("expected_category")
    )

    print(
        "Actual category:",
        result.get("actual_category")
    )

    print(
        "Expected escalation:",
        result.get("expected_escalation")
    )

    print(
        "Actual escalation:",
        result.get("actual_escalation")
    )

    print(
        "Confidence:",
        agent.get("confidence_level")
    )

    print(
        "Guardrail triggered:",
        agent.get("guardrail_triggered")
    )

    print(
        "Tool errors:",
        agent.get("tool_errors", [])
    )

    print(
        "Failed checks:",
        result.get("failed_checks", [])
    )

    print("Error:", result.get("error"))

    print(
        "FINAL RESULT:",
        "PASS" if result.get("passed") else "FAIL"
    )


passed = sum(
    bool(result.get("passed"))
    for result in results
)

failed = len(results) - passed

print("\n" + "=" * 65)
print("REMAINING FIXES - TEST SUMMARY")
print("=" * 65)

for result in results:

    print(
        result["ticket_id"],
        "-",
        "PASS" if result.get("passed") else "FAIL"
    )

    if not result.get("passed"):

        print(
            "Failed checks:",
            result.get("failed_checks", [])
        )

        print("Error:", result.get("error"))

print("\nTotal tests:", len(results))
print("Passed tests:", passed)
print("Failed tests:", failed)

print(
    "Accuracy:",
    round(passed / len(results) * 100, 2),
    "%"
)

with open(
    "remaining_fixes_results.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(results, file, indent=4)

print("\nResults saved to remaining_fixes_results.json")
