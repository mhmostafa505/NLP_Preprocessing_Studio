"""Base text metric tests (characters, bytes, graphemes, words, TTR)."""
import unicodedata

from backend.app.core.metrics import (
    grapheme_count,
    text_metrics,
    top_terms,
    type_token_ratio,
    word_tokens,
)


def test_persian_counts() -> None:
    metrics = text_metrics("سلام دنیا")
    assert metrics.characters == 9
    assert metrics.utf8_bytes == 17  # 8 Persian letters x 2 bytes + 1 space
    assert metrics.graphemes == 9
    assert metrics.words == 2
    assert metrics.unique_words == 2
    assert metrics.type_token_ratio == 1.0


def test_repeated_words_lower_ttr() -> None:
    metrics = text_metrics("hello hello world")
    assert metrics.words == 3
    assert metrics.unique_words == 2
    assert metrics.type_token_ratio == 0.6667


def test_nfd_alef_is_one_grapheme() -> None:
    composed = "آ"
    decomposed = unicodedata.normalize("NFD", composed)
    assert len(composed) == 1
    assert len(decomposed) == 2
    assert grapheme_count(composed) == 1
    assert grapheme_count(decomposed) == 1


def test_emoji_zwj_sequence_is_one_grapheme() -> None:
    family = "👨\u200d👩\u200d👧"
    assert len(family) == 5
    assert grapheme_count(family) == 1
    assert len(family.encode("utf-8")) > len(family)


def test_empty_text() -> None:
    metrics = text_metrics("")
    assert metrics.characters == 0
    assert metrics.lines == 0
    assert metrics.words == 0
    assert metrics.type_token_ratio == 0.0


def test_zwnj_keeps_word_together() -> None:
    tokens = word_tokens("می‌روم به خانه")
    assert tokens == ["می‌روم", "به", "خانه"]


def test_top_terms_preserves_order() -> None:
    terms = top_terms(["b", "a", "b", "c", "b"], n=2)
    assert terms == [{"term": "b", "count": 3}, {"term": "a", "count": 1}]


def test_type_token_ratio_empty() -> None:
    assert type_token_ratio([]) == 0.0
