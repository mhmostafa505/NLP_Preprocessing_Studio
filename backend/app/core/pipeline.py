"""Step 10: the complete analysis pipeline.

One call runs every preprocessing stage in the order the course teaches:

    cleaning -> normalization -> sentence/word segmentation -> stopwords
             -> stemming/lemmatization -> representation -> analysis

The module is deliberately a thin orchestrator.  Each stage keeps its own
options, audit trail and warnings; this file only moves text and tokens between
them, records timings and assembles a JSON-ready result.

Two corpus modes
----------------
* **Several texts** - the texts are the documents.  This is the mode used by
  the search and classification tabs.
* **One text** - its sentences become the documents.  A single textarea still
  demonstrates TF-IDF, cosine similarity and query search, and the result says
  explicitly that sentences were used as the corpus.

Sentence boundaries need one small detail: cleaning can delete punctuation
*after* taking a sentence snapshot.  Tokenization therefore runs on the
normalized snapshot when it differs from the cleaned text, so segmentation still
works while the visible cleaning output keeps its selected punctuation policy.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Sequence

from backend.app.core.classification import run_classification
from backend.app.core.config import PipelineOptions
from backend.app.core.language import detect_language
from backend.app.core.metrics import text_metrics, top_terms
from backend.app.core.representation import vectorize_documents
from backend.app.core.similarity import search_documents, similar_documents
from backend.app.core.stages.cleaning import clean_text
from backend.app.core.stages.morphology import apply_morphology
from backend.app.core.stages.normalization import normalize_text
from backend.app.core.stages.stopwords import filter_stopwords
from backend.app.core.stages.tokenization import tokenize_text

PipelineLanguage = str


@dataclass
class _Stage:
    name: str
    duration_ms: float
    summary: dict[str, Any]
    warnings: list[str]


@dataclass
class _Processed:
    """Raw stage objects for one text (not yet flattened for JSON)."""

    language: PipelineLanguage
    cleaning: Any
    normalization: Any
    tokenization: Any
    stopwords: Any
    morphology: Any
    stages: list[_Stage] = field(default_factory=list)

    @property
    def tokens(self) -> list[str]:
        return list(self.morphology.tokens)


@dataclass
class PipelineResult:
    documents: list[dict[str, Any]]
    corpus: dict[str, Any]
    stats: dict[str, Any]
    timings_ms: dict[str, float]
    warnings: list[str] = field(default_factory=list)
    vectorization: dict[str, Any] | None = None
    similarity: dict[str, Any] | None = None
    search: dict[str, Any] | None = None
    classification: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "documents": self.documents,
            "corpus": self.corpus,
            "stats": self.stats,
            "timings_ms": self.timings_ms,
            "warnings": self.warnings,
            "vectorization": self.vectorization,
            "similarity": self.similarity,
            "search": self.search,
            "classification": self.classification,
        }


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _now() -> float:
    return time.perf_counter()


def _elapsed(started: float) -> float:
    return round((_now() - started) * 1000, 2)


def _timed(name: str, function: Any, *args: Any, **kwargs: Any) -> tuple[Any, float]:
    started = _now()
    result = function(*args, **kwargs)
    return result, _elapsed(started)


def _dedupe(messages: Sequence[str]) -> list[str]:
    seen: set[str] = set()
    unique: list[str] = []
    for message in messages:
        if message not in seen:
            seen.add(message)
            unique.append(message)
    return unique


def _resolve_language(text: str, options: PipelineOptions) -> PipelineLanguage:
    mode = options.language.value
    if mode in {"fa", "en"}:
        return mode
    detected = detect_language(text).language
    return detected if detected in {"fa", "en", "mixed"} else "mixed"


def _process(text: str, options: PipelineOptions, detail: bool = True) -> _Processed:
    """Run cleaning -> morphology for one text, keeping every stage result."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    language = _resolve_language(text, options)
    stages: list[_Stage] = []
    total_started = _now()

    cleaning_options = options.resolved_cleaning()
    cleaning, duration = _timed("cleaning", clean_text, text, cleaning_options)
    stages.append(
        _Stage(
            "cleaning",
            duration,
            {
                "characters_before": cleaning.stats["characters_before"],
                "characters_after": cleaning.stats["characters_after"],
                "words_before": cleaning.stats["words_before"],
                "words_after": cleaning.stats["words_after"],
                "counts": cleaning.stats["counts"],
                "steps": cleaning.stats["steps"],
                "effective_options": cleaning_options.model_dump(mode="json"),
            },
            list(cleaning.warnings),
        )
    )

    normalization, duration = _timed(
        "normalization", normalize_text, cleaning.text, options.normalization
    )
    stages.append(
        _Stage(
            "normalization",
            duration,
            {
                **{
                    key: value
                    for key, value in normalization.stats.items()
                    if key not in {"rules", "options"}
                },
                "rules": normalization.hits,
            },
            list(normalization.warnings),
        )
    )

    # Segmentation must see the pre-deletion snapshot when punctuation was
    # removed during cleaning.  Normalize the snapshot with the same options so
    # the tokenizer receives the same character forms as the visible text.
    sentence_source = cleaning.sentence_text
    if sentence_source != cleaning.text:
        normalized_snapshot, _ = _timed(
            "normalization_snapshot",
            normalize_text,
            sentence_source,
            options.normalization,
        )
        sentence_source = normalized_snapshot.text
    else:
        sentence_source = normalization.text

    tokenization, duration = _timed(
        "tokenization",
        tokenize_text,
        sentence_source,
        options.tokenization,
        language,
        detail,
    )
    tokenization_summary = {
        key: value
        for key, value in tokenization.stats.items()
        if key not in {"comparison", "options"}
    }
    stages.append(
        _Stage(
            "tokenization",
            duration,
            {
                **tokenization_summary,
                "comparison": tokenization.stats.get("comparison", []),
            },
            list(tokenization.warnings),
        )
    )

    stopwords, duration = _timed(
        "stopwords",
        filter_stopwords,
        tokenization.tokens,
        options.stopwords,
        language,
        tokenization.sentences,
    )
    stages.append(
        _Stage(
            "stopwords",
            duration,
            {key: value for key, value in stopwords.stats.items() if key != "options"},
            list(stopwords.warnings),
        )
    )

    morphology, duration = _timed(
        "morphology", apply_morphology, stopwords.tokens, options.morphology, language
    )
    stages.append(
        _Stage(
            "morphology",
            duration,
            {key: value for key, value in morphology.stats.items() if key != "options"},
            list(morphology.warnings),
        )
    )

    # The tokenizer may have re-detected the language; prefer its answer.
    final_language = tokenization.stats.get("language", language)

    processed = _Processed(
        language=final_language,
        cleaning=cleaning,
        normalization=normalization,
        tokenization=tokenization,
        stopwords=stopwords,
        morphology=morphology,
        stages=stages,
    )
    processed.stages.append(
        _Stage(
            "total",
            _elapsed(total_started),
            {"tokens": len(processed.tokens)},
            [],
        )
    )
    return processed


