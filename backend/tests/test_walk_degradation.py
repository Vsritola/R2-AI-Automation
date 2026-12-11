"""`DEF-59`: an unreadable path degrades the walk instead of aborting ingest.

Blueprint section 6's ladder is quoted inside `ParserWarning`'s own docstring
-- *"every fallback logs a warning; ingest never aborts on a bad file and
never discards codebase context"* -- and `collect_source_files` violated it:
`project_dir.rglob("*")` inside `sorted()` let a `FileNotFoundError` from one
over-long path escape the generator and take the whole ingest down with no
warning recorded.

**Why the fault is injected rather than built from a real path.** The trigger
is the *absolute* path length -- 260 characters from the drive letter -- and
`P13-P` fact F6 shows nothing committed can reach it: the longest tracked
repository-relative path is 157 characters, because the vendored corpus is
extracted shallow precisely to avoid this. A fixture cannot carry the trigger,
so the test builds one at runtime and, where the platform refuses to create
such a path, injects the identical `OSError` instead. It is never skipped:
`test_a_real_deep_tree_is_attempted_at_runtime` asserts on both branches, so
the handler is covered on `ubuntu-latest` as well as `windows-latest`
(exit criterion E5).
"""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path
from typing import Any

import pytest

from backend.app.graph import project_walk
from backend.app.graph.project_walk import (
    PROJECTS_DIR_ENV,
    SOURCE_SUFFIXES,
    WARN_WALK_PATH_UNREADABLE,
    collect_source_files,
    ingest_project,
    resolve_project_dir,
    walk_source_files,
)
from backend.app.graph.store import GraphStore

REPO_ROOT = Path(__file__).resolve().parents[2]
PROJECTS_ROOT = "testdata/project"
PROJECT_PATH = "PlantLine"
FOLDED = {suffix.casefold() for suffix in SOURCE_SUFFIXES}

#: The corpus subdirectory this module makes unreadable. Its container count
#: is derived from disk at run time, never transcribed.
POISONED_SUBDIR = "PlantLine_PLC/POUs/Comms"


