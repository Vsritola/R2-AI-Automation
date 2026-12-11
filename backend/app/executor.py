"""Job queue and executor v1 — **design frozen here, implemented at W1-E**.

Discharges the Milestone-2 obligation decision `0007-job-queue-deferral.md`
recorded: "The blueprint §3 language 'one ingest/index job at a time' implies
a true single-writer **queue and executor** ... None of that exists in M1".
Blueprint §3 anchors: every job is cancellable; a job queue with a single
writer — one ingest/index job at a time, read-oriented jobs in parallel up to
a configurable limit.

Frozen at Milestone 2 Wave 1 Block C (S1); rationale in
`docs/decisions/0011-job-queue-and-executor-v1-design.md`. What is **real**
in this module: the state machine, the job classes, the task registry, the
error codes, the queue's column delta and the lease constants — all pure data
and pure functions, tested by `backend/tests/test_executor_contract.py`.
Implemented at W1-E (S2-1): every `JobExecutor` method body, the additive
`jobs.db` migration's *application*, and the concrete `JobContext`.

Explicitly not this block's work: touching the five job routes (`submit` is
reached only through the registry; nothing in `backend/app/routes/**`
changes), and registering a real production task (`ingest` is W7's).

Cancellation means what it says. `cancelled` asserts that **work actually
stopped**, not that a flag was written — closing the honesty gap 0007 named
("a state change on a row, not the interruption of running work"). Long
tasks must therefore `await ctx.checkpoint()` at defined points; a task that
never checkpoints cannot be cancelled while running, and that is a defect in
the task.
"""

from __future__ import annotations

import asyncio
import datetime
import enum
import json
import sqlite3
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any, Protocol

from pydantic import BaseModel

from backend.app.errors import APIException
from backend.app.jobs import JobStore, job_store

# --- Error codes (blueprint §3 error model) --------------------------------
# Stable, machine-readable, and consumed by the future UI mapping DEF-12 will
# add. The first two already ship in `backend/app/routes/jobs.py` and are
# reproduced verbatim: this set is a superset of shipped behaviour, never a
# contradiction of it.
ERR_JOB_NOT_FOUND = "ERR_JOB_NOT_FOUND"
ERR_JOB_TERMINAL = "ERR_JOB_TERMINAL"
ERR_JOB_UNKNOWN_TASK = "ERR_JOB_UNKNOWN_TASK"
ERR_JOB_CANCELLED = "ERR_JOB_CANCELLED"
ERR_JOB_LEASE_LOST = "ERR_JOB_LEASE_LOST"
ERR_JOB_ATTEMPTS_EXHAUSTED = "ERR_JOB_ATTEMPTS_EXHAUSTED"
# The generic failure `run()`'s blanket arm writes when a handler raises
# something that carries no code of its own. It was a bare literal at that
# one write site until P16R-G (0168 decision 4); declared here so the set
# below is complete and the arm writes a name rather than a spelling.
ERR_JOB_FAILED = "ERR_JOB_FAILED"
# A task registered `one_execution=True` is refused before its handler on
# any attempt after the first (0168 decision 2, P16M5-01): the executor
# cannot know what the first attempt wrote, and for a task that writes a
# controller the only safe answer is a person submitting it again.
ERR_JOB_REEXECUTION_REFUSED = "ERR_JOB_REEXECUTION_REFUSED"

JOB_ERROR_CODES: frozenset[str] = frozenset(
    {
        ERR_JOB_NOT_FOUND,
        ERR_JOB_TERMINAL,
        ERR_JOB_UNKNOWN_TASK,
        ERR_JOB_CANCELLED,
        ERR_JOB_LEASE_LOST,
        ERR_JOB_ATTEMPTS_EXHAUSTED,
        ERR_JOB_FAILED,
        ERR_JOB_REEXECUTION_REFUSED,
    }
)


# --- State machine ---------------------------------------------------------
class JobState(enum.StrEnum):
    """The five states of Job.schema.json, and nothing else."""

    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


TERMINAL_STATES: frozenset[JobState] = frozenset(
    {JobState.SUCCEEDED, JobState.FAILED, JobState.CANCELLED}
)

# The frozen transition table — a data structure, deliberately not scattered
# `if`s, so the legal graph can be asserted whole.
#
#   queued  -> running    a worker took the lease
#   queued  -> cancelled  immediate; no lease exists to interrupt
#   queued  -> failed     unknown task name, or attempts exhausted
#   running -> succeeded | failed   the handler returned or raised
#   running -> cancelled  cooperative: the task observed the flag and stopped
#   running -> queued     crash recovery reclaimed an expired lease
#
# Terminal states have no outgoing transitions, which is what makes the
# shipped `ERR_JOB_TERMINAL` rejection of a late cancel correct.
TRANSITIONS: dict[JobState, frozenset[JobState]] = {
    JobState.QUEUED: frozenset(
        {JobState.RUNNING, JobState.CANCELLED, JobState.FAILED}
    ),
    JobState.RUNNING: frozenset(
        {
            JobState.SUCCEEDED,
            JobState.FAILED,
            JobState.CANCELLED,
            JobState.QUEUED,
        }
    ),
    JobState.SUCCEEDED: frozenset(),
    JobState.FAILED: frozenset(),
    JobState.CANCELLED: frozenset(),
}


