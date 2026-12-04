"""Cleaning-stage tests: one behaviour per test, mostly table-driven."""
import pytest

from backend.app.core.config import (
    CleaningOptions,
    EmojiPolicy,
    HashtagPolicy,
    NumberPolicy,
    PipelineOptions,
    PunctuationPolicy,
    ReplacementPolicy,
)
from backend.app.core.stages.cleaning import clean_text
from backend.app.resources.samples import sample_text


def test_html_tags_scripts_and_entities() -> None:
    result = clean_text(sample_text("en-html"))
    assert "<" not in result.text and ">" not in result.text
    assert "alert" not in result.text          # script content dropped
    assert "color:red" not in result.text      # style content dropped
    assert "Scientists discovered a new species & published the results." in result.text
    assert "html_tags" in result.stats["steps"]


def test_html_can_be_disabled_with_warning() -> None:
    result = clean_text("<b>hi</b>", CleaningOptions(html=False))
    assert "<b>" in result.text
    assert any("HTML-like markup" in warning for warning in result.warnings)


def test_urls_remove_placeholder_keep() -> None:
    text = "see https://example.com/a?b=1 now"
    assert "example.com" not in clean_text(text, CleaningOptions()).text

    placeholder = clean_text(text, CleaningOptions(urls=ReplacementPolicy.placeholder)).text
    assert "<URL>" in placeholder

    kept = clean_text(text, CleaningOptions(urls=ReplacementPolicy.keep)).text
    assert "https://example.com/a?b=1" in kept


def test_emails_remove_and_placeholder() -> None:
    text = "mail me at student@example.com please"
    removed = clean_text(text, CleaningOptions()).text
    assert "@" not in removed

    placeholder = clean_text(text, CleaningOptions(emails=ReplacementPolicy.placeholder)).text
    assert "<EMAIL>" in placeholder


def test_mentions_remove_and_placeholder() -> None:
    text = "hi @ali_1990 thanks"
    removed = clean_text(text, CleaningOptions()).text
    assert "@ali_1990" not in removed

    placeholder = clean_text(text, CleaningOptions(mentions=ReplacementPolicy.placeholder)).text
    assert "<USER>" in placeholder


def test_hashtags_strip_hash_and_remove() -> None:
    text = "#تهران is nice"
    stripped = clean_text(text, CleaningOptions()).text
    assert stripped == "تهران is nice"

    removed = clean_text(text, CleaningOptions(hashtags=HashtagPolicy.remove)).text
    assert "#" not in removed and "تهران" not in removed


def test_emoji_keep_remove_label() -> None:
    text = "good 😍 day"
    assert "😍" in clean_text(text, CleaningOptions()).text
    assert "😍" not in clean_text(text, CleaningOptions(emoji=EmojiPolicy.remove)).text

    labelled = clean_text(text, CleaningOptions(emoji=EmojiPolicy.label)).text
    assert "smiling_face" in labelled.lower()


def test_emoji_removal_spaces_interior_and_trims_edges() -> None:
    options = CleaningOptions(emoji=EmojiPolicy.remove)
    assert clean_text("سلام😀خوبی", options).text == "سلام خوبی"
    assert clean_text("😀سلام", options).text == "سلام"
    assert clean_text("سلام😀", options).text == "سلام"
    assert clean_text("😀😀سلام😀😀", options).text == "سلام"
    assert clean_text("😀", options).text == ""


def test_invisible_removed_but_zwnj_and_zwj_kept() -> None:
    text = "می\u200cروم\u200f خوب\u200b است 😍\u200d😍"
    output = clean_text(text, CleaningOptions()).text
    assert "\u200c" in output          # ZWNJ is language data
    assert "\u200d" in output          # ZWJ joins emoji sequences
    assert "\u200f" not in output      # RLM removed
    assert "\u200b" not in output      # zero-width space removed


def test_repeated_punctuation_collapsed() -> None:
    output = clean_text(
        "wow!!!! ok????",
        CleaningOptions(punctuation=PunctuationPolicy.keep),
    ).text
    assert output == "wow! ok?"


