"""Four-level normalization tests, including the course slide examples."""
import unicodedata

import pytest

from backend.app.core.config import (
    DigitStyle,
    NormalizationOptions,
    PunctuationStyle,
    ZWNJMode,
)
from backend.app.core.stages.normalization import normalize_text
from backend.app.resources.lexicons import (
    COLLOQUIAL_FA,
    CONTRACTIONS_EN,
    HA_ZWNJ_EXCEPTIONS,
    MI_ZWNJ_EXCEPTIONS,
)
from backend.app.resources.samples import SAMPLES, sample_text

ZWNJ = "\u200c"


# ---------------------------------------------------------------------------
# Level 1: characters
# ---------------------------------------------------------------------------
def test_arabic_letters_become_persian() -> None:
    result = normalize_text("كتاب جديد من")
    assert result.text == "کتاب جدید من"
    assert result.hits["arabic_to_persian"]["count"] == 2


def test_nfkc_does_not_map_arabic_letters() -> None:
    assert unicodedata.normalize("NFKC", "ي") == "ي"
    result = normalize_text("ي", NormalizationOptions(arabic_to_persian=False))
    assert result.text == "ي"
    assert any("arabic_to_persian is disabled" in warning for warning in result.warnings)


def test_nfkc_composes_decomposed_alef() -> None:
    decomposed = unicodedata.normalize("NFD", "آ")
    assert len(decomposed) == 2
    assert normalize_text(decomposed).text == "آ"


def test_digits_to_ascii_and_persian() -> None:
    assert normalize_text("۱۲۳ و ٤٥٦").text == "123 و 456"

    persian = normalize_text(
        "123 و 456",
        NormalizationOptions(digits=DigitStyle.persian),
    )
    assert persian.text == "۱۲۳ و ۴۵۶"

    kept = normalize_text("۱۲۳", NormalizationOptions(digits=DigitStyle.keep))
    assert kept.text == "۱۲۳"


def test_diacritics_removed() -> None:
    result = normalize_text("كِتَابٌ")
    assert result.text == "کتاب"
    assert "diacritics" in result.hits
    assert any("Diacritics were removed" in warning for warning in result.warnings)


def test_tatweel_removed() -> None:
    assert normalize_text("کـــتاب").text == "کتاب"


def test_repeated_letters_reduced() -> None:
    result = normalize_text("سلاااام helloooo coffee")
    assert "سلام" in result.text
    assert "hello" in result.text
    assert "coffee" in result.text       # a genuine double letter is untouched


# ---------------------------------------------------------------------------
# Level 2: ZWNJ and spacing
# ---------------------------------------------------------------------------
def test_zwnj_inserted_after_mi_prefix() -> None:
    assert normalize_text("میروم").text == "می" + ZWNJ + "روم"
    assert normalize_text("نمی روم").text == "نمی" + ZWNJ + "روم"
    assert normalize_text("میروم به خانه").text == "می" + ZWNJ + "روم به خانه"


def test_zwnj_exception_words_are_protected() -> None:
    for word in ["میز", "میوه", "میدان", "میلیون", "میکروسکوپ", "میهن"]:
        assert normalize_text(word).text == word, word


def test_zwnj_plural_repair() -> None:
    assert normalize_text("کتابها").text == "کتاب" + ZWNJ + "ها"
    assert normalize_text("کتاب ها").text == "کتاب" + ZWNJ + "ها"
    assert normalize_text("آنها").text == "آن" + ZWNJ + "ها"
    assert normalize_text("تنها").text == "تنها"      # not a plural


def test_zwnj_repair_emits_a_warning() -> None:
    result = normalize_text("میروم")
    assert any("ZWNJ was repaired" in warning for warning in result.warnings)


def test_zwnj_can_be_disabled() -> None:
    options = NormalizationOptions(zwnj=ZWNJMode.keep)
    assert normalize_text("میروم و کتابها", options).text == "میروم و کتابها"


def test_zwnj_hazm_backend() -> None:
    options = NormalizationOptions(zwnj=ZWNJMode.hazm)
    result = normalize_text("می روم و کتاب های من", options)
    assert "می" + ZWNJ + "روم" in result.text
    assert "کتاب" + ZWNJ + "های" in result.text
    assert normalize_text("میز", options).text == "میز"


