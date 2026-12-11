"""Integration tests for Job Engine, concurrency, and Job routes."""

import asyncio
import json
import os
import tempfile
import time
from pathlib import Path

import jsonschema
import pytest
from fastapi.testclient import TestClient

from backend.app.jobs import DATA_DIR_ENV, JobStore, job_store, resolve_data_dir
from backend.app.main import app

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parents[2]


def _error_envelope_schema() -> dict[str, object]:
    """The frozen envelope file, read fresh: the 409 below is declared as it."""
    path = REPO_ROOT / "contracts" / "schemas" / "ErrorEnvelope.schema.json"
    loaded: dict[str, object] = json.loads(path.read_text(encoding="utf-8"))
    return loaded


def test_resolve_data_dir_honours_env_override():
    """Verify resolve_data_dir returns the AUTOMATIONAI_DATA_DIR override verbatim.

    Restores the original env var value in finally rather than popping it
    unconditionally: conftest.py sets AUTOMATIONAI_DATA_DIR once, session-wide,
    to an isolated temp directory so the module-level job_store singleton
    never touches the real per-user data directory during tests. Popping it
    here would permanently destroy that isolation for every test that runs
    afterwards, including the singleton-based tests later in this same file.
    """
    original_value = os.environ.get(DATA_DIR_ENV)
    override_path = str(Path(tempfile.gettempdir()) / "automationai-override-test")
    os.environ[DATA_DIR_ENV] = override_path
    try:
        assert resolve_data_dir() == Path(override_path)
    finally:
        if original_value is None:
            os.environ.pop(DATA_DIR_ENV, None)
        else:
            os.environ[DATA_DIR_ENV] = original_value


def test_resolve_data_dir_default_is_absolute_and_not_cwd_relative():
    """Verify the default resolved path is absolute and not under the CWD.

    This is the entire defect being fixed: the SQLite database must never
    land inside a CWD-relative path, since for an installed application the
    working directory is the hash-manifested install payload itself.

    Restores the original env var value in finally for the same reason as
    test_resolve_data_dir_honours_env_override above -- this test must not
    permanently unset the session-wide isolation conftest.py established.
    """
    original_value = os.environ.get(DATA_DIR_ENV)
    os.environ.pop(DATA_DIR_ENV, None)
    try:
        resolved = resolve_data_dir()
        assert resolved.is_absolute()
        assert Path.cwd() not in resolved.parents and resolved != Path.cwd()
    finally:
        if original_value is not None:
            os.environ[DATA_DIR_ENV] = original_value


def test_resolve_data_dir_refuses_a_relative_override():
    """P15R-B X3 (P15C-07): a relative AUTOMATIONAI_DATA_DIR raises ValueError.

    The docstring's "Never returns a CWD-relative path" was false for exactly
    this branch: `AUTOMATIONAI_DATA_DIR=data` came back verbatim, landing
    jobs.db, backups and generated answers under whatever the working
    directory is -- for an installed app, the hash-manifested install payload
    itself. Refusal over resolution, because resolving against the CWD would
    bless the same harm with an absolute spelling.

    Restores the original env var value in finally for the same reason as
    its two siblings above -- conftest.py's session-wide isolation must
    survive this test.
    """
    original_value = os.environ.get(DATA_DIR_ENV)
    os.environ[DATA_DIR_ENV] = "data"
    try:
        with pytest.raises(ValueError, match=DATA_DIR_ENV):
            resolve_data_dir()
    finally:
        if original_value is None:
            os.environ.pop(DATA_DIR_ENV, None)
        else:
            os.environ[DATA_DIR_ENV] = original_value


def test_job_store_construction_creates_no_directory_on_disk():
    """Verify constructing a JobStore performs no filesystem work at __init__ time."""
    target_dir = Path(tempfile.mkdtemp(prefix="automationai-lazy-init-test-")) / "nested"
    assert not target_dir.exists()

    store = JobStore(db_path=str(target_dir / "jobs.db"))
    assert not target_dir.exists(), "JobStore.__init__ must not touch the filesystem"

    store.create_job(job_type="lazy_init_probe")
    assert target_dir.exists(), "the directory must appear only after first real use"


def test_job_store_crud():
    """Verify JobStore creates, retrieves, and updates jobs."""
    job = job_store.create_job(job_type="test_type")

    assert job.id.startswith("job-")
    assert job.state == "queued"

    fetched = job_store.get_job(job.id)
    assert fetched is not None
    assert fetched.id == job.id

    updated = job_store.update_job(job.id, state="running", progress=0.5)
    assert updated is not None
    assert updated.state == "running"
    assert updated.progress == 0.5


