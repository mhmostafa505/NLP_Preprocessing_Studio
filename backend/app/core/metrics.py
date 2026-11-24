"""Basic text metrics shared by the API and the UI.

These are intentionally simple and fast.  Tokenizer-specific counts arrive in
Step 5; this module answers the "characters / bytes / graphemes / words" questions
from the cleaning and tokenization slides.
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter

import regex

from pydantic import BaseModel, Field

# A grapheme cluster: what a human perceives as one character.  "آ" in NFD is
# two code points but one grapheme; a family emoji is many code points but one.
GRAPHEME_RE = regex.compile(r"\X")

# Unicode word: letters/numbers, optionally joined by apostrophes or ZWNJ/ZWJ.
WORD_RE = re.compile(r"[^\W_]+(?:['\u200c\u200d][^\W_]+)*", re.UNICODE)


class TextMetrics(BaseModel):
    characters: int = Field(ge=0)
    characters_no_whitespace: int = Field(ge=0)
    utf8_bytes: int = Field(ge=0)
    graphemes: int = Field(ge=0)
    lines: int = Field(ge=0)
    words: int = Field(ge=0)
    unique_words: int = Field(ge=0)
    type_token_ratio: float = Field(ge=0.0, le=1.0)


def grapheme_count(text: str) -> int:
    return len(GRAPHEME_RE.findall(text))


def word_tokens(text: str) -> list[str]:
    """Simple whitespace-free word extraction (not the pipeline tokenizer)."""
    return WORD_RE.findall(text)


def type_token_ratio(tokens: list[str]) -> float:
    """Unique types divided by total tokens; 0 for an empty list.

    TTR is length-sensitive: longer texts naturally have lower values.  The
    UI displays it next to the token count so the number is interpreted fairly.
    """
    if not tokens:
        return 0.0
    return round(len(set(tokens)) / len(tokens), 4)


def top_terms(tokens: list[str], n: int = 10, casefold: bool = False) -> list[dict[str, int | str]]:
    counts = Counter(t.casefold() for t in tokens) if casefold else Counter(tokens)
    return [{"term": term, "count": count} for term, count in counts.most_common(n)]


def text_metrics(text: str) -> TextMetrics:
    tokens = word_tokens(text)
    normalized = unicodedata.normalize("NFC", text)
    return TextMetrics(
        characters=len(text),
        characters_no_whitespace=sum(1 for c in text if not c.isspace()),
        utf8_bytes=len(text.encode("utf-8")),
        graphemes=grapheme_count(text),
        lines=(text.count("\n") + 1) if text else 0,
        words=len(tokens),
        unique_words=len(set(tokens)),
        type_token_ratio=type_token_ratio(tokens),
    )
