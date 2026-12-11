"""The apply step and its endpoint (`P2-G`, decision `0038`).

The product's first write into a user's codebase. The producer half pins
`write_into_project` — the backup, the atomic replace and the all-or-nothing
rollback (`0038` decisions 2 and 3); the route half pins
`POST /generate/{job_id}/apply` — the confirmation gate (`0038` decision 1)
and every refusal's code (`0038` decision 5).

Every writing test runs against a **copy** of the committed fixtures under a
tmp projects root (`test_apply_bridge.py:135-151`'s pattern): the committed
`testdata/**` tree is never written. The schema and OpenAPI pins live here
rather than in `test_envelope_freeze.py` for the reason
`test_diff_route.py:8-11` records; the one pin that does live there is the
request-schema pair `0038` decision 6 adds.
"""

from __future__ import annotations

import json
import shutil
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import jsonschema
import pytest
from fastapi.testclient import TestClient

import backend.app.apply as apply_module
from backend.app.apply import (
    BACKUP_DIRNAME,
    ProjectWriteError,
    apply_generated_code,
    workspace_name,
    write_into_project,
)
from backend.app.graph.store import GraphStore
from backend.app.jobs import resolve_data_dir
from backend.app.llm.provider import LLMProvider, ModelProfile
from backend.app.llm.structured import CodeEdit, GeneratedCode
from backend.app.main import app
from backend.app.parsers.base import DegradationStage
from backend.app.parsers.line_map import BlockKind
from backend.app.parsers.serializer_twincat import DegradedContainerError
from backend.app.parsers.st_parser import StructuredTextParser
from backend.app.parsers.twincat_unwrap import unwrap
from backend.app.routes import generate as generate_route
from backend.app.routes.generate import AppliedCode, ApplyRequest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
OPENAPI_PATH = REPO_ROOT / "contracts" / "openapi.json"

FB_PUMP_FIXTURE = "testdata/st/FB_Pump.TcPOU"
GVL_FIXTURE = "testdata/st/GVL_Constants.TcGVL"
HEADERS = {"Authorization": "Bearer test-token"}

#: What `_derive_project` stamps on nodes parsed from a `<root>/st/**` copy:
#: no `.plcproj`/`.tsproj` ancestor, so the parent directory name is used.
PROJECT = "st"

#: Where the copies land, relative to the tmp cwd — the stored paths.
FB_PUMP = f"projects/{PROJECT}/FB_Pump.TcPOU"
GVL_CONSTANTS = f"projects/{PROJECT}/GVL_Constants.TcGVL"

RUN_MEMBER = "FB_Pump.Run"
RUN_BODY_BEFORE = "Run := TRUE;"
RUN_BODY_AFTER = "Run := FALSE;"

#: A well-formed replacement for `GVL_Constants`' non-CDATA declaration —
#: no bare `<` or `&`, so `encode_block_text` accepts it.
GVL_DECL_AFTER = (
    "VAR_GLOBAL CONSTANT\n"
    "\tMAX_PUMPS : INT := 12;\n"
    "\tDEFAULT_SETPOINT : REAL := 50.0;\n"
    "END_VAR\n"
)

#: An answer the `P2-C` validator accepts whose one edit resolves against the
#: copied fixture, so the route tests drive the real bridge and a real write.
VALID_ANSWER = json.dumps(
    {
        "schema_version": 1,
        "summary": "Stop the pump reporting success unconditionally.",
        "edits": [
            {
                "member_path": RUN_MEMBER,
                "block_kind": "implementation",
                "code": RUN_BODY_AFTER + "\n",
                "rationale": "The method must not claim success before it runs.",
            }
        ],
        "warnings": [],
    }
)


def an_answer(*edits: CodeEdit) -> GeneratedCode:
    """A schema-valid `GeneratedCode` carrying `edits`."""
    return GeneratedCode(
        schema_version=1,
        summary="Stop the pump reporting success unconditionally.",
        edits=edits,
        warnings=(),
    )


def a_run_edit() -> CodeEdit:
    """One edit against `FB_Pump.Run`'s implementation block."""
    return CodeEdit(
        member_path=RUN_MEMBER,
        block_kind=BlockKind.IMPLEMENTATION,
        code=RUN_BODY_AFTER + "\n",
        rationale="The method must not claim success before the pump runs.",
    )


def a_gvl_edit() -> CodeEdit:
    """One edit against `GVL_Constants`' declaration block."""
    return CodeEdit(
        member_path="GVL_Constants",
        block_kind=BlockKind.DECLARATION,
        code=GVL_DECL_AFTER,
        rationale="Raise the pump ceiling.",
    )


