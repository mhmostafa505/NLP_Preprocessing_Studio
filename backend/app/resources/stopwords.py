"""Bundled stopword lists, domain lists and guard sets.

These are curated classroom lists, not a definitive linguistic resource.  The
English list prefers NLTK's corpus when it is available and falls back to the
bundled list below; the Persian list is bundled so the app works offline.
"""
from __future__ import annotations

ZWNJ = "\u200c"

# ---------------------------------------------------------------------------
# Persian
# ---------------------------------------------------------------------------
FA_STOPWORDS: tuple[str, ...] = (
    # conjunctions, particles and quantifiers
    "و", "در", "به", "از", "که", "این", "آن", "را", "با", "برای", "تا", "هم",
    "یا", "ولی", "اما", "اگر", "چون", "زیرا", "پس", "بنابراین", "همچنین",
    "نیز", "فقط", "حتی", "دیگر", "همه", "هر", "بعضی", "برخی", "چند",
    "بسیار", "خیلی", "بیشتر", "کمتر", "تر", "ترین", "ها", "های", "هایی",
    # pronouns and determiners
    "من", "تو", "او", "ما", "شما", "آنها", "ایشان", "خود", "خویش", "خودم",
    "خودت", "خودش", "خودمان", "خودتان", "خودشان", "اینها", "آنان", "اینان",
    # question words
    "چه", "چرا", "کی", "چگونه", "چطور", "آیا", "کدام", "کدامیک", "چقدر",
    "کجا", "کجاست", "چیست", "کیست",
    # copulas and auxiliary verbs
    "است", "هست", "بود", "بودند", "بودم", "بودی", "بودیم", "بودید",
    "شد", "شدند", "شدم", "شدی", "شدیم", "شدید", "شود", "شوند", "شوم",
    "شوی", "شویم", "شوید", "می" + ZWNJ + "شود", "می" + ZWNJ + "شوند",
    "می" + ZWNJ + "شوم", "می" + ZWNJ + "شوی", "می" + ZWNJ + "شویم",
    "می" + ZWNJ + "شوید",
    "کرد", "کردند", "کردم", "کردی", "کردیم", "کردید", "کند", "کنند",
    "کنم", "کنی", "کنیم", "کنید", "می" + ZWNJ + "کند",
    "می" + ZWNJ + "کنند", "می" + ZWNJ + "کنم", "می" + ZWNJ + "کنی",
    "می" + ZWNJ + "کنیم", "می" + ZWNJ + "کنید",
    "داشت", "داشتند", "داشتم", "داشتی", "داشتیم", "داشتید", "دارد",
    "دارند", "دارم", "داری", "داریم", "دارید", "داشته",
    "خواهد", "خواهند", "خواهم", "خواهی", "خواهیم", "خواهید",
    "خواست", "خواستند", "خواستم", "خواستی", "خواستیم", "خواستید",
    # negated copulas (guarded by keep_negations)
    "نیست", "نیستند", "نیستم", "نیستی", "نیستیم", "نیستید",
    "نبود", "نبودند", "نبودم", "نبودی", "نبودیم", "نبودید",
    "نباشد", "نباشند", "نباشم", "نباشی", "نباشیم", "نباشید",
    # prepositions, adverbs and time words
    "بر", "بی", "بدون", "جز", "مانند", "مثل", "نزد", "سوی", "روی",
    "زیر", "بالا", "پایین", "داخل", "خارج", "بین", "مقابل", "برابر",
    "درباره", "درباره" + ZWNJ + "ی", "مورد", "طبق", "جهت", "سمت",
    "طریق", "وسیله", "پیش", "قبل", "بعد", "هنگام", "وقتی", "زمانی",
    "اکنون", "حالا", "امروز", "دیروز", "فردا", "همیشه", "گاهی", "اغلب",
    "معمولا", "احتمالا", "شاید", "البته", "واقعا", "اصلا", "کاملا",
    "تقریبا", "حدود", "تنها",
    # negations (guarded)
    "نه", "نخیر", "هرگز", "هیچ", "هیچ" + ZWNJ + "وقت",
    "هیچ" + ZWNJ + "گاه", "هیچ" + ZWNJ + "کس", "هیچ" + ZWNJ + "چیز",
)

# ---------------------------------------------------------------------------
# English fallback (NLTK is preferred at runtime)
# ---------------------------------------------------------------------------
EN_STOPWORDS_FALLBACK: tuple[str, ...] = (
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you",
    "your", "yours", "yourself", "yourselves", "he", "him", "his", "himself",
    "she", "her", "hers", "herself", "it", "its", "itself", "they", "them",
    "their", "theirs", "themselves", "what", "which", "who", "whom", "whose",
    "this", "that", "these", "those", "am", "is", "are", "was", "were", "be",
    "been", "being", "have", "has", "had", "having", "do", "does", "did",
    "doing", "a", "an", "the", "and", "but", "if", "or", "because", "as",
    "until", "while", "of", "at", "by", "for", "with", "about", "against",
    "between", "into", "through", "during", "before", "after", "above",
    "below", "to", "from", "up", "down", "in", "out", "on", "off", "over",
    "under", "again", "further", "then", "once", "here", "there", "when",
    "where", "why", "how", "all", "any", "both", "each", "few", "more",
    "most", "other", "some", "such", "no", "nor", "not", "only", "own",
    "same", "so", "than", "too", "very", "can", "will", "just", "should",
    "now", "cannot", "could", "would", "might", "must", "shall", "may",
)

