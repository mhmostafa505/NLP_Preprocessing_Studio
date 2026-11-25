"""Stage 7 (analysis): bag-of-words and TF-IDF representations.

The input is already-cleaned token lists, so no tokenizer runs here.  That keeps
the experiment honest: the vocabulary contains exactly what the previous stages
produced.

Two representations are offered:

* **BoW** - raw (or binary) term counts.
* **TF-IDF** - term frequency weighted by inverse document frequency, with
  optional sublinear scaling and the usual L2 row normalisation.

n-grams are built from tokens, not characters, and the feature strings are the
joined tokens (``"machine learning"``).  This matches what a word-level analyser
would see while allowing Unicode tokens and ZWNJ to pass through untouched.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

import numpy as np

from backend.app.core.config import VectorizationOptions, VectorizerMethod


@dataclass
class VectorizationResult:
    matrix: Any | None
    feature_names: list[str]
    vectorizer: Any | None
    stats: dict[str, Any]
    warnings: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Input and analyser
# ---------------------------------------------------------------------------
def _validate_documents(documents: list[list[str]]) -> list[list[str]]:
    if not isinstance(documents, (list, tuple)):
        raise TypeError("documents must be a list of token lists")
    prepared: list[list[str]] = []
    for index, document in enumerate(documents):
        if isinstance(document, str):
            raise TypeError(
                "each document must be a list of tokens, "
                f"but document {index} is a string"
            )
        if not isinstance(document, (list, tuple)):
            raise TypeError(f"document {index} must be a list of tokens")
        prepared.append([str(token) for token in document])
    return prepared


def _make_analyzer(options: VectorizationOptions) -> Callable[[list[str]], list[str]]:
    def analyzer(document: list[str]) -> list[str]:
        tokens = [
            token.casefold() if options.lowercase else token
            for token in document
            if token
        ]
        features: list[str] = []
        for size in range(options.ngram_min, options.ngram_max + 1):
            features.extend(
                " ".join(tokens[index : index + size])
                for index in range(len(tokens) - size + 1)
            )
        return features

    return analyzer


def build_vectorizer(options: VectorizationOptions | None = None) -> Any:
    """Return an unfitted sklearn vectorizer for pre-tokenized documents."""
    options = options or VectorizationOptions()
    analyzer = _make_analyzer(options)

    from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

    if options.method is VectorizerMethod.bow:
        return CountVectorizer(
            analyzer=analyzer,
            min_df=options.min_df,
            max_features=options.max_features,
            binary=options.binary,
            dtype=np.float64,
        )
    return TfidfVectorizer(
        analyzer=analyzer,
        min_df=options.min_df,
        max_features=options.max_features,
        binary=options.binary,
        sublinear_tf=options.sublinear_tf,
        norm="l2",
        use_idf=True,
        dtype=np.float64,
    )


# ---------------------------------------------------------------------------
# Stats helpers
# ---------------------------------------------------------------------------
def _top_terms(
    matrix: Any,
    names: list[str],
    limit: int,
) -> list[dict[str, Any]]:
    if not names or matrix is None:
        return []
    totals = np.asarray(matrix.sum(axis=0)).ravel()
    document_frequency = np.asarray((matrix > 0).sum(axis=0)).ravel()
    order = np.argsort(-totals, kind="stable")[:limit]
    return [
        {
            "term": names[index],
            "weight": round(float(totals[index]), 4),
            "df": int(document_frequency[index]),
        }
        for index in order
        if totals[index] > 0
    ]


def _document_top_terms(
    matrix: Any,
    names: list[str],
    limit: int,
    per_document: int = 5,
) -> tuple[list[dict[str, Any]], bool]:
    rows: list[dict[str, Any]] = []
    if matrix is None:
        return rows, False

    truncated = matrix.shape[0] > limit
    for index in range(min(matrix.shape[0], limit)):
        row = matrix.getrow(index)
        columns = row.indices
        values = row.data
        order = np.argsort(-values, kind="stable")[:per_document]
        rows.append(
            {
                "document": index,
                "terms": [
                    {"term": names[columns[position]], "weight": round(float(values[position]), 4)}
                    for position in order
                ],
            }
        )
    return rows, truncated


def _empty_result(
    options: VectorizationOptions,
    document_count: int,
    warnings: list[str],
) -> VectorizationResult:
    stats: dict[str, Any] = {
        "method": options.method.value,
        "documents": document_count,
        "ngram_range": [options.ngram_min, options.ngram_max],
        "vocabulary_size": 0,
        "matrix_shape": [document_count, 0],
        "nonzero": 0,
        "sparsity": 1.0,
        "binary": options.binary,
        "sublinear_tf": options.sublinear_tf,
        "lowercase": options.lowercase,
        "top_terms": [],
        "documents_top_terms": [],
        "documents_top_terms_truncated": False,
        "options": options.model_dump(mode="json"),
    }
    return VectorizationResult(
        matrix=None,
        feature_names=[],
        vectorizer=None,
        stats=stats,
        warnings=warnings,
    )


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------
def vectorize_documents(
    documents: list[list[str]],
    options: VectorizationOptions | None = None,
) -> VectorizationResult:
    """Build a BoW or TF-IDF matrix from pre-tokenized documents."""
    documents = _validate_documents(documents)
    options = options or VectorizationOptions()
    warnings: list[str] = []
    document_count = len(documents)

    if not documents:
        return _empty_result(
            options,
            document_count,
            ["No documents to vectorize; the vocabulary is empty."],
        )

    if any(not document for document in documents):
        empty_documents = sum(1 for document in documents if not document)
        warnings.append(
            f"{empty_documents} document(s) contain no tokens and become zero vectors."
        )

    effective_min_df = options.min_df
    if effective_min_df > document_count:
        warnings.append(
            f"min_df={effective_min_df} is larger than the number of documents "
            f"({document_count}); using 1 instead."
        )
        effective_min_df = 1

    vectorizer = build_vectorizer(
        options.model_copy(update={"min_df": effective_min_df})
    )

    try:
        matrix = vectorizer.fit_transform(documents)
    except ValueError as exc:
        warnings.append(
            f"The vocabulary is empty after n-gram extraction and min_df filtering ({exc})."
        )
        return _empty_result(options, document_count, warnings)

    names = [str(name) for name in vectorizer.get_feature_names_out().tolist()]
    top_terms = _top_terms(matrix, names, limit=20)
    document_terms, terms_truncated = _document_top_terms(matrix, names, limit=20)

    cells = matrix.shape[0] * matrix.shape[1]
    stats: dict[str, Any] = {
        "method": options.method.value,
        "documents": matrix.shape[0],
        "ngram_range": [options.ngram_min, options.ngram_max],
        "vocabulary_size": len(names),
        "matrix_shape": [int(matrix.shape[0]), int(matrix.shape[1])],
        "nonzero": int(matrix.nnz),
        "sparsity": round(1.0 - matrix.nnz / cells, 4) if cells else 1.0,
        "binary": options.binary,
        "sublinear_tf": options.sublinear_tf,
        "lowercase": options.lowercase,
        "top_terms": top_terms,
        "documents_top_terms": document_terms,
        "documents_top_terms_truncated": terms_truncated,
        "weight_note": (
            "weights are term counts"
            if options.method is VectorizerMethod.bow
            else "weights are L2-normalised TF-IDF values"
        ),
        "options": options.model_dump(mode="json"),
    }

    if terms_truncated:
        warnings.append(
            "Per-document top terms were limited to the first 20 documents."
        )

    return VectorizationResult(
        matrix=matrix,
        feature_names=names,
        vectorizer=vectorizer,
        stats=stats,
        warnings=warnings,
    )
