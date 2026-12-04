"""Stage 4: sentence segmentation and word tokenization.

Two jobs live here because they are tightly coupled:

* **Sentence splitting** must happen while punctuation is still present.  The
  splitter therefore works on the snapshot produced by the cleaning stage, not
  on the aggressively cleaned text.  It protects abbreviations, acronyms,
  decimals and initials before looking for ``.!?؟…`` boundaries, so
  ``Dr. Smith``, ``3.14`` and ``U.S.A.`` do not become three sentences.
* **Word tokenization** offers the four methods the course compares:
  a Unicode-aware regex, Hazm (recommended for Persian), NLTK (recommended for
  English) and plain whitespace.  Every method returns the same shape, so the
  UI can render a comparison table.

ZWNJ is kept inside tokens by default.  ``zwnj="split"`` is available to
demonstrate what goes wrong when ``میروم`` becomes ``می`` + ``روم``.
"""
from __future__ import annotations

import re
import time
import unicodedata
from dataclasses import dataclass, field
from typing import Any

from backend.app.core.config import (
    TokenizationOptions,
    TokenizerMethod,
)
from backend.app.core.language import detect_language
from backend.app.core.placeholders import PLACEHOLDER_RE
from backend.app.core.metrics import grapheme_count

ZWNJ = "\u200c"
PROTECT_CHAR = "\uE000"

SENTENCE_END = ".!?؟…"
CLOSERS = "»\"”’')]}›"

# Word tokens: letters/digits, optionally joined by apostrophes, ZWNJ or ZWJ.
# Numbers are matched first so 3.14 and 1,000 stay single tokens.
TOKEN_RE = re.compile(
    r"\d+(?:[.,]\d+)*"
    r"|[^\W_]+(?:['’\u200c\u200d][^\W_]+)*",
    re.UNICODE,
)
TOKEN_WITH_PUNCT_RE = re.compile(
    r"\d+(?:[.,]\d+)*"
    r"|[^\W_]+(?:['’\u200c\u200d][^\W_]+)*"
    r"|[^\w\s]",
    re.UNICODE,
)

# Abbreviations whose final period does not end a sentence.
ABBREVIATIONS = (
    "mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "vs", "etc",
    "fig", "figs", "no", "inc", "ltd", "co", "corp", "dept", "univ",
    "approx", "jan", "feb", "mar", "apr", "jun", "jul", "aug", "sep",
    "sept", "oct", "nov", "dec", "cf", "al",
)
ABBREVIATION_RE = re.compile(
    r"\b(?:" + "|".join(ABBREVIATIONS) + r")\.",
    re.IGNORECASE,
)
ACRONYM_RE = re.compile(r"\b(?:[A-Za-z]\.){2,}")
DECIMAL_RE = re.compile(r"(?<=\d)\.(?=\d)")
INITIAL_RE = re.compile(r"(?<!\S)([A-Z])\.(?=\s+[A-Z])")

_HAZM_TOKENIZER: Any = None
_NLTK_READY = False


# ---------------------------------------------------------------------------
# Sentence segmentation
# ---------------------------------------------------------------------------
def _protect_for_splitting(text: str) -> str:
    """Replace non-boundary periods with a private-use character.

    The replacement preserves length, so indices can still be used to slice the
    original text.

    Uppercase acronyms are a special case: ``U.S.A.`` is normally protected,
    but when it is followed by a capitalised word it is overwhelmingly likely
    to end a sentence (``... in the U.S.A. It is big.``).  Lowercase acronyms
    such as ``e.g.`` and ``p.m.`` are always protected.
    """

    def protect_acronym(match: re.Match[str]) -> str:
        token = match.group(0)
        letters = [part for part in token.split(".") if part]
        followed_by_capital = bool(
            re.match(r"\s+[A-Z]", text[match.end() : match.end() + 4])
        )
        if letters and all(part.isupper() for part in letters) and followed_by_capital:
            return token[:-1].replace(".", PROTECT_CHAR) + "."
        return token.replace(".", PROTECT_CHAR)

    protected = ACRONYM_RE.sub(protect_acronym, text)
    protected = ABBREVIATION_RE.sub(
        lambda m: m.group(0)[:-1] + PROTECT_CHAR,
        protected,
    )
    protected = DECIMAL_RE.sub(PROTECT_CHAR, protected)
    protected = INITIAL_RE.sub(
        lambda m: m.group(0)[:-1] + PROTECT_CHAR,
        protected,
    )
    return protected


