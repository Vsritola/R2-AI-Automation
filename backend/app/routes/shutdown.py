"""Graceful shutdown endpoint used by the supervising frontend.

The C# supervisor stops the backend with graceful-then-kill semantics: it
POSTs here first and only falls back to `Kill(entireProcessTree)` if this
endpoint is unreachable or the process does not exit inside a short deadline.
The Windows Job Object remains the backstop for abnormal frontend
termination; it is never the primary mechanism.

This endpoint is an addition to the minimum endpoint surface listed in
blueprint §3 (recorded in `docs/decisions/0007-job-queue-deferral.md`). It is
protected by the same `verify_bearer_token` dependency as every other
non-health route, so an unauthenticated local caller cannot stop the backend.

Shutdown is cooperative: the request sets a flag and asks the running uvicorn
server to exit, which lets the in-flight 202 response drain normally. It never
calls `os._exit`, which would truncate the response and skip SQLite cleanup.
"""

import asyncio
import logging
from typing import Protocol

from fastapi import APIRouter, status

logger = logging.getLogger("automationai.backend")

router = APIRouter(tags=["shutdown"])


class ShutdownCapableServer(Protocol):
    """The one attribute of `uvicorn.Server` this module needs to touch."""

    should_exit: bool


# Populated by the __main__ launcher in backend.app.main. Stays None under
# TestClient, where there is no server object to signal -- the flag below is
# then the only observable effect, which is exactly what the contract test
# asserts.
_server: ShutdownCapableServer | None = None

# Module-level flag rather than an asyncio.Event: it is read from tests and
# from the launcher, both of which may be outside the serving event loop.
_shutdown_requested = False


def register_server(server: ShutdownCapableServer) -> None:
    """Bind the live uvicorn server so /shutdown can signal it."""
    global _server
    _server = server


def is_shutdown_requested() -> bool:
    """Return True once a graceful shutdown has been requested."""
    return _shutdown_requested


def reset_shutdown_state() -> None:
    """Clear the flag and the server binding. Test-support only."""
    global _server, _shutdown_requested
    _server = None
    _shutdown_requested = False


@router.post("/shutdown", status_code=status.HTTP_202_ACCEPTED)
async def request_shutdown() -> dict[str, str]:
    """Accept a graceful shutdown request and return immediately with 202."""
    global _shutdown_requested
    _shutdown_requested = True

    if _server is not None:
        # uvicorn polls should_exit on its main loop tick, closes the listening
        # socket, and lets open connections finish their current response --
        # including this one.
        _server.should_exit = True
        logger.info("Graceful shutdown requested; signalled the running server.")
    else:
        logger.info("Graceful shutdown requested; no server bound to signal.")

    # Yield once so the flag is visible to any concurrently awaiting caller
    # before the response is serialised.
    await asyncio.sleep(0)

    return {"status": "shutting_down"}
