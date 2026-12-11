"""Ingest dispatches through the parser registry, and a raising reader costs
its file, not the project.

Record `0179` (`P17-C`). Every case but the last drives `ingest_project`
through its `registrations` argument with fake readers written in
`test_parser_contract.py`'s `FakeParser` form -- **never** by monkeypatching
the module table -- over real files written under `tmp_path`, with the
projects root configured the way `test_walk_degradation.py` configures it.

The last case pins the shipped table: loose `.st` is not collected (`0179`
Q1), and `P17-Q` is the row that changes that.
"""

from __future__ import annotations

import asyncio
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest

from backend.app.graph.project_walk import (
    PROJECTS_DIR_ENV,
    SOURCE_SUFFIXES,
    WARN_PARSER_RAISED,
    WARN_WALK_PATH_UNREADABLE,
    collect_source_files,
    ingest_project,
    resolve_project_dir,
    walk_source_files,
)
from backend.app.graph.store import GraphStore
from backend.app.parsers.base import (
    DegradationStage,
    ParserResult,
    content_hash_bytes,
)
from backend.app.parsers.registry import ParserRegistration, ParserRegistryError

REPO_ROOT = Path(__file__).resolve().parents[2]
PROJECT = "demo"


class FakeReader:
    """A structural `Parser` that records what it was handed.

    `raises_on` maps a file NAME to the exception `parse` raises for it.
    """

    def __init__(
        self,
        name: str,
        suffixes: tuple[str, ...],
        raises_on: dict[str, BaseException] | None = None,
    ) -> None:
        self.name = name
        self.version = "0.1.0"
        self.suffixes = suffixes
        self.seen: list[str] = []
        self._raises_on = dict(raises_on or {})

    def can_parse(self, path: Path) -> bool:
        return path.suffix.lower() in self.suffixes

    def parse(self, path: Path) -> ParserResult:
        self.seen.append(path.as_posix())
        failure = self._raises_on.get(path.name)
        if failure is not None:
            raise failure
        return ParserResult(
            source_file=path.as_posix(),
            nodes=[],
            edges=[],
            warnings=[],
            stage=DegradationStage.STRUCTURED,
            content_hash=content_hash_bytes(path.read_bytes()),
            parser_name=self.name,
            parser_version=self.version,
        )


class _Placeholder:
    """A reader whose every member raises, in the Wave 6 stubs' form -- the
    last stub, `CSharpParser`, became the C# reader at `P17-G` (record `0188`
    decision 11's forward, discharged by `0190`)."""

    @property
    def name(self) -> str:
        raise NotImplementedError("placeholder")

    @property
    def version(self) -> str:
        raise NotImplementedError("placeholder")

    @property
    def suffixes(self) -> tuple[str, ...]:
        raise NotImplementedError("placeholder")

    def can_parse(self, path: Path) -> bool:
        raise NotImplementedError("placeholder")

    def parse(self, path: Path) -> ParserResult:
        raise NotImplementedError("placeholder")


def register(reader: FakeReader) -> ParserRegistration:
    return ParserRegistration(lambda _root: reader, reader.suffixes)


