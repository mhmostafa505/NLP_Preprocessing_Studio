"""End-to-end tests for the full preprocessing pipeline."""
import json

import pytest

from backend.app.core.config import (
    ClassifierOptions,
    LanguageMode,
    MorphologyMethod,
    PipelineOptions,
    StopwordMethod,
    VectorizationOptions,
)
from backend.app.core.pipeline import run_pipeline, warm_up
from backend.app.resources.classification_data import labelled_texts

ENGLISH = (
    "The café served great coffee!!! Visit https://example.com or email me@example.com. "
    "I waited 20 minutes, but the staff were friendly."
)

PERSIAN = "کتاب‌های خوب در کتابخانه بود. من کتاب را دوست داشتم و فیلم هم خوب بود."


def _english_options(**overrides) -> PipelineOptions:
    data = {
        "language": LanguageMode.en,
        "stopwords": {"method": StopwordMethod.dictionary},
        "morphology": {"method": MorphologyMethod.lemma},
    }
    data.update(overrides)
    return PipelineOptions(**data)


def test_single_text_runs_every_stage_in_order() -> None:
    result = run_pipeline(ENGLISH, _english_options(), query="friendly staff")

    assert len(result.documents) == 1
    document = result.documents[0]
    assert [stage["stage"] for stage in document["stages"]] == [
        "cleaning",
        "normalization",
        "tokenization",
        "stopwords",
        "morphology",
        "total",
    ]
    assert "example.com" not in document["cleaned"]
    assert "<EMAIL>" in document["cleaned"]
    assert "the" not in document["tokens"]
    assert "friendly" in document["tokens"]
    assert document["metrics"]["original"]["characters"] == len(ENGLISH)
    assert document["metrics"]["tokens"]["count"] == len(document["tokens"])

    assert result.stats["documents"] == 1
    assert result.stats["languages"] == {"en": 1}
    assert all(value >= 0 for value in result.timings_ms.values())
    assert result.timings_ms["total"] >= result.timings_ms["document_0.total"]

    json.dumps(result.to_dict(), ensure_ascii=False)


def test_document_exposes_tokenization_and_stopword_snapshots() -> None:
    result = run_pipeline(
        "The movie is good.",
        _english_options(morphology={"method": MorphologyMethod.none}),
    )
    document = result.documents[0]
    assert document["tokenization_tokens"] == ["the", "movie", "is", "good"]
    assert document["stopword_tokens"] == ["movie", "good"]
    assert document["tokens"] == document["stopword_tokens"]


def test_placeholders_stay_uppercase_through_late_stages() -> None:
    result = run_pipeline(
        "Price 123 for 456",
        _english_options(cleaning={"numbers": "placeholder"}),
        detail=False,
    )
    document = result.documents[0]
    assert "<NUM>" in document["tokenization_tokens"]
    assert "<NUM>" in document["stopword_tokens"]
    assert "<NUM>" in document["tokens"]
    assert "<num>" not in document["tokens"]
    assert "<NUM>" in result.vectorization["term_matrix_terms"] or any(
        term["term"] == "<NUM>" for term in result.vectorization["top_terms"]
    )


def test_single_text_uses_sentences_as_corpus() -> None:
    result = run_pipeline(ENGLISH, _english_options(), query="friendly staff")

    assert result.corpus["source"] == "sentences"
    assert result.corpus["documents"] >= 2
    assert "sentences" in result.corpus["note"].casefold()
    assert result.vectorization is not None
    assert result.vectorization["corpus_source"] == "sentences"
    assert result.vectorization["matrix_shape"][0] == result.corpus["documents"]

    assert result.search is not None
    assert result.search["tokens"] == ["friendly", "staff"]
    assert result.search["results"][0]["matched_terms"] == ["friendly", "staff"]


def test_persian_text_and_query() -> None:
    result = run_pipeline(
        PERSIAN,
        PipelineOptions(
            language=LanguageMode.fa,
            stopwords={"method": StopwordMethod.dictionary},
            morphology={"method": MorphologyMethod.lemma},
        ),
        query="کتاب",
    )

    document = result.documents[0]
    assert document["language"] == "fa"
    assert "کتاب" in document["tokens"]
    assert all(" " not in token for token in document["tokens"])

    assert result.search is not None
    assert result.search["results"]
    assert result.search["results"][0]["index"] == 0
    assert "کتاب" in result.search["results"][0]["matched_terms"]

    assert result.similarity is not None
    assert result.similarity["pairs"]
    assert result.similarity["pairs"][0]["score"] > 0


def test_multiple_texts_form_the_corpus() -> None:
    texts = [
        "The cat sat on the mat with the dog.",
        "The dog sat on the mat with the cat.",
        "A rocket launched into space yesterday.",
    ]
    result = run_pipeline(texts, _english_options())

    assert result.corpus["source"] == "texts"
    assert result.corpus["documents"] == 3
    assert len(result.documents) == 3
    assert result.vectorization["matrix_shape"][0] == 3

    assert result.similarity is not None
    assert result.similarity["pairs"]
    first = result.similarity["pairs"][0]
    assert (first["document_a"], first["document_b"]) == (0, 1)
    assert first["score"] > 0
    assert result.classification is None


