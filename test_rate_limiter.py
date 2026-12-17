
from unittest.mock import patch
from rate_limiter import (
    check_rate_limit,
    request_history
)


def main():

    request_history.clear()

    print("=" * 60)
    print("TICKETPILOT - RATE LIMIT TEST")
    print("=" * 60)

    checks = []

    with patch(
        "rate_limiter.time.monotonic",
        return_value=1000
    ):

        for index in range(1, 5):

            result = check_rate_limit(
                "127.0.0.1"
            )

            expected = index <= 3

            passed = (
                result["allowed"] == expected
            )

            checks.append(passed)

            print(f"\nRequest {index}")

            print(
                "Allowed:",
                result["allowed"]
            )

            print(
                "Remaining requests:",
                result["remaining_requests"]
            )

            print(
                "Retry after:",
                result["retry_after"]
            )

            print(
                "Result:",
                "PASS" if passed else "FAIL"
            )

        # Verify another client is unaffected
        other_client = check_rate_limit(
            "192.0.2.10"
        )

        checks.append(other_client["allowed"])

        print(
            "\nSeparate client:",
            "PASS" if other_client["allowed"]
            else "FAIL"
        )

    # Simulate 61 seconds passing
    with patch(
        "rate_limiter.time.monotonic",
        return_value=1061
    ):

        reset_result = check_rate_limit(
            "127.0.0.1"
        )

        checks.append(reset_result["allowed"])

        print(
            "Rate limit recovery:",
            "PASS" if reset_result["allowed"]
            else "FAIL"
        )

    print("\n" + "=" * 60)
    print("RATE LIMIT TEST SUMMARY")
    print("=" * 60)

    print("Total tests:", len(checks))
    print("Passed tests:", sum(checks))
    print("Failed tests:", len(checks) - sum(checks))

    if all(checks):

        print("ALL RATE LIMIT TESTS PASSED")

    else:

        print("SOME RATE LIMIT TESTS FAILED")

    request_history.clear()


if __name__ == "__main__":

    main()