def can_transition(current: JobState, target: JobState) -> bool:
    """Whether `current -> target` is legal."""
    return target in TRANSITIONS[current]


def assert_transition(current: JobState, target: JobState) -> None:
    """Raise `InvalidTransition` unless `current -> target` is legal."""
    if not can_transition(current, target):
        raise InvalidTransition(
            f"illegal job transition {current.value} -> {target.value}"
        )


def can_cancel(current: JobState) -> bool:
    """Whether a cancel request is admissible from `current`.

    Matches shipped behaviour exactly: the three terminal states reject a
    cancel (`ERR_JOB_TERMINAL`, HTTP 409) rather than rewriting history.
    """
    return current not in TERMINAL_STATES


# --- Job classes (blueprint §3 concurrency) --------------------------------
class JobClass(enum.StrEnum):
    """Write-class jobs serialize; read-class jobs run in parallel.

    §3's rule is specifically about the ingest/index class: "one ingest/index
    job at a time; read-oriented jobs may run in parallel up to a
    configurable limit". Serializing *every* job type would be a different,
    worse system, so the class is part of a task's registration.
    """

    WRITE = "write"
    READ = "read"


# At most one write-class lease exists at any moment. Not configurable: it is
# the blueprint's requirement, not a tuning knob.
MAX_CONCURRENT_WRITE_JOBS = 1

# The configurable limit §3 mentions, with its default.
DEFAULT_MAX_CONCURRENT_READ_JOBS = 2

# --- Lease mechanics -------------------------------------------------------
# A lease is held for this long and renewed while the task runs. The backend
# is a single supervised process (§3 lifecycle), so reclamation happens at
# startup rather than through a distributed reaper.
LEASE_DURATION_SECONDS = 300
LEASE_RENEW_INTERVAL_SECONDS = 60

# A reclaimed job is retried until this many attempts have been made, then it
# becomes `failed` with `ERR_JOB_ATTEMPTS_EXHAUSTED`. Bounded so a job that
# crashes the worker cannot crash it forever.
MAX_ATTEMPTS = 3

# --- Worker loop and shutdown constants (additive, W1-E Exception C) ------
# The idle poll cadence of the worker loop when nothing is eligible to lease.
# Not a scheduling feature, not configurable per job.
WORKER_POLL_INTERVAL_SECONDS = 0.05

# The bound on `stop()`'s drain, so a task that never checkpoints cannot hang
# uvicorn's shutdown forever.
STOP_DRAIN_TIMEOUT_SECONDS = 5.0


# --- jobs.db migration (additive) -----------------------------------------
# The delta to the `jobs` table `backend/app/jobs.py` already creates. Every
# added column is nullable or defaulted, which is what makes `migrate`
# genuinely safe here rather than nominally offered (§12 migrate-or-rebuild).
# An unrecognised or newer stamp rebuilds. The only `jobs.db` files in
# existence are on dev machines, so nothing of value is at risk either way.
JOBS_SCHEMA_VERSION = 1
JOBS_SCHEMA_COMPONENT = "jobs"

QUEUE_COLUMNS: tuple[tuple[str, str], ...] = (
    ("task_name", "TEXT"),
    ("payload_json", "TEXT"),
    ("cancel_requested", "INTEGER NOT NULL DEFAULT 0"),
    ("lease_owner", "TEXT"),
    ("lease_expires_at", "TEXT"),
    ("attempt", "INTEGER NOT NULL DEFAULT 0"),
)

ADD_QUEUE_COLUMN_STATEMENTS: tuple[str, ...] = tuple(
    f"ALTER TABLE jobs ADD COLUMN {name} {definition}"
    for name, definition in QUEUE_COLUMNS
)

CREATE_JOBS_SCHEMA_META_SQL = """
    CREATE TABLE IF NOT EXISTS schema_meta (
        component TEXT PRIMARY KEY,
        version INTEGER NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
"""

# Serves the lease-next scan: oldest queued job of a given state, in FIFO
# order. Without it that scan is a full table scan on every poll.
CREATE_QUEUE_INDEX_SQL = """
    CREATE INDEX IF NOT EXISTS idx_jobs_state_created
        ON jobs (state, created_at)
"""


# --- Time helpers (private) -------------------------------------------------
# Never compare timestamps lexically in SQL: `isoformat()` omits microseconds
# when they are zero, so string comparison is wrong roughly one time in a
# million. Candidate rows are selected by `state` in SQL, then compared with
# `datetime.fromisoformat` in Python.
def _now_dt() -> datetime.datetime:
    """The current instant, timezone-aware UTC."""
    return datetime.datetime.now(datetime.timezone.utc)


def _now_iso() -> str:
    """`backend.app.jobs`'s exact timestamp format: aware UTC ISO-8601."""
    return _now_dt().isoformat()


# --- Exceptions ------------------------------------------------------------
class ExecutorError(Exception):
    """Base class for executor failures. Carries a stable `code`."""

    code = ERR_JOB_NOT_FOUND


