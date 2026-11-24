"""Lightweight script-based language detection.

This is **not** a statistical language classifier.  It counts letters from the
Arabic/Persian and Latin scripts and returns a practical hint for choosing a
tokenizer.  Persian and Arabic share a script, so Arabic-script text is labelled
``fa`` by default; the UI always lets the user override the choice.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

LanguageCode = Literal["fa", "en", "mixed", "unknown"]

# Arabic block + presentation forms (Persian uses the Arabic script).
ARABIC_RANGES: tuple[tuple[int, int], ...] = (
    (0x0600, 0x06FF),
    (0x0750, 0x077F),
    (0x08A0, 0x08FF),
    (0xFB50, 0xFDFF),
    (0xFE70, 0xFEFF),
)

# Basic Latin, Latin-1 Supplement, Latin Extended-A/B, Latin Extended Additional.
LATIN_RANGES: tuple[tuple[int, int], ...] = (
    (0x0041, 0x005A),
    (0x0061, 0x007A),
    (0x00C0, 0x024F),
    (0x1E00, 0x1EFF),
    (0x2C60, 0x2C7F),
    (0xA720, 0xA7FF),
)


def _in_ranges(code: int, ranges: tuple[tuple[int, int], ...]) -> bool:
    return any(start <= code <= end for start, end in ranges)


class LanguageDetection(BaseModel):
    language: LanguageCode
    confidence: float = Field(ge=0.0, le=1.0)
    persian_ratio: float = Field(ge=0.0, le=1.0)
    latin_ratio: float = Field(ge=0.0, le=1.0)
    other_ratio: float = Field(ge=0.0, le=1.0)
    letters: int = Field(ge=0)


def detect_language(text: str) -> LanguageDetection:
    """Return a script-ratio based language hint.

    Rules:
    - >= 60% Arabic-script letters -> ``fa``
    - >= 60% Latin letters          -> ``en``
    - both >= 20%                   -> ``mixed``
    - otherwise the dominant script if it reaches 40%, else ``unknown``
    """
    persian = latin = other = 0
    for char in text:
        if not char.isalpha():
            continue
        code = ord(char)
        if _in_ranges(code, ARABIC_RANGES):
            persian += 1
        elif _in_ranges(code, LATIN_RANGES):
            latin += 1
        else:
            other += 1

    total = persian + latin + other
    if total == 0:
        return LanguageDetection(
            language="unknown",
            confidence=0.0,
            persian_ratio=0.0,
            latin_ratio=0.0,
            other_ratio=0.0,
            letters=0,
        )

    fa = persian / total
    en = latin / total
    ot = other / total

    if fa >= 0.60:
        language: LanguageCode = "fa"
        confidence = fa
    elif en >= 0.60:
        language = "en"
        confidence = en
    elif fa >= 0.20 and en >= 0.20:
        language = "mixed"
        confidence = min(fa, en) * 2.0
    elif fa >= 0.40 and fa > en:
        language = "fa"
        confidence = fa
    elif en >= 0.40 and en > fa:
        language = "en"
        confidence = en
    else:
        language = "unknown"
        confidence = 0.0

    return LanguageDetection(
        language=language,
        confidence=round(min(confidence, 1.0), 4),
        persian_ratio=round(fa, 4),
        latin_ratio=round(en, 4),
        other_ratio=round(ot, 4),
        letters=total,
    )
