"""Classification tests on the bundled toy dataset and synthetic cases."""
from collections import Counter

import pytest
from pydantic import ValidationError

from backend.app.core.classification import run_classification
from backend.app.core.config import (
    ClassifierMethod,
    ClassifierOptions,
    MorphologyOptions,
    StopwordOptions,
    TokenizationOptions,
    VectorizationOptions,
    VectorizerMethod,
)
from backend.app.core.stages.morphology import apply_morphology
from backend.app.core.stages.stopwords import filter_stopwords
from backend.app.core.stages.tokenization import tokenize_text
from backend.app.resources.classification_data import (
    dataset_summary,
    label_counts,
    labelled_texts,
)


def _prepare(language: str) -> tuple[list[list[str]], list[str]]:
    items = labelled_texts(language)
    documents: list[list[str]] = []
    for item in items:
        tokens = tokenize_text(
            item.text, TokenizationOptions(), language=language
        ).tokens
        tokens = filter_stopwords(
            tokens, StopwordOptions(), language=language
        ).tokens
        tokens = apply_morphology(
            tokens, MorphologyOptions(), language=language
        ).tokens
        documents.append(tokens)
    return documents, [item.label for item in items]


def test_dataset_resource_is_balanced() -> None:
    assert len(labelled_texts("fa")) == 60
    assert len(labelled_texts("en")) == 60
    assert label_counts("fa") == {"positive": 30, "negative": 30}
    assert label_counts("en") == {"positive": 30, "negative": 30}
    summary = dataset_summary()
    assert summary[0]["total"] == 60
    assert "Overall" in labelled_texts("en")[0].text
    assert "در مجموع" in labelled_texts("fa")[0].text


def test_english_classification_demo() -> None:
    documents, labels = _prepare("en")
    result = run_classification(documents, labels)

    assert result.metrics["test_accuracy"] >= 0.8
    assert result.metrics["macro_f1"] >= 0.8
    assert result.labels == ["negative", "positive"]
    assert len(result.predictions) == result.stats["test_size"]
    assert len(result.per_class) == 2
    assert sum(row["support"] for row in result.per_class) == result.stats["test_size"]
    assert any(
        term["term"] in {"pleasant", "satisfied", "worthwhile"}
        for term in result.feature_importance
    )
    assert any("small dataset" in warning for warning in result.warnings)


def test_persian_classification_demo() -> None:
    documents, labels = _prepare("fa")
    result = run_classification(documents, labels)

    assert result.metrics["test_accuracy"] >= 0.8
    assert result.metrics["macro_f1"] >= 0.8
    assert result.stats["class_distribution"] == {"positive": 30, "negative": 30}
    assert any(
        term["term"] in {"خوشایند", "راضی", "ارزشمند"}
        for term in result.feature_importance
    )


def test_bow_classification() -> None:
    documents, labels = _prepare("en")
    result = run_classification(
        documents,
        labels,
        vectorization=VectorizationOptions(
            method=VectorizerMethod.bow, ngram_min=1, ngram_max=1
        ),
    )
    assert result.stats["vectorization"]["method"] == "bow"
    assert result.metrics["test_accuracy"] >= 0.9


def test_naive_bayes_has_no_feature_weights() -> None:
    documents, labels = _prepare("en")
    result = run_classification(
        documents,
        labels,
        ClassifierOptions(classifier=ClassifierMethod.naive_bayes),
    )
    assert result.stats["classifier"] == "MultinomialNB"
    assert result.feature_importance == []
    assert any("only for logistic regression" in warning for warning in result.warnings)
    assert any("class_weight" in warning for warning in result.warnings)


def test_predictions_and_confusion_matrix_are_consistent() -> None:
    documents, labels = _prepare("fa")
    result = run_classification(documents, labels)

    matrix = result.confusion_matrix
    assert len(matrix) == 2
    assert sum(sum(row) for row in matrix) == result.stats["test_size"]
    correct = matrix[0][0] + matrix[1][1]
    assert correct / result.stats["test_size"] == pytest.approx(
        result.metrics["test_accuracy"], abs=1e-3
    )
    assert all(-1e-9 <= row["confidence"] <= 1.0 for row in result.predictions)
    assert len({row["index"] for row in result.predictions}) == len(result.predictions)


def test_result_is_deterministic() -> None:
    documents, labels = _prepare("en")
    first = run_classification(documents, labels)
    second = run_classification(documents, labels)
    assert first.metrics == second.metrics
    assert first.predictions == second.predictions


def test_class_weight_none_is_recorded() -> None:
    documents, labels = _prepare("en")
    result = run_classification(
        documents,
        labels,
        ClassifierOptions(class_weight="none"),
    )
    assert result.stats["class_weight"] == "none"


def test_cv_folds_are_reduced_for_small_classes() -> None:
    documents = [["good", "item"]] * 6 + [["bad", "item"]] * 6
    labels = ["positive"] * 6 + ["negative"] * 6
    result = run_classification(
        documents,
        labels,
        ClassifierOptions(cv_folds=10),
        VectorizationOptions(method=VectorizerMethod.bow, ngram_min=1, ngram_max=1),
    )
    assert result.stats["cv"]["folds"] == 6
    assert any("reduced from 10 to 6" in warning for warning in result.warnings)


def test_invalid_inputs() -> None:
    with pytest.raises(ValueError):
        run_classification([["good"]], ["positive"])
    with pytest.raises(ValueError):
        run_classification([["good"], ["bad"], ["good"], ["bad"]], ["positive"] * 4)
    with pytest.raises(ValueError):
        run_classification(
            [["good"], ["bad"], ["good"], ["good"], ["good"], ["good"]],
            ["positive", "negative", "positive", "positive", "positive", "positive"],
        )
    with pytest.raises(TypeError):
        run_classification("good", ["positive"])  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        run_classification([["good"], ["bad"], ["good"], "bad"], [  # type: ignore[list-item]
            "positive",
            "negative",
            "positive",
            "negative",
        ])
    with pytest.raises(ValueError):
        run_classification(
            [[], [], [], []],
            ["positive", "negative", "positive", "negative"],
        )


def test_options_validation() -> None:
    with pytest.raises(ValidationError):
        ClassifierOptions(test_size=0.05)
    with pytest.raises(ValidationError):
        ClassifierOptions(cv_folds=1)
    with pytest.raises(ValidationError):
        ClassifierOptions(classifier="unknown")
