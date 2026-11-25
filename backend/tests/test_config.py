"""Configuration, presets and override-resolution tests."""
import pytest
from pydantic import ValidationError

from backend.app.core.config import (
    CleaningPreset,
    EmojiPolicy,
    PipelineOptions,
    PunctuationPolicy,
    StopwordMethod,
    preset_cleaning,
)


def test_default_options_are_valid() -> None:
    options = PipelineOptions()
    assert options.language == "auto"
    assert options.preset == CleaningPreset.general
    assert options.top_n == 10
    assert options.stopwords.method == StopwordMethod.dictionary


def test_unknown_preset_is_rejected() -> None:
    with pytest.raises(ValidationError):
        PipelineOptions(preset="does-not-exist")


def test_extra_fields_are_rejected() -> None:
    with pytest.raises(ValidationError):
        PipelineOptions(typo_field=True)


def test_sentiment_preset_keeps_signal() -> None:
    cleaning = preset_cleaning(CleaningPreset.sentiment)
    assert cleaning.emoji == EmojiPolicy.keep
    assert cleaning.punctuation == PunctuationPolicy.keep
    assert cleaning.repeated_punctuation is False


def test_topic_preset_is_aggressive() -> None:
    cleaning = preset_cleaning(CleaningPreset.topic)
    assert cleaning.emoji == EmojiPolicy.remove
    assert cleaning.punctuation == PunctuationPolicy.remove
    assert cleaning.numbers == "remove"


def test_explicit_override_wins_over_preset() -> None:
    options = PipelineOptions(
        preset=CleaningPreset.topic,
        cleaning={"emoji": EmojiPolicy.keep},
    )
    resolved = options.resolved_cleaning()
    assert resolved.emoji == EmojiPolicy.keep       # explicit override
    assert resolved.punctuation == PunctuationPolicy.remove  # from preset


def test_preset_alone_uses_preset_defaults() -> None:
    options = PipelineOptions(preset=CleaningPreset.ner)
    resolved = options.resolved_cleaning()
    assert resolved.numbers == "keep"
    assert resolved.pii is False


def test_chunk_overlap_must_be_smaller_than_size() -> None:
    with pytest.raises(ValidationError):
        PipelineOptions(tokenization={"chunk_size": 10, "chunk_overlap": 10})


def test_pipeline_includes_vectorization_defaults() -> None:
    options = PipelineOptions()
    assert options.vectorization.method == "tfidf"
    assert options.vectorization.ngram_min == 1
    assert options.vectorization.ngram_max == 2


def test_vectorization_ngram_bounds() -> None:
    with pytest.raises(ValidationError):
        PipelineOptions(vectorization={"ngram_min": 3, "ngram_max": 1})
    with pytest.raises(ValidationError):
        PipelineOptions(vectorization={"ngram_max": 4})


def test_pipeline_includes_classification_defaults() -> None:
    options = PipelineOptions()
    assert options.classification.classifier == "logistic_regression"
    assert options.classification.test_size == 0.3
    assert options.classification.cv_folds == 5


def test_top_n_bounds() -> None:
    with pytest.raises(ValidationError):
        PipelineOptions(top_n=0)
    with pytest.raises(ValidationError):
        PipelineOptions(top_n=100)
