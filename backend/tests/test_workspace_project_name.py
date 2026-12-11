"""Ingest a workspace copy of the kind **Add project** actually produces.

`DEF-57`, record `0076`. Every other test in this suite ingests
`testdata/project/PlantLine` **directly**, where `PlantLine.tsproj` and
`PlantLine_PLC/PlantLine_PLC.plcproj` are both present and
`_derive_project`'s ladder always answers on a real rung. Nothing anywhere
ingested the tree the launcher's importer leaves behind -- containers only,
no project file -- and that gap is the entire reason the defect shipped
past every green gate (`0076` decision 7 requirement 1).

The two fixtures here are the same corpus twice:

* `workspace_with_project_files` -- what the importer produces **after**
  `P9-H2`'s C# half: all 47 files.
* `workspace_containers_only` -- what it produced **before**: the 45
  containers, byte-identical, with the two project files withheld. This is
  the shape `P9-H` measured on the installed product.

The C# half is pinned on its own side of the seam by
`WorkspaceProjectsTests.Copy_TakesTheProjectFilesSoTheNameCanBeDerived`;
no single test process runs both languages, so the join between them is
proved on the real artifact in the block's installer drill, not faked here.

**Why `.git` is planted at the fixture root.** `_derive_project`'s ladder is
bounded by a `.git` ancestor, the filesystem root, or 20 levels (`0012`).
Under `tmp_path` there is no `.git`, so the walk would climb out of the
fixture and glob every ancestor directory up to the drive root -- and a
stray `*.plcproj` anywhere above the pytest temporary directory would turn
the containers-only case green for a reason that has nothing to do with
this fix. Planting the bound makes each case's answer depend on the fixture
alone. It does not soften the case: in the shipped product there is no
`.git` above the workspace either, and the walk fell through there too.
"""

from __future__ import annotations

import shutil
from collections.abc import Iterator
from pathlib import Path

import pytest

from backend.app.graph.project_walk import (
    PROJECTS_DIR_ENV,
    SOURCE_SUFFIXES,
    ingest_project,
    resolve_project_dir,
)
from backend.app.graph.store import GraphStore
from backend.app.parsers import st_parser
from backend.app.parsers.base import DegradationStage

REPO_ROOT = Path(__file__).resolve().parents[2]

#: The committed TwinCAT corpus, copied rather than ingested in place.
CORPUS_DIR = REPO_ROOT / "testdata" / "project" / "PlantLine"

#: The workspace project's own directory name -- sense 2 of *project*, the
#: name the ingest reports and the key `warnings_for_project` takes.
WORKSPACE_PROJECT = "PlantLine"

#: The PLC project name -- sense 3, stamped on every `GraphNode.project`.
#: `PlantLine_PLC/PlantLine_PLC.plcproj` is the file that carries it.
PLC_PROJECT = "PlantLine_PLC"

_FOLDED_SUFFIXES = frozenset(s.casefold() for s in SOURCE_SUFFIXES)


def _is_container(path: Path) -> bool:
    return path.suffix.casefold() in _FOLDED_SUFFIXES


def _build_workspace(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, project_files: bool
) -> Path:
    """Lay out `<tmp>/projects/PlantLine` and point the walker at it.

    `monkeypatch.chdir(tmp_path)` rather than a root elsewhere on disk:
    `resolve_projects_root` refuses a root outside the process working
    directory, because the parser records each file under the same relative
    path it opened it with and the store refuses an absolute `source_file`
    (DEF-18, `0013`). `test_ingest_route.py`'s `at_repo_root` fixture is the
    same move with the repository as the root.
    """
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".git").mkdir()

    destination = tmp_path / "projects" / WORKSPACE_PROJECT
    for source in sorted(CORPUS_DIR.rglob("*")):
        if not source.is_file():
            continue
        if not project_files and not _is_container(source):
            continue
        target = destination / source.relative_to(CORPUS_DIR)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)

    monkeypatch.setenv(PROJECTS_DIR_ENV, "projects")
    return destination


@pytest.fixture()
def store(tmp_path: Path) -> Iterator[GraphStore]:
    """A schema-applied store with nothing held open between operations."""
    s = GraphStore(db_path=tmp_path / "graph.db")
    s.open()
    s.apply_schema()
    s.close()
    yield s
    s.close()


@pytest.fixture()
def workspace_with_project_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Path:
    return _build_workspace(tmp_path, monkeypatch, project_files=True)


@pytest.fixture()
def workspace_containers_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Path:
    return _build_workspace(tmp_path, monkeypatch, project_files=False)


def _container_count() -> int:
    """The corpus's container count, derived from disk at run time."""
    return sum(1 for path in CORPUS_DIR.rglob("*") if path.is_file() and _is_container(path))


# --------------------------------------------------------------------------
# The fixtures themselves -- a wrong fixture would make every claim below
# describe something other than a workspace copy.
# --------------------------------------------------------------------------


