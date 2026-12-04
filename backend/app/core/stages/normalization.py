"""Stage 3: four-level text normalization.

The course splits normalization into four levels:

1. **Character** - Unicode form, Arabic/Persian letter mapping, digits,
   diacritics, tatweel, repeated letters.
2. **Spacing** - ZWNJ repair, punctuation style and punctuation spacing.
3. **Word** - colloquial -> formal mapping, a user lexical map, protected terms.
4. **Format** - English casefolding and contraction expansion.

Design notes
------------
* ``NFKC`` does **not** map Arabic ``ي``/``ك`` to Persian ``ی``/``ک``.  That is a
  separate, explicit step, exactly as the normalization slides say.
* ZWNJ is never removed here.  ``zwnj="rules"`` repairs broken forms with a
  documented exception list; ``zwnj="hazm"`` delegates to Hazm's normalizer.
* Protected terms are masked before every rule and restored afterwards, so
  ``Python`` survives casefolding and ``FastAPI`` survives a lexical map.
* Every rule records how many substitutions it made and a few examples, which
  makes the result auditable in the UI.
* Idempotence is checked on the actual output: normalizing twice must produce
  the same text.  A custom ``lexical_map`` with a cycle would fail this check,
  and the response says so instead of hiding it.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Callable

from backend.app.core.config import (
    DigitStyle,
    NormalizationOptions,
    PunctuationStyle,
    UnicodeForm,
    ZWNJMode,
)
from backend.app.core.metrics import word_tokens
from backend.app.core.placeholders import PLACEHOLDER_RE
from backend.app.resources.lexicons import (
    COLLOQUIAL_FA_LOOKUP,
    CONTRACTIONS_EN,
    HA_ZWNJ_EXCEPTIONS,
    MI_ZWNJ_EXCEPTIONS,
    MI_ZWNJ_PREFIX_EXCEPTIONS,
    ZWNJ,
)

Level = int

LEVEL_LABELS: dict[int, str] = {
    1: "Character",
    2: "Spacing / ZWNJ",
    3: "Word",
    4: "Format",
}

# ---------------------------------------------------------------------------
# Patterns and tables
# ---------------------------------------------------------------------------
ARABIC_VARIANTS_RE = re.compile(r"[\u064A\u0649\u0643]")
ARABIC_TO_PERSIAN = {"\u064A": "\u06CC", "\u0649": "\u06CC", "\u0643": "\u06A9"}

DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670]")
TATWEEL_RE = re.compile("\u0640")
REPEATED_LETTERS_RE = re.compile(r"([^\W\d_])\1{2,}", re.UNICODE)
APOSTROPHE_RE = re.compile("[’‘`´]")

DIGIT_RE = re.compile(r"[0-9\u06F0-\u06F9\u0660-\u0669]")
TO_ASCII_DIGITS = str.maketrans(
    "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
    "01234567890123456789",
)
TO_PERSIAN_DIGITS = str.maketrans(
    "0123456789٠١٢٣٤٥٦٧٨٩",
    "۰۱۲۳۴۵۶۷۸۹۰۱۲۳۴۵۶۷۸۹",
)

# ZWNJ repair.  [آ-ی] covers the Arabic/Persian letter block used by Persian.
PREFIX_SPACE_RE = re.compile(r"(?<![\w\u200c])(ن?می)[ \t]+([آ-ی]{2,})(?![\w\u200c])")
PREFIX_JOINED_RE = re.compile(r"(?<![\w\u200c])(ن?می)([آ-ی]{2,})(?![\w\u200c])")
HA_SPACE_RE = re.compile(r"(?<![\w\u200c])([آ-ی]{2,})[ \t]+ها(?![\w\u200c])")
HA_JOINED_RE = re.compile(r"(?<![\w\u200c])([آ-ی]{2,})ها(?![\w\u200c])")

# Punctuation spacing (conservative: never inserts a space after a period or a
# digit-adjacent comma, so "3.14" and "1,000" stay intact).
SPACE_BEFORE_PUNCT_RE = re.compile(r"[ \t]+([,.!?؟؛:;»)\]}])")
SPACE_AFTER_COMMA_RE = re.compile(r"([,;؛،])(?=[^\s\d])")
SPACE_AFTER_OPEN_RE = re.compile(r"([«(\[{])[ \t]+")
SPACE_AROUND_ZWNJ_RE = re.compile(r"[ \t]*\u200c[ \t]*")

TO_PERSIAN_PUNCT = str.maketrans({",": "،", ";": "؛", "?": "؟"})
TO_LATIN_PUNCT = str.maketrans({"،": ",", "؛": ";", "؟": "?"})

COLLOQUIAL_RE = re.compile(
    r"(?<![\w\u200c])(?:"
    + "|".join(
        re.escape(key)
        for key in sorted(COLLOQUIAL_FA_LOOKUP, key=len, reverse=True)
    )
    + r")(?![\w\u200c])"
)

CONTRACTION_RE = re.compile(
    r"(?<![\w'])(?:"
    + "|".join(
        re.escape(key) for key in sorted(CONTRACTIONS_EN, key=len, reverse=True)
    )
    + r")(?![\w'])",
    re.IGNORECASE,
)

# Cleaning writes placeholders such as ``<NUM>`` and ``<NATIONAL_ID>``.  They
# are labels, not words, so casefolding must leave them untouched.  The shared
# pattern also accepts mixed case, so a token cannot lose protection after
# another stage normalises it.
PLACEHOLDER_TAG_RE = PLACEHOLDER_RE
WORD_RE = re.compile(r"[A-Za-z][A-Za-z']*")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
@dataclass
class NormalizationResult:
    text: str
    hits: dict[str, dict[str, Any]] = field(default_factory=dict)
    stats: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


def _collapse_whitespace(text: str) -> str:
    text = re.sub(r"[^\S\n]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _mask_terms(text: str, terms: list[str]) -> tuple[str, dict[str, str], int]:
    """Hide protected terms behind private-use placeholders.

    Longer terms are masked first so ``FastAPI`` is not partially eaten by
    ``API``.  ASCII terms match case-insensitively, which protects ``python``
    as well as ``Python``; the canonical spelling is restored afterwards.
    """
    mapping: dict[str, str] = {}
    occurrences = 0
    for index, term in enumerate(sorted(set(terms), key=len, reverse=True)):
        if not term:
            continue
        flags = re.IGNORECASE if term.isascii() else 0
        pattern = re.compile(
            rf"(?<![\w\u200c]){re.escape(term)}(?![\w\u200c])",
            flags,
        )
        placeholder = f"\uE000{index}\uE001"
        text, count = pattern.subn(placeholder, text)
        if count:
            mapping[placeholder] = term
            occurrences += count
    return text, mapping, occurrences


def _is_mi_exception(joined: str) -> bool:
    if joined in MI_ZWNJ_EXCEPTIONS:
        return True
    return any(joined.startswith(prefix) for prefix in MI_ZWNJ_PREFIX_EXCEPTIONS)


def _prefix_repl(match: re.Match[str]) -> str:
    joined = match.group(1) + match.group(2)
    if _is_mi_exception(joined):
        return match.group(0)
    return match.group(1) + ZWNJ + match.group(2)


def _ha_repl(match: re.Match[str]) -> str:
    if match.group(1) + "ها" in HA_ZWNJ_EXCEPTIONS:
        return match.group(0)
    return match.group(1) + ZWNJ + "ها"


def _casefold_preserving_tags(text: str) -> str:
    """Casefold prose while keeping ``<PLACEHOLDER>`` labels intact."""
    parts = PLACEHOLDER_TAG_RE.split(text)
    return "".join(
        part if PLACEHOLDER_TAG_RE.fullmatch(part) else part.casefold()
        for part in parts
    )


def _map_pattern(keys: list[str]) -> re.Pattern[str]:
    return re.compile(
        r"(?<![\w\u200c])(?:"
        + "|".join(re.escape(key) for key in sorted(keys, key=len, reverse=True))
        + r")(?![\w\u200c])"
    )


_HAZM_NORMALIZER: Any = None


def _hazm_normalize(text: str) -> str:
    """Hazm's normalizer restricted to ZWNJ/spacing behaviour.

    All the other Hazm flags are disabled so that our own character-level
    toggles remain authoritative.  Hazm does a good job on broken ``می`` and
    plural spacing; it does not split an already joined ``کتابها``.
    """
    global _HAZM_NORMALIZER
    if _HAZM_NORMALIZER is None:
        from hazm import Normalizer

        _HAZM_NORMALIZER = Normalizer(
            correct_spacing=True,
            remove_diacritics=False,
            remove_specials_chars=False,
            decrease_repeated_chars=False,
            persian_style=False,
            persian_numbers=False,
            unicodes_replacement=False,
            seperate_mi=True,
        )
    return _HAZM_NORMALIZER.normalize(text)


# ---------------------------------------------------------------------------
# Core
# ---------------------------------------------------------------------------
def _apply(
    source: str,
    options: NormalizationOptions,
    collect: bool,
) -> tuple[str, dict[str, dict[str, Any]], list[str]]:
    text = source
    hits: dict[str, dict[str, Any]] = {}
    warnings: list[str] = []

    def note(
        rule_id: str,
        level: Level,
        count: int,
        examples: list[dict[str, str]] | None = None,
    ) -> None:
        if collect and count:
            hits[rule_id] = {
                "level": level,
                "label": LEVEL_LABELS[level],
                "count": count,
                "examples": examples or [],
            }

    def sub(
        rule_id: str,
        level: Level,
        pattern: re.Pattern[str],
        repl: str | Callable[[re.Match[str]], str],
        limit: int = 3,
    ) -> None:
        nonlocal text
        count = 0
        examples: list[dict[str, str]] = []

        def wrapped(match: re.Match[str]) -> str:
            nonlocal count
            out = repl(match) if callable(repl) else match.expand(repl)
            if out != match.group(0):
                count += 1
                if len(examples) < limit:
                    examples.append({"before": match.group(0), "after": out})
            return out

        text = pattern.sub(wrapped, text)
        note(rule_id, level, count, examples)

    # ------------------------------------------------------------------
    # Protected terms are hidden before any rule runs.
    # ------------------------------------------------------------------
    protected_map: dict[str, str] = {}
    if options.protected_words:
        text, protected_map, protected_occurrences = _mask_terms(
            text, options.protected_words
        )
        note(
            "protected_terms",
            3,
            protected_occurrences,
            [{"before": term, "after": term} for term in list(protected_map.values())[:3]],
        )

    # ------------------------------------------------------------------
    # Level 1: characters
    # ------------------------------------------------------------------
    before = text
    text = unicodedata.normalize(options.unicode_form.value, text)
    if text != before:
        note(
            "unicode",
            1,
            1,
            [{"before": before[:24], "after": text[:24]}],
        )

    sub("apostrophes", 1, APOSTROPHE_RE, "'")

    if options.arabic_to_persian:
        sub(
            "arabic_to_persian",
            1,
            ARABIC_VARIANTS_RE,
            lambda m: ARABIC_TO_PERSIAN[m.group(0)],
        )

    if options.map_teh_marbuta:
        sub("teh_marbuta", 1, re.compile("\u0629"), "\u0647")

    if options.map_alef_variants:
        sub("alef_variants", 1, re.compile("[\u0623\u0625\u0622]"), "\u0627")

    if options.map_waw:
        sub("waw", 1, re.compile("\u0624"), "\u0648")

    if options.digits is DigitStyle.ascii:
        sub("digits_ascii", 1, DIGIT_RE, lambda m: m.group(0).translate(TO_ASCII_DIGITS))
    elif options.digits is DigitStyle.persian:
        sub("digits_persian", 1, DIGIT_RE, lambda m: m.group(0).translate(TO_PERSIAN_DIGITS))

    if options.remove_diacritics:
        sub("diacritics", 1, DIACRITICS_RE, "")

    if options.remove_tatweel:
        sub("tatweel", 1, TATWEEL_RE, "")

    if options.repeated_chars:
        sub("repeated_chars", 1, REPEATED_LETTERS_RE, r"\1")

    # ------------------------------------------------------------------
    # Level 2: spacing and ZWNJ
    # ------------------------------------------------------------------
    if options.zwnj is ZWNJMode.rules:
        sub("zwnj_space_prefix", 2, PREFIX_SPACE_RE, _prefix_repl)
        sub("zwnj_space_suffix", 2, HA_SPACE_RE, _ha_repl)
        sub("zwnj_prefix", 2, PREFIX_JOINED_RE, _prefix_repl)
        sub("zwnj_suffix", 2, HA_JOINED_RE, _ha_repl)
    elif options.zwnj is ZWNJMode.hazm:
        try:
            before = text
            text = _hazm_normalize(text)
            if text != before:
                note(
                    "zwnj_hazm",
                    2,
                    1,
                    [{"before": before[:24], "after": text[:24]}],
                )
        except Exception as exc:  # noqa: BLE001 - optional dependency at runtime
            warnings.append(
                f"Hazm normalizer unavailable ({exc}); built-in ZWNJ rules were used instead."
            )
            sub("zwnj_space_prefix", 2, PREFIX_SPACE_RE, _prefix_repl)
            sub("zwnj_space_suffix", 2, HA_SPACE_RE, _ha_repl)
            sub("zwnj_prefix", 2, PREFIX_JOINED_RE, _prefix_repl)
            sub("zwnj_suffix", 2, HA_JOINED_RE, _ha_repl)

    if options.punctuation_style is PunctuationStyle.persian:
        before = text
        text = text.translate(TO_PERSIAN_PUNCT)
        changed = [
            {"before": a, "after": b}
            for a, b in zip(before, text)
            if a != b
        ]
        note("punctuation_persian", 2, len(changed), changed[:3])
    elif options.punctuation_style is PunctuationStyle.latin:
        before = text
        text = text.translate(TO_LATIN_PUNCT)
        changed = [
            {"before": a, "after": b}
            for a, b in zip(before, text)
            if a != b
        ]
        note("punctuation_latin", 2, len(changed), changed[:3])

    # ------------------------------------------------------------------
    # Level 3: words
    # ------------------------------------------------------------------
    if options.colloquial:
        sub(
            "colloquial",
            3,
            COLLOQUIAL_RE,
            lambda m: COLLOQUIAL_FA_LOOKUP[m.group(0)],
        )

    if options.lexical_map:
        pattern = _map_pattern(list(options.lexical_map))
        sub(
            "lexical_map",
            3,
            pattern,
            lambda m: options.lexical_map[m.group(0)],
        )

    # ------------------------------------------------------------------
    # Level 4: format
    # ------------------------------------------------------------------
    if options.casefold_en:
        before = text
        lowered = _casefold_preserving_tags(text)
        if lowered != before:
            # Count only prose words; ``<NUM>`` is a label and must not appear
            # in the audit as a lowercased word.
            words_source = PLACEHOLDER_TAG_RE.sub(" ", before)
            changed_words = [
                word
                for word in WORD_RE.findall(words_source)
                if word != word.casefold()
            ]
            note(
                "casefold",
                4,
                max(len(changed_words), 1),
                [
                    {"before": word, "after": word.casefold()}
                    for word in changed_words[:3]
                ],
            )
            text = lowered

    if options.expand_contractions_en:
        sub(
            "contractions",
            4,
            CONTRACTION_RE,
            lambda m: CONTRACTIONS_EN[m.group(0).casefold()],
        )

    # ------------------------------------------------------------------
    # Spacing cleanup (after all word-level changes)
    # ------------------------------------------------------------------
    if options.fix_spacing:
        sub("spacing_before_punct", 2, SPACE_BEFORE_PUNCT_RE, r"\1")
        sub("spacing_after_comma", 2, SPACE_AFTER_COMMA_RE, r"\1 ")
        sub("spacing_brackets", 2, SPACE_AFTER_OPEN_RE, r"\1")
        sub("spacing_zwnj", 2, SPACE_AROUND_ZWNJ_RE, ZWNJ)

    # Restore protected terms before whitespace collapsing.
    for placeholder, term in protected_map.items():
        text = text.replace(placeholder, term)

    if options.collapse_whitespace:
        before = text
        text = _collapse_whitespace(text)
        if text != before:
            note("whitespace", 2, 1)

    return text, hits, warnings


def normalize_text(
    source: str,
    options: NormalizationOptions | None = None,
) -> NormalizationResult:
    if not isinstance(source, str):
        raise TypeError("text must be a string")

    options = options or NormalizationOptions()
    text, hits, warnings = _apply(source, options, collect=True)

    # Idempotence audit: normalize the normalized text with the same options.
    second, _, _ = _apply(text, options, collect=False)
    idempotent = second == text
    if not idempotent:
        warnings.append(
            "Normalization is not idempotent for this configuration; "
            "a custom lexical_map probably contains a cycle."
        )

    if "diacritics" in hits:
        warnings.append(
            "Diacritics were removed; reading can change in poetry, Quranic text and quotes."
        )
    if "alef_variants" in hits:
        warnings.append(
            "Alef variants were unified; meaning can change in religious or quoted text."
        )
    if any(rule.startswith("zwnj_") for rule in hits):
        warnings.append(
            "ZWNJ was repaired by rules; common exceptions are protected, but names that look like می+verb can be affected."
        )
    if "colloquial" in hits:
        warnings.append(
            "The colloquial map is small and covers common Tehrani forms only; it is not a dialect model."
        )
    if "protected_terms" in hits:
        warnings.append(
            f"{hits['protected_terms']['count']} protected term occurrence(s) were kept unchanged."
        )
    if options.arabic_to_persian is False and ARABIC_VARIANTS_RE.search(source):
        warnings.append(
            "Arabic letter variants (ي/ى/ك) are present but arabic_to_persian is disabled."
        )

    words_before = word_tokens(source)
    words_after = word_tokens(text)
    vocabulary_before = len(set(words_before))
    vocabulary_after = len(set(words_after))

    levels: dict[str, list[str]] = {}
    for rule_id, payload in hits.items():
        levels.setdefault(str(payload["level"]), []).append(rule_id)

    stats: dict[str, Any] = {
        "characters_before": len(source),
        "characters_after": len(text),
        "utf8_bytes_before": len(source.encode("utf-8")),
        "utf8_bytes_after": len(text.encode("utf-8")),
        "words_before": len(words_before),
        "words_after": len(words_after),
        "vocabulary_before": vocabulary_before,
        "vocabulary_after": vocabulary_after,
        "vocabulary_delta": vocabulary_after - vocabulary_before,
        "vocabulary_reduction": (
            round((vocabulary_before - vocabulary_after) / vocabulary_before, 4)
            if vocabulary_before
            else 0.0
        ),
        "zwnj_before": source.count(ZWNJ),
        "zwnj_after": text.count(ZWNJ),
        "idempotent": idempotent,
        "rules": hits,
        "levels": levels,
        "options": options.model_dump(mode="json"),
    }

    return NormalizationResult(
        text=text,
        hits=hits,
        stats=stats,
        warnings=warnings,
    )
