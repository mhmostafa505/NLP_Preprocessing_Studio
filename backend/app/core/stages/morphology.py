"""Stage 6: stemming and lemmatization.

The course draws a clear line between two operations:

* **Stemming** chops affixes with rules.  It is fast but may output strings that
  are not words (English ``studies -> studi``, Persian ``بیمارستان -> بیمارس``).
* **Lemmatization** returns a dictionary form and needs a lexicon and/or a part
  of speech (English ``went -> go``, Persian ``کتاب‌ها -> کتاب``).

Both are offered for both languages:

* English stems with NLTK's Porter, Snowball or Lancaster stemmer, and
  lemmatizes with WordNet using one configured POS tag.
* Persian uses Hazm's dictionary-based ``Lemmatizer`` and its suffix-stripping
  ``Stemmer``.  A small rule-based backend is included for comparison; it is
  deliberately naive and says so.

The stage never removes tokens, so ``len(tokens)`` is stable.  Protected terms
(product names, acronyms, numbers) are copied through unchanged because turning
``Python`` into ``python`` is harmless but turning ``BERT`` into ``bert`` or
``GPT-4`` into ``gpt-4`` breaks downstream matching.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

from backend.app.core.config import (
    EnglishPos,
    EnglishStemmer,
    MorphologyMethod,
    MorphologyOptions,
)
from backend.app.core.language import detect_language
from backend.app.core.placeholders import is_placeholder

ZWNJ = "\u200c"

PERSIAN_LETTER_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]")
LATIN_LETTER_RE = re.compile(r"[A-Za-z\u00C0-\u024F]")
ACRONYM_RE = re.compile(r"^[A-Z][A-Z0-9]{1,}$")

POS_MAP: dict[EnglishPos, str] = {
    EnglishPos.noun: "n",
    EnglishPos.verb: "v",
    EnglishPos.adjective: "a",
    EnglishPos.adverb: "r",
}

# Longest suffix first.  ``ان`` is included because it marks many animate
# plurals (دانشجویان), but Persian nouns also end in that sequence by chance,
# hence the exception list below.
PERSIAN_SUFFIXES: tuple[str, ...] = ("هایی", "های", "ها", "ترین", "تر", "یان", "ان")

PERSIAN_RULE_EXCEPTIONS: frozenset[str] = frozenset(
    {
        # words that merely end with a suffix-looking sequence
        "بیمارستان", "داستان", "آسمان", "باران", "مهمان", "پایان", "انسان",
        "حیوان", "خیابان", "قهرمان", "باغبان", "زندان", "درمان", "ساختمان",
        "امتحان", "بیشتر", "بهتر", "دختر", "دکتر", "بستر", "تنها",
        # common nouns ending in ان that are not plurals
        "زبان", "جهان", "نشان", "امکان",
    }
)


# ---------------------------------------------------------------------------
# Result
# ---------------------------------------------------------------------------
@dataclass
class MorphologyResult:
    tokens: list[str]
    stats: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    audit: list[dict[str, Any]] = field(default_factory=list)


# ---------------------------------------------------------------------------
# English backends
# ---------------------------------------------------------------------------
@lru_cache(maxsize=1)
def _english_stemmers() -> dict[str, Any]:
    from nltk.stem import LancasterStemmer, PorterStemmer, SnowballStemmer

    return {
        EnglishStemmer.porter.value: PorterStemmer(),
        EnglishStemmer.snowball.value: SnowballStemmer("english"),
        EnglishStemmer.lancaster.value: LancasterStemmer(),
    }


@lru_cache(maxsize=1)
def _wordnet() -> Any:
    from nltk.stem.wordnet import WordNetLemmatizer

    return WordNetLemmatizer()


@lru_cache(maxsize=8192)
def _english_stem_cached(token: str, name: str) -> str:
    return _english_stemmers()[name].stem(token)


@lru_cache(maxsize=8192)
def _wordnet_lemma_cached(token: str, pos: str) -> str:
    return _wordnet().lemmatize(token, pos=pos)


def _english_lemma(token: str, pos: EnglishPos) -> str:
    return _wordnet_lemma_cached(token.casefold(), POS_MAP[pos])


# ---------------------------------------------------------------------------
# Persian backends
# ---------------------------------------------------------------------------
@lru_cache(maxsize=1)
def _hazm_lemmatizer() -> Any:
    from hazm import Lemmatizer

    return Lemmatizer()


@lru_cache(maxsize=1)
def _hazm_stemmer() -> Any:
    from hazm import Stemmer

    return Stemmer()


@lru_cache(maxsize=8192)
def _hazm_lemma_cached(token: str) -> tuple[str, str]:
    """Return ``(lemma, raw)``.

    Hazm annotates verb lemmas with their root (``رفت#رو``).  The pipeline keeps
    the lemma and exposes the raw value only in the comparison table.
    """
    raw = _hazm_lemmatizer().lemmatize(token)
    lemma = raw.split("#", 1)[0].strip()
    return (lemma or token), raw


@lru_cache(maxsize=8192)
def _hazm_stem_cached(token: str) -> str:
    return _hazm_stemmer().stem(token)


def rules_stem(token: str) -> str:
    """A deliberately simple Persian suffix stripper.

    This is a teaching baseline, not a production stemmer.  It only removes
    plural and comparative suffixes, requires a stem of at least three letters,
    and keeps a short exception list for words such as ``بیمارستان`` that end
    in the same letters by coincidence.
    """
    if token in PERSIAN_RULE_EXCEPTIONS:
        return token
    for suffix in PERSIAN_SUFFIXES:
        if not token.endswith(suffix):
            continue
        stem = token[: -len(suffix)].rstrip(ZWNJ)
        if len(stem) >= 3 and stem not in PERSIAN_RULE_EXCEPTIONS:
            return stem
    return token


# ---------------------------------------------------------------------------
# Routing helpers
# ---------------------------------------------------------------------------
def script_of(token: str) -> str:
    """Classify a token as ``fa``, ``en`` or ``other`` by its letters."""
    if PERSIAN_LETTER_RE.search(token):
        return "fa"
    if LATIN_LETTER_RE.search(token):
        return "en"
    return "other"


def is_protected(token: str, protected_terms: frozenset[str]) -> str | None:
    """Return a protection reason, or ``None`` when the token may be changed."""
    if is_placeholder(token):
        return "placeholder"
    if token.casefold() in protected_terms:
        return "protected_term"
    if any(character.isdigit() for character in token):
        return "numeric"
    if ACRONYM_RE.match(token):
        return "acronym"
    if not PERSIAN_LETTER_RE.search(token) and not LATIN_LETTER_RE.search(token):
        return "no_letters"
    return None


# ---------------------------------------------------------------------------
# Comparison tables (for the UI)
# ---------------------------------------------------------------------------
def _persian_comparison(
    tokens: list[str],
    *,
    protect: frozenset[str],
    hazm_ready: bool,
    limit: int,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for token in tokens:
        if len(rows) >= limit:
            break
        if script_of(token) != "fa" or is_protected(token, protect):
            continue
        key = token.casefold()
        if key in seen:
            continue
        seen.add(key)

        lemma = token
        root = ""
        stem = token
        if hazm_ready:
            try:
                lemma, raw = _hazm_lemma_cached(token)
                root = raw.split("#", 1)[1] if "#" in raw else ""
            except Exception:  # noqa: BLE001 - comparison must never break the stage
                pass
            try:
                stem = _hazm_stem_cached(token)
            except Exception:  # noqa: BLE001
                pass

        rows.append(
            {
                "token": token,
                "hazm_lemma": lemma,
                "hazm_root": root,
                "hazm_stem": stem,
                "rules": rules_stem(token),
            }
        )
    return rows


def _english_comparison(
    tokens: list[str],
    *,
    protect: frozenset[str],
    pos: EnglishPos,
    limit: int,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for token in tokens:
        if len(rows) >= limit:
            break
        if script_of(token) != "en" or is_protected(token, protect):
            continue
        key = token.casefold()
        if key in seen:
            continue
        seen.add(key)

        row: dict[str, Any] = {"token": token}
        for name in (EnglishStemmer.porter, EnglishStemmer.snowball, EnglishStemmer.lancaster):
            try:
                row[name.value] = _english_stem_cached(token, name.value)
            except Exception:  # noqa: BLE001
                row[name.value] = token
        try:
            row["wordnet"] = _english_lemma(token, pos)
        except Exception:  # noqa: BLE001
            row["wordnet"] = token
        rows.append(row)
    return rows


def _pos_effect(
    tokens: list[str],
    *,
    protect: frozenset[str],
    limit: int,
) -> list[dict[str, Any]]:
    """Show tokens whose WordNet lemma changes with the assumed POS."""
    if not _wordnet_ready():
        return []

    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for token in tokens:
        if len(rows) >= limit:
            break
        if script_of(token) != "en" or is_protected(token, protect):
            continue
        key = token.casefold()
        if key in seen:
            continue
        seen.add(key)

        try:
            variants = {pos.value: _english_lemma(token, pos) for pos in EnglishPos}
        except Exception:  # noqa: BLE001
            continue
        if len(set(variants.values())) > 1:
            rows.append({"token": token, **variants})
    return rows


# ---------------------------------------------------------------------------
# Availability probes
# ---------------------------------------------------------------------------
@lru_cache(maxsize=1)
def _wordnet_ready() -> bool:
    try:
        _wordnet().lemmatize("test", pos="n")
        return True
    except Exception:  # noqa: BLE001 - missing corpus or NLTK data
        return False


@lru_cache(maxsize=1)
def _hazm_ready() -> bool:
    try:
        _hazm_lemma_cached("کتاب")
        _hazm_stem_cached("کتاب")
        return True
    except Exception:  # noqa: BLE001 - optional dependency at runtime
        return False


# ---------------------------------------------------------------------------
# Main stage
# ---------------------------------------------------------------------------
def apply_morphology(
    tokens: list[str],
    options: MorphologyOptions | None = None,
    language: str = "auto",
) -> MorphologyResult:
    if not isinstance(tokens, (list, tuple)):
        raise TypeError("tokens must be a list of strings")
    tokens = [str(token) for token in tokens]

    options = options or MorphologyOptions()
    detected = (
        detect_language(" ".join(tokens)).language if language == "auto" else language
    )
    if detected not in {"fa", "en", "mixed", "unknown"}:
        detected = "mixed"

    method = options.method
    protect = frozenset(
        term.casefold() for term in options.protect_terms if term.strip()
    )
    warnings: list[str] = []

    scripts = {
        script_of(token)
        for token in tokens
        if is_protected(token, protect) is None
    }
    has_fa = "fa" in scripts
    has_en = "en" in scripts

    # Probe optional backends only when the selected run can actually use them.
    hazm_ready = _hazm_ready() if has_fa and method is not MorphologyMethod.none else False
    wordnet_ready = (
        _wordnet_ready() if has_en and method is not MorphologyMethod.none else False
    )

    if method is not MorphologyMethod.none:
        if options.fa_backend == "hazm" and has_fa and not hazm_ready:
            warnings.append(
                "Hazm lemmatizer/stemmer is unavailable; the rule-based Persian backend is used instead."
            )
        if method is MorphologyMethod.lemma and has_en and not wordnet_ready:
            warnings.append(
                "WordNet is unavailable; English lemmatization falls back to the Snowball stemmer."
            )
        if method is MorphologyMethod.stem:
            warnings.append(
                "Stemming can output strings that are not real words (e.g. studies -> studi); "
                "use lemmatization when the result is shown to users."
            )
        if options.fa_backend == "rules" and has_fa:
            warnings.append(
                "The Persian rules backend is a naive suffix stripper used for teaching; "
                "review over-stemming before using its output."
            )
        if method is MorphologyMethod.lemma and options.fa_backend == "hazm" and has_fa:
            warnings.append(
                "Hazm's Persian lemmatizer is dictionary-based; unknown words may be returned unchanged."
            )
        if method is MorphologyMethod.lemma and has_en:
            warnings.append(
                "WordNet uses one fixed POS tag per run "
                f"({options.en_lemma_pos.value}); ambiguous words may lemmatize differently."
            )
        if detected == "mixed":
            warnings.append(
                "The text mixes scripts; each token was routed to the matching language backend."
            )

    kept: list[str] = []
    audit: list[dict[str, Any]] = []
    processed = {"fa": 0, "en": 0, "other": 0}
    changed_count = 0
    protected_count = 0

    for token in tokens:
        script = script_of(token)
        processed[script] += 1

        protection = is_protected(token, protect)
        if protection is not None:
            kept.append(token)
            protected_count += 1
            audit.append(
                {
                    "token": token,
                    "result": token,
                    "changed": False,
                    "reason": protection,
                }
            )
            continue

        result = token
        reason = method.value

        if method is not MorphologyMethod.none:
            if script == "fa":
                if options.fa_backend == "hazm" and hazm_ready:
                    try:
                        if method is MorphologyMethod.lemma:
                            result, _ = _hazm_lemma_cached(token)
                        else:
                            result = _hazm_stem_cached(token)
                    except Exception:  # noqa: BLE001 - keep the token on failure
                        result = token
                else:
                    result = rules_stem(token)
            elif script == "en":
                try:
                    if method is MorphologyMethod.lemma and wordnet_ready:
                        result = _english_lemma(token, options.en_lemma_pos)
                    else:
                        result = _english_stem_cached(
                            token,
                            options.en_stemmer.value
                            if method is MorphologyMethod.stem
                            else EnglishStemmer.snowball.value,
                        )
                except Exception:  # noqa: BLE001 - keep the token on failure
                    result = token

        if result != token:
            changed_count += 1
            audit.append(
                {
                    "token": token,
                    "result": result,
                    "changed": True,
                    "reason": reason,
                }
            )
        kept.append(result)

    if (
        method is not MorphologyMethod.none
        and changed_count == 0
        and tokens
        and protected_count < len(tokens)
    ):
        warnings.append(
            "No token changed; the input may already be in base form or the backend may be unavailable."
        )

    examples = [
        {"token": entry["token"], "result": entry["result"], "reason": entry["reason"]}
        for entry in audit
        if entry["changed"]
    ][:12]

    audit_truncated = len(audit) > 300
    if audit_truncated:
        audit = audit[:300]
        warnings.append("The audit was truncated to 300 entries.")

    stats: dict[str, Any] = {
        "method": method.value,
        "language": detected,
        "fa_backend": options.fa_backend,
        "en_stemmer": options.en_stemmer.value,
        "en_lemma_pos": options.en_lemma_pos.value,
        "tokens_before": len(tokens),
        "tokens_after": len(kept),
        "changed_count": changed_count,
        "changed_ratio": round(changed_count / len(tokens), 4) if tokens else 0.0,
        "unique_before": len(set(tokens)),
        "unique_after": len(set(kept)),
        "protected_count": protected_count,
        "processed": processed,
        "examples": examples,
        "audit_truncated": audit_truncated,
        "options": options.model_dump(mode="json"),
    }

    if method is not MorphologyMethod.none:
        persian_rows = _persian_comparison(
            tokens, protect=protect, hazm_ready=hazm_ready, limit=30
        )
        english_rows = _english_comparison(
            tokens, protect=protect, pos=options.en_lemma_pos, limit=30
        )
        if persian_rows:
            stats["persian_comparison"] = persian_rows
        if english_rows:
            stats["english_comparison"] = english_rows
            stats["comparison_pos"] = options.en_lemma_pos.value
        if wordnet_ready:
            pos_rows = _pos_effect(tokens, protect=protect, limit=15)
            if pos_rows:
                stats["pos_effect"] = pos_rows

    return MorphologyResult(
        tokens=kept,
        stats=stats,
        warnings=warnings,
        audit=audit,
    )
