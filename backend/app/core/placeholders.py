"""Helpers for cleaning placeholders such as ``<NUM>`` and ``<URL>``.

The cleaning stage inserts these labels after it removes a span.  They are
metadata, not prose: later stages must not casefold, stem or lemmatize them, or
``<NUM>`` silently becomes ``<num>`` and stops matching the text the user sees.
"""
from __future__ import annotations

import re

# Uppercase labels are the ones cleaning produces.  Accept mixed case too so a
# caller cannot lose protection by normalising the token first.
PLACEHOLDER_RE = re.compile(r"(<[A-Za-z][A-Za-z0-9_]*>)")


def is_placeholder(token: str) -> bool:
    """Return ``True`` when the whole token is a cleaning placeholder."""
    return bool(PLACEHOLDER_RE.fullmatch(token.strip()))


def casefold_preserving_placeholders(text: str) -> str:
    """Casefold prose but leave every ``<PLACEHOLDER>`` label byte-for-byte."""
    parts = PLACEHOLDER_RE.split(text)
    return "".join(
        part if PLACEHOLDER_RE.fullmatch(part) else part.casefold() for part in parts
    )