def test_punctuation_style() -> None:
    persian = normalize_text(
        "a, b? c;",
        NormalizationOptions(punctuation_style=PunctuationStyle.persian),
    )
    assert persian.text == "a، b؟ c؛"

    latin = normalize_text(
        "a، b؟ c؛",
        NormalizationOptions(punctuation_style=PunctuationStyle.latin),
    )
    assert latin.text == "a, b? c;"


def test_punctuation_spacing_is_conservative() -> None:
    result = normalize_text("سلام ,دنیا !  خوب")
    assert result.text == "سلام, دنیا! خوب"

    # Decimals and thousands separators must not be broken.
    assert normalize_text("3.14 and 1,000").text == "3.14 and 1,000"


# ---------------------------------------------------------------------------
# Level 3: words
# ---------------------------------------------------------------------------
def test_colloquial_mapping() -> None:
    result = normalize_text("میخوام برم خونه، نمیدونم چیکار کنم. چطوری؟")
    assert "می" + ZWNJ + "خواهم" in result.text
    assert "خانه" in result.text
    assert "نمی" + ZWNJ + "دانم" in result.text
    assert "چه کار" in result.text
    assert "چطور هستی" in result.text
    assert result.hits["colloquial"]["count"] >= 4


def test_lexical_map() -> None:
    options = NormalizationOptions(
        lexical_map={"NLP": "natural language processing"},
    )
    result = normalize_text("NLP is fun", options)
    assert result.text == "natural language processing is fun"
    assert "lexical_map" in result.hits


def test_protected_terms_survive_all_rules() -> None:
    options = NormalizationOptions(
        protected_words=["Python", "FastAPI"],
        lexical_map={"Python": "snake"},
    )
    result = normalize_text("Python and FastAPI are great", options)
    assert result.text == "Python and FastAPI are great"
    assert result.hits["protected_terms"]["count"] == 2


# ---------------------------------------------------------------------------
# Level 4: format
# ---------------------------------------------------------------------------
def test_english_casefold() -> None:
    assert normalize_text("Hello WORLD").text == "hello world"


def test_english_contractions() -> None:
    result = normalize_text("I don't like it. It's bad.")
    assert result.text == "i do not like it. it is bad."

    assert normalize_text("We can't go.").text == "we cannot go."


def test_casefold_preserves_cleaning_placeholders() -> None:
    result = normalize_text("Price <NUM> for <NATIONAL_ID> at <URL>")
    assert result.text == "price <NUM> for <NATIONAL_ID> at <URL>"
    assert "<num>" not in result.text
    # Only the prose word "Price" is reported as lowercased.
    assert result.hits["casefold"]["count"] == 1


# ---------------------------------------------------------------------------
# Audit, idempotence and safety
# ---------------------------------------------------------------------------
def test_audit_contains_levels_and_vocabulary() -> None:
    result = normalize_text("كتابها من ۱۲۳")
    stats = result.stats
    assert "arabic_to_persian" in result.hits
    assert "digits_ascii" in result.hits
    assert stats["idempotent"] is True
    assert stats["characters_before"] == len("كتابها من ۱۲۳")
    assert stats["vocabulary_before"] >= stats["vocabulary_after"] >= 0
    assert stats["levels"]["1"]
    assert "zwnj_before" in stats and "zwnj_after" in stats


@pytest.mark.parametrize("sample", SAMPLES, ids=[sample.id for sample in SAMPLES])
def test_normalization_is_idempotent_on_samples(sample) -> None:
    once = normalize_text(sample.text).text
    twice = normalize_text(once).text
    assert once == twice, sample.id


def test_custom_cycle_is_reported_as_non_idempotent() -> None:
    options = NormalizationOptions(lexical_map={"foo": "bar", "bar": "foo"})
    result = normalize_text("foo", options)
    assert result.stats["idempotent"] is False
    assert any("not idempotent" in warning for warning in result.warnings)


def test_empty_input_is_safe() -> None:
    result = normalize_text("")
    assert result.text == ""
    assert result.stats["idempotent"] is True
    assert result.stats["vocabulary_before"] == 0


def test_non_string_input_is_rejected() -> None:
    with pytest.raises(TypeError):
        normalize_text(None)  # type: ignore[arg-type]


def test_lexicon_integrity() -> None:
    assert all(key and value for key, value in COLLOQUIAL_FA.items())
    assert "میخوام" in COLLOQUIAL_FA
    assert all(key and value for key, value in CONTRACTIONS_EN.items())
    assert "don't" in CONTRACTIONS_EN
    assert "میز" in MI_ZWNJ_EXCEPTIONS
    assert "تنها" in HA_ZWNJ_EXCEPTIONS
