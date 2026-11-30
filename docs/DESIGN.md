# UI design specification — NLP Preprocessing Studio

Step 12 record. This document describes the interface that ships, including the
light theme and the corpus mode added after the first build. The goal is a **lab
instrument**, not a marketing page and not a generic "AI dashboard".

## 1. Product framing

The app is a workbench for one question: *what does each preprocessing decision
do to this text?* The user keeps a text — or a small corpus — in view, moves
through six numbered stages, and sees the evidence at every step. The interface
should feel closer to a profiler or a debugger than to a chat product.

Three principles:

1. **Text first.** The source text and its transformations are always the
   largest things on screen. Chrome stays quiet.
2. **Show the decision.** Every stage exposes what changed, why, and what was
   lost. Warnings are part of the layout, not a toast.
3. **Honest labels.** Lexical similarity is called lexical. The classifier is
   called a classroom demo in the interface itself, not only in the README.

## 2. Visual direction

Dark by default, with a first-class light theme. One restrained spectrum instead
of one accent. Flat surfaces, thin borders, no decorative gradients. The Persian
content is typeset properly; Persian is not an afterthought squeezed into an
English UI.

### Reference notes

These are principles, not templates to copy:

- **Radix Colors scale composition** — the 12-step scale gives each colour a
  job: 1–2 backgrounds, 3–5 component states, 6–8 borders, 9–10 solid fills,
  11–12 text. The palette below follows that structure, which keeps four
  accents from turning into decoration.
- **Linear** — dense typographic hierarchy, metadata in tabular numbers, quiet
  chrome, content first. The stage stepper and status line borrow that discipline.
- **PostHog** — functional colour and playful density. We keep the density and
  the honesty, but colour appears only where it carries meaning.
- **Refero** — a curated catalogue of real product interfaces; useful for
  checking patterns against shipped work, never for copying a layout.
- **Nielsen Norman Group on dark mode** — dark mode can reduce proofreading
  performance for normal vision. Therefore: body text is 15px, contrast stays
  high, and a light theme ships as an equal option rather than an afterthought.

### Palette

The four pastels are assigned a role, so they read as a system rather than a
rainbow. All values are dark-mode steps from the Radix Sky / Mint / Yellow /
Pink scales, with custom graphite neutrals.

| Token | Value | Role |
| --- | --- | --- |
| `--bg` | `#0b0f13` | page background |
| `--surface` | `#11161b` | cards, top bar, stepper |
| `--surface-2` | `#171d24` | inputs, hover, active stage |
| `--surface-3` | `#1d242c` | raised rows, code |
| `--border` | `#232c35` | default separators |
| `--border-strong` | `#34404c` | selected/focused borders |
| `--text` | `#e8edf2` | primary text |
| `--muted` | `#9ba7b4` | secondary text, labels |
| `--faint` | `#6d7b89` | timestamps, hints |
| `--mint` | `#86ead4` | primary action, success, kept data |
| `--mint-text` | `#58d5ba` | mint text on dark |
| `--mint-soft` | `rgba(88, 213, 186, 0.12)` | tinted backgrounds |
| `--sky` | `#7ce2fe` | information, focus, links |
| `--sky-text` | `#75c7f0` | sky text on dark |
| `--sky-soft` | `rgba(117, 199, 240, 0.12)` | tinted backgrounds |
| `--yellow` | `#f5e147` | caution, guards, warnings |
| `--yellow-soft` | `rgba(245, 225, 71, 0.10)` | warning backgrounds |
| `--pink` | `#ff8dcc` | removal, negative class, errors |
| `--pink-soft` | `rgba(255, 141, 204, 0.10)` | removed/negative backgrounds |

Primary button: mint background, near-black text `#07110f`. Focus ring: sky.
Warnings never use mint or pink; errors never use yellow. This keeps meaning
stable across every screen.

### Light theme

`:root[data-theme="light"]` re-declares the same semantic tokens, so no component
knows which theme is active. Neutrals become cool paper greys (`--bg` `#f4f7f9`,
`--surface` `#ffffff`, `--text` `#101820`), while the four accents are darkened
for text contrast: mint `#0b7a66`, sky `#0b6f96`, yellow `#9c7a00`, pink
`#b3196e`. Solid fills (primary buttons, heatmap cells) stay light and keep the
dark `--on-accent` ink. Heatmap and diff colours are driven by `--heat-rgb` and
`--error-rgb`, so both themes tint cells from the same code.

