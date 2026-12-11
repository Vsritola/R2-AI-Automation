"""Write containment — the pytest `0017` promised in place of a ProcMon drill.

`0017` bought the Bit9 descope by dropping a ProcMon observation and
promising a pytest asserting the backend writes nothing outside
`AUTOMATIONAI_DATA_DIR`. `PROGRESS.md` carried that as *"Owed before v1.0
ships"* until this block (`P6-C`).

The stake is in `resolve_data_dir`'s own docstring
(`backend/app/jobs.py:18-31`): mutable runtime state must stay out of the
hash-manifested, read-only install payload, because "writing into that
payload breaks the SHA-256 manifest the moment the app is used and leaves
uninstall dirty" — silently, on first use.

**The assertion is a union, not an absence.** The backend is *supposed* to
write in two places, and a test that forbade both would fail on the product
working correctly:

1. under the data directory — the jobs database, `generated/`, `apply/`,
   `backups/`, `credentials/` and the LLM working directory; and
2. into the project container it was asked to edit, which is the product
   (`apply.py`'s `write_into_project`, `0038`).

Everything else is a violation. The method is a real before/after snapshot of
the filesystem across a real journey — ingest, a stubbed generation, diff,
apply — never a mocked filesystem, because a mock proves the mock.

Two controls keep this from passing vacuously, which is the failure shape
this repository has already been bitten by twice (`DEF-43`, and `0023`'s
deleted "success" rule):

- `test_the_repository_tree_is_actually_watched` proves the install payload
  is genuinely in the snapshot, so a green result means "nothing was written
  there" rather than "nothing was looked at".
- `test_a_stray_write_is_detected` plants one and requires the comparison to
  report it.

**Stated limitations.** `_UNWATCHED_DIRS` is not descended into, so a stray
write landing inside one of those names is not observed — `__pycache__` in
particular is written by CPython during any test run and is not this
product's doing. Files that cannot be read at snapshot time (a SQLite `-shm`
held open on Windows) are recorded by absence in both snapshots and so
register no change; every such path in this journey lies under the data
directory, which is permitted anyway.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import time
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from backend.app.graph.schema import graph_db_path
from backend.app.graph.store import GraphStore
from backend.app.jobs import resolve_data_dir
from backend.app.llm.credentials import credentials_dir
from backend.app.llm.provider import (
    LLMProvider,
    ModelProfile,
    _neutral_working_directory,
)
from backend.app.main import app
from backend.app.parsers.st_parser import StructuredTextParser
from backend.app.routes import generate as generate_route

REPO_ROOT = Path(__file__).resolve().parents[2]

FB_PUMP_FIXTURE = "testdata/st/FB_Pump.TcPOU"

#: What `_derive_project` stamps on nodes parsed from a `<root>/st/**` copy.
PROJECT = "st"

#: The stored path of the copied container, relative to the tmp cwd.
FB_PUMP = f"projects/{PROJECT}/FB_Pump.TcPOU"

HEADERS = {"Authorization": "Bearer test-token"}

RUN_MEMBER = "FB_Pump.Run"
RUN_BODY_AFTER = "Run := FALSE;"

#: `test_apply_route.py`'s answer: schema-valid, and its one edit resolves
#: against the copied fixture so the journey drives a real write.
VALID_ANSWER = (
    '{"schema_version": 1, "summary": "Stop the pump reporting success '
    'unconditionally.", "edits": [{"member_path": "' + RUN_MEMBER + '", '
    '"block_kind": "implementation", "code": "' + RUN_BODY_AFTER + '\\n", '
    '"rationale": "The method must not claim success before it runs."}], '
    '"warnings": []}'
)

#: Directory names the snapshot never descends into. `.git` is the
#: repository's own object store; `__pycache__` is CPython's bytecode cache,
#: written by the interpreter rather than by this product; the rest are build
#: and tool caches. Excluding them is the stated limitation in this module's
#: docstring, not a widening of the permitted set.
_UNWATCHED_DIRS = frozenset(
    {
        ".git",
        ".venv",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        "node_modules",
        "obj",
        "bin",
    }
)


def _snapshot(roots: Iterable[Path]) -> dict[Path, str]:
    """Digest every readable file under `roots`, keyed by resolved path."""
    seen: dict[Path, str] = {}
    for root in roots:
        if not root.exists():
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in _UNWATCHED_DIRS]
            for name in filenames:
                path = Path(dirpath) / name
                try:
                    payload = path.read_bytes()
                except OSError:
                    # Vanished or locked between walk and read. Recorded by
                    # absence in both snapshots; see the module docstring.
                    continue
                seen[path.resolve()] = hashlib.sha256(payload).hexdigest()
    return seen


def _changed(before: dict[Path, str], after: dict[Path, str]) -> set[Path]:
    """Every path created, modified or removed between two snapshots."""
    touched = {path for path, digest in after.items() if before.get(path) != digest}
    touched |= {path for path in before if path not in after}
    return touched


def _violations(
    touched: Iterable[Path],
    *,
    permitted_roots: Iterable[Path],
    permitted_files: Iterable[Path],
) -> list[Path]:
    """The touched paths that fall outside the permitted union."""
    roots = [root.resolve() for root in permitted_roots]
    files = {path.resolve() for path in permitted_files}
    return sorted(
        path
        for path in touched
        if path not in files and not any(path.is_relative_to(root) for root in roots)
    )


class _FakeProvider(LLMProvider):
    """An `LLMProvider` answering from a script, as `P2-D`'s tests do.

    No real model call is made anywhere in this module. This block carries no
    authorisation for one, and a network call would make the journey's write
    surface depend on a third party.
    """

    def __init__(self, *replies: str) -> None:
        super().__init__(ModelProfile(model="fake", context_length=100_000))
        self.replies: list[str] = list(replies)

    async def complete(self, prompt: str, *, system: str | None = None) -> str:
        return self.replies.pop(0) if self.replies else VALID_ANSWER


@pytest.fixture
def journey(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[tuple[GraphStore, Path]]:
    """A writable project copy, indexed, with the route wired to it.

    `test_apply_route.py`'s `apply_store`, whose shape this follows. The
    chdir is load-bearing: stored paths are relative to the process working
    directory, so a CWD-relative write lands under `tmp_path` and is watched.
    """
    monkeypatch.chdir(tmp_path)
    root = (tmp_path / "projects").resolve()
    (root / PROJECT).mkdir(parents=True)
    shutil.copy(REPO_ROOT / FB_PUMP_FIXTURE, root / PROJECT / "FB_Pump.TcPOU")

    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    parser = StructuredTextParser()
    store.index_file(parser.parse(Path(FB_PUMP)), project=PROJECT)

    monkeypatch.setenv("AUTOMATIONAI_PROJECTS_DIR", "projects")
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    monkeypatch.delenv("AUTOMATIONAI_CONTEXT_BUDGET", raising=False)
    for name in (
        generate_route.LLM_PROVIDER_ENV,
        generate_route.LLM_MODEL_ENV,
        generate_route.LLM_ENDPOINT_ENV,
        generate_route.LLM_CREDENTIAL_ENV,
        generate_route.LLM_CONTEXT_LENGTH_ENV,
    ):
        monkeypatch.delenv(name, raising=False)

    monkeypatch.setattr(generate_route, "get_graph_store", lambda: store)
    monkeypatch.setattr(generate_route, "resolve_provider", lambda: _FakeProvider())
    try:
        yield store, root
    finally:
        store.close()


def _watched_roots(tmp_path: Path, projects_root: Path) -> list[Path]:
    """Where a stray write would have to land to be seen.

    The repository tree stands in for the read-only install payload — the
    thing `resolve_data_dir`'s docstring says a stray write corrupts. The
    data directory and `tmp_path` are watched too, so that what the journey
    legitimately writes is enumerated rather than assumed.
    """
    return [REPO_ROOT, resolve_data_dir().resolve(), tmp_path.resolve(), projects_root]


def _run_the_journey(store: GraphStore) -> str:
    """Ingest is already done by the fixture; generate, diff, then apply."""
    with TestClient(app) as client:
        body: dict[str, Any] = {
            "prompt": "stop reporting success unconditionally",
            "project": PROJECT,
        }
        job_id = str(client.post("/generate", headers=HEADERS, json=body).json()["id"])

        row: dict[str, Any] = {}
        for _ in range(200):
            row = client.get(f"/jobs/{job_id}", headers=HEADERS).json()
            if row["state"] in {"succeeded", "failed", "cancelled"}:
                break
            time.sleep(0.05)
        assert row.get("state") == "succeeded", f"generation did not succeed: {row}"

        shown = client.get(f"/generate/{job_id}/diff", headers=HEADERS).json()
        files = [container["file"] for container in shown["containers"]]
        applied = client.post(
            f"/generate/{job_id}/apply", headers=HEADERS, json={"files": files}
        )
        assert applied.status_code == 200, applied.text
    return job_id


# --------------------------------------------------------------------------
# The controls -- what makes a green result mean anything
# --------------------------------------------------------------------------


def test_the_repository_tree_is_actually_watched(
    journey: tuple[GraphStore, Path], tmp_path: Path
) -> None:
    """A green containment result must mean "nothing was written there".

    Without this, it could equally mean "the payload was never looked at" —
    which is exactly how `0054`'s bundle assertion passed on a broken exe.
    """
    _store, root = journey
    snapshot = _snapshot(_watched_roots(tmp_path, root))

    assert (REPO_ROOT / "backend" / "app" / "jobs.py").resolve() in snapshot
    assert (REPO_ROOT / FB_PUMP_FIXTURE).resolve() in snapshot


def test_a_stray_write_is_detected(
    journey: tuple[GraphStore, Path], tmp_path: Path
) -> None:
    """The comparison must fail on a write it should refuse.

    A containment test that has never failed is one nobody has proven works.
    The stray file is planted under `tmp_path` — watched, and outside the
    permitted union — so proving the detector costs no risk of litter in the
    repository.
    """
    _store, root = journey
    roots = _watched_roots(tmp_path, root)
    before = _snapshot(roots)

    stray = tmp_path / "stray-write-outside-every-permitted-root.txt"
    stray.write_text("this must be reported", encoding="utf-8")

    after = _snapshot(roots)
    found = _violations(
        _changed(before, after),
        permitted_roots=[resolve_data_dir(), root],
        permitted_files=[],
    )

    assert found == [stray.resolve()]


# --------------------------------------------------------------------------
# The obligation itself
# --------------------------------------------------------------------------


def test_the_production_graph_database_lives_under_the_data_dir(
    journey: tuple[GraphStore, Path]
) -> None:
    """Bound the one deviation the fixture makes from production.

    The journey injects a store at `tmp_path/graph.db`, following
    `test_apply_route.py`. In production the path is `graph_db_path()`, and
    the containment claim depends on *that* being inside the data directory —
    so it is asserted here rather than assumed. Derived, never hardcoded:
    `resolve_data_dir` has three resolution branches and a test pinned to one
    of them is green on one machine only.
    """
    assert graph_db_path().resolve().is_relative_to(resolve_data_dir().resolve())


def test_the_two_writers_the_journey_cannot_reach_resolve_under_the_data_dir() -> None:
    """Close the enumeration's one honest gap.

    The journey stubs the provider and stores no key, so it never exercises
    the credential store (`llm/credentials.py:218`) or the LLM working
    directory (`llm/provider.py:433`). Both are in the Phase 0 enumeration,
    so both are pinned here by construction instead of being left unstated:
    each resolves under `resolve_data_dir()`, which is what puts them inside
    the permitted union in the first place.
    """
    data_dir = resolve_data_dir().resolve()

    assert credentials_dir().resolve().is_relative_to(data_dir)
    assert Path(_neutral_working_directory()).resolve().is_relative_to(data_dir)


def test_a_full_journey_writes_only_the_data_dir_and_the_project(
    journey: tuple[GraphStore, Path], tmp_path: Path
) -> None:
    """`0017`'s obligation: ingest, generation, diff and apply, and every
    byte written lands under the data directory or in the project itself.

    The snapshot is taken after the fixture has finished setting up, so the
    test's own scaffolding is not counted as a change and the permitted set
    is not widened to excuse it.
    """
    store, root = journey
    roots = _watched_roots(tmp_path, root)
    graph_db = store.db_path.resolve()
    permitted_files = [
        graph_db,
        graph_db.with_name(graph_db.name + "-wal"),
        graph_db.with_name(graph_db.name + "-shm"),
    ]

    before = _snapshot(roots)
    _run_the_journey(store)
    after = _snapshot(roots)

    touched = _changed(before, after)
    found = _violations(
        touched,
        permitted_roots=[resolve_data_dir(), root],
        permitted_files=permitted_files,
    )

    assert found == [], (
        "the backend wrote outside the data directory and the project under "
        f"test: {[str(path) for path in found]}"
    )
    # Non-vacuity: the journey must actually have written something, or an
    # empty violation list would prove nothing at all.
    assert (root / PROJECT / "FB_Pump.TcPOU").resolve() in touched
    assert any(path.is_relative_to(resolve_data_dir().resolve()) for path in touched)