def test_punctuation_removal_keeps_sentence_snapshot() -> None:
    result = run_pipeline(
        "First sentence here! Second sentence follows? Third one ends.",
        PipelineOptions(preset="topic", language=LanguageMode.en),
    )

    document = result.documents[0]
    assert document["sentence_source_used"] is True
    assert len(document["sentences"]) == 3
    assert document["tokens"]


def test_preset_is_overridden_by_explicit_options() -> None:
    general = run_pipeline(
        "Read more at https://example.com now.",
        PipelineOptions(language=LanguageMode.en),
    )
    assert "example.com" not in general.documents[0]["cleaned"]

    overridden = run_pipeline(
        "Read more at https://example.com now.",
        PipelineOptions(
            language=LanguageMode.en,
            cleaning={"urls": "keep"},
        ),
    )
    assert "example.com" in overridden.documents[0]["cleaned"]


def test_labels_are_attached_to_documents() -> None:
    result = run_pipeline(
        ["Good good good.", "Bad bad bad."],
        _english_options(),
        labels=["positive", "negative"],
    )
    assert [document["label"] for document in result.documents] == [
        "positive",
        "negative",
    ]
    assert result.corpus["labels"] == ["positive", "negative"]
    assert result.classification is None
    assert any("at least four" in warning for warning in result.warnings)


def test_classification_runs_with_enough_labelled_texts() -> None:
    items = labelled_texts("en")
    result = run_pipeline(
        [item.text for item in items],
        _english_options(classification=ClassifierOptions()),
        labels=[item.label for item in items],
        detail=False,
    )

    assert result.classification is not None
    assert result.classification["metrics"]["test_accuracy"] >= 0.8
    assert result.classification["stats"]["documents"] == 60
    assert len(result.classification["predictions"]) == result.classification["stats"]["test_size"]
    assert any(
        "classroom demonstration" in warning
        for warning in result.classification["warnings"]
    )


def test_classification_requires_two_classes() -> None:
    result = run_pipeline(
        ["Good.", "Better.", "Best.", "Fine."],
        _english_options(),
        labels=["positive"] * 4,
    )
    assert result.classification is None
    assert any("two classes" in warning for warning in result.warnings)


def test_detail_false_removes_large_tables() -> None:
    detailed = run_pipeline(ENGLISH, _english_options(), detail=True)
    compact = run_pipeline(ENGLISH, _english_options(), detail=False)

    detailed_stages = {stage["stage"]: stage for stage in detailed.documents[0]["stages"]}
    compact_stages = {stage["stage"]: stage for stage in compact.documents[0]["stages"]}

    assert detailed_stages["tokenization"]["summary"]["comparison"]
    assert compact_stages["tokenization"]["summary"]["comparison"] == []
    assert "examples" in detailed_stages["morphology"]["summary"]
    assert "examples" not in compact_stages["morphology"]["summary"]
    assert len(json.dumps(compact.to_dict(), ensure_ascii=False)) < len(
        json.dumps(detailed.to_dict(), ensure_ascii=False)
    )


def test_vectorization_options_are_used() -> None:
    options = _english_options(
        vectorization=VectorizationOptions(
            method="bow", ngram_min=1, ngram_max=1
        )
    )
    result = run_pipeline(ENGLISH, options)
    assert result.vectorization["method"] == "bow"
    assert result.vectorization["ngram_range"] == [1, 1]
    assert result.vectorization["weight_note"] == "weights are term counts"


def test_top_terms_respect_top_n() -> None:
    result = run_pipeline(ENGLISH, _english_options(top_n=3))
    assert len(result.documents[0]["top_terms"]) <= 3


def test_unknown_query_produces_no_matches() -> None:
    result = run_pipeline(ENGLISH, _english_options(), query="zzzz")
    assert result.search is not None
    assert result.search["results"] == []
    assert any("no features" in warning for warning in result.search["warnings"])


def test_empty_text_is_handled() -> None:
    result = run_pipeline("", _english_options())
    assert result.vectorization is None
    assert result.similarity is None
    assert result.search is None
    assert any("corpus is empty" in warning for warning in result.warnings)


def test_input_validation() -> None:
    with pytest.raises(ValueError):
        run_pipeline([])
    with pytest.raises(TypeError):
        run_pipeline(["ok", 3])  # type: ignore[list-item]
    with pytest.raises(TypeError):
        run_pipeline(3)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        run_pipeline(["a", "b"], labels=["only-one"])
    with pytest.raises(TypeError):
        run_pipeline("text", query=3)  # type: ignore[arg-type]


def test_warm_up_reports_backends() -> None:
    status = warm_up()
    assert status["duration_ms"] >= 0
    assert status["hazm"] is True
    assert status["wordnet"] is True
    assert status["ml_stopwords"] is True
    assert status["error"] is None