The toggle in the top bar stores `nlp-studio-theme` in `localStorage`; an inline
script in `index.html` applies the saved theme before first paint, so a light
user never sees a dark flash.

**Stage colours** (used for the stepper index and the active border only):

| Stage | Colour |
| --- | --- |
| 01 Cleaning | sky |
| 02 Normalization | mint |
| 03 Tokenization | yellow |
| 04 Stopwords | pink |
| 05 Morphology | sky |
| 06 Vectors & search | mint |
| 07 Classifier | yellow |

The stepper is therefore a spectrum, but the active state is still one clear
surface tint. Data panels use mint for kept/positive, pink for removed/negative,
yellow for caveats, sky for queries and links.

### Typography

- **Instrument Sans** carries the entire interface, including labels, headings,
  buttons and stat values. Weights 400/500/600.
- **IBM Plex Mono** is reserved for actual text data: tokens, terms, source
  snippets and numeric table cells. It is not used for chrome labels or headings,
  so the interface reads as one typeface with a data face, not a patchwork.
- **Vazirmatn** for Persian content, loaded with `lang="fa"` / `dir="rtl"`.
- Base 14px; 15px content; 11px uppercase labels with `0.045em` tracking; 1.55
  line height for prose, 1.3 for tables.
- Numbers use `font-variant-numeric: tabular-nums` in stat cards and status lines,
  so they align without switching typeface.
- Spacing on a 4px grid: 8 / 12 / 16 / 24 / 32.
- Radius: 6px cards, 4px inputs, 999px only for status pills.
- Borders do the structural work; shadows are limited to popovers
  (`0 12px 32px rgba(0, 0, 0, 0.35)`).
- Motion: 120ms ease for hover/focus, 150ms fade when the stage changes. No
  spring, no bounce, no animated gradients. Respect `prefers-reduced-motion`.

### Signature details

1. A 20px wordmark square made of four 4px spectrum bars (sky, mint, yellow,
   pink), followed by the name and a hairline divider.
2. A horizontal stage stepper with a numbered chip per stage. The active chip uses
   its stage colour as a border and a quiet surface tint; a hairline separates
   **07 Classifier** from the six preprocessing stages.
3. A status line under the source card: language, corpus size, duration, tokens
   and warnings, separated by hairlines. It replaces the old rail ledger.
4. Section headers use a tabular step index, an uppercase label and a hairline.
5. The source card header behaves like a file header: a `Text | Corpus` switch,
   character or document count, detected language, and the sample picker.
6. A dismissible **Start here** card and a **How to use** dialog explain the
   three-step loop and the seven screens without leaving the app.

### Anti-patterns (explicitly banned)

No gradient hero, no glassmorphism, no purple/blue "AI" palette, no three-card
feature row, no emoji as icons, no oversized rounded bubbles, no stock
illustrations, no coloured glows, no pill-shaped top navigation, no "unlock the
power of AI" copy, no fake charts with random data.

## 3. Layout

### One column, one path

```
┌──────────────────────────────────────────────────────────────────────────┐
│  NLP Studio        Auto | FA | EN   Preset   Options  ?   ◐   [Analyze]  │  56px
├──────────────────────────────────────────────────────────────────────────┤
│  01 Cleaning   02 Normalization   03 Tokenization   …   07 Classifier    │  44px
├──────────────────────────────────────────────────────────────────────────┤
│                    centered column, max 1060px                           │
│  ┌────────────────────────────────────────────────────────────────────┐  │
│  │ Start here · three steps                             [How to use]  │  │
│  └────────────────────────────────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────────────────────────────────┐  │
│  │ Text | Corpus  134 / 20,000                          [collapse]    │  │
│  │ textarea / document rows                                           │  │
│  └────────────────────────────────────────────────────────────────────┘  │
│  language Persian / corpus 2 sentences / 32 ms / 2 warnings              │
│  STEP 01 ── PREPROCESSING                                                │
│  Cleaning                                                                │
│  …stats, diff, steps, warnings…                                          │
└──────────────────────────────────────────────────────────────────────────┘
```

