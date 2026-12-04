"""Morphology tests: English stemmers/WordNet and Persian Hazm/rules."""
import pytest

from backend.app.core.config import (
    EnglishPos,
    EnglishStemmer,
    MorphologyMethod,
    MorphologyOptions,
)
from backend.app.core.stages.morphology import (
    apply_morphology,
    is_protected,
    rules_stem,
    script_of,
)


def test_none_keeps_every_token() -> None:
    result = apply_morphology(
        ["Running", "کتاب‌ها"],
        MorphologyOptions(method=MorphologyMethod.none),
        language="en",
    )
    assert result.tokens == ["Running", "کتاب‌ها"]
    assert result.stats["changed_count"] == 0
    assert result.warnings == []


def test_english_snowball_stem() -> None:
    result = apply_morphology(
        ["running", "studies", "generously"],
        MorphologyOptions(method=MorphologyMethod.stem, en_stemmer=EnglishStemmer.snowball),
        language="en",
    )
    assert result.tokens == ["run", "studi", "generous"]
    assert any("not real words" in warning for warning in result.warnings)


def test_english_porter_and_lancaster_differ() -> None:
    porter = apply_morphology(
        ["better", "was"],
        MorphologyOptions(method=MorphologyMethod.stem, en_stemmer=EnglishStemmer.porter),
        language="en",
    )
    lancaster = apply_morphology(
        ["better", "was"],
        MorphologyOptions(method=MorphologyMethod.stem, en_stemmer=EnglishStemmer.lancaster),
        language="en",
    )
    assert porter.tokens == ["better", "wa"]
    assert lancaster.tokens == ["bet", "was"]


def test_english_lemma_with_default_verb_pos() -> None:
    result = apply_morphology(
        ["running", "studies", "went", "is"],
        MorphologyOptions(method=MorphologyMethod.lemma),
        language="en",
    )
    assert result.tokens == ["run", "study", "go", "be"]


def test_english_lemma_depends_on_pos() -> None:
    adjective = apply_morphology(
        ["better"],
        MorphologyOptions(
            method=MorphologyMethod.lemma, en_lemma_pos=EnglishPos.adjective
        ),
        language="en",
    )
    verb = apply_morphology(
        ["better"],
        MorphologyOptions(method=MorphologyMethod.lemma, en_lemma_pos=EnglishPos.verb),
        language="en",
    )
    assert adjective.tokens == ["good"]
    assert verb.tokens == ["better"]
    assert any("fixed POS" in warning for warning in verb.warnings)


def test_english_lemma_noun_pos() -> None:
    result = apply_morphology(
        ["dogs", "cities"],
        MorphologyOptions(
            method=MorphologyMethod.lemma, en_lemma_pos=EnglishPos.noun
        ),
        language="en",
    )
    assert result.tokens == ["dog", "city"]


def test_english_lemma_lowercases() -> None:
    result = apply_morphology(
        ["Running", "Python"],
        MorphologyOptions(method=MorphologyMethod.lemma),
        language="en",
    )
    assert result.tokens == ["run", "Python"]
    assert result.stats["protected_count"] == 1


def test_persian_hazm_lemma() -> None:
    result = apply_morphology(
        ["کتاب‌ها", "می‌روم", "زیباترین", "خانه‌ام"],
        MorphologyOptions(method=MorphologyMethod.lemma, fa_backend="hazm"),
        language="fa",
    )
    assert result.tokens == ["کتاب", "رفت", "زیبا", "خانه"]
    assert any("dictionary-based" in warning for warning in result.warnings)


def test_persian_hazm_stem_over_stems() -> None:
    result = apply_morphology(
        ["کتاب‌ها", "بیمارستان", "داستان"],
        MorphologyOptions(method=MorphologyMethod.stem, fa_backend="hazm"),
        language="fa",
    )
    # Hazm's stemmer is suffix stripping; these two are documented failures.
    assert result.tokens == ["کتاب", "بیمارس", "داس"]
    assert any("not real words" in warning for warning in result.warnings)


def test_persian_rules_backend() -> None:
    result = apply_morphology(
        ["کتاب‌ها", "دانشجویان", "بیمارستان", "بیشتر", "زیباترین"],
        MorphologyOptions(method=MorphologyMethod.lemma, fa_backend="rules"),
        language="fa",
    )
    assert result.tokens == ["کتاب", "دانشجو", "بیمارستان", "بیشتر", "زیبا"]
    assert any("naive suffix stripper" in warning for warning in result.warnings)


def test_rules_stem_directly() -> None:
    assert rules_stem("کتاب‌ها") == "کتاب"
    assert rules_stem("کتابهای") == "کتاب"
    assert rules_stem("دانشجویان") == "دانشجو"
    assert rules_stem("بیمارستان") == "بیمارستان"
    assert rules_stem("تنها") == "تنها"
    assert rules_stem("دختر") == "دختر"
    assert rules_stem("خانه") == "خانه"


