"""Session bearer token authentication middleware and dependencies.

Fails closed: if no session token is configured, every protected endpoint is
refused rather than silently opened. Dev convenience is an explicit opt-in via
AUTOMATIONAI_DEV_NO_AUTH=1, which logs a loud one-time warning; it is never
the default.
"""

import logging
import os
import secrets

from fastapi import Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from backend.app.errors import APIException

logger = logging.getLogger("automationai.backend")

security_scheme = HTTPBearer(auto_error=False)

TOKEN_ENV = "AUTOMATIONAI_IPC_TOKEN"
DEV_NO_AUTH_ENV = "AUTOMATIONAI_DEV_NO_AUTH"

_dev_warning_emitted = False


def get_expected_token() -> str:
    """Retrieve expected bearer token from environment variable."""
    return os.environ.get(TOKEN_ENV, "")


def _dev_no_auth_enabled() -> bool:
    """Return True only if the explicit dev opt-in flag is set to '1'."""
    return os.environ.get(DEV_NO_AUTH_ENV) == "1"


async def verify_bearer_token(
    credentials: HTTPAuthorizationCredentials | None = Security(security_scheme), # noqa: B008
) -> str:
    """Verify incoming request credentials against active session token.

    Fails closed: an unset or empty expected token refuses all protected
    requests unless AUTOMATIONAI_DEV_NO_AUTH=1 is explicitly set, in which
    case a warning is logged once and the request is allowed through.
    """
    global _dev_warning_emitted
    expected_token = get_expected_token()

    if not expected_token:
        if _dev_no_auth_enabled():
            if not _dev_warning_emitted:
                logger.warning(
                    "%s is unset and %s=1 is set: all protected endpoints are "
                    "unauthenticated. This must never be used outside local "
                    "development.",
                    TOKEN_ENV,
                    DEV_NO_AUTH_ENV,
                )
                _dev_warning_emitted = True
            return "dev-no-auth"

        raise APIException(
            code="ERR_NO_SESSION_TOKEN",
            message=(
                "Backend is running without a session token; all protected "
                "endpoints are refused."
            ),
            status_code=status.HTTP_401_UNAUTHORIZED,
        )

    if credentials is None or not secrets.compare_digest(
        credentials.credentials, expected_token
    ):
        raise APIException(
            code="ERR_UNAUTHORIZED",
            message="Invalid or missing session bearer token.",
            status_code=status.HTTP_401_UNAUTHORIZED,
        )

    return credentials.credentials
