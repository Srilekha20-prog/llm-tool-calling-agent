
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

BEFORE_FILE = BASE_DIR / "evaluation_results_before.json"
AFTER_FILE = BASE_DIR / "evaluation_results_after.json"
OUTPUT_FILE = BASE_DIR / "evaluation_comparison.json"


def load_results(path):

    with open(path, "r", encoding="utf-8") as file:

        return json.load(file)


# Extract accuracy from dictionary or number
def get_accuracy(value):

    if isinstance(value, dict):

        return value.get("accuracy")

    if isinstance(value, (int, float)):

        return value

    return None


def main():

    before = load_results(BEFORE_FILE)
    after = load_results(AFTER_FILE)

    before_summary = before["summary"]
    after_summary = after["summary"]

    metrics = [
        "classification_accuracy",
        "policy_citation_accuracy",
        "tool_call_accuracy",
        "escalation_accuracy",
        "uncertainty_handling_accuracy",
        "safe_execution_accuracy",
        "overall_accuracy"
    ]

    comparison = {}

    print("=" * 75)
    print("TICKETPILOT - BEFORE AND AFTER EVALUATION")
    print("=" * 75)

    print(
        f"{'Metric':<32}"
        f"{'Before':>12}"
        f"{'After':>12}"
        f"{'Change':>15}"
    )

    print("-" * 75)

    for metric in metrics:

        old = get_accuracy(
            before_summary.get(metric)
        )

        new = get_accuracy(
            after_summary.get(metric)
        )

        if old is None or new is None:

            continue

        improvement = round(new - old, 2)

        comparison[metric] = {
            "before": old,
            "after": new,
            "improvement_percentage_points": improvement
        }

        print(
            f"{metric:<32}"
            f"{old:>11.2f}%"
            f"{new:>11.2f}%"
            f"{improvement:>+12.2f} pp"
        )

    before_tickets = {
        item["ticket_id"]: item
        for item in before["results"]
    }

    fixed_tickets = []
    remaining_failures = []
    regressions = []

    print("\n" + "=" * 75)
    print("TICKET LEVEL COMPARISON")
    print("=" * 75)

    for item in after["results"]:

        ticket_id = item["ticket_id"]

        old_result = before_tickets.get(
            ticket_id, {}
        )

        old_passed = old_result.get(
            "passed", False
        )

        new_passed = item.get(
            "passed", False
        )

        if not old_passed and new_passed:

            fixed_tickets.append(ticket_id)

            print(ticket_id, "- FIXED")

        elif old_passed and not new_passed:

            regressions.append(ticket_id)

            print(ticket_id, "- REGRESSION")

        elif not new_passed:

            remaining_failures.append(ticket_id)

            print(ticket_id, "- STILL FAILING")

        else:

            print(ticket_id, "- PASS")

        if not new_passed:

            print(
                "Failed checks:",
                item.get("failed_checks", [])
            )

    baseline_accuracy = get_accuracy(
        before_summary["overall_accuracy"]
    )

    improved_accuracy = get_accuracy(
        after_summary["overall_accuracy"]
    )

    improvement = round(
        improved_accuracy - baseline_accuracy,
        2
    )

    print("\n" + "=" * 75)
    print("FINAL IMPROVEMENT SUMMARY")
    print("=" * 75)

    print(
        "Baseline passed tickets:",
        before_summary["passed_tickets"],
        "/",
        before_summary["total_tickets"]
    )

    print(
        "Improved passed tickets:",
        after_summary["passed_tickets"],
        "/",
        after_summary["total_tickets"]
    )

    print("Fixed tickets:", fixed_tickets)

    print(
        "Remaining failures:",
        remaining_failures
    )

    print("Regressions:", regressions)

    print(
        "Baseline accuracy:",
        str(baseline_accuracy) + "%"
    )

    print(
        "Improved accuracy:",
        str(improved_accuracy) + "%"
    )

    print(
        "Overall improvement:",
        improvement,
        "percentage points"
    )

    print(
        "Baseline average latency:",
        before_summary.get("average_latency_seconds"),
        "seconds"
    )

    print(
        "Improved average latency:",
        after_summary.get("average_latency_seconds"),
        "seconds"
    )

    output = {
        "before_summary": before_summary,
        "after_summary": after_summary,
        "metric_comparison": comparison,
        "fixed_tickets": fixed_tickets,
        "remaining_failures": remaining_failures,
        "regressions": regressions,
        "overall_improvement": improvement
    }

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(output, file, indent=4)

    print(
        "\nComparison saved to:",
        OUTPUT_FILE.name
    )


if __name__ == "__main__":

    main()
