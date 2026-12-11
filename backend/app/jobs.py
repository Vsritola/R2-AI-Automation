"""Job Queue and Store implementation backed by SQLite in WAL mode with concurrency limits."""

import asyncio
import datetime
import json
import os
import sqlite3
import sys
import uuid
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

DATA_DIR_ENV = "AUTOMATIONAI_DATA_DIR"


def resolve_data_dir() -> Path:
    """Resolve the per-user, writable data directory for runtime state.

    Never returns a CWD-relative path. This is what keeps mutable runtime
    state (the jobs database) out of the hash-manifested, read-only install
    payload: writing into that payload breaks the SHA-256 manifest the
    moment the app is used and leaves uninstall dirty (blueprint Section 2).

    Resolution order:
    1. AUTOMATIONAI_DATA_DIR environment variable, if set and non-empty.
       Must be absolute: a relative value raises ValueError (P15R-B,
       P15C-07). Refusal rather than resolution, because resolving against
       the CWD would land state in exactly the place this function exists
       to keep it out of, just with an absolute spelling.
    2. On Windows: %LOCALAPPDATA%\\AutomationAI\\data, falling back to
       ~/AppData/Local/AutomationAI/data if LOCALAPPDATA is unset.
    3. On other platforms: ~/.local/share/AutomationAI/data.
    """
    override = os.environ.get(DATA_DIR_ENV)
    if override:
        override_path = Path(override)
        if not override_path.is_absolute():
            raise ValueError(
                f"{DATA_DIR_ENV} must be an absolute path, got {override!r}: "
                "a relative override lands runtime state under whatever the "
                "working directory happens to be -- for an installed app, "
                "the read-only install payload itself"
            )
        return override_path

    if sys.platform == "win32":
        local_app_data = os.environ.get("LOCALAPPDATA")
        if local_app_data:
            return Path(local_app_data) / "AutomationAI" / "data"
        return Path.home() / "AppData" / "Local" / "AutomationAI" / "data"

    return Path.home() / ".local" / "share" / "AutomationAI" / "data"


class JobModel(BaseModel):
    """Job data contract matching /contracts/schemas/Job.schema.json."""

    id: str
    type: str
    state: str  # queued | running | succeeded | failed | cancelled
    progress: float = Field(ge=0.0, le=1.0)
    phase_text: str = ""
    created_at: str
    updated_at: str
    result_ref: str | None = None
    error: dict[str, Any] | None = None


