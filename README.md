# NLP Preprocessing Studio

A bilingual Persian + English workbench for classical NLP preprocessing. A text
or a multi-document corpus goes through six auditable stages — cleaning,
normalization, tokenization, stopword filtering, morphology, and representation
— and the interface shows what each decision changed, what it removed, and what
it cost.

Built for the NLP course sessions on text preprocessing, with a FastAPI backend
and a React + TypeScript frontend. It is a lab instrument, not a chatbot: the
text stays in view, every stage is inspectable, and the limits of each method
are labelled in the interface. Dark is the default theme; a persistent light
theme is one click away.

![Cleaning stage](docs/screenshots/cleaning.png)

## What it does

- **Bilingual by design.** Persian and English are handled by separate
  tokenizers, normalizers, stopword lists and morphology backends. Mixed text is
  routed per token by script. Persian is typeset with Vazirmatn and kept RTL.
- **Six preprocessing stages, one trace.** Each stage reports its own summary,
  warnings, timing and per-item audit. Cleaning keeps a sentence snapshot before
  destructive punctuation removal, so segmentation still works afterwards.
- **Single text or a corpus.** Corpus mode takes several titled documents,
  compares them in the Vectors stage, and lets you inspect any one document
  through the per-text stages. A single text is treated as a corpus of its
  sentences, and the interface says which mode is active.
- **Dark and light.** Both themes share one semantic token set, so the heatmap,
  confusion matrix, diffs, notes and accent roles stay consistent. The choice is
  stored locally and applied before the first paint.
- **Real options, not a demo toggle.** Six cleaning presets (general, sentiment,
  topic, NER, transformer, spam), four normalisation levels, four tokenizers,
  five stopword strategies, three English stemmers, WordNet lemmatization,
  Hazm morphology and a rule-based Persian fallback.
- **Representation and search.** Bag-of-words or TF-IDF over the processed
  tokens, n-grams, document-frequency limits, an exact document × term heatmap,
  top weighted terms with IDF for TF-IDF, a single-document vector view,
  pairwise cosine similarity and query search.
- **A small classifier, honestly labelled.** Logistic regression or multinomial
  Naive Bayes inside a leak-free scikit-learn pipeline, with a stratified split,
  cross-validation, confusion matrix, per-class metrics and coefficients.
- **Bundled classroom content.** 12 deliberately messy sample texts, 10
  sentence-boundary cases, and a balanced 120-text sentiment dataset (60 English,
  60 Persian) for the classifier demo.

### Screenshots

| Vectors and search | Classifier |
| --- | --- |
| ![Vectors stage](docs/screenshots/vectors.png) | ![Classifier stage](docs/screenshots/classifier.png) |

| Corpus mode | Light theme |
| --- | --- |
| ![Corpus mode](docs/screenshots/corpus.png) | ![Light theme](docs/screenshots/light.png) |

## Quick start (Windows)

Requirements: **Python 3.12**, **Node.js 20+**, npm, and PowerShell.

```powershell
# from the project root
.\setup.ps1
.\.venv\Scripts\python.exe run.py
```

`setup.ps1` creates `.venv`, installs `requirements.txt`, downloads the small
NLTK resources, then installs and builds the frontend. Open
<http://127.0.0.1:8000>.

If PowerShell blocks the script, run it in a bypassed process:

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

The first backend start warms up Hazm, WordNet and the ML stopword model
(about 10 seconds). Later requests are fast. Set `NLP_WARMUP=0` to skip the
warm-up, for example while running tests.

### Manual setup (any OS)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\setup_nltk.py

cd frontend
npm install
npm run build
cd ..

.\.venv\Scripts\python.exe run.py
```

On macOS/Linux, replace `.\.venv\Scripts\python.exe` with
`.venv/bin/python`. NLTK resources are optional: if a download is blocked, the
app falls back to the regex tokenizer and bundled stopword lists. WordNet
lemmatization is the only feature that needs its resource.

### Environment variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `HOST` | `127.0.0.1` | Bind address for `run.py` |
| `PORT` | `8000` | Port for `run.py` |
| `NLP_WARMUP` | `1` | `0` skips the background model warm-up |

### Frontend development

Run the API and Vite in separate terminals. Vite proxies `/api` to port 8000.

```powershell
# terminal 1
.\.venv\Scripts\python.exe run.py

