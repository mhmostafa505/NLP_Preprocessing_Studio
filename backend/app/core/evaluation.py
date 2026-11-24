"""Small evaluation helpers shared by the tests and the reporting scripts."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
GOLD_DIR = PROJECT_ROOT / "data" / "gold"


def token_metrics(predicted: list[str], gold: list[str]) -> dict[str, float | int]:
    """Multiset precision/recall/F1 for token sequences.

    A multiset comparison is the standard token-level measure: repeated tokens
    are counted, order is ignored, and a missing duplicate hurts recall.
    """
    predicted_counts = Counter(predicted)
    gold_counts = Counter(gold)
    overlap = sum((predicted_counts & gold_counts).values())

    precision = overlap / len(predicted) if predicted else 0.0
    recall = overlap / len(gold) if gold else 0.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall
        else 0.0
    )
    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "overlap": overlap,
        "predicted": len(predicted),
        "gold": len(gold),
    }


def token_f1(predicted: list[str], gold: list[str]) -> float:
    return float(token_metrics(predicted, gold)["f1"])


def load_jsonl(path: str | Path) -> list[dict]:
    file_path = Path(path)
    with file_path.open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def load_tokenization_gold(path: str | Path | None = None) -> list[dict]:
    return load_jsonl(path or (GOLD_DIR / "tokenization.jsonl"))
