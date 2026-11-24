"""Small, curated lexicons used by normalization.

Everything here is deliberately explicit and small.  These are classroom
resources, not a full Persian morphology database; the README and the docs say
so, and every rule is toggleable in the UI.

The ZWNJ exception lists are the important part: automatic ZWNJ insertion is
inherently ambiguous (``میروم`` is a verb, ``میرحسین`` is a name), so the rule
engine protects a documented set of common words and warns the user that names
can still be affected.
"""
from __future__ import annotations

ZWNJ = "\u200c"

# ---------------------------------------------------------------------------
# Persian colloquial -> formal (single-token replacements)
# ---------------------------------------------------------------------------
COLLOQUIAL_FA: dict[str, str] = {
    "میخوام": "می\u200cخواهم",
    "نمیخوام": "نمی\u200cخواهم",
    "میخوای": "می\u200cخواهی",
    "نمیخوای": "نمی\u200cخواهی",
    "میخواد": "می\u200cخواهد",
    "نمیخواد": "نمی\u200cخواهد",
    "میخوایم": "می\u200cخواهیم",
    "نمیخوایم": "نمی\u200cخواهیم",
    "میخواستم": "می\u200cخواستم",
    "میدونم": "می\u200cدانم",
    "نمیدونم": "نمی\u200cدانم",
    "میدونی": "می\u200cدانی",
    "نمیدونی": "نمی\u200cدانی",
    "میدونه": "می\u200cداند",
    "نمیدونه": "نمی\u200cداند",
    "میدونن": "می\u200cدانند",
    "میدونید": "می\u200cدانید",
    "میدونستم": "می\u200cدانستم",
    "نمیدونستم": "نمی\u200cدانستم",
    "میتونم": "می\u200cتوانم",
    "نمیتونم": "نمی\u200cتوانم",
    "میتونی": "می\u200cتوانی",
    "میتونه": "می\u200cتواند",
    "نمیتونه": "نمی\u200cتواند",
    "میشه": "می\u200cشود",
    "نمیشه": "نمی\u200cشود",
    "میشد": "می\u200cشد",
    "نمیشد": "نمی\u200cشد",
    "میگم": "می\u200cگویم",
    "میگی": "می\u200cگویی",
    "میگه": "می\u200cگوید",
    "میگن": "می\u200cگویند",
    "بریم": "برویم",
    "چیکار": "چه کار",
    "چطوری": "چطور هستی",
    "کجایی": "کجا هستی",
    "واسه": "برای",
    "اگه": "اگر",
    "چطوره": "چطور است",
    "چیه": "چیست",
    "کیه": "کیست",
    "خونه": "خانه",
}


def _mi_variant(word: str) -> str | None:
    """Return the ZWNJ spelling of a می/نمی word, or None if not applicable."""
    if ZWNJ in word:
        return None
    if word.startswith("نمی"):
        return "نمی" + ZWNJ + word[3:]
    if word.startswith("می"):
        return "می" + ZWNJ + word[2:]
    return None


# Both spellings are accepted on input: "میخوام" and "می‌خوام".
COLLOQUIAL_FA_LOOKUP: dict[str, str] = {}
for _word, _formal in COLLOQUIAL_FA.items():
    COLLOQUIAL_FA_LOOKUP[_word] = _formal
    _variant = _mi_variant(_word)
    if _variant:
        COLLOQUIAL_FA_LOOKUP.setdefault(_variant, _formal)

# ---------------------------------------------------------------------------
# ZWNJ exceptions
# ---------------------------------------------------------------------------
# Words that start with the letters "می" but are not می + verb.
MI_ZWNJ_EXCEPTIONS: frozenset[str] = frozenset(
    {
        "میز",
        "میزان",
        "میوه",
        "میان",
        "میانه",
        "میراث",
        "میل",
        "مینا",
        "میدان",
        "میگو",
        "میرزا",
        "میخانه",
        "میهن",
        "میلاد",
        "میترا",
        "میکاییل",
        "میکائیل",
        "میگرن",
        "میلان",
        "مینو",
        "میکا",
        "میخ",
        "میخک",
        "میشا",
        "میلا",
    }
)

# Prefixes that behave like می but are not the verb prefix.
MI_ZWNJ_PREFIX_EXCEPTIONS: tuple[str, ...] = (
    "میلی",      # میلیمتر، میلیگرم، میلیون، میلیارد
    "میکرو",     # میکروسکوپ، میکروفون
)

# Words that end in "ها" but are not plural forms.
HA_ZWNJ_EXCEPTIONS: frozenset[str] = frozenset(
    {
        "تنها",
        "رها",
        "بها",
        "ماها",
        "شماها",
        "گیاها",
    }
)

# ---------------------------------------------------------------------------
# English contractions
# ---------------------------------------------------------------------------
CONTRACTIONS_EN: dict[str, str] = {
    "ain't": "is not",
    "aren't": "are not",
    "can't": "cannot",
    "couldn't": "could not",
    "didn't": "did not",
    "doesn't": "does not",
    "don't": "do not",
    "hadn't": "had not",
    "hasn't": "has not",
    "haven't": "have not",
    "he'd": "he would",
    "he'll": "he will",
    "he's": "he is",
    "how's": "how is",
    "i'd": "i would",
    "i'll": "i will",
    "i'm": "i am",
    "i've": "i have",
    "isn't": "is not",
    "it's": "it is",
    "let's": "let us",
    "mustn't": "must not",
    "shan't": "shall not",
    "she'd": "she would",
    "she'll": "she will",
    "she's": "she is",
    "shouldn't": "should not",
    "that's": "that is",
    "there's": "there is",
    "they'd": "they would",
    "they'll": "they will",
    "they're": "they are",
    "they've": "they have",
    "wasn't": "was not",
    "we'd": "we would",
    "we'll": "we will",
    "we're": "we are",
    "we've": "we have",
    "weren't": "were not",
    "what's": "what is",
    "when's": "when is",
    "where's": "where is",
    "who's": "who is",
    "won't": "will not",
    "wouldn't": "would not",
    "you'd": "you would",
    "you'll": "you will",
    "you're": "you are",
    "you've": "you have",
}
