# /// script
# requires-python = ">=3.9"
# dependencies = [
#     "sentence-transformers",
#     "rapidfuzz",
# ]
# ///
"""Similarity measures for comparing a translation with a reference.

Usage: uv run judge_tools.py FILE_A FILE_B
Prints JSON: {"levenshtein_sim": ..., "cosine_sim": ..., "cosine_dist": ...}
"""
import argparse
import json
import sys

from rapidfuzz.distance import Levenshtein

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
_model = None


def _get_model():
    """Load the embedding model once and reuse it."""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer

        _model = SentenceTransformer(MODEL_NAME)
    return _model


def levenshtein_sim(a: str, b: str) -> float:
    """Character-level similarity: 1 - edit_distance / max(len(a), len(b))."""
    longest = max(len(a), len(b))
    if longest == 0:
        return 1.0
    return 1.0 - Levenshtein.distance(a, b) / longest


def cosine_sim(a: str, b: str) -> float:
    """Semantic similarity: dot product of the two normalized sentence embeddings."""
    emb = _get_model().encode([a, b], normalize_embeddings=True)
    return float(emb[0] @ emb[1])


def cosine_dist(a: str, b: str) -> float:
    """Semantic distance: 1 - cosine_sim."""
    return 1.0 - cosine_sim(a, b)


def compare(a: str, b: str) -> dict:
    """Return every measure for the pair, computing the embeddings only once."""
    cs = cosine_sim(a, b)
    return {
        "levenshtein_sim": round(levenshtein_sim(a, b), 4),
        "cosine_sim": round(cs, 4),
        "cosine_dist": round(1.0 - cs, 4),
    }


def _read(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read().strip()


def main():
    p = argparse.ArgumentParser(description="Compare two text files.")
    p.add_argument("file_a")
    p.add_argument("file_b")
    args = p.parse_args()
    result = compare(_read(args.file_a), _read(args.file_b))
    json.dump(result, sys.stdout)
    print()


if __name__ == "__main__":
    main()
