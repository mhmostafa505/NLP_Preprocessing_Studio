"""Shared response types for pipeline stages and complete runs."""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class StageResult(BaseModel):
    """One station of the pipeline.

    The same shape is used for every stage so the frontend can render a generic
    stage panel, and the JSON audit is uniform.
    """

    model_config = ConfigDict(extra="forbid")

    id: str
    title: str
    description: str = ""
    text: str = ""
    tokens: list[str] | None = None
    stats: dict[str, Any] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
    duration_ms: float = 0.0
    changed: bool = False


class PipelineResult(BaseModel):
    """Complete analysis response (filled in later steps)."""

    model_config = ConfigDict(extra="forbid")

    text: str
    language: str
    stages: list[StageResult] = Field(default_factory=list)
    metrics: dict[str, Any] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
    duration_ms: float = 0.0
