"""Typed configuration for the whole pipeline.

Everything the UI can change lives here.  The models are deliberately explicit:
each option has a default, a constrained type, and a short comment explaining
why it exists.  ``extra="forbid"`` turns typos in API payloads into clear
validation errors instead of silently ignored settings.

Presets
-------
A preset is only a starting point for the *cleaning* stage.  The frontend can
send ``{"preset": "topic", "cleaning": {"emoji": "keep"}}``: the preset fills
every field, then the explicitly provided override wins.  ``resolved_cleaning``
implements that merge using Pydantic's ``model_fields_set`` information.
"""
from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------
class LanguageMode(str, Enum):
    auto = "auto"
    fa = "fa"
    en = "en"


class CleaningPreset(str, Enum):
    general = "general"
    sentiment = "sentiment"
    topic = "topic"
    ner = "ner"
    transformer = "transformer"
    spam = "spam"


class ReplacementPolicy(str, Enum):
    """Used for URLs, emails and mentions."""

    keep = "keep"
    remove = "remove"
    placeholder = "placeholder"


class HashtagPolicy(str, Enum):
    keep = "keep"          # keep "#topic"
    strip_hash = "strip_hash"  # "topic" (keep the word)
    remove = "remove"      # remove the whole hashtag


class EmojiPolicy(str, Enum):
    keep = "keep"
    remove = "remove"
    label = "label"        # replace with :smiling_face: style text


class NumberPolicy(str, Enum):
    keep = "keep"
    remove = "remove"
    placeholder = "placeholder"  # <NUM>


class PunctuationPolicy(str, Enum):
    keep = "keep"
    normalize = "normalize"  # unify quotes/ellipsis, collapse !!!!
    remove = "remove"        # destructive; sentence snapshot is taken first


class UnicodeForm(str, Enum):
    NFC = "NFC"
    NFD = "NFD"
    NFKC = "NFKC"
    NFKD = "NFKD"


class DigitStyle(str, Enum):
    keep = "keep"
    ascii = "ascii"
    persian = "persian"


class ZWNJMode(str, Enum):
    keep = "keep"
    rules = "rules"
    hazm = "hazm"


class PunctuationStyle(str, Enum):
    keep = "keep"
    persian = "persian"
    latin = "latin"


class TokenizerMethod(str, Enum):
    auto = "auto"
    regex = "regex"
    hazm = "hazm"
    nltk = "nltk"
    whitespace = "whitespace"


class StopwordMethod(str, Enum):
    none = "none"
    dictionary = "dictionary"
    domain = "domain"
    statistical = "statistical"
    ml = "ml"
    hybrid = "hybrid"


class StopwordDomain(str, Enum):
    general = "general"
    medical = "medical"
    legal = "legal"
    sports = "sports"
    scientific = "scientific"
    ecommerce = "ecommerce"


class MorphologyMethod(str, Enum):
    none = "none"
    stem = "stem"
    lemma = "lemma"


class EnglishStemmer(str, Enum):
    porter = "porter"
    snowball = "snowball"
    lancaster = "lancaster"


class EnglishPos(str, Enum):
    noun = "noun"
    verb = "verb"
    adjective = "adjective"
    adverb = "adverb"


class VectorizerMethod(str, Enum):
    bow = "bow"
    tfidf = "tfidf"


class ClassifierMethod(str, Enum):
    logistic_regression = "logistic_regression"
    naive_bayes = "naive_bayes"


# ---------------------------------------------------------------------------
# Stage options
# ---------------------------------------------------------------------------
class CleaningOptions(BaseModel):
    """Task-aware removal of non-language noise.

    Defaults are conservative: they keep emoji and numbers because those can be
    meaningful.  The preset decides the task-specific behaviour.
    """

    model_config = ConfigDict(extra="forbid")

    html: bool = True
    unescape_html: bool = True
    remove_scripts: bool = True

    urls: ReplacementPolicy = ReplacementPolicy.remove
    url_placeholder: str = "<URL>"
    emails: ReplacementPolicy = ReplacementPolicy.remove
    email_placeholder: str = "<EMAIL>"
    mentions: ReplacementPolicy = ReplacementPolicy.remove
    mention_placeholder: str = "<USER>"
    hashtags: HashtagPolicy = HashtagPolicy.strip_hash

    emoji: EmojiPolicy = EmojiPolicy.keep
    numbers: NumberPolicy = NumberPolicy.keep
    number_placeholder: str = "<NUM>"
    punctuation: PunctuationPolicy = PunctuationPolicy.normalize
    repeated_punctuation: bool = True
    elongation: bool = True       # "سلاااام" -> "سلام"

    invisible: bool = True        # ZWSP, BOM, LRM/RLM, bidi controls
    control_chars: bool = False   # ASCII control bytes
    pii: bool = False             # mask email / mobile / national ID
    retweets: bool = False        # remove the "RT @user" marker
    join_broken_lines: bool = False
    collapse_whitespace: bool = True