def _document_dict(
    index: int,
    original: str,
    processed: _Processed,
    options: PipelineOptions,
    detail: bool,
    label: str | None = None,
) -> dict[str, Any]:
    tokens = processed.tokens
    stage_dicts: list[dict[str, Any]] = []
    warnings: list[dict[str, str]] = []

    for stage in processed.stages:
        summary = stage.summary
        if not detail and stage.name == "tokenization":
            summary = {**summary, "comparison": []}
        if not detail and stage.name in {"stopwords", "morphology"}:
            summary = {
                key: value
                for key, value in summary.items()
                if key
                not in {
                    "examples",
                    "persian_comparison",
                    "english_comparison",
                    "pos_effect",
                    "idf",
                }
            }
        stage_dicts.append(
            {
                "stage": stage.name,
                "duration_ms": stage.duration_ms,
                "summary": summary,
            }
        )
        warnings.extend(
            {"stage": stage.name, "message": message} for message in stage.warnings
        )

    metrics = {
        "original": text_metrics(original).model_dump(),
        "cleaned": text_metrics(processed.cleaning.text).model_dump(),
        "normalized": text_metrics(processed.normalization.text).model_dump(),
        "tokens": {
            "count": len(tokens),
            "unique": len(set(tokens)),
            "type_token_ratio": (
                round(len(set(tokens)) / len(tokens), 4) if tokens else 0.0
            ),
            "average_length": (
                round(sum(len(token) for token in tokens) / len(tokens), 2)
                if tokens
                else 0.0
            ),
        },
    }

    return {
        "index": index,
        "label": label,
        "language": processed.language,
        "original": original,
        "cleaned": processed.cleaning.text,
        "normalized": processed.normalization.text,
        "sentence_source_used": bool(
            processed.cleaning.sentence_text != processed.cleaning.text
        ),
        "sentences": list(processed.tokenization.sentences),
        "tokens": tokens,
        # Raw tokenizer output and the tokens kept by the stopword stage are
        # exposed separately so each stage can show its own snapshot instead of
        # the final morphology output.
        "tokenization_tokens": list(processed.tokenization.tokens),
        "stopword_tokens": list(processed.stopwords.tokens),
        "removed_stopwords": list(processed.stopwords.removed),
        "chunks": [list(chunk) for chunk in processed.tokenization.chunks],
        "top_terms": top_terms(tokens, options.top_n, casefold=True),
        "metrics": metrics,
        "stages": stage_dicts,
        "warnings": warnings,
    }


