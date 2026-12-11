"""Contract tests for the supervisor-facing graceful shutdown endpoint.

These tests deliberately do not shut the TestClient's application down. They
assert the endpoint contract (401 with an ErrorEnvelope unauthenticated, 202
authenticated) and that the request records the shutdown request and signals a
bound server object -- which is all the frontend supervisor depends on.
"""

import json
import os
from pathlib import Path

import jsonschema
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.routes import shutdown

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
ERROR_ENVELOPE_SCHEMA_PATH = REPO_ROOT / "contracts" / "schemas" / "ErrorEnvelope.schema.json"


class FakeServer:
    """Stands in for uvicorn.Server: only should_exit is touched."""

    def __init__(self) -> None:
        self.should_exit = False


def load_error_envelope_schema() -> dict:
    with open(ERROR_ENVELOPE_SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def test_unauthenticated_shutdown_is_refused_with_error_envelope():
    """An unauthenticated caller must not be able to stop the backend."""
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        response = client.post("/shutdown")
        assert response.status_code == 401
        jsonschema.validate(instance=response.json(), schema=load_error_envelope_schema())
        assert shutdown.is_shutdown_requested() is False
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)
        shutdown.reset_shutdown_state()


def test_authenticated_shutdown_returns_202_and_records_the_request():
    """The authenticated call returns 202 immediately and sets the flag."""
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        response = client.post(
            "/shutdown", headers={"Authorization": "Bearer test-token"}
        )
        assert response.status_code == 202
        assert response.json() == {"status": "shutting_down"}
        assert shutdown.is_shutdown_requested() is True
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)
        shutdown.reset_shutdown_state()


def test_shutdown_signals_the_bound_server_object():
    """With a server bound, the endpoint sets should_exit rather than exiting."""
    fake_server = FakeServer()
    shutdown.register_server(fake_server)
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        assert fake_server.should_exit is False
        response = client.post(
            "/shutdown", headers={"Authorization": "Bearer test-token"}
        )
        assert response.status_code == 202
        assert fake_server.should_exit is True
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)
        shutdown.reset_shutdown_state()


def test_shutdown_state_is_reset_between_uses():
    """reset_shutdown_state clears both the flag and the server binding."""
    fake_server = FakeServer()
    shutdown.register_server(fake_server)
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        client.post("/shutdown", headers={"Authorization": "Bearer test-token"})
        shutdown.reset_shutdown_state()
        assert shutdown.is_shutdown_requested() is False

        fake_server.should_exit = False
        response = client.post(
            "/shutdown", headers={"Authorization": "Bearer test-token"}
        )
        assert response.status_code == 202
        # The binding was cleared, so the old server object is left untouched.
        assert fake_server.should_exit is False
        assert shutdown.is_shutdown_requested() is True
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)
        shutdown.reset_shutdown_state()
