"""Stage 2: task-aware text cleaning.

Cleaning removes things that are **not language** (HTML, links, control bytes)
and applies task-specific policy to ambiguous signals (emoji, numbers,
punctuation, mentions).  It does not canonicalise language forms; that is the
normalization stage's job.

Two details matter and are enforced here:

1. A **sentence snapshot** is taken before punctuation is deleted.  Sentence
   segmentation outside this module uses that snapshot, otherwise ``سلام!`` and
   ``سلام`` become indistinguishable.
2. Every operation records what it changed, so the API response is an audit,
   not a black box.
"""
from __future__ import annotations

import html
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from html.parser import HTMLParser
from typing import Any, Callable

import regex

from backend.app.core.config import (
    CleaningOptions,
    EmojiPolicy,
    HashtagPolicy,
    NumberPolicy,
    PunctuationPolicy,
    ReplacementPolicy,
)
from backend.app.core.metrics import word_tokens


# ---------------------------------------------------------------------------
# Patterns
# ---------------------------------------------------------------------------
URL_RE = re.compile(r"(?i)\b(?:https?://|www\.)[^\s<>\"']+")
EMAIL_RE = re.compile(r"(?i)(?<![\w.+-])[\w.+-]+@[\w.-]+\.[a-z]{2,}(?!\w)")
MENTION_RE = re.compile(r"(?<!\w)@[\w\u200c]+")
HASHTAG_RE = re.compile(r"(?<!\w)#([\w\u200c]+)")
RETWEET_RE = re.compile(r"(?i)(?<!\w)RT\s+(?=@\w+)")

# Iranian mobile numbers: +98 / 0098 / 0 / bare 9xxxxxxxxx.
PHONE_RE = re.compile(r"(?<!\w)(?:(?:\+|00)98|0)?9\d{9}(?!\w)")
NATIONAL_ID_RE = re.compile(r"(?<!\w)\d{10}(?!\w)")

NUMBER_RE = re.compile(r"[0-9\u06F0-\u06F9\u0660-\u0669]+(?:[.,٫٬][0-9\u06F0-\u06F9\u0660-\u0669]+)*")

# Invisible formatting characters.  ZWNJ (U+200C) and ZWJ (U+200D) are kept:
# they are meaningful in Persian and in emoji sequences.
INVISIBLE_RE = re.compile(r"[\u200b\u200e\u200f\u202a-\u202e\u2060\u00ad\ufeff]")
CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

REPEATED_PUNCT_RE = re.compile(r"([!?؟,،؛;])\1+")
LATIN_ELONGATION_RE = re.compile(r"([A-Za-z])\1{2,}")
OTHER_ELONGATION_RE = re.compile(r"([^\W\d_A-Za-z])\1{2,}")

# Emoji: pictographs, flags, keycaps and ZWJ sequences.
EMOJI_RE = regex.compile(
    r"(?:[\U0001F1E6-\U0001F1FF]{2}"
    r"|[0-9#*]\uFE0F?\u20E3"
    r"|\p{Extended_Pictographic}(?:\uFE0F|\uFE0E)?"
    r"(?:\u200D\p{Extended_Pictographic}(?:\uFE0F|\uFE0E)?)*)"
)

QUOTE_MAP = str.maketrans(
    {
        "«": '"',
        "»": '"',
        "“": '"',
        "”": '"',
        "„": '"',
        "‘": "'",
        "’": "'",
        "…": "...",
        "–": "-",
        "—": "-",
        "\u00a0": " ",
    }
)

DIGIT_SHADOW = str.maketrans(
    "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
    "01234567890123456789",
)

ARABIC_VARIANTS_RE = re.compile(r"[\u064A\u0649\u0643]")


@dataclass
class CleaningResult:
    text: str
    sentence_text: str
    stats: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# HTML