def split_sentences(text: str) -> list[str]:
    """Split text into sentences without breaking common abbreviations.

    Rules:
    - a run of ``.!?؟…`` ends a sentence when followed by whitespace or end;
    - closing quotes/brackets immediately after the mark stay in the sentence;
    - a newline is also a boundary (social text and poetry use line breaks);
    - protected periods (abbreviations, acronyms, decimals, initials) are not.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if not text.strip():
        return []

    protected = _protect_for_splitting(text)
    sentences: list[str] = []
    start = 0
    index = 0
    length = len(protected)

    while index < length:
        char = protected[index]
        boundary: int | None = None

        if char in SENTENCE_END:
            after = index + 1
            while after < length and protected[after] in SENTENCE_END:
                after += 1
            while after < length and protected[after] in CLOSERS:
                after += 1
            if after >= length or protected[after].isspace():
                boundary = after
        elif char == "\n":
            boundary = index

        if boundary is not None:
            sentence = text[start:boundary].strip()
            if sentence:
                sentences.append(sentence)
            cursor = boundary
            while cursor < length and protected[cursor].isspace():
                cursor += 1
            start = cursor
            index = cursor
            continue

        index += 1

    tail = text[start:].strip()
    if tail:
        sentences.append(tail)
    return sentences


# ---------------------------------------------------------------------------
# Tokenizers
# ---------------------------------------------------------------------------
def _hazm_tokenize(text: str) -> list[str]:
    global _HAZM_TOKENIZER
    if _HAZM_TOKENIZER is None:
        from hazm import WordTokenizer

        _HAZM_TOKENIZER = WordTokenizer()
    return list(_HAZM_TOKENIZER.tokenize(text))


def _nltk_tokenize(text: str) -> list[str]:
    global _NLTK_READY
    import nltk

    if not _NLTK_READY:
        try:
            nltk.data.find("tokenizers/punkt_tab")
        except LookupError:
            nltk.download("punkt_tab", quiet=True)
        _NLTK_READY = True
    return list(nltk.word_tokenize(text))


def _has_alnum(token: str) -> bool:
    return any(char.isalnum() for char in token)


def _resolve_method(options: TokenizationOptions, language: str) -> str:
    if options.method is not TokenizerMethod.auto:
        return options.method.value
    if language == "fa":
        return "hazm"
    if language == "en":
        return "nltk"
    return "regex"


def _mask_placeholders(text: str) -> tuple[str, dict[str, str]]:
    """Swap ``<NUM>`` style labels for word-like masks before tokenizing.

    A tokenizer splits on ``<`` and ``>``, so an unmasked ``<NATIONAL_ID>``
    becomes ``NATIONAL_ID`` and later stages can no longer recognise it as a
    cleaning label.  The masks are alphanumeric, so every tokenizer keeps them
    as one token, and they are restored byte-for-byte afterwards.
    """
    mapping: dict[str, str] = {}

    def replace(match: re.Match[str]) -> str:
        # Letters only: Hazm and NLTK split camel-case words and digit
        # boundaries, which would shred the mask into separate tokens.
        index = len(mapping)
        suffix = ""
        while True:
            suffix = chr(ord("a") + index % 26) + suffix
            index = index // 26 - 1
            if index < 0:
                break
        mask = f"zxqplaceholder{suffix}zqx"
        mapping[mask] = match.group(0)
        return mask

    return PLACEHOLDER_RE.sub(replace, text), mapping


def _restore_placeholders(
    tokens: list[str], mapping: dict[str, str]
) -> list[str]:
    if not mapping:
        return tokens
    return [mapping.get(token, token) for token in tokens]


def _raw_tokens(
    text: str,
    method: str,
    options: TokenizationOptions,
) -> tuple[list[str], str | None]:
    """Return raw tokens and an optional fallback warning."""
    masked, placeholders = _mask_placeholders(text)

    if method == "regex":
        pattern = TOKEN_WITH_PUNCT_RE if options.keep_punctuation else TOKEN_RE
        tokens, warning = pattern.findall(masked), None
    elif method == "whitespace":
        tokens, warning = masked.split(), None
    elif method == "hazm":
        try:
            tokens, warning = _hazm_tokenize(masked), None
        except Exception as exc:  # noqa: BLE001 - optional dependency at runtime
            pattern = TOKEN_WITH_PUNCT_RE if options.keep_punctuation else TOKEN_RE
            tokens = pattern.findall(masked)
            warning = f"Hazm tokenizer unavailable ({exc}); regex tokenizer used."
    elif method == "nltk":
        try:
            tokens, warning = _nltk_tokenize(masked), None
        except Exception as exc:  # noqa: BLE001 - optional dependency at runtime
            pattern = TOKEN_WITH_PUNCT_RE if options.keep_punctuation else TOKEN_RE
            tokens = pattern.findall(masked)
            warning = f"NLTK tokenizer unavailable ({exc}); regex tokenizer used."
    else:
        pattern = TOKEN_WITH_PUNCT_RE if options.keep_punctuation else TOKEN_RE
        tokens = pattern.findall(masked)
        warning = f"Unknown tokenizer '{method}'; regex tokenizer used."

    return _restore_placeholders(tokens, placeholders), warning


def _tokenize_tokens(
    text: str,
    options: TokenizationOptions,
    language: str,
) -> tuple[list[str], str, list[str]]:
    method = _resolve_method(options, language)
    raw, fallback_warning = _raw_tokens(text, method, options)
    warnings: list[str] = []
    if fallback_warning:
        warnings.append(fallback_warning)

    tokens = raw
    if not options.keep_punctuation:
        tokens = [token for token in tokens if _has_alnum(token)]

    if options.zwnj == "split":
        expanded: list[str] = []
        for token in tokens:
            expanded.extend(part for part in token.split(ZWNJ) if part)
        tokens = expanded

    filtered = 0
    if options.min_token_length > 1:
        kept = [token for token in tokens if len(token) >= options.min_token_length]
        filtered = len(tokens) - len(kept)
        tokens = kept

    if filtered:
        warnings.append(
            f"{filtered} token(s) shorter than {options.min_token_length} characters were removed."
        )
    if options.zwnj == "split" and ZWNJ in text:
        warnings.append(
            "Tokens were split on ZWNJ; Persian compounds such as می‌روم become two tokens and usually lose meaning."
        )
    if not tokens:
        warnings.append("Tokenization produced no tokens; check the input and filters.")

    return tokens, method, warnings


# ---------------------------------------------------------------------------
# Result
# ---------------------------------------------------------------------------
@dataclass
class TokenizationResult:
    sentences: list[str]
    tokens: list[str]
    chunks: list[list[str]] = field(default_factory=list)
    stats: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


def _chunk(tokens: list[str], size: int, overlap: int) -> list[list[str]]:
    if size <= 0 or not tokens:
        return []
    step = max(size - overlap, 1)
    chunks: list[list[str]] = []
    for start in range(0, len(tokens), step):
        chunk = tokens[start : start + size]
        if chunk:
            chunks.append(chunk)
        if start + size >= len(tokens):
            break
    return chunks


def _is_numeric(token: str) -> bool:
    return bool(re.fullmatch(r"\d+(?:[.,]\d+)*", token))


def _comparison(
    text: str,
    options: TokenizationOptions,
    language: str,
) -> list[dict[str, Any]]:
    """Tokenize the same text with every method for the UI comparison table."""
    sample = text[:5000]
    rows: list[dict[str, Any]] = []
    for method in ("regex", "hazm", "nltk", "whitespace"):
        method_options = options.model_copy(
            update={
                "method": TokenizerMethod(method),
                "chunk_size": 0,
                "chunk_overlap": 0,
            }
        )
        started = time.perf_counter()
        try:
            tokens, used, _ = _tokenize_tokens(sample, method_options, language)
            duration = (time.perf_counter() - started) * 1000
            rows.append(
                {
                    "method": method,
                    "used": used,
                    "count": len(tokens),
                    "unique": len(set(tokens)),
                    "duration_ms": round(duration, 2),
                    "sample": tokens[:8],
                    "error": None,
                }
            )
        except Exception as exc:  # noqa: BLE001 - one failed method must not break the table
            duration = (time.perf_counter() - started) * 1000
            rows.append(
                {
                    "method": method,
                    "used": method,
                    "count": 0,
                    "unique": 0,
                    "duration_ms": round(duration, 2),
                    "sample": [],
                    "error": str(exc),
                }
            )
    return rows


def tokenize_text(
    text: str,
    options: TokenizationOptions | None = None,
    language: str = "auto",
    include_comparison: bool = True,
) -> TokenizationResult:
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    options = options or TokenizationOptions()
    detected = detect_language(text).language if language == "auto" else language
    if detected not in {"fa", "en", "mixed", "unknown"}:
        detected = "mixed"

    sentences = split_sentences(text) if options.split_sentences else []
    tokens, method, warnings = _tokenize_tokens(text, options, detected)

    if detected == "unknown":
        detected = "mixed"

    if method == "nltk" and detected == "fa":
        warnings.append("NLTK word_tokenize is trained on English; Hazm is recommended for Persian.")
    if method == "hazm" and detected == "en":
        warnings.append("Hazm is designed for Persian; NLTK is recommended for English.")
    if method == "regex" and language == "auto" and detected == "mixed":
        warnings.append("Mixed or unknown text: the language-agnostic regex tokenizer was used.")

    chunks = _chunk(tokens, options.chunk_size, options.chunk_overlap)
    if options.chunk_size and len(tokens) > options.chunk_size:
        warnings.append(
            f"Text was chunked into {len(chunks)} windows of {options.chunk_size} tokens with {options.chunk_overlap} overlap."
        )
    comparison_truncated = False
    comparison: list[dict[str, Any]] = []
    if include_comparison:
        comparison = _comparison(text, options, detected)
        comparison_truncated = len(text) > 5000
        if comparison_truncated:
            warnings.append(
                "The tokenizer comparison table uses the first 5,000 characters to keep the response fast."
            )

    unique_tokens = len(set(tokens))
    token_lengths = [len(token) for token in tokens]
    punctuation_chars = sum(
        1 for char in text if unicodedata.category(char).startswith("P")
    )

    stats: dict[str, Any] = {
        "characters": len(text),
        "graphemes": grapheme_count(text),
        "sentences": len(sentences),
        "tokens": len(tokens),
        "unique_tokens": unique_tokens,
        "type_token_ratio": round(unique_tokens / len(tokens), 4) if tokens else 0.0,
        "average_token_length": (
            round(sum(token_lengths) / len(token_lengths), 2) if token_lengths else 0.0
        ),
        "max_token_length": max(token_lengths) if token_lengths else 0,
        "zwnj_tokens": sum(1 for token in tokens if ZWNJ in token),
        "numeric_tokens": sum(1 for token in tokens if _is_numeric(token)),
        "punctuation_characters": punctuation_chars,
        "tokens_per_sentence": (
            round(len(tokens) / len(sentences), 2) if sentences else 0.0
        ),
        "chunks": len(chunks),
        "method": method,
        "language": detected,
        "comparison": comparison,
        "comparison_truncated": comparison_truncated,
        "options": options.model_dump(mode="json"),
    }

    return TokenizationResult(
        sentences=sentences,
        tokens=tokens,
        chunks=chunks,
        stats=stats,
        warnings=warnings,
    )