# ---------------------------------------------------------------------------
# Domain additions
# ---------------------------------------------------------------------------
DOMAIN_STOPWORDS: dict[str, frozenset[str]] = {
    "general": frozenset(),
    "medical": frozenset(
        {
            # English
            "patient", "patients", "disease", "diseases", "treatment",
            "treatments", "doctor", "doctors", "hospital", "hospitals",
            "medicine", "clinical", "symptom", "symptoms", "therapy", "dose",
            "drug", "drugs", "health", "medical", "diagnosis", "diagnosed",
            "study", "studies", "group", "groups", "significant", "results",
            # Persian
            "بیمار", "بیماران", "بیماری", "بیماری" + ZWNJ + "ها", "درمان",
            "دارو", "پزشک", "پزشکان", "بیمارستان", "علائم", "علامت",
            "تشخیص", "بالینی", "سلامت", "پزشکی", "مطالعه", "مطالعات",
            "نتایج", "گروه", "دوز",
        }
    ),
    "legal": frozenset(
        {
            # English
            "court", "law", "legal", "case", "cases", "plaintiff",
            "defendant", "agreement", "contract", "party", "parties",
            "section", "article", "shall", "herein", "thereof", "whereas",
            "provided", "clause", "jurisdiction", "statute",
            # Persian
            "دادگاه", "قانون", "حقوقی", "پرونده", "خواهان", "خوانده",
            "قرارداد", "طرفین", "طرف", "ماده", "تبصره", "حکم", "بند",
            "صلاحیت", "شاکی", "متهم",
        }
    ),
    "sports": frozenset(
        {
            # English
            "game", "games", "match", "matches", "team", "teams", "player",
            "players", "coach", "season", "league", "goal", "goals", "win",
            "wins", "loss", "losses", "score", "tournament", "club", "clubs",
            # Persian
            "بازی", "بازی" + ZWNJ + "ها", "مسابقه", "مسابقات", "تیم",
            "تیم" + ZWNJ + "ها", "بازیکن", "بازیکنان", "مربی", "فصل",
            "لیگ", "گل", "برد", "باخت", "امتیاز", "باشگاه", "قهرمانی",
        }
    ),
    "scientific": frozenset(
        {
            # English
            "study", "studies", "research", "method", "methods", "result",
            "results", "data", "analysis", "table", "tables", "figure",
            "figures", "significant", "conclusion", "introduction",
            "background", "et", "al", "abstract", "paper",
            # Persian
            "مطالعه", "پژوهش", "روش", "روش" + ZWNJ + "ها", "نتیجه",
            "نتایج", "داده", "داده" + ZWNJ + "ها", "تحلیل", "جدول", "شکل",
            "مقاله", "مقدمه", "نتیجه" + ZWNJ + "گیری", "چکیده", "معنی" + ZWNJ + "دار",
        }
    ),
    "ecommerce": frozenset(
        {
            # English
            "product", "products", "price", "prices", "buy", "sell",
            "seller", "buyer", "order", "orders", "shipping", "delivery",
            "customer", "customers", "review", "reviews", "discount",
            "store", "shop", "cart", "payment",
            # Persian
            "محصول", "محصولات", "قیمت", "خرید", "فروش", "فروشنده",
            "خریدار", "سفارش", "ارسال", "تحویل", "مشتری", "مشتریان",
            "نظر", "نظرات", "تخفیف", "فروشگاه", "پرداخت", "سبد",
        }
    ),
}

# ---------------------------------------------------------------------------
# Guards
# ---------------------------------------------------------------------------
NEGATIONS_FA: frozenset[str] = frozenset(
    {
        "نه", "نیست", "نیستند", "نیستم", "نیستی", "نیستیم", "نیستید",
        "نبود", "نبودند", "نبودم", "نبودی", "نبودیم", "نبودید", "نباشد",
        "نباشند", "نباشم", "نباشی", "نباشیم", "نباشید", "نخیر", "هرگز",
        "هیچ", "هیچ" + ZWNJ + "وقت", "هیچ" + ZWNJ + "گاه",
        "هیچ" + ZWNJ + "کس", "هیچ" + ZWNJ + "چیز", "بدون",
    }
)

NEGATIONS_EN: frozenset[str] = frozenset(
    {
        "not", "no", "never", "none", "nobody", "nothing", "neither", "nor",
        "cannot", "can't", "don't", "doesn't", "didn't", "isn't", "aren't",
        "wasn't", "weren't", "won't", "wouldn't", "shouldn't", "couldn't",
        "ain't", "hardly", "scarcely", "without",
    }
)

INTERROGATIVES_FA: frozenset[str] = frozenset(
    {
        "چه", "چرا", "کی", "چگونه", "چطور", "آیا", "کدام", "کدامیک",
        "چند", "چقدر", "کجا", "کجاست", "چیست", "کیست",
    }
)
INTERROGATIVES_EN: frozenset[str] = frozenset(
    {"what", "which", "who", "whom", "whose", "when", "where", "why", "how"}
)
