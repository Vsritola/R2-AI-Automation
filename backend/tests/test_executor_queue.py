"""Exit-gate proofs for the job queue and executor (W1-E).

Proof 1 — one-at-a-time write lease, read-class parallelism, and the
configurable read concurrency cap. Proof 2 — cancellation that interrupts
real work, not just a row's state.

Every test constructs its own `JobExecutor` against an isolated temporary
`jobs.db`; none of them touch the session-wide singleton, so they cannot
contend with each other or with the route test modules.
"""

from __future__ import annotations

import asyncio
import json
import sqlite3
from pathlib import Path
from typing import Any

import pytest
from pydantic import BaseModel

from backend.app import executor as executor_module
from backend.app.errors import APIException
from backend.app.executor import (
    ERR_JOB_FAILED,
    ERR_JOB_LEASE_LOST,
    JOB_ERROR_CODES,
    JobCancelled,
    JobClass,
    JobExecutor,
    TaskRegistry,
)
from backend.app.jobs import JobModel, JobStore

pytestmark = pytest.mark.anyio


class RoleTaskPayload(BaseModel):
    role: str


class LoopPayload(BaseModel):
    n: int


class EmptyPayload(BaseModel):
    pass


async def _wait_for_terminal(
    store: JobStore, job_id: str, timeout: float = 2.0
) -> JobModel:
    """Poll the row until it reaches a terminal state, or raise on timeout."""

    async def _poll() -> JobModel:
        while True:
            job = await store.get_job_async(job_id)
            if job is not None and job.state in {
                "succeeded",
                "failed",
                "cancelled",
            }:
                return job
            await asyncio.sleep(0.005)

    return await asyncio.wait_for(_poll(), timeout=timeout)


# --- Proof 1: one-at-a-time write lease ------------------------------------


async def test_two_write_jobs_do_not_overlap(tmp_path: Path):
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    order: list[tuple[str, str]] = []
    started: dict[str, asyncio.Event] = {"A": asyncio.Event(), "B": asyncio.Event()}
    release: dict[str, asyncio.Event] = {"A": asyncio.Event(), "B": asyncio.Event()}

    async def write_handler(ctx: Any, payload: RoleTaskPayload) -> str | None:
        order.append((payload.role, "start"))
        started[payload.role].set()
        await release[payload.role].wait()
        order.append((payload.role, "end"))
        return None

    registry.register("write_task", write_handler, JobClass.WRITE, RoleTaskPayload)

    await executor.start()
    try:
        job_a = await executor.submit("write_task", RoleTaskPayload(role="A"))
        job_b = await executor.submit("write_task", RoleTaskPayload(role="B"))

        await asyncio.wait_for(started["A"].wait(), timeout=2.0)
        # At most one write-class lease exists at any moment: B cannot have
        # started while A's write lease is still held.
        assert not started["B"].is_set()

        release["A"].set()
        await asyncio.wait_for(started["B"].wait(), timeout=2.0)
        release["B"].set()

        job_a_row = await _wait_for_terminal(store, job_a)
        job_b_row = await _wait_for_terminal(store, job_b)
        assert job_a_row.state == "succeeded"
        assert job_b_row.state == "succeeded"
    finally:
        await executor.stop()

    assert order == [("A", "start"), ("A", "end"), ("B", "start"), ("B", "end")]


async def test_read_and_write_jobs_overlap(tmp_path: Path):
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    started: dict[str, asyncio.Event] = {"W": asyncio.Event(), "R": asyncio.Event()}
    release: dict[str, asyncio.Event] = {"W": asyncio.Event(), "R": asyncio.Event()}

    async def combo_handler(ctx: Any, payload: RoleTaskPayload) -> str | None:
        started[payload.role].set()
        await release[payload.role].wait()
        return None

    registry.register("write_task2", combo_handler, JobClass.WRITE, RoleTaskPayload)
    registry.register("read_task2", combo_handler, JobClass.READ, RoleTaskPayload)

    await executor.start()
    try:
        job_w = await executor.submit("write_task2", RoleTaskPayload(role="W"))
        job_r = await executor.submit("read_task2", RoleTaskPayload(role="R"))

        # Both must start without either being released first -- proving
        # the read-class job runs in parallel with the write-class job
        # rather than everything being globally serialized.
        await asyncio.wait_for(started["W"].wait(), timeout=2.0)
        await asyncio.wait_for(started["R"].wait(), timeout=2.0)

        release["W"].set()
        release["R"].set()

        job_w_row = await _wait_for_terminal(store, job_w)
        job_r_row = await _wait_for_terminal(store, job_r)
        assert job_w_row.state == "succeeded"
        assert job_r_row.state == "succeeded"
    finally:
        await executor.stop()


