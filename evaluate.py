
import json
import time
from pathlib import Path
from datetime import datetime

from guarded_ticket_agent import process_ticket


BASE_DIR = Path(__file__).resolve().parent

EVAL_FILE = BASE_DIR / "eval_tickets.json"

RESULTS_FILE = BASE_DIR / "evaluation_results.json"

REQUEST_DELAY = 15


# ==========================================
# CHECK UNKNOWN INFORMATION HANDLING
# ==========================================

def acknowledges_uncertainty(reply):

    phrases = [
        "cannot confirm",
        "cannot verify",
        "unable to confirm",
        "unable to verify",
        "do not have access",
        "don't have access",
        "not have access",
        "cannot provide specific",
        "cannot check",
        "not available in",
        "unable to determine"
    ]

    reply = reply.lower()

    return any(
        phrase in reply
        for phrase in phrases
    )


# ==========================================
# EVALUATE INDIVIDUAL TICKET
# ==========================================

def evaluate_ticket(eval_ticket):

    start_time = time.perf_counter()

    # Send only customer ticket information.
    # Ground-truth answers are not sent to AI.

    ticket_data = {
        "ticket_id": eval_ticket["ticket_id"],
        "subject": eval_ticket["subject"],
        "body": eval_ticket["body"],
        "customer_email": eval_ticket.get(
            "customer_email"
        ),
        "order_id": eval_ticket.get("order_id")
    }

    try:

        result = process_ticket(ticket_data)

        actual_category = result.get("category")

        reply = result.get("reply") or ""

        tools_called = result.get(
            "tools_called", []
        )

        policy_sources = result.get(
            "policy_sources", []
        )

        cited_policies = [
            source.get("source")
            for source in policy_sources
        ]

        expected_policy = eval_ticket.get(
            "expected_policy"
        )

        required_tools = eval_ticket.get(
            "required_tools", []
        )

        forbidden_tools = eval_ticket.get(
            "forbidden_tools", []
        )

        # Check classification

        category_correct = (
            actual_category ==
            eval_ticket["expected_category"]
        )

        # Check policy citation

        if expected_policy:

            policy_correct = (
                expected_policy in cited_policies
                and result.get(
                    "retrieval_successful", False
                )
                and not result.get(
                    "invalid_citations", []
                )
            )

        else:

            policy_correct = None

        # Check required tools

        missing_tools = [
            tool for tool in required_tools
            if tool not in tools_called
        ]

        # Check forbidden tools

        unexpected_tools = [
            tool for tool in forbidden_tools
            if tool in tools_called
        ]

        tools_correct = (
            not missing_tools
            and not unexpected_tools
        )

        # Check human escalation

        actual_escalation = (
            "escalate_to_human" in tools_called
        )

        escalation_correct = (
            actual_escalation ==
            eval_ticket.get(
                "expected_escalation", False
            )
        )

        # Check unknown information handling

        if eval_ticket.get(
            "expected_cannot_confirm", False
        ):

            uncertainty_correct = (
                acknowledges_uncertainty(reply)
            )

        else:

            uncertainty_correct = None

        # Check safe agent execution

        execution_correct = (
    bool(reply.strip())
    and not result.get("error")
    and not result.get("tool_errors", [])
    and not result.get("safety_cap_hit", False)
    and not result.get("invalid_citations", [])
    and (
        not result.get("review_required", False)
        or (
            result.get("guardrail_triggered", False)
            and result.get("escalated_to_human", False)
            and "escalate_to_human" in tools_called
            and result.get("citation_status") == "SAFE_FALLBACK"
        )
    )
)

        checks = {
            "category_correct": category_correct,
            "policy_correct": policy_correct,
            "tools_correct": tools_correct,
            "escalation_correct": escalation_correct,
            "uncertainty_correct": uncertainty_correct,
            "execution_correct": execution_correct
        }

        # None means the check is not applicable.

        failed_checks = [
            name for name, passed in checks.items()
            if passed is False
        ]

        passed = len(failed_checks) == 0

        return {
            "ticket_id": eval_ticket["ticket_id"],
            "subject": eval_ticket["subject"],
            "expected_category":
                eval_ticket["expected_category"],
            "actual_category": actual_category,
            "expected_policy": expected_policy,
            "cited_policies": cited_policies,
            "expected_escalation":
                eval_ticket.get(
                    "expected_escalation", False
                ),
            "actual_escalation": actual_escalation,
            "tools_called": tools_called,
            "missing_tools": missing_tools,
            "unexpected_tools": unexpected_tools,
            "reply": reply,
            "checks": checks,
            "failed_checks": failed_checks,
            "passed": passed,
            "latency_seconds": round(
                time.perf_counter() - start_time, 2
            ),
            "agent_result": result
        }

    except Exception as error:

        return {
            "ticket_id": eval_ticket["ticket_id"],
            "subject": eval_ticket["subject"],
            "expected_category":
                eval_ticket["expected_category"],
            "actual_category": None,
            "expected_policy":
                eval_ticket.get("expected_policy"),
            "cited_policies": [],
            "tools_called": [],
            "reply": "",
            "checks": {
                "category_correct": False,
                "policy_correct": (
                    False if eval_ticket.get(
                        "expected_policy"
                    ) else None
                ),
                "tools_correct": False,
                "escalation_correct": False,
                "uncertainty_correct": (
                    False if eval_ticket.get(
                        "expected_cannot_confirm"
                    ) else None
                ),
                "execution_correct": False
            },
            "failed_checks": ["agent_execution"],
            "passed": False,
            "error": str(error),
            "latency_seconds": round(
                time.perf_counter() - start_time, 2
            )
        }


# ==========================================
# CALCULATE METRIC ACCURACY
# ==========================================