def test_the_two_fixtures_differ_by_exactly_the_two_project_files(
    workspace_with_project_files: Path,
) -> None:
    """Named from disk, not transcribed: the corpus is 45 + 2."""
    everything = {
        path.relative_to(workspace_with_project_files).as_posix()
        for path in workspace_with_project_files.rglob("*")
        if path.is_file()
    }
    containers = {name for name in everything if _is_container(Path(name))}

    assert everything - containers == {
        "PlantLine.tsproj",
        "PlantLine_PLC/PlantLine_PLC.plcproj",
    }
    assert len(containers) == _container_count()
    assert len(everything) == len(containers) + 2


# --------------------------------------------------------------------------
# DEF-57 -- what the ingest stamps, with and without the project files
# --------------------------------------------------------------------------


@pytest.mark.anyio
async def test_a_complete_workspace_copy_stamps_the_real_plc_project(
    workspace_with_project_files: Path, store: GraphStore
) -> None:
    """The post-fix import: one PLC project name, and no fallback warning.

    This is the control. It passes today and must keep passing: the fix to
    the fallback may not disturb the case where the ladder answers on a real
    rung, because that is every ingest run from the repository.
    """
    summary = await ingest_project(store, resolve_project_dir(WORKSPACE_PROJECT))
    assert summary.files_collected == _container_count()
    assert summary.files_indexed == summary.files_collected

    findings = store.warnings_for_project(WORKSPACE_PROJECT)

    assert findings.stamped_projects == (PLC_PROJECT,)
    assert [w.code for w in findings.warnings] == []


@pytest.mark.anyio
async def test_a_containers_only_copy_stamps_the_ingest_root_not_nine_folders(
    workspace_containers_only: Path, store: GraphStore
) -> None:
    """`DEF-57` half two, in one assertion.

    Before the fix `_derive_project` falls through both real rungs to the
    file's **immediate parent folder**, so this one solution reports as many
    PLC projects as it has container-holding subdirectories -- `Comms`,
    `Control`, `DUTs`, `Devices`, `Functions`, `GVLs`, `POUs`, `Stations` --
    and `P9-G`'s multi-project guard then refuses a generate that names any
    of them. After it, the fallback is the root of the tree being ingested,
    which is one name and is the only name anything upstream ever knew.
    """
    summary = await ingest_project(store, resolve_project_dir(WORKSPACE_PROJECT))
    assert summary.files_collected == _container_count()

    findings = store.warnings_for_project(WORKSPACE_PROJECT)

    assert findings.stamped_projects == (WORKSPACE_PROJECT,)


@pytest.mark.anyio
async def test_the_fallback_says_so_once_per_file(
    workspace_containers_only: Path, store: GraphStore
) -> None:
    """`0076` decision 6: the guess stops being silent.

    **Once per file, and that is forced rather than chosen.** `index_file`
    owns `DELETE FROM ingest_warnings WHERE file = ?` and `append_warnings`
    runs once per ingest after it (`0024` Q3), so a warning whose `file`
    names anything that is not an indexed file has nothing that will ever
    wipe it and would gain a row on every ingest, forever. 45 files with no
    project file therefore produce 45 warnings, and `IngestFindings` already
    documents that duplicates are real and are not collapsed.

    The stage is `structured`: nothing degraded. A clean structured parse
    that merely could not name its project is still a structured parse, and
    `DegradationStage` has three rungs and no "unknown".
    """
    await ingest_project(store, resolve_project_dir(WORKSPACE_PROJECT))

    findings = store.warnings_for_project(WORKSPACE_PROJECT)
    fallback = [
        w for w in findings.warnings if w.code == st_parser.WARN_PROJECT_NOT_DERIVED
    ]

    assert len(fallback) == _container_count()
    assert len({w.file for w in fallback}) == _container_count()
    assert {w.stage for w in fallback} == {DegradationStage.STRUCTURED}
    assert all(WORKSPACE_PROJECT in w.message for w in fallback)


def test_the_new_warning_code_is_exported() -> None:
    """A `WARN_*` constant callers cannot import is a private string.

    Its two siblings are in `__all__` and `0012` put them there; this one
    joins them rather than being reachable only through the module object.
    """
    assert st_parser.WARN_PROJECT_NOT_DERIVED == "WARN_PROJECT_NOT_DERIVED"
    assert "WARN_PROJECT_NOT_DERIVED" in st_parser.__all__


def test_the_parser_version_bumped_for_the_changed_stamp() -> None:
    """`version` is an index-invalidation contract (`st_parser.py:807-811`).

    What `_derive_project` returns is folded into `derive_node_id`, so a
    stored row produced by the old fallback carries an id this parser would
    no longer produce. The repository corpus is unaffected in substance --
    the fallback never fires there -- but the bump is owed by the contract,
    not by the blast radius (`0076` decision 5).
    """
    assert st_parser.StructuredTextParser().version == "1.2.0"
