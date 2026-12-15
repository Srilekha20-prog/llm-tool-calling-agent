
import json
import time

from ticket_agent import process_ticket

# Load support tickets
with open("tickets.json", "r", encoding="utf-8") as file:
    tickets = json.load(file)

# Load existing results
with open("triage_results.json", "r", encoding="utf-8") as file:
    results = json.load(file)

print("\n===== RETRY FAILED TICKETS =====")

for index, result in enumerate(results):

    if "error" not in result:
        continue

    ticket_id = result["ticket_id"]

    ticket = next(
        t for t in tickets
        if t["ticket_id"] == ticket_id
    )

    print("\nRetrying ticket:", ticket_id)

    # Maximum three retry attempts
    for attempt in range(1, 4):

        try:

            print(f"Attempt {attempt} of 3")

            new_result = process_ticket(ticket)

            if (
                not new_result.get("category")
                or not new_result.get("reply")
                or new_result["reply"] == "No reply generated."
                or new_result.get("safety_cap_hit")
            ):
                raise RuntimeError("Incomplete ticket result.")

            results[index] = new_result

            print("\nSUCCESS:", ticket_id)

            break

        except Exception as error:

            print("Error:", error)

            if attempt < 3:
                wait_time = attempt * 15

                print(f"Retrying after {wait_time} seconds...")

                time.sleep(wait_time)

            else:
                print("Retry unsuccessful. Try again later.")

# Save updated results
with open("triage_results.json", "w", encoding="utf-8") as file:
    json.dump(
        results,
        file,
        indent=4,
        ensure_ascii=False
    )

print("\nUpdated results saved.")

print("\n===== RETRY PROCESS COMPLETED =====")
