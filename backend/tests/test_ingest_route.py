"""`POST /ingest` end to end, and the guard that stands in front of it.

Decision `0027`. Three things had no test before this module existed:

1. **No test ever posted `/ingest`.** `0026` named this as owed: the frozen
   `202`/`Job` envelope was proven only at `POST /jobs/dummy`.
2. **Nothing walked a project.** The per-file pieces were tested; the driver
   that sequences them across a project did not exist.
3. **Nothing guarded a caller-supplied path.** `index_file` refuses a
   non-repository-relative `source_file` (`0015` Q12), which protects the
   rows. It does not protect the filesystem.

Every test here runs from the repository root: the parser folds the path it
is handed into every node id, so a relative path is not a convenience but
the identity contract (DEF-18, decision `0013`).
"""

from __future__ import annotations

import json
import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import jsonschema
import pytest
from fastapi.testclient import TestClient

from backend.app.executor import JobClass
from backend.app.graph.project_walk import (
    PROJECTS_DIR_ENV,
    SOURCE_SUFFIXES,
    ProjectPathRejectedError,
    collect_source_files,
    ingest_project,
    resolve_project_dir,
)
from backend.app.graph.store import (
    MAX_QUERY_LIMIT,
    MAX_SUBGRAPH_NODES,
    GraphQuery,
    GraphStore,
    SubgraphRequest,
)
from backend.app.main import app, job_executor
from backend.app.parsers.st_parser import WARN_PROJECT_NOT_DERIVED
from backend.app.routes import ingest as ingest_route

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"

#: The committed TwinCAT corpus (P0-F). Counted here rather than transcribed:
#: this block's own brief asserted 35 `.TcPOU` by running `find testdata`,
#: which walks the whole fixture tree and not the project.
PROJECTS_ROOT = "testdata/project"
PROJECT_PATH = "PlantLine"
CORPUS_DIR = REPO_ROOT / PROJECTS_ROOT / PROJECT_PATH

#: A small legal project for tests that let the queue actually run the job.
SMALL_PROJECTS_ROOT = "testdata"
SMALL_PROJECT_PATH = "st"


def _corpus_count() -> int:
    """The corpus size, derived from disk at run time."""
    folded = {suffix.casefold() for suffix in SOURCE_SUFFIXES}
    return sum(
        1
        for path in CORPUS_DIR.rglob("*")
        if path.is_file() and path.suffix.casefold() in folded
    )


class FakeJobContext:
    """`JobContext`'s four members, recording every progress report."""

    def __init__(self) -> None:
        self.job_id = "test-job"
        self.attempt = 1
        self.progress: list[tuple[float, str]] = []

    async def checkpoint(self) -> None:
        return None

    async def report_progress(self, progress: float, phase_text: str) -> None:
        self.progress.append((progress, phase_text))


