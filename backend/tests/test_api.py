"""HTTP contract tests using FastAPI's TestClient."""
import os

import pytest

# The API tests do not need the multi-second backend warm-up.
os.environ["NLP_WARMUP"] = "0"

from fastapi.testclient import TestClient  # noqa: E402

from backend.app.main import app  # noqa: E402
from backend.app.resources.samples import SAMPLES  # noqa: E402


@pytest.fixture(scope="module")
def client() -> TestClient:
    with TestClient(app) as test_client:
        yield test_client


def test_health(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["version"]
    assert isinstance(payload["frontend_built"], bool)
    assert payload["warmup"]["status"] == "skipped"

    # Tools and humans often probe the short path first.
    alias = client.get("/health")
    assert alias.status_code == 200
    assert alias.json() == payload


def test_openapi_schema(client: TestClient) -> None:
    response = client.get("/api/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    for path in ("/api/health", "/api/samples", "/api/options", "/api/analyze", "/api/corpus", "/api/classify"):
        assert path in paths


def test_samples(client: TestClient) -> None:
    response = client.get("/api/samples")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload["samples"]) == len(SAMPLES)
    sample = payload["samples"][0]
    assert set(sample) == {
        "id",
        "title",
        "language",
        "kind",
        "description",
        "text",
        "tags",
    }
    assert payload["sentence_cases"]
    assert all({"id", "text", "expected"} <= set(case) for case in payload["sentence_cases"])


def test_options(client: TestClient) -> None:
    response = client.get("/api/options")
    assert response.status_code == 200
    payload = response.json()
    assert payload["defaults"]["vectorization"]["method"] == "tfidf"
    assert len(payload["presets"]) == 6
    assert "logistic_regression" in payload["choices"]["classifier"]
    assert payload["limits"]["corpus_documents"] == 100
    assert payload["dataset"][0]["total"] == 60


def test_analyze_english(client: TestClient) -> None:
    response = client.post(
        "/api/analyze",
        json={
            "text": "The café served great coffee!!! Visit https://example.com. The staff were friendly.",
            "options": {"language": "en"},
            "query": "friendly staff",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert len(payload["documents"]) == 1
    document = payload["documents"][0]
    assert document["language"] == "en"
    assert "example.com" not in document["cleaned"]
    assert document["tokens"]
    assert payload["corpus"]["source"] == "sentences"
    assert payload["vectorization"]["method"] == "tfidf"
    assert payload["search"]["results"]
    assert payload["timings_ms"]["total"] >= 0


def test_analyze_respects_options(client: TestClient) -> None:
    response = client.post(
        "/api/analyze",
        json={
            "text": "The cat sat on the mat.",
            "options": {
                "language": "en",
                "tokenization": {"method": "regex"},
                "stopwords": {"method": "none"},
                "morphology": {"method": "none"},
            },
            "detail": False,
        },
    )
    assert response.status_code == 200
    document = response.json()["documents"][0]
    assert "the" in [token.casefold() for token in document["tokens"]]
    comparison = next(
        stage for stage in document["stages"] if stage["stage"] == "tokenization"
    )
    assert comparison["summary"]["comparison"] == []


def test_analyze_persian(client: TestClient) -> None:
    response = client.post(
        "/api/analyze",
        json={
            "text": "کتاب‌های خوب در کتابخانه بود. من کتاب را دوست داشتم.",
            "options": {"language": "fa"},
            "query": "کتاب",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    document = payload["documents"][0]
    assert document["language"] == "fa"
    assert "کتاب" in document["tokens"]
    assert any(result["index"] == 0 for result in payload["search"]["results"])
    assert all(
        "کتاب" in result["matched_terms"] for result in payload["search"]["results"]
    )


def test_analyze_empty_text(client: TestClient) -> None:
    response = client.post("/api/analyze", json={"text": ""})
    assert response.status_code == 200
    payload = response.json()
    assert payload["vectorization"] is None
    assert payload["warnings"]


def test_analyze_validation(client: TestClient) -> None:
    too_long = client.post("/api/analyze", json={"text": "x" * 20_001})
    assert too_long.status_code == 422

    bad_option = client.post(
        "/api/analyze",
        json={"text": "hello", "options": {"tokenizer": "regex"}},
    )
    assert bad_option.status_code == 422

    bad_score = client.post(
        "/api/analyze",
        json={"text": "hello", "min_score": 1.5},
    )
    assert bad_score.status_code == 422


def test_corpus_analysis(client: TestClient) -> None:
    response = client.post(
        "/api/corpus",
        json={
            "documents": [
                {"id": "a", "title": "Cat", "text": "The cat sat on the warm mat.", "label": "animal"},
                {"id": "b", "title": "Dog", "text": "The dog sat on the warm mat.", "label": "animal"},
                {"id": "c", "title": "Rocket", "text": "A rocket launched into deep space.", "label": "space"},
            ],
            "options": {"language": "en"},
            "query": "warm mat",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert [document["id"] for document in payload["documents"]] == ["a", "b", "c"]
    assert [document["title"] for document in payload["documents"]] == [
        "Cat",
        "Dog",
        "Rocket",
    ]
    assert payload["corpus"]["source"] == "texts"
    assert payload["corpus"]["labels"] == ["animal", "animal", "space"]
    assert payload["similarity"]["pairs"][0]["document_a"] == 0
    assert payload["similarity"]["pairs"][0]["document_b"] == 1
    assert payload["search"]["results"]
    assert payload["classification"] is None


def test_corpus_partial_labels_are_ignored(client: TestClient) -> None:
    response = client.post(
        "/api/corpus",
        json={
            "documents": [
                {"text": "Good text here.", "label": "positive"},
                {"text": "Another text here."},
            ],
            "options": {"language": "en"},
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["corpus"]["labels"] is None
    assert any("not every document" in warning for warning in payload["warnings"])


def test_corpus_validation(client: TestClient) -> None:
    empty = client.post("/api/corpus", json={"documents": []})
    assert empty.status_code == 422

    blank = client.post("/api/corpus", json={"documents": [{"text": ""}]})
    assert blank.status_code == 422


def test_classify_demo(client: TestClient) -> None:
    response = client.post("/api/classify", json={"language": "en"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["dataset"]["language"] == "en"
    assert len(payload["dataset"]["items"]) == 60
    assert len(payload["documents"]) == 60
    assert payload["classification"] is not None
    assert payload["classification"]["metrics"]["test_accuracy"] >= 0.8
    assert payload["classification"]["stats"]["documents"] == 60
    assert payload["classification"]["confusion_matrix"]
    assert any(
        "classroom demonstration" in warning
        for warning in payload["classification"]["warnings"]
    )


def test_classify_validation(client: TestClient) -> None:
    response = client.post("/api/classify", json={"language": "de"})
    assert response.status_code == 422
