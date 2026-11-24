# NLP Preprocessing Studio

A Persian + English NLP preprocessing pipeline lab: cleaning, normalization,
tokenization, stopword filtering, stemming/lemmatization, text representation,
cosine search and a small classification benchmark.

> Status: under active development. The README will be completed in the final
> step with screenshots, architecture, results and usage details.

## Stack

- Python 3.12, FastAPI, Hazm, NLTK, scikit-learn
- React, Vite, Tailwind CSS

## Quick start (Windows)

```powershell
.\setup.ps1
.\.venv\Scripts\python.exe run.py
```

Then open http://127.0.0.1:8000

## Development

```powershell
# backend
.\.venv\Scripts\python.exe run.py

# frontend (separate terminal)
cd frontend
npm install
npm run dev
```

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest
```
