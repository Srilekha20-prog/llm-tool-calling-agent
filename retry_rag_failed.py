
import json
import time
import shutil

from rag_ticket_agent import process_ticket


RESULT_FILE = "rag_triage_results.json"


# Load existing tickets
with open(
    "tickets.json",
    "r",
    encoding="utf-8"
) as file:

    tickets = json.load(file)


# Load existing results
with open(
    RESULT_FILE,
    "r",
    encoding="utf-8"
) as file:

    results = json.load(file)


# Preserve original results
shutil.copyfile(
    RESULT_FILE,
    "rag_triage_results_before_retry.json"
)


ticket_map = {
    ticket["ticket_id"]: ticket
    for ticket in tickets
}


# Identify failed or flagged tickets
retry_ids = [
    result["ticket_id"]

    for result in results

    if (
        "error" in result
        or result.get("review_required", False)
        or result.get("safety_cap_hit", False)
    )
]


print("\n===== RAG RECOVERY SYSTEM =====")

print("Tickets requiring retry:", retry_ids)

print("Total tickets to retry:", len(retry_ids))

print("Waiting 65 seconds for API quota reset...")

time.sleep(65)


recovered = 0


for ticket_id in retry_ids:

    print("\n" + "=" * 65)

    print("RETRYING TICKET:", ticket_id)

    ticket = ticket_map[ticket_id]

    try:

        new_result = process_ticket(ticket)

        # Accept only completed results without flags
        successful = (
            bool(new_result.get("reply", "").strip())
            and new_result.get("category") is not None
            and not new_result.get("review_required")
            and not new_result.get("safety_cap_hit")
        )

        if successful:

            # Replace only the affected ticket
            for index, old_result in enumerate(results):

                if old_result["ticket_id"] == ticket_id:

                    results[index] = new_result

                    break

            recovered += 1

            print("\nRECOVERY SUCCESS:", ticket_id)

        else:

            print("\nREVIEW STILL REQUIRED:", ticket_id)

            print(
                new_result.get("review_reasons", [])
            )

            # Save the latest attempt separately
            with open(
                f"retry_review_{ticket_id}.json",
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    new_result,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

    except Exception as error:

        print("\nRETRY FAILED:", ticket_id)

        print("Reason:", error)

    # Save progress after each ticket
    with open(
        RESULT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("Progress saved.")

    print("Waiting 10 seconds before next ticket...")

    time.sleep(10)


print("\n===== RECOVERY SUMMARY =====")

print("Tickets retried:", len(retry_ids))

print("Successfully recovered:", recovered)

print(
    "Remaining issues:",
    len(retry_ids) - recovered
)

print("Updated results saved to:", RESULT_FILE)

print("\n===== RECOVERY COMPLETED =====")