def test_elongation_reduced_for_both_scripts() -> None:
    output = clean_text("سلاااام helloooo coffee", CleaningOptions()).text
    assert "سلام" in output
    assert "helloooo" not in output
    assert "coffee" in output          # a real double letter stays


def test_number_policies() -> None:
    text = "قیمت ۱۲۳۴۵ تومان و 42 dollar"
    kept = clean_text(text, CleaningOptions()).text
    assert "۱۲۳۴۵" in kept and "42" in kept

    placeholder = clean_text(text, CleaningOptions(numbers=NumberPolicy.placeholder)).text
    assert placeholder.count("<NUM>") == 2

    removed = clean_text(text, CleaningOptions(numbers=NumberPolicy.remove)).text
    assert "12345" not in removed and "42" not in removed


def test_pii_masks_phone_email_and_national_id() -> None:
    result = clean_text(sample_text("fa-pii"), CleaningOptions(pii=True))
    assert "<PHONE>" in result.text
    assert "<EMAIL>" in result.text
    assert "<NATIONAL_ID>" in result.text
    assert "student@example.com" not in result.text
    assert result.stats["counts"]["pii"]["phones"] == 1
    assert result.stats["counts"]["pii"]["emails"] == 1
    assert result.stats["counts"]["emails"] == 1  # detection count, not masked count


def test_pii_warning_only_when_pii_found() -> None:
    without_pii = clean_text("یک متن ساده است", CleaningOptions(pii=True))
    assert not any("PII masking" in warning for warning in without_pii.warnings)

    with_pii = clean_text("ایمیل student@example.com", CleaningOptions(pii=True))
    assert any("PII masking" in warning for warning in with_pii.warnings)


def test_sentence_snapshot_survives_punctuation_removal() -> None:
    result = clean_text(
        "سلام! دنیا؟",
        CleaningOptions(punctuation=PunctuationPolicy.remove),
    )
    assert "!" not in result.text and "؟" not in result.text
    assert "!" in result.sentence_text and "؟" in result.sentence_text
    assert any("sentence snapshot" in warning for warning in result.warnings)


def test_presets_change_behaviour() -> None:
    topic = PipelineOptions(preset="topic").resolved_cleaning()
    topic_out = clean_text("خبر مهم 😍 www.example.com 123", topic).text
    assert "😍" not in topic_out
    assert "example.com" not in topic_out
    assert "123" not in topic_out

    sentiment = PipelineOptions(preset="sentiment").resolved_cleaning()
    sentiment_out = clean_text("عالی بود 😍!!! 123", sentiment).text
    assert "😍" in sentiment_out
    assert "!!!" in sentiment_out
    assert "<NUM>" in sentiment_out


def test_warnings_for_emoji_and_arabic_variants() -> None:
    emoji_result = clean_text("خوب 😍", CleaningOptions(emoji=EmojiPolicy.remove))
    assert any("Emoji were removed" in warning for warning in emoji_result.warnings)

    arabic_result = clean_text(sample_text("fa-arabic-variants"))
    assert any("Arabic letter variants" in warning for warning in arabic_result.warnings)


@pytest.mark.parametrize("text", ["", "   ", "\n\n"])
def test_empty_input_is_safe(text: str) -> None:
    result = clean_text(text, CleaningOptions())
    assert result.text == ""
    assert result.sentence_text == ""
    assert result.stats["characters_before"] == len(text)


def test_audit_stats_are_complete() -> None:
    source = "<b>hi</b> https://example.com"
    result = clean_text(source, CleaningOptions())
    stats = result.stats
    assert stats["characters_before"] == len(source)
    assert stats["characters_after"] == len(result.text)
    assert stats["words_before"] >= stats["words_after"]
    assert "counts" in stats and "steps" in stats and "options" in stats
    assert stats["counts"]["urls"] == 1
    assert stats["counts"]["emoji"] == 0


def test_zwnj_word_survives_cleaning() -> None:
    text = "می\u200cروم به خانه"
    result = clean_text(text, CleaningOptions())
    assert result.text == text
    assert "\u200c" in result.text


def test_non_string_input_is_rejected() -> None:
    with pytest.raises(TypeError):
        clean_text(None)  # type: ignore[arg-type]
