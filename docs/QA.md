# Manual QA log

Automated checks live in `backend/tests` (253 pytest tests) and in the frontend
typecheck/build. This page records the manual checks performed on the finished
build, so a reviewer can repeat them.

Environment: Windows 11, Python 3.12.0, Node 24.8.0, Chrome headless (CDP) at
1440 × 1100 and at a true 390 px viewport.

## Backend

- [x] `GET /api/health` and its `/health` alias return `status: ok`, version,
      `frontend_built` and the warm-up state.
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
- [x] `pytest` passes: 253 tests, including tag-safe casefolding and
      tokenization, emoji edge trimming, Persian verb-prefix stopwords,
      per-stage token snapshots and exact document × term weights.

## Frontend, desktop

- [x] **How to use** opens the guide from the top bar and the Options footer;
      the guide lists the workflow and all seven stage summaries. There is no
      dismissible onboarding card to hide the work area.
- [x] The guide modal lists the five-step workflow and all seven stage
      summaries; it scrolls, closes with Escape, the X or **Got it**, and does
      not expose horizontal overflow.
- [x] One horizontal stage stepper replaces the left rail. All seven stages are
      reachable, the active chip uses its stage colour, and a hairline separates
      Classifier.
- [x] **Options** opens the active stage's settings as a right drawer on desktop;
      Apply & analyze, reset, close and the guide link all work without losing
      the current result.
- [x] Typography is consistent: Instrument Sans for chrome, labels, headings and
      stat values; IBM Plex Mono only for token/term data.
- [x] Cleaning: sample picker, diff view, four primary stats, a noise-chip row,
      per-step table, preset changes.
- [x] Normalization: level sections, character diff, protected words.
- [x] Tokenization: sentence/token tables, tokenizer comparison, chunking.
- [x] Stopwords: method/domain controls, guards, per-token audit, removal stats.
- [x] Morphology: English and Persian comparisons, protected terms, no crash
      when one language has no tokens.
- [x] Tokenization and Stopwords each show their own snapshot of the token
      stream, so a late-stage filter cannot make an earlier stage look empty.
- [x] Vectors: top terms with IDF for TF-IDF, an exact document × term heatmap
      (true matrix weights, not per-document top-five guesses), one-document
      vector view, pairwise similarity, query search, empty states, no
      horizontal overflow at 1440 px.
- [x] Classifier: language toggle, dataset panel, metrics, confusion matrix,
      coefficients, re-run, disabled run on empty text.
- [x] Corpus mode: Text/Corpus switch, three example documents, add/remove
      rows, the `Inspect` document picker, all per-text stages, and Vectors
      showing the three document titles.
- [x] A corpus run reports `corpus 3 texts`, collapses the editor, and exposes
      the picker with all three titles; Vectors switches from sentences to texts.
- [x] The corpus editor collapses after a successful run and expands again for
      editing; adding a blank row does not mark the run stale.
- [x] The status line reports language, corpus size, duration, tokens and the
      warning count; warnings are visible in the layout.
- [x] Keyboard focus reaches the stepper, source controls, options drawer and
      actions.

## Frontend, themes

- [x] Dark is the default; the sun button switches to light, the moon switches
      back, and the choice survives a reload.
- [x] The theme is applied before the app mounts (inline head script), avoiding
      a dark flash on a saved light theme.
- [x] Light mode checked on cleaning, normalization, tokenization, stopwords,
      morphology, vectors and classifier: notes, diffs, removed chips, heatmap,
      confusion matrix and yellow/pink text all stay readable.
- [x] The guide, options drawer and corpus editor were also checked in light
      mode, including at 390 px.

## Frontend, mobile (390 px)

- [x] Header fits: four-bar mark plus `NLP`, language switch, Options icon,
      theme toggle and the compact **Run** button.
- [x] The status line wraps without clipping.
- [x] The stage stepper scrolls horizontally; active and short labels stay
      readable, and stage actions wrap.
- [x] Options opens as a 94vw drawer; its header, scrolling settings and sticky
      Apply footer all fit, and the guide link at the bottom works.
- [x] The guide modal fits the viewport, scrolls internally and closes cleanly.
- [x] Corpus editor rows and footer wrap without horizontal overflow; the
      document picker wraps below the status line.
- [x] Wide tables scroll inside their panel, not the page. Page width equals the
      390 px viewport in corpus mode and with the guide open.

## Build and serving

- [x] `npm run typecheck` passes.
- [x] `npm run build` passes; bundle ≈ 258 kB JS (≈ 77 kB gzip) and ≈ 35 kB CSS.
- [x] `python run.py` serves the built SPA and the API on one port.
- [x] `NLP_WARMUP=0` starts without loading Hazm/WordNet/ML models.

## Known gaps

- The corpus editor is capped at 20 documents (the API accepts 100) and does not
  edit labels. Classification from a labelled corpus is API-only; the classifier
  tab uses the bundled dataset.
- Persian morphology quality depends on Hazm and on the small rule set; the
  interface shows per-token results rather than claiming accuracy.
- The classifier dataset is a teaching aid, not a benchmark (see the README).
