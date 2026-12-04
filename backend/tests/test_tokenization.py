"""Sentence splitting and tokenizer tests, including the 20-sentence gold set."""
import pytest

from backend.app.core.config import TokenizationOptions
from backend.app.core.evaluation import load_tokenization_gold, token_metrics
from backend.app.core.stages.tokenization import (
    split_sentences,
    tokenize_text,
)
from backend.app.resources.samples import SENTENCE_CASES, sample_text


# ---------------------------------------------------------------------------
# Sentence segmentation
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("case", SENTENCE_CASES, ids=[case["id"] for case in SENTENCE_CASES])
def test_sentence_cases(case) -> None:
    sentences = split_sentences(str(case["text"]))
    assert len(sentences) == case["expected"], sentences


def test_closing_quote_stays_with_its_sentence() -> None:
    sentences = split_sentences("او گفت: «چرا آمدی؟» من نمی‌دانم.")
    assert len(sentences) == 2
    assert sentences[0].endswith("»")
    assert sentences[0] == "او گفت: «چرا آمدی؟»"


def test_initials_do_not_split() -> None:
    assert len(split_sentences("J. K. Rowling wrote the book.")) == 1


def test_newline_without_punctuation_splits() -> None:
    assert split_sentences("خط اول\nخط دوم") == ["خط اول", "خط دوم"]


def test_empty_sentence_input() -> None:
    assert split_sentences("") == []
    assert split_sentences("   \n\n ") == []


def test_sentence_splitter_rejects_non_string() -> None:
    with pytest.raises(TypeError):
        split_sentences(None)  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# Tokenizers
# ---------------------------------------------------------------------------
def test_regex_tokens_english() -> None:
    result = tokenize_text(
        "Hello, world! I don't like it.",
        TokenizationOptions(method="regex"),
        language="en",
    )
    assert result.tokens == ["Hello", "world", "I", "don't", "like", "it"]


def test_regex_keeps_zwnj() -> None:
    result = tokenize_text(
        "می‌روم به خانه",
        TokenizationOptions(method="regex"),
        language="fa",
    )
    assert "می\u200cروم" in result.tokens
    assert result.stats["zwnj_tokens"] == 1


@pytest.mark.parametrize("method", ["regex", "whitespace", "hazm", "nltk"])
def test_placeholders_survive_every_tokenizer(method: str) -> None:
    result = tokenize_text(
        "price <NUM> for <NATIONAL_ID>",
        TokenizationOptions(method=method),
        language="en",
        include_comparison=False,
    )
    assert result.tokens == ["price", "<NUM>", "for", "<NATIONAL_ID>"]


def test_zwnj_split_demonstrates_the_problem() -> None:
    result = tokenize_text(
        "می‌روم",
        TokenizationOptions(method="regex", zwnj="split"),
        language="fa",
    )
    assert result.tokens == ["می", "روم"]
    assert any("ZWNJ" in warning for warning in result.warnings)


def test_keep_punctuation() -> None:
    result = tokenize_text(
        "Hi, there!",
        TokenizationOptions(method="regex", keep_punctuation=True),
        language="en",
    )
    assert result.tokens == ["Hi", ",", "there", "!"]


def test_min_token_length_filter() -> None:
    result = tokenize_text(
        "a bb ccc",
        TokenizationOptions(method="regex", min_token_length=3),
        language="en",
    )
    assert result.tokens == ["ccc"]
    assert any("shorter than 3" in warning for warning in result.warnings)


def test_whitespace_tokenizer_is_naive() -> None:
    result = tokenize_text(
        "a, b",
        TokenizationOptions(method="whitespace"),
        language="en",
    )
    assert result.tokens == ["a,", "b"]


def test_hazm_tokenizer_on_persian() -> None:
    result = tokenize_text(
        "می‌روم به خانه.",
        TokenizationOptions(method="hazm"),
        language="fa",
    )
    assert "می\u200cروم" in result.tokens
    assert "." not in result.tokens


def test_nltk_tokenizer_on_english() -> None:
    result = tokenize_text(
        "I don't like it.",
        TokenizationOptions(method="nltk"),
        language="en",
    )
    assert result.tokens == ["I", "do", "n't", "like", "it"]


