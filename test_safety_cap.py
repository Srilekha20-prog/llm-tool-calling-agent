
import json

from unittest.mock import patch
from types import SimpleNamespace

import ticket_agent


# Load deliberately confusing ticket
with open("tickets.json", "r", encoding="utf-8") as file:
    tickets = json.load(file)

confusing_ticket = next(
    ticket for ticket in tickets
    if ticket["ticket_id"] == "T012"
)


# Simulate Gemini repeatedly requesting a tool
def repeated_tool_response(*args, **kwargs):

    function_call = SimpleNamespace(
        name="classify_ticket_category",
        args={
            "text": confusing_ticket["body"]
        }
    )

    part = SimpleNamespace(
        function_call=function_call
    )

    content = SimpleNamespace(
        parts=[part]
    )

    candidate = SimpleNamespace(
        content=content
    )

    return SimpleNamespace(
        candidates=[candidate],
        text=None
    )


print("\n===== TICKETPILOT SAFETY CAP TEST =====")

print("Testing ticket:", confusing_ticket["ticket_id"])
print("Maximum allowed rounds:", ticket_agent.MAX_TOOL_ROUNDS)

print("\nSimulating repeated tool requests...")


# Replace the real Gemini API response temporarily
with patch.object(
    ticket_agent.client.models,
    "generate_content",
    side_effect=repeated_tool_response
) as mock_model:

    result = ticket_agent.process_ticket(confusing_ticket)

    model_requests = mock_model.call_count


# Verify safety conditions
assert result["safety_cap_hit"] is True, (
    "Safety cap was not triggered."
)

assert result["tool_rounds"] == 5, (
    "Unexpected number of tool rounds."
)

assert len(result["tools_called"]) == 5, (
    "Unexpected number of executed tools."
)

assert model_requests == 6, (
    "Unexpected number of model requests."
)


# Print final test results
print("\n===== SAFETY TEST SUMMARY =====")

print("Ticket ID:", result["ticket_id"])
print("Maximum allowed rounds:", ticket_agent.MAX_TOOL_ROUNDS)
print("Actual tool rounds:", result["tool_rounds"])
print("Total tools executed:", len(result["tools_called"]))
print("Model requests:", model_requests)
print("Safety cap triggered:", result["safety_cap_hit"])
print("Final response:", result["reply"])

print("\nPASS: Safety cap successfully verified.")
print("PASS: Infinite tool-calling loop prevented.")

print("\n===== SAFETY TEST COMPLETED =====")
