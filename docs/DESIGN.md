# UI design specification — NLP Preprocessing Studio

Step 12 checkpoint. No frontend code is written until this document is agreed.
The goal is a **lab instrument**, not a marketing page and not a generic
"AI dashboard".

## 1. Product framing

The app is a workbench for one question: *what does each preprocessing decision
do to this text?* The user keeps one text in view, moves through six numbered
stages, and sees the evidence at every step. The interface should feel closer to
a profiler or a debugger than to a chat product.

Three principles:

1. **Text first.** The source text and its transformations are always the
   largest things on screen. Chrome stays quiet.
2. **Show the decision.** Every stage exposes what changed, why, and what was
   lost. Warnings are part of the layout, not a toast.
3. **Honest labels.** Lexical similarity is called lexical. The classifier is
   called a classroom demo in the interface itself, not only in the README.

## 2. Visual direction

Dark by default. One restrained accent. Flat surfaces, thin borders, no
decorative gradients. The Persian content is typeset properly; Persian is not
an afterthought squeezed into an English UI.

### Tokens

| Token | Value | Use |
| --- | --- | --- |
| `--bg` | `#0d1014` | page background |
| `--surface` | `#13171d` | cards, rail |
| `--surface-2` | `#181d25` | inputs, hover, active stage |
| `--border` | `#242b35` | default separators |
| `--border-strong` | `#323b48` | focused/selected borders |
| `--text` | `#e7ebf0` | primary text |
| `--muted` | `#98a3b3` | secondary text, labels |
| `--faint` | `#6b7787` | timestamps, hints |
| `--accent` | `#5fb3a1` | active stage, primary action, focus |
| `--accent-weak` | `rgba(95,179,161,0.12)` | active background |
| `--warn` | `#d9a05b` | caveats, guards |
| `--danger` | `#d97b7b` | errors, removed text |
| `--add-bg` | `rgba(111,174,138,0.14)` | diff additions |
| `--remove-bg` | `rgba(201,123,123,0.14)` | diff removals |

- Type: system UI stack for chrome (`-apple-system, "Segoe UI", …`),
  **Vazirmatn** for Persian content, `ui-monospace` for tokens, numbers and
  timings.
- Base size 13px; content text 15px; labels 11px uppercase with `0.06em`
  tracking. Line height 1.55 for prose, 1.3 for tables.
- Spacing on a 4px grid: 8 / 12 / 16 / 24 / 32.
- Radius: 6px cards, 4px inputs, 999px only for status pills.
- Borders do the structural work; shadows are limited to popovers
  (`0 12px 32px rgba(0,0,0,0.35)`).
- Motion: 120ms ease for hover/focus, 150ms fade when the stage changes. No
  spring, no bounce, no animated gradients. Respect
  `prefers-reduced-motion`.

### Anti-patterns (explicitly banned)

No gradient hero, no glassmorphism, no purple/blue "AI" palette, no three-card
feature row, no emoji as icons, no oversized rounded bubbles, no stock
illustrations, no "unlock the power of AI" copy, no fake charts with random
data.

## 3. Layout

### Desktop (≥ 1180px)

```
┌──────────────────────────────────────────────────────────────────────────┐
│  NLP Preprocessing Studio            Auto | FA | EN   Preset   [Analyze] │  56px
├────────────┬────────────────────────────────────────────┬────────────────┤
│ 01 Clean   │  Source text                        312 ch │  Cleaning      │
│ 02 Norm    │  ┌──────────────────────────────────────┐  │  options       │
│ 03 Token   │  │ textarea                             │  │  …             │
│ 04 Stop    │  └──────────────────────────────────────┘  │                │
│ 05 Morph   │  [sample ▾] [clear]        42 ms · 2 warn  │  Advanced ▸    │
│ 06 Vectors │  ────────────────────────────────────────  │                │
│ ─────────  │  Cleaned text            Diff | Cleaned    │                │
│ 07 Classify│  …stage output…                            │                │
└────────────┴────────────────────────────────────────────┴────────────────┘
```

- Top bar: wordmark left; language segmented control, preset select, and the
  primary **Analyze** button right. The button shows a small unrun-changes dot
  when options changed after the last run.
