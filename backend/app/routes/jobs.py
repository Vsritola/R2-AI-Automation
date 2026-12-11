"""Jobs route endpoints with real Job store integration and the dummy job.

`P9-G3`, `0075` decision 3. The dummy job **keeps its path and its declared
envelope** and stops being a special case: it is submitted through the same
`JobExecutor` every other job uses, instead of being driven by a bare
`asyncio.create_task` that bypassed the queue, the lease, the concurrency
classes and crash recovery. That bare-task shape is what made `/generate` a
stub for four blocks.

**Retiring the route was chosen at the operator's gate and then reversed**
once the cost was traced: four test modules stand on it -- a submit-and-cancel
pair, the `Job` envelope validated through a *real* submitted job, and the
proof that a non-generate job asked for a generate result is refused. This
repository does not settle for a weaker test, so the route was made real
instead.
"""

import asyncio
from typing import Protocol

from fastapi import APIRouter, status
from pydantic import BaseModel, ConfigDict

from backend.app.errors import APIException
from backend.app.executor import (
    ERR_JOB_NOT_FOUND,
    ERR_JOB_TERMINAL,
    ExecutorError,
    InvalidTransition,
    JobContext,
)
from backend.app.jobs import JobModel, job_store

router = APIRouter(tags=["jobs"])

#: The terminal states, as this module has always spelled them.
#:
#: `cancel_job` stopped reading this at `P16-I2`: the terminal check moved
#: inside `JobExecutor.request_cancel`, where it happens in the same writer
#: transaction as the write (`0151` decision 2). **The constant stays anyway,
#: and not out of sentiment** -- two test modules import it from here as the
#: shipped truth and would both break if it were deleted:
#: `test_executor_contract.py:45` asserts the executor's own `TERMINAL_STATES`
#: enum agrees with this set, and `test_ui_workspace.py:30` asserts the
#: page's `var TERMINAL_STATES` does. Both are `forbidden` to `P16-I2`, so a
#: session that tidied this away on the grounds that its last in-module
#: caller had gone would have broken two files it may not edit.
TERMINAL_STATES = {"succeeded", "failed", "cancelled"}

#: The registered task name. It is ALSO the value that reaches `JobModel.type`,
#: because `JobExecutor.submit` passes the task name as the job type -- so this
#: string is observable, and it is deliberately the same one
#: `create_job_async(job_type="dummy_simulation")` produced before. Changing it
#: would change the envelope, which this block may not do; it would also make
#: `/generate/{job_id}/result` stop refusing a dummy job, since that refusal
#: turns on `job.type != GENERATE_TASK_NAME`.
DUMMY_TASK_NAME = "dummy_simulation"

#: Ten steps, as before: nine progress reports and a completion.
_DUMMY_STEPS = 10

#: Kept at the hand-rolled version's value, and it is **load-bearing rather
#: than decorative**. The whole point of a demonstration job is that it runs
#: long enough to be watched and cancelled; drop the pause and it finishes
#: before a caller's cancel can land, which turns `test_jobs.py`'s
#: submit-then-cancel pair from a real test of cancellation into a race.
_DUMMY_STEP_SECONDS = 0.1


