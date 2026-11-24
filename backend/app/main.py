"""FastAPI entry point for NLP Preprocessing Studio.

Step 1 only exposes a health check and, when a production build exists, serves
the React application from ``frontend/dist``. Pipeline routes are added in
later steps.
"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIST = PROJECT_ROOT / "frontend" / "dist"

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


@app.get("/api/health", tags=["system"])
def health() -> dict[str, object]:
    """Liveness probe used by the launcher and the frontend."""
    return {
        "status": "ok",
        "version": app.version,
        "frontend_built": FRONTEND_DIST.exists(),
    }


# Mount the SPA last so it never shadows /api routes.
if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIST), html=True), name="frontend")
