"""Stage 5: stopword filtering.

The course presents stopwords as a *decision*, not a universal list.  This
module therefore offers five strategies and keeps an audit of every removal:

* ``dictionary``  - bundled Persian list + NLTK's English list (with fallback).
* ``domain``      - dictionary plus a task-specific list (medical, legal, ...).
* ``statistical`` - IDF over sentences (or positional windows for one sentence).
* ``ml``          - a small LogisticRegression model trained on silver labels.
* ``hybrid``      - union of the four signals above.

Two safety rails are always available: negations (``not``, ``نیست``) and
interrogatives (``why``, ``چرا``) can be protected even when they appear in a
stopword list.  Removing ``not`` from a sentiment sentence flips its meaning.
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

from backend.app.core.config import StopwordMethod, StopwordOptions
from backend.app.core.language import detect_language
from backend.app.core.stages.tokenization import TOKEN_RE
from backend.app.resources.ml_stopwords import CONTENT_WORDS_EN, CONTENT_WORDS_FA
from backend.app.resources.stopwords import (
    DOMAIN_STOPWORDS,
    EN_STOPWORDS_FALLBACK,
    FA_STOPWORDS,
    INTERROGATIVES_EN,
    INTERROGATIVES_FA,
    NEGATIONS_EN,
    NEGATIONS_FA,
    ZWNJ,
)

ML_THRESHOLD = 0.5

# ZWNJ-aware tokenizers may split a verb prefix from its stem and leave a bare
# ``می`` / ``نمی`` token.  They are grammatical markers with little topical
# content, so the dictionary-based methods remove them.  ``نمی`` still hits the
# negation guard and is kept when that guard is on.
PERSIAN_VERB_PREFIXES: frozenset[str] = frozenset({"می", "نمی"})


# ---------------------------------------------------------------------------
# Lists
# ---------------------------------------------------------------------------
@lru_cache(maxsize=1)
def english_stopwords() -> frozenset[str]:
    words = {word.casefold() for word in EN_STOPWORDS_FALLBACK}
    try:
        from nltk.corpus import stopwords

        words.update(word.casefold() for word in stopwords.words("english"))
    except Exception:  # noqa: BLE001 - offline mode uses the bundled list
        pass
    return frozenset(words)


FA_SET: frozenset[str] = frozenset(word.casefold() for word in FA_STOPWORDS)


def general_stopwords(language: str) -> frozenset[str]:
    if language == "fa":
        return FA_SET
    if language == "en":
        return english_stopwords()
    return FA_SET | english_stopwords()


@lru_cache(maxsize=8)
def domain_stopwords(domain: str) -> frozenset[str]:
    return frozenset(
        word.casefold() for word in DOMAIN_STOPWORDS.get(domain, frozenset())
    )


# ---------------------------------------------------------------------------
# Guards
# ---------------------------------------------------------------------------
def is_negation(token: str) -> bool:
    normalised = token.casefold()
    if normalised in NEGATIONS_FA or normalised in NEGATIONS_EN:
        return True
    if normalised.endswith("n't"):
        return True
    compact = normalised.replace(ZWNJ, "")
    return compact.startswith("نمی")


def is_interrogative(token: str) -> bool:
    normalised = token.casefold()
    return normalised in INTERROGATIVES_FA or normalised in INTERROGATIVES_EN


# ---------------------------------------------------------------------------
# Statistical IDF
# ---------------------------------------------------------------------------
@dataclass
class IdfResult:
    values: dict[str, float]
    document_frequency: dict[str, int]
    documents: int
    source: str
    reliable: bool


def _idf(
    tokens: list[str],
    sentences: list[str] | None,
    *,
    window: int | None = None,
) -> IdfResult:
    if sentences and len(sentences) >= 2:
        documents = [TOKEN_RE.findall(sentence) for sentence in sentences]
        source = "sentences"
    else:
        size = window or max(5, min(20, max(len(tokens) // 5, 5)))
        documents = [tokens[index : index + size] for index in range(0, len(tokens), size)]
        source = "positional_windows"

    documents = [document for document in documents if document]
    count = len(documents)
    document_frequency: Counter[str] = Counter()
    for document in documents:
        for term in {token.casefold() for token in document}:
            document_frequency[term] += 1

    unique_terms = {token.casefold() for token in tokens}
    values: dict[str, float] = {}
    for term in unique_terms:
        frequency = document_frequency.get(term, 0)
        if count and frequency:
            values[term] = math.log(count / frequency)
        else:
            # A term missing from the sentence documents should not be removed.
            values[term] = math.log(count + 1) + 1.0

    return IdfResult(
        values=values,
        document_frequency=dict(document_frequency),
        documents=count,
        source=source,
        reliable=count >= 2,
    )


# ---------------------------------------------------------------------------
# ML demonstration
# ---------------------------------------------------------------------------
@lru_cache(maxsize=1)
def _ml_model() -> tuple[Any, float | None, int, int]:
    """Train a tiny char n-gram classifier on silver labels.

    Stopwords and content words are sampled *per language* so that the model
    learns word shapes ("the", "and", "از") instead of the writing system.
    A single pool would let the classifier separate Persian from English and
    score well for the wrong reason.

    The reported number is a 5-fold, stratified cross-validation accuracy on
    this silver set.  It says nothing about real-world stopword detection.
    """
    import random

    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold, cross_val_score
    from sklearn.pipeline import make_pipeline

    rng = random.Random(42)
    per_language = min(len(CONTENT_WORDS_FA), len(CONTENT_WORDS_EN))

    positives: list[str] = []
    negatives: list[str] = []
    for pool, content in (
        (sorted(FA_SET), CONTENT_WORDS_FA),
        (sorted(english_stopwords()), CONTENT_WORDS_EN),
    ):
        positives.extend(rng.sample(pool, min(per_language, len(pool))))
        negatives.extend(content)

    texts = positives + negatives
    labels = [1] * len(positives) + [0] * len(negatives)

    pipeline = make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), lowercase=True),
        LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42),
    )

    cv_accuracy: float | None
    try:
        folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        scores = cross_val_score(pipeline, texts, labels, cv=folds, scoring="accuracy")
        cv_accuracy = round(float(scores.mean()), 4)
    except Exception:  # noqa: BLE001 - report None instead of failing the stage
        cv_accuracy = None

    pipeline.fit(texts, labels)
    return pipeline, cv_accuracy, len(positives), len(negatives)


def _ml_probabilities(tokens: list[str]) -> tuple[dict[str, float], dict[str, Any]]:
    pipeline, cv_accuracy, positives, negatives = _ml_model()
    unique = sorted(set(tokens))
    probabilities = pipeline.predict_proba(unique)[:, 1]
    return (
        {token: float(probability) for token, probability in zip(unique, probabilities)},
        {
            "threshold": ML_THRESHOLD,
            "cv_accuracy": cv_accuracy,
            "training_size": positives + negatives,
            "positives": positives,
            "negatives": negatives,
            "protocol": "5-fold stratified cross-validation, balanced per language",
            "note": "Silver-label classroom demonstration, not a research benchmark.",
        },
    )


# ---------------------------------------------------------------------------
# Result
# ---------------------------------------------------------------------------
@dataclass
class StopwordResult:
    tokens: list[str]
    removed: list[str]
    stats: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    audit: list[dict[str, Any]] = field(default_factory=list)


def filter_stopwords(
    tokens: list[str],
    options: StopwordOptions | None = None,
    language: str = "auto",
    sentences: list[str] | None = None,
) -> StopwordResult:
    if not isinstance(tokens, (list, tuple)):
        raise TypeError("tokens must be a list of strings")
    tokens = [str(token) for token in tokens]

    options = options or StopwordOptions()
    detected = (
        detect_language(" ".join(tokens)).language if language == "auto" else language
    )
    if detected not in {"fa", "en", "mixed", "unknown"}:
        detected = "mixed"

    method = options.method
    custom = frozenset(
        word.casefold() for word in options.custom if word.strip()
    )
    general = general_stopwords(detected)
    domain = domain_stopwords(options.domain.value)

    warnings: list[str] = []
    unique_tokens = sorted(set(tokens))

    idf_result: IdfResult | None = None
    if method in {StopwordMethod.statistical, StopwordMethod.hybrid}:
        idf_result = _idf(tokens, sentences)
        if not idf_result.reliable:
            warnings.append(
                "Not enough sentences for a reliable IDF estimate; statistical filtering was skipped."
            )
        elif idf_result.source == "positional_windows":
            warnings.append(
                "IDF used positional windows because no sentence list was supplied; interpret the scores with care."
            )

    ml_probabilities: dict[str, float] = {}
    ml_meta: dict[str, Any] | None = None
    ml_available = False
    if method in {StopwordMethod.ml, StopwordMethod.hybrid} and unique_tokens:
        try:
            ml_probabilities, ml_meta = _ml_probabilities(unique_tokens)
            ml_available = True
        except Exception as exc:  # noqa: BLE001 - ML is optional at runtime
            warnings.append(
                f"ML stopword model unavailable ({exc}); dictionary filtering is used instead."
            )

    def statistical_flag(term: str) -> bool:
        if idf_result is None or not idf_result.reliable:
            return False
        idf_value = idf_result.values.get(term, 0.0)
        if idf_value <= options.idf_threshold:
            return True
        if options.min_frequency > 0:
            frequency = idf_result.document_frequency.get(term, 0)
            if idf_result.documents and frequency / idf_result.documents >= options.min_frequency:
                return True
        return False

    kept: list[str] = []
    removed: list[str] = []
    audit: list[dict[str, Any]] = []
    reason_counter: Counter[str] = Counter()
    negation_guarded = 0
    interrogative_guarded = 0
    short_token_fallbacks = 0

    for token in tokens:
        term = token.casefold()
        reasons: list[str] = []

        if method in {
            StopwordMethod.dictionary,
            StopwordMethod.domain,
            StopwordMethod.hybrid,
        } and term in general:
            reasons.append("dictionary")

        if (
            detected == "fa"
            and method
            in {
                StopwordMethod.dictionary,
                StopwordMethod.domain,
                StopwordMethod.hybrid,
            }
            and term in PERSIAN_VERB_PREFIXES
        ):
            reasons.append("verb_prefix")

        if method in {StopwordMethod.domain, StopwordMethod.hybrid} and term in domain:
            reasons.append("domain")

        if method in {StopwordMethod.statistical, StopwordMethod.hybrid} and statistical_flag(term):
            reasons.append("statistical")

        if method in {StopwordMethod.ml, StopwordMethod.hybrid}:
            if ml_available and ml_probabilities.get(token, 0.0) >= ML_THRESHOLD:
                reasons.append("ml")
            elif ml_available and len(term) <= 1 and term in general:
                # A single character leaves very little signal for a char
                # n-gram model, so one-letter function words ("و", "a") fall
                # back to the dictionary instead of being silently kept.
                reasons.append("short_token")
                short_token_fallbacks += 1
            elif method is StopwordMethod.ml and not ml_available and term in general:
                reasons.append("dictionary_fallback")

        if method is not StopwordMethod.none and term in custom:
            reasons.append("custom")

        guard_reasons: list[str] = []
        if reasons:
            if options.keep_negations and is_negation(token):
                guard_reasons.append("negation_guard")
                negation_guarded += 1
            if options.keep_interrogatives and is_interrogative(token):
                guard_reasons.append("interrogative_guard")
                interrogative_guarded += 1

        if reasons and not guard_reasons:
            removed.append(token)
            reason_counter.update(reasons)
            audit.append({"token": token, "removed": True, "reasons": reasons})
        else:
            kept.append(token)
            if guard_reasons:
                audit.append(
                    {
                        "token": token,
                        "removed": False,
                        "reasons": reasons + guard_reasons,
                    }
                )

    if method is StopwordMethod.none and custom:
        warnings.append("Custom stopwords are ignored when the method is 'none'.")
    if method is StopwordMethod.domain and options.domain.value != "general":
        warnings.append(
            "Domain stopword lists are generic and aggressive; review the removed tokens before using the output."
        )
    if method is StopwordMethod.hybrid:
        warnings.append(
            "Hybrid filtering removes a token if any component flags it; review the removed tokens."
        )
    if ml_meta is not None:
        warnings.append(
            "ML stopword detection is a classroom demonstration trained on silver labels; "
            f"its 5-fold CV accuracy ({ml_meta['cv_accuracy']}) is not a real-world benchmark."
        )
    if negation_guarded:
        warnings.append(
            f"Negation guard kept {negation_guarded} token occurrence(s); removing them would flip sentiment."
        )
    if interrogative_guarded:
        warnings.append(
            f"Interrogative guard kept {interrogative_guarded} token occurrence(s)."
        )
    if tokens and not kept:
        warnings.append("All tokens were removed; check the selected method and lists.")

    audit_truncated = len(audit) > 300
    if audit_truncated:
        audit = audit[:300]
        warnings.append("The audit was truncated to 300 entries.")

    top_removed = [
        {"term": term, "count": count}
        for term, count in Counter(token.casefold() for token in removed).most_common(10)
    ]

    stats: dict[str, Any] = {
        "tokens_before": len(tokens),
        "tokens_after": len(kept),
        "removed_count": len(removed),
        "removed_ratio": round(len(removed) / len(tokens), 4) if tokens else 0.0,
        "unique_before": len(set(tokens)),
        "unique_after": len(set(kept)),
        "top_removed": top_removed,
        "reasons": dict(reason_counter),
        "negation_guarded": negation_guarded,
        "interrogative_guarded": interrogative_guarded,
        "short_token_fallbacks": short_token_fallbacks,
        "method": method.value,
        "domain": options.domain.value,
        "language": detected,
        "custom_count": len(custom),
        "audit": audit,
        "audit_truncated": audit_truncated,
        "options": options.model_dump(mode="json"),
    }

    if idf_result is not None:
        rows = [
            {
                "term": term,
                "df": idf_result.document_frequency.get(term, 0),
                "idf": round(idf_result.values.get(term, 0.0), 4),
                "removed": statistical_flag(term),
            }
            for term in unique_tokens
        ]
        rows.sort(key=lambda row: (row["idf"], -row["df"], row["term"]))
        stats["idf"] = rows[:50]
        stats["idf_documents"] = idf_result.documents
        stats["idf_source"] = idf_result.source
        stats["idf_reliable"] = idf_result.reliable

    if ml_meta is not None:
        stats["ml"] = ml_meta

    return StopwordResult(
        tokens=kept,
        removed=removed,
        stats=stats,
        warnings=warnings,
        audit=audit,
    )
