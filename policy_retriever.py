import math
import os
import json
import hashlib

from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types


# Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found.")

client = genai.Client(api_key=api_key)


# Configuration
BASE_DIR = Path(__file__).resolve().parent

POLICY_DIR = BASE_DIR / "policy_docs"

CACHE_FILE = BASE_DIR / "embedding_cache.json"

EMBEDDING_MODEL = "gemini-embedding-001"

CHUNK_SIZE = 250

CHUNK_OVERLAP = 30


# Divide text into smaller chunks
def chunk_text(
    text,
    chunk_size=CHUNK_SIZE,
    overlap=CHUNK_OVERLAP
):

    if chunk_size <= 0 or not 0 <= overlap < chunk_size:
        raise ValueError("Invalid chunk size or overlap.")

    words = text.split()

    chunks = []

    start = 0

    while start < len(words):

        end = start + chunk_size

        chunk = " ".join(words[start:end])

        chunks.append(chunk)

        if end >= len(words):
            break

        start = end - overlap

    return chunks


# Generate a unique hash for each chunk
def generate_hash(text):

    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()


# Load existing embedding cache
def load_cache():

    if CACHE_FILE.exists():

        with open(
            CACHE_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            cache = json.load(file)

        if cache.get("model") == EMBEDDING_MODEL:
            return cache.get("vectors", {})

    return {}


# Save embeddings to JSON cache
def save_cache(cache):

    with open(
        CACHE_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            {
                "model": EMBEDDING_MODEL,
                "vectors": cache
            },
            file,
            indent=2
        )


# Generate a vector embedding
def generate_embedding(
    text,
    task_type="RETRIEVAL_DOCUMENT"
):

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(
            task_type=task_type
        )
    )

    return list(response.embeddings[0].values)


# Build policy knowledge base
def build_knowledge_base():

    cache = load_cache()

    knowledge_base = []

    cache_hits = 0

    new_embeddings = 0

    policy_files = sorted(
        POLICY_DIR.glob("*.txt")
    )

    if not policy_files:
        raise FileNotFoundError(
            "No policy documents found."
        )

    print("\n===== BUILDING POLICY KNOWLEDGE BASE =====")

    print("Policy documents found:", len(policy_files))

    for policy_file in policy_files:

        text = policy_file.read_text(
            encoding="utf-8-sig"
        )

        chunks = chunk_text(text)

        print("\nDocument:", policy_file.name)

        print("Chunks:", len(chunks))

        for index, chunk in enumerate(chunks, start=1):

            chunk_id = (
                f"{policy_file.stem}_chunk_{index}"
            )

            chunk_hash = generate_hash(chunk)

            # Reuse cached embedding
            if chunk_hash in cache:

                embedding = cache[chunk_hash]

                cache_hits += 1

                print("CACHE HIT:", chunk_id)

            # Generate a new embedding
            else:

                print("GENERATING EMBEDDING:", chunk_id)

                embedding = generate_embedding(chunk)

                cache[chunk_hash] = embedding

                new_embeddings += 1

                # Save immediately to preserve progress
                save_cache(cache)

            knowledge_base.append({
                "chunk_id": chunk_id,
                "source": policy_file.name,
                "text": chunk,
                "hash": chunk_hash,
                "embedding": embedding
            })

    print("\n===== KNOWLEDGE BASE SUMMARY =====")

    print("Total documents:", len(policy_files))

    print("Total chunks:", len(knowledge_base))

    print("New embeddings generated:", new_embeddings)

    print("Cached embeddings reused:", cache_hits)

    print("Cache file:", CACHE_FILE.name)

    return knowledge_base



# Store knowledge base in memory
KNOWLEDGE_BASE = None


# Calculate cosine similarity
def cosine_similarity(vector_a, vector_b):

    if len(vector_a) != len(vector_b):
        raise ValueError("Vector dimensions do not match.")

    dot_product = sum(
        a * b
        for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = math.sqrt(
        sum(a * a for a in vector_a)
    )

    magnitude_b = math.sqrt(
        sum(b * b for b in vector_b)
    )

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (
        magnitude_a * magnitude_b
    )


# Search relevant company policy documents
def search_policy_docs(
    query: str,
    top_k: int = 3
) -> dict:

    global KNOWLEDGE_BASE

    if not query.strip():
        return {
            "query": query,
            "results": [],
            "message": "Search query cannot be empty."
        }

    if top_k < 1:
        return {
            "query": query,
            "results": [],
            "message": "top_k must be at least 1."
        }

    # Load knowledge base only once per execution
    if KNOWLEDGE_BASE is None:

        KNOWLEDGE_BASE = build_knowledge_base()

    print("\n===== POLICY RETRIEVAL =====")

    print("Search query:", query)

    print("Top K:", top_k)

    # Generate embedding for customer query
    query_embedding = generate_embedding(
        query,
        task_type="RETRIEVAL_QUERY"
    )

    scored_chunks = []

    # Compare query with each policy chunk
    for item in KNOWLEDGE_BASE:

        score = cosine_similarity(
            query_embedding,
            item["embedding"]
        )

        scored_chunks.append({
            "chunk_id": item["chunk_id"],
            "source": item["source"],
            "text": item["text"],
            "similarity_score": round(score, 4)
        })

    # Sort chunks from highest to lowest similarity
    scored_chunks.sort(
        key=lambda item: item["similarity_score"],
        reverse=True
    )

    # Select the most relevant chunks
    results = scored_chunks[:top_k]

    print("\nRetrieved policy chunks:")

    for result in results:

        print("\nSource:", result["source"])

        print("Chunk ID:", result["chunk_id"])

        print(
            "Similarity:",
            result["similarity_score"]
        )

        print("Policy content:", result["text"])

    return {
        "query": query,
        "top_k": top_k,
        "results": results,
        "message": (
            "These are candidate policy chunks. "
            "Use only rules explicitly supported "
            "by the retrieved text. If the requested "
            "policy is not covered, state that "
            "it cannot be confirmed."
        )
    }

# Test policy retrieval
if __name__ == "__main__":

    test_queries = [
        "Can I cancel my order before it is shipped?",
        "How many days does standard delivery take?",
        "What should I do if I am charged twice?"
    ]

    print("\n===== TICKETPILOT RAG RETRIEVAL TEST =====")

    for index, query in enumerate(
        test_queries,
        start=1
    ):

        print("\n" + "=" * 65)

        print("TEST QUERY:", index)

        result = search_policy_docs(
            query,
            top_k=3
        )

        print("\n===== RETRIEVAL SUMMARY =====")

        print("Query:", result["query"])

        for rank, item in enumerate(
            result["results"],
            start=1
        ):

            print(
                f"Rank {rank}: "
                f"{item['source']} | "
                f"Score: {item['similarity_score']}"
            )

    print("\n===== RETRIEVAL TEST COMPLETED =====")