@pytest.mark.anyio
async def test_job_store_async_concurrency():
    """Verify async concurrency guards (writer lock and read semaphore) function properly."""
    job = await job_store.create_job_async("async_concurrency_test")
    assert job.id.startswith("job-")

    # Concurrent async reads
    read_tasks = [job_store.get_job_async(job.id) for _ in range(10)]
    results = await asyncio.gather(*read_tasks)
    assert len(results) == 10
    assert all(r is not None and r.id == job.id for r in results)

    # Concurrent async write update
    updated = await job_store.update_job_async(job.id, progress=0.9, phase_text="Concurrency Verified")
    assert updated is not None
    assert updated.progress == 0.9


def test_active_job_ids_lists_only_the_queued_and_running_rows_of_one_type():
    """`P16R-A`, `0161` decision 9: the ONE read-only state query `JobStore`
    exposes, pinned over one row per state and a row of another type.

    A private store rather than the session singleton, the house pattern for a
    test that plants rows in every state: nothing here can leak a `queued` row
    into the store every later module shares -- which matters now, because
    `POST /sitl/cases` refuses while such a row exists.
    """
    root = Path(tempfile.mkdtemp(prefix="automationai-active-ids-"))
    store = JobStore(db_path=str(root / "jobs.db"))
    rows: dict[str, str] = {}
    for state in ("queued", "running", "succeeded", "failed", "cancelled"):
        job = store.create_job(job_type="sitl_run")
        if state != "queued":
            store.update_job(job.id, state=state)
        rows[state] = job.id
    other = store.create_job(job_type="sitl_deploy")
    store.update_job(other.id, state="running")

    active = store.active_job_ids("sitl_run")
    assert set(active) == {rows["queued"], rows["running"]}, active
    assert len(active) == 2, active
    assert other.id not in active
    assert store.active_job_ids("sitl_deploy") == (other.id,)
    assert store.active_job_ids("no_such_type") == ()

    # Terminal rows leave the answer, so a cancel is how an engineer clears it.
    store.update_job(rows["running"], state="succeeded")
    store.update_job(rows["queued"], state="cancelled")
    assert store.active_job_ids("sitl_run") == ()


@pytest.mark.anyio
async def test_active_job_ids_async_answers_the_same_under_the_read_semaphore():
    """The `_async` sibling on `get_job_async`'s exact shape: take the read
    semaphore, delegate to the synchronous query."""
    root = Path(tempfile.mkdtemp(prefix="automationai-active-ids-"))
    store = JobStore(db_path=str(root / "jobs.db"))
    job = store.create_job(job_type="sitl_run")
    assert await store.active_job_ids_async("sitl_run") == (job.id,)
    store.update_job(job.id, state="failed")
    assert await store.active_job_ids_async("sitl_run") == ()


def test_job_not_found_returns_error_envelope():
    """Verify 404 on missing job returns standard ErrorEnvelope format."""
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        response = client.get(
            "/jobs/non-existent-job-id",
            headers={"Authorization": "Bearer test-token"},
        )
        assert response.status_code == 404
        data = response.json()
        assert data["code"] == "ERR_JOB_NOT_FOUND"
        assert "correlation_id" in data
        assert "message" in data
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


#: How long the two polling helpers below will wait. Generous on purpose:
#: they are waiting for the dummy task's ten 0.1 s steps on a runner that may
#: be loaded, and a deadline that is merely comfortable locally is how a
#: suite starts flaking on CI (`DEF-60`).
_CANCEL_POLL_TIMEOUT_S = 30.0
_CANCEL_POLL_INTERVAL_S = 0.02


def _poll_until_state(lifespan_client, job_id, headers, wanted):
    """Read `GET /jobs/{job_id}` until its state is in `wanted`, then return it.

    A poll rather than a sleep: the point of every use below is to reach a
    state that is true **by observation** before the next request goes out, so
    that the request under test cannot depend on winning a race against the
    50 ms worker poll (`0151` decision 3, this block's `F9`).
    """
    deadline = time.monotonic() + _CANCEL_POLL_TIMEOUT_S
    seen = None
    while time.monotonic() < deadline:
        response = lifespan_client.get(f"/jobs/{job_id}", headers=headers)
        assert response.status_code == 200, response.text
        seen = response.json()
        if seen["state"] in wanted:
            return seen
        time.sleep(_CANCEL_POLL_INTERVAL_S)
    raise AssertionError(f"job {job_id} never reached {sorted(wanted)}: {seen}")


