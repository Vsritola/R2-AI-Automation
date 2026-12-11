"""Integration tests for IPC bearer token authentication and bootstrap handshake."""

import os

from fastapi.testclient import TestClient

from backend.app.auth import DEV_NO_AUTH_ENV, TOKEN_ENV
from backend.app.bootstrap import get_bound_socket_and_port
from backend.app.main import app

client = TestClient(app)


def test_unauthenticated_request_rejected():
    """Verify protected endpoint rejects requests without session bearer token."""
    os.environ[TOKEN_ENV] = "secret-session-token"
    try:
        response = client.get("/settings")
        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
    finally:
        os.environ.pop(TOKEN_ENV, None)


def test_authenticated_request_accepted():
    """Verify protected endpoint accepts requests with valid session bearer token."""
    os.environ[TOKEN_ENV] = "secret-session-token"
    try:
        response = client.get(
            "/settings",
            headers={"Authorization": "Bearer secret-session-token"},
        )
        assert response.status_code == 200
    finally:
        os.environ.pop(TOKEN_ENV, None)


def test_unset_token_rejects_with_error_code():
    """Verify an unset session token fails closed with ERR_NO_SESSION_TOKEN."""
    os.environ.pop(TOKEN_ENV, None)
    os.environ.pop(DEV_NO_AUTH_ENV, None)
    try:
        response = client.get("/settings")
        assert response.status_code == 401
        data = response.json()
        assert data["code"] == "ERR_NO_SESSION_TOKEN"
        assert "correlation_id" in data
    finally:
        os.environ.pop(TOKEN_ENV, None)
        os.environ.pop(DEV_NO_AUTH_ENV, None)


def test_empty_string_token_rejects_with_error_code():
    """Verify an empty-string session token fails closed identically to unset."""
    os.environ[TOKEN_ENV] = ""
    os.environ.pop(DEV_NO_AUTH_ENV, None)
    try:
        response = client.get("/settings")
        assert response.status_code == 401
        data = response.json()
        assert data["code"] == "ERR_NO_SESSION_TOKEN"
    finally:
        os.environ.pop(TOKEN_ENV, None)
        os.environ.pop(DEV_NO_AUTH_ENV, None)


def test_dev_no_auth_opt_in_allows_unset_token():
    """Verify the explicit AUTOMATIONAI_DEV_NO_AUTH=1 opt-in allows requests
    through when no token is configured."""
    os.environ.pop(TOKEN_ENV, None)
    os.environ[DEV_NO_AUTH_ENV] = "1"
    try:
        response = client.get("/settings")
        assert response.status_code == 200
    finally:
        os.environ.pop(TOKEN_ENV, None)
        os.environ.pop(DEV_NO_AUTH_ENV, None)


def test_wrong_bearer_token_rejects_with_error_code():
    """Verify a configured token rejects a mismatched bearer with ERR_UNAUTHORIZED."""
    os.environ[TOKEN_ENV] = "secret-session-token"
    os.environ.pop(DEV_NO_AUTH_ENV, None)
    try:
        response = client.get(
            "/settings",
            headers={"Authorization": "Bearer wrong-token"},
        )
        assert response.status_code == 401
        data = response.json()
        assert data["code"] == "ERR_UNAUTHORIZED"
        assert "correlation_id" in data
    finally:
        os.environ.pop(TOKEN_ENV, None)
        os.environ.pop(DEV_NO_AUTH_ENV, None)


def test_get_bound_socket_and_port():
    """Verify get_bound_socket_and_port returns a valid bound socket and port."""
    sock, port = get_bound_socket_and_port(0)
    try:
        assert sock is not None
        assert isinstance(port, int)
        assert port > 0
    finally:
        sock.close()