class NormalizationOptions(BaseModel):
    """Canonicalise language forms (four levels from the course slides)."""

    model_config = ConfigDict(extra="forbid")

    # Level 1: characters
    unicode_form: UnicodeForm = UnicodeForm.NFKC
    arabic_to_persian: bool = True       # ي/ى -> ی, ك -> ک
    map_teh_marbuta: bool = False        # ة -> ه (risky outside Persian)
    map_alef_variants: bool = False      # أ/إ/آ -> ا (risky in religious text)
    map_waw: bool = False                # ؤ -> و
    digits: DigitStyle = DigitStyle.ascii
    remove_diacritics: bool = True       # اعراب
    remove_tatweel: bool = True          # کشیده
    repeated_chars: bool = True

    # Level 2: spacing / ZWNJ
    zwnj: ZWNJMode = ZWNJMode.rules
    fix_spacing: bool = True
    punctuation_style: PunctuationStyle = PunctuationStyle.keep

    # Level 3: words
    colloquial: bool = True              # می‌خوام -> می‌خواهم (small dictionary)
    lexical_map: dict[str, str] = Field(default_factory=dict)
    protected_words: list[str] = Field(default_factory=list)

    # Level 4: format
    casefold_en: bool = True
    expand_contractions_en: bool = True  # don't -> do not

    collapse_whitespace: bool = True


class TokenizationOptions(BaseModel):
    """Sentence and word segmentation settings."""

    model_config = ConfigDict(extra="forbid")

    method: TokenizerMethod = TokenizerMethod.auto
    split_sentences: bool = True
    keep_punctuation: bool = False
    min_token_length: int = Field(default=1, ge=1, le=50)
    zwnj: Literal["keep", "split"] = "keep"

    chunk_size: int = Field(default=0, ge=0, le=512)
    chunk_overlap: int = Field(default=0, ge=0, le=256)

    @model_validator(mode="after")
    def _validate_chunks(self) -> "TokenizationOptions":
        if self.chunk_size and self.chunk_overlap >= self.chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size")
        return self


class StopwordOptions(BaseModel):
    """Optional stopword filtering.  Removal is never unconditional."""

    model_config = ConfigDict(extra="forbid")

    method: StopwordMethod = StopwordMethod.dictionary
    domain: StopwordDomain = StopwordDomain.general
    keep_negations: bool = True          # نه / نیست / not
    keep_interrogatives: bool = False    # چه / چرا / who / why
    custom: list[str] = Field(default_factory=list)
    idf_threshold: float = Field(default=0.35, ge=0.0, le=5.0)
    min_frequency: float = Field(default=0.0, ge=0.0, le=1.0)


class MorphologyOptions(BaseModel):
    """Stemming or lemmatization.  Never both in sequence."""

    model_config = ConfigDict(extra="forbid")

    method: MorphologyMethod = MorphologyMethod.lemma
    en_stemmer: EnglishStemmer = EnglishStemmer.snowball
    en_lemma_pos: EnglishPos = EnglishPos.verb
    fa_backend: Literal["hazm", "rules"] = "hazm"
    protect_terms: list[str] = Field(
        default_factory=lambda: [
            "NLP", "Python", "FastAPI", "React", "BERT", "GPT", "API", "LLM",
        ]
    )


class VectorizationOptions(BaseModel):
    """Bag-of-words or TF-IDF over the processed tokens."""

    model_config = ConfigDict(extra="forbid")

    method: VectorizerMethod = VectorizerMethod.tfidf
    ngram_min: int = Field(default=1, ge=1, le=3)
    ngram_max: int = Field(default=2, ge=1, le=3)
    min_df: int = Field(default=1, ge=1, le=1000)
    max_features: int = Field(default=5000, ge=10, le=50000)
    binary: bool = False            # presence instead of counts
    sublinear_tf: bool = False      # 1 + log(tf)
    lowercase: bool = True

    @model_validator(mode="after")
    def _validate_ngrams(self) -> "VectorizationOptions":
        if self.ngram_min > self.ngram_max:
            raise ValueError("ngram_min must be <= ngram_max")
        return self


class ClassifierOptions(BaseModel):
    """Small supervised text-classification demo."""

    model_config = ConfigDict(extra="forbid")

    classifier: ClassifierMethod = ClassifierMethod.logistic_regression
    test_size: float = Field(default=0.3, ge=0.1, le=0.5)
    random_state: int = Field(default=42, ge=0)
    cv_folds: int = Field(default=5, ge=2, le=10)
    class_weight: Literal["balanced", "none"] = "balanced"