class InvalidTransition(ExecutorError):
    """An illegal state transition was attempted.

    Internal by construction: the only user-driven transition is cancel, and
    an inadmissible cancel is reported as `ERR_JOB_TERMINAL` by the route
    that already ships.
    """

    code = ERR_JOB_TERMINAL


class UnknownTaskError(ExecutorError):
    """A task name that is not registered. Never a bare `KeyError`."""

    code = ERR_JOB_UNKNOWN_TASK


class JobCancelled(ExecutorError):
    """Raised by `JobContext.checkpoint` when cancellation was requested.

    A handler may catch it to release resources but must re-raise: swallowing
    it would report `succeeded` for work the user cancelled.
    """

    code = ERR_JOB_CANCELLED


class LeaseLost(ExecutorError):
    """The worker's lease expired or was reclaimed while it was running.

    Three causes put this code on a row: the lease expired, another owner
    reclaimed it, or -- since P16R-G (0168 decision 3) -- the executor was
    stopped while the handler ran. The third is written by `run()`'s
    `CancelledError` arm directly rather than by raising this class: a
    graceful `stop()` is the one interruption the executor knows about, so
    it closes the row itself instead of leaving it `running` under a lease
    that names a worker of a process that is exiting.
    """

    code = ERR_JOB_LEASE_LOST


class AttemptsExhausted(ExecutorError):
    """A job was reclaimed `MAX_ATTEMPTS` times without completing."""

    code = ERR_JOB_ATTEMPTS_EXHAUSTED


class ReexecutionRefused(ExecutorError):
    """A one-execution task was leased a second time (0168 decision 2).

    Raised by `run()` before the handler is entered -- before the payload is
    parsed and before the lease renewal starts -- when the row's `attempt`
    is above one and the task is registered `one_execution=True`. The
    reclaim path is unchanged: the crashed row returns to `queued` exactly
    as it always did and is refused here, so the refusal lands on the row
    where the page reads it rather than silently inside recovery.
    """

    code = ERR_JOB_REEXECUTION_REFUSED


# --- Task registry ---------------------------------------------------------
class JobContext(Protocol):
    """What a running task may do to the job row that owns it.

    Deliberately narrow: a task reports progress and observes cancellation,
    and does not otherwise reach into the queue.
    """

    @property
    def job_id(self) -> str:
        """The job this task is running as."""
        ...

    @property
    def attempt(self) -> int:
        """1 for the first run; higher after a crash-recovery reclaim."""
        ...

    async def checkpoint(self) -> None:
        """Cooperative cancellation point.

        Raises:
            JobCancelled: if cancellation has been requested. Call this
                between units of work; it is what makes `cancelled` mean the
                work stopped.
        """
        ...

    async def report_progress(self, progress: float, phase_text: str) -> None:
        """Publish progress (0..1) and a phase string for the UI."""
        ...


# A handler returns an optional `result_ref` for the job row.
TaskHandler = Callable[[JobContext, Any], Awaitable[str | None]]


@dataclass(frozen=True)
class TaskSpec:
    """One registered unit of work."""

    name: str
    handler: TaskHandler
    job_class: JobClass
    payload_model: type[BaseModel]
    # A task whose second execution would repeat a side effect nobody asked
    # for twice -- a run that writes a controller. Marked at registration,
    # like the job class, so the executor applies the guard before the task
    # is entered rather than trusting each task to read its own attempt
    # (0168 decision 1). Defaulted, so the marking is additive.
    one_execution: bool = False


class TaskRegistry:
    """Name -> handler, job class and payload model.

    The registry is the **only** way work enters the queue: `submit` refuses
    a name it does not know, so an unregistered task cannot become a row that
    no worker will ever run (the exact shape of 0007's "nothing ever moves
    them out of `queued`").
    """

    def __init__(self) -> None:
        self._specs: dict[str, TaskSpec] = {}

    def register(
        self,
        name: str,
        handler: TaskHandler,
        job_class: JobClass,
        payload_model: type[BaseModel],
        *,
        one_execution: bool = False,
    ) -> TaskSpec:
        """Register a task. Re-registering the same name is an error.

        `one_execution=True` marks a task the executor enters at most once
        per row: a second attempt is refused before the handler runs, with
        `ERR_JOB_REEXECUTION_REFUSED` on the row (0168 decision 2).
        """
        if name in self._specs:
            raise ValueError(f"task '{name}' is already registered")
        spec = TaskSpec(
            name=name,
            handler=handler,
            job_class=job_class,
            payload_model=payload_model,
            one_execution=one_execution,
        )
        self._specs[name] = spec
        return spec

    def get(self, name: str) -> TaskSpec:
        """Look up a task.

        Raises:
            UnknownTaskError: if the name is not registered.
        """
        try:
            return self._specs[name]
        except KeyError:
            raise UnknownTaskError(f"unknown task '{name}'") from None

    def job_class_for(self, name: str) -> JobClass:
        """The job class of a registered task."""
        return self.get(name).job_class

    def names(self) -> tuple[str, ...]:
        """Every registered task name, in registration order."""
        return tuple(self._specs)

    def __contains__(self, name: object) -> bool:
        return name in self._specs


