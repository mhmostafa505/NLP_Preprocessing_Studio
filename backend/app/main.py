"""FastAPI entry point for NLP Preprocessing Studio.

The API exposes the bundled content (samples, options, dataset summary) and
three analysis endpoints: one text, a corpus, and the classification demo.
Expensive optional backends (Hazm, WordNet, the ML stopword model) are warmed
up once in a background thread so the first real request is fast.

Set ``NLP_WARMUP=0`` to skip the warm-up, for example in tests.
"""
from __future__ import annotations

import os
import threading
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.app.api.routes import router
from backend.app.core.pipeline import warm_up

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIST = PROJECT_ROOT / "frontend" / "dist"


def _warmup_worker(target: FastAPI) -> None:
    try:
        status = warm_up()
        target.state.warmup = {"status": "ready", **status}
    except Exception as exc:  # noqa: BLE001 - the app must still start
        target.state.warmup = {"status": "failed", "error": str(exc)}


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    if os.environ.get("NLP_WARMUP", "1") == "0":
        app.state.warmup = {"status": "skipped"}
    else:
        app.state.warmup = {"status": "running"}
        threading.Thread(
            target=_warmup_worker,
            args=(app,),
            daemon=True,
            name="nlp-warmup",
        ).start()
    yield


app = FastAPI(
    title="NLP Preprocessing Studio",
    version="0.1.0",
    description=(
        "A Persian + English NLP preprocessing pipeline lab: cleaning, "
        "normalization, tokenization, stopwords, morphology and text analysis."
    ),
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/api/health", tags=["system"])
def health() -> dict[str, object]:
    """Liveness probe used by the launcher and the frontend."""
    warmup: Any = getattr(app.state, "warmup", {"status": "unknown"})
    return {
        "status": "ok",
        "version": app.version,
        "frontend_built": FRONTEND_DIST.exists(),
        "warmup": warmup,
    }


@app.get("/health", include_in_schema=False)
def health_alias() -> dict[str, object]:
    """Short alias for tools that probe ``/health`` instead of ``/api/health``."""
    return health()


# Mount the SPA last so it never shadows /api routes.
if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIST), html=True), name="frontend")
