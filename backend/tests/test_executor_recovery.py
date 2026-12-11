"""Crash-recovery, migration, and state-machine proofs for W1-E (S2-1).

Exit-gate evidence 3 (state machine against a live `jobs.db`), 4 (crash
recovery), and 5 (migration) from the W1-E block brief. Every test constructs
its own `JobExecutor` against an isolated temporary `jobs.db`; none touch the
session-wide singleton.
"""

from __future__ import annotations

import datetime
import sqlite3
from pathlib import Path
from typing import Any

import pytest
from pydantic import BaseModel

from backend.app.executor import (
    ERR_JOB_ATTEMPTS_EXHAUSTED,
    ERR_JOB_REEXECUTION_REFUSED,
    ERR_JOB_TERMINAL,
    JOBS_SCHEMA_COMPONENT,
    JOBS_SCHEMA_VERSION,
    QUEUE_COLUMNS,
    InvalidTransition,
    JobClass,
    JobExecutor,
    TaskRegistry,
)
from backend.app.jobs import JobStore

pytestmark = pytest.mark.anyio


class EmptyPayload(BaseModel):
    pass


def _raw_row(db_path: str, job_id: str) -> dict[str, Any]:
    """Snapshot every column of a row as a plain dict, for equality checks."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        assert row is not None
        return dict(row)
    finally:
        conn.close()


def _table_columns(db_path: str) -> set[str]:
    conn = sqlite3.connect(db_path)
    try:
        return {row[1] for row in conn.execute("PRAGMA table_info(jobs)")}
    finally:
        conn.close()


def _schema_version(db_path: str) -> int | None:
    conn = sqlite3.connect(db_path)
    try:
        row = conn.execute(
            "SELECT version FROM schema_meta WHERE component = ?",
            (JOBS_SCHEMA_COMPONENT,),
        ).fetchone()
        return None if row is None else int(row[0])
    finally:
        conn.close()


def _force_expired_lease(db_path: str, job_id: str, *, attempt: int | None = None) -> None:
    """Directly rewrite a running row's lease into the past.

    Simulates a crashed worker: the row is `running`, but its lease expired
    before this process could renew it. Bypassing the writer lock here is
    deliberate -- it is how the test manufactures the exact precondition
    `reclaim_expired_leases()` exists to detect.
    """
    expired = (
        datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=1)
    ).isoformat()
    conn = sqlite3.connect(db_path)
    try:
        if attempt is not None:
            conn.execute(
                "UPDATE jobs SET lease_expires_at = ?, attempt = ? WHERE id = ?",
                (expired, attempt, job_id),
            )
        else:
            conn.execute(
                "UPDATE jobs SET lease_expires_at = ? WHERE id = ?",
                (expired, job_id),
            )
        conn.commit()
    finally:
        conn.close()


# --- Migration ---------------------------------------------------------


async def test_migrate_adds_exactly_six_columns_and_stamps_version(tmp_path: Path):
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    executor = JobExecutor(store=store)

    executor.migrate()

    columns = _table_columns(store.db_path)
    additive = {name for name, _definition in QUEUE_COLUMNS}
    assert additive == {
        "task_name",
        "payload_json",
        "cancel_requested",
        "lease_owner",
        "lease_expires_at",
        "attempt",
    }
    assert additive <= columns
    base = {
        "id", "type", "state", "progress", "phase_text",
        "created_at", "updated_at", "result_ref", "error_json",
    }
    assert columns == base | additive

    assert _schema_version(store.db_path) == JOBS_SCHEMA_VERSION


async def test_migrate_second_call_is_noop(tmp_path: Path):
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    executor = JobExecutor(store=store)

    executor.migrate()
    conn = sqlite3.connect(store.db_path)
    try:
        before = conn.execute(
            "SELECT updated_at FROM schema_meta WHERE component = ?",
            (JOBS_SCHEMA_COMPONENT,),
        ).fetchone()[0]
    finally:
        conn.close()

    executor.migrate()  # must not raise "duplicate column name"

    conn = sqlite3.connect(store.db_path)
    try:
        after = conn.execute(
            "SELECT updated_at FROM schema_meta WHERE component = ?",
            (JOBS_SCHEMA_COMPONENT,),
        ).fetchone()[0]
    finally:
        conn.close()

    assert before == after  # a true no-op writes nothing


async def test_migrate_rebuilds_on_newer_or_unrecognised_stamp(tmp_path: Path):
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    executor = JobExecutor(store=store)
    executor.migrate()

    job = await store.create_job_async("probe", task_name="probe", payload={})
    assert _raw_row(store.db_path, job.id)["id"] == job.id

    conn = sqlite3.connect(store.db_path)
    try:
        conn.execute(
            "UPDATE schema_meta SET version = 999 WHERE component = ?",
            (JOBS_SCHEMA_COMPONENT,),
        )
        conn.commit()
    finally:
        conn.close()

    executor.migrate()

    # The rebuild dropped and recreated the table rather than writing against
    # an unknown layout -- the pre-existing row is observably gone.
    conn = sqlite3.connect(store.db_path)
    try:
        remaining = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
    finally:
        conn.close()
    assert remaining == 0

    assert _schema_version(store.db_path) == JOBS_SCHEMA_VERSION
    assert {name for name, _definition in QUEUE_COLUMNS} <= _table_columns(store.db_path)


# --- Crash recovery ------------------------------------------------------


async def test_reclaim_returns_expired_lease_to_queued_below_max_attempts(
    tmp_path: Path,
):
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    async def handler(ctx, payload):  # pragma: no cover - never runs
        return None

    registry.register("recover_task", handler, JobClass.READ, EmptyPayload)
    executor.migrate()

    job_id = await executor.submit("recover_task", EmptyPayload())
    leased = await executor.lease_next("worker-crashed")
    assert leased == job_id

    row = _raw_row(store.db_path, job_id)
    assert row["state"] == "running"
    assert int(row["attempt"]) == 1

    _force_expired_lease(store.db_path, job_id)

    count = await executor.reclaim_expired_leases()
    assert count == 1

    row = _raw_row(store.db_path, job_id)
    assert row["state"] == "queued"
    assert row["lease_owner"] is None
    assert row["lease_expires_at"] is None
    assert int(row["attempt"]) == 1  # preserved, not re-incremented by reclaim


async def test_reclaim_at_max_attempts_fails_with_attempts_exhausted(tmp_path: Path):
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    async def handler(ctx, payload):  # pragma: no cover - never runs
        return None

    registry.register("exhaust_task", handler, JobClass.READ, EmptyPayload)
    executor.migrate()

    job_id = await executor.submit("exhaust_task", EmptyPayload())
    leased = await executor.lease_next("worker-crashed")
    assert leased == job_id

    # Force the row to look like it has already exhausted its retries.
    from backend.app.executor import MAX_ATTEMPTS

    _force_expired_lease(store.db_path, job_id, attempt=MAX_ATTEMPTS)

    count = await executor.reclaim_expired_leases()
    assert count == 1

    row = _raw_row(store.db_path, job_id)
    assert row["state"] == "failed"
    assert row["error_json"] is not None
    import json

    error = json.loads(row["error_json"])
    assert error["code"] == ERR_JOB_ATTEMPTS_EXHAUSTED


async def test_reclaim_leaves_valid_lease_untouched(tmp_path: Path):
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    async def handler(ctx, payload):  # pragma: no cover - never runs
        return None

    registry.register("valid_task", handler, JobClass.READ, EmptyPayload)
    executor.migrate()

    job_id = await executor.submit("valid_task", EmptyPayload())
    await executor.lease_next("worker-alive")

    before = _raw_row(store.db_path, job_id)
    assert before["state"] == "running"

    count = await executor.reclaim_expired_leases()
    assert count == 0

    after = _raw_row(store.db_path, job_id)
    assert after == before  # completely untouched


async def test_expired_lease_stops_counting_toward_the_class_cap(tmp_path: Path):
    """P15R-B X1 (P15C-01): a restart inside the lease window cannot starve a lane.

    The crash the recovery was built for: a worker dies mid-job and the
    supervisor relaunches the process INSIDE the lease window, so startup
    reclamation sees a valid lease and -- correctly -- skips the row. Before
    P15R-B nothing ever looked again: the stranded `running` row counted
    toward its class cap for the process lifetime, and for the write class
    (cap 1) every later job of that class queued forever. `lease_next`'s
    census now reads `lease_expires_at`, so an expired lease no longer
    holds the lane.
    """
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()

    async def handler(ctx, payload):  # pragma: no cover - never runs
        return None

    registry.register("write_task", handler, JobClass.WRITE, EmptyPayload)

    crashed = JobExecutor(registry, store=store)
    crashed.migrate()
    stranded_id = await crashed.submit("write_task", EmptyPayload())
    assert await crashed.lease_next("worker-crashed") == stranded_id
    # The process dies here: nothing marks the row, the lease stays valid.

    restarted = JobExecutor(registry, store=store)
    restarted.migrate()
    # The restart lands inside the lease window: reclaim sees a valid lease
    # and rightly touches nothing. This is the half no earlier test drove --
    # every existing reclaim test hand-expires the lease BEFORE recovery runs.
    assert await restarted.reclaim_expired_leases() == 0
    assert _raw_row(store.db_path, stranded_id)["state"] == "running"

    # While the lease is valid the stranded row DOES hold the write lane
    # (cap 1): a second write job must not lease.
    second_id = await restarted.submit("write_task", EmptyPayload())
    assert await restarted.lease_next("worker-restarted") is None

    # The lease expires. Nothing re-runs reclaim -- that is the defect's
    # exact shape -- and the census alone must free the lane.
    _force_expired_lease(store.db_path, stranded_id)
    assert await restarted.lease_next("worker-restarted") == second_id


async def test_reclaim_moves_a_cancelled_then_crashed_row_to_cancelled(
    tmp_path: Path,
):
    """P15R-B X2 (P15C-05): recovery honors a cancel the crash interrupted.

    The user cancels a running job; the crash arrives before any checkpoint
    observes the flag; the restart lands after lease expiry. Before P15R-B
    reclaim returned the row to `queued` with `cancel_requested` still set --
    a state no other path produces and none inspected -- so the job was
    re-leased and re-ran its side effects from the start. Reclaim now reads
    the flag: the row becomes `cancelled` and no handler ever runs.
    """
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    ran = {"handler": False}

    async def handler(ctx, payload):
        ran["handler"] = True
        return None

    registry.register("cancelled_task", handler, JobClass.READ, EmptyPayload)
    executor.migrate()

    job_id = await executor.submit("cancelled_task", EmptyPayload())
    assert await executor.lease_next("worker-crashed") == job_id

    await executor.request_cancel(job_id)
    row = _raw_row(store.db_path, job_id)
    assert row["state"] == "running"  # from running, cancel only sets the flag
    assert int(row["cancel_requested"]) == 1

    _force_expired_lease(store.db_path, job_id)

    count = await executor.reclaim_expired_leases()
    assert count == 1

    row = _raw_row(store.db_path, job_id)
    assert row["state"] == "cancelled"

    # Nothing is left to lease, and the cancelled work was never re-run.
    assert await executor.lease_next("worker-restarted") is None
    assert ran["handler"] is False


# --- Guard one: one execution per approval (P16R-G, 0168 decision 2) --------


async def _terminal_row(db_path: str, job_id: str, timeout: float = 2.0) -> dict[str, Any]:
    """Poll a row until it is terminal, or raise on timeout."""
    import asyncio

    async def _poll() -> dict[str, Any]:
        while True:
            row = _raw_row(db_path, job_id)
            if row["state"] in ("succeeded", "failed", "cancelled"):
                return row
            await asyncio.sleep(0.005)

    return await asyncio.wait_for(_poll(), timeout=timeout)


async def test_p16rg_a_one_execution_task_is_refused_on_its_second_attempt_before_the_handler(
    tmp_path: Path,
):
    """`0168` decision 2 (`0161` decision 8 answer 7, `P16M5-01`): the review's
    probe D with the run marked one-execution.

    A running row, a dead owner, an expired lease, no cancel flag, attempt 1.
    On the base that shape read `succeeded attempt=2 handler-runs=1`: the
    handler ran again with no operator action. Now `start()`'s reclaim returns
    the row to `queued` exactly as before (the reclaim pin above is unchanged),
    the worker leases it as attempt 2, and `run()` refuses it BEFORE the
    handler: `failed`, the refusal's own code, and the handler entered zero
    times. The sentence says what happened and what to do.
    """
    import json

    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    runs = {"handler": 0}

    async def handler(ctx, payload):
        runs["handler"] += 1
        return "done"

    registry.register(
        "controller_run", handler, JobClass.READ, EmptyPayload, one_execution=True
    )
    executor.migrate()

    job_id = await executor.submit("controller_run", EmptyPayload())
    assert await executor.lease_next("worker-dead") == job_id
    _force_expired_lease(store.db_path, job_id)
    before = _raw_row(store.db_path, job_id)
    assert before["state"] == "running"
    assert int(before["attempt"]) == 1
    assert int(before["cancel_requested"]) == 0

    await executor.start()
    try:
        row = await _terminal_row(store.db_path, job_id)
    finally:
        await executor.stop()

    assert row["state"] == "failed"
    assert int(row["attempt"]) == 2
    assert runs["handler"] == 0
    error = json.loads(row["error_json"])
    assert error["code"] == ERR_JOB_REEXECUTION_REFUSED
    message = error["message"]
    assert "earlier attempt" in message
    assert "writes a controller" in message
    assert "not re-run without a person" in message
    assert "submit it again" in message


async def test_p16rg_a_task_not_marked_one_execution_is_still_retried_after_a_crash(
    tmp_path: Path,
):
    """Guard one's width from the other side: the same shape WITHOUT the mark
    keeps `0011` section 4's reclaim-and-retry -- `succeeded`, attempt 2, the
    handler run once by the retry. Nine of the ten registered tasks are this
    case, and this pin is what keeps the guard from widening by accident.
    """
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    runs = {"handler": 0}

    async def handler(ctx, payload):
        runs["handler"] += 1
        return "done"

    registry.register("plain_task", handler, JobClass.READ, EmptyPayload)
    executor.migrate()

    job_id = await executor.submit("plain_task", EmptyPayload())
    assert await executor.lease_next("worker-dead") == job_id
    _force_expired_lease(store.db_path, job_id)

    await executor.start()
    try:
        row = await _terminal_row(store.db_path, job_id)
    finally:
        await executor.stop()

    assert row["state"] == "succeeded"
    assert int(row["attempt"]) == 2
    assert runs["handler"] == 1
    assert row["error_json"] is None


async def test_p16rg_a_one_execution_task_runs_once_on_its_first_attempt(tmp_path: Path):
    """The mark refuses a SECOND attempt and nothing else: submitted and leased
    normally, a marked task runs once, succeeds, and reads attempt 1."""
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    runs = {"handler": 0}

    async def handler(ctx, payload):
        runs["handler"] += 1
        return "done"

    registry.register(
        "controller_run", handler, JobClass.READ, EmptyPayload, one_execution=True
    )

    await executor.start()
    try:
        job_id = await executor.submit("controller_run", EmptyPayload())
        row = await _terminal_row(store.db_path, job_id)
    finally:
        await executor.stop()

    assert row["state"] == "succeeded"
    assert int(row["attempt"]) == 1
    assert runs["handler"] == 1
    assert row["result_ref"] == "done"


# --- Lease loss detected at checkpoint ------------------------------------


async def test_lease_lost_raised_at_checkpoint_when_owner_changes(tmp_path: Path):
    import asyncio

    from backend.app.executor import LeaseLost

    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    reached_first = asyncio.Event()
    release = asyncio.Event()
    caught: dict[str, BaseException | None] = {"error": None}

    async def flaky_handler(ctx, payload):
        await ctx.checkpoint()
        reached_first.set()
        await release.wait()
        try:
            await ctx.checkpoint()
        except LeaseLost as exc:
            caught["error"] = exc
            raise

    registry.register("flaky_task", flaky_handler, JobClass.READ, EmptyPayload)

    await executor.start()
    try:
        job_id = await executor.submit("flaky_task", EmptyPayload())
        await asyncio.wait_for(reached_first.wait(), timeout=2.0)

        # Simulate another worker reclaiming the lease out from under this
        # one -- direct write, deliberately bypassing the writer lock, is
        # how the test manufactures the exact race `checkpoint()` guards.
        conn = sqlite3.connect(store.db_path)
        try:
            conn.execute(
                "UPDATE jobs SET lease_owner = ? WHERE id = ?",
                ("someone-else", job_id),
            )
            conn.commit()
        finally:
            conn.close()

        release.set()

        async def _caught() -> bool:
            while caught["error"] is None:
                await asyncio.sleep(0.005)
            return True

        await asyncio.wait_for(_caught(), timeout=2.0)
        assert isinstance(caught["error"], LeaseLost)
    finally:
        await executor.stop()


# --- Terminal-row immutability (exit-gate evidence 3) ---------------------


async def test_cancel_on_succeeded_row_rejected_and_row_unchanged(tmp_path: Path):
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    async def ok_handler(ctx, payload):
        return "done"

    registry.register("ok_task", ok_handler, JobClass.READ, EmptyPayload)

    await executor.start()
    try:
        job_id = await executor.submit("ok_task", EmptyPayload())

        async def _terminal() -> bool:
            while True:
                row = _raw_row(store.db_path, job_id)
                if row["state"] == "succeeded":
                    return True
                import asyncio

                await asyncio.sleep(0.005)

        import asyncio

        await asyncio.wait_for(_terminal(), timeout=2.0)

        before = _raw_row(store.db_path, job_id)
        with pytest.raises(InvalidTransition) as excinfo:
            await executor.request_cancel(job_id)
        assert excinfo.value.code == ERR_JOB_TERMINAL

        after = _raw_row(store.db_path, job_id)
        assert after == before
    finally:
        await executor.stop()


async def test_cancel_on_failed_row_rejected_and_row_unchanged(tmp_path: Path):
    import asyncio

    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    async def bad_handler(ctx, payload):
        raise RuntimeError("boom")

    registry.register("bad_task", bad_handler, JobClass.READ, EmptyPayload)

    await executor.start()
    try:
        job_id = await executor.submit("bad_task", EmptyPayload())

        async def _terminal() -> bool:
            while True:
                row = _raw_row(store.db_path, job_id)
                if row["state"] == "failed":
                    return True
                await asyncio.sleep(0.005)

        await asyncio.wait_for(_terminal(), timeout=2.0)

        before = _raw_row(store.db_path, job_id)
        assert before["error_json"] is not None
        with pytest.raises(InvalidTransition) as excinfo:
            await executor.request_cancel(job_id)
        assert excinfo.value.code == ERR_JOB_TERMINAL

        after = _raw_row(store.db_path, job_id)
        assert after == before
    finally:
        await executor.stop()


async def test_cancel_on_already_cancelled_row_rejected_and_row_unchanged(
    tmp_path: Path,
):
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    registry = TaskRegistry()
    executor = JobExecutor(registry, store=store)

    async def never_handler(ctx, payload):  # pragma: no cover - never runs
        return None

    registry.register("never_task2", never_handler, JobClass.READ, EmptyPayload)
    executor.migrate()

    job_id = await executor.submit("never_task2", EmptyPayload())
    await executor.request_cancel(job_id)  # queued -> cancelled, immediate

    before = _raw_row(store.db_path, job_id)
    assert before["state"] == "cancelled"

    with pytest.raises(InvalidTransition) as excinfo:
        await executor.request_cancel(job_id)
    assert excinfo.value.code == ERR_JOB_TERMINAL

    after = _raw_row(store.db_path, job_id)
    assert after == before