@pytest.fixture()
def at_repo_root(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(REPO_ROOT)


@pytest.fixture()
def configured_root(
    at_repo_root: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(PROJECTS_DIR_ENV, PROJECTS_ROOT)


@pytest.fixture()
def small_project_root(
    at_repo_root: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A four-file project for tests that let the worker actually run it.

    The full corpus is the right subject for the walker's own pins; making
    the queue chew 45 files to prove a response envelope would trade a slow
    test for no extra proof.
    """
    monkeypatch.setenv(PROJECTS_DIR_ENV, SMALL_PROJECTS_ROOT)


@pytest.fixture()
def store(tmp_path: Path) -> Iterator[GraphStore]:
    """A schema-applied store with nothing held open between operations."""
    s = GraphStore(db_path=tmp_path / "graph.db")
    s.open()
    s.apply_schema()
    s.close()
    yield s
    s.close()


# --------------------------------------------------------------------------
# The path guard -- decision 0027 decision 5, safety-critical
# --------------------------------------------------------------------------


def test_guard_refuses_when_no_root_is_configured(
    at_repo_root: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Unset means refuse, not default.

    A default would silently pick a root the operator never chose, which is
    the whole failure decision 5 exists to prevent.
    """
    monkeypatch.delenv(PROJECTS_DIR_ENV, raising=False)
    with pytest.raises(ProjectPathRejectedError):
        resolve_project_dir(PROJECT_PATH)


@pytest.mark.parametrize(
    "hostile",
    [
        "../../..",
        "PlantLine/../../..",
        "..",
        "/etc",
        "C:/Windows",
        "C:\\Windows",
        "PlantLine\\PlantLine_PLC",
        "",
        "   ",
    ],
)
def test_guard_refuses_escapes_and_absolutes(
    configured_root: None, hostile: str
) -> None:
    """Every refusal happens before a single file is read."""
    with pytest.raises(ProjectPathRejectedError):
        resolve_project_dir(hostile)


def test_guard_accepts_the_corpus_and_returns_a_relative_path(
    configured_root: None,
) -> None:
    """The returned path must be relative, or every node id becomes machine-local."""
    resolved = resolve_project_dir(PROJECT_PATH)

    assert not resolved.is_absolute()
    assert "\\" not in resolved.as_posix()
    assert resolved.as_posix() == f"{PROJECTS_ROOT}/{PROJECT_PATH}"


def test_guard_refuses_a_root_outside_the_working_directory(
    at_repo_root: None, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Decision 0027 decision 7, the constraint found while implementing.

    A root elsewhere on disk cannot be honoured: the parser records a file
    under the same path it opened it with, and the store refuses anything
    absolute. Refusing here is what stops that surfacing as 45 confusing
    per-file failures inside a running job.
    """
    monkeypatch.setenv(PROJECTS_DIR_ENV, str(tmp_path))
    with pytest.raises(ProjectPathRejectedError):
        resolve_project_dir(PROJECT_PATH)


def test_route_refuses_a_hostile_path_with_400_before_creating_a_job(
    configured_root: None,
) -> None:
    """The guard is at the route boundary, so refusal is synchronous.

    A caller learns immediately rather than polling a job to discover it
    failed -- and no job row is minted for a request that was never legal.
    """
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        client = TestClient(app)
        response = client.post(
            "/ingest",
            headers={"Authorization": "Bearer test-token"},
            json={"project_path": "../../.."},
        )
        assert response.status_code == 400
        body = response.json()
        with open(SCHEMAS_DIR / "ErrorEnvelope.schema.json", encoding="utf-8") as fh:
            jsonschema.validate(instance=body, schema=json.load(fh))
        assert body["code"] == ingest_route.ERR_PATH_REJECTED
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


# --------------------------------------------------------------------------
# Registration -- the in-flight choices, each with the pin §6.4 requires
# --------------------------------------------------------------------------


def test_ingest_task_is_registered_under_its_job_type_name() -> None:
    """`submit` passes `task_name` positionally as `job_type`, so the name
    chosen here is the `type` on the minted `Job`. Naming it "ingest" keeps
    the frozen envelope reading exactly as it did before this block."""
    assert ingest_route.INGEST_TASK_NAME == "ingest"
    assert ingest_route.INGEST_TASK_NAME in job_executor.registry


def test_ingest_is_a_write_class_job() -> None:
    """Load-bearing, not descriptive: `MAX_CONCURRENT_WRITE_JOBS` is 1, and
    that is what stops two ingests holding the store's single writer
    connection at the same time."""
    assert (
        job_executor.registry.job_class_for(ingest_route.INGEST_TASK_NAME)
        is JobClass.WRITE
    )


# --------------------------------------------------------------------------
# The walker
# --------------------------------------------------------------------------


def test_walker_collects_every_container_extension(configured_root: None) -> None:
    """The corpus count, derived from disk on both sides.

    This block's brief asserted 35 `.TcPOU` from `find testdata`, which walks
    the whole fixture tree including a deliberately malformed file. The
    project holds fewer, plus the `.TcDUT`/`.TcGVL` the brief never mentioned.
    """
    collected = collect_source_files(resolve_project_dir(PROJECT_PATH))

    assert len(collected) == _corpus_count()
    assert len(collected) > 40, "the corpus should be the full PlantLine project"
    assert {path.suffix for path in collected} == set(SOURCE_SUFFIXES)
    assert all(not path.is_absolute() for path in collected)


@pytest.mark.anyio
async def test_walk_persists_the_corpus_and_reports_progress(
    configured_root: None, store: GraphStore
) -> None:
    """Exit criterion 1: the corpus reaches the store, proven by reading rows
    back -- not by a job reaching `succeeded`."""
    ctx = FakeJobContext()
    project_dir = resolve_project_dir(PROJECT_PATH)

    summary = await ingest_project(store, project_dir, ctx.report_progress)

    assert summary.files_collected == _corpus_count()
    assert summary.files_indexed == summary.files_collected

    persisted = store.query(GraphQuery(limit=MAX_QUERY_LIMIT))
    assert persisted.nodes, "no rows reached the store"
    assert not persisted.truncated, "corpus overflowed one page; widen the assertion"

    indexed_files = {node.file for node in persisted.nodes}
    assert len(indexed_files) > 40
    assert all(not Path(f).is_absolute() for f in indexed_files)

    fractions = [fraction for fraction, _ in ctx.progress]
    assert fractions == sorted(fractions), "progress must never go backwards"
    assert fractions[-1] == 1.0
    assert all(0.0 <= fraction <= 1.0 for fraction in fractions)


@pytest.mark.anyio
async def test_walk_writes_cross_file_edges(
    configured_root: None, store: GraphStore
) -> None:
    """Phase 2 ran project-wide.

    An edge whose endpoints live in different files cannot be produced by the
    per-file pass: `0016` Q1 orders `resolve_references` strictly after every
    file is indexed, because only then do phase-2 edges have FK targets.
    """
    await ingest_project(store, resolve_project_dir(PROJECT_PATH))

    nodes = store.query(GraphQuery(limit=MAX_QUERY_LIMIT)).nodes
    file_of = {node.id: node.file for node in nodes}
    edges = store.subgraph(
        SubgraphRequest(seed_ids=tuple(file_of), max_nodes=MAX_SUBGRAPH_NODES)
    ).edges

    cross_file = [
        edge
        for edge in edges
        if file_of.get(edge.src, "") != file_of.get(edge.dst, "")
    ]
    assert cross_file, "phase 2 produced no cross-file edge"


# --------------------------------------------------------------------------
# DEF-51 -- the resolver's warnings reach their durable sink
# --------------------------------------------------------------------------

#: A two-container project whose only purpose is to warn. `0016` Q9's
#: by-design rung-2 collision, in real TwinCAT XML: `FB_Collide` declares
#: methods `Motor_Speed` and `MotorSpeed`, which `normalized_name` folds to
#: one key, and `FB_Reader` reads that key. It lives beside the corpus rather
#: than inside it -- `_corpus_count` derives from `PlantLine` at run time, and
#: a fixture dropped in there would move `P8-A`'s measured baseline silently.
AMBIGUOUS_PROJECT_PATH = "ambiguous"
AMBIGUOUS_WARNING_FILE = "testdata/ambiguous/FB_Reader.TcPOU"
AMBIGUOUS_COLLIDE_FILE = "testdata/ambiguous/FB_Collide.TcPOU"
WARN_REFERENCE_AMBIGUOUS = "WARN_REFERENCE_AMBIGUOUS"


def warning_rows(store: GraphStore) -> list[tuple[str, str]]:
    """Every `(file, code)` row in `ingest_warnings`, read directly.

    **`P9-G2` gave the table a reader** -- `GraphStore.warnings_for_project`
    (`0075` decision 6) -- so the sentence that stood here, that no reader
    exists, is no longer true and has been removed rather than left to rot.
    This helper still reads over its own connection on purpose: it wants
    *every* row regardless of project, and the reader is deliberately keyed
    on one. `closing` rather than `with conn`: the latter manages the
    transaction and not the handle, and on Windows a leaked handle breaks
    `tmp_path` teardown.
    """
    with closing(sqlite3.connect(str(store.db_path))) as conn:
        return [
            (row[0], row[1])
            for row in conn.execute(
                "SELECT file, code FROM ingest_warnings ORDER BY file, code"
            )
        ]


@pytest.mark.anyio
async def test_walk_persists_the_resolver_warnings_it_counts(
    small_project_root: None, store: GraphStore
) -> None:
    """DEF-51: the count reached the summary while the rows were dropped.

    `resolve_references` returns its warnings and names the sink in its own
    docstring -- *"the ingest caller appends them exactly once, after this
    function returns"* (`0024` Q3) -- and `_persist` returned
    `len(warnings)` without ever calling `append_warnings`. Measured on a
    real TwinCAT project at `P8-A`: **299** warnings produced, **0** rows
    stored, and per the resolver's contract an ambiguous reference emits no
    edge -- so the graph lost those edges and every record of which they were.

    **Asserting the count alone is what let this ship.** The count passes
    against the bug, which is why both halves are asserted here and why the
    committed corpus cannot be the subject: it produces zero warnings, so a
    test over it is indistinguishable from the defect.

    `small_project_root` is reused for its root only -- it configures
    `testdata`, under which both `st` and `ambiguous` sit.
    """
    project_dir = resolve_project_dir(AMBIGUOUS_PROJECT_PATH)

    summary = await ingest_project(store, project_dir)

    assert summary.files_collected == 2
    assert summary.files_indexed == 2

    # Still 1: `IngestSummary.warnings` is `_persist`'s return, which is
    # `len(resolve_references(...))` -- the RESOLVER's count, and the only
    # number DEF-51 was ever about. Parser warnings reach the same table by a
    # different route (`index_file`) and were never in this figure.
    assert summary.warnings == 1

    # The rows gained two at P9-H2 and this test says so rather than
    # loosening to a membership check. `testdata/ambiguous` has no `.plcproj`
    # or `.tsproj` above it, so both its files stamp a guessed PLC project
    # name and `0076` decision 6 makes each one say so, per file. Asserting
    # the full set is the point: DEF-51 shipped because a COUNT was asserted
    # and the rows were not.
    assert warning_rows(store) == [
        (AMBIGUOUS_COLLIDE_FILE, WARN_PROJECT_NOT_DERIVED),
        (AMBIGUOUS_WARNING_FILE, WARN_PROJECT_NOT_DERIVED),
        (AMBIGUOUS_WARNING_FILE, WARN_REFERENCE_AMBIGUOUS),
    ], "the resolver's warnings were counted but never persisted"


@pytest.mark.anyio
async def test_the_committed_corpus_still_produces_no_warnings(
    configured_root: None, store: GraphStore
) -> None:
    """The ambiguity fixture did not leak into the measured baseline.

    `P8-A` measured `testdata/project/PlantLine` at 45 files and **zero**
    resolver warnings, and `P8R-B` prices the token budget against that same
    corpus. Both numbers are load-bearing for records already written, so
    this pins that the new fixture sits outside them.
    """
    summary = await ingest_project(store, resolve_project_dir(PROJECT_PATH))

    assert summary.files_collected == _corpus_count()
    assert summary.warnings == 0
    assert warning_rows(store) == []


# --------------------------------------------------------------------------
# The route -- the direct /ingest pin 0026 says is owed
# --------------------------------------------------------------------------


def test_ingest_returns_the_frozen_job_envelope(
    small_project_root: None, monkeypatch: pytest.MonkeyPatch, store: GraphStore
) -> None:
    """0026 named this owed: the `202`/`Job` envelope was proven only at
    `POST /jobs/dummy`, never on the route that actually does the work.

    `TestClient` is used as a context manager deliberately. Only then does
    Starlette run the ASGI lifespan, and only then does `JobExecutor.start()`
    call `migrate()` to add the queue's additive `task_name`/`payload_json`
    columns -- without which `submit` fails on `no such column: task_name`.
    So this also pins that the lifespan wiring reaches the real queue.
    """
    monkeypatch.setattr(ingest_route, "get_graph_store", lambda: store)
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        with TestClient(app) as client:
            response = client.post(
                "/ingest",
                headers={"Authorization": "Bearer test-token"},
                json={"project_path": SMALL_PROJECT_PATH},
            )
            assert response.status_code == 202

            body = response.json()
            with open(SCHEMAS_DIR / "Job.schema.json", encoding="utf-8") as fh:
                jsonschema.validate(instance=body, schema=json.load(fh))

            # `submit` passes the task name positionally as `job_type`, so the
            # frozen envelope reads exactly as it did when the route was a stub.
            assert body["type"] == "ingest"
            assert body["state"] in {"queued", "running", "succeeded"}
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def test_ingest_rejects_an_unknown_field(small_project_root: None) -> None:
    """`extra="forbid"`: a misspelled field is reported, not ignored.

    Ignoring it would let a caller believe they had requested something they
    had not, and an empty ingest would be reported as success.
    """
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        client = TestClient(app)
        response = client.post(
            "/ingest",
            headers={"Authorization": "Bearer test-token"},
            json={"project_path": PROJECT_PATH, "projectPath": PROJECT_PATH},
        )
        assert response.status_code == 422
        assert response.json()["code"] == "ERR_REQUEST_VALIDATION"
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


# --------------------------------------------------------------------------
# P8-D -- a display-lossy container still indexes normally
# --------------------------------------------------------------------------

#: A one-container project whose bytes are `cp1252`, not UTF-8. It exists so
#: `text_is_lossy` can be observed on a real file (`test_source_route.py`),
#: and it is asserted here because the *other* half of that claim is that
#: nothing else degrades: the container is collected, indexed, and yields its
#: normal structural nodes with no parser warning at all.
#:
#: Two lossy conditions exist in this product and this fixture is deliberately
#: only the first. **Display-lossy** (`text_is_lossy`) is set by
#: `decode_for_display`, whose ladder has two rungs and no `cp1252`, so any
#: non-UTF-8 byte trips it. **Parser-lossy** (`WARN_ENCODING_REPLACED`) needs
#: bytes that fail `utf-8-sig` *and* `cp1252` -- only `0x81`, `0x8D`, `0x8F`,
#: `0x90`, `0x9D` do -- and degrades the parse to regex chunking. A `cp1252`
#: high byte is the first and not the second, which is what makes this
#: fixture able to show `0035` decision 4's claim: only the view degrades.
LOSSY_PROJECT_PATH = "lossy"
LOSSY_FILE = "testdata/lossy/FB_Foerderband.TcPOU"
WARN_ENCODING_REPLACED = "WARN_ENCODING_REPLACED"


@pytest.mark.anyio
async def test_a_cp1252_container_indexes_with_no_degradation_warning(
    small_project_root: None, store: GraphStore
) -> None:
    """Condition A alone: the bytes are undecodable and the parse is intact.

    The container's XML declaration names `windows-1252`, which is
    load-bearing rather than cosmetic. `twincat_unwrap.unwrap` checks
    well-formedness with `ET.fromstring(raw)` on the **raw bytes**, so a file
    whose declaration said `utf-8` while its bytes were `cp1252` would fail
    that check and take `WARN_XML_MALFORMED` plus a regex-chunk fall-back --
    proving a degraded parse, which is the opposite of this fixture's point.
    Measured both ways before the fixture was authored.
    """
    project_dir = resolve_project_dir(LOSSY_PROJECT_PATH)

    summary = await ingest_project(store, project_dir)

    assert summary.files_collected == 1
    assert summary.files_indexed == 1
    assert summary.warnings == 0

    # RE-AIMED at P9-H2, and renamed with it: this fixture's claim is that
    # nothing DEGRADES, which is `stage` plus the absence of the encoding and
    # fall-back codes. `testdata/lossy` carries no project file, so since
    # `0076` decision 6 the ingest also notes -- correctly -- that the PLC
    # project name is the ingest root rather than a derived value. That note
    # is not a degradation, and the exact-set assertion is kept so a real
    # degradation still cannot slip in beside it.
    rows = warning_rows(store)
    assert rows == [(LOSSY_FILE, WARN_PROJECT_NOT_DERIVED)], rows
    assert WARN_ENCODING_REPLACED not in {code for _file, code in rows}
    assert not any(code.startswith("WARN_PARSE_FALLBACK") for _file, code in rows)


def test_the_lossy_fixture_sits_beside_the_corpus_and_not_inside_it() -> None:
    """The leak this fixture must never become.

    `_corpus_count` derives from `PlantLine` at run time, so a container
    dropped in there would silently move `P8-A`'s measured baseline and
    `P8R-B`'s pricing basis. Asserted as a path relationship rather than left
    to a reviewer's eye, because the failure is silent in every other check.
    """
    fixture = REPO_ROOT / LOSSY_FILE

    assert fixture.is_file(), fixture
    assert CORPUS_DIR not in fixture.parents, (
        f"{LOSSY_FILE} is inside the measured corpus"
    )
    assert fixture.parent.parent == CORPUS_DIR.parent.parent