def test_auto_method_chooses_by_language() -> None:
    fa = tokenize_text("سلام دنیا", language="auto")
    assert fa.stats["language"] == "fa"
    assert fa.stats["method"] == "hazm"

    en = tokenize_text("This is a test.", language="auto")
    assert en.stats["language"] == "en"
    assert en.stats["method"] == "nltk"

    mixed = tokenize_text("سلام hello", language="auto")
    assert mixed.stats["language"] == "mixed"
    assert mixed.stats["method"] == "regex"


def test_nltk_on_persian_emits_warning() -> None:
    result = tokenize_text(
        "سلام دنیا",
        TokenizationOptions(method="nltk"),
        language="fa",
    )
    assert any("Hazm is recommended" in warning for warning in result.warnings)


def test_tokenizer_comparison_table() -> None:
    result = tokenize_text(sample_text("fa-tweet-colloquial"), language="fa")
    rows = result.stats["comparison"]
    assert [row["method"] for row in rows] == ["regex", "hazm", "nltk", "whitespace"]
    regex_row = next(row for row in rows if row["method"] == "regex")
    assert regex_row["count"] > 0
    assert regex_row["error"] is None
    assert len(regex_row["sample"]) <= 8
    assert all("duration_ms" in row for row in rows)


def test_tokenizer_comparison_can_be_skipped() -> None:
    result = tokenize_text(
        sample_text("fa-tweet-colloquial"),
        language="fa",
        include_comparison=False,
    )
    assert result.stats["comparison"] == []
    assert result.stats["comparison_truncated"] is False
    assert result.tokens


def test_chunking_without_overlap() -> None:
    result = tokenize_text(
        "one two three four five",
        TokenizationOptions(method="regex", chunk_size=2, chunk_overlap=0),
        language="en",
    )
    assert result.chunks == [["one", "two"], ["three", "four"], ["five"]]
    assert result.stats["chunks"] == 3


def test_chunking_with_overlap() -> None:
    result = tokenize_text(
        "one two three four five",
        TokenizationOptions(method="regex", chunk_size=2, chunk_overlap=1),
        language="en",
    )
    assert result.chunks == [
        ["one", "two"],
        ["two", "three"],
        ["three", "four"],
        ["four", "five"],
    ]


def test_token_stats() -> None:
    result = tokenize_text(
        "سلام دنیا. خوبی؟",
        TokenizationOptions(method="regex"),
        language="fa",
    )
    assert result.sentences == ["سلام دنیا.", "خوبی؟"]
    assert result.tokens == ["سلام", "دنیا", "خوبی"]
    assert result.stats["sentences"] == 2
    assert result.stats["tokens"] == 3
    assert result.stats["unique_tokens"] == 3
    assert result.stats["type_token_ratio"] == 1.0
    assert result.stats["tokens_per_sentence"] == 1.5


def test_numeric_tokens() -> None:
    result = tokenize_text(
        "۱۲۳ و 3.14",
        TokenizationOptions(method="regex"),
        language="fa",
    )
    assert result.stats["numeric_tokens"] == 2


def test_empty_tokenization() -> None:
    result = tokenize_text("", language="en")
    assert result.tokens == []
    assert result.sentences == []
    assert result.stats["tokens"] == 0
    assert any("no tokens" in warning for warning in result.warnings)


def test_tokenizer_rejects_non_string() -> None:
    with pytest.raises(TypeError):
        tokenize_text(None)  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# Gold token F1
# ---------------------------------------------------------------------------
def test_gold_set_has_twenty_sentences() -> None:
    gold = load_tokenization_gold()
    assert len(gold) == 20
    assert {case["language"] for case in gold} == {"fa", "en"}


def test_regex_tokenizer_reaches_f1_one_on_gold_set() -> None:
    for case in load_tokenization_gold():
        result = tokenize_text(
            case["text"],
            TokenizationOptions(method="regex"),
            language=case["language"],
        )
        metrics = token_metrics(result.tokens, case["tokens"])
        assert metrics["f1"] == 1.0, (case["id"], result.tokens, case["tokens"])