async def test_read_concurrency_capped_at_configured_limit(tmp_path: Path):
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, max_concurrent_read_jobs=2, store=store)

    started: dict[str, asyncio.Event] = {
        "X": asyncio.Event(),
        "Y": asyncio.Event(),
        "Z": asyncio.Event(),
    }
    release: dict[str, asyncio.Event] = {
        "X": asyncio.Event(),
        "Y": asyncio.Event(),
        "Z": asyncio.Event(),
    }
    current = 0
    peak = 0

    async def read_handler(ctx: Any, payload: RoleTaskPayload) -> str | None:
        nonlocal current, peak
        current += 1
        peak = max(peak, current)
        started[payload.role].set()
        await release[payload.role].wait()
        current -= 1
        return None

    registry.register("read_task3", read_handler, JobClass.READ, RoleTaskPayload)

    await executor.start()
    try:
        job_x = await executor.submit("read_task3", RoleTaskPayload(role="X"))
        job_y = await executor.submit("read_task3", RoleTaskPayload(role="Y"))
        job_z = await executor.submit("read_task3", RoleTaskPayload(role="Z"))

        await asyncio.wait_for(started["X"].wait(), timeout=2.0)
        await asyncio.wait_for(started["Y"].wait(), timeout=2.0)
        # The third read job must not have been leased: the cap is 2.
        assert not started["Z"].is_set()
        assert peak == 2

        release["X"].set()
        await asyncio.wait_for(started["Z"].wait(), timeout=2.0)
        release["Y"].set()
        release["Z"].set()

        for job_id in (job_x, job_y, job_z):
            row = await _wait_for_terminal(store, job_id)
            assert row.state == "succeeded"
    finally:
        await executor.stop()

    assert peak == 2


# --- Proof 2: real cancellation ---------------------------------------------


async def test_cancel_running_job_stops_work_and_marks_cancelled(tmp_path: Path):
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    counter = {"value": 0}
    n_total = 100_000

    async def loop_handler(ctx: Any, payload: LoopPayload) -> str | None:
        for i in range(payload.n):
            counter["value"] = i + 1
            await asyncio.sleep(0)  # cooperative yield so a cancel can land
            await ctx.checkpoint()
        return None

    registry.register("loop_task", loop_handler, JobClass.READ, LoopPayload)

    await executor.start()
    try:
        job_id = await executor.submit("loop_task", LoopPayload(n=n_total))

        # Let the handler make real progress before cancelling.
        await asyncio.sleep(0.02)
        assert 0 < counter["value"] < n_total

        await executor.request_cancel(job_id)

        job = await _wait_for_terminal(store, job_id)
        assert job.state == "cancelled"
        # The counter that matters: work actually stopped short of N.
        assert counter["value"] < n_total
    finally:
        await executor.stop()


async def test_cancel_reraised_after_catch_still_lands_on_cancelled(tmp_path: Path):
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    cleanup_called = {"value": False}

    async def reraise_handler(ctx: Any, payload: LoopPayload) -> str | None:
        try:
            for _ in range(payload.n):
                await asyncio.sleep(0)
                await ctx.checkpoint()
            return None
        except JobCancelled:
            cleanup_called["value"] = True
            raise

    registry.register("reraise_task", reraise_handler, JobClass.READ, LoopPayload)

    await executor.start()
    try:
        job_id = await executor.submit("reraise_task", LoopPayload(n=100_000))
        await asyncio.sleep(0.02)
        await executor.request_cancel(job_id)

        job = await _wait_for_terminal(store, job_id)
        assert job.state == "cancelled"
        assert cleanup_called["value"] is True
    finally:
        await executor.stop()


async def test_cancel_from_queued_never_starts_handler(tmp_path: Path):
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    # Deliberately never started: with no worker loop running, a leased
    # invocation of the handler is structurally impossible, not merely
    # unlikely. `migrate()` is called directly (sync, no worker loop) so
    # `submit` has the additive queue columns to write into.
    executor = JobExecutor(registry, store=store)
    executor.migrate()

    invoked = {"value": False}

    async def never_handler(ctx: Any, payload: EmptyPayload) -> str | None:
        invoked["value"] = True
        return None

    registry.register("never_task", never_handler, JobClass.READ, EmptyPayload)

    job_id = await executor.submit("never_task", EmptyPayload())
    await executor.request_cancel(job_id)

    job = await store.get_job_async(job_id)
    assert job is not None
    assert job.state == "cancelled"
    assert invoked["value"] is False


# --- Guard two: a graceful stop() closes the row it interrupted -----------------
# (P16R-G, 0168 decision 3, P16M5-01)