- Top bar: wordmark left; language segmented control, preset select, Options,
  guide, theme toggle and the primary **Analyze** button right. The button shows
  a small unrun-changes dot when options changed after the last run.
- A horizontal stage stepper replaces the old left rail. It scrolls sideways
  when the viewport is narrow and keeps all seven stages in one line of sight.
- Main column (fluid, max 1060px): a dismissible **Start here** card, the source
  card, the status line and the active stage. Nothing is permanently docked to
  the right, so the text and its evidence get the full width.
- Options open as a **drawer** from the right on every screen size (380px, or
  94vw on phones). It holds only the active stage's settings, the apply button
  and a link back to the guide. It closes on run.
- In corpus mode the source card holds a stacked document editor (title + text
  per row, up to 20 rows) and collapses after a successful run; a document
  picker above the stage chooses which document the per-text stages inspect.

### Tablet / mobile

- The stepper remains a horizontally scrollable chip row under the top bar.
- The wordmark shortens to the four-bar mark plus `NLP` below 640px; preset and
  guide text disappear first, then only icons remain.
- The Analyze label becomes **Run** below 640px.
- The Options drawer is 94vw wide and its footer stays visible while the
  settings scroll.
- The source card collapses after a successful run, and the document picker
  wraps under the status line.
- The guide modal becomes a single scrollable column with a fixed footer.

## 4. Stage screens

Every stage shares a header: a `STEP 0n` index, title, one-sentence purpose, and an
info note where the method has a known limitation.

### 01 Cleaning

- Inline diff of source → cleaned (`diff` package), with a "Cleaned" toggle.
- Four primary stats (characters, removed, reduction, words), followed by a
  compact row of only the noise that was actually found (URLs, mentions,
  hashtags, emoji, numbers, emails, invisible characters, PII).
- Step list with `changed` badges; unchanged steps stay visible but muted.
- Amber notes for lost signal (emoji removed, numbers removed, punctuation
  removed after the sentence snapshot).
- Options: URL/email/mention policy, hashtag policy, emoji, numbers,
  punctuation, elongation, PII, invisible characters, whitespace.

### 02 Normalization

- Diff view, plus rule hits grouped by the four course levels (characters,
  spacing/ZWNJ, words, format). Each rule is a chip with a count.
- ZWNJ before/after counter; an optional "show ZWNJ" toggle renders a thin
  marker inside text so invisible characters become visible.
- Idempotence pill: **stable** / **unstable** with the warning text.
- Options: Unicode form, Arabic variants, digits, diacritics, tatweel, ZWNJ
  mode, spacing, colloquial map, protected words, casefold, contractions.

### 03 Tokenization

- Sentence list, numbered, each with its token count.
- Token chips with `dir="auto"`; punctuation kept only if the option is on.
- Comparison table: method, tokens, unique, time, sample. The active method row
  is highlighted; failed methods show their error inline.
- Chunk windows appear only when chunking is enabled.
- Options: method, sentence splitting, punctuation, minimum length, ZWNJ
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
- Options: method, domain list, custom words (chips input), negation and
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
- Options: method (none/stem/lemma), English stemmer, English POS, Persian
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
- Options: BoW/TF-IDF, n-gram range, min_df, max features, binary, sublinear
  TF, lowercase, top-k, minimum score.

### 07 Classifier (applied demo)

- Dataset card: 60 English + 60 Persian, balanced; states that the texts are
  hand-written, short and deliberately redundant.
- Metric cards: test accuracy, macro F1, 5-fold CV mean ± std, train accuracy.
- Confusion matrix, per-class table, prediction table with confidence.
- Top coefficients in two columns (positive / negative).
- Warning list from the run is shown verbatim.
- Options: classifier, test size, CV folds, class weight, language.

## 5. Interaction and state

- **Onboarding.** A dismissible **Start here** card states the three-step loop.
  The **How to use** dialog holds the full guide and the seven stage summaries;
  it is reachable from the top bar on wide screens and from the Options footer
  everywhere. Dismissing the card stores `nlp-studio-guide-dismissed` locally.
