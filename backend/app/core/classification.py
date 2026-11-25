"""Stage 8 (analysis): supervised text classification with scikit-learn.

The goal is a *credible demonstration*, not a leaderboard entry:

* one stratified train/test split with a fixed seed;
* the vectorizer is fitted **inside** a pipeline, so the test split never
  influences the vocabulary or the IDF weights;
* a second estimate comes from stratified cross-validation, which refits the
  whole pipeline in every fold;
* the bundled dataset is tiny and hand-written, and every result says so.

Two classic text classifiers are available: logistic regression (default) and
multinomial naive Bayes.  Feature weights are shown for logistic regression,
because they are directly interpretable as per-class word evidence.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from backend.app.core.config import (
    ClassifierMethod,
    ClassifierOptions,
    VectorizationOptions,
)
from backend.app.core.representation import build_vectorizer


@dataclass
class ClassificationResult:
    labels: list[str]
    metrics: dict[str, Any]
    per_class: list[dict[str, Any]]
    confusion_matrix: list[list[int]]
    predictions: list[dict[str, Any]]
    feature_importance: list[dict[str, Any]]
    stats: dict[str, Any]
    warnings: list[str] = field(default_factory=list)


def _validate_input(
    documents: list[list[str]],
    labels: list[str],
) -> tuple[list[list[str]], list[str], Counter[str]]:
    if not isinstance(documents, (list, tuple)) or not isinstance(labels, (list, tuple)):
        raise TypeError("documents and labels must be lists")
    if len(documents) != len(labels):
        raise ValueError("documents and labels must have the same length")
    if len(documents) < 4:
        raise ValueError("at least four labelled documents are required")

    prepared: list[list[str]] = []
    for index, document in enumerate(documents):
        if isinstance(document, str):
            raise TypeError(
                "each document must be a list of tokens, "
                f"but document {index} is a string"
            )
        if not isinstance(document, (list, tuple)):
            raise TypeError(f"document {index} must be a list of tokens")
        prepared.append([str(token) for token in document])

    prepared_labels = [str(label) for label in labels]
    counts: Counter[str] = Counter(prepared_labels)
    if len(counts) < 2:
        raise ValueError("at least two classes are required")
    if min(counts.values()) < 2:
        raise ValueError("each class needs at least two examples")

    return prepared, prepared_labels, counts


def _feature_importance(
    pipeline: Any,
    vocabulary_size: int,
    limit: int = 10,
) -> tuple[list[dict[str, Any]], str | None]:
    model = pipeline.named_steps["classifier"]
    vectorizer = pipeline.named_steps["vectorizer"]

    if not hasattr(model, "coef_"):
        return [], "Feature weights are shown only for logistic regression."

    names = [str(name) for name in vectorizer.get_feature_names_out()]
    if not names or vocabulary_size == 0:
        return [], None

    coefficients = np.asarray(model.coef_)
    classes = [str(label) for label in model.classes_]
    rows: list[dict[str, Any]] = []

    if coefficients.shape[0] == 1:
        # Binary logistic regression: coef_[0] points towards classes_[1].
        for sign, label in ((1.0, classes[1]), (-1.0, classes[0])):
            weights = sign * coefficients[0]
            order = np.argsort(-weights, kind="stable")[:limit]
            rows.extend(
                {
                    "label": label,
                    "term": names[index],
                    "weight": round(float(weights[index]), 4),
                }
                for index in order
            )
    else:
        for row_index, label in enumerate(classes):
            weights = coefficients[row_index]
            order = np.argsort(-weights, kind="stable")[:limit]
            rows.extend(
                {
                    "label": label,
                    "term": names[index],
                    "weight": round(float(weights[index]), 4),
                }
                for index in order
            )

    return rows, None


def run_classification(
    documents: list[list[str]],
    labels: list[str],
    options: ClassifierOptions | None = None,
    vectorization: VectorizationOptions | None = None,
) -> ClassificationResult:
    """Train, evaluate and explain a small text classifier.

    ``documents`` must already be tokenized by the pipeline.  The vectorizer is
    created here so that every fold and the final model use the same settings.
    """
    documents, labels, counts = _validate_input(documents, labels)
    options = options or ClassifierOptions()
    vectorization = vectorization or VectorizationOptions()

    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import (
        accuracy_score,
        classification_report,
        confusion_matrix,
        f1_score,
        precision_score,
        recall_score,
    )
    from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
    from sklearn.naive_bayes import MultinomialNB
    from sklearn.pipeline import Pipeline

    warnings: list[str] = []
    sample_count = len(documents)

    indices = np.arange(sample_count)
    try:
        train_indices, test_indices = train_test_split(
            indices,
            test_size=options.test_size,
            random_state=options.random_state,
            stratify=labels,
        )
    except ValueError as exc:
        raise ValueError(f"could not create a stratified split: {exc}") from exc

    x_train = [documents[int(index)] for index in train_indices]
    y_train = [labels[int(index)] for index in train_indices]
    x_test = [documents[int(index)] for index in test_indices]
    y_test = [labels[int(index)] for index in test_indices]

    if options.classifier is ClassifierMethod.logistic_regression:
        classifier: Any = LogisticRegression(
            max_iter=1000,
            class_weight="balanced" if options.class_weight == "balanced" else None,
            random_state=options.random_state,
        )
        classifier_label = "LogisticRegression"
    else:
        classifier = MultinomialNB()
        classifier_label = "MultinomialNB"

    pipeline = Pipeline(
        [
            ("vectorizer", build_vectorizer(vectorization)),
            ("classifier", classifier),
        ]
    )

    try:
        pipeline.fit(x_train, y_train)
    except ValueError as exc:
        raise ValueError(
            f"the classifier could not be trained; check that the documents contain tokens ({exc})"
        ) from exc

    predictions_raw = pipeline.predict(x_test)
    probabilities = None
    if hasattr(pipeline, "predict_proba"):
        try:
            probabilities = pipeline.predict_proba(x_test)
        except Exception:  # noqa: BLE001 - probability output is optional
            probabilities = None

    class_order = [str(label) for label in pipeline.named_steps["classifier"].classes_]
    predictions: list[dict[str, Any]] = []
    for position, index in enumerate(test_indices):
        predicted = str(predictions_raw[position])
        confidence = (
            round(float(np.max(probabilities[position])), 4)
            if probabilities is not None
            else None
        )
        predictions.append(
            {
                "index": int(index),
                "true": labels[int(index)],
                "predicted": predicted,
                "correct": predicted == labels[int(index)],
                "confidence": confidence,
            }
        )
    predictions.sort(key=lambda row: row["index"])

    accuracy = float(accuracy_score(y_test, predictions_raw))
    macro_precision = float(
        precision_score(y_test, predictions_raw, average="macro", zero_division=0)
    )
    macro_recall = float(
        recall_score(y_test, predictions_raw, average="macro", zero_division=0)
    )
    macro_f1 = float(
        f1_score(y_test, predictions_raw, average="macro", zero_division=0)
    )
    weighted_f1 = float(
        f1_score(y_test, predictions_raw, average="weighted", zero_division=0)
    )

    report = classification_report(
        y_test,
        predictions_raw,
        labels=class_order,
        output_dict=True,
        zero_division=0,
    )
    per_class = [
        {
            "label": label,
            "precision": round(float(report[label]["precision"]), 4),
            "recall": round(float(report[label]["recall"]), 4),
            "f1": round(float(report[label]["f1-score"]), 4),
            "support": int(report[label]["support"]),
        }
        for label in class_order
    ]
    matrix = confusion_matrix(y_test, predictions_raw, labels=class_order).tolist()

    min_class_count = min(counts.values())
    cv_folds = options.cv_folds
    cv_stats: dict[str, Any] | None = None
    if min_class_count < 2:
        warnings.append(
            "Cross-validation was skipped because a class has fewer than two examples."
        )
    else:
        if min_class_count < cv_folds:
            warnings.append(
                f"cv_folds was reduced from {cv_folds} to {min_class_count} "
                "because of the smallest class size."
            )
            cv_folds = min_class_count
        try:
            folds = StratifiedKFold(
                n_splits=cv_folds,
                shuffle=True,
                random_state=options.random_state,
            )
            scores = cross_val_score(
                pipeline, documents, labels, cv=folds, scoring="accuracy"
            )
            cv_stats = {
                "folds": cv_folds,
                "mean_accuracy": round(float(scores.mean()), 4),
                "std_accuracy": round(float(scores.std()), 4),
                "scores": [round(float(score), 4) for score in scores],
            }
        except Exception as exc:  # noqa: BLE001 - CV is context, not the main result
            warnings.append(f"Cross-validation was skipped ({exc}).")

    feature_rows, feature_note = _feature_importance(
        pipeline, vocabulary_size=len(pipeline.named_steps["vectorizer"].get_feature_names_out())
    )
    if feature_note:
        warnings.append(feature_note)
    if options.classifier is ClassifierMethod.naive_bayes and options.class_weight != "none":
        warnings.append("MultinomialNB does not support class_weight; the setting was ignored.")

    test_count = len(test_indices)
    if sample_count < 500:
        warnings.append(
            f"This is a small dataset ({sample_count} examples); the metrics are a "
            "classroom demonstration, not a benchmark."
        )
    if test_count < 10:
        warnings.append(
            f"The test split has only {test_count} example(s); a single split is noisy."
        )
    if accuracy == 1.0:
        warnings.append(
            "Perfect test accuracy on a tiny dataset usually means the task is easy; "
            "it is not evidence that the model generalises."
        )
    if max(counts.values()) / min(counts.values()) > 1.25:
        warnings.append(
            "The classes are imbalanced; inspect per-class precision and recall rather than accuracy alone."
        )

    metrics = {
        "test_accuracy": round(accuracy, 4),
        "macro_precision": round(macro_precision, 4),
        "macro_recall": round(macro_recall, 4),
        "macro_f1": round(macro_f1, 4),
        "weighted_f1": round(weighted_f1, 4),
        "train_accuracy": round(
            float(accuracy_score(y_train, pipeline.predict(x_train))), 4
        ),
    }

    stats: dict[str, Any] = {
        "documents": sample_count,
        "train_size": len(train_indices),
        "test_size": test_count,
        "classes": class_order,
        "class_distribution": dict(counts),
        "classifier": classifier_label,
        "class_weight": options.class_weight,
        "vectorization": {
            "method": vectorization.method.value,
            "ngram_range": [vectorization.ngram_min, vectorization.ngram_max],
            "min_df": vectorization.min_df,
            "max_features": vectorization.max_features,
            "binary": vectorization.binary,
            "sublinear_tf": vectorization.sublinear_tf,
        },
        "vocabulary_size": len(
            pipeline.named_steps["vectorizer"].get_feature_names_out()
        ),
        "split": {
            "test_size": options.test_size,
            "random_state": options.random_state,
            "stratified": True,
        },
        "cv": cv_stats,
        "note": (
            "The vectorizer and classifier are fitted inside one pipeline on the "
            "training split only; cross-validation refits both in every fold."
        ),
        "options": options.model_dump(mode="json"),
    }

    return ClassificationResult(
        labels=class_order,
        metrics=metrics,
        per_class=per_class,
        confusion_matrix=matrix,
        predictions=predictions,
        feature_importance=feature_rows,
        stats=stats,
        warnings=warnings,
    )