class DummyRequest(BaseModel):
    """The (empty) payload of `POST /jobs/dummy`.

    The executor validates every submission against a payload model, so the
    dummy needs one even though it carries nothing. `extra="forbid"` keeps it
    honest: this job takes no input and will not silently accept any.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)


class JobSubmitter(Protocol):
    """The two methods of `JobExecutor` this module needs to touch.

    `request_cancel` joined at `P16-I2` (`0151` decision 2). The module keeps
    its own narrow Protocol rather than importing `JobExecutor`, preserving
    the seam `routes/ingest.py` and `routes/generate.py` also use -- and only
    `backend/app/main.py` registers into this module, so no test substitutes
    a submitter that would now be missing the second method.
    """

    async def submit(self, task_name: str, payload: BaseModel) -> str: ...

    async def request_cancel(self, job_id: str) -> None: ...


# Bound by backend.app.main at import, mirroring routes/ingest.py and
# routes/generate.py.
_executor: JobSubmitter | None = None


def register_executor(executor: JobSubmitter) -> None:
    """Bind the executor this route submits to."""
    global _executor
    _executor = executor


async def dummy_task(ctx: JobContext, payload: DummyRequest) -> str | None:
    """Ten cancellable steps, then a result ref. The executor owns the rest.

    Everything this used to do to the job row by hand -- setting `running`,
    setting `succeeded`, writing `progress=1.0` and the `result_ref` -- is now
    the executor's, which is the point of the change. What remains is the work
    itself and the cancellation points.

    Cancellation is `ctx.checkpoint()` rather than re-reading the row and
    comparing its state. The old loop's read-then-decide had a window between
    the two, and returning early left the row in whatever state the canceller
    had written; `checkpoint` raises and the executor records the outcome.
    """
    for step in range(1, _DUMMY_STEPS):
        await asyncio.sleep(_DUMMY_STEP_SECONDS)
        await ctx.checkpoint()
        await ctx.report_progress(
            round(step / _DUMMY_STEPS, 2), f"Executing step {step}/{_DUMMY_STEPS}"
        )
    await ctx.checkpoint()
    return f"ref://dummy-results/{ctx.job_id}"


@router.post("/jobs/dummy", response_model=JobModel, status_code=status.HTTP_202_ACCEPTED)
async def submit_dummy_job() -> JobModel:
    """Submit a demonstrable cancellable dummy job."""
    if _executor is None:  # pragma: no cover - main binds this at import
        raise APIException(
            code="ERR_EXECUTOR_UNAVAILABLE",
            message="No job executor is bound to this process.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    job_id = await _executor.submit(DUMMY_TASK_NAME, DummyRequest())
    job = await job_store.get_job_async(job_id)
    if job is None:  # pragma: no cover - submit just created this row
        raise APIException(
            code="ERR_JOB_NOT_FOUND",
            message=f"Job {job_id} vanished between submission and read.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    return job


@router.get("/jobs/{job_id}", response_model=JobModel)
async def get_job_status(job_id: str):
    """Get real job status from SQLite Job Store."""
    job = await job_store.get_job_async(job_id)
    if not job:
        raise APIException(
            code="ERR_JOB_NOT_FOUND",
            message=f"Job with ID {job_id} was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return job


@router.post("/jobs/{job_id}/cancel", response_model=JobModel)
async def cancel_job(job_id: str):
    """Ask the executor to cancel a running or queued job.

    `DEF-66` and `P15B-08`, both closed at `P16-I2` by the same change
    (`0151` decisions 1 and 2). This route used to write `state="cancelled"`
    straight onto the row. Two things were wrong with that, and delegating to
    `JobExecutor.request_cancel` fixes both at once:

    - **It never set `cancel_requested`** (`DEF-66`), so a *running* handler
      never saw the flag its `checkpoint()` reads and ran to its own end
      underneath a row that already said `cancelled`. Invisible until now
      because every job the page could cancel finished in seconds; `P16-I2`
      gives the page a Cancel button on a deploy that waits fifteen minutes.
    - **Its terminal guard was a check-then-act outside the writer lock**
      (`P15B-08`): read the row, decide it is not terminal, then write. A job
      reaching `succeeded` in that window had its history overwritten by the
      very rewrite the old docstring claimed to have fixed.
      `request_cancel` reads, decides and writes inside **one**
      `_with_writer_transaction`.

    **What each state now answers.** A *queued* job comes back `cancelled` --
    there is no lease to interrupt, so the transition is immediate. A
    *running* job comes back **`running`**, with the flag set; cancellation is
    cooperative by design (`0011`) and the row turns `cancelled` when the task
    reaches its next checkpoint. That is a behaviour change, stated as one at
    `0151` decision 3: the route now returns the row as it truly is instead of
    reporting a state it had just written. The page holds the *stopping* state
    itself and keeps polling.

    **`except InvalidTransition` must precede `except ExecutorError`**, because
    the first subclasses the second. Reversed, a cancel on a terminal job would
    answer `404` instead of `409` -- and every test that reaches only the
    queued path would still pass. The mutation drill breaks it in exactly that
    direction.
    """
    if _executor is None:  # pragma: no cover - main binds this at import
        raise APIException(
            code="ERR_EXECUTOR_UNAVAILABLE",
            message="No job executor is bound to this process.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    try:
        await _executor.request_cancel(job_id)
    except InvalidTransition as exc:
        raise APIException(
            code=ERR_JOB_TERMINAL,
            message=(
                f"Job {job_id} is already in a terminal state and cannot be "
                "cancelled."
            ),
            status_code=status.HTTP_409_CONFLICT,
        ) from exc
    except ExecutorError as exc:
        raise APIException(
            code=ERR_JOB_NOT_FOUND,
            message=f"Job with ID {job_id} was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc

    job = await job_store.get_job_async(job_id)
    if job is None:  # pragma: no cover - request_cancel just read this row
        raise APIException(
            code=ERR_JOB_NOT_FOUND,
            message=f"Job {job_id} vanished between cancellation and read.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    return job
