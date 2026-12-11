"""The generated-text to `EditKey` bridge (`P2-E`, decision `0033`).

Every assertion here is expressed against the fixture bytes on disk or against
the frozen behaviour of `serializer_twincat`, never against a snapshot of a
previous `apply.py` run — the same ground-truthing discipline
`test_serializer_twincat.py` records, for the same reason.

Two things about the fixtures are load-bearing and easy to get wrong:

* **The project string filters `nodes.project`, which the *parser* stamps.**
  `index_file(result, project=...)` writes its `project` argument to the
  `files` row only; node rows carry whatever `_derive_project` worked out from
  the path (`st_parser.py:457-479`), which for `testdata/st/**` is `"st"`.
  A test that indexes under one name and queries under another gets zero nodes
  and **passes vacuously**, so `test_the_container_enumeration_is_not_empty`
  exists to fail loudly if that ever drifts.
* **The ambiguity case is built in `tmp_path`, not committed.** Two containers
  holding the same member path is a state neither `testdata/st/` nor the
  45-file corpus contains. Copying the real fixture twice produces it out of
  genuine TwinCAT XML rather than a hand-authored near-duplicate, and adds no
  committed file that the ingest tests would then walk (§6.4 item 3).
"""

from __future__ import annotations

import difflib
import re
import shutil
from collections.abc import Iterator
from pathlib import Path

import pytest

from backend.app import apply as apply_module
from backend.app.apply import (
    APPLY_DIRNAME,
    ContainerEnumerationError,
    EditResolutionError,
    RoundTripError,
    UnknownProjectError,
    apply_generated_code,
    check_project_is_indexed,
    index_project_containers,
    prepare_container,
    prove_round_trip,
    resolve_edits,
    workspace_name,
)
from backend.app.graph.project_walk import ProjectPathRejectedError
from backend.app.graph.store import GraphStore
from backend.app.jobs import DATA_DIR_ENV
from backend.app.llm.structured import CodeEdit, GeneratedCode
from backend.app.parsers.base import DegradationStage
from backend.app.parsers.line_map import BlockKind
from backend.app.parsers.serializer_twincat import (
    DegradedContainerError,
    NoBlocksError,
    StaleLineMapError,
    UnsafeReplacementError,
    unchanged_segments,
)
from backend.app.parsers.st_parser import StructuredTextParser
from backend.app.parsers.twincat_unwrap import unwrap

REPO_ROOT = Path(__file__).resolve().parents[2]

FB_PUMP = "testdata/st/FB_Pump.TcPOU"
GVL_CONSTANTS = "testdata/st/GVL_Constants.TcGVL"
TRUNCATED = "testdata/malformed/Truncated.TcPOU"

#: What `_derive_project` stamps on nodes parsed from `testdata/st/**`:
#: no `.plcproj`/`.tsproj` ancestor, so the parent directory name is used.
PROJECT = "st"

#: Every GUID TwinCAT stamps into a container is an `Id="{...}"` value.
GUID_RE = re.compile(rb'Id="\{[0-9a-fA-F-]+\}"')

#: Deliberately not the case the line map stores (`fb_pump.run`): the
#: serializer matches member paths case-insensitively and so must resolution.
RUN_MEMBER = "FB_Pump.Run"
RUN_BODY_BEFORE = "Run := TRUE;"
RUN_BODY_AFTER = "Run := FALSE;"


def an_answer(*edits: CodeEdit) -> GeneratedCode:
    """A schema-valid `GeneratedCode` carrying `edits`."""
    return GeneratedCode(
        schema_version=1,
        summary="Stop the pump reporting success unconditionally.",
        edits=edits,
        warnings=(),
    )


def a_run_edit(code: str = RUN_BODY_AFTER + "\n") -> CodeEdit:
    """One edit against `FB_Pump.Run`'s implementation block."""
    return CodeEdit(
        member_path=RUN_MEMBER,
        block_kind=BlockKind.IMPLEMENTATION,
        code=code,
        rationale="The method must not claim success before the pump runs.",
    )