# --- Executor interface ----------------------------------------------------
class JobExecutor:
    """Durable single-writer queue behind `JobStore.create_job_async`.

    Per decision 0007's Consequences, the queue sits *behind*
    `create_job_async`, so the five route modules are not revisited.
    """

    def __init__(
        self,
        registry: TaskRegistry | None = None,
        max_concurrent_read_jobs: int = DEFAULT_MAX_CONCURRENT_READ_JOBS,
        *,
        store: JobStore | None = None,
    ) -> None:
        self.registry = registry if registry is not None else TaskRegistry()
        self.max_concurrent_read_jobs = max_concurrent_read_jobs
        # Additive (Exception C.1): lets a test run against an isolated
        # temporary `jobs.db` instead of the module-level singleton.
        self._store: JobStore = store if store is not None else job_store
        self._started = False
        self._worker_task: asyncio.Task[None] | None = None
        self._stop_event: asyncio.Event = asyncio.Event()
        self._inflight: set[asyncio.Task[None]] = set()

    # --- persistence helpers (private) --------------------------------------
    def _open_connection(self) -> sqlite3.Connection:
        """Open a fresh connection to `jobs.db`, reapplying WAL + busy_timeout.

        The executor holds no connection of its own across an `await` it
        does not control: every write section opens one, uses it inside a
        single transaction, and closes it.
        """
        conn = sqlite3.connect(self._store.db_path, check_same_thread=False)
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA busy_timeout=5000;")
        conn.row_factory = sqlite3.Row
        return conn

    async def _with_writer_transaction(
        self, fn: Callable[[sqlite3.Connection], Any]
    ) -> Any:
        """Run the synchronous `fn(conn)` under `self._store.writer_lock`.

        A second independent writer in the same process would contradict the
        single-writer discipline W1-C froze, so every mutating path goes
        through this one chokepoint and the store's existing lock.
        """
        async with self._store.writer_lock:
            conn = self._open_connection()
            try:
                result = fn(conn)
                conn.commit()
                return result
            except BaseException:
                conn.rollback()
                raise
            finally:
                conn.close()

    def _read_row(self, job_id: str) -> sqlite3.Row | None:
        """One unlocked read of a job row, by id."""
        conn = self._open_connection()
        try:
            return conn.execute(
                "SELECT * FROM jobs WHERE id = ?", (job_id,)
            ).fetchone()
        finally:
            conn.close()

    def _apply_queue_columns(self, conn: sqlite3.Connection) -> None:
        """Add whichever of `QUEUE_COLUMNS` is not already present.

        Guarded by `PRAGMA table_info`, not by catching `OperationalError` on
        a string match, so calling `migrate()` twice never raises
        `duplicate column name`.
        """
        existing = {row["name"] for row in conn.execute("PRAGMA table_info(jobs)")}
        for (name, _definition), statement in zip(
            QUEUE_COLUMNS, ADD_QUEUE_COLUMN_STATEMENTS, strict=True
        ):
            if name not in existing:
                conn.execute(statement)

    def _stamp_schema(self, conn: sqlite3.Connection, now: str) -> None:
        """Upsert the `jobs` component's `schema_meta` row to the current version."""
        conn.execute(
            """
            INSERT INTO schema_meta (component, version, created_at, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(component) DO UPDATE SET
                version = excluded.version,
                updated_at = excluded.updated_at
            """,
            (JOBS_SCHEMA_COMPONENT, JOBS_SCHEMA_VERSION, now, now),
        )

    # --- schema -------------------------------------------------------------
    def migrate(self) -> None:
        """Apply the additive queue columns and stamp `jobs.db`.

        Recognised older stamp: migrate. Unrecognised or newer: rebuild
        (§12's default). Never silently corrupt. Idempotent: a second call
        is a no-op once the current version is stamped.
        """
        self._store._ensure_initialized()

        conn = self._open_connection()
        try:
            conn.execute(CREATE_JOBS_SCHEMA_META_SQL)
            conn.commit()
            row = conn.execute(
                "SELECT version FROM schema_meta WHERE component = ?",
                (JOBS_SCHEMA_COMPONENT,),
            ).fetchone()
            stamp: int | None = row["version"] if row is not None else None
        finally:
            conn.close()

        now = _now_iso()

        if stamp is not None and stamp > JOBS_SCHEMA_VERSION:
            # Newer or unrecognised: never opened for writing as-is. Drop and
            # recreate in its own committed step, then let the store recreate
            # the base table on a fresh connection -- so that connection sees
            # the drop committed rather than racing an uncommitted one.
            conn = self._open_connection()
            try:
                conn.execute("DROP TABLE IF EXISTS jobs")
                conn.commit()
            finally:
                conn.close()
            self._store._init_db()
        elif stamp == JOBS_SCHEMA_VERSION:
            return  # already current: no-op

        # Either a fresh `jobs.db` (`stamp is None`), a recognised older
        # version (`stamp < JOBS_SCHEMA_VERSION` -- unreachable today, since
        # there is no version older than 1 yet; kept because it is correct),
        # or the just-rebuilt table from the newer-stamp branch above: apply
        # the delta and stamp the current version.
        conn = self._open_connection()
        try:
            self._apply_queue_columns(conn)
            conn.execute(CREATE_QUEUE_INDEX_SQL)
            self._stamp_schema(conn, now)
            conn.commit()
        finally:
            conn.close()

    # --- submission -------------------------------------------------------
    async def submit(self, task_name: str, payload: BaseModel) -> str:
        """Enqueue work and return its job id.

        Validates `task_name` against the registry (`ERR_JOB_UNKNOWN_TASK`)
        and the payload against the task's payload model before any row is
        written, so an unrunnable job never reaches the queue.
        """
        spec = self.registry.get(task_name)
        raw = payload.model_dump(mode="json")
        validated = spec.payload_model.model_validate(raw)
        job = await self._store.create_job_async(
            task_name,
            task_name=task_name,
            payload=validated.model_dump(mode="json"),
        )
        return job.id

    # --- worker loop ------------------------------------------------------
    async def lease_next(self, owner: str) -> str | None:
        """Claim the oldest eligible `queued` job for `owner`.

        At most one write-class job holds a lease at any time; read-class
        jobs are leased up to `max_concurrent_read_jobs`. Returns None when
        nothing is eligible. Rows whose `task_name` is no longer registered
        are skipped, not failed -- a stale row from a previous build must
        not poison the queue at lease time. A `running` row whose lease has
        already expired does not count toward its class cap: only a live
        lease holds a lane.
        """

        def _do(conn: sqlite3.Connection) -> str | None:
            candidates = conn.execute(
                """
                SELECT * FROM jobs
                WHERE state = ? AND task_name IS NOT NULL
                ORDER BY created_at ASC
                """,
                (JobState.QUEUED.value,),
            ).fetchall()

            running = conn.execute(
                "SELECT task_name, lease_expires_at FROM jobs WHERE state = ?",
                (JobState.RUNNING.value,),
            ).fetchall()
            census_now = _now_dt()
            write_count = 0
            read_count = 0
            for held in running:
                held_name = held["task_name"]
                if held_name is None or held_name not in self.registry:
                    continue
                # P15C-01: an expired lease no longer holds its lane. A crash
                # followed by a supervisor relaunch INSIDE the lease window
                # strands a `running` row that startup reclamation rightly
                # skipped -- and nothing ever looks again, so without this
                # check the row counts against its class cap for the whole
                # process lifetime (cap 1 for the write class: every later
                # ingest queues forever). A row with no expiry at all still
                # counts -- the conservative direction, mirroring reclaim's
                # own not-touched rule for that shape.
                expires_raw = held["lease_expires_at"]
                if expires_raw and (
                    datetime.datetime.fromisoformat(expires_raw) <= census_now
                ):
                    continue
                if self.registry.job_class_for(held_name) is JobClass.WRITE:
                    write_count += 1
                else:
                    read_count += 1

            for candidate in candidates:
                task_name = candidate["task_name"]
                if task_name not in self.registry:
                    continue  # stale row: skipped, never failed at lease time
                job_class = self.registry.job_class_for(task_name)
                if job_class is JobClass.WRITE:
                    if write_count >= MAX_CONCURRENT_WRITE_JOBS:
                        continue
                elif read_count >= self.max_concurrent_read_jobs:
                    continue

                assert_transition(JobState.QUEUED, JobState.RUNNING)
                now = _now_iso()
                expires_at = (
                    _now_dt()
                    + datetime.timedelta(seconds=LEASE_DURATION_SECONDS)
                ).isoformat()
                conn.execute(
                    """
                    UPDATE jobs
                    SET state = ?, lease_owner = ?, lease_expires_at = ?,
                        attempt = attempt + 1, updated_at = ?
                    WHERE id = ?
                    """,
                    (JobState.RUNNING.value, owner, expires_at, now, candidate["id"]),
                )
                return str(candidate["id"])
            return None

        return await self._with_writer_transaction(_do)

    async def run(self, job_id: str, owner: str) -> None:
        """Run a leased job to a terminal state.

        Renews the lease while the handler runs; on `JobCancelled` moves the
        row to `cancelled` only *after* the handler has actually stopped.
        Two guards since P16R-G (0168): a task registered `one_execution` is
        refused before its handler on any attempt after the first, and a
        handler this executor's own `stop()` cancels leaves a terminal row
        behind it, never a `running` one.
        """
        row = self._read_row(job_id)
        if (
            row is None
            or row["state"] != JobState.RUNNING.value
            or row["lease_owner"] != owner
        ):
            raise LeaseLost(f"lease for job {job_id} is not held by {owner}")

        task_name = row["task_name"]
        attempt = int(row["attempt"])
        renew_task: asyncio.Task[None] | None = None
        spec: TaskSpec | None = None
        try:
            spec = self.registry.get(task_name)
            # Guard one (0168 decision 2, P16M5-01): a one-execution task is
            # refused on any attempt after the first, BEFORE the payload is
            # parsed, the context built or the renewal started. `lease_next`
            # incremented `attempt` when it leased this row, so a value above
            # one means an earlier attempt held it and did not finish -- a
            # crash, a restart inside or after the lease window, a supervisor
            # relaunch. The executor cannot know what that attempt wrote, and
            # for a task that writes a controller the only safe answer is a
            # person submitting it again. The reclaim path is untouched: the
            # row came back to `queued` honestly and is refused here, where
            # the page reads it.
            if spec.one_execution and attempt > 1:
                raise ReexecutionRefused(
                    f"job {job_id} was interrupted on an earlier attempt "
                    f"(this is attempt {attempt}), and task '{task_name}' is "
                    "a run that writes a controller, so it is not re-run "
                    "without a person: submit it again if you still want it."
                )
            payload_data = json.loads(row["payload_json"]) if row["payload_json"] else {}
            payload = spec.payload_model.model_validate(payload_data)

            ctx = _ExecutorJobContext(self, job_id, owner, attempt)
            renew_task = asyncio.create_task(self._renew_lease_loop(job_id, owner))
            result = await spec.handler(ctx, payload)
        except JobCancelled:
            if renew_task is not None:
                renew_task.cancel()
                try:
                    await renew_task
                except (asyncio.CancelledError, Exception):
                    pass
                renew_task = None
            await self._transition_terminal(
                job_id, owner, JobState.CANCELLED, phase_text="Cancelled"
            )
            return
        except LeaseLost:
            return  # another owner now holds it; leave the row alone
        except ExecutorError as exc:
            await self._transition_terminal(
                job_id,
                owner,
                JobState.FAILED,
                error={"code": exc.code, "message": str(exc)},
            )
            return
        except APIException as exc:
            # P16M5-03's rider (0168 decision 4): a handler that lets a domain
            # exception escape reaches the row with the exception's own code
            # and message, not the blanket below. `DeployRefused` is an
            # `ExecutorError` and is answered by the arm above, as it always
            # was; this arm is for the exception that was never wrapped.
            await self._transition_terminal(
                job_id,
                owner,
                JobState.FAILED,
                error={"code": exc.code, "message": exc.message},
            )
            return
        except asyncio.CancelledError:
            # Guard two (0168 decision 3, P16M5-01): `stop()` cancelled this
            # handler after its drain, so this is the one interruption the
            # executor KNOWS about -- and the arm is as wide as `run()`: every
            # registered task, not only the marked ones. Left alone, the row
            # would stay `running` under a lease naming a worker of a process
            # that is exiting, until the lease expired and the next start
            # silently re-ran the work from its beginning. So the row is
            # closed here, before the cancellation propagates: `cancelled` if
            # a cancel was requested and the handler never reached a
            # checkpoint to see it (the flag honoured, as P15C-05 honours it
            # over a crash), otherwise `failed` with the lease-lost code and
            # a sentence naming the shutdown. Either write releases the
            # lease, so the row says what is true: no process holds it. A
            # crash is the other case and is exactly as it was -- nobody
            # could write, reclaim requeues, MAX_ATTEMPTS bounds it, and
            # guard one refuses the marked task at the next lease.
            current = self._read_row(job_id)
            if current is not None and int(current["cancel_requested"]):
                await self._transition_terminal(
                    job_id,
                    owner,
                    JobState.CANCELLED,
                    phase_text="Cancelled",
                    release_lease=True,
                )
            else:
                marked = spec is not None and spec.one_execution
                await self._transition_terminal(
                    job_id,
                    owner,
                    JobState.FAILED,
                    error={
                        "code": ERR_JOB_LEASE_LOST,
                        "message": (
                            f"job {job_id} was interrupted by a shutdown of "
                            "the backend while it was running"
                            + (
                                ", and it is a run that writes a controller, "
                                "so it is not re-run without a person"
                                if marked
                                else ""
                            )
                            + ": submit it again if you still want it."
                        ),
                    },
                    release_lease=True,
                )
            raise
        except Exception as exc:  # noqa: BLE001 - a handler failure is data, not a crash
            await self._transition_terminal(
                job_id,
                owner,
                JobState.FAILED,
                error={"code": ERR_JOB_FAILED, "message": str(exc)},
            )
            return
        finally:
            if renew_task is not None:
                renew_task.cancel()
                try:
                    await renew_task
                except (asyncio.CancelledError, Exception):
                    pass

        await self._transition_terminal(
            job_id,
            owner,
            JobState.SUCCEEDED,
            progress=1.0,
            result_ref=result,
        )

    async def request_cancel(self, job_id: str) -> None:
        """Ask for cancellation (blueprint §3: every job is cancellable).

        From `queued` this is immediate — there is no lease to interrupt.
        From `running` it sets the flag and returns; the row becomes
        `cancelled` when the task observes the flag at a checkpoint and
        stops.
        """

        def _do(conn: sqlite3.Connection) -> None:
            row = conn.execute(
                "SELECT * FROM jobs WHERE id = ?", (job_id,)
            ).fetchone()
            if row is None:
                raise ExecutorError(f"job {job_id} was not found")

            current = JobState(row["state"])
            if current in TERMINAL_STATES:
                raise InvalidTransition(
                    f"illegal job transition {current.value} -> cancelled"
                )

            now = _now_iso()
            if current is JobState.QUEUED:
                assert_transition(current, JobState.CANCELLED)
                conn.execute(
                    """
                    UPDATE jobs
                    SET state = ?, phase_text = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (JobState.CANCELLED.value, "Cancelled", now, job_id),
                )
            else:
                conn.execute(
                    """
                    UPDATE jobs SET cancel_requested = 1, updated_at = ?
                    WHERE id = ?
                    """,
                    (now, job_id),
                )

        await self._with_writer_transaction(_do)

    async def reclaim_expired_leases(self) -> int:
        """Crash recovery, run at startup. Returns the number reclaimed.

        A `running` row whose lease has expired returns to `queued` with its
        attempt counter incremented; past `MAX_ATTEMPTS` it becomes `failed`
        with `ERR_JOB_ATTEMPTS_EXHAUSTED`. A row whose lease is still valid
        is not touched. A row whose cancellation was requested before the
        crash becomes `cancelled` instead of `queued`: recovery must not
        re-run work the user already asked to stop (P15C-05).
        """

        def _do(conn: sqlite3.Connection) -> int:
            now_dt = _now_dt()
            running = conn.execute(
                "SELECT * FROM jobs WHERE state = ?", (JobState.RUNNING.value,)
            ).fetchall()
            reclaimed = 0
            for candidate in running:
                expires_raw = candidate["lease_expires_at"]
                if not expires_raw:
                    continue
                expires_at = datetime.datetime.fromisoformat(expires_raw)
                if expires_at > now_dt:
                    continue  # lease still valid: not touched

                now = _now_iso()
                if int(candidate["cancel_requested"]):
                    # P15C-05: the flag survived the crash; the requeue path
                    # below would produce a queued-with-flag row -- a state no
                    # other path makes and, before this branch, none inspected
                    # -- so the job would be re-leased and re-run side effects
                    # the user had already cancelled. Honoring the flag here
                    # keeps the module's own promise that `cancelled` means
                    # the work stopped, extended over a crash.
                    assert_transition(JobState.RUNNING, JobState.CANCELLED)
                    conn.execute(
                        """
                        UPDATE jobs
                        SET state = ?, phase_text = ?, updated_at = ?
                        WHERE id = ?
                        """,
                        (JobState.CANCELLED.value, "Cancelled", now, candidate["id"]),
                    )
                elif int(candidate["attempt"]) < MAX_ATTEMPTS:
                    assert_transition(JobState.RUNNING, JobState.QUEUED)
                    conn.execute(
                        """
                        UPDATE jobs
                        SET state = ?, lease_owner = NULL, lease_expires_at = NULL,
                            updated_at = ?
                        WHERE id = ?
                        """,
                        (JobState.QUEUED.value, now, candidate["id"]),
                    )
                else:
                    assert_transition(JobState.RUNNING, JobState.FAILED)
                    error = {
                        "code": ERR_JOB_ATTEMPTS_EXHAUSTED,
                        "message": (
                            f"job {candidate['id']} exhausted "
                            f"{candidate['attempt']} attempts"
                        ),
                    }
                    conn.execute(
                        """
                        UPDATE jobs
                        SET state = ?, error_json = ?, updated_at = ?
                        WHERE id = ?
                        """,
                        (JobState.FAILED.value, json.dumps(error), now, candidate["id"]),
                    )
                reclaimed += 1
            return reclaimed

        return await self._with_writer_transaction(_do)

    async def start(self) -> None:
        """Reclaim expired leases, then begin the worker loop.

        Idempotent: a second `start()` on an already-started executor is a
        no-op, because `/shutdown` and the lifespan can both fire.
        """
        if self._started:
            return
        self.migrate()
        await self.reclaim_expired_leases()
        self._stop_event = asyncio.Event()
        self._worker_task = asyncio.create_task(self._worker_loop())
        self._started = True

    async def stop(self) -> None:
        """Stop leasing, let in-flight work reach a checkpoint, and drain.

        Idempotent: a second `stop()`, and a `stop()` that was never
        `start()`ed, are both no-ops.
        """
        if not self._started:
            return

        self._stop_event.set()

        worker_task = self._worker_task
        if worker_task is not None:
            try:
                await asyncio.wait_for(worker_task, timeout=STOP_DRAIN_TIMEOUT_SECONDS)
            except TimeoutError:
                worker_task.cancel()
                try:
                    await worker_task
                except (asyncio.CancelledError, Exception):
                    pass

        if self._inflight:
            pending = set(self._inflight)
            _done, still_pending = await asyncio.wait(
                pending, timeout=STOP_DRAIN_TIMEOUT_SECONDS
            )
            for task in still_pending:
                task.cancel()
            if still_pending:
                await asyncio.gather(*still_pending, return_exceptions=True)

        self._started = False
        self._worker_task = None

    # --- internal: lease renewal, cancellation writes, worker loop --------
    async def _renew_lease_loop(self, job_id: str, owner: str) -> None:
        """Extend `lease_expires_at` every `LEASE_RENEW_INTERVAL_SECONDS`.

        Cancelled from `run`'s `finally` the moment the handler returns.
        """
        try:
            while True:
                await asyncio.sleep(LEASE_RENEW_INTERVAL_SECONDS)
                await self._renew_lease(job_id, owner)
        except asyncio.CancelledError:
            raise

    async def _renew_lease(self, job_id: str, owner: str) -> None:
        def _do(conn: sqlite3.Connection) -> None:
            row = conn.execute(
                "SELECT state, lease_owner FROM jobs WHERE id = ?", (job_id,)
            ).fetchone()
            if (
                row is None
                or row["state"] != JobState.RUNNING.value
                or row["lease_owner"] != owner
            ):
                return
            new_expiry = (
                _now_dt() + datetime.timedelta(seconds=LEASE_DURATION_SECONDS)
            ).isoformat()
            conn.execute(
                "UPDATE jobs SET lease_expires_at = ? WHERE id = ?",
                (new_expiry, job_id),
            )

        await self._with_writer_transaction(_do)

    async def _transition_terminal(
        self,
        job_id: str,
        owner: str,
        target: JobState,
        *,
        progress: float | None = None,
        phase_text: str | None = None,
        result_ref: str | None = None,
        error: dict[str, Any] | None = None,
        release_lease: bool = False,
    ) -> None:
        """Write a `running -> <terminal>` transition, only if still owned.

        If the lease moved on (another owner reclaimed it) the row is left
        alone: it is no longer this call's to write. `release_lease` also
        clears `lease_owner` and `lease_expires_at`; only `run()`'s
        `CancelledError` arm passes it (0168 decision 3), because a row
        closed by a shutdown is held by no process and should say so. Every
        other terminal write leaves the lease columns as the owner left them,
        exactly as before.
        """

        def _do(conn: sqlite3.Connection) -> None:
            row = conn.execute(
                "SELECT * FROM jobs WHERE id = ?", (job_id,)
            ).fetchone()
            if row is None:
                return
            current = JobState(row["state"])
            if current is not JobState.RUNNING or row["lease_owner"] != owner:
                return
            assert_transition(current, target)

            now = _now_iso()
            fields = ["state = ?", "updated_at = ?"]
            values: list[Any] = [target.value, now]
            if progress is not None:
                fields.append("progress = ?")
                values.append(progress)
            if phase_text is not None:
                fields.append("phase_text = ?")
                values.append(phase_text)
            if result_ref is not None:
                fields.append("result_ref = ?")
                values.append(result_ref)
            if error is not None:
                fields.append("error_json = ?")
                values.append(json.dumps(error))
            if release_lease:
                fields.append("lease_owner = NULL")
                fields.append("lease_expires_at = NULL")
            values.append(job_id)
            conn.execute(
                f"UPDATE jobs SET {', '.join(fields)} WHERE id = ?", values
            )

        await self._with_writer_transaction(_do)

    async def _worker_loop(self) -> None:
        """Lease what it can, dispatch each leased job as its own task.

        A handler exception must never kill this loop: `run()` converts
        every handler failure into a terminal `failed` row, and this loop
        additionally guards against `lease_next` itself raising.
        """
        owner = f"worker-{uuid.uuid4().hex[:8]}"
        while not self._stop_event.is_set():
            try:
                job_id = await self.lease_next(owner)
            except Exception:  # noqa: BLE001 - the loop must never die
                job_id = None

            if job_id is None:
                try:
                    await asyncio.wait_for(
                        self._stop_event.wait(),
                        timeout=WORKER_POLL_INTERVAL_SECONDS,
                    )
                except TimeoutError:
                    pass
                continue

            task = asyncio.create_task(self._run_and_forget(job_id, owner))
            self._inflight.add(task)
            task.add_done_callback(self._inflight.discard)

    async def _run_and_forget(self, job_id: str, owner: str) -> None:
        try:
            await self.run(job_id, owner)
        except Exception:  # noqa: BLE001 - dispatched tasks must never crash the loop
            pass


class _ExecutorJobContext:
    """Concrete `JobContext`: one re-read of the row, both guards, in order.

    Putting both guards at the checkpoint (rather than relying solely on the
    renewal timer) is deliberate: it makes lease loss deterministically
    observable in a test without depending on a timer firing.
    """

    def __init__(
        self, executor: JobExecutor, job_id: str, owner: str, attempt: int
    ) -> None:
        self._executor = executor
        self._job_id = job_id
        self._owner = owner
        self._attempt = attempt

    @property
    def job_id(self) -> str:
        return self._job_id

    @property
    def attempt(self) -> int:
        return self._attempt

    async def checkpoint(self) -> None:
        row = self._executor._read_row(self._job_id)
        if row is None:
            raise LeaseLost(f"job {self._job_id} no longer exists")
        if row["cancel_requested"]:
            raise JobCancelled(f"job {self._job_id} cancellation requested")
        if row["lease_owner"] != self._owner:
            raise LeaseLost(
                f"lease for job {self._job_id} is held by another owner"
            )

    async def report_progress(self, progress: float, phase_text: str) -> None:
        await self._executor._store.update_job_async(
            self._job_id, progress=progress, phase_text=phase_text
        )
