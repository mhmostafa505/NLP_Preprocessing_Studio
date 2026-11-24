"""Script-ratio language detection tests."""
from backend.app.core.language import detect_language


def test_persian_text_is_detected() -> None:
    result = detect_language("سلام دنیا، این یک متن فارسی است.")
    assert result.language == "fa"
    assert result.persian_ratio > 0.9
    assert result.confidence > 0.9


def test_english_text_is_detected() -> None:
    result = detect_language("This is a simple English sentence.")
    assert result.language == "en"
    assert result.latin_ratio > 0.9


def test_mixed_text_is_detected() -> None:
    result = detect_language("سلام hello دنیا world")
    assert result.language == "mixed"
    assert 0.3 < result.persian_ratio < 0.7
    assert 0.3 < result.latin_ratio < 0.7


def test_numbers_and_punctuation_are_unknown() -> None:
    result = detect_language("12345 !!! ---")
    assert result.language == "unknown"
    assert result.letters == 0
    assert result.confidence == 0.0


def test_ratios_sum_to_one() -> None:
    result = detect_language("سلام hello دنیا world 123")
    total = result.persian_ratio + result.latin_ratio + result.other_ratio
    assert total == 1.0
