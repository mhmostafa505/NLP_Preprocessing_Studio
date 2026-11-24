"""Download the small NLTK resources used by the English side of the pipeline.

Run once after installing requirements:
    python scripts/setup_nltk.py

If a download is blocked, the application still works with built-in fallbacks
(regex tokenizer and bundled stopword lists); WordNet lemmatization is the only
feature that is fully disabled.
"""
from __future__ import annotations

import sys

import nltk

RESOURCES = (
    "punkt_tab",       # sentence tokenizer tables (NLTK >= 3.8.2)
    "stopwords",       # English stopword list
    "wordnet",         # lemmatization dictionary
    "omw-1.4",         # WordNet multilingual links
    "movie_reviews",   # small labelled English demo corpus for classification
)


def main() -> int:
    failed: list[str] = []
    for name in RESOURCES:
        try:
            ok = nltk.download(name, quiet=True)
            print(f"  [{'ok' if ok else 'skip'}] {name}")
            if not ok:
                failed.append(name)
        except Exception as exc:  # noqa: BLE001 - report and continue
            print(f"  [fail] {name}: {exc}")
            failed.append(name)

    if failed:
        print("\nSome resources were not downloaded: " + ", ".join(failed))
        print("The app still runs; WordNet/Punkt features will use fallbacks.")
    else:
        print("\nAll NLTK resources are ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
