"""Ingest route: walks a TwinCAT project into the graph store.

Decision `0027`. Until this block the route created a job and discarded its
payload; the job was never run because the executor's registry was empty at
runtime by design (`main.py`'s W1-E note, "a real `ingest` handler is W7's
work").

The queue is still entered exactly as `0007` requires — through
`JobExecutor.submit`, which calls `JobStore.create_job_async` itself
(`executor.py:543-547`). `JobStore` still mints the row, so the frozen `202`
/`Job` envelope is emitted unchanged.
"""

from typing import Protocol

from fastapi import APIRouter, status
from pydantic import BaseModel, ConfigDict, Field

from backend.app.errors import APIException
from backend.app.executor import JobContext
from backend.app.graph.project_walk import (
    ProjectPathRejectedError,
    ingest_project,
    resolve_project_dir,
)
from backend.app.graph.runtime import get_graph_store
from backend.app.jobs import JobModel, job_store

router = APIRouter(tags=["ingest"])

#: Registered on the executor by `backend.app.main`. Chosen to equal the
#: existing `job_type` so the minted row reads `"ingest"` exactly as it did
#: before this block: `submit` passes `task_name` positionally as
#: `job_type` (`executor.py:543-547`).
INGEST_TASK_NAME = "ingest"

ERR_PATH_REJECTED = "ERR_INGEST_PATH_REJECTED"


class IngestRequest(BaseModel):
    """The body of `POST /ingest` (decision `0027` decision 3).

    `project_path` is **relative to the configured `AUTOMATIONAI_PROJECTS_DIR`**,
    never absolute: decision `0027` decision 5. `extra="forbid"` so a caller
    that misspells the field is told, rather than having it ignored and an
    empty ingest reported as success.
    """

    model_config = ConfigDict(extra="forbid")

    project_path: str = Field(
        min_length=1,
        description=(
            "Project directory to ingest, relative to the configured "
            "AUTOMATIONAI_PROJECTS_DIR. Absolute paths and '..' escapes are "
            "refused."
        ),
    )


class JobSubmitter(Protocol):
    """The one method of `JobExecutor` this module needs to touch."""

    async def submit(self, task_name: str, payload: BaseModel) -> str: ...


# Bound by backend.app.main at import, mirroring shutdown.register_server.
_executor: JobSubmitter | None = None


def register_executor(executor: JobSubmitter) -> None:
    """Bind the executor this route submits to."""
    global _executor
    _executor = executor


async def ingest_task(ctx: JobContext, payload: IngestRequest) -> str | None:
    """Walk the requested project into the graph store.

    Re-runs the path guard rather than trusting the payload. The payload is
    durable and a job may be re-run after a crash-recovery reclaim
    (`JobContext.attempt`), so the value reaching this handler is not
    necessarily the value the route validated, and the configured root may
    have changed in between.
    """
    project_dir = resolve_project_dir(payload.project_path)
    summary = await ingest_project(
        get_graph_store(), project_dir, ctx.report_progress
    )
    return summary.project_dir


@router.post(
    "/ingest", response_model=JobModel, status_code=status.HTTP_202_ACCEPTED
)
async def trigger_ingest(request: IngestRequest) -> JobModel:
    """Submit an ingestion job for a project under the configured root.

    The path guard runs **here**, before a job row exists, so a rejected
    path is a synchronous `400` rather than a job the caller must poll only
    to find it failed.
    """
    try:
        resolve_project_dir(request.project_path)
    except ProjectPathRejectedError as exc:
        raise APIException(
            code=ERR_PATH_REJECTED,
            message=str(exc),
            status_code=status.HTTP_400_BAD_REQUEST,
        ) from exc

    if _executor is None:  # pragma: no cover - main binds this at import
        raise APIException(
            code="ERR_EXECUTOR_UNAVAILABLE",
            message="No job executor is bound to this process.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    job_id = await _executor.submit(INGEST_TASK_NAME, request)
    job = await job_store.get_job_async(job_id)
    if job is None:  # pragma: no cover - submit just created this row
        raise APIException(
            code="ERR_JOB_NOT_FOUND",
            message=f"Job {job_id} vanished between submission and read.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    return job
