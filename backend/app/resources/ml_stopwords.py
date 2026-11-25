"""Silver-labelled data for the classroom ML stopword demonstration.

The positive class is a sample of the bundled stopword lists.  The negative
class is a small set of common content words.  This is enough to show how a
classifier can learn character patterns, but it is **not** a research dataset;
the UI and README call it a classroom demonstration.
"""
from __future__ import annotations

CONTENT_WORDS_FA: tuple[str, ...] = (
    "کتاب", "فیلم", "مدرسه", "دانشگاه", "آب", "نان", "شهر", "روستا",
    "دوست", "خانواده", "مادر", "پدر", "کودک", "معلم", "دانشجو", "پزشک",
    "بیمار", "خانه", "ماشین", "غذا", "سفر", "زبان", "داستان", "بازی",
    "موسیقی", "کامپیوتر", "اینترنت", "برنامه", "شرکت", "کار", "پول",
    "بازار", "هوا", "باران", "برف", "خورشید", "درخت", "گل", "پرنده",
    "حیوان", "دریا", "کوه", "جنگل", "رنگ", "صدا", "تصویر", "عکس",
    "نامه", "خبر", "ورزش", "فوتبال", "تیم", "بازیکن", "مربی", "قانون",
    "دادگاه", "قرارداد", "محصول", "قیمت", "خرید", "فروش", "مشتری", "سفارش",
)

CONTENT_WORDS_EN: tuple[str, ...] = (
    "book", "movie", "school", "university", "water", "bread", "city",
    "village", "friend", "family", "mother", "father", "child", "teacher",
    "student", "doctor", "patient", "house", "car", "food", "travel",
    "language", "story", "game", "music", "computer", "internet", "program",
    "company", "work", "money", "market", "weather", "rain", "snow", "sun",
    "tree", "flower", "bird", "animal", "sea", "mountain", "forest",
    "color", "sound", "image", "photo", "letter", "news", "sport",
    "football", "team", "player", "coach", "law", "court", "contract",
    "product", "price", "buy", "sell", "customer", "order",
)