@pytest.fixture()
def at_repo_root(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(REPO_ROOT)


@pytest.fixture()
def configured_root(
    at_repo_root: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(PROJECTS_DIR_ENV, PROJECTS_ROOT)


@pytest.fixture()
def store(tmp_path: Path) -> Iterator[GraphStore]:
    """A schema-applied store with nothing held open between operations."""
    graph = GraphStore(db_path=tmp_path / "graph.db")
    graph.open()
    graph.apply_schema()
    graph.close()
    yield graph
    graph.close()


def poison_scandir(monkeypatch: pytest.MonkeyPatch, marker: str) -> None:
    """Make `os.scandir` raise for exactly one directory.

    `FileNotFoundError` is what Windows raises when traversal meets a path
    past 260 characters -- the shape `0093` decision 7 observed first-hand
    against the un-vendored upstream clone. Patching `os.scandir` reaches
    both `os.walk` and `Path.rglob`, which is what lets one helper drive the
    fixed walker and the shape it replaced.
    """
    real_scandir = os.scandir

    def fake_scandir(path: Any = ".") -> Any:
        text = os.fspath(path)
        if text.replace("\\", "/").endswith(marker):
            raise FileNotFoundError(2, "No such file or directory", text)
        return real_scandir(path)

    monkeypatch.setattr(os, "scandir", fake_scandir)


def build_tree(root: Path) -> None:
    """One container at the root and one in each of three subdirectories.

    The names sort before, at and after the poisoned directory, so a walk
    that stops at the fault is distinguishable from one that steps over it.
    """
    (root / "a_root.TcPOU").write_text("a", encoding="utf-8")
    for directory, container in (
        ("aaa_before", "b.TcDUT"),
        ("mmm_poison", "c.TcGVL"),
        ("zzz_after", "d.TcPOU"),
    ):
        made = root / directory
        made.mkdir()
        (made / container).write_text(directory, encoding="utf-8")


def warning_rows(graph: GraphStore) -> list[tuple[str, str]]:
    """Every `(file, code)` row in `ingest_warnings`, read directly.

    `closing` rather than `with conn`: the latter manages the transaction and
    not the handle, and on Windows a leaked handle breaks `tmp_path`
    teardown.
    """
    with closing(sqlite3.connect(str(graph.db_path))) as conn:
        return [
            (row[0], row[1])
            for row in conn.execute(
                "SELECT file, code FROM ingest_warnings ORDER BY file, code"
            )
        ]


# --------------------------------------------------------------------------
# The defect, and the shape that caused it
# --------------------------------------------------------------------------


def test_the_replaced_rglob_shape_aborts_the_whole_walk(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`DEF-59` itself, pinned: the shape this block replaced aborts.

    If this ever stops raising, the platform moved under us and the fix's
    justification is worth re-reading -- it does not mean the fix is wrong.
    """
    build_tree(tmp_path)
    poison_scandir(monkeypatch, "mmm_poison")

    with pytest.raises(OSError):
        sorted(
            path
            for path in tmp_path.rglob("*")
            if path.suffix.casefold() in FOLDED and path.is_file()
        )


def test_a_generator_that_raises_cannot_be_resumed() -> None:
    """Why `os.walk`, and not a `try`/`except` around `rglob`'s generator.

    The obvious reading of "wrap the iteration per-entry" is to catch
    `OSError` around `next()`. It does not work: a generator that raises is
    *closed*, so the following `next()` reports `StopIteration` rather than
    the next value. The wrap therefore does not cost one path -- it silently
    TRUNCATES the walk at the fault and returns a short list that looks like
    success, which is worse than the crash it replaces.

    Pinned on a synthetic generator rather than a directory tree on purpose:
    directory iteration order is arbitrary on ext4, so a filesystem version
    of this test would pass or fail on `ubuntu-latest` by luck. The language
    semantics the fix rests on are the same everywhere.
    """

    def two_values() -> Iterator[int]:
        yield 1
        raise OSError("traversal failed")
        yield 2  # unreachable, and that is exactly the point

    iterator = two_values()
    seen: list[int] = []
    raised = 0
    for _ in range(5):
        try:
            seen.append(next(iterator))
        except StopIteration:
            break
        except OSError:
            raised += 1
            continue

    assert seen == [1], "the value after the raise is unreachable"
    assert raised == 1


# --------------------------------------------------------------------------
# The fix
# --------------------------------------------------------------------------


def test_one_unreadable_directory_costs_only_its_own_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Exit criterion E1: one bad entry no longer aborts the walk.

    `d.TcPOU` is the load-bearing name here. It sits in a perfectly healthy
    directory that sorts *after* the fault, so it is exactly what the
    truncating wrap loses and what `os.walk`'s `onerror` keeps.
    """
    build_tree(tmp_path)
    poison_scandir(monkeypatch, "mmm_poison")

    files, warnings = walk_source_files(tmp_path)

    assert sorted(path.name for path in files) == [
        "a_root.TcPOU",
        "b.TcDUT",
        "d.TcPOU",
    ]
    assert [warning.code for warning in warnings] == [WARN_WALK_PATH_UNREADABLE]
    assert warnings[0].file.endswith("mmm_poison")
    assert "FileNotFoundError" in warnings[0].message
    assert "/" in warnings[0].file or warnings[0].file == "mmm_poison"
    assert "\\" not in warnings[0].file, "append_warnings refuses a backslash"


def test_an_entry_that_cannot_be_stat_ed_is_skipped_not_fatal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The second handler: the directory scanned, but one entry will not stat."""
    build_tree(tmp_path)
    real_is_file = Path.is_file

    def fake_is_file(self: Path) -> bool:
        if self.name == "c.TcGVL":
            raise OSError(2, "No such file or directory", str(self))
        return real_is_file(self)

    monkeypatch.setattr(Path, "is_file", fake_is_file)

    files, warnings = walk_source_files(tmp_path)

    assert sorted(path.name for path in files) == [
        "a_root.TcPOU",
        "b.TcDUT",
        "d.TcPOU",
    ]
    assert [warning.code for warning in warnings] == [WARN_WALK_PATH_UNREADABLE]
    assert warnings[0].file.endswith("c.TcGVL")


def test_a_real_deep_tree_is_attempted_at_runtime(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Exit criterion E5: build the trigger for real, or inject it -- never skip.

    F7: the trigger is the ABSOLUTE path length, so the measurement below
    counts from the drive letter and not from the repository root.
    """
    build_tree(tmp_path)

    deepest = tmp_path
    segment = "s" * 40
    while len(str(deepest)) < 300:
        candidate = deepest / segment
        try:
            candidate.mkdir()
        except OSError:
            break
        deepest = candidate

    platform_allows_long_paths = len(str(deepest)) > 260

    if platform_allows_long_paths:
        (deepest / "deep.TcPOU").write_text("deep", encoding="utf-8")
        files, warnings = walk_source_files(tmp_path)
        collected = {path.name for path in files}
        # Whatever the platform does with the deep entry, the walk returned
        # and the shallow containers are intact.
        assert "a_root.TcPOU" in collected
        assert "deep.TcPOU" in collected or [
            warning
            for warning in warnings
            if warning.code == WARN_WALK_PATH_UNREADABLE
        ], "a deep container is either collected or reported, never dropped"
    else:
        # The platform refused the real trigger -- inject the identical error
        # rather than skipping, so this handler is still covered here.
        poison_scandir(monkeypatch, "mmm_poison")
        files, warnings = walk_source_files(tmp_path)
        assert [warning.code for warning in warnings] == [
            WARN_WALK_PATH_UNREADABLE
        ]
        assert "d.TcPOU" in {path.name for path in files}


def test_collect_source_files_keeps_its_signature(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Exit criterion E4: the three callers with no warning sink are untouched.

    `collect_source_files` still takes one `Path` and returns `list[Path]`,
    so `backend/tools/measure_project.py` and the two tests that call it did
    not move. It no longer raises on a tree it cannot fully read.
    """
    build_tree(tmp_path)
    poison_scandir(monkeypatch, "mmm_poison")

    collected = collect_source_files(tmp_path)

    assert isinstance(collected, list)
    assert all(isinstance(path, Path) for path in collected)
    assert sorted(path.name for path in collected) == [
        "a_root.TcPOU",
        "b.TcDUT",
        "d.TcPOU",
    ]


# --------------------------------------------------------------------------
# The durable sink
# --------------------------------------------------------------------------


@pytest.mark.anyio
async def test_the_skipped_path_reaches_the_durable_sink(
    configured_root: None, store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Exit criterion E2: the skip is a row, not a log line.

    *"A warning that exists only in a log file cannot be asserted"* is the
    store's own standard for this table, so the assertion reads the row back
    rather than trusting the returned count.
    """
    project_dir = resolve_project_dir(PROJECT_PATH)
    full_count = len(collect_source_files(project_dir))
    lost = sum(
        1
        for path in (project_dir / POISONED_SUBDIR).iterdir()
        if path.suffix.casefold() in FOLDED
    )
    assert lost > 0, "the poisoned subdirectory must actually hold containers"

    poison_scandir(monkeypatch, POISONED_SUBDIR)
    summary = await ingest_project(store, project_dir)

    assert summary.files_collected == full_count - lost
    assert summary.files_collected > 0, "the rest of the project still ingested"

    skips = [
        (file, code)
        for file, code in warning_rows(store)
        if code == WARN_WALK_PATH_UNREADABLE
    ]
    assert len(skips) == 1
    assert skips[0][0].endswith(POISONED_SUBDIR)


@pytest.mark.anyio
async def test_a_file_unreadable_at_parse_time_degrades_not_aborts(
    configured_root: None, store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`P15R-A` exit criterion X2: the ladder holds one seam over.

    `DEF-59` fixed the walk; this pins the window after it. A file locked
    or deleted between walk and parse raised `OSError` out of
    `parser.parse` -- deliberately, per its only-`OSError`-propagates
    contract -- and `ingest_project` had no per-file handler, so one bad
    file discarded every file already parsed and indexed nothing.
    """
    project_dir = resolve_project_dir(PROJECT_PATH)
    files = collect_source_files(project_dir)
    assert len(files) > 1, "the fixture needs more than one container"
    victim = files[0]

    real_read_bytes = Path.read_bytes

    def fake_read_bytes(self: Path) -> bytes:
        if self == victim:
            raise OSError(13, "Permission denied", str(self))
        return real_read_bytes(self)

    monkeypatch.setattr(Path, "read_bytes", fake_read_bytes)

    summary = await ingest_project(store, project_dir)

    assert summary.files_collected == len(files)
    assert summary.files_indexed == len(files) - 1, (
        "every readable file still indexed"
    )

    skips = [
        (file, code)
        for file, code in warning_rows(store)
        if code == WARN_WALK_PATH_UNREADABLE
    ]
    assert len(skips) == 1
    assert skips[0][0] == victim.as_posix(), (
        "the warning names the file that failed its read"
    )


#: The two-PLC fixture `test_criterion_7.py` drills: the one corpus in the
#: tree whose ingest writes `network_exchange` edges, which is what makes a
#: lost edge observable. Its container count is derived from disk at run
#: time, never transcribed.
MULTIPLC_PARENT = "testdata"
MULTIPLC = "multiplc"


def network_edges(graph: GraphStore) -> set[tuple[str, str]]:
    """Every `network_exchange` `(src, dst)` in `edges`, read directly."""
    with closing(sqlite3.connect(str(graph.db_path))) as conn:
        return {
            (row[0], row[1])
            for row in conn.execute(
                "SELECT src, dst FROM edges WHERE kind = 'network_exchange'"
            )
        }


def nodes_of(graph: GraphStore, file: str) -> set[str]:
    """Every node id `index_file` wrote for `file`, read directly."""
    with closing(sqlite3.connect(str(graph.db_path))) as conn:
        return {
            row[0]
            for row in conn.execute("SELECT id FROM nodes WHERE file = ?", (file,))
        }


@pytest.mark.anyio
async def test_a_file_unreadable_at_the_persist_re_read_degrades_not_aborts(
    at_repo_root: None,
    store: GraphStore,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """`P16R-K` exit criterion X2 (`P16M9-02`, record `0170` decision 3):
    the ladder holds one seam further than `P15A-02`.

    `_persist` reads every parsed file back for the `network_exchange`
    scan after `index_file` has run for all of them. A file that stopped
    being readable in that window raised out of `ingest_project` with the
    index written and no warning appended. The fault is injected at
    `_decode_source_text`, which only that scan calls, so it lands on the
    re-read and not on the parse: a deletion "after the walk" is already
    degraded by the parse-time handler above, and a pin worded that way
    passes on the unfixed code. The victim is the cell's bridge POU; every
    edge among the other files must survive, and nothing may be invented.
    """
    monkeypatch.setenv(PROJECTS_DIR_ENV, MULTIPLC_PARENT)
    project_dir = resolve_project_dir(MULTIPLC)
    files = collect_source_files(project_dir)
    assert len(files) == 6, "the two-PLC fixture holds six containers"

    clean = GraphStore(db_path=tmp_path / "clean.db")
    clean.open()
    clean.apply_schema()
    clean.close()
    await ingest_project(clean, project_dir)
    truth = network_edges(clean)
    assert len(truth) == 5, "criterion 7's five rows on three node pairs"

    victim = next(
        path
        for path in files
        if path.as_posix().endswith("CellController_PLC/POUs/IO_Bridge.TcPOU")
    )
    real_decode = project_walk._decode_source_text

    def fake_decode(path: Path) -> str:
        if path.as_posix() == victim.as_posix():
            raise OSError(13, "Permission denied", str(path))
        return real_decode(path)

    monkeypatch.setattr(project_walk, "_decode_source_text", fake_decode)

    summary = await ingest_project(store, project_dir)

    assert summary.files_collected == 6
    assert summary.files_indexed == 6, "the parse succeeded; the index is whole"

    skips = [
        (file, code)
        for file, code in warning_rows(store)
        if code == WARN_WALK_PATH_UNREADABLE
    ]
    assert skips == [(victim.as_posix(), WARN_WALK_PATH_UNREADABLE)]

    victim_nodes = nodes_of(store, victim.as_posix())
    assert victim_nodes, "the victim was indexed before its text was re-read"
    degraded = network_edges(store)
    untouched = {
        (src, dst)
        for src, dst in truth
        if src not in victim_nodes and dst not in victim_nodes
    }
    assert untouched, "the fixture must carry edges the victim is no end of"
    assert untouched <= degraded, "an edge among the other files was lost"
    assert degraded <= truth, "the degraded ingest invented an edge"


@pytest.mark.anyio
async def test_reingesting_the_same_troubled_tree_keeps_one_row(
    configured_root: None, store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`P15R-A` exit criterion X3: walk skips regenerate per ingest.

    Walk warnings name paths `index_file` never runs for, so phase 1's
    per-file delete cannot reap them -- the duplicate-accumulation wart
    `P13-P` recorded. `reap_walk_warnings` at ingest start is the fix this
    pins: without it the second ingest doubles the row.
    """
    project_dir = resolve_project_dir(PROJECT_PATH)
    poison_scandir(monkeypatch, POISONED_SUBDIR)

    await ingest_project(store, project_dir)
    first = [
        row for row in warning_rows(store)
        if row[1] == WARN_WALK_PATH_UNREADABLE
    ]
    await ingest_project(store, project_dir)
    second = [
        row for row in warning_rows(store)
        if row[1] == WARN_WALK_PATH_UNREADABLE
    ]

    assert len(first) == 1
    assert second == first, "a re-ingest grew duplicate walk-skip rows"


@pytest.mark.anyio
async def test_an_unreadable_root_is_reported_not_silently_empty(
    configured_root: None, store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The quiet face of the same defect.

    When the project root itself cannot be scanned the walk yields nothing,
    and the pre-existing early return reported *"no source files"* with zero
    warnings -- indistinguishable from an empty project. The skip is
    persisted here too.
    """
    project_dir = resolve_project_dir(PROJECT_PATH)
    poison_scandir(monkeypatch, PROJECT_PATH)

    summary = await ingest_project(store, project_dir)

    assert summary.files_collected == 0
    assert summary.files_indexed == 0
    assert summary.warnings == 1

    rows = warning_rows(store)
    assert [code for _, code in rows] == [WARN_WALK_PATH_UNREADABLE]
    assert rows[0][0].endswith(PROJECT_PATH)
