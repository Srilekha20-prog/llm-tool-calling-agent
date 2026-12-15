
import json

from ticket_agent import process_ticket


# Load original results
with open(
    "triage_results_before.json",
    "r",
    encoding="utf-8"
) as file:
    before_results = json.load(file)


# Load support tickets
with open(
    "tickets.json",
    "r",
    encoding="utf-8"
) as file:
    tickets = json.load(file)


# Select duplicate payment ticket
test_ticket = next(
    ticket for ticket in tickets
    if ticket["ticket_id"] == "T003"
)


# Retrieve original result
before = next(
    result for result in before_results
    if result["ticket_id"] == "T003"
)


print("\n===== AGENT IMPROVEMENT TEST =====")

print("\nBEFORE IMPROVEMENT")
print("Ticket:", before["ticket_id"])
print("Category:", before["category"])
print("Tools called:", before["tools_called"])
print("Total tools:", len(before["tools_called"]))


# Run agent using improved system prompt
after = process_ticket(test_ticket)


print("\n===== BEFORE VS AFTER =====")

print("\nBefore:")
print("Category:", before["category"])
print("Tools:", before["tools_called"])
print("Tool count:", len(before["tools_called"]))

print("\nAfter:")
print("Category:", after["category"])
print("Tools:", after["tools_called"])
print("Tool count:", len(after["tools_called"]))


# Verify improvement
assert "check_refund_eligibility" in before["tools_called"]

assert after["category"] == "billing"

assert "classify_ticket_category" in after["tools_called"]

assert "lookup_order_status" in after["tools_called"]

assert "escalate_to_human" in after["tools_called"]

assert "check_refund_eligibility" not in after["tools_called"]

assert after["safety_cap_hit"] is False


print("\nPASS: Correct billing classification.")

print("PASS: Unnecessary refund tool removed.")

print("PASS: Human escalation retained.")

print("PASS: Agent improvement successfully verified.")


# Save comparison evidence
with open(
    "improvement_results.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        {
            "before": before,
            "after": after
        },
        file,
        indent=4,
        ensure_ascii=False
    )


print("\nResults saved to improvement_results.json")

print("\n===== IMPROVEMENT TEST COMPLETED =====")
