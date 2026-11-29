# Manual QA log

Automated checks live in `backend/tests` (241 pytest tests) and in the frontend
typecheck/build. This page records the manual checks performed on the finished
build, so a reviewer can repeat them.

Environment: Windows 11, Python 3.12.0, Node 24.8.0, Chrome headless (CDP) at
1440 × 1100 and at a true 390 px viewport.

## Backend

- [x] `GET /api/health` returns `status: ok`, version, `frontend_built` and the
      warm-up state.
- [x] `GET /api/samples` returns 12 samples and 10 sentence cases.
- [x] `GET /api/options` returns defaults, six presets, all choice lists, limits
      and the dataset summary.
- [x] `POST /api/analyze` with Persian, English and mixed text returns all six
      stage summaries, tokens, vectorization, similarity and search.
- [x] Empty text returns an empty analysis instead of an error.
- [x] An unknown option is rejected with a validation error (`extra="forbid"`).
- [x] `POST /api/corpus` accepts multiple documents; labels are used when every
      document has one and ignored with a warning otherwise.
- [x] `POST /api/classify` trains both languages and both classifier choices.
- [x] `pytest` passes: 241 tests.

## Frontend, desktop

- [x] Cleaning: sample picker, diff view, per-step table, preset changes.
- [x] Normalization: level sections, character diff, protected words.
- [x] Tokenization: sentence/token tables, tokenizer comparison, chunking.
- [x] Stopwords: method/domain controls, guards, per-token audit, removal stats.
- [x] Morphology: English and Persian comparisons, protected terms, no crash
      when one language has no tokens.
- [x] Vectors: top terms, heatmap, pairwise similarity, query search, empty
      states, no horizontal overflow at 1440 px.
- [x] Classifier: language toggle, dataset panel, metrics, confusion matrix,
      coefficients, re-run, disabled run on empty text.
- [x] The source card stays pinned while stages scroll; warnings are visible in
      the layout.
- [x] Keyboard focus reaches the stage rail, source controls, inspector controls
      and actions.

## Frontend, mobile (390 px)

- [x] Header fits: wordmark, language switch, preset, Analyze.
- [x] Status line wraps without clipping.
- [x] Stage tabs scroll horizontally; stage actions wrap.
- [x] Inspector opens as a drawer and closes without losing results.
- [x] Wide tables scroll inside their panel, not the page.

## Build and serving

- [x] `npm run typecheck` passes.
- [x] `npm run build` passes; bundle ≈ 244 kB JS (≈ 73 kB gzip) and ≈ 33 kB CSS.
- [x] `python run.py` serves the built SPA and the API on one port.
- [x] `NLP_WARMUP=0` starts without loading Hazm/WordNet/ML models.

## Known gaps

- Dark theme only; no light theme ships.
- The multi-document `/api/corpus` endpoint is available but not exposed as a
  separate screen; the UI uses one text with sentences as documents.
- Persian morphology quality depends on Hazm and on the small rule set; the
  interface shows per-token results rather than claiming accuracy.
- The classifier dataset is a teaching aid, not a benchmark (see the README).
