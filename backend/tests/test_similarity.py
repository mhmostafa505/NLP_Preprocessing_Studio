"""Cosine similarity and search tests."""
import numpy as np
import pytest

from backend.app.core.config import VectorizationOptions, VectorizerMethod
from backend.app.core.representation import vectorize_documents
from backend.app.core.similarity import (
    cosine_score,
    search_documents,
    similar_documents,
)

DOCUMENTS = [
    ["the", "cat", "sat", "on", "the", "mat"],
    ["the", "dog", "sat", "on", "the", "mat"],
    ["a", "rocket", "launched", "into", "space"],
]


def test_cosine_score_basics() -> None:
    assert cosine_score([1, 0], [1, 0]) == 1.0
    assert cosine_score([1, 0], [0, 1]) == 0.0
    assert cosine_score([0, 0], [1, 1]) == 0.0
    assert cosine_score([1, 1], [2, 2]) == pytest.approx(1.0)
    with pytest.raises(ValueError):
        cosine_score([1, 0], [1, 0, 0])


def test_similar_documents_ranking() -> None:
    result = similar_documents(
        DOCUMENTS,
        VectorizationOptions(method=VectorizerMethod.tfidf),
        top_k=5,
        min_score=0.1,
    )
    assert len(result.pairs) == 1
    pair = result.pairs[0]
    assert (pair["document_a"], pair["document_b"]) == (0, 1)
    assert pair["score"] > 0.6
    assert "sat" in pair["shared_terms"]
    assert result.stats["pairs_considered"] == 1
    assert result.stats["pairs_returned"] == 1
    assert result.stats["max_score"] == pair["score"]


def test_zero_similarity_pairs_are_omitted() -> None:
    result = similar_documents(
        [["cat"], ["rocket"]],
        VectorizationOptions(method=VectorizerMethod.bow),
        min_score=0.0,
    )
    assert result.pairs == []
    assert result.stats["pairs_considered"] == 0


def test_matrix_preview() -> None:
    result = similar_documents(DOCUMENTS, top_k=2)
    preview = np.asarray(result.stats["matrix_preview"])
    assert preview.shape == (3, 3)
    assert np.allclose(np.diag(preview), 1.0)
    assert result.stats["matrix_preview_truncated"] is False


def test_similarity_requires_two_documents() -> None:
    result = similar_documents([["cat"]])
    assert result.pairs == []
    assert any("two" in warning for warning in result.warnings)


def test_top_k_limits_pairs() -> None:
    documents = [["cat", "dog"], ["cat", "dog"], ["cat", "dog"]]
    result = similar_documents(documents, top_k=1)
    assert len(result.pairs) == 1
    assert result.stats["pairs_considered"] == 3


def test_search_rankings_and_matched_terms() -> None:
    result = search_documents(["rocket"], DOCUMENTS, top_k=3)
    assert result.results[0]["index"] == 2
    assert result.results[0]["matched_terms"] == ["rocket"]
    assert result.stats["matches"] == 1
    assert result.stats["top_score"] > 0

    cat = search_documents(["cat"], DOCUMENTS, top_k=2)
    assert cat.results[0]["index"] == 0
    assert "cat" in cat.results[0]["matched_terms"]


def test_search_with_persian_tokens() -> None:
    documents = [["کتاب", "خوب"], ["فیلم", "خوب"], ["موشک", "فضایی"]]
    result = search_documents(["کتاب"], documents, top_k=2)
    assert result.results[0]["index"] == 0
    assert result.results[0]["matched_terms"] == ["کتاب"]
    assert result.results[0]["score"] == pytest.approx(0.6228, abs=1e-3)


def test_search_with_no_overlap_warns() -> None:
    result = search_documents(["zzz"], DOCUMENTS)
    assert result.results == []
    assert any("no features" in warning for warning in result.warnings)


def test_search_respects_top_k() -> None:
    result = search_documents(["the", "cat"], DOCUMENTS, top_k=1)
    assert len(result.results) == 1


def test_search_uses_requested_representation() -> None:
    result = search_documents(
        ["cat"],
        DOCUMENTS,
        VectorizationOptions(method=VectorizerMethod.bow, ngram_min=1, ngram_max=1),
    )
    assert result.stats["method"] == "bow"
    assert result.stats["vectorization"]["ngram_range"] == [1, 1]


def test_invalid_query_type() -> None:
    with pytest.raises(TypeError):
        search_documents("cat", DOCUMENTS)  # type: ignore[arg-type]


def test_invalid_top_k_and_min_score() -> None:
    with pytest.raises(ValueError):
        similar_documents(DOCUMENTS, top_k=0)
    with pytest.raises(ValueError):
        similar_documents(DOCUMENTS, top_k=True)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        similar_documents(DOCUMENTS, min_score=1.5)
    with pytest.raises(ValueError):
        search_documents(["cat"], DOCUMENTS, min_score=-0.1)


def test_min_score_filters_weak_matches() -> None:
    result = similar_documents(DOCUMENTS, min_score=0.99)
    assert result.pairs == []


def test_precomputed_matrix_is_reused() -> None:
    options = VectorizationOptions(method=VectorizerMethod.tfidf)
    representation = vectorize_documents(DOCUMENTS, options)

    reused = similar_documents(DOCUMENTS, options, precomputed=representation)
    fresh = similar_documents(DOCUMENTS, options)

    assert reused.pairs == fresh.pairs
    assert reused.stats["vocabulary_size"] == representation.stats["vocabulary_size"]


def test_search_can_reuse_precomputed_matrix() -> None:
    options = VectorizationOptions(method=VectorizerMethod.tfidf)
    representation = vectorize_documents(DOCUMENTS, options)

    result = search_documents(["rocket"], DOCUMENTS, options, precomputed=representation)
    assert result.results[0]["index"] == 2
    assert result.stats["vocabulary_size"] == representation.stats["vocabulary_size"]