- Left rail (224px): numbered stage list. Each item shows the stage number, the
  name, and one live metric (`12 tok`, `3 rules`). Active item gets a 2px accent
  left rule and `--surface-2`. A divider separates the six course stages from
  **07 Classifier**, labelled "Applied demo".
- Center (fluid): a source card that can collapse to one line, then the active
  stage output. It scrolls independently of the rail.
- Right inspector (320px): options for the active stage only. Common controls
  are visible; advanced groups are collapsed. A "Reset to preset" link sits at
  the top. It scrolls independently.
- A thin status line under the source card: run duration, warning count,
  detected language. No permanent footer.

### Tablet / mobile (< 900px)

- Rail becomes a horizontally scrollable chip row under the top bar.
- Inspector becomes an **Options** drawer opened from a button next to the
  source card; it closes on run.
- Source card collapses by default after a successful run.

## 4. Stage screens

Every stage shares a header: number, title, one-sentence purpose, and an info
note where the method has a known limitation.

### 01 Cleaning

- Inline diff of source → cleaned (`diff` package), with a "Cleaned" toggle.
- Stat chips: characters, words, URLs, emails, mentions, hashtags, emoji, PII.
- Step list with `changed` badges; unchanged steps stay visible but muted.
- Amber notes for lost signal (emoji removed, numbers removed, punctuation
  removed after the sentence snapshot).
- Inspector: URL/email/mention policy, hashtag policy, emoji, numbers,
  punctuation, elongation, PII, invisible characters, whitespace.

### 02 Normalization

- Diff view, plus rule hits grouped by the four course levels (characters,
  spacing/ZWNJ, words, format). Each rule is a chip with a count.
- ZWNJ before/after counter; an optional "show ZWNJ" toggle renders a thin
  marker inside text so invisible characters become visible.
- Idempotence pill: **stable** / **unstable** with the warning text.
- Inspector: Unicode form, Arabic variants, digits, diacritics, tatweel, ZWNJ
  mode, spacing, colloquial map, protected words, casefold, contractions.

### 03 Tokenization

- Sentence list, numbered, each with its token count.
- Token chips with `dir="auto"`; punctuation kept only if the option is on.
- Comparison table: method, tokens, unique, time, sample. The active method row
  is highlighted; failed methods show their error inline.
- Chunk windows appear only when chunking is enabled.
- Inspector: method, sentence splitting, punctuation, minimum length, ZWNJ
  handling, chunk size/overlap.

### 04 Stopwords

- Two groups: **kept** tokens and **removed** tokens (struck through, muted).
  Hovering a removed token shows its reasons; a compact audit table lists all
  reasons.
- Guards are visible as amber pills: "negation guard kept 2", "interrogative
  guard kept 1".
- Top removed terms with counts.
- IDF table when the statistical method is active; unreliable estimates are
  labelled, not hidden.
- ML method shows its CV accuracy and the silver-label caveat in the panel.
- Inspector: method, domain list, custom words (chips input), negation and
  interrogative guards, IDF threshold, minimum frequency.

### 05 Morphology

- Changed pairs table: token → result, backend, reason. Unchanged tokens are
  summarized as a count, not a wall of rows.
- Backend comparison tabs:
  - Persian: Hazm lemma, Hazm stem, rules baseline.
  - English: Porter, Snowball, Lancaster, WordNet lemma.
- POS-effect table for English; protected terms list.
- Known failures are notes, not footnotes: `studies → studi`, `بیمارستان →
  بیمارس`, dictionary gaps.
- Inspector: method (none/stem/lemma), English stemmer, English POS, Persian
  backend, protected terms.

### 06 Vectors & search

- Stats: documents, vocabulary, non-zero cells, sparsity, n-gram range.
- Top terms as horizontal bars using weights from the response.
- Heatmap: documents × top 15 terms, CSS grid, opacity by weight. No chart
  library needed for this.
- Pairwise similarity table with score bars and shared terms; the matrix
  preview is behind a disclosure.
- Query field + ranked results with matched terms.
- Persistent note: "Cosine over TF-IDF measures shared tokens, not meaning."
- Inspector: BoW/TF-IDF, n-gram range, min_df, max features, binary, sublinear
  TF, lowercase, top-k, minimum score.