def _unleaseable_job(job_type="dummy_simulation"):
    """A real `queued` job row that **no worker can ever lease**.

    This is the whole of these tests' determinism and it is a property of the
    executor's own SQL, not a timing assumption. `JobStore.create_job` writes
    the row through the pre-queue INSERT, which names nine columns and leaves
    the additive `task_name` NULL; `JobExecutor.lease_next` selects candidates
    `WHERE state = ? AND task_name IS NOT NULL` and its running census skips
    any row whose `task_name` is None (`executor.py:551-604`). So a row made
    here is invisible to the worker in both directions: it is never leased,
    and it never holds a concurrency lane against the jobs that are.

    That is what lets the two path tests below drive `request_cancel`'s queued
    and running arms **by construction**. `/jobs/dummy` cannot do it: the
    whole point of that route is that a worker picks the job up.
    """
    return job_store.create_job(job_type=job_type)


def test_submit_and_cancel_dummy_job():
    """Verify submitting a dummy job and canceling it.

    `with TestClient(app)` since `P9-G3`, and the lifespan is load-bearing.
    `/jobs/dummy` used to drive itself with a bare `asyncio.create_task`,
    which made it the ONE route that worked against a client that never
    started an executor; `0075` decision 3 routed it through the real one,
    and `JobExecutor.start()` is what migrates the queue's additive columns.
    `/ingest` and `/generate` already required exactly this, measured at
    `P9-G3`.

    **Amended at `P16-I2`, and the bar goes UP rather than down** (`0151`
    decision 3, `DEF-66`). Until this block the route wrote `cancelled` onto
    every accepted cancel unconditionally, so `state == "cancelled"` here was
    true whatever had happened to the job. It is now the *queued* answer only:
    a job the worker has already leased comes back `running`, with the flag
    set, and turns `cancelled` at its next checkpoint. Whether this test still
    won that race was **measured, not reasoned** -- a probe reading the row out
    of SQLite at the instant of the cancel answered `queued` on five runs of
    five, with a submit-to-cancel gap of 0 to 16 ms against the worker's 50 ms
    poll. It passed. **Threefold margin on a fast local machine is not a test,
    it is a coin that has not landed badly yet**, and CI is slower and noisier
    (`DEF-60`).

    So this test stops asserting which arm it happened to reach and asserts
    the thing that is true of both -- the cancel is accepted, the answer is one
    of the two admissible states, and **the job actually stops**. That last
    clause is new: nothing here previously checked that a cancelled job ever
    reached a terminal state at all. The two arms are pinned separately and
    deterministically by the two tests below.
    """
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        headers = {"Authorization": "Bearer test-token"}
        with TestClient(app) as lifespan_client:
            sub_resp = lifespan_client.post("/jobs/dummy", headers=headers)
            assert sub_resp.status_code == 202
            job_data = sub_resp.json()
            job_id = job_data["id"]

            cancel_resp = lifespan_client.post(
                f"/jobs/{job_id}/cancel", headers=headers
            )
            assert cancel_resp.status_code == 200
            cancelled_data = cancel_resp.json()
            assert cancelled_data["state"] in {"cancelled", "running"}, (
                "an accepted cancel answers `cancelled` from the queued arm "
                f"and `running` from the running arm, never {cancelled_data}"
            )

            # And it stops. Not asserted before this block at all.
            final = _poll_until_state(
                lifespan_client, job_id, headers, {"cancelled"}
            )
            assert final["state"] == "cancelled", final
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def test_cancel_a_queued_job_answers_cancelled_immediately():
    """`E8`'s queued arm, reached **by construction** and not by timing.

    `request_cancel` transitions a `queued` row straight to `cancelled` --
    there is no lease to interrupt -- so this is the arm that keeps the old
    behaviour of the route, and it is the one the sibling above used to reach
    by winning a race. Here the row cannot be leased at all
    (`_unleaseable_job`), so there is no race to win: the job is `queued` when
    the cancel is sent on every run, on every runner, under any load.
    """
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        headers = {"Authorization": "Bearer test-token"}
        with TestClient(app) as lifespan_client:
            job = _unleaseable_job()

            before = lifespan_client.get(f"/jobs/{job.id}", headers=headers)
            assert before.json()["state"] == "queued", before.text

            cancel_resp = lifespan_client.post(
                f"/jobs/{job.id}/cancel", headers=headers
            )
            assert cancel_resp.status_code == 200, cancel_resp.text
            assert cancel_resp.json()["state"] == "cancelled"

            after = lifespan_client.get(f"/jobs/{job.id}", headers=headers)
            assert after.json()["state"] == "cancelled"
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def test_cancel_a_running_job_answers_running_and_does_not_overwrite_the_row():
    """`E8`'s running arm -- **`DEF-66` itself**, pinned from the route side.

    This is the assertion the defect would fail. Before `P16-I2` the route
    wrote `state="cancelled"` onto the row whatever state it was in, so a
    running job's cancel answered `cancelled` while the handler carried on
    running underneath it, never having seen a flag nobody set. After the fix
    the route reports the row **as it truly is**: still `running`, with
    `cancel_requested` set, stopping at its next checkpoint (`0151` decision
    3).

    Deterministic for the same reason as the queued arm: the row is one no
    worker can lease, so it is `running` because this test put it there and
    stays that way until the cancel is sent. What that costs is stated rather
    than hidden -- there is no handler behind this row, so the *stopping* half
    is not what is being pinned here. The page-side half is
    `test_ui_sitl_deploy.py`'s cancel pin, and the executor-side half is
    `test_sitl_deploy.py::test_watch_a_cancel_through_the_executor_lands_within
    _one_poll`, which drives a real running handler.

    `cancel_requested` is deliberately **not** read back: it is not on
    `JobModel` and adding it to the frozen envelope was put at `0151`'s gate
    and declined. What is observable through the shipped contract is that the
    row still reads `running`, and that is exactly what the old route got
    wrong.
    """
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        headers = {"Authorization": "Bearer test-token"}
        with TestClient(app) as lifespan_client:
            job = _unleaseable_job()
            job_store.update_job(job.id, state="running", phase_text="Working")

            before = lifespan_client.get(f"/jobs/{job.id}", headers=headers)
            assert before.json()["state"] == "running", before.text

            cancel_resp = lifespan_client.post(
                f"/jobs/{job.id}/cancel", headers=headers
            )
            assert cancel_resp.status_code == 200, cancel_resp.text
            assert cancel_resp.json()["state"] == "running", (
                "a cancelled RUNNING job is still running until it reaches a "
                "checkpoint; reporting `cancelled` here is DEF-66"
            )

            after = lifespan_client.get(f"/jobs/{job.id}", headers=headers)
            assert after.json()["state"] == "running", (
                "the route must not have written a terminal state onto the row"
            )
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def test_cancel_already_cancelled_job_rejects_with_conflict():
    """Verify cancelling an already-terminal job returns 409 ERR_JOB_TERMINAL
    instead of silently overwriting job history.

    `with TestClient(app)` since `P9-G3` -- see the sibling above for why the
    lifespan is now load-bearing.

    **Amended at `P16-I2`, not weakened** (`0151` decision 3). The first
    cancel's own answer is no longer proof that the job is terminal: from the
    running arm it answers `running`, and the second cancel would then be
    reaching `request_cancel`'s *running* branch and asking for a `409` that
    is not owed. The row is now **read until it actually says `cancelled`**
    before the second cancel goes out, so the conflict is reached from a state
    that is terminal by observation rather than by hoping the worker had not
    leased the job yet. Every assertion that was here is still here.

    **Extended at `P16R-E`, not weakened** (`0167` decision 6). The seventh
    envelope opening declares this `409` as `ErrorEnvelope` -- owed since
    `P15B-01` -- so the body the route serves is validated against the frozen
    `ErrorEnvelope.schema.json` here, and *declared as ErrorEnvelope* is a
    property of the served body and not only of the document.
    """
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        headers = {"Authorization": "Bearer test-token"}
        with TestClient(app) as lifespan_client:
            sub_resp = lifespan_client.post("/jobs/dummy", headers=headers)
            assert sub_resp.status_code == 202
            job_id = sub_resp.json()["id"]

            first_cancel = lifespan_client.post(
                f"/jobs/{job_id}/cancel", headers=headers
            )
            assert first_cancel.status_code == 200

            # Terminal BY OBSERVATION before the conflict is asked for.
            _poll_until_state(lifespan_client, job_id, headers, {"cancelled"})

            second_cancel = lifespan_client.post(
                f"/jobs/{job_id}/cancel", headers=headers
            )
            assert second_cancel.status_code == 409
            data = second_cancel.json()
            assert data["code"] == "ERR_JOB_TERMINAL"
            jsonschema.validate(data, _error_envelope_schema())

            # State must still read cancelled from the first cancel; the
            # rejected second cancel must not have mutated it.
            status_resp = lifespan_client.get(f"/jobs/{job_id}", headers=headers)
            assert status_resp.json()["state"] == "cancelled"
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


