"""BoW and TF-IDF representation tests."""
import numpy as np
import pytest

from backend.app.core.config import VectorizationOptions, VectorizerMethod
from backend.app.core.representation import vectorize_documents


def test_bow_counts_and_vocabulary() -> None:
    result = vectorize_documents(
        [["cat", "dog", "cat"], ["dog", "bird"]],
        VectorizationOptions(
            method=VectorizerMethod.bow, ngram_min=1, ngram_max=1, lowercase=False
        ),
    )
    assert result.feature_names == ["bird", "cat", "dog"]
    matrix = result.matrix.toarray()
    cat = result.feature_names.index("cat")
    dog = result.feature_names.index("dog")
    bird = result.feature_names.index("bird")
    assert matrix[0, cat] == 2
    assert matrix[0, dog] == 1
    assert matrix[0, bird] == 0
    assert matrix[1, dog] == 1
    assert matrix[1, bird] == 1
    assert result.stats["method"] == "bow"
    assert result.stats["weight_note"] == "weights are term counts"


def test_tfidf_downweights_common_terms_and_normalises_rows() -> None:
    result = vectorize_documents(
        [["cat", "cat", "dog"], ["cat", "bird"]],
        VectorizationOptions(
            method=VectorizerMethod.tfidf, ngram_min=1, ngram_max=1
        ),
    )
    idf = {
        term: value
        for term, value in zip(result.feature_names, result.vectorizer.idf_)
    }
    assert idf["bird"] > idf["cat"]
    norms = np.linalg.norm(result.matrix.toarray(), axis=1)
    assert np.allclose(norms, 1.0)
    assert result.stats["weight_note"].startswith("weights are L2-normalised")


def test_bigram_features() -> None:
    result = vectorize_documents(
        [["machine", "learning", "is", "fun"]],
        VectorizationOptions(method=VectorizerMethod.bow, ngram_min=1, ngram_max=2),
    )
    assert "machine" in result.feature_names
    assert "machine learning" in result.feature_names
    assert "learning is" in result.feature_names
    assert "learning is fun" not in result.feature_names


def test_binary_counts_presence() -> None:
    result = vectorize_documents(
        [["cat", "cat", "dog"]],
        VectorizationOptions(
            method=VectorizerMethod.bow, ngram_min=1, ngram_max=1, binary=True
        ),
    )
    row = result.matrix.toarray()[0]
    assert row[result.feature_names.index("cat")] == 1
    assert result.stats["binary"] is True


def test_min_df_removes_rare_terms() -> None:
    result = vectorize_documents(
        [["rare", "common"], ["common", "other"], ["common", "third"]],
        VectorizationOptions(
            method=VectorizerMethod.bow, ngram_min=1, ngram_max=1, min_df=2
        ),
    )
    assert result.feature_names == ["common"]


def test_min_df_larger_than_corpus_falls_back_to_one() -> None:
    result = vectorize_documents(
        [["cat"], ["dog"]],
        VectorizationOptions(
            method=VectorizerMethod.bow, ngram_min=1, ngram_max=1, min_df=5
        ),
    )
    assert result.stats["vocabulary_size"] == 2
    assert any("min_df=5" in warning for warning in result.warnings)


def test_lowercase_setting() -> None:
    lowered = vectorize_documents(
        [["Cat", "DOG"]],
        VectorizationOptions(
            method=VectorizerMethod.bow, ngram_min=1, ngram_max=1, lowercase=True
        ),
    )
    preserved = vectorize_documents(
        [["Cat", "DOG"]],
        VectorizationOptions(
            method=VectorizerMethod.bow, ngram_min=1, ngram_max=1, lowercase=False
        ),
    )
    assert lowered.feature_names == ["cat", "dog"]
    assert preserved.feature_names == ["Cat", "DOG"]


def test_persian_tokens() -> None:
    result = vectorize_documents(
        [["کتاب", "خوب"], ["فیلم", "خوب"]],
        VectorizationOptions(method=VectorizerMethod.tfidf, ngram_min=1, ngram_max=1),
    )
    assert "کتاب" in result.feature_names
    assert "فیلم" in result.feature_names
    assert result.stats["vocabulary_size"] == 3