def test_protected_terms_numbers_and_acronyms() -> None:
    result = apply_morphology(
        ["Python", "NLP", "GPT4", "3.14", "DNA", "book", "<NUM>", "<NATIONAL_ID>"],
        MorphologyOptions(method=MorphologyMethod.stem),
        language="en",
    )
    assert result.tokens == [
        "Python",
        "NLP",
        "GPT4",
        "3.14",
        "DNA",
        "book",
        "<NUM>",
        "<NATIONAL_ID>",
    ]
    assert result.stats["protected_count"] == 7
    reasons = {entry["token"]: entry["reason"] for entry in result.audit}
    assert reasons["Python"] == "protected_term"
    assert reasons["GPT4"] == "numeric"
    assert reasons["DNA"] == "acronym"
    assert reasons["<NUM>"] == "placeholder"
    assert reasons["<NATIONAL_ID>"] == "placeholder"


def test_protection_helper() -> None:
    protect = frozenset({"python"})
    assert is_protected("Python", protect) == "protected_term"
    assert is_protected("2026", protect) == "numeric"
    assert is_protected("DNA", protect) == "acronym"
    assert is_protected("!!!", protect) == "no_letters"
    assert is_protected("<NUM>", protect) == "placeholder"
    assert is_protected("<URL>", protect) == "placeholder"
    assert is_protected("book", protect) is None


def test_script_detection_and_mixed_routing() -> None:
    assert script_of("کتاب") == "fa"
    assert script_of("book") == "en"
    assert script_of("123") == "other"

    result = apply_morphology(
        ["کتاب‌ها", "running"],
        MorphologyOptions(method=MorphologyMethod.lemma),
        language="auto",
    )
    assert result.tokens == ["کتاب", "run"]
    assert result.stats["processed"]["fa"] == 1
    assert result.stats["processed"]["en"] == 1
    assert any("mixes scripts" in warning.lower() for warning in result.warnings)


def test_comparison_tables() -> None:
    english = apply_morphology(
        ["studies", "Python"],
        MorphologyOptions(method=MorphologyMethod.lemma),
        language="en",
    )
    rows = english.stats["english_comparison"]
    assert [row["token"] for row in rows] == ["studies"]
    row = rows[0]
    assert row["porter"] == "studi"
    assert row["snowball"] == "studi"
    assert row["lancaster"] == "study"
    assert row["wordnet"] == "study"

    persian = apply_morphology(
        ["کتاب‌ها", "بیمارستان"],
        MorphologyOptions(method=MorphologyMethod.lemma),
        language="fa",
    )
    rows = persian.stats["persian_comparison"]
    by_token = {row["token"]: row for row in rows}
    assert by_token["کتاب‌ها"]["hazm_lemma"] == "کتاب"
    assert by_token["کتاب‌ها"]["hazm_stem"] == "کتاب"
    assert by_token["کتاب‌ها"]["rules"] == "کتاب"
    assert by_token["بیمارستان"]["hazm_stem"] == "بیمارس"
    assert by_token["بیمارستان"]["rules"] == "بیمارستان"


def test_pos_effect_table() -> None:
    result = apply_morphology(
        ["better", "went"],
        MorphologyOptions(method=MorphologyMethod.lemma),
        language="en",
    )
    rows = {row["token"]: row for row in result.stats["pos_effect"]}
    assert rows["better"]["adjective"] == "good"
    assert rows["better"]["verb"] == "better"
    assert rows["went"]["verb"] == "go"
    assert rows["went"]["noun"] == "went"


def test_audit_truncates_at_300() -> None:
    result = apply_morphology(
        ["dogs"] * 350,
        MorphologyOptions(
            method=MorphologyMethod.lemma, en_lemma_pos=EnglishPos.noun
        ),
        language="en",
    )
    assert result.stats["changed_count"] == 350
    assert result.stats["audit_truncated"] is True
    assert len(result.audit) == 300
    assert len(result.stats["examples"]) == 12
    assert any("truncated" in warning for warning in result.warnings)


def test_stats_counts() -> None:
    result = apply_morphology(
        ["running", "running", "book"],
        MorphologyOptions(method=MorphologyMethod.stem),
        language="en",
    )
    assert result.stats["tokens_before"] == 3
    assert result.stats["tokens_after"] == 3
    assert result.stats["changed_count"] == 2
    assert result.stats["changed_ratio"] == 0.6667
    assert result.stats["unique_before"] == 2
    assert result.stats["unique_after"] == 2


def test_unchanged_tokens_warn() -> None:
    result = apply_morphology(
        ["zzz", "qwerty"],
        MorphologyOptions(method=MorphologyMethod.lemma),
        language="en",
    )
    assert result.tokens == ["zzz", "qwerty"]
    assert any("No token changed" in warning for warning in result.warnings)


def test_empty_token_list() -> None:
    result = apply_morphology([], MorphologyOptions(), language="en")
    assert result.tokens == []
    assert result.audit == []
    assert result.stats["changed_ratio"] == 0.0
    assert "english_comparison" not in result.stats


def test_non_list_input_is_rejected() -> None:
    with pytest.raises(TypeError):
        apply_morphology("running", MorphologyOptions())  # type: ignore[arg-type]
