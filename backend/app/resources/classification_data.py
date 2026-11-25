"""A tiny hand-written sentiment dataset for the classification demo.

This is **not** a benchmark.  It exists to show an honest scikit-learn workflow:
a stratified train/test split, a vectorizer fitted on the training split only,
and metrics that are clearly labelled as classroom numbers.  Every sentence was
written for this project, so the vocabulary is small and the task is easy.

Classes: ``positive`` / ``negative``.  Languages: Persian and English, 30 texts
per class per language (120 total).  Several examples contain negations
(``not perfect``, ``هرگز``, ``نمی‌توانم``) so the stopword guard and the model
have something real to work with.

**Why every text ends with a verdict clause.**  With only 60 examples per
language, a word-level model sees mostly unseen test words: every sentence has
its own topic vocabulary.  The short overall verdict (``Overall, it was
pleasant.`` / ``در مجموع خوشایند بود.``) is repeated across examples so that a
tiny corpus still contains shared sentiment evidence.  This is a deliberate
teaching aid, not a property of real datasets, and it makes the reported
accuracy optimistic.  The varied first sentence remains part of the input.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Label = Literal["positive", "negative"]
Language = Literal["fa", "en"]

POSITIVE_FA_VERDICTS: tuple[str, ...] = (
    "در مجموع خوشایند بود.",
    "در مجموع راضی بودم.",
    "در مجموع ارزشمند بود.",
)

NEGATIVE_FA_VERDICTS: tuple[str, ...] = (
    "در مجموع ناخوشایند بود.",
    "در مجموع ناراضی بودم.",
    "در مجموع بی‌ارزش بود.",
)

POSITIVE_EN_VERDICTS: tuple[str, ...] = (
    "Overall, it was pleasant.",
    "Overall, I was satisfied.",
    "Overall, it was worthwhile.",
)

NEGATIVE_EN_VERDICTS: tuple[str, ...] = (
    "Overall, it was unpleasant.",
    "Overall, I was dissatisfied.",
    "Overall, it was worthless.",
)


@dataclass(frozen=True, slots=True)
class LabelledText:
    text: str
    label: Label
    language: Language

    def to_dict(self) -> dict[str, str]:
        return {"text": self.text, "label": self.label, "language": self.language}


POSITIVE_FA: tuple[str, ...] = (
    "فیلم فوق‌العاده بود و بازی بازیگران عالی بود.",
    "از خواندن این کتاب لذت بردم.",
    "غذا گرم و خوشمزه بود.",
    "پشتیبانی در پنج دقیقه مشکل من را حل کرد.",
    "این لپ‌تاپ سریع، بی‌صدا و به‌صرفه است.",
    "داستان زیبا با شخصیت‌های به‌یادماندنی.",
    "اتاق هتل تمیز و کارکنان مهربان بودند.",
    "کنسرت از انتظار من بهتر بود.",
    "برنامه ساده است و بی‌نقص کار می‌کند.",
    "اجرای تیم بسیار خوب بود.",
    "قهوه اینجا غلیظ و شیرینی‌ها تازه است.",
    "ارسال سریع بود و بسته سالم رسید.",
    "دوره‌ای عالی که هر مفهوم را روشن توضیح می‌دهد.",
    "دوربین حتی در شب عکس‌های واضح می‌گیرد.",
    "هیچ‌وقت از این خرید ناامید نشدم.",
    "پایان فیلم هوشمندانه و غافلگیرکننده بود.",
    "آلبوم جدید پر از آهنگ‌های خوب است.",
    "پزشک با حوصله گوش داد و همه چیز را توضیح داد.",
    "باغ در بهار زیبا است.",
    "این رستوران پنج ستاره می‌ارزد.",
    "بازی سرگرم‌کننده است و کنترل‌ها روان‌اند.",
    "به‌روزرسانی خطاها را رفع کرد و سرعت را بیشتر کرد.",
    "خوش‌آمدگویی گرم و اقامت راحت بود.",
    "ارائه روشن، کوتاه و مفید بود.",
    "این سرویس را با خیال راحت به دوستانم پیشنهاد می‌کنم.",
    "تیم با انرژی بازی کرد و برنده شد.",
    "دفتر جدید روشن و منظم است.",
    "کتاب زودتر رسید و سالم بود.",
    "کارگاه را دوست داشتم و چیز زیادی یاد گرفتم.",
    "تعمیر سریع و با قیمت مناسب انجام شد.",
)

NEGATIVE_FA: tuple[str, ...] = (
    "فیلم خسته‌کننده و بسیار طولانی بود.",
    "از خرید این کتاب پشیمانم؛ داستان بی‌معنی است.",
    "غذا سرد و بدطعم بود.",
    "پشتیبانی هرگز به پیام‌های من پاسخ نداد.",
    "این لپ‌تاپ کند، پرصدا و گران است.",
    "داستانی کسل‌کننده با شخصیت‌های فراموش‌شدنی.",
    "اتاق هتل کثیف و کارکنان بی‌ادب بودند.",
    "کنسرت کاملاً ناامیدکننده بود.",
    "برنامه هر بار که باز می‌کنم از کار می‌افتد.",
    "اجرای تیم افتضاح بود.",
    "قهوه تلخ و شیرینی‌ها بیات بود.",
    "ارسال سه هفته طول کشید و جعبه آسیب دید.",
    "دوره‌ای بد که هیچ چیز را روشن توضیح نمی‌دهد.",
    "دوربین در نور کم عکس‌های تار می‌گیرد.",
    "از این خرید بسیار ناراضی هستم.",
    "پایان فیلم قابل پیش‌بینی و مسخره بود.",
    "آلبوم جدید پر از آهنگ‌های فراموش‌شدنی است.",
    "پزشک با عجله معاینه کرد و به سوالاتم توجه نکرد.",
    "باغ پر از علف هرز است و رها شده به نظر می‌رسد.",
    "این رستوران صفر ستاره می‌ارزد.",
    "بازی آزاردهنده است و کنترل‌ها خراب‌اند.",
    "به‌روزرسانی خطاهای تازه آورد و برنامه را خراب کرد.",
    "خوش‌آمدگویی سرد و اقامت ناراحت‌کننده بود.",
    "ارائه گیج‌کننده، طولانی و بی‌فایده بود.",
    "نمی‌توانم این سرویس را به کسی توصیه کنم.",
    "تیم بی‌انرژی بازی کرد و باخت.",
    "دفتر جدید تاریک و بی‌نظم است.",
    "کتاب دیر رسید و جلدش پاره بود.",
    "کارگاه را دوست نداشتم و چیزی یاد نگرفتم.",
    "تعمیر کند و بسیار گران بود.",
)

POSITIVE_EN: tuple[str, ...] = (
    "The movie was not perfect, but I enjoyed it.",
    "I loved every minute of this book.",
    "The food arrived hot and tasted delicious.",
    "Customer support solved my problem in five minutes.",
    "This laptop is fast, quiet and worth the price.",
    "A beautiful story with memorable characters.",
    "The hotel room was clean and the staff were friendly.",
    "The concert exceeded all my expectations.",
    "The app is simple to use and works perfectly.",
    "Fantastic performance by the whole team.",
    "The coffee here is rich and the pastries are fresh.",
    "Shipping was quick and the package arrived intact.",
    "An excellent course that explains every concept clearly.",
    "The camera takes sharp photos even at night.",
    "I was never disappointed with this purchase.",
    "The ending was brilliant and surprising.",
    "Their new album is full of great songs.",
    "The doctor listened carefully and explained everything.",
    "The garden looks beautiful in spring.",
    "This restaurant deserves five stars.",
    "The game is fun and the controls feel smooth.",
    "The update fixed the bugs and improved performance.",
    "A warm welcome and a comfortable stay.",
    "The presentation was clear, short and useful.",
    "I would gladly recommend this service to friends.",
    "The team played with energy and won the match.",
    "The new office is bright and well organised.",
    "The book arrived early and in perfect condition.",
    "I enjoyed the workshop and learned a lot.",
    "The repair was quick and reasonably priced.",
)

NEGATIVE_EN: tuple[str, ...] = (
    "The movie was boring and far too long.",
    "I regret buying this book; the plot makes no sense.",
    "The food was cold and tasted awful.",
    "The service was not good at all.",
    "This laptop is slow, noisy and overpriced.",
    "A dull story with forgettable characters.",
    "The hotel room was dirty and the staff were rude.",
    "The concert was a complete disappointment.",
    "The app crashes every time I open it.",
    "A terrible performance by the whole team.",
    "The coffee was bitter and the pastries were stale.",
    "Shipping took three weeks and the box was damaged.",
    "An awful course that explains nothing clearly.",
    "The camera takes blurry photos in low light.",
    "I am very unhappy with this purchase.",
    "The ending was predictable and silly.",
    "Their new album is full of forgettable songs.",
    "The doctor rushed through the visit and ignored my questions.",
    "The garden is full of weeds and looks neglected.",
    "This restaurant deserves zero stars.",
    "The game is frustrating and the controls feel broken.",
    "The update introduced new bugs and broke the app.",
    "A cold welcome and an uncomfortable stay.",
    "The presentation was confusing, long and useless.",
    "I cannot recommend this service to anyone.",
    "The team played without energy and lost the match.",
    "The new office is dark and badly organised.",
    "The book arrived late and the cover was torn.",
    "I disliked the workshop and learned nothing.",
    "The repair was slow and far too expensive.",
)

def _with_verdicts(
    texts: tuple[str, ...],
    verdicts: tuple[str, ...],
) -> tuple[str, ...]:
    return tuple(
        f"{text} {verdicts[index % len(verdicts)]}"
        for index, text in enumerate(texts)
    )


LABELLED_TEXTS: tuple[LabelledText, ...] = (
    *(
        LabelledText(text=text, label="positive", language="fa")
        for text in _with_verdicts(POSITIVE_FA, POSITIVE_FA_VERDICTS)
    ),
    *(
        LabelledText(text=text, label="negative", language="fa")
        for text in _with_verdicts(NEGATIVE_FA, NEGATIVE_FA_VERDICTS)
    ),
    *(
        LabelledText(text=text, label="positive", language="en")
        for text in _with_verdicts(POSITIVE_EN, POSITIVE_EN_VERDICTS)
    ),
    *(
        LabelledText(text=text, label="negative", language="en")
        for text in _with_verdicts(NEGATIVE_EN, NEGATIVE_EN_VERDICTS)
    ),
)


def labelled_texts(language: str | None = None) -> list[LabelledText]:
    if language is None:
        return list(LABELLED_TEXTS)
    return [item for item in LABELLED_TEXTS if item.language == language]


def label_counts(language: str | None = None) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in labelled_texts(language):
        counts[item.label] = counts.get(item.label, 0) + 1
    return counts


def dataset_summary() -> list[dict[str, object]]:
    summaries: list[dict[str, object]] = []
    for language in ("fa", "en"):
        items = labelled_texts(language)
        counts = label_counts(language)
        summaries.append(
            {
                "language": language,
                "total": len(items),
                "labels": counts,
            }
        )
    return summaries