def _copied_project(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *fixtures: str
) -> tuple[GraphStore, Path]:
    """Copy committed fixtures under a fresh, writable projects root and index
    them — `test_apply_bridge.py:135-151`'s pattern. The chdir is load-bearing:
    stored paths are relative to the process working directory."""
    monkeypatch.chdir(tmp_path)
    root = (tmp_path / "projects").resolve()
    (root / PROJECT).mkdir(parents=True)

    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    parser = StructuredTextParser()
    for fixture in fixtures:
        name = Path(fixture).name
        shutil.copy(REPO_ROOT / fixture, root / PROJECT / name)
        stored = f"projects/{PROJECT}/{name}"
        store.index_file(parser.parse(Path(stored)), project=PROJECT)
    return store, root


@pytest.fixture
def one_container(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[tuple[GraphStore, Path]]:
    """One writable container, for the success and single-file cases."""
    store, root = _copied_project(tmp_path, monkeypatch, FB_PUMP_FIXTURE)
    try:
        yield store, root
    finally:
        store.close()


@pytest.fixture
def two_containers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[tuple[GraphStore, Path]]:
    """Two writable containers, for the all-or-nothing proofs."""
    store, root = _copied_project(
        tmp_path, monkeypatch, FB_PUMP_FIXTURE, GVL_FIXTURE
    )
    try:
        yield store, root
    finally:
        store.close()


# --------------------------------------------------------------------------
# The producer -- exit criteria 3, 4 and 6
# --------------------------------------------------------------------------


def test_a_successful_apply_replaces_the_file_and_keeps_a_backup(
    one_container: tuple[GraphStore, Path], tmp_path: Path
) -> None:
    """Exit criteria 3 and 4: the engineer's file now holds the produced
    bytes, re-unwraps at `structured`, and the original is in the backup."""
    store, root = one_container
    source = root / PROJECT / "FB_Pump.TcPOU"
    original = source.read_bytes()
    backup_dir = tmp_path / "backups" / "job-1"

    result = apply_generated_code(
        an_answer(a_run_edit()),
        store=store,
        project=PROJECT,
        projects_root=root,
        workspace=tmp_path / "workspace",
    )
    written = write_into_project(result, backup_dir=backup_dir)

    assert written == (source,)
    assert source.read_bytes() == result.containers[0].result.content
    assert RUN_BODY_AFTER.encode() in source.read_bytes()
    assert unwrap(Path(FB_PUMP)).tracker.stage is DegradationStage.STRUCTURED

    backup = backup_dir / workspace_name(FB_PUMP)
    assert backup.read_bytes() == original

    # The atomic replace leaves no temporary litter beside the container.
    assert [p.name for p in sorted(source.parent.iterdir())] == ["FB_Pump.TcPOU"]


def test_a_mid_sequence_failure_restores_every_replaced_file(
    two_containers: tuple[GraphStore, Path],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Exit criterion 6, and `0038` decision 3: the second file's failure
    unwinds the first file's replace, so nothing in the project changed. The
    backups were all written before any replace, so both exist even here."""
    store, root = two_containers
    fb_source = root / PROJECT / "FB_Pump.TcPOU"
    gvl_source = root / PROJECT / "GVL_Constants.TcGVL"
    fb_original = fb_source.read_bytes()
    gvl_original = gvl_source.read_bytes()
    backup_dir = tmp_path / "backups" / "job-2"

    result = apply_generated_code(
        an_answer(a_run_edit(), a_gvl_edit()),
        store=store,
        project=PROJECT,
        projects_root=root,
        workspace=tmp_path / "workspace",
    )
    # Stored-path order: FB_Pump is replaced first, GVL_Constants second.
    assert [c.file for c in result.containers] == [FB_PUMP, GVL_CONSTANTS]

    real_replace = apply_module._replace_file

    def deny_gvl(destination: Path, content: bytes) -> None:
        if destination.name == "GVL_Constants.TcGVL":
            raise PermissionError(13, "held open by another process")
        real_replace(destination, content)

    monkeypatch.setattr(apply_module, "_replace_file", deny_gvl)

    with pytest.raises(ProjectWriteError) as excinfo:
        write_into_project(result, backup_dir=backup_dir)

    message = str(excinfo.value)
    assert GVL_CONSTANTS in message
    assert "may be open in the IDE" in message
    assert fb_source.read_bytes() == fb_original, "the rollback did not restore"
    assert gvl_source.read_bytes() == gvl_original
    assert (backup_dir / workspace_name(FB_PUMP)).read_bytes() == fb_original
    assert (backup_dir / workspace_name(GVL_CONSTANTS)).read_bytes() == gvl_original

    # No temporary litter in the project either.
    names = [p.name for p in sorted(fb_source.parent.iterdir())]
    assert names == ["FB_Pump.TcPOU", "GVL_Constants.TcGVL"]


def test_a_failed_rollback_names_what_was_left_changed(
    two_containers: tuple[GraphStore, Path],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`0038` decision 3's honest limitation, pinned: when the rollback itself
    fails, the refusal says so, names the file left changed, and points at the
    backups — a partial rollback that pretends to be complete would be worse
    than the failure it hides."""
    store, root = two_containers
    fb_source = root / PROJECT / "FB_Pump.TcPOU"
    fb_original = fb_source.read_bytes()
    backup_dir = tmp_path / "backups" / "job-3"

    result = apply_generated_code(
        an_answer(a_run_edit(), a_gvl_edit()),
        store=store,
        project=PROJECT,
        projects_root=root,
        workspace=tmp_path / "workspace",
    )

    real_replace = apply_module._replace_file

    def deny_gvl_and_the_restore(destination: Path, content: bytes) -> None:
        if destination.name == "GVL_Constants.TcGVL":
            raise PermissionError(13, "held open by another process")
        if destination.name == "FB_Pump.TcPOU" and content == fb_original:
            raise PermissionError(13, "locked between replace and restore")
        real_replace(destination, content)

    monkeypatch.setattr(apply_module, "_replace_file", deny_gvl_and_the_restore)

    with pytest.raises(ProjectWriteError) as excinfo:
        write_into_project(result, backup_dir=backup_dir)

    message = str(excinfo.value)
    assert "rollback then failed" in message
    assert FB_PUMP in message
    assert str(backup_dir) in message
    # The file the rollback could not restore holds the new content...
    assert fb_source.read_bytes() == result.containers[0].result.content
    # ...and its original is still recoverable from the backup.
    assert (backup_dir / workspace_name(FB_PUMP)).read_bytes() == fb_original


def test_a_file_lossy_at_apply_time_is_refused_before_rewrap(
    one_container: tuple[GraphStore, Path], tmp_path: Path
) -> None:
    """The refusal composition P15-C traced by hand and decision 0124
    decision 5 pins: the gate re-unwraps the on-disk bytes, so a container
    healthy at ingest but lossy at apply time is refused at the stage check —
    before ``rewrap`` runs. A ``0x81`` byte is invalid UTF-8 and undefined in
    cp1252, so the decode ladder's lossy rung fires and the stage degrades.
    That the refusal is ``DegradedContainerError`` and not
    ``StaleLineMapError`` is the ordering proof: the corrupted bytes would
    fail the rewrap hash check too, so the stage check demonstrably came
    first. Nothing is written either way — the gate reads, only
    ``write_into_project`` writes."""
    store, root = one_container
    source = root / PROJECT / "FB_Pump.TcPOU"
    original = source.read_bytes()
    assert original.count(b"Run := TRUE;") >= 1
    source.write_bytes(original.replace(b"Run := TRUE;", b"Run := TRUE;\x81", 1))
    corrupted = source.read_bytes()

    with pytest.raises(DegradedContainerError) as excinfo:
        apply_generated_code(
            an_answer(a_run_edit()),
            store=store,
            project=PROJECT,
            projects_root=root,
            workspace=tmp_path / "workspace",
        )

    assert "structured" in str(excinfo.value)
    assert source.read_bytes() == corrupted, "the refused apply wrote bytes"


# --------------------------------------------------------------------------
# The route -- exit criteria 1, 2, 5 and 7
# --------------------------------------------------------------------------


class FakeProvider(LLMProvider):
    """An `LLMProvider` that answers from a script, as `P2-D`'s tests do."""

    def __init__(self, *replies: str | Exception) -> None:
        super().__init__(ModelProfile(model="fake", context_length=100_000))
        self.replies: list[str | Exception] = list(replies)

    async def complete(self, prompt: str, *, system: str | None = None) -> str:
        reply = self.replies.pop(0) if self.replies else VALID_ANSWER
        if isinstance(reply, Exception):
            raise reply
        return reply


@pytest.fixture
def apply_store(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[GraphStore]:
    """`test_diff_route.py`'s `diff_store`, over a writable project copy."""
    store, _root = _copied_project(tmp_path, monkeypatch, FB_PUMP_FIXTURE)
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
    try:
        yield store
    finally:
        store.close()


def use_provider(monkeypatch: pytest.MonkeyPatch, provider: LLMProvider) -> None:
    """Make the handler resolve to this provider instead of the environment."""
    monkeypatch.setattr(generate_route, "resolve_provider", lambda: provider)


def poll_until_terminal(client: TestClient, job_id: str) -> dict[str, Any]:
    """Poll the job row the way a caller does, bounded so a hang fails here."""
    row: dict[str, Any] = {}
    for _ in range(200):
        row = client.get(f"/jobs/{job_id}", headers=HEADERS).json()
        if row["state"] in {"succeeded", "failed", "cancelled"}:
            return row
        time.sleep(0.05)
    raise AssertionError(f"job {job_id} never reached a terminal state: {row}")


def a_generation(
    client: TestClient, *, answer: str = VALID_ANSWER, project: str | None = PROJECT
) -> str:
    """Run one generation to a terminal state and return its job id."""
    body: dict[str, Any] = {"prompt": "stop reporting success unconditionally"}
    if project is not None:
        body["project"] = project
    job_id = str(client.post("/generate", headers=HEADERS, json=body).json()["id"])
    poll_until_terminal(client, job_id)
    return job_id


def test_a_live_apply_writes_the_project_and_returns_what_it_wrote(
    apply_store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Exit criteria 1-4 at the surface: the flow `P3-C`'s button will drive.
    The confirmation list is taken from the diff response, which is exactly
    what `0038` decision 1 requires the caller to prove it fetched."""
    use_provider(monkeypatch, FakeProvider(VALID_ANSWER))
    source = Path(FB_PUMP)
    original = source.read_bytes()

    with TestClient(app) as client:
        job_id = a_generation(client)
        shown = client.get(f"/generate/{job_id}/diff", headers=HEADERS).json()
        files = [container["file"] for container in shown["containers"]]
        response = client.post(
            f"/generate/{job_id}/apply", headers=HEADERS, json={"files": files}
        )

    assert response.status_code == 200, response.text
    payload = response.json()

    with open(SCHEMAS_DIR / "AppliedCode.schema.json", encoding="utf-8") as fh:
        jsonschema.validate(instance=payload, schema=json.load(fh))

    assert payload == {"job_id": job_id, "project": PROJECT, "files": [FB_PUMP]}

    replaced = source.read_bytes()
    assert replaced != original
    assert RUN_BODY_AFTER.encode() in replaced
    assert RUN_BODY_BEFORE.encode() not in replaced
    assert unwrap(source).tracker.stage is DegradationStage.STRUCTURED

    backup = resolve_data_dir() / BACKUP_DIRNAME / job_id / workspace_name(FB_PUMP)
    assert backup.read_bytes() == original


def test_a_confirmation_list_that_does_not_match_is_refused_untouched(
    apply_store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Exit criterion 5: the caller names a different set of files than the
    answer now resolves to, and nothing in the project is written."""
    use_provider(monkeypatch, FakeProvider(VALID_ANSWER))
    source = Path(FB_PUMP)
    original = source.read_bytes()

    with TestClient(app) as client:
        job_id = a_generation(client)
        response = client.post(
            f"/generate/{job_id}/apply",
            headers=HEADERS,
            json={"files": [f"projects/{PROJECT}/FB_Other.TcPOU"]},
        )

    assert response.status_code == 404
    body = response.json()
    assert body["code"] == generate_route.ERR_APPLY_CONFIRMATION_MISMATCH
    assert FB_PUMP in body["message"], "the refusal must name the current list"
    assert source.read_bytes() == original
    assert not (resolve_data_dir() / BACKUP_DIRNAME / job_id).exists()


def test_a_file_edited_since_ingest_is_refused_with_nothing_written(
    apply_store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Exit criterion 7: `StaleLineMapError` fires inside the re-run pipeline,
    before the confirmation, the backup or any replace."""
    use_provider(monkeypatch, FakeProvider(VALID_ANSWER))
    source = Path(FB_PUMP)

    with TestClient(app) as client:
        job_id = a_generation(client)
        touched = source.read_bytes().replace(
            b"SUPER^.Init();", b"SUPER^.Init(); (* edited by hand *)"
        )
        assert touched != source.read_bytes()
        source.write_bytes(touched)
        response = client.post(
            f"/generate/{job_id}/apply", headers=HEADERS, json={"files": [FB_PUMP]}
        )

    assert response.status_code == 404
    assert response.json()["code"] == generate_route.ERR_APPLY_NOT_PRODUCIBLE
    assert source.read_bytes() == touched, "the engineer's edit must survive"
    assert not (resolve_data_dir() / BACKUP_DIRNAME / job_id).exists()


def test_a_locked_file_is_refused_and_nothing_changes(
    apply_store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The single most likely real failure (`0038` decision 3): TwinCAT holds
    the file open, `os.replace` refuses, and the caller is told which file and
    why in the IDE's own terms."""
    use_provider(monkeypatch, FakeProvider(VALID_ANSWER))
    source = Path(FB_PUMP)
    original = source.read_bytes()

    def deny(destination: Path, content: bytes) -> None:
        raise PermissionError(13, "held open by another process")

    monkeypatch.setattr(apply_module, "_replace_file", deny)

    with TestClient(app) as client:
        job_id = a_generation(client)
        response = client.post(
            f"/generate/{job_id}/apply", headers=HEADERS, json={"files": [FB_PUMP]}
        )

    assert response.status_code == 404
    body = response.json()
    assert body["code"] == generate_route.ERR_APPLY_WRITE_FAILED
    assert FB_PUMP in body["message"]
    assert "may be open in the IDE" in body["message"]
    assert source.read_bytes() == original


def test_a_generation_that_named_no_project_is_refused(
    apply_store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0035` decision 3 transfers: the project is read back from the stored
    request, and its absence is a refusal naming what is missing — never a
    search of every project."""
    use_provider(monkeypatch, FakeProvider(VALID_ANSWER))

    with TestClient(app) as client:
        job_id = a_generation(client, project=None)
        response = client.post(
            f"/generate/{job_id}/apply", headers=HEADERS, json={"files": [FB_PUMP]}
        )

    assert response.status_code == 404
    body = response.json()
    assert body["code"] == generate_route.ERR_APPLY_NO_PROJECT
    assert "named no project" in body["message"]


def test_an_unknown_job_is_a_404(apply_store: GraphStore) -> None:
    """The job-lookup refusals are `read_generated_code`'s own, reused with
    the same codes (`0038` decision 5)."""
    with TestClient(app) as client:
        response = client.post(
            "/generate/no-such-job/apply", headers=HEADERS, json={"files": [FB_PUMP]}
        )
    assert response.status_code == 404
    assert response.json()["code"] == generate_route.ERR_JOB_NOT_FOUND


def test_an_empty_confirmation_is_a_422(apply_store: GraphStore) -> None:
    """The declared `422` is deliverable (`0027` decision 6's property): the
    body is required and an empty file list fails validation at the boundary,
    before any lookup runs."""
    with TestClient(app) as client:
        response = client.post(
            "/generate/no-such-job/apply", headers=HEADERS, json={"files": []}
        )
    assert response.status_code == 422


# --------------------------------------------------------------------------
# Contract drift -- the pins that cannot live in test_envelope_freeze.py
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("model", "name"),
    [
        (ApplyRequest, "ApplyRequest"),
        (AppliedCode, "AppliedCode"),
    ],
)
def test_the_committed_schemas_still_match_the_models(
    model: Any, name: str
) -> None:
    """Generated from the models (`0031` decision 4), so the only way they go
    wrong is a later model edit nobody mirrors into `contracts/schemas/`.
    Title and description are excluded because they are this repo's prose."""
    on_disk = json.loads(
        (SCHEMAS_DIR / f"{name}.schema.json").read_text(encoding="utf-8")
    )
    for key, value in model.model_json_schema().items():
        if key in ("title", "description"):
            continue
        assert on_disk.get(key) == value, f"{name}.schema.json drifted at {key!r}"


def test_both_apply_models_forbid_unknown_fields() -> None:
    """`additionalProperties: false`, the house rule for every wire shape."""
    assert ApplyRequest.model_json_schema()["additionalProperties"] is False
    assert AppliedCode.model_json_schema()["additionalProperties"] is False


def test_the_openapi_document_declares_the_apply_surface() -> None:
    """The document is hand-maintained (`test_ui_skeleton.py:283`), so the
    addition is pinned here rather than derived from the app."""
    doc = json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))

    operation = doc["paths"]["/generate/{job_id}/apply"]["post"]
    body = operation["requestBody"]
    assert body["required"] is True
    assert body["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/ApplyRequest"
    }
    assert operation["responses"]["200"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/AppliedCode"
    }
    # No new status code and no third 400 (`0038` decision 5): a body-taking
    # POST declares 422, and every refusal is a 404 separated by its code.
    assert set(operation["responses"]) == {"200", "401", "404", "422", "500"}

    for name in ("ApplyRequest", "AppliedCode"):
        assert doc["components"]["schemas"][name] == {
            "$ref": f"./schemas/{name}.schema.json"
        }
