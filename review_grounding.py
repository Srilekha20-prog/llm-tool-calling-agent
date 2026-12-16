
import json

print("\n===== MANUAL POLICY GROUNDING REVIEW =====")

with open(
    "rag_triage_results.json",
    "r",
    encoding="utf-8"
) as file:
    results = json.load(file)

review_tickets = [
    "T001",
    "T002",
    "T003",
    "T008",
    "T009",
    "T010",
    "T011"
]

for result in results:

    if result["ticket_id"] not in review_tickets:
        continue

    print("\n" + "=" * 65)
    print("Ticket ID:", result["ticket_id"])
    print("Category:", result.get("category"))

    print("\nCUSTOMER REPLY:")
    print(result.get("reply", ""))

    print("\nCITED POLICY CONTENT:")

    sources = result.get("policy_sources", [])

    if not sources:
        print("No policy sources cited.")

    for source in sources:

        print("\nSource:", source["source"])
        print("Chunk ID:", source["chunk_id"])
        print("Policy text:", source["text"])

    print("\nCitation status:",
          result.get("citation_status"))

    print("Manual review required:",
          result.get("review_required"))

# Review unknown policy handling

with open(
    "unknown_policy_results.json",
    "r",
    encoding="utf-8"
) as file:
    unknown = json.load(file)

print("\n" + "=" * 65)
print("UNKNOWN POLICY REVIEW")

print("\nCustomer reply:")
print(unknown.get("reply", ""))

print("\nCannot confirm policy:",
      unknown.get("cannot_confirm_policy"))

print("Unknown policy test passed:",
      unknown.get("test_passed"))

print("\n===== MANUAL REVIEW OUTPUT COMPLETED =====")
