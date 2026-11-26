"""Cosine similarity over BoW/TF-IDF vectors.

Cosine compares direction, not length: a short document and a long document
about the same topic can still score close to 1.  The module offers both views
the course asks for:

* **pairwise** similarity between every pair of documents;
* **search** for the documents closest to a query.

Both reuse the exact vectorizer built by :mod:`representation`; the query is
transformed with the training vocabulary instead of fitting a new one.  Scores
are only as meaningful (and only as honest) as the tokens that survived the
previous stages.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

from backend.app.core.config import VectorizationOptions
from backend.app.core.representation import VectorizationResult, vectorize_documents


@dataclass
class SimilarityResult:
    pairs: list[dict[str, Any]]
    stats: dict[str, Any]
    warnings: list[str] = field(default_factory=list)


@dataclass
class SearchResult:
    results: list[dict[str, Any]]
    stats: dict[str, Any]
    warnings: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def cosine_score(a: Any, b: Any) -> float:
    """Cosine similarity between two 1-D vectors (0.0 for a zero vector)."""
    vector_a = np.asarray(a, dtype=float).ravel()
    vector_b = np.asarray(b, dtype=float).ravel()
    if vector_a.shape != vector_b.shape:
        raise ValueError("vectors must have the same length")
    denominator = float(np.linalg.norm(vector_a) * np.linalg.norm(vector_b))
    if denominator == 0.0:
        return 0.0
    return float(np.dot(vector_a, vector_b) / denominator)


def _shared_terms(
    matrix: Any,
    document_a: int,
    document_b: int,
    names: list[str],
    limit: int = 5,
) -> list[str]:
    shared = matrix.getrow(document_a).minimum(matrix.getrow(document_b)).tocoo()
    if shared.nnz == 0:
        return []
    order = np.argsort(-shared.data, kind="stable")[:limit]
    return [names[shared.col[position]] for position in order]


def _query_matched_terms(
    query_vector: Any,
    matrix: Any,
    document: int,
    names: list[str],
    limit: int = 5,
) -> list[str]:
    shared = query_vector.getrow(0).minimum(matrix.getrow(document)).tocoo()
    if shared.nnz == 0:
        return []
    order = np.argsort(-shared.data, kind="stable")[:limit]
    return [names[shared.col[position]] for position in order]


def _validate_top_k(top_k: int) -> int:
    if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k < 1:
        raise ValueError("top_k must be a positive integer")
    return top_k


def _validate_min_score(min_score: float) -> float:
    value = float(min_score)
    if not 0.0 <= value <= 1.0:
        raise ValueError("min_score must be between 0.0 and 1.0")
    return value


def _vectorization_summary(result: VectorizationResult) -> dict[str, Any]:
    return {
        "method": result.stats["method"],
        "documents": result.stats["documents"],
        "vocabulary_size": result.stats["vocabulary_size"],
        "ngram_range": result.stats["ngram_range"],
        "sparsity": result.stats["sparsity"],
    }


# ---------------------------------------------------------------------------
# Pairwise similarity
# ---------------------------------------------------------------------------
def similar_documents(
    documents: list[list[str]],
    options: VectorizationOptions | None = None,
    top_k: int = 5,
    min_score: float = 0.0,
    precomputed: VectorizationResult | None = None,
) -> SimilarityResult:
    """Return the highest-scoring document pairs.

    Zero-similarity pairs are omitted: they only add noise to the table.
    Pass ``precomputed`` to reuse a matrix that was already fitted on exactly
    these documents (the full pipeline does this to avoid fitting twice).
    """
    top_k = _validate_top_k(top_k)
    min_score = _validate_min_score(min_score)

    result = precomputed if precomputed is not None else vectorize_documents(documents, options)
    warnings = list(result.warnings)
    stats: dict[str, Any] = {
        "documents": result.stats["documents"],
        "vocabulary_size": result.stats["vocabulary_size"],
        "method": result.stats["method"],
        "top_k": top_k,
        "min_score": min_score,
        "pairs_considered": 0,
        "pairs_returned": 0,
        "vectorization": _vectorization_summary(result),
    }

    if result.matrix is None or result.matrix.shape[0] < 2:
        warnings.append(
            "At least two non-empty documents are required for pairwise similarity."
        )
        return SimilarityResult([], stats, warnings)

    from sklearn.metrics.pairwise import cosine_similarity

    similarity = cosine_similarity(result.matrix)
    document_count = result.matrix.shape[0]
    candidates: list[dict[str, Any]] = []
    for left in range(document_count):
        for right in range(left + 1, document_count):
            score = float(similarity[left, right])
            if score <= 0.0 or score < min_score:
                continue
            candidates.append(
                {
                    "document_a": left,
                    "document_b": right,
                    "score": round(score, 4),
                    "shared_terms": _shared_terms(
                        result.matrix, left, right, result.feature_names
                    ),
                }
            )

    candidates.sort(
        key=lambda pair: (-pair["score"], pair["document_a"], pair["document_b"])
    )
    selected = candidates[:top_k]

    stats["pairs_considered"] = len(candidates)
    stats["pairs_returned"] = len(selected)
    stats["max_score"] = selected[0]["score"] if selected else 0.0

    if document_count <= 20:
        stats["matrix_preview"] = np.round(similarity, 4).tolist()
        stats["matrix_preview_truncated"] = False
    else:
        stats["matrix_preview_truncated"] = True
        warnings.append(
            "The similarity matrix preview was omitted because there are more than 20 documents."
        )

    return SimilarityResult(selected, stats, warnings)


# ---------------------------------------------------------------------------
# Query search
# ---------------------------------------------------------------------------
def search_documents(
    query: list[str],
    documents: list[list[str]],
    options: VectorizationOptions | None = None,
    top_k: int = 5,
    min_score: float = 0.0,
    precomputed: VectorizationResult | None = None,
) -> SearchResult:
    """Rank documents by cosine similarity to a tokenised query."""
    if not isinstance(query, (list, tuple)):
        raise TypeError("query must be a list of tokens")
    query_tokens = [str(token) for token in query]
    top_k = _validate_top_k(top_k)
    min_score = _validate_min_score(min_score)

    result = precomputed if precomputed is not None else vectorize_documents(documents, options)
    warnings = list(result.warnings)

    stats: dict[str, Any] = {
        "documents": result.stats["documents"],
        "vocabulary_size": result.stats["vocabulary_size"],
        "method": result.stats["method"],
        "query_length": len(query_tokens),
        "top_k": top_k,
        "min_score": min_score,
        "matches": 0,
        "vectorization": _vectorization_summary(result),
    }

    if result.matrix is None or result.vectorizer is None or not result.feature_names:
        warnings.append("No vocabulary is available for the query.")
        return SearchResult([], stats, warnings)

    query_vector = result.vectorizer.transform([query_tokens])
    if query_vector.nnz == 0:
        warnings.append("The query shares no features with the documents.")
        return SearchResult([], stats, warnings)

    from sklearn.metrics.pairwise import cosine_similarity

    scores = cosine_similarity(query_vector, result.matrix).ravel()
    order = np.argsort(-scores, kind="stable")

    matches: list[dict[str, Any]] = []
    for index in order:
        score = float(scores[index])
        if score <= 0.0 or score < min_score:
            continue
        matches.append(
            {
                "index": int(index),
                "score": round(score, 4),
                "matched_terms": _query_matched_terms(
                    query_vector, result.matrix, int(index), result.feature_names
                ),
            }
        )
        if len(matches) >= top_k:
            break

    stats["matches"] = len(matches)
    stats["top_score"] = matches[0]["score"] if matches else 0.0

    return SearchResult(matches, stats, warnings)
