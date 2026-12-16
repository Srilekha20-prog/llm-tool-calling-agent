
import json
from rag_ticket_agent import process_ticket

print("\n===== PRODUCT GROUNDING TEST =====")

with open("tickets.json", "r", encoding="utf-8") as file:
    tickets = json.load(file)

ticket = next(
    ticket for ticket in tickets
    if ticket["ticket_id"] == "T011"
)

# Load previous results
with open(
    "rag_triage_results.json",
    "r",
    encoding="utf-8"
) as file:
    results = json.load(file)

old_result = next(
    result for result in results
    if result["ticket_id"] == "T011"
)

print("\n===== BEFORE IMPROVEMENT =====")
print(old_result["reply"])

# Generate improved response
new_result = process_ticket(ticket)

print("\n===== AFTER IMPROVEMENT =====")
print(new_result["reply"])

reply = new_result["reply"].lower()

limitation_phrases = [
    "cannot verify",
    "cannot confirm",
    "unable to confirm",
    "unable to verify",
    "do not have access",
    "don't have access",
    "not have access",
    "cannot provide specific",
    "cannot check"
]

checks = {
    "Correct classification":
        new_result["category"] == "other",

    "Reply generated":
        bool(reply.strip()),

    "Information limitation acknowledged":
        any(
            phrase in reply
            for phrase in limitation_phrases
        ),

    "No invalid citations":
        not new_result["invalid_citations"],

    "No safety cap":
        not new_result["safety_cap_hit"],

    "No tool errors":
        not new_result["tool_errors"],

    "No unresolved review flags":
        not new_result["review_required"]
}

print("\n===== TEST RESULTS =====")

for name, passed in checks.items():
    print(name + ":", "PASS" if passed else "FAIL")

all_passed = all(checks.values())

comparison = {
    "ticket_id": "T011",
    "before": old_result,
    "after": new_result,
    "checks": checks,
    "automated_test_passed": all_passed
}

with open(
    "product_grounding_results.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(comparison, file, indent=4)

print("\n===== FINAL RESULT =====")

if all_passed:

    print("AUTOMATED PRODUCT GROUNDING TEST PASSED")

    print("\nReview the new reply carefully.")
    print("Does it avoid unsupported product claims?")

    approval = input(
        "Approve the new reply? (yes/no): "
    ).strip().lower()

    if approval == "yes":

        for index, result in enumerate(results):

            if result["ticket_id"] == "T011":
                results[index] = new_result
                break

        with open(
            "rag_triage_results.json",
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                results,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("T011 updated successfully.")

    else:
        print("Original results preserved.")

else:
    print("PRODUCT GROUNDING TEST REQUIRES REVIEW")

print("\nComparison saved to product_grounding_results.json")