# ---------------------------------------------------------------------------
class _HTMLTextExtractor(HTMLParser):
    """Drop script/style/noscript content, keep visible text, keep entities."""

    HIDDEN_TAGS = {"script", "style", "noscript"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.parts: list[str] = []
        self.hidden = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self.HIDDEN_TAGS:
            self.hidden += 1
        self.parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag in self.HIDDEN_TAGS and self.hidden:
            self.hidden -= 1
        self.parts.append(" ")

    def handle_data(self, data: str) -> None:
        if not self.hidden:
            self.parts.append(data)

    def handle_entityref(self, name: str) -> None:
        if not self.hidden:
            self.parts.append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        if not self.hidden:
            self.parts.append(f"&#{name};")


def _strip_html(text: str) -> str:
    parser = _HTMLTextExtractor()
    try:
        parser.feed(text)
        parser.close()
        return "".join(parser.parts)
    except Exception:  # malformed markup: fall back to a tag regex
        return re.sub(r"<[^>]+>", " ", text)


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def _emoji_label(match: regex.Match[str]) -> str:
    names: list[str] = []
    for char in match.group():
        if char in {"\u200d", "\ufe0e", "\ufe0f"}:
            continue
        if unicodedata.category(char).startswith("M"):
            continue
        name = unicodedata.name(char, "")
        if name:
            names.append("_".join(name.lower().split()))
    return ":" + "_".join(names) + ":" if names else ""


EMOJI_SENTINEL = "\ue000"


def _remove_emoji(text: str) -> str:
    """Replace interior emoji with one space and delete edge emoji.

    An emoji between two words keeps a space so ``سلام😀خوبی`` still splits
    into two tokens.  An emoji at the start or end of the text (or of a line)
    is deleted outright, so no leading or trailing space is left behind.
    """
    marked = EMOJI_RE.sub(EMOJI_SENTINEL, text)
    run_re = re.compile(rf"[ \t]*{EMOJI_SENTINEL}+[ \t]*")

    def repl(match: re.Match[str]) -> str:
        before = marked[match.start() - 1] if match.start() > 0 else ""
        after = marked[match.end()] if match.end() < len(marked) else ""
        if before and after and not before.isspace() and not after.isspace():
            return " "
        return ""

    return run_re.sub(repl, marked)


def _strip_punctuation(text: str) -> str:
    return "".join(" " if unicodedata.category(c).startswith("P") else c for c in text)


def _collapse_whitespace(text: str) -> str:
    """Normalise spaces but preserve paragraph breaks (needed by sentence split)."""
    text = re.sub(r"[^\S\n]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _join_single_line_breaks(text: str) -> str:
    """Conservative PDF-style line joining: keep blank-line paragraphs."""
    return re.sub(r"(?<!\n)\n(?!\n)", " ", text)


def _replace_url(match: re.Match[str], options: CleaningOptions) -> str:
    value = match.group()
    trailing = value[len(value.rstrip(".,!?؟…")) :]
    if options.urls is ReplacementPolicy.keep:
        return value
    if options.urls is ReplacementPolicy.placeholder:
        return options.url_placeholder + trailing
    return " " + trailing


def _mask_pii(text: str) -> tuple[str, dict[str, int]]:
    """Mask emails, Iranian mobiles and 10-digit national IDs.

    Uses an ASCII-digit shadow for matching so Persian/Arabic digits are caught
    while the original characters are preserved.
    """
    counts: Counter[str] = Counter()

    def email_repl(match: re.Match[str]) -> str:
        counts["emails"] += 1
        return "<EMAIL>"

    text = EMAIL_RE.sub(email_repl, text)

    shadow = text.translate(DIGIT_SHADOW)
    spans: list[tuple[int, int, str]] = []

    for match in PHONE_RE.finditer(shadow):
        spans.append((match.start(), match.end(), "<PHONE>"))
        counts["phones"] += 1

    for match in NATIONAL_ID_RE.finditer(shadow):
        if any(left <= match.start() < right or left < match.end() <= right for left, right, _ in spans):
            continue
        spans.append((match.start(), match.end(), "<NATIONAL_ID>"))
        counts["national_ids"] += 1

    for left, right, label in sorted(spans, reverse=True):
        text = text[:left] + label + text[right:]

    return text, dict(counts)


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------
def clean_text(source: str, options: CleaningOptions | None = None) -> CleaningResult:
    if not isinstance(source, str):
        raise TypeError("text must be a string")

    options = options or CleaningOptions()
    text = source
    steps: dict[str, dict[str, Any]] = {}
    counts: Counter[str] = Counter()
    pii_audit: Counter[str] = Counter()
    warnings: list[str] = []

    def apply(name: str, operation: Callable[[str], str]) -> None:
        nonlocal text
        before = text
        text = operation(text)
        steps[name] = {
            "changed": text != before,
            "characters_before": len(before),
            "characters_after": len(text),
        }

    # Detection counts are useful even when a policy keeps the item.
    counts["urls"] = len(URL_RE.findall(text))
    counts["emails"] = len(EMAIL_RE.findall(text))
    counts["mentions"] = len(MENTION_RE.findall(text))
    counts["hashtags"] = len(HASHTAG_RE.findall(text))
    counts["emoji"] = len(EMOJI_RE.findall(text))
    counts["numbers"] = len(NUMBER_RE.findall(text))
    counts["invisible"] = len(INVISIBLE_RE.findall(text))

    # 1. HTML and entities.  Strip real tags before unescaping so an escaped
    #    example such as &lt;b&gt; survives as literal text.
    if options.html:
        apply("html_tags", _strip_html)
    if options.unescape_html:
        apply("html_entities", html.unescape)

    # 2. Invisible and control characters (ZWNJ/ZWJ deliberately preserved).
    if options.invisible:
        apply("invisible", lambda t: INVISIBLE_RE.sub("", t))
    if options.control_chars:
        apply("control_chars", lambda t: CONTROL_RE.sub("", t))

    # 3. PII before URLs/mentions: an email contains "@", a phone looks like a
    #    national ID, and both must be handled before generic patterns fire.
    if options.pii:
        def pii_step(t: str) -> str:
            masked, pii_counts = _mask_pii(t)
            pii_audit.update(pii_counts)
            return masked

        apply("pii", pii_step)

    # 4. Links, retweets, mentions, hashtags.
    if options.urls is not ReplacementPolicy.keep:
        apply("urls", lambda t: URL_RE.sub(lambda m: _replace_url(m, options), t))
    if options.retweets:
        apply("retweets", lambda t: RETWEET_RE.sub("", t))
    if options.mentions is not ReplacementPolicy.keep:
        if options.mentions is ReplacementPolicy.placeholder:
            apply("mentions", lambda t: MENTION_RE.sub(options.mention_placeholder, t))
        else:
            apply("mentions", lambda t: MENTION_RE.sub(" ", t))
    if options.hashtags is HashtagPolicy.strip_hash:
        apply("hashtags", lambda t: HASHTAG_RE.sub(r"\1", t))
    elif options.hashtags is HashtagPolicy.remove:
        apply("hashtags", lambda t: HASHTAG_RE.sub(" ", t))
    if options.emails is not ReplacementPolicy.keep and not options.pii:
        if options.emails is ReplacementPolicy.placeholder:
            apply("emails", lambda t: EMAIL_RE.sub(options.email_placeholder, t))
        else:
            apply("emails", lambda t: EMAIL_RE.sub(" ", t))

    # 5. Emoji: keep, remove, or turn into a readable label.
    if options.emoji is EmojiPolicy.remove:
        apply("emoji", _remove_emoji)
    elif options.emoji is EmojiPolicy.label:
        apply("emoji", lambda t: EMOJI_RE.sub(_emoji_label, t))

    # 6. Repeated punctuation and repeated letters (task-dependent).
    if options.repeated_punctuation:
        def collapse_punctuation(t: str) -> str:
            t = re.sub(r"\.{4,}", "...", t)
            return REPEATED_PUNCT_RE.sub(r"\1", t)

        apply("repeated_punctuation", collapse_punctuation)
    if options.elongation:
        def reduce_elongation(t: str) -> str:
            t = LATIN_ELONGATION_RE.sub(r"\1", t)      # helloooo -> hello, coffee stays
            return OTHER_ELONGATION_RE.sub(r"\1", t)  # سلاااام -> سلام

        apply("elongation", reduce_elongation)

    # 7. Numbers after URLs/emails/PII, so placeholders do not eat link digits.
    if options.numbers is not NumberPolicy.keep:
        if options.numbers is NumberPolicy.placeholder:
            apply("numbers", lambda t: NUMBER_RE.sub(options.number_placeholder, t))
        else:
            apply("numbers", lambda t: NUMBER_RE.sub(" ", t))

    # 8. Sentence snapshot before punctuation can be deleted.
    if options.join_broken_lines:
        apply("join_broken_lines", _join_single_line_breaks)

    # The snapshot is always taken here, before the punctuation policy runs.
    sentence_text = _collapse_whitespace(text) if options.collapse_whitespace else text.strip()

    # 9. Punctuation policy.
    if options.punctuation is PunctuationPolicy.normalize:
        apply("punctuation", lambda t: t.translate(QUOTE_MAP))
    elif options.punctuation is PunctuationPolicy.remove:
        apply("punctuation", _strip_punctuation)

    # 10. Whitespace.
    if options.collapse_whitespace:
        apply("whitespace", _collapse_whitespace)

    # 11. Warnings that help the user interpret the result.
    if options.emoji is EmojiPolicy.remove and counts["emoji"]:
        warnings.append("Emoji were removed; sentiment and tone cues may be lost.")
    if options.elongation and steps.get("elongation", {}).get("changed"):
        warnings.append("Repeated letters were reduced; emphasis such as «سلاااام» is normalised.")
    if options.punctuation is PunctuationPolicy.remove:
        warnings.append("Punctuation was removed after the sentence snapshot; segmentation still uses the snapshot.")
    if options.numbers is NumberPolicy.remove and counts["numbers"]:
        warnings.append("Numbers were removed; amounts, dates and IDs are no longer available.")
    if options.pii and pii_audit:
        warnings.append("PII masking is pattern-based; review the output before publishing.")
    if ARABIC_VARIANTS_RE.search(source):
        warnings.append("Arabic letter variants (ي/ك) detected; normalization can unify them.")
    if source.strip() and not text.strip():
        warnings.append("Cleaning removed the entire text; check the selected policies.")
    if "<" in source and ">" in source and not options.html:
        warnings.append("HTML-like markup was found but HTML cleaning is disabled.")

    stats: dict[str, Any] = {
        "characters_before": len(source),
        "characters_after": len(text),
        "utf8_bytes_before": len(source.encode("utf-8")),
        "utf8_bytes_after": len(text.encode("utf-8")),
        "words_before": len(word_tokens(source)),
        "words_after": len(word_tokens(text)),
        "vocabulary_before": len(set(word_tokens(source))),
        "vocabulary_after": len(set(word_tokens(text))),
        "counts": {**dict(counts), "pii": dict(pii_audit)},
        "steps": steps,
        "options": options.model_dump(mode="json"),
    }

    return CleaningResult(text=text, sentence_text=sentence_text, stats=stats, warnings=warnings)
