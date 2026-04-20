import json
import math
from collections import Counter

from preprocessing import preprocess_text


def load_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def build_query_vector(query: str, idf: dict) -> dict:
    tokens = preprocess_text(query)
    term_counts = Counter(tokens)

    total_terms = sum(term_counts.values())
    if total_terms == 0:
        return {}

    query_vector = {}
    for term, freq in term_counts.items():
        tf = freq / total_terms
        query_vector[term] = tf * idf.get(term, 0.0)

    return query_vector


def cosine_similarity(vec1: dict, vec2: dict) -> float:
    common_terms = set(vec1.keys()) & set(vec2.keys())
    dot_product = sum(vec1[term] * vec2[term] for term in common_terms)

    norm1 = math.sqrt(sum(value * value for value in vec1.values()))
    norm2 = math.sqrt(sum(value * value for value in vec2.values()))

    if norm1 == 0 or norm2 == 0:
        return 0.0

    return dot_product / (norm1 * norm2)


def search(query: str, top_k: int = 5) -> list[dict]:
    idf = load_json("data/processed/idf.json")
    tfidf = load_json("data/processed/tfidf.json")
    metadata = load_json("data/processed/doc_metadata.json")

    query_terms = set(preprocess_text(query))

    # 🔴 dacă query-ul e gol după preprocessing
    if not query_terms:
        return []

    query_vector = build_query_vector(query, idf)
    if not query_vector:
        return []

    scores = []

    for doc_id, doc_vector in tfidf.items():
        doc_terms = set(doc_vector.keys())

        if not query_terms & doc_terms:
            continue

        score = cosine_similarity(query_vector, doc_vector)

        if score < 0.01:
            continue

        title = metadata[doc_id]["title"].lower()

        title_bonus = sum(
            0.03 for t in query_terms if t in title
        )

        final_score = score + title_bonus

        scores.append((doc_id, final_score))

    scores.sort(key=lambda x: x[1], reverse=True)
    scores = scores[:top_k]

    return [
        {
            "title": metadata[doc]["title"],
            "url": metadata[doc]["url"],
            "score": round(score, 4),
            "snippet": metadata[doc]["snippet"]
        }
        for doc, score in scores
    ]


def print_results(query: str, top_k: int = 5) -> None:
    results = search(query, top_k)

    print(f"\nQuery: {query}")
    print("-" * 60)

    if not results:
        print("No results found.")
        return

    for idx, result in enumerate(results, start=1):
        print(f"{idx}. {result['title']}")
        print(f"   URL: {result['url']}")
        print(f"   Score: {result['score']:.4f}\n")


if __name__ == "__main__":
    while True:
        query = input("Enter query (or 'exit'): ").strip()

        if query.lower() == "exit":
            break

        print_results(query)