import json
import math
import os
from collections import Counter, defaultdict

from preprocessing import preprocess_text


def load_documents(input_path: str) -> list[dict]:
    with open(input_path, "r", encoding="utf-8") as file:
        return json.load(file)


def build_inverted_index(documents: list[dict]) -> tuple[dict, dict]:
    inverted_index = defaultdict(dict)
    doc_term_freqs = {}

    for doc_id, doc in enumerate(documents):
        tokens = preprocess_text(doc["text"])
        term_counts = Counter(tokens)

        doc_term_freqs[str(doc_id)] = dict(term_counts)

        for term, freq in term_counts.items():
            inverted_index[term][str(doc_id)] = freq

    return dict(inverted_index), doc_term_freqs


def compute_idf(inverted_index: dict, total_docs: int) -> dict:
    idf = {}

    for term, postings in inverted_index.items():
        df = len(postings)
        idf[term] = math.log(total_docs / df) if df > 0 else 0.0

    return idf


def compute_tfidf(doc_term_freqs: dict, idf: dict) -> dict:
    tfidf = {}

    for doc_id, term_freqs in doc_term_freqs.items():
        doc_vector = {}
        total_terms = sum(term_freqs.values())

        for term, freq in term_freqs.items():
            tf = freq / total_terms
            doc_vector[term] = tf * idf.get(term, 0.0)

        tfidf[doc_id] = doc_vector

    return tfidf


def save_json(data: dict, output_path: str) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def build_all_indexes(input_path: str) -> None:
    documents = load_documents(input_path)

    inverted_index, doc_term_freqs = build_inverted_index(documents)
    idf = compute_idf(inverted_index, len(documents))
    tfidf = compute_tfidf(doc_term_freqs, idf)

    save_json(inverted_index, "data/processed/inverted_index.json")
    save_json(doc_term_freqs, "data/processed/doc_term_freqs.json")
    save_json(idf, "data/processed/idf.json")
    save_json(tfidf, "data/processed/tfidf.json")

    metadata = {
    str(i): {
        "url": doc["url"],
        "title": doc["title"],
        "snippet": doc["text"][:250]
    }
    for i, doc in enumerate(documents)
    }
    save_json(metadata, "data/processed/doc_metadata.json")

    print("[DONE] Built inverted index, IDF, TF-IDF, and metadata.")


if __name__ == "__main__":
    build_all_indexes("data/processed/clean_pages.json")