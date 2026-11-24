"""Built-in sample texts for the UI, the CLI demo and the tests.

The samples are deliberately messy.  Real Persian and English text contains
HTML, links, emoji, Arabic letter variants, ZWNJ, repeated letters and personal
data, so each sample targets a specific preprocessing problem.  They are
classroom examples, not a benchmark corpus.

``SENTENCE_CASES`` provides short, hand-checked sentence-boundary examples for
the tokenization stage (abbreviations, decimals, acronyms, Persian quotes).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Language = Literal["fa", "en", "mixed"]


@dataclass(frozen=True, slots=True)
class Sample:
    id: str
    title: str
    language: Language
    kind: str
    description: str
    text: str
    tags: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "title": self.title,
            "language": self.language,
            "kind": self.kind,
            "description": self.description,
            "text": self.text,
            "tags": list(self.tags),
        }


SAMPLES: tuple[Sample, ...] = (
    Sample(
        id="fa-tweet-messy",
        title="Persian tweet (messy)",
        language="fa",
        kind="tweet",
        description="Emoji, links, mentions, hashtags, Persian digits and elongation.",
        text=(
            "سلام بچه‌هااا!!! 😍😍 امروز هوا عالیه 🌞 "
            "لینک خبر: https://example.com/news?id=42 @ali_1990 "
            "#تهران #هوا ۱۲۳۴۵ تومان خیلیییی گرون شد 😭"
        ),
        tags=("emoji", "url", "mention", "hashtag", "digits", "elongation"),
    ),
    Sample(
        id="fa-tweet-colloquial",
        title="Persian informal message",
        language="fa",
        kind="tweet",
        description="Colloquial forms such as می‌خوام و نمی‌دونم.",
        text=(
            "سلام، چطوری؟ من امروز خیلی خسته‌ام. می‌خوام برم خونه ولی ماشینم خرابه. "
            "نمی‌دونم چیکار کنم. راستی، تو هم می‌آی؟"
        ),
        tags=("colloquial", "zwnj"),
    ),
    Sample(
        id="fa-news-formal",
        title="Persian news (formal)",
        language="fa",
        kind="news",
        description="Formal prose, quotes, Persian digits and clean punctuation.",
        text=(
            "وزیر امور خارجه روز سه‌شنبه در نشست خبری گفت: «مذاکرات با کشورهای همسایه "
            "ادامه خواهد یافت.» او افزود که توافق نهایی تا پایان سال امضا می‌شود. "
            "نرخ تورم نیز ۴۰ درصد اعلام شد."
        ),
        tags=("formal", "quotes", "digits"),
    ),
    Sample(
        id="fa-arabic-variants",
        title="Persian with Arabic letters",
        language="fa",
        kind="news",
        description="Uses Arabic ي and ك, which normalization must map to ی and ک.",
        text=(
            "كتاب جديد من در دانشگاه توزيع شد. اين كتاب درباره‌ي زبان فارسي است "
            "و براي دانشجويان مفيد است."
        ),
        tags=("arabic-variants", "normalization"),
    ),
    Sample(
        id="fa-zwnj",
        title="Persian ZWNJ cases",
        language="fa",
        kind="news",
        description="Includes می‌روم, نیستم, کتاب‌ها and the word میز that must not be split.",
        text=(
            "می‌روم به خانه. نمی‌روم. خوشحال نیستم. "
            "کتاب‌های من روی میز است و میز کار تمیز است."
        ),
        tags=("zwnj", "negation"),
    ),
    Sample(
        id="fa-pii",
        title="Persian text with personal data",
        language="fa",
        kind="email",
        description="Iranian mobile numbers, an email address and a national ID.",
        text=(
            "برای هماهنگی با ۰۹۱۲۳۴۵۶۷۸۹ تماس بگیرید یا به student@example.com "
            "ایمیل بزنید. کد ملی: 0012345678."
        ),
        tags=("pii", "phone", "email"),
    ),
    Sample(
        id="fa-negation",
        title="Persian sentiment with negations",
        language="fa",
        kind="review",
        description="Negations (نیست, هرگز, نمی‌کنم) must survive stopword removal.",
        text=(
            "این فیلم بد نیست، ولی فوق‌العاده هم نیست. "
            "من هرگز آن را به دوستانم توصیه نمی‌کنم."
        ),
        tags=("sentiment", "negation"),
    ),
    Sample(
        id="en-review",
        title="English movie review",
        language="en",
        kind="review",
        description="Everyday English prose with numbers and a negation.",
        text=(
            "I watched this movie last night with two friends. The story was slow at "
            "first, but the ending was absolutely brilliant. I would not say it is "
            "perfect, but it is definitely worth 2 hours."
        ),
        tags=("sentiment", "negation", "digits"),
    ),
    Sample(
        id="en-abbreviations",
        title="English abbreviations and decimals",
        language="en",
        kind="news",
        description="Dr. Smith, U.S.A., 3.14 and an ellipsis test sentence splitting.",
        text=(
            'Dr. Smith arrived at 3.14 p.m. in the U.S.A. He said, "The results are '
            'clear." See e.g. Fig. 2 for details... It was worth it.'
        ),
        tags=("segmentation", "abbreviation", "decimal"),
    ),
    Sample(
        id="en-html",
        title="HTML page with noise",
        language="en",
        kind="html",
        description="Tags, style/script blocks, entities and a non-breaking space.",
        text=(
            "<html><head><title>News</title><style>body{color:red}</style></head>"
            "<body><h1>Breaking News</h1><p>Scientists&nbsp;discovered a new species "
            "&amp; published the results.</p><script>alert('ad')</script></body></html>"
        ),
        tags=("html", "entities", "script"),
    ),
    Sample(
        id="en-negation",
        title="English negative review",
        language="en",
        kind="review",
        description="not / never / not happy: keep these when removing stopwords.",
        text=(
            "I do not like this product. It never works properly, and I am not happy "
            "with the support."
        ),
        tags=("sentiment", "negation"),
    ),
    Sample(
        id="mixed-tech",
        title="Mixed Persian and English",
        language="mixed",
        kind="mixed",
        description="Persian sentence with English technical terms.",
        text=(
            "من در یک شرکت IT کار می‌کنم و با Python و React برنامه می‌نویسم. "
            "Today I fixed a bug in the API and wrote two tests."
        ),
        tags=("mixed", "technical-terms"),
    ),
)

SAMPLE_BY_ID: dict[str, Sample] = {sample.id: sample for sample in SAMPLES}


def list_samples() -> list[dict[str, object]]:
    """JSON-ready list (without the heavy ``text`` field is not needed here)."""
    return [sample.to_dict() for sample in SAMPLES]


def get_sample(sample_id: str) -> Sample:
    try:
        return SAMPLE_BY_ID[sample_id]
    except KeyError as exc:
        raise KeyError(f"unknown sample id: {sample_id}") from exc


def sample_text(sample_id: str) -> str:
    return get_sample(sample_id).text


# Sentence-boundary examples: id, text and the number of sentences a correct
# splitter should produce.  Used by the tokenization tests in Step 5.
SENTENCE_CASES: tuple[dict[str, object], ...] = (
    {
        "id": "english-abbreviation",
        "text": "Dr. Smith went home. He was very tired.",
        "expected": 2,
    },
    {
        "id": "english-decimal",
        "text": "The value is 3.14, not 3.15. Check it.",
        "expected": 2,
    },
    {
        "id": "english-acronym",
        "text": "I live in the U.S.A. It is big.",
        "expected": 2,
    },
    {
        "id": "persian-quote",
        "text": "او گفت: «چرا؟» من نمی‌دانم.",
        "expected": 2,
    },
    {
        "id": "persian-ellipsis",
        "text": "صبر کن... هنوز تمام نشده.",
        "expected": 2,
    },
    {
        "id": "persian-questions",
        "text": "چرا آمدی؟ چه می‌خواهی؟",
        "expected": 2,
    },
    {
        "id": "english-mixed-punctuation",
        "text": "Wow! That was great. Do it again!",
        "expected": 3,
    },
    {
        "id": "english-newline",
        "text": "First line.\nSecond line.",
        "expected": 2,
    },
    {
        "id": "single-sentence",
        "text": "Only one sentence here.",
        "expected": 1,
    },
    {
        "id": "persian-three",
        "text": "هوا سرد است. لباس گرم بپوش. مریض می‌شوی.",
        "expected": 3,
    },
)
