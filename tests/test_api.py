from fastapi.testclient import TestClient

from veritas.api import app


client = TestClient(app)


def test_health_and_config():
    assert client.get("/health").status_code == 200
    assert client.get("/api/v1/config").json()["defaults"]["top_k"] == 5


def test_invalid_request_returns_422():
    response = client.post("/api/v1/verify", json={"response_id":"x","response":"Hello","sources":[{"id":"a","text":"One"},{"id":"a","text":"Two"}]})
    assert response.status_code == 422


def test_frontend_served():
    assert "VERITAS" in client.get("/").text
