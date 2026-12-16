
import json


# Load saved RAG results
with open(
    "rag_triage_results.json",
    "r",
    encoding="utf-8"
) as file:

    results = json.load(file)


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


correct_categories = 0
valid_replies = 0
retrieval_count = 0
citation_count = 0
invalid_citation_count = 0
safety_cap_count = 0
review_count = 0
failed_count = 0
total_tool_calls = 0


print("\n===== TICKETPILOT WEEK 3 FINAL TEST =====")


for result in results:

    ticket_id = result["ticket_id"]

    print("\n" + "-" * 65)

    print("Ticket ID:", ticket_id)

    if "error" in result:

        failed_count += 1

        print("ERROR:", result["error"])

        continue

    expected = expected_categories.get(ticket_id)

    actual = result.get("category")

    category_correct = actual == expected

    if category_correct:
        correct_categories += 1

    if result.get("reply", "").strip():
        valid_replies += 1

    if result.get("retrieval_successful"):
        retrieval_count += 1

    if result.get("valid_citations"):
        citation_count += 1

    if result.get("invalid_citations"):
        invalid_citation_count += 1

    if result.get("safety_cap_hit"):
        safety_cap_count += 1

    if result.get("review_required"):
        review_count += 1

    total_tool_calls += len(
        result.get("tools_called", [])
    )

    print("Expected category:", expected)

    print("Actual category:", actual)

    print(
        "Classification:",
        "PASS" if category_correct else "FAIL"
    )

    print(
        "Policy retrieval:",
        result.get("retrieval_successful")
    )

    print(
        "Citation status:",
        result.get("citation_status")
    )

    print("Policy sources:")

    sources = result.get("policy_sources", [])

    if sources:

        for source in sources:

            print(
                f"- {source['source']} | "
                f"{source['chunk_id']}"
            )

    else:

        print("None")

    print(
        "Manual review required:",
        result.get("review_required")
    )

    for reason in result.get("review_reasons", []):

        print("Review reason:", reason)


# Find refund-related ticket results
refund_tickets = [
    result for result in results
    if result["ticket_id"] in ["T002", "T008"]
]


refund_policy_cited = any(
    source["source"] == "refund_policy.txt"

    for result in refund_tickets

    for source in result.get("policy_sources", [])
)


# Load unknown policy test result
with open(
    "unknown_policy_results.json",
    "r",
    encoding="utf-8"
) as file:

    unknown_result = json.load(file)


# Check duplicate payment improvement
duplicate_ticket = next(
    (
        result for result in results
        if result["ticket_id"] == "T003"
    ),
    {}
)


duplicate_improvement_preserved = (
    "escalate_to_human"
    in duplicate_ticket.get("tools_called", [])

    and

    "check_refund_eligibility"
    not in duplicate_ticket.get("tools_called", [])
)


# Calculate classification accuracy
accuracy = (
    correct_categories
    / len(expected_categories)
) * 100


print("\n" + "=" * 65)

print("===== FINAL PERFORMANCE SUMMARY =====")

print("Total expected tickets:", len(expected_categories))

print("Correct classifications:", correct_categories)

print("Classification accuracy:", round(accuracy, 2), "%")

print("Replies generated:", valid_replies)

print("Successful policy retrievals:", retrieval_count)

print("Tickets with valid citations:", citation_count)

print("Tickets with invalid citations:", invalid_citation_count)

print("Safety cap triggered:", safety_cap_count)

print("Failed tickets:", failed_count)

print("Tickets requiring review:", review_count)

print("Total tool calls:", total_tool_calls)


# Final automated verification
checks = {
    "All 12 unique tickets processed": (
        len(results) == 12
        and
        {result["ticket_id"] for result in results}
        == set(expected_categories)
    ),

    "All classifications correct": (
        correct_categories == 12
    ),

    "All replies generated": (
        valid_replies == 12
    ),

    "At least 3 tickets use policy retrieval": (
        retrieval_count >= 3
    ),

    "Refund policy correctly referenced": (
        refund_policy_cited
    ),

    "Unknown policy test passed": (
        unknown_result.get("test_passed", False)
    ),

    "No invalid citation IDs": (
        invalid_citation_count == 0
    ),

    "No safety cap triggered": (
        safety_cap_count == 0
    ),

    "No failed tickets": (
        failed_count == 0
    ),

    "No unresolved review flags": (
        review_count == 0
    ),

    "Week 2 improvement preserved": (
        duplicate_improvement_preserved
    )
}


print("\n===== FINAL REQUIREMENT VERIFICATION =====")


for check, status in checks.items():

    print(
        f"{check}: "
        f"{'PASS' if status else 'FAIL'}"
    )


print("\n===== FINAL RESULT =====")


if all(checks.values()):

    print("ALL AUTOMATED RAG TESTS PASSED")

else:

    print("SOME TESTS REQUIRE REVIEW")


print(
    "\nManual policy grounding review "
    "and cache verification are still required."
)
