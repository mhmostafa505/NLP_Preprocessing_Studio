"""One-command launcher for NLP Preprocessing Studio.

Usage:
    python run.py

The script starts the FastAPI backend and serves the built React app from
``frontend/dist`` when it exists. During frontend development, run Vite
separately (``npm run dev`` in ``frontend/``); its proxy forwards ``/api`` to
this server.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import uvicorn

ROOT = Path(__file__).resolve().parent


def main() -> None:
    # Make ``backend.app`` importable regardless of where the script is called from.
    os.chdir(ROOT)
    sys.path.insert(0, str(ROOT))

    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    dist = ROOT / "frontend" / "dist"

    print("NLP Preprocessing Studio")
    print(f"  API docs : http://{host}:{port}/api/docs")
    if dist.exists():
        print(f"  App      : http://{host}:{port}/")
    else:
        print("  Frontend : not built yet")
        print("             cd frontend && npm install && npm run build")

    uvicorn.run("backend.app.main:app", host=host, port=port, reload=False)


if __name__ == "__main__":
    main()