def _sentence_tokens(
    sentences: list[str],
    options: PipelineOptions,
    language: PipelineLanguage,
) -> list[list[str]]:
    """Tokenize each sentence as its own document for the single-text corpus."""
    documents: list[list[str]] = []
    for sentence in sentences:
        tokenization = tokenize_text(
            sentence,
            options.tokenization.model_copy(
                update={"split_sentences": False, "chunk_size": 0, "chunk_overlap": 0}
            ),
            language,
            False,
        )
        filtered = filter_stopwords(
            tokenization.tokens, options.stopwords, language, None
        )
        morphology = apply_morphology(filtered.tokens, options.morphology, language)
        documents.append(morphology.tokens)
    return documents


def _vectorization_summary(result: Any) -> dict[str, Any]:
    return {
        "method": result.stats["method"],
        "documents": result.stats["documents"],
        "vocabulary_size": result.stats["vocabulary_size"],
        "matrix_shape": result.stats["matrix_shape"],
        "sparsity": result.stats["sparsity"],
        "ngram_range": result.stats["ngram_range"],
        "top_terms": result.stats.get("top_terms", []),
        "documents_top_terms": result.stats.get("documents_top_terms", []),
        "documents_top_terms_truncated": result.stats.get(
            "documents_top_terms_truncated", False
        ),
        "term_matrix_terms": result.stats.get("term_matrix_terms", []),
        "term_matrix": result.stats.get("term_matrix", []),
        "term_matrix_truncated": result.stats.get("term_matrix_truncated", False),
        "weight_note": result.stats.get("weight_note"),
        "options": result.stats.get("options"),
        "warnings": list(result.warnings),
    }


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------
def warm_up() -> dict[str, Any]:
    """Populate the expensive caches so the first real request is fast.

    Hazm loads a tokenizer model, WordNet reads a corpus from disk, and the ML
    stopword demo trains a small classifier once.  Doing that inside the first
    user request costs several seconds, so the API calls this at startup in a
    worker thread.  Failures are reported, never raised: every stage already has
    a fallback for a missing backend.
    """
    from backend.app.core.config import (
        LanguageMode,
        MorphologyMethod,
        PipelineOptions,
        StopwordMethod,
    )

    started = _now()
    status: dict[str, Any] = {
        "hazm": False,
        "wordnet": False,
        "ml_stopwords": False,
        "error": None,
    }

    try:
        run_pipeline(
            "سلام دنیا. کتاب‌های خوب هستند.",
            PipelineOptions(
                language=LanguageMode.fa,
                morphology={"method": MorphologyMethod.lemma},
            ),
        )
        status["hazm"] = True
    except Exception as exc:  # noqa: BLE001 - warm-up is best effort
        status["error"] = f"hazm: {exc}"

    try:
        run_pipeline(
            "Hello world. The dogs were running quickly.",
            PipelineOptions(
                language=LanguageMode.en,
                morphology={"method": MorphologyMethod.lemma},
            ),
        )
        status["wordnet"] = True
    except Exception as exc:  # noqa: BLE001 - warm-up is best effort
        status["error"] = (
            f"{status['error']}; wordnet: {exc}" if status["error"] else f"wordnet: {exc}"
        )

    try:
        run_pipeline(
            "کتاب‌ها و فیلم‌های خوب بهتر هستند.",
            PipelineOptions(
                language=LanguageMode.fa,
                morphology={"method": MorphologyMethod.stem},
                stopwords={"method": StopwordMethod.ml},
            ),
            detail=False,
        )
        status["ml_stopwords"] = True
    except Exception as exc:  # noqa: BLE001 - warm-up is best effort
        status["error"] = (
            f"{status['error']}; ml_stopwords: {exc}"
            if status["error"]
            else f"ml_stopwords: {exc}"
        )

    status["duration_ms"] = _elapsed(started)
    return status