# terminal 2
cd frontend
npm run dev
```

Open <http://127.0.0.1:5173>. The production build is served by FastAPI only
when `frontend/dist` exists.

## How to use it

1. Pick **Text** or **Corpus** in the source card. Text mode takes a bundled
   sample or your own text, with automatic language detection (FA/EN forces a
   mode). Corpus mode takes titled document rows: add them one by one, load the
   three bundled examples, or add any bundled sample from the dropdown.
2. Press the mint **Analyze** button (labeled **Run** on a phone). The first
   Persian sample runs automatically; press the button again whenever you change
   the text. A dot on the button means the visible result is out of date.
3. Move through the numbered stepper above the page. The source card stays at the
   top and the active stage fills the column; nothing is permanently docked to
   the side.
4. Open **Options** (the sliders button in the top bar) for the current stage's
   settings. Change them, then press **Apply & analyze** inside the drawer.
   Results and the previous run remain visible while the new one is computed.
5. Use the **Inspect** picker above a stage to choose which corpus document the
   cleaning, normalization, tokenization, stopword and morphology views show.
   Vectors always compares every document. In corpus mode the editor collapses
   after a successful run so the stages get the space.
6. Use **Diff** on the cleaning and normalization stages to see exactly which
   characters changed. Stopwords shows a per-token audit of what was removed and
   why (dictionary, domain list, frequency, ML score, custom list).
7. In **Vectors & search**, inspect top terms and their IDF, the exact weight
   heatmap, one document's full vector, document pairs and query hits. A single
   text is treated as a corpus of its sentences; corpus mode uses your documents
   and their titles.
8. In **Classifier**, choose English or Persian and train on the bundled
   dataset. The split is stratified, the vectorizer is refitted inside each
   cross-validation fold, and no test text is seen during training.
9. Use the sun/moon button to switch themes; the choice is remembered. The
   in-app **How to use** guide repeats these steps and summarizes all seven
   screens.

## Pipeline stages

The stages run in the order below. Each one can be configured independently;
all options are typed and validated at the API boundary.

| # | Stage | What happens | Main controls |
| --- | --- | --- | --- |
| 01 | **Cleaning** | Removes or marks non-language noise: HTML tags/entities, URLs, emails, mentions, hashtags, emoji, numbers, invisible characters and PII. Optionally joins broken lines. Takes a sentence snapshot first. | Task preset, replacement policy, emoji/number/punctuation policy, elongation, PII, retweets |
| 02 | **Normalization** | Canonicalises characters and words: NFKC, Arabic → Persian letters, digit style, diacritics, tatweel, ZWNJ rules (or Hazm), spacing, punctuation style, a small colloquial dictionary, English casefolding and contractions. Protected words are left alone. | Unicode form, letter mappings, ZWNJ mode, colloquial mapping, protected words |
| 03 | **Tokenization** | Splits sentences, then words with regex, Hazm, NLTK or whitespace. Reports a tokenizer comparison, sentence lengths and optional overlapping chunks for embedding experiments. | Tokenizer, sentence split, punctuation, minimum length, ZWNJ, chunk size/overlap |
| 04 | **Stopwords** | Removes frequent words using a dictionary, a domain list (medical, legal, sports, scientific, ecommerce), document-frequency statistics, a small silver-label ML model, or a hybrid. Negations are protected by default; interrogatives optionally. Custom words and an audit list are supported. | Method, domain, negation/interrogative guards, custom list, IDF threshold |
| 05 | **Morphology** | English: Porter, Snowball or Lancaster stemming, or WordNet lemmatization with a chosen POS. Persian: Hazm lemmatizer/stemmer or a rule-based suffix stripper. Protected technical terms survive. Shows per-token comparisons. | Method, English stemmer, WordNet POS, Persian backend, protected terms |
| 06 | **Vectors & search** | Builds a BoW or TF-IDF matrix over the processed tokens, with n-grams, `min_df`, feature caps, binary counts and sublinear TF. Computes pairwise cosine similarity and query search, and reports the top weighted terms. | Vectorizer, n-gram range, minimum document frequency, maximum features, weighting |
| 07 | **Classifier** | Trains logistic regression or multinomial Naive Bayes on the bundled sentiment corpus. Reports accuracy, macro F1, per-class metrics, a confusion matrix, 5-fold CV and model coefficients. | Model, class weight, test size, CV folds, random state |

Sentence segmentation is intentionally decoupled from cleaning: cleaning can
remove punctuation after the snapshot, but tokenization runs on the normalized
snapshot so sentence boundaries are not lost.

## API

The API is self-documenting at <http://127.0.0.1:8000/api/docs>.

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Liveness, version, whether the frontend is built, warm-up state |
| `GET` | `/health` | Short alias for the same liveness payload |
| `GET` | `/api/samples` | 12 sample texts and 10 sentence-boundary cases |
| `GET` | `/api/options` | Defaults, presets, allowed values, limits and dataset summary |
| `POST` | `/api/analyze` | Run the full pipeline on one text; its sentences become documents |
| `POST` | `/api/corpus` | Run several documents (used by Corpus mode), with optional labels |
| `POST` | `/api/classify` | Train and evaluate the classifier on the bundled dataset |
| `GET` | `/api/docs` | Swagger UI |
| `GET` | `/api/openapi.json` | OpenAPI schema |

Limits: 20,000 characters per text, 100 documents per corpus request. Payloads
use `extra="forbid"`, so an unknown option is a validation error rather than a
silently ignored setting.

A minimal request:

```json
{
  "text": "سلام! این یک متن آزمایشی است.",
  "options": { "language": "auto", "preset": "general" },
  "query": "متن آزمایشی",
  "detail": true
}
```

```powershell
curl.exe -X POST http://127.0.0.1:8000/api/analyze `
  -H "Content-Type: application/json" `
  --data-binary "@request.json"
```