- **Options drawer.** The sliders button opens the active stage's settings on
  every screen size. Changes are local until **Apply & analyze**; the drawer
  closes on run, Escape, or a backdrop click.
- **One analysis call** powers stages 01–06: `POST /api/analyze` in text mode,
  `POST /api/corpus` in corpus mode. Text mode turns sentences into the corpus
  for vectors/search; corpus mode uses the typed documents and their titles, and
  the UI says which mode is active.
- Corpus rows are edited as drafts. A blank row is ignored; changing a run
  document and undoing the change restores the successful signature instead of
  marking the result stale unnecessarily.
- `POST /api/classify` is called when the Classifier tab is opened, and again
  when its language or options change.
- `GET /api/options` and `GET /api/samples` load once on mount.
- First load runs the first Persian sample automatically; the user can switch
  to a sample or type custom text. Empty text returns an empty analysis with a
  warning instead of an error.
- Running state: the Analyze button shows a spinner and the status line says the
  pipeline is running. The previous result stays visible; there is no full-screen
  overlay and no layout jump.
- Errors: inline banner above the output with the server message; the previous
  result stays visible.
- Stale state: changing any option or the text marks the result as stale (dot on
  the run button, "changes not applied" in the status line).
- Token lists longer than 400 items are truncated with a "show all" control.
- Two preferences are stored locally: the theme (`nlp-studio-theme`) and the
  dismissed onboarding card (`nlp-studio-guide-dismissed`). A reload otherwise
  starts clean.

## 6. Persian and bidirectional text

- All text blocks, token chips, table cells and inputs use `dir="auto"`.
- UI chrome remains LTR; Persian content is never reordered by the shell.
- Vazirmatn is bundled and applied to `[lang="fa"]` and `dir="rtl"]` content.
- ZWNJ is rendered as a real zero-width character; the normalization tab can
  show a visible marker.
- Numbers in stats stay Latin; Persian digits in source text are preserved
  unless normalization changes them.

## 7. Components

`AppShell`, `TopBar`, `StageStepper`, `GettingStarted`, `HelpDialog`,
`ThemeToggle`, `SourceCard`, `TextSource`, `CorpusSource`, `DocumentPicker`,
`Inspector`, `RunButton`, `StatusLine`, `WarningList`, `StatChip`, `DiffText`,
`TokenChips`, `DataTable`, `ScoreBar`, `Heatmap`, `MetricCard`,
`ConfusionMatrix`, `EmptyState`, `InfoNote`, `Section` (collapsible),
`ChipInput`.

Files:

```
frontend/src/
  api/client.ts        typed fetch helpers
  types/index.ts       response types mirrored from the API
  hooks/useAnalysis.ts
  components/…
  stages/CleaningStage.tsx … ClassifierStage.tsx
  App.tsx
  main.tsx
  index.css
```

## 8. Accessibility and quality bar

- WCAG AA contrast for text and controls; visible 2px focus ring in `--sky`.
- The stage stepper is a real navigation list with `aria-current="page"`.
- Buttons have text labels or `aria-label`; the run button has a stable
  accessible name even though its visible label changes from Run to Analyze.
- Run status is announced through `aria-live="polite"`.
- Tables have proper headers and captions.
- Keyboard: tab order follows stepper → source → output → options; Escape closes
  the options drawer and the guide.
- The guide modal is labelled, scrollable, and dismissible with Escape or the
  Got it button.
- Typecheck and production build must pass. Pure formatting helpers get small
  Vitest tests if time allows; otherwise the README says the frontend is
  verified by typecheck, build and a manual checklist. No overclaiming.

## 9. Deliberate scope cuts

- 20-document cap in the corpus editor (the API accepts 100) and no label
  editor in the UI; classification from a labelled corpus stays API-only.
- No batch CSV upload.
- No file import for corpora; documents are typed or loaded from samples.
- No authentication, database, persistence or deployment work. Only the theme
  choice is stored locally.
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
   query search, classifier language switch, theme switching, corpus mode, and a
   forced server error.