class PipelineOptions(BaseModel):
    """Full request configuration for one text analysis run."""

    model_config = ConfigDict(extra="forbid")

    language: LanguageMode = LanguageMode.auto
    preset: CleaningPreset = CleaningPreset.general
    top_n: int = Field(default=10, ge=1, le=50)

    cleaning: CleaningOptions = Field(default_factory=CleaningOptions)
    normalization: NormalizationOptions = Field(default_factory=NormalizationOptions)
    tokenization: TokenizationOptions = Field(default_factory=TokenizationOptions)
    stopwords: StopwordOptions = Field(default_factory=StopwordOptions)
    morphology: MorphologyOptions = Field(default_factory=MorphologyOptions)
    vectorization: VectorizationOptions = Field(default_factory=VectorizationOptions)
    classification: ClassifierOptions = Field(default_factory=ClassifierOptions)

    def resolved_cleaning(self) -> CleaningOptions:
        """Preset defaults + explicitly provided overrides."""
        base = preset_cleaning(self.preset)
        overrides = self.cleaning.model_dump(exclude_unset=True)
        return base.model_copy(update=overrides)


# ---------------------------------------------------------------------------
# Cleaning presets (course slide 16)
# ---------------------------------------------------------------------------
def preset_cleaning(preset: CleaningPreset | str) -> CleaningOptions:
    """Return a fresh options object for a named task preset."""
    preset = CleaningPreset(preset)

    if preset is CleaningPreset.sentiment:
        # Emoji and punctuation carry sentiment; do not erase the signal.
        return CleaningOptions(
            emoji=EmojiPolicy.keep,
            punctuation=PunctuationPolicy.keep,
            repeated_punctuation=False,
            numbers=NumberPolicy.placeholder,
            urls=ReplacementPolicy.remove,
            mentions=ReplacementPolicy.remove,
            hashtags=HashtagPolicy.strip_hash,
            elongation=False,
            pii=True,
        )

    if preset is CleaningPreset.topic:
        # Topic classification: aggressive noise removal.
        return CleaningOptions(
            emoji=EmojiPolicy.remove,
            punctuation=PunctuationPolicy.remove,
            numbers=NumberPolicy.remove,
            urls=ReplacementPolicy.remove,
            emails=ReplacementPolicy.remove,
            mentions=ReplacementPolicy.remove,
            hashtags=HashtagPolicy.strip_hash,
            elongation=True,
            pii=True,
        )

    if preset is CleaningPreset.ner:
        # Named entities often look like numbers, URLs or handles.
        return CleaningOptions(
            emoji=EmojiPolicy.remove,
            punctuation=PunctuationPolicy.keep,
            numbers=NumberPolicy.keep,
            urls=ReplacementPolicy.keep,
            emails=ReplacementPolicy.keep,
            mentions=ReplacementPolicy.keep,
            hashtags=HashtagPolicy.strip_hash,
            elongation=False,
            pii=False,
        )

    if preset is CleaningPreset.transformer:
        # Keep almost everything; the model can use context.
        return CleaningOptions(
            emoji=EmojiPolicy.keep,
            punctuation=PunctuationPolicy.keep,
            numbers=NumberPolicy.keep,
            urls=ReplacementPolicy.keep,
            emails=ReplacementPolicy.keep,
            mentions=ReplacementPolicy.keep,
            hashtags=HashtagPolicy.keep,
            elongation=False,
            pii=False,
        )

    if preset is CleaningPreset.spam:
        # Spam cues include !!!, links and repeated characters.
        return CleaningOptions(
            emoji=EmojiPolicy.keep,
            punctuation=PunctuationPolicy.keep,
            repeated_punctuation=False,
            numbers=NumberPolicy.keep,
            urls=ReplacementPolicy.placeholder,
            emails=ReplacementPolicy.keep,
            mentions=ReplacementPolicy.keep,
            hashtags=HashtagPolicy.keep,
            elongation=False,
            pii=True,
        )

    # general
    return CleaningOptions(
        emoji=EmojiPolicy.remove,
        punctuation=PunctuationPolicy.normalize,
        numbers=NumberPolicy.placeholder,
        urls=ReplacementPolicy.remove,
        emails=ReplacementPolicy.remove,
        mentions=ReplacementPolicy.remove,
        hashtags=HashtagPolicy.strip_hash,
        elongation=True,
        pii=True,
    )


PRESET_NAMES: tuple[str, ...] = tuple(p.value for p in CleaningPreset)
