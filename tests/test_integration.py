import pytest
from fastapi.testclient import TestClient

from veritas.api import app
from veritas.engine import verify


@pytest.mark.integration
def test_real_model_repeatability():
    case = {"response_id": "repeat", "response": "Acme reported revenue of 18 million euros in 2025.",
            "sources": [{"id": "report", "text": "Acme reported revenue of 8 million euros in 2025."}]}
    first, second = verify(case), verify(case)
    assert first["result_hash"] == second["result_hash"]
    assert first["claims"][0]["verdict"] in {"CONTRADICTED", "INSUFFICIENT"}


@pytest.mark.integration
def test_real_api_batch():
    client = TestClient(app)
    item = {"response_id": "batch-one", "response": "Acme reported revenue of 8 million euros in 2025.",
            "sources": [{"id": "annual", "text": "Acme reported revenue of 8 million euros in 2025."}]}
    response = client.post("/api/v1/verify/batch", json={"items": [item]})
    assert response.status_code == 200
    assert response.json()["results"][0]["claims"][0]["verdict"] == "SUPPORTED"


@pytest.mark.integration
def test_real_model_nonexclusive_office():
    result = verify({"response_id": "office", "response": "Acme opened a new office in Japan in 2025.",
                     "sources": [{"id": "bulletin", "text": "Acme opened a new office in Germany in 2025."}]})
    assert result["claims"][0]["verdict"] == "INSUFFICIENT"
    assert result["claims"][0]["evidence"][0]["rule"]["reason"] == "NONEXCLUSIVE_LOCATION"
