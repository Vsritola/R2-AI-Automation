"""Standard ErrorEnvelope model and exception handlers."""

import logging
import uuid
from typing import Any

from fastapi import Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

logger = logging.getLogger("automationai.backend")


class ErrorEnvelope(BaseModel):
    """Standard error response envelope matching /contracts/schemas/ErrorEnvelope.schema.json."""

    code: str
    message: str
    detail: Any | None = None
    correlation_id: str


class APIException(Exception):
    """Domain exception carrying a stable error code and user-facing message."""

    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        detail: Any | None = None,
    ):
        self.code = code
        self.message = message
        self.status_code = status_code
        self.detail = detail
        super().__init__(message)


async def api_exception_handler(request: Request, exc: APIException) -> JSONResponse:
    """Handle domain API exceptions and format as standard ErrorEnvelope."""
    correlation_id = str(uuid.uuid4())
    envelope = ErrorEnvelope(
        code=exc.code,
        message=exc.message,
        detail=exc.detail,
        correlation_id=correlation_id,
    )
    logger.warning("APIException [%s] %s: %s", exc.code, correlation_id, exc.message)
    return JSONResponse(
        status_code=exc.status_code,
        content=envelope.model_dump(),
    )


ERR_REQUEST_VALIDATION = "ERR_REQUEST_VALIDATION"

#: The key pydantic v2 adds to every validation error, carrying a link to its
#: own online documentation (`https://errors.pydantic.dev/...`). Removed by
#: NAME rather than by matching the URL's text: a text match breaks silently
#: the day pydantic changes the domain, and a silent break on an error path is
#: the worst place to have one (`0075` decision 5).
_PYDANTIC_DOC_URL_KEY = "url"


def _without_documentation_urls(errors: Any) -> Any:
    """Drop pydantic's documentation link from each validation error.

    `0075` decision 5. This tool is offline-first: it is installed on a
    machine that may never reach the internet, and handing the operator a
    link they cannot open is a wrong note in the one place the product is
    already apologising.

    **Everything else in the detail is kept**, deliberately. `0027`
    decision 6 put the detail on the envelope because it describes the
    caller's own request body, so it leaks nothing the sender did not send,
    and that reasoning is untouched -- the type, the location, the message,
    the offending input and the constraint context are what make the refusal
    actionable, and withholding them would undo that decision to fix a
    smaller problem.

    Anything that is not a list of dicts is passed through unchanged rather
    than coerced: this runs on the error path, and a transformer that can
    itself fail there is worse than the link it removes.
    """
    if not isinstance(errors, list):
        return errors
    return [
        {k: v for k, v in error.items() if k != _PYDANTIC_DOC_URL_KEY}
        if isinstance(error, dict)
        else error
        for error in errors
    ]


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Return FastAPI's request-validation failure as an ErrorEnvelope.

    Decision `0027` decision 6. FastAPI's default 422 body is
    `{"detail": [...]}`, which is not this project's error shape, and until
    this block it was reachable on every body-taking route while being
    declared nowhere in `contracts/openapi.json` — `0026` decision 8's
    "the error half is owed".

    The validation detail **is** placed on the envelope, unlike
    `unhandled_exception_handler` below, which withholds it. The distinction
    is deliberate: this error describes the caller's own request body, which
    the caller already has, so it leaks nothing the sender did not send. An
    unhandled exception describes the server's internals, which it does.
    """
    correlation_id = str(uuid.uuid4())
    envelope = ErrorEnvelope(
        code=ERR_REQUEST_VALIDATION,
        message="The request body failed validation.",
        detail=_without_documentation_urls(jsonable_encoder(exc.errors())),
        correlation_id=correlation_id,
    )
    logger.warning(
        "RequestValidationError [%s] %s %s",
        correlation_id,
        request.method,
        request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=envelope.model_dump(),
    )


async def unhandled_exception_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    """Catch unexpected exceptions at the API boundary and format as ErrorEnvelope.

    The exception's own message/detail is deliberately not placed on the
    response. It is logged under the correlation id instead, so a caller who
    needs the internal detail asks for it by correlation id through logs
    rather than reading it directly off the wire.
    """
    correlation_id = str(uuid.uuid4())
    logger.exception("Unhandled exception [%s]: %s", correlation_id, exc)
    envelope = ErrorEnvelope(
        code="ERR_INTERNAL_SERVER_ERROR",
        message="An unexpected internal error occurred.",
        detail=None,
        correlation_id=correlation_id,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=envelope.model_dump(),
    )