### 07 Classifier (applied demo)

- Dataset card: 60 English + 60 Persian, balanced; states that the texts are
  hand-written, short and deliberately redundant.
- Metric cards: test accuracy, macro F1, 5-fold CV mean ± std, train accuracy.
- Confusion matrix, per-class table, prediction table with confidence.
- Top coefficients in two columns (positive / negative).
- Warning list from the run is shown verbatim.
- Inspector: classifier, test size, CV folds, class weight, language.

## 5. Interaction and state

- **One analysis call** (`POST /api/analyze`) powers stages 01–06. Sentences
  become the corpus for vectors/search, and the UI says so.
- `POST /api/classify` is called when the Classifier tab is opened, and again
  when its language or options change.
- `GET /api/options` and `GET /api/samples` load once on mount.
- First load runs the first Persian sample automatically; the user can switch
  to a sample or type custom text. Empty text returns an empty analysis with a
  warning instead of an error.
- Running state: the Analyze button shows a spinner, the output area keeps its
  previous content at 60% opacity with a 2px accent progress bar on top. No
  full-screen overlay, no layout jump.
- Errors: inline banner above the output with the server message; the previous
  result stays visible.
- Stale state: changing any option or the text marks the result as stale (dot
  on Analyze, small "not applied" label in the status line).
- Token lists longer than 400 items are truncated with a "show all" control.
- No localStorage in the first version; a reload starts clean.

## 6. Persian and bidirectional text

- All text blocks, token chips, table cells and inputs use `dir="auto"`.
- UI chrome remains LTR; Persian content is never reordered by the shell.
- Vazirmatn is bundled and applied to `[lang="fa"]` and `dir="rtl"]` content.
- ZWNJ is rendered as a real zero-width character; the normalization tab can
  show a visible marker.
- Numbers in stats stay Latin; Persian digits in source text are preserved
  unless normalization changes them.

## 7. Components

`AppShell`, `TopBar`, `StageRail`, `SourceCard`, `Inspector`, `RunButton`,
`StatusLine`, `WarningList`, `StatChip`, `DiffText`, `TokenChips`, `DataTable`,
`ScoreBar`, `Heatmap`, `MetricCard`, `ConfusionMatrix`, `EmptyState`,
`InfoNote`, `Section` (collapsible), `ChipInput`.

Files:

```
frontend/src/
  api.ts              typed fetch helpers
  types.ts            response types mirrored from the API
  state/useAnalysis.ts
  components/…
  stages/CleaningStage.tsx … ClassifierStage.tsx
  App.tsx
  main.tsx
  index.css
```

## 8. Accessibility and quality bar

- WCAG AA contrast for text and controls; visible 2px focus ring in `--accent`.
- Stage rail is a real navigation list with `aria-current="page"`.
- Buttons have text labels or `aria-label`; icons are decorative.
- Run status is announced through `aria-live="polite"`.
- Tables have proper headers and captions.
- Keyboard: tab order follows rail → source → output → inspector; Escape closes
  the mobile options drawer.
- Typecheck and production build must pass. Pure formatting helpers get small
  Vitest tests if time allows; otherwise the README says the frontend is
  verified by typecheck, build and a manual checklist. No overclaiming.

## 9. Deliberate scope cuts

- Dark mode only in this version; the token layer keeps a light theme possible.
- No batch CSV upload.
- No multi-document corpus editor in the UI; `/api/corpus` exists and is tested,
  but the interface uses sentences for the vector demo.
- No authentication, database, persistence or deployment work.
- No subword/BPE demo.
- No transformer or embedding features anywhere.

## 10. Definition of done for the frontend

1. All seven screens render real API data, including Persian.
2. Every visible number comes from the backend; nothing is hard-coded or
   invented.
3. Loading, empty, stale and error states are handled.
4. Layout works at 1440px, 1024px and 390px widths.
5. `npm run build` succeeds and the built app is served by `run.py`.
6. The manual checklist covers sample switching, custom text, each stage,
   query search, classifier language switch, and a forced server error.
