"""Integrity tests for the built-in sample library."""
import json

import pytest

from backend.app.resources.samples import (
    SAMPLE_BY_ID,
    SAMPLES,
    SENTENCE_CASES,
    get_sample,
    list_samples,
    sample_text,
)


def test_ids_are_unique_and_non_empty() -> None:
    ids = [sample.id for sample in SAMPLES]
    assert len(ids) == len(set(ids))
    assert all(ids)


def test_every_sample_is_complete() -> None:
    for sample in SAMPLES:
        assert sample.text.strip(), sample.id
        assert sample.title.strip(), sample.id
        assert sample.description.strip(), sample.id
        assert sample.language in {"fa", "en", "mixed"}, sample.id


def test_language_coverage() -> None:
    languages = [sample.language for sample in SAMPLES]
    assert languages.count("fa") >= 6
    assert languages.count("en") >= 3
    assert "mixed" in languages


def test_lookup_helpers() -> None:
    assert get_sample("fa-tweet-messy").language == "fa"
    assert sample_text("en-review").startswith("I watched")
    with pytest.raises(KeyError):
        get_sample("missing-sample")


def test_list_samples_is_json_ready() -> None:
    payload = list_samples()
    encoded = json.dumps(payload, ensure_ascii=False)
    assert "fa-tweet-messy" in encoded
    assert all(isinstance(item["tags"], list) for item in payload)
    assert len(SAMPLE_BY_ID) == len(SAMPLES)


def test_zwnj_sample_contains_the_exception_word() -> None:
    text = sample_text("fa-zwnj")
    assert "می\u200cروم" in text
    assert "میز" in text


def test_sentence_cases_are_well_formed() -> None:
    ids = [case["id"] for case in SENTENCE_CASES]
    assert len(ids) == len(set(ids))
    assert len(SENTENCE_CASES) >= 10
    for case in SENTENCE_CASES:
        assert str(case["text"]).strip()
        assert int(case["expected"]) >= 1