@pytest.fixture()
def project_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """`tmp_path` as the working directory, `projects` as the configured
    root, and `projects/demo` as the walked project, repository-relative."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv(PROJECTS_DIR_ENV, "projects")
    (tmp_path / "projects" / PROJECT).mkdir(parents=True)
    return resolve_project_dir(PROJECT)


@pytest.fixture()
def store(tmp_path: Path) -> Iterator[GraphStore]:
    """A schema-applied store with nothing held open between operations."""
    graph = GraphStore(db_path=tmp_path / "graph.db")
    graph.open()
    graph.apply_schema()
    graph.close()
    yield graph
    graph.close()


def write(project_dir: Path, *names: str) -> None:
    for name in names:
        path = project_dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(name, encoding="utf-8")


def warning_rows(graph: GraphStore) -> list[tuple[str, str, str, str]]:
    """Every `(file, code, message, stage)` row in `ingest_warnings`."""
    with closing(sqlite3.connect(str(graph.db_path))) as conn:
        return [
            (row[0], row[1], row[2], row[3])
            for row in conn.execute(
                "SELECT file, code, message, stage FROM ingest_warnings "
                "ORDER BY id"
            )
        ]


def file_rows(graph: GraphStore) -> dict[str, tuple[str, str]]:
    """`path -> (parser_name, parser_version)` for every `files` row."""
    with closing(sqlite3.connect(str(graph.db_path))) as conn:
        return {
            row[0]: (row[1], row[2])
            for row in conn.execute(
                "SELECT path, parser_name, parser_version FROM files"
            )
        }


def raised(graph: GraphStore) -> list[tuple[str, str, str, str]]:
    return [row for row in warning_rows(graph) if row[1] == WARN_PARSER_RAISED]


# --------------------------------------------------------------------------
# Dispatch
# --------------------------------------------------------------------------


def test_the_walk_collects_exactly_the_registered_endings(
    project_dir: Path,
) -> None:
    write(project_dir, "a.aaa", "b.bbb", "c.ccc", "nested/d.AAA")
    table = (
        register(FakeReader("fake-a", (".aaa",))),
        register(FakeReader("fake-b", (".bbb",))),
    )

    files, warnings = walk_source_files(project_dir, registrations=table)

    assert [path.as_posix() for path in files] == [
        "projects/demo/a.aaa",
        "projects/demo/b.bbb",
        "projects/demo/nested/d.AAA",
    ]
    assert warnings == []


@pytest.mark.anyio
async def test_each_reader_receives_only_its_own_files_and_stamps_its_name(
    project_dir: Path, store: GraphStore
) -> None:
    write(project_dir, "a.aaa", "b.bbb", "c.ccc", "nested/d.AAA")
    reader_a = FakeReader("fake-a", (".aaa",))
    reader_b = FakeReader("fake-b", (".bbb",))

    summary = await ingest_project(
        store, project_dir, registrations=(register(reader_a), register(reader_b))
    )

    assert reader_a.seen == ["projects/demo/a.aaa", "projects/demo/nested/d.AAA"]
    assert reader_b.seen == ["projects/demo/b.bbb"]
    assert summary.files_collected == 3
    assert summary.files_indexed == 3
    assert file_rows(store) == {
        "projects/demo/a.aaa": ("fake-a", "0.1.0"),
        "projects/demo/b.bbb": ("fake-b", "0.1.0"),
        "projects/demo/nested/d.AAA": ("fake-a", "0.1.0"),
    }


# --------------------------------------------------------------------------
# The crash guard
# --------------------------------------------------------------------------


@pytest.mark.anyio
async def test_a_reader_that_raises_costs_its_file_not_the_project(
    project_dir: Path, store: GraphStore
) -> None:
    """Record `0179` Q3: skip the file, warn, load the rest.

    Before the guard existed the `RuntimeError` escaped `ingest_project` and
    nothing was persisted -- the failure this case was watched producing.
    """
    write(project_dir, "a.aaa", "boom.aaa", "b.bbb")
    reader_a = FakeReader(
        "fake-a",
        (".aaa",),
        raises_on={"boom.aaa": RuntimeError("reader fault\non two lines")},
    )
    reader_b = FakeReader("fake-b", (".bbb",))
    progress: list[str] = []

    async def on_progress(_fraction: float, text: str) -> None:
        progress.append(text)

    summary = await ingest_project(
        store,
        project_dir,
        on_progress,
        registrations=(register(reader_a), register(reader_b)),
    )

    assert summary.files_collected == 3
    assert summary.files_indexed == 2, "every file but the raising one indexed"
    assert set(file_rows(store)) == {"projects/demo/a.aaa", "projects/demo/b.bbb"}
    assert "skipped boom.aaa" in progress

    rows = raised(store)
    assert len(rows) == 1
    file, _code, message, stage = rows[0]
    assert file == "projects/demo/boom.aaa"
    assert stage == DegradationStage.CHUNK_INDEX.value
    assert "fake-a 0.1.0" in message
    assert "RuntimeError: reader fault on two lines" in message
    assert "\n" not in message

    findings = store.warnings_for_project(PROJECT)
    reported = [w for w in findings.warnings if w.code == WARN_PARSER_RAISED]
    assert [(w.file, w.span) for w in reported] == [("projects/demo/boom.aaa", None)]


@pytest.mark.anyio
async def test_a_second_ingest_leaves_exactly_one_raised_row(
    project_dir: Path, store: GraphStore
) -> None:
    """The reap call in `_persist`: without it each re-ingest of the same
    troubled tree appends the row again. A tree that stops crashing sheds it.
    """
    write(project_dir, "a.aaa", "boom.aaa")
    crashing = FakeReader(
        "fake-a", (".aaa",), raises_on={"boom.aaa": ValueError("bad")}
    )

    await ingest_project(store, project_dir, registrations=(register(crashing),))
    await ingest_project(store, project_dir, registrations=(register(crashing),))
    assert len(raised(store)) == 1

    healed = FakeReader("fake-a", (".aaa",))
    await ingest_project(store, project_dir, registrations=(register(healed),))
    assert raised(store) == []


@pytest.mark.anyio
async def test_a_tree_emptied_after_a_crash_sheds_its_raised_row(
    project_dir: Path, store: GraphStore
) -> None:
    """The reap call in `_persist_walk_only`: the walk-yielded-nothing path."""
    write(project_dir, "boom.aaa")
    crashing = FakeReader(
        "fake-a", (".aaa",), raises_on={"boom.aaa": KeyError("missing")}
    )
    await ingest_project(store, project_dir, registrations=(register(crashing),))
    assert len(raised(store)) == 1

    (project_dir / "boom.aaa").unlink()
    summary = await ingest_project(
        store, project_dir, registrations=(register(crashing),)
    )

    assert summary.files_collected == 0
    assert raised(store) == []


@pytest.mark.anyio
async def test_cancellation_raised_by_a_reader_is_not_swallowed(
    project_dir: Path, store: GraphStore
) -> None:
    """`asyncio.CancelledError` is not an `Exception`, so the guard does not
    catch it and a cancelled job still cancels."""
    write(project_dir, "a.aaa")
    reader = FakeReader(
        "fake-a", (".aaa",), raises_on={"a.aaa": asyncio.CancelledError()}
    )

    with pytest.raises(asyncio.CancelledError):
        await ingest_project(store, project_dir, registrations=(register(reader),))

    assert warning_rows(store) == []


@pytest.mark.anyio
async def test_an_oserror_still_yields_the_unreadable_warning(
    project_dir: Path, store: GraphStore
) -> None:
    write(project_dir, "a.aaa", "locked.aaa")
    reader = FakeReader(
        "fake-a",
        (".aaa",),
        raises_on={"locked.aaa": PermissionError(13, "Permission denied")},
    )

    summary = await ingest_project(store, project_dir, registrations=(register(reader),))

    assert summary.files_indexed == 1
    assert [(row[0], row[1]) for row in warning_rows(store)] == [
        ("projects/demo/locked.aaa", WARN_WALK_PATH_UNREADABLE)
    ]
    assert raised(store) == []


@pytest.mark.anyio
async def test_a_refused_table_fails_the_job_before_anything_is_read(
    project_dir: Path, store: GraphStore
) -> None:
    """A registry fault is loud: it is raised, never turned into a warning."""
    write(project_dir, "a.aaa")
    placeholder = ParserRegistration(lambda _root: _Placeholder(), (".aaa",))

    with pytest.raises(ParserRegistryError, match="placeholder"):
        await ingest_project(store, project_dir, registrations=(placeholder,))

    assert warning_rows(store) == []
    assert file_rows(store) == {}


# --------------------------------------------------------------------------
# The shipped table
# --------------------------------------------------------------------------


@pytest.mark.anyio
async def test_the_shipped_table_collects_the_containers_and_not_loose_st(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """THE LOOSE-`.st` PIN (record `0179` Q1).

    `testdata/st` holds four TwinCAT containers and `Sample.st`. The shipped
    table collects the four and not the loose file, though the TwinCAT reader
    itself claims `.st`. `P17-Q` -- view, edit and graph loose `.st` -- is the
    row that moves this pin, under its own record.
    """
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv(PROJECTS_DIR_ENV, "testdata")
    st_project = resolve_project_dir("st")
    assert (st_project / "Sample.st").is_file()

    collected = collect_source_files(st_project)
    folded = {suffix.casefold() for suffix in SOURCE_SUFFIXES}
    assert len(collected) == 4
    assert all(path.suffix.casefold() in folded for path in collected)

    graph = GraphStore(db_path=tmp_path / "shipped.db")
    graph.open()
    graph.apply_schema()
    graph.close()
    summary = await ingest_project(graph, st_project)

    assert summary.files_collected == 4
    rows = file_rows(graph)
    assert len(rows) == 4
    assert not any(path.endswith(".st") for path in rows)
    assert set(rows.values()) == {("st", "1.2.0")}
