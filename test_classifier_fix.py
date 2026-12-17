
import json
from guarded_ticket_agent import process_ticket
from evaluate import evaluate_ticket


# Load the existing evaluation dataset
with open(
    "eval_tickets.json",
    "r",
    encoding="utf-8"
) as file:

    tickets = json.load(file)


# Select only E001
ticket = next(
    item for item in tickets
    if item["ticket_id"] == "E001"
)

print("=" * 65)
print("TICKETPILOT - CLASSIFIER FIX VERIFICATION")
print("=" * 65)

result = evaluate_ticket(ticket)

agent_result = result.get("agent_result", {})

print("\n" + "=" * 65)
print("TEST SUMMARY")
print("=" * 65)

print("Ticket ID:", result["ticket_id"])

print(
    "Expected category:",
    result.get("expected_category")
)

print(
    "Actual category:",
    result.get("actual_category")
)

print(
    "Tools called:",
    result.get("tools_called", [])
)

print(
    "Tool errors:",
    agent_result.get("tool_errors", [])
)

print(
    "Safety cap hit:",
    agent_result.get("safety_cap_hit")
)

print(
    "Confidence:",
    agent_result.get("confidence_level")
)

print(
    "Guardrail triggered:",
    agent_result.get("guardrail_triggered")
)

print(
    "Cited policies:",
    result.get("cited_policies", [])
)

print(
    "Failed checks:",
    result.get("failed_checks", [])
)

print(
    "Error:",
    result.get("error")
)

print(
    "FINAL RESULT:",
    "PASS" if result.get("passed") else "FAIL"
)

with open(
    "classifier_fix_results.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(result, file, indent=4)

print("\nResults saved to classifier_fix_results.json")