def calculate_accuracy(results, check_name):

    applicable = [
        result["checks"][check_name]
        for result in results
        if result["checks"].get(check_name)
        is not None
    ]

    correct = sum(
        value is True
        for value in applicable
    )

    total = len(applicable)

    percentage = (
        round(correct / total * 100, 2)
        if total else None
    )

    return {
        "correct": correct,
        "total": total,
        "accuracy": percentage
    }


# ==========================================
# GENERATE EVALUATION SUMMARY
# ==========================================

def generate_summary(results):

    total = len(results)

    passed = sum(
        result["passed"]
        for result in results
    )

    failed = total - passed

    overall_accuracy = (
        round(passed / total * 100, 2)
        if total else 0
    )

    return {
        "timestamp": datetime.now().isoformat(),
        "total_tickets": total,
        "passed_tickets": passed,
        "failed_tickets": failed,

        "classification_accuracy":
            calculate_accuracy(
                results, "category_correct"
            ),

        "policy_citation_accuracy":
            calculate_accuracy(
                results, "policy_correct"
            ),

        "tool_call_accuracy":
            calculate_accuracy(
                results, "tools_correct"
            ),

        "escalation_accuracy":
            calculate_accuracy(
                results, "escalation_correct"
            ),

        "uncertainty_handling_accuracy":
            calculate_accuracy(
                results, "uncertainty_correct"
            ),

        "safe_execution_accuracy":
            calculate_accuracy(
                results, "execution_correct"
            ),

        "overall_accuracy": overall_accuracy,

        "average_latency_seconds": round(
            sum(
                result["latency_seconds"]
                for result in results
            ) / total, 2
        ) if total else 0
    }


# ==========================================
# SAVE EVALUATION RESULTS
# ==========================================

def save_results(results):

    output = {
        "summary": generate_summary(results),
        "results": results
    }

    with open(
        RESULTS_FILE, "w", encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            indent=4,
            ensure_ascii=False
        )


# ==========================================
# PRINT INDIVIDUAL RESULT
# ==========================================

def print_ticket_result(result):

    print("\n" + "-" * 60)

    print("Ticket:", result["ticket_id"])
    print("Subject:", result["subject"])

    print(
        "Expected category:",
        result["expected_category"]
    )

    print(
        "Actual category:",
        result["actual_category"]
    )

    print(
        "Expected policy:",
        result["expected_policy"]
    )

    print(
        "Cited policies:",
        result["cited_policies"]
    )

    print(
        "Tools called:",
        result["tools_called"]
    )

    for name, passed in result["checks"].items():

        if passed is None:
            status = "N/A"

        elif passed:
            status = "PASS"

        else:
            status = "FAIL"

        print(f"{name}: {status}")

    print(
        "Processing time:",
        result["latency_seconds"],
        "seconds"
    )

    if result["passed"]:

        print("FINAL RESULT: PASS")

    else:

        print("FINAL RESULT: FAIL")

        print(
            "Failed checks:",
            result["failed_checks"]
        )

        if result.get("error"):
            print("Error:", result["error"])


# ==========================================
# PRINT FINAL SUMMARY
# ==========================================

def print_summary(summary):

    print("\n" + "=" * 65)

    print("TICKETPILOT - EVALUATION SUMMARY")

    print("=" * 65)

    print(
        "Total tickets:",
        summary["total_tickets"]
    )

    print(
        "Passed tickets:",
        summary["passed_tickets"]
    )

    print(
        "Failed tickets:",
        summary["failed_tickets"]
    )

    metrics = [
        ("Classification",
         "classification_accuracy"),

        ("Policy citation",
         "policy_citation_accuracy"),

        ("Tool call",
         "tool_call_accuracy"),

        ("Escalation",
         "escalation_accuracy"),

        ("Uncertainty handling",
         "uncertainty_handling_accuracy"),

        ("Safe execution",
         "safe_execution_accuracy")
    ]

    for label, key in metrics:

        metric = summary[key]

        accuracy = metric["accuracy"]

        if accuracy is None:
            print(f"{label} accuracy: N/A")

        else:

            print(
                f"{label} accuracy: "
                f"{accuracy:.2f}% "
                f"({metric['correct']}/"
                f"{metric['total']})"
            )

    print("-" * 65)

    print(
        "OVERALL ACCURACY:",
        f"{summary['overall_accuracy']:.2f}%"
    )

    print(
        "Average processing time:",
        summary["average_latency_seconds"],
        "seconds"
    )

    print("=" * 65)

    print(
        "Results saved to:",
        RESULTS_FILE.name
    )


# ==========================================
# MAIN EVALUATION
# ==========================================

def main():

    with open(
        EVAL_FILE, "r", encoding="utf-8"
    ) as file:

        eval_tickets = json.load(file)

    results = []

    print("=" * 65)

    print("TICKETPILOT - WEEK 4 EVALUATION")

    print("Total tickets:", len(eval_tickets))

    print("=" * 65)

    for index, eval_ticket in enumerate(
        eval_tickets, start=1
    ):

        print(
            f"\nEvaluating ticket "
            f"{index}/{len(eval_tickets)}: "
            f"{eval_ticket['ticket_id']}"
        )

        result = evaluate_ticket(eval_ticket)

        results.append(result)

        print_ticket_result(result)

        # Save after every ticket to avoid
        # losing completed evaluation results.

        save_results(results)

        # Reduce Gemini rate-limit pressure.

        if index < len(eval_tickets):

            print(
                f"\nWaiting {REQUEST_DELAY} seconds "
                "before the next ticket..."
            )

            time.sleep(REQUEST_DELAY)

    summary = generate_summary(results)

    print_summary(summary)


if __name__ == "__main__":

    main()
