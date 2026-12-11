"""Tests for the unhandled exception handler's information disclosure hygiene."""

import pytest
from starlette.requests import Request

from backend.app.errors import unhandled_exception_handler

SENTINEL = "SENTINEL-INTERNAL-DETAIL-DO-NOT-LEAK-9f3a2c"


@pytest.mark.anyio
async def test_unhandled_exception_detail_not_leaked_to_response_body():

    """Verify the exception's own message/detail never appears in the
    response body, and that a correlation_id is present so the real detail
    can be located in logs instead."""
    request = Request({"type": "http", "method": "GET", "path": "/", "headers": []})
    exc = RuntimeError(SENTINEL)

    response = await unhandled_exception_handler(request, exc)

    assert response.status_code == 500
    body = response.body.decode("utf-8")
    assert SENTINEL not in body
    assert '"detail":null' in body.replace(" ", "")
    assert '"correlation_id"' in body