def run_pipeline(
    texts: str | Sequence[str],
    options: PipelineOptions | None = None,
    *,
    query: str | None = None,
    labels: Sequence[str] | None = None,
    detail: bool = True,
    similarity_top_k: int = 5,
    search_top_k: int = 5,
    min_score: float = 0.0,
) -> PipelineResult:
    """Run every preprocessing stage and the optional analysis steps.

    Parameters
    ----------
    texts:
        One text or a list of texts.  A list becomes the document corpus; a
        single text uses its sentences as the corpus for representation.
    options:
        Full pipeline configuration.  Defaults are conservative.
    query:
        Optional raw query string.  It is processed with the same chain, so its
        tokens match the corpus vocabulary.
    labels:
        Optional labels, one per text.  Classification runs only when the
        labels form at least two classes with two examples each.
    detail:
        Keep the tokenizer comparison table and morphology examples.  Batch
        callers should set this to ``False`` to keep responses small.
    """
    if isinstance(texts, str):
        raw_texts = [texts]
    else:
        if not isinstance(texts, (list, tuple)):
            raise TypeError("texts must be a string or a list of strings")
        for text in texts:
            if not isinstance(text, str):
                raise TypeError("texts must be a string or a list of strings")
        raw_texts = list(texts)

    if not raw_texts:
        raise ValueError("at least one text is required")
    if query is not None and not isinstance(query, str):
        raise TypeError("query must be a string or None")
    if labels is not None and len(labels) != len(raw_texts):
        raise ValueError("labels must contain one entry per text")

    options = options or PipelineOptions()
    timings: dict[str, float] = {}
    total_started = _now()

    processed_documents: list[_Processed] = []
    document_dicts: list[dict[str, Any]] = []
    for index, text in enumerate(raw_texts):
        processed = _process(text, options, detail)
        processed_documents.append(processed)
        document_dicts.append(
            _document_dict(
                index,
                text,
                processed,
                options,
                detail,
                labels[index] if labels is not None else None,
            )
        )
        for stage in processed.stages:
            key = f"document_{index}.{stage.name}"
            timings[key] = stage.duration_ms

    if len(raw_texts) == 1:
        corpus_source = "sentences"
        corpus_documents = _sentence_tokens(
            processed_documents[0].tokenization.sentences,
            options,
            processed_documents[0].language,
        )
        # A one-sentence text still gets a usable corpus entry.
        if not corpus_documents:
            corpus_documents = [processed_documents[0].tokens]
    else:
        corpus_source = "texts"
        corpus_documents = [document.tokens for document in processed_documents]

    corpus_documents = [document for document in corpus_documents if document]
    warnings: list[str] = []
    if not corpus_documents:
        warnings.append(
            "The corpus is empty after preprocessing; representation and search were skipped."
        )

    corpus: dict[str, Any] = {
        "source": corpus_source,
        "documents": len(corpus_documents),
        "labels": list(labels) if labels is not None else None,
        "note": (
            "Sentences of the single input text were used as documents."
            if corpus_source == "sentences"
            else "Each input text was used as one document."
        ),
    }

    vectorization: dict[str, Any] | None = None
    similarity: dict[str, Any] | None = None
    search: dict[str, Any] | None = None
    classification: dict[str, Any] | None = None
    representation = None

    if corpus_documents:
        representation_started = _now()
        representation = vectorize_documents(corpus_documents, options.vectorization)
        timings["vectorization"] = _elapsed(representation_started)
        vectorization = _vectorization_summary(representation)
        vectorization["corpus_source"] = corpus_source

        if len(corpus_documents) >= 2:
            similarity_started = _now()
            similarity_result = similar_documents(
                corpus_documents,
                options.vectorization,
                top_k=similarity_top_k,
                min_score=min_score,
                precomputed=representation,
            )
            timings["similarity"] = _elapsed(similarity_started)
            similarity = {
                "pairs": similarity_result.pairs,
                "stats": similarity_result.stats,
                "warnings": similarity_result.warnings,
            }
        else:
            warnings.append(
                "Pairwise similarity needs at least two non-empty documents."
            )

        if query is not None:
            query_started = _now()
            processed_query = _process(query, options, detail=False)
            query_tokens = processed_query.tokens
            search_started = _now()
            search_result = search_documents(
                query_tokens,
                corpus_documents,
                options.vectorization,
                top_k=search_top_k,
                min_score=min_score,
                precomputed=representation,
            )
            timings["query_preprocessing"] = _elapsed(query_started)
            timings["search"] = _elapsed(search_started)
            search = {
                "query": query,
                "tokens": query_tokens,
                "results": search_result.results,
                "stats": search_result.stats,
                "warnings": search_result.warnings,
            }

    if labels is not None and len(raw_texts) >= 4:
        document_tokens = [document.tokens for document in processed_documents]
        class_counts: dict[str, int] = {}
        for label in labels:
            class_counts[label] = class_counts.get(label, 0) + 1
        if len(class_counts) >= 2 and min(class_counts.values()) >= 2:
            try:
                classification_started = _now()
                classification_result = run_classification(
                    document_tokens,
                    list(labels),
                    options.classification,
                    options.vectorization,
                )
                timings["classification"] = _elapsed(classification_started)
                classification = {
                    "labels": classification_result.labels,
                    "metrics": classification_result.metrics,
                    "per_class": classification_result.per_class,
                    "confusion_matrix": classification_result.confusion_matrix,
                    "predictions": classification_result.predictions,
                    "feature_importance": classification_result.feature_importance,
                    "stats": classification_result.stats,
                    "warnings": classification_result.warnings,
                }
            except ValueError as exc:
                warnings.append(f"Classification was skipped: {exc}")
        else:
            warnings.append(
                "Classification needs at least two classes with two examples each."
            )
    elif labels is not None:
        warnings.append("Classification needs at least four labelled texts.")

    timings["total"] = _elapsed(total_started)

    language_counts: dict[str, int] = {}
    for processed in processed_documents:
        language_counts[processed.language] = (
            language_counts.get(processed.language, 0) + 1
        )

    stats: dict[str, Any] = {
        "documents": len(raw_texts),
        "corpus_documents": len(corpus_documents),
        "corpus_source": corpus_source,
        "characters": sum(len(text) for text in raw_texts),
        "sentences": sum(
            len(document.tokenization.sentences) for document in processed_documents
        ),
        "tokens_before_stopwords": sum(
            len(document.tokenization.tokens) for document in processed_documents
        ),
        "tokens": sum(len(document.tokens) for document in processed_documents),
        "languages": language_counts,
        "query": query,
        "has_labels": labels is not None,
        "stages": [
            "cleaning",
            "normalization",
            "tokenization",
            "stopwords",
            "morphology",
        ],
        "options": options.model_dump(mode="json"),
    }

    return PipelineResult(
        documents=document_dicts,
        corpus=corpus,
        stats=stats,
        timings_ms=timings,
        warnings=_dedupe(warnings),
        vectorization=vectorization,
        similarity=similarity,
        search=search,
        classification=classification,
    )
