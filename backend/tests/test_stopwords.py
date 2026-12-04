"""Stopword filtering tests: lists, guards, IDF, ML and hybrid strategies."""
import pytest

from backend.app.core.config import (
    StopwordDomain,
    StopwordMethod,
    StopwordOptions,
)
from backend.app.core.stages.stopwords import (
    filter_stopwords,
    is_interrogative,
    is_negation,
)


def test_dictionary_english() -> None:
    result = filter_stopwords(
        ["the", "movie", "is", "good"],
        StopwordOptions(method=StopwordMethod.dictionary),
        language="en",
    )
    assert result.tokens == ["movie", "good"]
    assert result.removed == ["the", "is"]


def test_dictionary_persian() -> None:
    result = filter_stopwords(
        ["و", "کتاب", "در", "خانه", "است"],
        StopwordOptions(method=StopwordMethod.dictionary),
        language="fa",
    )
    assert result.tokens == ["کتاب", "خانه"]
    assert result.removed == ["و", "در", "است"]


def test_negation_guard_english() -> None:
    result = filter_stopwords(
        ["i", "do", "not", "like", "it"],
        StopwordOptions(method=StopwordMethod.dictionary),
        language="en",
    )
    assert "not" in result.tokens
    assert "like" in result.tokens
    assert "i" not in result.tokens
    assert result.stats["negation_guarded"] == 1
    assert any("Negation guard" in warning for warning in result.warnings)


def test_negation_guard_persian() -> None:
    result = filter_stopwords(
        ["این", "فیلم", "بد", "نیست"],
        StopwordOptions(method=StopwordMethod.dictionary),
        language="fa",
    )
    assert "نیست" in result.tokens
    assert "این" not in result.tokens
    assert result.stats["negation_guarded"] == 1


def test_negation_guard_can_be_disabled() -> None:
    result = filter_stopwords(
        ["not", "movie"],
        StopwordOptions(method=StopwordMethod.dictionary, keep_negations=False),
        language="en",
    )
    assert result.tokens == ["movie"]
    assert result.removed == ["not"]


def test_interrogative_guard_default_and_enabled() -> None:
    default = filter_stopwords(
        ["چرا", "رفتی", "خانه"],
        StopwordOptions(method=StopwordMethod.dictionary),
        language="fa",
    )
    assert "چرا" not in default.tokens

    guarded = filter_stopwords(
        ["چرا", "رفتی", "خانه"],
        StopwordOptions(method=StopwordMethod.dictionary, keep_interrogatives=True),
        language="fa",
    )
    assert "چرا" in guarded.tokens
    assert guarded.stats["interrogative_guarded"] == 1


def test_persian_verb_prefixes_removed_but_negation_guarded() -> None:
    result = filter_stopwords(
        ["می", "روم", "نمی", "روم"],
        StopwordOptions(method=StopwordMethod.dictionary),
        language="fa",
    )
    assert result.removed == ["می"]
    assert result.tokens == ["روم", "نمی", "روم"]
    assert result.stats["negation_guarded"] == 1


def test_custom_stopwords() -> None:
    result = filter_stopwords(
        ["فیلم", "خوب", "بود"],
        StopwordOptions(method=StopwordMethod.dictionary, custom=["خوب"]),
        language="fa",
    )
    assert result.tokens == ["فیلم"]
    assert "خوب" in result.removed
    assert result.stats["reasons"]["custom"] == 1


def test_domain_list_english_and_persian() -> None:
    english = filter_stopwords(
        ["patient", "doctor", "book"],
        StopwordOptions(method=StopwordMethod.domain, domain=StopwordDomain.medical),
        language="en",
    )
    assert english.tokens == ["book"]

    persian = filter_stopwords(
        ["بیمار", "کتاب"],
        StopwordOptions(method=StopwordMethod.domain, domain=StopwordDomain.medical),
        language="fa",
    )
    assert persian.tokens == ["کتاب"]


def test_statistical_idf_removes_document_wide_terms() -> None:
    sentences = ["cat dog cat", "cat bird", "cat fish", "cat tree"]
    tokens = [token for sentence in sentences for token in sentence.split()]

    result = filter_stopwords(
        tokens,
        StopwordOptions(method=StopwordMethod.statistical, idf_threshold=0.35),
        language="en",
        sentences=sentences,
    )

    assert "cat" not in result.tokens
    assert "dog" in result.tokens
    assert result.stats["idf_source"] == "sentences"
    assert result.stats["idf_documents"] == 4
    assert result.stats["idf_reliable"] is True
    cat_row = next(row for row in result.stats["idf"] if row["term"] == "cat")
    assert cat_row["removed"] is True
    assert cat_row["idf"] == 0.0


