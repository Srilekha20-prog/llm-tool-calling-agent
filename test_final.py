
import json

# Load final results
with open("triage_results.json", "r", encoding="utf-8") as file:
    results = json.load(file)

# Expected categories
expected_categories = {
    "T001": "shipping",
    "T002": "billing",
    "T003": "billing",
    "T004": "shipping",
    "T005": "bug",
    "T006": "bug",
    "T007": "other",
    "T008": "billing",
    "T009": "shipping",
    "T010": "bug",
    "T011": "other",
    "T012": "other"
}

correct = 0
multi_tool_tickets = 0
escalated_tickets = 0
total_tool_calls = 0
valid_replies = 0
safety_cap_count = 0

print("\n===== TICKETPILOT FINAL VERIFICATION =====")

for result in results:

    ticket_id = result["ticket_id"]
    category = result.get("category")
    tools = result.get("tools_called", [])
    reply = result.get("reply", "")

    expected = expected_categories.get(ticket_id)

    if category == expected:
        correct += 1
        status = "PASS"
    else:
        status = "FAIL"

    if len(set(tools)) >= 2:
        multi_tool_tickets += 1

    if "escalate_to_human" in tools:
        escalated_tickets += 1

    if result.get("safety_cap_hit"):
        safety_cap_count += 1

    if reply.strip() and reply != "No reply generated.":
        valid_replies += 1

    total_tool_calls += len(tools)

    print(
        f"{ticket_id} | Expected: {expected} | "
        f"Actual: {category} | {status}"
    )

accuracy = correct / len(expected_categories) * 100

print("\n===== FINAL PERFORMANCE SUMMARY =====")

print("Total tickets:", len(results))
print("Correct classifications:", correct)
print(f"Classification accuracy: {accuracy:.2f}%")
print("Tickets with replies:", valid_replies)
print("Multi-tool tickets:", multi_tool_tickets)
print("Human escalations:", escalated_tickets)
print("Total tool calls:", total_tool_calls)
print("Safety cap triggered:", safety_cap_count)

# Verify dataset coverage
assert len(results) == 12
assert {r["ticket_id"] for r in results} == set(expected_categories)

# Verify assignment requirements
assert correct == 12
assert valid_replies == 12
assert multi_tool_tickets >= 1
assert escalated_tickets >= 1
assert safety_cap_count == 0

# Verify corrected duplicate payment ticket
t003 = next(
    r for r in results
    if r["ticket_id"] == "T003"
)

assert "check_refund_eligibility" not in t003["tools_called"]
assert "escalate_to_human" in t003["tools_called"]

# Verify refund tools still work
for ticket_id in ["T002", "T008"]:

    result = next(
        r for r in results
        if r["ticket_id"] == ticket_id
    )

    assert "lookup_order_status" in result["tools_called"]
    assert "check_refund_eligibility" in result["tools_called"]

print("\nPASS: All 12 tickets correctly classified.")
print("PASS: All tickets contain replies.")
print("PASS: Multiple tool usage verified.")
print("PASS: Human escalation verified.")
print("PASS: T003 improvement retained.")
print("PASS: Refund functionality unaffected.")

print("\n===== ALL REGRESSION TESTS PASSED =====")