def test_top_terms_and_per_document_terms() -> None:
    result = vectorize_documents(
        [["cat", "cat", "dog"], ["cat", "bird"]],
        VectorizationOptions(method=VectorizerMethod.bow, ngram_min=1, ngram_max=1),
    )
    assert result.stats["top_terms"][0]["term"] == "cat"
    assert result.stats["top_terms"][0]["weight"] == 3.0
    assert result.stats["top_terms"][0]["df"] == 2
    assert result.stats["documents_top_terms"][0]["document"] == 0
    assert result.stats["documents_top_terms"][0]["terms"][0]["term"] == "cat"


def test_lowercase_preserves_cleaning_placeholders() -> None:
    result = vectorize_documents(
        [["<NUM>", "Book"], ["<URL>", "book"]],
        VectorizationOptions(method=VectorizerMethod.bow, ngram_min=1, ngram_max=1),
    )
    assert "<NUM>" in result.feature_names
    assert "<URL>" in result.feature_names
    assert "<num>" not in result.feature_names
    assert "<url>" not in result.feature_names


def test_term_matrix_uses_exact_weights_not_per_document_top_five() -> None:
    documents = [
        ["alpha", "alpha", "beta", "gamma", "delta", "epsilon"],
        ["alpha", "beta", "zeta", "eta", "theta", "iota"],
    ]
    result = vectorize_documents(
        documents,
        VectorizationOptions(method=VectorizerMethod.bow, ngram_min=1, ngram_max=1),
    )
    terms = result.stats["term_matrix_terms"]
    dense = result.matrix.toarray()
    assert terms
    for row in result.stats["term_matrix"]:
        for column, term in enumerate(terms):
            feature = result.feature_names.index(term)
            assert row["weights"][column] == pytest.approx(
                dense[row["document"], feature]
            )


def test_tfidf_top_terms_expose_idf_but_bow_does_not() -> None:
    tfidf = vectorize_documents(
        [["cat", "dog"], ["cat", "bird"]],
        VectorizationOptions(method=VectorizerMethod.tfidf, ngram_min=1, ngram_max=1),
    )
    assert all("idf" in row for row in tfidf.stats["top_terms"])

    bow = vectorize_documents(
        [["cat", "dog"], ["cat", "bird"]],
        VectorizationOptions(method=VectorizerMethod.bow, ngram_min=1, ngram_max=1),
    )
    assert all("idf" not in row for row in bow.stats["top_terms"])


def test_sparsity_and_shape() -> None:
    result = vectorize_documents(
        [["a", "b"], ["c", "d"]],
        VectorizationOptions(method=VectorizerMethod.bow, ngram_min=1, ngram_max=1),
    )
    assert result.stats["matrix_shape"] == [2, 4]
    assert result.stats["nonzero"] == 4
    assert result.stats["sparsity"] == 0.5


def test_empty_corpus_returns_empty_result() -> None:
    result = vectorize_documents([], VectorizationOptions())
    assert result.matrix is None
    assert result.feature_names == []
    assert result.stats["vocabulary_size"] == 0
    assert any("No documents" in warning for warning in result.warnings)


def test_empty_documents_produce_empty_vocabulary() -> None:
    result = vectorize_documents([[], []], VectorizationOptions())
    assert result.matrix is None
    assert result.stats["documents"] == 2
    assert result.stats["vocabulary_size"] == 0
    assert any("empty" in warning.lower() for warning in result.warnings)


def test_some_empty_documents_warn_but_work() -> None:
    result = vectorize_documents(
        [["cat"], []],
        VectorizationOptions(method=VectorizerMethod.bow, ngram_min=1, ngram_max=1),
    )
    assert result.matrix.shape == (2, 1)
    assert any("no tokens" in warning for warning in result.warnings)


def test_invalid_documents_type() -> None:
    with pytest.raises(TypeError):
        vectorize_documents("cat")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        vectorize_documents([["cat"], "dog"])  # type: ignore[list-item]


def test_ngram_range_validation() -> None:
    with pytest.raises(ValueError):
        VectorizationOptions(ngram_min=2, ngram_max=1)