def test_statistical_idf_skips_unreliable_single_sentence() -> None:
    result = filter_stopwords(
        ["only", "one", "sentence"],
        StopwordOptions(method=StopwordMethod.statistical),
        language="en",
        sentences=["only one sentence"],
    )
    assert result.tokens == ["only", "one", "sentence"]
    assert result.stats["idf_reliable"] is False
    assert any("Not enough sentences" in warning for warning in result.warnings)


def test_ml_demonstration() -> None:
    result = filter_stopwords(
        ["the", "and", "movie", "computer"],
        StopwordOptions(method=StopwordMethod.ml),
        language="en",
    )
    assert "the" in result.removed
    assert "movie" in result.tokens
    assert result.stats["ml"]["cv_accuracy"] is not None
    assert result.stats["ml"]["cv_accuracy"] >= 0.6
    assert any("silver labels" in warning for warning in result.warnings)


def test_ml_one_letter_function_words_fall_back_to_dictionary() -> None:
    persian = filter_stopwords(
        ["و", "کتاب"],
        StopwordOptions(method=StopwordMethod.ml),
        language="fa",
    )
    assert "و" in persian.removed
    assert "کتاب" in persian.tokens
    assert persian.stats["short_token_fallbacks"] == 1

    english = filter_stopwords(
        ["a", "book"],
        StopwordOptions(method=StopwordMethod.ml),
        language="en",
    )
    assert "a" in english.removed
    assert "book" in english.tokens


def test_hybrid_combines_signals() -> None:
    result = filter_stopwords(
        ["the", "patient", "movie", "cat"],
        StopwordOptions(method=StopwordMethod.hybrid, domain=StopwordDomain.medical),
        language="en",
    )
    assert "the" in result.removed
    assert "patient" in result.removed
    assert "movie" in result.tokens
    assert any("Hybrid" in warning for warning in result.warnings)


def test_none_keeps_everything() -> None:
    result = filter_stopwords(
        ["the", "movie"],
        StopwordOptions(method=StopwordMethod.none, custom=["movie"]),
        language="en",
    )
    assert result.tokens == ["the", "movie"]
    assert result.removed == []
    assert any("ignored" in warning for warning in result.warnings)


def test_empty_token_list() -> None:
    result = filter_stopwords([], StopwordOptions(), language="en")
    assert result.tokens == []
    assert result.removed == []
    assert result.stats["removed_ratio"] == 0.0


def test_all_tokens_removed_warns() -> None:
    result = filter_stopwords(
        ["the", "and"],
        StopwordOptions(method=StopwordMethod.dictionary),
        language="en",
    )
    assert result.tokens == []
    assert any("All tokens were removed" in warning for warning in result.warnings)


def test_audit_records_removal_and_guard() -> None:
    result = filter_stopwords(
        ["the", "not", "movie"],
        StopwordOptions(method=StopwordMethod.dictionary),
        language="en",
    )
    by_token = {entry["token"]: entry for entry in result.audit}
    assert by_token["the"]["removed"] is True
    assert by_token["the"]["reasons"] == ["dictionary"]
    assert by_token["not"]["removed"] is False
    assert "negation_guard" in by_token["not"]["reasons"]
    assert "movie" not in by_token


def test_stats_and_top_removed() -> None:
    result = filter_stopwords(
        ["the", "movie", "the"],
        StopwordOptions(method=StopwordMethod.dictionary),
        language="en",
    )
    assert result.stats["tokens_before"] == 3
    assert result.stats["tokens_after"] == 1
    assert result.stats["removed_count"] == 2
    assert result.stats["removed_ratio"] == 0.6667
    assert result.stats["unique_before"] == 2
    assert result.stats["unique_after"] == 1
    assert result.stats["top_removed"] == [{"term": "the", "count": 2}]


def test_guard_helpers() -> None:
    assert is_negation("not")
    assert is_negation("don't")
    assert is_negation("نیست")
    assert is_negation("نمی‌دانم")
    assert not is_negation("movie")
    assert is_interrogative("why")
    assert is_interrogative("چرا")
    assert not is_interrogative("movie")


def test_non_list_input_is_rejected() -> None:
    with pytest.raises(TypeError):
        filter_stopwords("the movie", StopwordOptions())  # type: ignore[arg-type]
