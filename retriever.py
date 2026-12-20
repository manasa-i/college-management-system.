 
import os
import json
import math
import urllib.request
import urllib.error
from pathlib import Path

from rag.document_loader import load_document, create_chunks


BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

# Load the API key from the project's .env file
if ENV_PATH.exists():
    with open(ENV_PATH, "r", encoding="utf-8") as file:
        for line in file:
            name, separator, value = line.strip().partition("=")
            if separator and name.strip() == "GEMINI_API_KEY":
                os.environ["GEMINI_API_KEY"] = (
                    value.strip().strip('"').strip("'")
                )

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY was not found in .env")


def embed_text(text, task_type):
    """Convert text into a numerical embedding using Gemini."""

    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        "models/gemini-embedding-001:embedContent"
    )

    data = {
        "model": "models/gemini-embedding-001",
        "content": {
            "parts": [{"text": text}]
        },
        "taskType": task_type,
        "outputDimensionality": 768
    }

    request_data = json.dumps(data).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=request_data,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": API_KEY
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))

        return result["embedding"]["values"]

    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Gemini embedding API error ({error.code}): {details}"
        )


def cosine_similarity(vector_a, vector_b):
    """Calculate similarity between two embeddings."""

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0

    return dot_product / (magnitude_a * magnitude_b)


def build_retriever():

    print("Loading CMS college information...")

    document = load_document()

    print("Creating document chunks...")

    chunks = create_chunks(document)

    print("Generating semantic embeddings...")

    chunk_vectors = []

    for index, chunk in enumerate(chunks, start=1):

        print(f"Processing document section {index}/{len(chunks)}...")

        vector = embed_text(
            chunk,
            "RETRIEVAL_DOCUMENT"
        )

        chunk_vectors.append(vector)

    print("Semantic retriever created successfully!")

    return chunks, chunk_vectors


def search_documents(query, chunks, chunk_vectors, top_k=3):

    print("Understanding your question...")

    query_vector = embed_text(
        query,
        "RETRIEVAL_QUERY"
    )

    results = []

    for index, vector in enumerate(chunk_vectors):

        score = cosine_similarity(query_vector, vector)

        results.append({
            "text": chunks[index],
            "score": score
        })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]


if __name__ == "__main__":

    print("\nBuilding CMS semantic search system...")

    try:

        chunks, chunk_vectors = build_retriever()

        while True:

            question = input(
                "\nAsk a question (type exit to stop): "
            )

            if question.lower().strip() == "exit":
                break

            results = search_documents(
                question,
                chunks,
                chunk_vectors
            )

            print("\nRelevant information:\n")

            for result in results:

                print(result["text"])
                print("Similarity:", round(result["score"], 3))
                print("-" * 50)

    except Exception as error:

        print("ERROR:", error)