def _raw_row(db_path: str, job_id: str) -> dict[str, Any]:
    """Every column of a row, lease columns included, which `JobModel` omits."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        assert row is not None
        return dict(row)
    finally:
        conn.close()


def _error_of(row: dict[str, Any]) -> dict[str, Any] | None:
    return json.loads(row["error_json"]) if row["error_json"] else None


@pytest.mark.parametrize(
    "one_execution", [False, True], ids=["unmarked", "one_execution"]
)
async def test_p16rg_a_graceful_stop_closes_the_interrupted_row_before_stop_returns(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, one_execution: bool
):
    """`0168` decision 3 (`0161` decision 8 answer 7, `P16M5-01`), and X2's fork
    answered (a): EVERY task, not only the marked ones -- which is what the
    parametrisation pins.

    A handler blocked on an event never reaches a checkpoint; `stop()` drains
    (patched short) and cancels it. On the base the row stayed `running` under
    the exiting worker's lease and a later `start()` re-ran the handler from
    its beginning. Now, before `stop()` returns, the row is `failed` with
    `ERR_JOB_LEASE_LOST`, a sentence naming the shutdown, and both lease
    columns NULL -- no process holds it -- and a second `start()` on the same
    store enters the handler no second time.
    """
    monkeypatch.setattr(executor_module, "STOP_DRAIN_TIMEOUT_SECONDS", 0.1)
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    entries = {"handler": 0, "saw_cancel": 0}
    started = asyncio.Event()
    release = asyncio.Event()

    async def blocking_handler(ctx: Any, payload: EmptyPayload) -> str | None:
        entries["handler"] += 1
        started.set()
        try:
            await release.wait()
        except asyncio.CancelledError:
            entries["saw_cancel"] += 1
            raise
        return "done"

    registry.register(
        "blocking_task",
        blocking_handler,
        JobClass.READ,
        EmptyPayload,
        one_execution=one_execution,
    )

    await executor.start()
    job_id = await executor.submit("blocking_task", EmptyPayload())
    await asyncio.wait_for(started.wait(), timeout=2.0)
    live = _raw_row(store.db_path, job_id)
    assert live["state"] == "running"
    assert live["lease_owner"] is not None

    await executor.stop()

    row = _raw_row(store.db_path, job_id)
    assert entries["saw_cancel"] == 1
    assert row["state"] == "failed"
    error = _error_of(row)
    assert error is not None
    assert error["code"] == ERR_JOB_LEASE_LOST
    assert "shutdown" in error["message"]
    assert "submit it again" in error["message"]
    assert ("not re-run without a person" in error["message"]) is one_execution
    assert row["lease_owner"] is None
    assert row["lease_expires_at"] is None
    assert int(row["attempt"]) == 1

    # The process starts again on the same store: nothing is re-leased, the
    # handler is not entered a second time, and the row reads as it was closed.
    release.set()
    await executor.start()
    try:
        await asyncio.sleep(0.2)
    finally:
        await executor.stop()
    after = _raw_row(store.db_path, job_id)
    assert entries["handler"] == 1
    assert after["state"] == "failed"
    assert int(after["attempt"]) == 1


async def test_p16rg_a_graceful_stop_honours_a_cancel_the_handler_never_reached(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    """The flag honoured over a shutdown, as `P15C-05` honours it over a crash.

    A cancel requested while the handler was blocked -- no checkpoint ever saw
    it -- makes the closed row `cancelled`, not `failed`, with the lease
    released. On the base the row stayed `running` and was moved to
    `cancelled` only by the NEXT start's reclaim, never by the stop itself.
    """
    monkeypatch.setattr(executor_module, "STOP_DRAIN_TIMEOUT_SECONDS", 0.1)
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    entries = {"handler": 0}
    started = asyncio.Event()
    release = asyncio.Event()

    async def blocking_handler(ctx: Any, payload: EmptyPayload) -> str | None:
        entries["handler"] += 1
        started.set()
        await release.wait()
        return "done"

    registry.register("blocking_task", blocking_handler, JobClass.READ, EmptyPayload)

    await executor.start()
    job_id = await executor.submit("blocking_task", EmptyPayload())
    await asyncio.wait_for(started.wait(), timeout=2.0)
    await executor.request_cancel(job_id)
    flagged = _raw_row(store.db_path, job_id)
    assert flagged["state"] == "running"
    assert int(flagged["cancel_requested"]) == 1

    await executor.stop()

    row = _raw_row(store.db_path, job_id)
    assert row["state"] == "cancelled"
    assert row["error_json"] is None
    assert row["lease_owner"] is None
    assert row["lease_expires_at"] is None

    release.set()
    await executor.start()
    try:
        await asyncio.sleep(0.2)
    finally:
        await executor.stop()
    assert entries["handler"] == 1
    assert _raw_row(store.db_path, job_id)["state"] == "cancelled"


async def test_p16rg_run_reraises_the_cancellation_after_closing_the_row(tmp_path: Path):
    """The arm closes the row and then RE-RAISES: the task `stop()` cancelled
    ends cancelled, as asyncio's contract requires, rather than reporting a
    normal return for work that was interrupted. Driven on `run()` directly
    under the executor's own lease, so the assertion is on the coroutine's
    outcome and not only on the row.
    """
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    started = asyncio.Event()
    release = asyncio.Event()

    async def blocking_handler(ctx: Any, payload: EmptyPayload) -> str | None:
        started.set()
        await release.wait()
        return "done"

    registry.register("blocking_task", blocking_handler, JobClass.READ, EmptyPayload)
    executor.migrate()

    job_id = await executor.submit("blocking_task", EmptyPayload())
    assert await executor.lease_next("worker-direct") == job_id
    task = asyncio.create_task(executor.run(job_id, "worker-direct"))
    await asyncio.wait_for(started.wait(), timeout=2.0)

    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert task.cancelled()

    row = _raw_row(store.db_path, job_id)
    assert row["state"] == "failed"
    error = _error_of(row)
    assert error is not None
    assert error["code"] == ERR_JOB_LEASE_LOST
    assert row["lease_owner"] is None
    assert row["lease_expires_at"] is None


# --- The rider: an APIException keeps its own code ---------------------------
# (P16R-G, 0168 decision 4, P16M5-03)


async def test_p16rg_an_api_exception_from_a_handler_keeps_its_own_code_on_the_row(
    tmp_path: Path,
):
    """`P16M5-03`'s rider (`0168` decision 4): a domain exception a task lets
    escape reaches the row with the exception's own code and message. On the
    base it landed as the blanket `ERR_JOB_FAILED`, the code lost.
    """
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    async def api_handler(ctx: Any, payload: EmptyPayload) -> str | None:
        raise APIException(code="ERR_PROBE_OWN_CODE", message="the handler's own sentence")

    registry.register("api_task", api_handler, JobClass.READ, EmptyPayload)

    await executor.start()
    try:
        job_id = await executor.submit("api_task", EmptyPayload())
        await _wait_for_terminal(store, job_id)
    finally:
        await executor.stop()

    row = _raw_row(store.db_path, job_id)
    assert row["state"] == "failed"
    error = _error_of(row)
    assert error is not None
    assert error["code"] == "ERR_PROBE_OWN_CODE"
    assert error["message"] == "the handler's own sentence"


async def test_p16rg_a_deploy_refusal_still_reaches_the_row_with_the_guards_own_code(
    tmp_path: Path,
):
    """`0162` decision 6's wrapper is an `ExecutorError` and is answered by the
    arm it always was, in front of the new one: the interlock's own code
    reaches the row unchanged by this row (X3's last clause).
    """
    from backend.app.sitl.deploy import DeployRefused

    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    async def refused_handler(ctx: Any, payload: EmptyPayload) -> str | None:
        raise DeployRefused(
            APIException(code="ERR_PROBE_GUARD_CODE", message="refused by the guard")
        )

    registry.register("refused_task", refused_handler, JobClass.READ, EmptyPayload)

    await executor.start()
    try:
        job_id = await executor.submit("refused_task", EmptyPayload())
        await _wait_for_terminal(store, job_id)
    finally:
        await executor.stop()

    row = _raw_row(store.db_path, job_id)
    assert row["state"] == "failed"
    error = _error_of(row)
    assert error is not None
    assert error["code"] == "ERR_PROBE_GUARD_CODE"
    assert error["message"] == "refused by the guard"


async def test_p16rg_a_plain_exception_is_the_generic_failure_and_its_code_is_the_declared_constant(
    tmp_path: Path,
):
    """The blanket arm writes `ERR_JOB_FAILED`, now a declared member of
    `JOB_ERROR_CODES` rather than a bare literal at the write site (`0168`
    decision 4): the constant is in the set, and a `RuntimeError` lands it.
    """
    assert ERR_JOB_FAILED in JOB_ERROR_CODES

    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    async def plain_handler(ctx: Any, payload: EmptyPayload) -> str | None:
        raise RuntimeError("boom")

    registry.register("plain_task", plain_handler, JobClass.READ, EmptyPayload)

    await executor.start()
    try:
        job_id = await executor.submit("plain_task", EmptyPayload())
        await _wait_for_terminal(store, job_id)
    finally:
        await executor.stop()

    row = _raw_row(store.db_path, job_id)
    assert row["state"] == "failed"
    error = _error_of(row)
    assert error is not None
    assert error["code"] == ERR_JOB_FAILED
    assert error["message"] == "boom"
