"""HTTP routes for NLP Preprocessing Studio.

The routes are thin: validate the payload, call the core modules, and return
JSON-ready dictionaries.  All heavy logic lives in ``backend.app.core`` so the
same code is covered by the unit tests without HTTP.
"""
from __future__ import annotations

from typing import Any, Callable

from fastapi import APIRouter, HTTPException

from backend.app.api.schemas import (
    MAX_CORPUS_DOCUMENTS,
    MAX_TEXT_CHARACTERS,
    AnalyzeRequest,
    ClassifyRequest,
    CorpusRequest,
)
from backend.app.core.config import (
    ClassifierMethod,
    CleaningPreset,
    EnglishPos,
    EnglishStemmer,
    LanguageMode,
    MorphologyMethod,
    PipelineOptions,
    StopwordDomain,
    StopwordMethod,
    TokenizerMethod,
    VectorizerMethod,
    preset_cleaning,
)
from backend.app.core.pipeline import run_pipeline
from backend.app.resources.classification_data import dataset_summary, labelled_texts
from backend.app.resources.samples import SAMPLES, SENTENCE_CASES, list_samples

router = APIRouter(prefix="/api")


def _call(function: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
    """Map expected pipeline errors to a 400 instead of a stack trace."""
    try:
        return function(*args, **kwargs)
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def _choices(enum: Any) -> list[str]:
    return [member.value for member in enum]


@router.get("/samples", tags=["content"])
def samples() -> dict[str, Any]:
    """Bundled messy texts and sentence-boundary cases for the UI."""
    return {
        "samples": list_samples(),
        "sentence_cases": list(SENTENCE_CASES),
    }


@router.get("/options", tags=["content"])
def options() -> dict[str, Any]:
    """Defaults, presets, allowed values and limits for the controls."""
    # The UI edits the effective cleaning options, so expose the preset-resolved
    # values instead of the raw model defaults (which the preset overrides).
    defaults = PipelineOptions()
    defaults = defaults.model_copy(update={"cleaning": defaults.resolved_cleaning()})
    return {
        "defaults": defaults.model_dump(mode="json"),
        "presets": [
            {
                "name": preset.value,
                "cleaning": preset_cleaning(preset).model_dump(mode="json"),
            }
            for preset in CleaningPreset
        ],
        "choices": {
            "language": _choices(LanguageMode),
            "preset": _choices(CleaningPreset),
            "tokenizer": _choices(TokenizerMethod),
            "stopword_method": _choices(StopwordMethod),
            "stopword_domain": _choices(StopwordDomain),
            "morphology_method": _choices(MorphologyMethod),
            "english_stemmer": _choices(EnglishStemmer),
            "english_pos": _choices(EnglishPos),
            "vectorizer": _choices(VectorizerMethod),
            "classifier": _choices(ClassifierMethod),
        },
        "limits": {
            "text_characters": MAX_TEXT_CHARACTERS,
            "corpus_documents": MAX_CORPUS_DOCUMENTS,
        },
        "sample_count": len(SAMPLES),
        "dataset": dataset_summary(),
    }


@router.post("/analyze", tags=["analysis"])
def analyze(request: AnalyzeRequest) -> dict[str, Any]:
    """Run every stage on one text; sentences form the analysis corpus."""
    result = _call(
        run_pipeline,
        request.text,
        request.options,
        query=request.query,
        detail=request.detail,
        similarity_top_k=request.similarity_top_k,
        search_top_k=request.search_top_k,
        min_score=request.min_score,
    )
    return result.to_dict()


@router.post("/corpus", tags=["analysis"])
def corpus(request: CorpusRequest) -> dict[str, Any]:
    """Run several documents through the pipeline with optional labels."""
    texts = [document.text for document in request.documents]
    provided = [document.label for document in request.documents]
    labels = provided if all(label is not None for label in provided) else None

    result = _call(
        run_pipeline,
        texts,
        request.options,
        query=request.query,
        labels=labels,
        detail=request.detail,
        similarity_top_k=request.similarity_top_k,
        search_top_k=request.search_top_k,
        min_score=request.min_score,
    )
    payload = result.to_dict()

    for document, source in zip(payload["documents"], request.documents):
        document["id"] = source.id
        document["title"] = source.title

    if labels is None and any(label is not None for label in provided):
        payload["warnings"].append(
            "Labels were ignored because not every document has one."
        )
    return payload


@router.post("/classify", tags=["analysis"])
def classify(request: ClassifyRequest) -> dict[str, Any]:
    """Train and evaluate the classifier on the bundled classroom dataset."""
    items = labelled_texts(request.language)
    options = request.options.model_copy(
        update={"language": LanguageMode(request.language)}
    )
    result = _call(
        run_pipeline,
        [item.text for item in items],
        options,
        labels=[item.label for item in items],
        detail=False,
    )
    payload = result.to_dict()
    return {
        "dataset": {
            "language": request.language,
            "summary": dataset_summary(),
            "items": [item.to_dict() for item in items],
        },
        "classification": payload["classification"],
        "documents": [
            {
                "index": document["index"],
                "text": document["original"],
                "label": document["label"],
                "language": document["language"],
                "tokens": document["tokens"],
            }
            for document in payload["documents"]
        ],
        "stats": payload["stats"],
        "warnings": payload["warnings"],
        "timings_ms": payload["timings_ms"],
    }
