"""Lifespan wiring proof for W1-E (Exception B).

Exit-gate evidence 6: `with TestClient(app) as client:` -- the
context-manager form -- actually runs the ASGI lifespan, which is what binds
`JobExecutor.start()`/`stop()` to the app's startup/shutdown. The five
existing route test modules construct a bare `TestClient(app)` at module
scope, which does **not** run the lifespan; that is why they keep passing
untouched, and why this test must use the `with` form or the binding is
never exercised at all.
"""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.app.main import app, job_executor


def test_lifespan_starts_and_stops_the_job_executor():
    assert job_executor._started is False

    with TestClient(app) as client:
        assert job_executor._started is True
        assert job_executor._worker_task is not None
        assert not job_executor._worker_task.done()

        response = client.get("/")
        assert response.status_code == 200

    assert job_executor._started is False
