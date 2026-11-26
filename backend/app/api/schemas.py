"""Request models for the HTTP API.

Validation lives here, not in the pipeline: the API is the boundary where a
malformed payload must become a clear 422 instead of an internal error.  The
stage options themselves are already strict Pydantic models with
``extra="forbid"``.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from backend.app.core.config import PipelineOptions

MAX_TEXT_CHARACTERS = 20_000
MAX_CORPUS_DOCUMENTS = 100


class AnalyzeRequest(BaseModel):
    """One text, every stage, plus sentence-level analysis."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(
        default="",
        max_length=MAX_TEXT_CHARACTERS,
        description="Raw text to preprocess. Empty text returns an empty analysis.",
    )
    options: PipelineOptions = Field(default_factory=PipelineOptions)
    query: str | None = Field(default=None, max_length=1_000)
    similarity_top_k: int = Field(default=5, ge=1, le=50)
    search_top_k: int = Field(default=5, ge=1, le=50)
    min_score: float = Field(default=0.0, ge=0.0, le=1.0)
    detail: bool = Field(
        default=True,
        description="Include tokenizer comparison tables and morphology examples.",
    )


class CorpusDocument(BaseModel):
    """One labelled document in a corpus request."""

    model_config = ConfigDict(extra="forbid")

    id: str | None = Field(default=None, max_length=100)
    title: str | None = Field(default=None, max_length=200)
    text: str = Field(min_length=1, max_length=MAX_TEXT_CHARACTERS)
    label: str | None = Field(default=None, max_length=100)


class CorpusRequest(BaseModel):
    """Several documents: similarity, search and optional classification."""

    model_config = ConfigDict(extra="forbid")

    documents: list[CorpusDocument] = Field(
        min_length=1, max_length=MAX_CORPUS_DOCUMENTS
    )
    options: PipelineOptions = Field(default_factory=PipelineOptions)
    query: str | None = Field(default=None, max_length=1_000)
    similarity_top_k: int = Field(default=5, ge=1, le=50)
    search_top_k: int = Field(default=5, ge=1, le=50)
    min_score: float = Field(default=0.0, ge=0.0, le=1.0)
    detail: bool = Field(default=False)


class ClassifyRequest(BaseModel):
    """Run the bundled classroom dataset through the full pipeline."""

    model_config = ConfigDict(extra="forbid")

    language: Literal["fa", "en"] = "en"
    options: PipelineOptions = Field(default_factory=PipelineOptions)