class JobStore:
    """Thread-safe Job Store backed by SQLite WAL mode with concurrency guards.

    Performs no filesystem work at construction time. The database path is
    resolved lazily on first use, so importing this module (and constructing
    the module-level singleton below) never touches disk. This also means a
    test that sets AUTOMATIONAI_DATA_DIR after import still lands in the
    right place, since resolution happens on first connection, not at
    __init__ time.
    """

    def __init__(self, db_path: str | None = None, max_concurrent_reads: int = 4):
        self._db_path_override = db_path
        self.writer_lock = asyncio.Lock()
        self.read_semaphore = asyncio.Semaphore(max_concurrent_reads)
        self._initialized = False

    @property
    def db_path(self) -> str:
        """Resolve the database file path, honouring an explicit override."""
        if self._db_path_override is not None:
            return self._db_path_override
        return str(resolve_data_dir() / "jobs.db")

    def _ensure_initialized(self) -> None:
        """Create the data directory and schema on first real use only."""
        if self._initialized:
            return
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()
        self._initialized = True

    def _get_connection(self) -> sqlite3.Connection:
        self._ensure_initialized()
        return self._raw_connection()

    def _raw_connection(self) -> sqlite3.Connection:
        """Open a connection without triggering lazy-init. Used only by
        _init_db, which _ensure_initialized calls before marking itself
        done -- routing this through _get_connection would recurse forever."""
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._raw_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS jobs (
                    id TEXT PRIMARY KEY,
                    type TEXT NOT NULL,
                    state TEXT NOT NULL,
                    progress REAL NOT NULL,
                    phase_text TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    result_ref TEXT,
                    error_json TEXT
                )
                """
            )

            conn.commit()

    def create_job(self, job_type: str) -> JobModel:
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        job_id = f"job-{uuid.uuid4().hex[:8]}"
        job = JobModel(
            id=job_id,
            type=job_type,
            state="queued",
            progress=0.0,
            phase_text="Queued",
            created_at=now,
            updated_at=now,
        )
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO jobs (id, type, state, progress, phase_text, created_at, updated_at, result_ref, error_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    job.id,
                    job.type,
                    job.state,
                    job.progress,
                    job.phase_text,
                    job.created_at,
                    job.updated_at,
                    job.result_ref,
                    json.dumps(job.error) if job.error else None,
                ),
            )
            conn.commit()
        return job

    async def create_job_async(
        self,
        job_type: str,
        *,
        task_name: str | None = None,
        payload: dict[str, Any] | None = None,
    ) -> JobModel:
        """Create job protected by writer lock.

        `task_name` and `payload` are additive (W1-E, Exception A): they let
        the job queue/executor attach a registered task name and its
        submitted payload to the row at creation time. When `task_name` is
        `None` the emitted SQL is byte-identical to the original -- only the
        INSERT below runs, and no six existing call site's behaviour changes.
        `_init_db` is not touched: `JobExecutor.migrate()` is the sole owner
        of the additive queue columns this method writes into.
        """
        async with self.writer_lock:
            now = datetime.datetime.now(datetime.timezone.utc).isoformat()
            job_id = f"job-{uuid.uuid4().hex[:8]}"
            job = JobModel(
                id=job_id,
                type=job_type,
                state="queued",
                progress=0.0,
                phase_text="Queued",
                created_at=now,
                updated_at=now,
            )
            with self._get_connection() as conn:
                conn.execute(
                    """
                    INSERT INTO jobs (id, type, state, progress, phase_text, created_at, updated_at, result_ref, error_json)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        job.id,
                        job.type,
                        job.state,
                        job.progress,
                        job.phase_text,
                        job.created_at,
                        job.updated_at,
                        job.result_ref,
                        json.dumps(job.error) if job.error else None,
                    ),
                )
                if task_name is not None:
                    conn.execute(
                        "UPDATE jobs SET task_name = ?, payload_json = ? WHERE id = ?",
                        (
                            task_name,
                            json.dumps(payload) if payload is not None else None,
                            job.id,
                        ),
                    )
                conn.commit()
            return job

    def get_job(self, job_id: str) -> JobModel | None:
        with self._get_connection() as conn:
            row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
            if not row:
                return None
            return JobModel(
                id=row["id"],
                type=row["type"],
                state=row["state"],
                progress=row["progress"],
                phase_text=row["phase_text"],
                created_at=row["created_at"],
                updated_at=row["updated_at"],
                result_ref=row["result_ref"],
                error=json.loads(row["error_json"]) if row["error_json"] else None,
            )

    async def get_job_async(self, job_id: str) -> JobModel | None:
        """Read job protected by concurrency semaphore."""
        async with self.read_semaphore:
            return self.get_job(job_id)

    def active_job_ids(self, job_type: str) -> tuple[str, ...]:
        """The ids of every `job_type` row that is `queued` or `running`.

        The ONE read-only state query this store exposes (`P16R-A`, `0161`
        decision 9): `POST /sitl/cases` asks it whether a `sitl_run` row is
        waiting or executing before it replaces the approved set a run reads
        at lease time. Strictly read-only: no wire model gains a field and
        `Job.schema.json` is untouched. It reads the base `type` and `state`
        columns `_init_db` creates, never the executor's additive ones, so a
        store used without the executor answers the same. Oldest first, so a
        message that names the rows names them in the order they were
        submitted.
        """
        with self._get_connection() as conn:
            rows = conn.execute(
                """
                SELECT id FROM jobs
                WHERE type = ? AND state IN (?, ?)
                ORDER BY created_at ASC
                """,
                (job_type, "queued", "running"),
            ).fetchall()
            return tuple(str(row["id"]) for row in rows)

    async def active_job_ids_async(self, job_type: str) -> tuple[str, ...]:
        """Read the active ids protected by the concurrency semaphore."""
        async with self.read_semaphore:
            return self.active_job_ids(job_type)

    def get_request_payload(self, job_id: str) -> dict[str, Any] | None:
        """The request submitted with this job, if the row carries one.

        Second reader of `payload_json` (`0035` decision 3); the first is
        `executor.py:636`'s crash-recovery reclaim. Strictly read-only: no
        wire model gains a field and `Job.schema.json` is untouched, which is
        what keeps a diff request from becoming a contract change.

        The column is additive, applied by `JobExecutor.migrate()`
        (`executor.py:189-191`) and not by `_init_db`, so a store used without
        the executor does not have it. That is read as the absence it is
        rather than raised, exactly as a row with no stored payload is.
        """
        with self._get_connection() as conn:
            try:
                row = conn.execute(
                    "SELECT payload_json FROM jobs WHERE id = ?", (job_id,)
                ).fetchone()
            except sqlite3.OperationalError:
                return None
            if not row or not row["payload_json"]:
                return None
            loaded: Any = json.loads(row["payload_json"])
        return loaded if isinstance(loaded, dict) else None

    async def get_request_payload_async(self, job_id: str) -> dict[str, Any] | None:
        """Read the stored request protected by the concurrency semaphore."""
        async with self.read_semaphore:
            return self.get_request_payload(job_id)

    def update_job(
        self,
        job_id: str,
        state: str | None = None,
        progress: float | None = None,
        phase_text: str | None = None,
        result_ref: str | None = None,
        error: dict[str, Any] | None = None,
    ) -> JobModel | None:
        job = self.get_job(job_id)
        if not job:
            return None

        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        new_state = state if state is not None else job.state
        new_progress = progress if progress is not None else job.progress
        new_phase = phase_text if phase_text is not None else job.phase_text
        new_result_ref = result_ref if result_ref is not None else job.result_ref
        new_error = error if error is not None else job.error

        with self._get_connection() as conn:
            conn.execute(
                """
                UPDATE jobs
                SET state = ?, progress = ?, phase_text = ?, updated_at = ?, result_ref = ?, error_json = ?
                WHERE id = ?
                """,
                (
                    new_state,
                    new_progress,
                    new_phase,
                    now,
                    new_result_ref,
                    json.dumps(new_error) if new_error else None,
                    job_id,
                ),
            )
            conn.commit()

        return self.get_job(job_id)

    async def update_job_async(
        self,
        job_id: str,
        state: str | None = None,
        progress: float | None = None,
        phase_text: str | None = None,
        result_ref: str | None = None,
        error: dict[str, Any] | None = None,
    ) -> JobModel | None:
        """Update job protected by writer lock."""
        async with self.writer_lock:
            return self.update_job(
                job_id,
                state=state,
                progress=progress,
                phase_text=phase_text,
                result_ref=result_ref,
                error=error,
            )


# Global job store singleton
job_store = JobStore()
