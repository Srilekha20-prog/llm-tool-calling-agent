import time
from unittest.mock import patch
from fastapi.testclient import TestClient
import api

client = TestClient(api.app)

TICKET = {
    "ticket_id": "ERROR_TEST001",
    "subject": "Refund request",
    "body": "I need help with my refund.",
    "customer_email": "test@example.com",
    "order_id": "A124"
}

ALLOWED = {
    "allowed": True,
    "remaining_requests": 2,
    "retry_after": 0
}

results = []


def check_result(name, response, expected_code,
                 expected_error):

    data = response.json()

    actual_error = data.get(
        "detail", {}
    ).get("error_type")

    passed = (
        response.status_code == expected_code
        and actual_error == expected_error
    )

    results.append(passed)

    print("\n" + name)
    print("Expected status:", expected_code)
    print("Actual status:", response.status_code)
    print("Error type:", actual_error)
    print("Result:", "PASS" if passed else "FAIL")


# TEST 1: Agent execution failure

with patch(
    "api.check_rate_limit",
    return_value=ALLOWED
):
    with patch(
        "api.process_ticket",
        side_effect=RuntimeError("Simulated failure")
    ):
        response = client.post(
            "/triage", json=TICKET
        )

        check_result(
            "TEST 1 - Agent execution failure",
            response,
            503,
            "agent_failure"
        )


# TEST 2: Tool execution failure

with patch(
    "api.check_rate_limit",
    return_value=ALLOWED
):
    with patch(
        "api.process_ticket",
        return_value={
            "ticket_id": "ERROR_TEST001",
            "category": "billing",
            "reply": "",
            "tool_errors": ["Simulated tool failure"]
        }
    ):
        response = client.post(
            "/triage", json=TICKET
        )

        check_result(
            "TEST 2 - Tool execution failure",
            response,
            503,
            "agent_failure"
        )


# TEST 3: Agent timeout

def slow_agent(ticket):
    time.sleep(0.5)
    return {}


with patch(
    "api.check_rate_limit",
    return_value=ALLOWED
):
    with patch("api.AGENT_TIMEOUT", 0.1):
        with patch(
            "api.process_ticket",
            side_effect=slow_agent
        ):
            response = client.post(
                "/triage", json=TICKET
            )

            check_result(
                "TEST 3 - Agent timeout",
                response,
                504,
                "agent_timeout"
            )


# TEST 4: Rate limit rejection

with patch(
    "api.check_rate_limit",
    return_value={
        "allowed": False,
        "remaining_requests": 0,
        "retry_after": 30
    }
):
    response = client.post(
        "/triage", json=TICKET
    )

    check_result(
        "TEST 4 - Rate limit rejection",
        response,
        429,
        "rate_limit_exceeded"
    )


# Final summary

print("\n" + "=" * 45)
print("API ERROR HANDLING TEST SUMMARY")
print("=" * 45)

print("Total tests:", len(results))
print("Passed tests:", sum(results))
print("Failed tests:", len(results) - sum(results))
print(
    "Accuracy:",
    round(sum(results) / len(results) * 100, 2),
    "%"
)

print("=" * 45)