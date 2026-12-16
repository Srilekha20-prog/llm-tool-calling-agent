
import json
import hashlib
from unittest.mock import patch

import policy_retriever as retriever


print("\n===== EMBEDDING CACHE VERIFICATION =====")

cache_file = retriever.CACHE_FILE

if not cache_file.exists():
    raise FileNotFoundError("Embedding cache not found.")

# Record cache before testing
before_hash = hashlib.sha256(
    cache_file.read_bytes()
).hexdigest()

# Prevent new embedding API calls
with patch.object(
    retriever,
    "generate_embedding",
    side_effect=AssertionError(
        "Unexpected new embedding generation!"
    )
) as mock_embedding:

    print("\n--- First Knowledge Base Load ---")

    first_load = retriever.build_knowledge_base()

    print("\n--- Second Knowledge Base Load ---")

    second_load = retriever.build_knowledge_base()

    embedding_calls = mock_embedding.call_count

# Record cache after testing
after_hash = hashlib.sha256(
    cache_file.read_bytes()
).hexdigest()

with open(cache_file, "r", encoding="utf-8") as file:
    cache = json.load(file)

cached_vectors = cache.get("vectors", {})

checks = {
    "Cache file exists": cache_file.exists(),

    "Policy chunks loaded": len(first_load) > 0,

    "Both loads contain identical chunks":
        first_load == second_load,

    "All chunk embeddings cached":
        all(
            chunk["hash"] in cached_vectors
            for chunk in first_load
        ),

    "Correct embedding model":
        cache.get("model") == retriever.EMBEDDING_MODEL,

    "No new embedding API calls":
        embedding_calls == 0,

    "Cache file unchanged":
        before_hash == after_hash
}

print("\n===== CACHE TEST RESULTS =====")

for name, passed in checks.items():

    print(
        name + ":",
        "PASS" if passed else "FAIL"
    )

print("\nTotal policy chunks:", len(first_load))
print("Cached embeddings:", len(cached_vectors))
print("New embedding API calls:", embedding_calls)

all_passed = all(checks.values())

results = {
    "total_policy_chunks": len(first_load),
    "cached_embeddings": len(cached_vectors),
    "new_embedding_api_calls": embedding_calls,
    "checks": checks,
    "test_passed": all_passed
}

with open(
    "cache_test_results.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(results, file, indent=4)

print("\n===== FINAL CACHE RESULT =====")

if all_passed:
    print("ALL CACHE TESTS PASSED")
else:
    print("CACHE TESTS REQUIRE REVIEW")

print("\nResults saved to cache_test_results.json")