The response contains `documents`, `corpus`, `stats`, `timings_ms`, `warnings`,
`vectorization`, `similarity`, `search` and, when labels are supplied,
`classification`.

## Project structure

```text
.
├── backend/
│   ├── app/
│   │   ├── api/            # routes and request schemas
│   │   ├── core/           # config, pipeline, language, metrics
│   │   │   └── stages/     # cleaning, normalization, tokenization,
│   │   │                   # stopwords, morphology
│   │   └── resources/      # samples, lexicons, stopword lists, dataset
│   └── tests/              # 253 pytest tests
├── data/gold/              # sentence-boundary gold cases
├── docs/
│   ├── DESIGN.md           # UI specification, palette and typography
│   └── screenshots/
├── frontend/
│   └── src/
│       ├── api/            # typed fetch client
│       ├── components/     # layout, inspector and UI primitives
│       ├── hooks/          # bootstrap, analysis, classifier, media query
│       ├── stages/         # one view per pipeline stage
│       ├── types/          # API response types
│       └── utils/          # diff, formatting, text helpers
├── scripts/setup_nltk.py
├── run.py
└── setup.ps1
```

## Tests and checks

```powershell
# backend: 253 tests
$env:NLP_WARMUP="0"
.\.venv\Scripts\python.exe -m pytest

# frontend: typecheck and production build
cd frontend
npm run typecheck
npm run build
```

The backend tests cover each stage independently, the full pipeline, API
contracts, language detection, metrics, samples and the classifier. The frontend
is checked with TypeScript strict mode and a production Vite build. Manual
desktop and 390 px mobile checks are recorded in [`docs/QA.md`](docs/QA.md).

## Design notes

The interface defaults to dark graphite surfaces, thin borders, and four pastel
accents (sky, mint, yellow, pink) with assigned semantic roles rather than
decoration. The light theme reuses the same tokens with darkened text colours,
so every stage, diff, heatmap and matrix keeps its meaning. One horizontal
stepper and one centered column replace the earlier three-pane layout; stage
options open in a drawer. Instrument Sans carries the whole interface, IBM Plex
Mono is reserved for tokens and terms, and Vazirmatn typesets Persian. Charts are
CSS bars, heatmaps and a confusion matrix; there is no chart or animation
library. See [`docs/DESIGN.md`](docs/DESIGN.md) for the palette and layout
rationale.

## Honest limitations

- **Similarity is lexical.** Cosine similarity over BoW/TF-IDF measures shared
  vocabulary, not meaning. There are no embeddings or transformers here.
- **The classifier is a classroom demo.** The bundled corpus is 120 short,
  hand-written sentiment texts with deliberately clear cues. A perfect score on
  its test split is a property of the toy data, not evidence of real-world
  accuracy. The dataset is balanced and small; do not report these numbers as a
  benchmark.
- **Persian morphology is approximate.** Hazm is solid but not perfect, and the
  rule-based fallback is intentionally simple. ZWNJ, ambiguous suffixes and
  colloquial forms remain hard; the per-token comparisons are there so you can
  see the failures.
- **Normalization choices can be wrong for a task.** Arabic → Persian mappings
  and diacritic removal help Persian social text and can damage Arabic religious
  text, URLs or names. That is why the risky mappings default to off and
  protected words exist.
- **The ML stopword model is a demo.** It is trained on silver labels for
  teaching the idea of statistical filtering, not as a vetted stopword list.
- **Single-user and stateless.** There is no authentication, database or saved
  history. Requests are processed in memory and results are not persisted; only
  the theme choice is stored locally.
- **Corpus editing is intentionally small.** The UI caps the editor at 20
  documents and does not edit labels. The classifier tab always trains on the
  bundled balanced dataset; `/api/corpus` can classify when every document has a
  label, but that is an API feature in this version.
- **Limits are deliberate.** 20k characters and 100 documents keep the API
  responsive on a laptop. The bundled NLTK resources and Hazm models add a
  one-time warm-up cost.

## What this is not

This is not a production text-processing service, a semantic search engine, or a
transformer benchmark. It is a teaching and inspection tool for the classical
preprocessing pipeline: the parts that still decide whether the later model sees
clean, consistent, correctly segmented text.

## Acknowledgements

Built with [FastAPI](https://fastapi.tiangolo.com/),
[Hazm](https://github.com/roshan-research/hazm),
[NLTK](https://www.nltk.org/), [scikit-learn](https://scikit-learn.org/),
[React](https://react.dev/), [Vite](https://vite.dev/) and
[Tailwind CSS](https://tailwindcss.com/). The palette structure is informed by
[Radix Colors](https://www.radix-ui.com/colors); fonts are self-hosted through
Fontsource. Sample texts, the sentiment corpus and the design were written for
this course project.