@pytest.fixture
def repo_store(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[GraphStore]:
    """A store holding real parser output for two committed fixtures.

    The chdir is load-bearing: stored paths are relative to the process
    working directory, which is what `resolve_readable_source` joins them to.
    """
    monkeypatch.chdir(REPO_ROOT)
    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    parser = StructuredTextParser()
    for file in (FB_PUMP, GVL_CONSTANTS):
        store.index_file(parser.parse(Path(file)), project=PROJECT)
    try:
        yield store
    finally:
        store.close()


@pytest.fixture
def projects_root() -> Path:
    """The root the committed fixtures sit under."""
    return (REPO_ROOT / "testdata").resolve()


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    """A workspace outside the projects root, as decision 2 requires."""
    return tmp_path / "workspace"


def _writable_project(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *names: str
) -> tuple[GraphStore, Path]:
    """Copy `FB_Pump.TcPOU` under a fresh, writable projects root and index it."""
    monkeypatch.chdir(tmp_path)
    root = (tmp_path / "projects").resolve()
    (root / PROJECT).mkdir(parents=True)

    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    parser = StructuredTextParser()
    for name in names:
        shutil.copy(REPO_ROOT / FB_PUMP, root / PROJECT / name)
        stored = f"projects/{PROJECT}/{name}"
        store.index_file(parser.parse(Path(stored)), project=PROJECT)
    return store, root


@pytest.fixture
def writable_project(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[tuple[GraphStore, Path]]:
    """One container, on disk and editable — for the stale-container proof."""
    store, root = _writable_project(tmp_path, monkeypatch, "FB_Pump.TcPOU")
    try:
        yield store, root
    finally:
        store.close()


@pytest.fixture
def ambiguous_project(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[tuple[GraphStore, Path]]:
    """Two containers holding the same member path — exit criterion 2."""
    store, root = _writable_project(
        tmp_path, monkeypatch, "FB_Pump.TcPOU", "FB_Pump_Copy.TcPOU"
    )
    try:
        yield store, root
    finally:
        store.close()


# --------------------------------------------------------------------------
# Resolution -- exit criteria 1 and 2
# --------------------------------------------------------------------------


def test_the_container_enumeration_is_not_empty(repo_store: GraphStore) -> None:
    """Guard against a vacuous pass in every resolution test below.

    `index_file`'s `project` argument reaches the `files` row only; node rows
    carry the parser's derived project. If those two ever diverge the query
    returns nothing, resolution refuses everything, and a suite that only
    asserted refusals would still be green.
    """
    index = index_project_containers(repo_store, PROJECT)

    assert index, "no containers enumerated; every resolution test is vacuous"
    assert ("fb_pump.run", BlockKind.IMPLEMENTATION) in index
    assert index[("fb_pump.run", BlockKind.IMPLEMENTATION)] == [FB_PUMP]


def test_an_edit_resolves_to_exactly_one_container(
    repo_store: GraphStore,
) -> None:
    resolved = resolve_edits(an_answer(a_run_edit()), store=repo_store, project=PROJECT)

    assert len(resolved) == 1
    assert resolved[0].file == FB_PUMP
    assert resolved[0].member_path == RUN_MEMBER
    assert resolved[0].key == ("fb_pump.run", BlockKind.IMPLEMENTATION)


def test_an_unresolvable_edit_refuses_the_whole_answer(
    repo_store: GraphStore,
) -> None:
    """Decision 4: a resolvable edit alongside an unresolvable one produces
    nothing, because dropping the second would be a lost user change."""
    unknown = CodeEdit(
        member_path="FB_Nowhere.Run",
        block_kind=BlockKind.IMPLEMENTATION,
        code="Run := TRUE;\n",
        rationale="Addresses a block no container in this project holds.",
    )

    with pytest.raises(EditResolutionError) as excinfo:
        resolve_edits(
            an_answer(a_run_edit(), unknown),
            store=repo_store,
            project=PROJECT,
        )

    message = str(excinfo.value)
    assert "1 of 2 edits" in message
    assert "FB_Nowhere.Run/implementation" in message
    assert "no indexed container" in message


def test_every_resolution_failure_is_reported_together(
    repo_store: GraphStore,
) -> None:
    """Decision 4 again: the user fixes five faults once, not one at a time."""
    first = CodeEdit(
        member_path="FB_Missing.One",
        block_kind=BlockKind.IMPLEMENTATION,
        code="One := 1;\n",
        rationale="First unresolvable edit.",
    )
    second = CodeEdit(
        member_path="FB_Missing.Two",
        block_kind=BlockKind.DECLARATION,
        code="METHOD Two : BOOL\n",
        rationale="Second unresolvable edit.",
    )

    with pytest.raises(EditResolutionError) as excinfo:
        resolve_edits(an_answer(first, second), store=repo_store, project=PROJECT)

    message = str(excinfo.value)
    assert "FB_Missing.One/implementation" in message
    assert "FB_Missing.Two/declaration" in message


def test_two_containers_holding_the_same_member_are_ambiguous(
    ambiguous_project: tuple[GraphStore, Path], tmp_path: Path
) -> None:
    """Exit criterion 2, against a state that really exists on disk."""
    store, root = ambiguous_project

    index = index_project_containers(store, PROJECT)
    holders = index[("fb_pump.run", BlockKind.IMPLEMENTATION)]
    assert len(holders) == 2, "the fixture does not contain the ambiguous state"

    with pytest.raises(EditResolutionError) as excinfo:
        apply_generated_code(
            an_answer(a_run_edit()),
            store=store,
            project=PROJECT,
            projects_root=root,
            workspace=tmp_path / "workspace",
        )

    message = str(excinfo.value)
    assert "ambiguous" in message
    assert "FB_Pump.Run/implementation" in message
    assert "2 containers" in message
    assert not (tmp_path / "workspace").exists()


def test_a_capped_enumeration_refuses(repo_store: GraphStore) -> None:
    """Decision 10, driven through the store's own `truncated` flag.

    Asserted by lowering the cap rather than by indexing 5001 containers: the
    refusal is on `GraphResult.truncated`, and the store sets that from the
    limit it was given.
    """
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(apply_module, "MAX_QUERY_LIMIT", 1)
        with pytest.raises(ContainerEnumerationError) as excinfo:
            index_project_containers(repo_store, PROJECT)

    assert "incomplete" in str(excinfo.value)


# --------------------------------------------------------------------------
# The "project" name collision -- `P9-G`, `0075` decision 1
# --------------------------------------------------------------------------


def test_the_stamped_project_name_is_accepted(repo_store: GraphStore) -> None:
    """The one that matters most: the guard must not refuse a real project.

    A refusal that is too eager breaks the product outright, so this is
    asserted before the refusal below rather than after it. `PROJECT` is
    what `_derive_project` stamps for `testdata/st/**`, so this is the value
    a working caller sends.
    """
    check_project_is_indexed(repo_store, PROJECT)


def test_a_project_no_container_carries_is_refused(repo_store: GraphStore) -> None:
    """The collision itself, at the bridge level.

    `"project"` is the name of the directory `testdata/project` would be
    walked as -- the shape of the value the ingest hands back -- and no node
    row carries it.
    """
    with pytest.raises(UnknownProjectError) as excinfo:
        check_project_is_indexed(repo_store, "project")

    # The quoted form, not the bare word: the message says "project" several
    # times in its own prose, so a bare substring check would pass without
    # the refused value ever being named.
    assert "'project'" in str(excinfo.value)


def test_the_refusal_names_the_value_that_would_work(
    repo_store: GraphStore,
) -> None:
    """`0075` decision 1's second half: a refusal that does not name the
    working value is only half the operator's answer."""
    with pytest.raises(UnknownProjectError) as excinfo:
        check_project_is_indexed(repo_store, "PlantLine")

    message = str(excinfo.value)
    assert repr(PROJECT) in message, "the refusal does not name the working value"
    assert "PlantLine" in message, "the refusal does not name what was asked for"


def test_the_refusal_says_so_when_nothing_is_indexed_at_all(
    tmp_path: Path,
) -> None:
    """An empty index is a different situation and gets a different sentence:
    naming an empty list of working values would be no help at all."""
    store = GraphStore(db_path=tmp_path / "empty.db")
    store.open()
    store.apply_schema()
    try:
        with pytest.raises(UnknownProjectError) as excinfo:
            check_project_is_indexed(store, PROJECT)
    finally:
        store.close()

    message = str(excinfo.value)
    assert "no project at all" in message
    assert "ingest a project first" in message


def test_a_capped_name_listing_says_it_may_be_incomplete(
    repo_store: GraphStore,
) -> None:
    """`index_project_containers`' own honesty discipline, applied to the
    listing this refusal prints: a capped list is labelled, never presented
    as the whole truth. Driven through the store's `truncated` flag by
    lowering the cap, as `test_a_capped_enumeration_refuses` does."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(apply_module, "MAX_QUERY_LIMIT", 1)
        with pytest.raises(UnknownProjectError) as excinfo:
            check_project_is_indexed(repo_store, "PlantLine")

    assert "may be incomplete" in str(excinfo.value)


# --------------------------------------------------------------------------
# Byte faithfulness and the Phase-2 exit gate -- exit criteria 3, 4, 5
# --------------------------------------------------------------------------


def test_bytes_outside_the_edit_are_positionally_identical(
    repo_store: GraphStore, projects_root: Path, workspace: Path
) -> None:
    """Exit criterion 3, asserted as bytes rather than as a line count."""
    original = (REPO_ROOT / FB_PUMP).read_bytes()

    result = apply_generated_code(
        an_answer(a_run_edit()),
        store=repo_store,
        project=PROJECT,
        projects_root=projects_root,
        workspace=workspace,
    )

    (container,) = result.containers
    produced = container.written_to.read_bytes()
    assert produced != original

    original_map = repo_store.line_map_for(FB_PUMP)
    assert original_map is not None
    produced_map = unwrap(container.written_to).line_map
    assert produced_map is not None

    assert unchanged_segments(original, original_map) == unchanged_segments(
        produced, produced_map
    )
    assert GUID_RE.findall(produced) == GUID_RE.findall(original)
    assert GUID_RE.findall(original), "the fixture carries no GUIDs to preserve"


def test_the_phase_two_exit_gate_is_a_one_hunk_diff(
    repo_store: GraphStore, projects_root: Path, workspace: Path
) -> None:
    """`V1_SLICE_MASTER_PLAN.md:1051-1052`: a scripted call with no UI drives a
    schema-valid answer through the bridge and the diff is a single hunk.

    The diff is computed here with `difflib`. The diff *producer* is `P2-F`,
    and building one in `backend/app/` would be this block's scope rule firing.
    """
    original = (REPO_ROOT / FB_PUMP).read_bytes()

    result = apply_generated_code(
        an_answer(a_run_edit()),
        store=repo_store,
        project=PROJECT,
        projects_root=projects_root,
        workspace=workspace,
    )

    (container,) = result.containers
    produced = container.written_to.read_bytes()

    diff = list(
        difflib.unified_diff(
            original.decode("utf-8").splitlines(keepends=True),
            produced.decode("utf-8").splitlines(keepends=True),
            n=0,
        )
    )
    hunks = [line for line in diff if line.startswith("@@")]
    removed = [line for line in diff if line.startswith("-") and line[1:2] != "-"]
    added = [line for line in diff if line.startswith("+") and line[1:2] != "+"]

    assert len(hunks) == 1, "".join(diff)
    assert len(removed) == 1 and RUN_BODY_BEFORE in removed[0]
    assert len(added) == 1 and RUN_BODY_AFTER in added[0]


def test_the_produced_container_round_trips(
    repo_store: GraphStore, projects_root: Path, workspace: Path
) -> None:
    """Exit criterion 5 / `BLUEPRINT_V2_4.md:158`, both clauses."""
    result = apply_generated_code(
        an_answer(a_run_edit()),
        store=repo_store,
        project=PROJECT,
        projects_root=projects_root,
        workspace=workspace,
    )

    (container,) = result.containers
    proof = unwrap(container.written_to)
    assert proof.tracker.stage is DegradationStage.STRUCTURED
    assert proof.line_map is not None
    assert ("fb_pump.run", BlockKind.IMPLEMENTATION) in {
        block.key for block in proof.line_map.blocks
    }
    # The substituted block now carries the new text, read back off disk.
    assert RUN_BODY_AFTER in container.written_to.read_text(encoding="utf-8")


def test_a_newline_less_edit_still_round_trips_byte_identically(
    repo_store: GraphStore, projects_root: Path, workspace: Path
) -> None:
    """DEF-47's regression pin (`0072` decision 3 point 4).

    The Run implementation's own text, minus the trailing newline the
    delegated CLI habitually drops, must produce a byte-identical container:
    the boundary terminator is container structure, restored by the text
    door, not content the model owes.
    """
    original = (REPO_ROOT / FB_PUMP).read_bytes()
    line_map = repo_store.line_map_for(FB_PUMP)
    assert line_map is not None
    block = next(
        b
        for b in line_map.blocks
        if b.key == ("fb_pump.run", BlockKind.IMPLEMENTATION)
    )
    seg = original[block.container_start_byte : block.container_end_byte]
    stripped = seg.decode("ascii").rstrip("\r\n")
    assert stripped + "\r\n" == seg.decode("ascii"), (
        "fixture block no longer ends with CRLF; this pin would be vacuous"
    )

    result = apply_generated_code(
        an_answer(a_run_edit(code=stripped)),
        store=repo_store,
        project=PROJECT,
        projects_root=projects_root,
        workspace=workspace,
    )

    (container,) = result.containers
    produced = container.written_to.read_bytes()
    assert produced == original


def test_a_degraded_result_fails_the_round_trip_proof() -> None:
    """`prove_round_trip` refuses on its own terms, not only in composition."""
    with pytest.raises(RoundTripError) as excinfo:
        prove_round_trip(REPO_ROOT / TRUNCATED, ())

    assert "structured" in str(excinfo.value)


def test_a_failed_round_trip_leaves_no_file_behind(
    repo_store: GraphStore,
    projects_root: Path,
    workspace: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Decision 2.3: the workspace never holds a container this block did not
    verify, so a proof failure removes what the same call wrote."""
    from backend.app import apply as apply_module

    def refuse(written: Path, substitutions: object) -> None:
        raise RoundTripError("forced failure")

    monkeypatch.setattr(apply_module, "prove_round_trip", refuse)

    with pytest.raises(RoundTripError):
        apply_generated_code(
            an_answer(a_run_edit()),
            store=repo_store,
            project=PROJECT,
            projects_root=projects_root,
            workspace=workspace,
        )

    assert list(workspace.iterdir()) == []


# --------------------------------------------------------------------------
# The refusal paths -- exit criteria 6, 7, 8, 9
# --------------------------------------------------------------------------


def test_a_container_changed_since_ingest_refuses(
    writable_project: tuple[GraphStore, Path], tmp_path: Path
) -> None:
    """Exit criterion 6, and the whole point of decision 8.

    The persisted map is what `rewrap` is given, so the serializer's own
    `StaleLineMapError` fires. Handing it a map freshly derived from these
    same bytes would make that refusal unreachable and overwrite the
    engineer's later edit.
    """
    store, root = writable_project
    stored = f"projects/{PROJECT}/FB_Pump.TcPOU"
    on_disk = root / PROJECT / "FB_Pump.TcPOU"

    # A change a person could plausibly have made since ingest, which still
    # leaves the container well-formed and structured.
    touched = on_disk.read_bytes().replace(
        b"SUPER^.Init();", b"SUPER^.Init(); (* edited by hand *)"
    )
    assert touched != on_disk.read_bytes()
    on_disk.write_bytes(touched)
    assert unwrap(Path(stored)).tracker.stage is DegradationStage.STRUCTURED

    with pytest.raises(StaleLineMapError):
        apply_generated_code(
            an_answer(a_run_edit()),
            store=store,
            project=PROJECT,
            projects_root=root,
            workspace=tmp_path / "workspace",
        )

    assert on_disk.read_bytes() == touched, "the source was modified"


def test_markup_in_a_plain_text_block_refuses(
    repo_store: GraphStore, projects_root: Path, workspace: Path
) -> None:
    """Exit criterion 7 — the one live `UnsafeReplacementError` path.

    `CodeEdit`'s validator pre-empts non-ASCII, NUL and `]]>`, but deliberately
    not a bare `<`: it is legitimate Structured Text and whether the target
    block is CDATA-wrapped is unknowable at validation time
    (`structured.py:255-260`). `GVL_Constants.TcGVL`'s declaration is the
    committed non-CDATA block, so this reaches the serializer's own check.
    """
    edit = CodeEdit(
        member_path="GVL_Constants",
        block_kind=BlockKind.DECLARATION,
        code="VAR_GLOBAL CONSTANT\n\tnLow : INT := 1; // low < high\nEND_VAR\n",
        rationale="A comment containing a bare less-than sign.",
    )

    with pytest.raises(UnsafeReplacementError) as excinfo:
        apply_generated_code(
            an_answer(edit),
            store=repo_store,
            project=PROJECT,
            projects_root=projects_root,
            workspace=workspace,
        )

    assert "non-CDATA" in str(excinfo.value)
    assert not workspace.exists()


def test_a_degraded_container_refuses(repo_store: GraphStore) -> None:
    """Exit criterion 8, first half: `rewrap_file`'s check, made here."""
    line_map = repo_store.line_map_for(FB_PUMP)
    assert line_map is not None

    with pytest.raises(DegradedContainerError) as excinfo:
        prepare_container(source=REPO_ROOT / TRUNCATED, line_map=line_map, edits={})

    assert "structured" in str(excinfo.value)


def test_a_container_without_blocks_refuses(
    repo_store: GraphStore, tmp_path: Path
) -> None:
    """Exit criterion 8, second half."""
    line_map = repo_store.line_map_for(FB_PUMP)
    assert line_map is not None

    empty = tmp_path / "NoBlocks.TcPOU"
    empty.write_bytes(
        b'<?xml version="1.0" encoding="utf-8"?>\r\n'
        b'<TcPlcObject Version="1.1.0.1">\r\n'
        b'  <POU Name="FB_Empty" Id="{0a0b0c0d-0000-1111-2222-333344445555}">'
        b"\r\n  </POU>\r\n</TcPlcObject>\r\n"
    )

    with pytest.raises(NoBlocksError):
        prepare_container(source=empty, line_map=line_map, edits={})


def test_a_source_outside_the_projects_root_refuses(
    repo_store: GraphStore, tmp_path: Path
) -> None:
    """Exit criterion 9: containment holds, and holds through
    `resolve_readable_source` rather than a second check written here."""
    with pytest.raises(ProjectPathRejectedError) as excinfo:
        apply_generated_code(
            an_answer(a_run_edit()),
            store=repo_store,
            project=PROJECT,
            projects_root=tmp_path / "elsewhere",
            workspace=tmp_path / "workspace",
        )

    # The refusal names the stored relative path and never the resolved
    # absolute target (`0027:188-190`), so it cannot leak where the root sits.
    assert FB_PUMP in str(excinfo.value)
    assert str(REPO_ROOT) not in str(excinfo.value)


# --------------------------------------------------------------------------
# Where the output lands -- exit criterion 10
# --------------------------------------------------------------------------


def test_output_lands_in_the_workspace_and_never_the_projects_root(
    repo_store: GraphStore, projects_root: Path, workspace: Path
) -> None:
    result = apply_generated_code(
        an_answer(a_run_edit()),
        store=repo_store,
        project=PROJECT,
        projects_root=projects_root,
        workspace=workspace,
    )

    (written,) = result.written
    assert written.resolve().is_relative_to(workspace.resolve())
    assert not written.resolve().is_relative_to(projects_root)
    # The engineer's own container is untouched, byte for byte.
    assert (REPO_ROOT / FB_PUMP).read_bytes() == result.containers[0].original


def test_the_default_workspace_is_under_the_data_directory(
    repo_store: GraphStore,
    projects_root: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Decision 2: the default landing place is the data dir, the sibling of
    `routes/generate.py`'s `generated/` — never anything under the project."""
    data_dir = tmp_path / "data"
    monkeypatch.setenv(DATA_DIR_ENV, str(data_dir))

    result = apply_generated_code(
        an_answer(a_run_edit()),
        store=repo_store,
        project=PROJECT,
        projects_root=projects_root,
    )

    (written,) = result.written
    assert written.parent == data_dir / APPLY_DIRNAME
    assert not written.resolve().is_relative_to(projects_root)


def test_the_workspace_name_is_derived_and_never_joined() -> None:
    """Decision 2.1: a stored path is guaranteed relative and **not**
    guaranteed contained, so it is collapsed to one flat name rather than
    used as a path component."""
    name = workspace_name("POUs/Comms/FB_ModbusClient.TcPOU")

    assert "/" not in name and "\\" not in name
    assert name.startswith("FB_ModbusClient.")
    assert name.endswith(".TcPOU")
    # Deterministic: re-running the same request overwrites its own output.
    assert name == workspace_name("POUs/Comms/FB_ModbusClient.TcPOU")
    # And distinct for a same-named container in another folder.
    assert name != workspace_name("POUs/Motion/FB_ModbusClient.TcPOU")


def test_a_traversal_flavoured_stored_path_cannot_escape_the_workspace() -> None:
    """The property decision 2.1 buys: even a stored path containing `..`
    produces a flat filename, so no second containment check is needed."""
    name = workspace_name("../../etc/FB_Evil.TcPOU")

    assert "/" not in name and ".." not in name.replace("..TcPOU", "")
    assert (Path("workspace") / name).parent == Path("workspace")
