"""Step 1 smoke tests: the app boots and the health endpoint responds."""
from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["version"] == "0.1.0"


def test_app_metadata() -> None:
    assert app.title == "NLP Preprocessing Studio"
    assert app.docs_url == "/api/docs"
