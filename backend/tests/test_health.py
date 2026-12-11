"""Smoke test for the backend health route.

The `MockLLM` stub this module also covered was **retired at `P13-C`**
(`0091` decision 11). `0031` decision 6 had assigned its replacement to the
evaluation harness, and the harness now exists: `backend/eval/transcript.py`
records and replays real provider traffic, which is what the stub was standing
in for. Nothing imports it, so nothing is left uncovered.
"""

from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_health_endpoint():
    """Verify health endpoint returns 200 OK."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "service" in data
