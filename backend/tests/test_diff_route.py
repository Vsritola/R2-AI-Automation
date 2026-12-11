"""The unified-diff producer and its endpoint (`P2-F`, decision `0035`).

Block `P2-F`. The producer's assertions are the ones
`test_apply_bridge.py:337-372` made with a local `difflib` while naming this
block as the producer's owner -- moved here and made assertions about
`backend/app/diff.py`'s own output, which is this block's exit criterion 3.

The schema and OpenAPI pins live here rather than in `test_envelope_freeze.py`
for the reason `test_generate_route.py:10-15` records: that file's pair list is
a hardcoded tuple and editing a frozen test to accommodate new code is a hard
failure. The protection exists; it is just in this file.
"""

from __future__ import annotations

import json
import re
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import jsonschema
import pytest
from fastapi.testclient import TestClient

from backend.app.apply import PreparedContainer, apply_generated_code
from backend.app.diff import (
    ContainerDiff,
    GeneratedDiff,
    decode_for_display,
    diff_apply_result,
    diff_container,
)
from backend.app.graph.store import GraphStore
from backend.app.llm.provider import LLMProvider, ModelProfile
from backend.app.llm.structured import CodeEdit, GeneratedCode
from backend.app.main import app
from backend.app.parsers.line_map import BlockKind
from backend.app.parsers.serializer_twincat import RewrapResult
from backend.app.parsers.st_parser import StructuredTextParser
from backend.app.routes import generate as generate_route

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
OPENAPI_PATH = REPO_ROOT / "contracts" / "openapi.json"

FB_PUMP = "testdata/st/FB_Pump.TcPOU"
HEADERS = {"Authorization": "Bearer test-token"}

#: What `_derive_project` stamps on nodes parsed from `testdata/st/**`, and so
#: the only string `apply.py`'s container enumeration will match.
PROJECT = "st"

#: Every GUID TwinCAT stamps into a container is an `Id="{...}"` value.
GUID_RE = re.compile(r'Id="\{[0-9a-fA-F-]+\}"')

RUN_MEMBER = "FB_Pump.Run"
RUN_BODY_BEFORE = "Run := TRUE;"
RUN_BODY_AFTER = "Run := FALSE;"

#: An answer the `P2-C` validator accepts whose one edit resolves against the
#: committed fixture, so the route tests drive the real bridge.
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

#: Resolves to no container in the indexed project, so the bridge refuses the
#: whole answer (`0033` decision 4) and the route turns that into a refusal.
UNRESOLVABLE_ANSWER = json.dumps(
    {
        "schema_version": 1,
        "summary": "Edit a member that does not exist.",
        "edits": [
            {
                "member_path": "FB_NoSuchBlock.Missing",
                "block_kind": "implementation",
                "code": "bDone := TRUE;\n",
                "rationale": "Nothing in the project carries this member path.",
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


def a_prepared_container(original: bytes, produced: bytes) -> PreparedContainer:
    """A `PreparedContainer` over two byte strings, for the producer alone.

    Hand-built rather than driven through the bridge: these cases are about
    what `diff.py` does with bytes, and a real container cannot be made to
    hold invalid UTF-8 without editing a committed fixture.
    """
    return PreparedContainer(
        file="testdata/st/Synthetic.TcPOU",
        source=Path("testdata/st/Synthetic.TcPOU"),
        original=original,
        result=RewrapResult(
            content=produced,
            content_hash="not-asserted",
            original_hash="not-asserted",
            substitutions=(),
        ),
        written_to=Path("workspace/Synthetic.TcPOU"),
    )


@pytest.fixture
def repo_store(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[GraphStore]:
    """A store holding real parser output for the committed fixture.

    The chdir is load-bearing: stored paths are relative to the process
    working directory, which is what `resolve_readable_source` joins them to.
    """
    monkeypatch.chdir(REPO_ROOT)
    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    store.index_file(StructuredTextParser().parse(Path(FB_PUMP)), project=PROJECT)
    try:
        yield store
    finally:
        store.close()


@pytest.fixture
def projects_root() -> Path:
    """The root the committed fixture sits under."""
    return (REPO_ROOT / "testdata").resolve()


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    """A workspace outside the projects root, as `0033` decision 2 requires."""
    return tmp_path / "workspace"


# --------------------------------------------------------------------------
# The producer alone -- exit criterion 3
# --------------------------------------------------------------------------


def test_identical_bytes_produce_an_empty_diff() -> None:
    """No change is not a one-line diff; it is no diff at all."""
    same = b"<POU>\n  <Implementation>Run := TRUE;</Implementation>\n</POU>\n"
    result = diff_container(a_prepared_container(same, same))

    assert result.diff == ""
    assert result.lines_added == 0
    assert result.lines_removed == 0
    assert result.text_is_lossy is False


def test_the_producer_emits_one_hunk_over_the_committed_fixture(
    repo_store: GraphStore, projects_root: Path, workspace: Path
) -> None:
    """Exit criterion 3, and `V1_SLICE_MASTER_PLAN.md:1073`'s acceptance shape.

    The assertions are `test_apply_bridge.py:337-372`'s, made about this
    module's output rather than about a `difflib` call inside a test. No GUID
    appears in an added or a removed line: every one of them is carried
    through untouched, which is the claim `0035` decision 1 chose this view
    to make visible.
    """
    result = apply_generated_code(
        an_answer(a_run_edit()),
        store=repo_store,
        project=PROJECT,
        projects_root=projects_root,
        workspace=workspace,
    )

    (container,) = result.containers
    produced = diff_container(container)

    body = produced.diff.splitlines()[2:]
    hunks = [line for line in body if line.startswith("@@")]
    removed = [line for line in body if line.startswith("-")]
    added = [line for line in body if line.startswith("+")]

    assert len(hunks) == 1, produced.diff
    assert len(removed) == 1 and RUN_BODY_BEFORE in removed[0]
    assert len(added) == 1 and RUN_BODY_AFTER in added[0]
    assert produced.lines_removed == 1 and produced.lines_added == 1

    assert not GUID_RE.search("".join(removed + added))
    assert GUID_RE.search(produced.diff), "the fixture carries no GUIDs in context"


def test_the_diff_names_the_container_on_both_sides(
    repo_store: GraphStore, projects_root: Path, workspace: Path
) -> None:
    """The `a/` and `b/` labels a version-control tool prints (`0035`)."""
    result = apply_generated_code(
        an_answer(a_run_edit()),
        store=repo_store,
        project=PROJECT,
        projects_root=projects_root,
        workspace=workspace,
    )
    (container,) = result.containers
    produced = diff_container(container)

    assert produced.file == FB_PUMP
    assert produced.diff.startswith(f"--- a/{FB_PUMP}\n+++ b/{FB_PUMP}\n")


def test_context_lines_surround_the_change(
    repo_store: GraphStore, projects_root: Path, workspace: Path
) -> None:
    """`n=0` was the assertion shape; a payload for review wants context, and
    the one-hunk assertion above holds at the chosen `n` regardless."""
    result = apply_generated_code(
        an_answer(a_run_edit()),
        store=repo_store,
        project=PROJECT,
        projects_root=projects_root,
        workspace=workspace,
    )
    (container,) = result.containers

    with_context = diff_container(container)
    without = diff_container(container, context_lines=0)

    assert len(with_context.diff.splitlines()) > len(without.diff.splitlines())
    assert with_context.lines_added == without.lines_added == 1
    assert with_context.lines_removed == without.lines_removed == 1


# --------------------------------------------------------------------------
# The decode -- `0035` decision 4
# --------------------------------------------------------------------------


def test_a_clean_container_decodes_exactly() -> None:
    text, lossy = decode_for_display("Motorstärke := 5;\n".encode())
    assert text == "Motorstärke := 5;\n"
    assert lossy is False


def test_an_undecodable_container_is_shown_rather_than_refused() -> None:
    """A `cp1252` byte the ladder in `unwrap` would have accepted, which this
    module cannot identify because `UnwrapResult` records no codec."""
    text, lossy = decode_for_display(b"Motorst\xe4rke := 5;\n")
    assert lossy is True
    assert "�" in text


def test_a_lossy_decode_cannot_manufacture_a_difference() -> None:
    """The property that makes `0035` decision 4 safe: the same decode is
    applied to both sides, so bytes proven identical stay identical in the
    view. A lossy decode degrades legibility and never the proof."""
    raw = b"<POU>Motorst\xe4rke</POU>\n"
    result = diff_container(a_prepared_container(raw, raw))

    assert result.diff == ""
    assert result.text_is_lossy is True


def test_a_change_inside_an_undecodable_container_still_shows() -> None:
    before = b"<POU>Motorst\xe4rke := 5;</POU>\n"
    after = b"<POU>Motorst\xe4rke := 6;</POU>\n"
    result = diff_container(a_prepared_container(before, after))

    assert result.lines_added == 1
    assert result.lines_removed == 1
    assert result.text_is_lossy is True


# --------------------------------------------------------------------------
# The payload -- `0035` decision 6
# --------------------------------------------------------------------------


def test_the_payload_carries_every_container_the_answer_touched(
    repo_store: GraphStore, projects_root: Path, workspace: Path
) -> None:
    result = apply_generated_code(
        an_answer(a_run_edit()),
        store=repo_store,
        project=PROJECT,
        projects_root=projects_root,
        workspace=workspace,
    )
    payload = diff_apply_result(result, job_id="a-job", project=PROJECT)

    assert payload.job_id == "a-job"
    assert payload.project == PROJECT
    assert [item.file for item in payload.containers] == [FB_PUMP]


def test_the_diff_schemas_still_match_the_models_they_were_generated_from() -> None:
    """`0031` decision 4: generated from the models, never hand-written, so the
    only way they go wrong is a later model edit nobody mirrors into
    `contracts/schemas/`. Title and description are this repo's prose."""
    on_disk = json.loads(
        (SCHEMAS_DIR / "GeneratedDiff.schema.json").read_text(encoding="utf-8")
    )
    for key, value in GeneratedDiff.model_json_schema().items():
        if key in ("title", "description"):
            continue
        assert (
            on_disk.get(key) == value
        ), f"GeneratedDiff.schema.json drifted at {key!r}"


def test_both_diff_models_forbid_unknown_fields() -> None:
    """`additionalProperties: false`, the house rule for every response shape."""
    assert GeneratedDiff.model_json_schema()["additionalProperties"] is False
    assert ContainerDiff.model_json_schema()["additionalProperties"] is False


# --------------------------------------------------------------------------
# The route -- exit criteria 1, 2 and 4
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
def diff_store(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[GraphStore]:
    """`generate_store`'s shape, indexed under the project the parser stamps.

    Indexing under any other name leaves `apply.py`'s container enumeration
    matching nothing, and the block's own tests would pass vacuously --
    the trap `test_apply_bridge.py:10-16` records.
    """
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv("AUTOMATIONAI_PROJECTS_DIR", "testdata")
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

    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    store.index_file(StructuredTextParser().parse(Path(FB_PUMP)), project=PROJECT)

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


def test_a_live_call_returns_a_schema_valid_diff(
    diff_store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Exit criteria 1 and 2, and `V1_SLICE_MASTER_PLAN.md:1049`'s own words:
    "Diff payload returned and schema-valid." Validated against the file on
    disk, not against the model it was generated from."""
    use_provider(monkeypatch, FakeProvider(VALID_ANSWER))

    with TestClient(app) as client:
        job_id = a_generation(client)
        response = client.get(f"/generate/{job_id}/diff", headers=HEADERS)

    assert response.status_code == 200, response.text
    payload = response.json()

    with open(SCHEMAS_DIR / "GeneratedDiff.schema.json", encoding="utf-8") as fh:
        jsonschema.validate(instance=payload, schema=json.load(fh))

    assert payload["job_id"] == job_id
    assert payload["project"] == PROJECT
    (container,) = payload["containers"]
    assert container["file"] == FB_PUMP
    assert container["lines_added"] == 1
    assert container["lines_removed"] == 1
    assert container["text_is_lossy"] is False
    assert RUN_BODY_AFTER in container["diff"]


def test_producing_a_diff_writes_the_proven_container(
    diff_store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0035` decision 2, pinned rather than left as prose: a read request has
    a side effect, into the tool's own workspace and never the engineer's
    project. The file is there because the round-trip proof ran against it."""
    from backend.app.apply import APPLY_DIRNAME, workspace_name
    from backend.app.jobs import resolve_data_dir

    produced = resolve_data_dir() / APPLY_DIRNAME / workspace_name(FB_PUMP)
    produced.unlink(missing_ok=True)

    use_provider(monkeypatch, FakeProvider(VALID_ANSWER))
    with TestClient(app) as client:
        job_id = a_generation(client)
        assert not produced.exists(), "the generation itself must write no container"
        assert (
            client.get(f"/generate/{job_id}/diff", headers=HEADERS).status_code == 200
        )

    assert produced.is_file()
    assert (REPO_ROOT / FB_PUMP).read_bytes() != produced.read_bytes()


def test_an_unknown_job_is_a_404(diff_store: GraphStore) -> None:
    with TestClient(app) as client:
        response = client.get("/generate/no-such-job/diff", headers=HEADERS)
    assert response.status_code == 404
    assert response.json()["code"] == generate_route.ERR_JOB_NOT_FOUND


def test_a_job_with_no_answer_yet_is_a_404(
    diff_store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A failed generation has no `result_ref`, so there is nothing to diff."""
    use_provider(monkeypatch, FakeProvider(RuntimeError("the endpoint is down")))

    with TestClient(app) as client:
        job_id = a_generation(client)
        response = client.get(f"/generate/{job_id}/diff", headers=HEADERS)

    assert response.status_code == 404
    assert response.json()["code"] == generate_route.ERR_RESULT_NOT_READY


def test_a_vanished_answer_is_a_404(
    diff_store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The row advertises an answer the data directory no longer holds."""
    use_provider(monkeypatch, FakeProvider(VALID_ANSWER))

    with TestClient(app) as client:
        job_id = a_generation(client)
        generate_route.result_path(job_id).unlink()
        response = client.get(f"/generate/{job_id}/diff", headers=HEADERS)

    assert response.status_code == 404
    assert response.json()["code"] == generate_route.ERR_RESULT_MISSING


def test_a_generation_that_named_no_project_is_refused(
    diff_store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0035` decision 3's refusal. `GenerateRequest.project` is optional and
    `GraphQuery.projects = ()` means *every* project, so the alternative to
    refusing is resolving an edit against files the answer was never generated
    against. The message names what is missing."""
    use_provider(monkeypatch, FakeProvider(VALID_ANSWER))

    with TestClient(app) as client:
        job_id = a_generation(client, project=None)
        response = client.get(f"/generate/{job_id}/diff", headers=HEADERS)

    assert response.status_code == 404
    body = response.json()
    assert body["code"] == generate_route.ERR_DIFF_NO_PROJECT
    assert "named no project" in body["message"]


def test_edits_that_resolve_to_no_container_are_refused(
    diff_store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0035` decision 7: the refusal is `apply.py`'s own, passed through, so
    it speaks in the member path and block kind the answer used -- the only
    vocabulary the caller has seen."""
    use_provider(monkeypatch, FakeProvider(UNRESOLVABLE_ANSWER))

    with TestClient(app) as client:
        job_id = a_generation(client)
        response = client.get(f"/generate/{job_id}/diff", headers=HEADERS)

    assert response.status_code == 404
    body = response.json()
    assert body["code"] == generate_route.ERR_DIFF_NOT_PRODUCIBLE
    assert "FB_NoSuchBlock.Missing" in body["message"]


def test_the_diff_endpoint_needs_the_session_token(diff_store: GraphStore) -> None:
    """The declared `401`, delivered rather than merely declared."""
    with TestClient(app) as client:
        assert client.get("/generate/any-job/diff").status_code == 401


def test_the_openapi_document_declares_the_diff_surface() -> None:
    """The document is hand-maintained (`test_ui_skeleton.py:283-288`), so the
    addition is pinned here rather than derived from the app --
    `test_generate_route.py:676-693` is the precedent this copies.

    The declared set carries no `400` and no `422`: a read endpoint has
    neither available (`0032` decision 1, `0035` decision 5), which is why
    every refusal above is a `404` with its own code.
    """
    doc = json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))
    operation = doc["paths"]["/generate/{job_id}/diff"]["get"]

    assert operation["responses"]["200"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/GeneratedDiff"
    }
    assert set(operation["responses"]) == {"200", "401", "404", "500"}
    assert doc["components"]["schemas"]["GeneratedDiff"] == {
        "$ref": "./schemas/GeneratedDiff.schema.json"
    }


# --------------------------------------------------------------------------
# P8-D -- the same properties, on a real container instead of a byte literal
# --------------------------------------------------------------------------

#: The `cp1252` container committed by `P8-D`. Until it existed, every
#: assertion above about `text_is_lossy` fed `decode_for_display` a byte
#: string built inside this module -- see `a_prepared_container`'s own
#: docstring, which gives that as the reason it is hand-built. The properties
#: those tests pin are the important ones; what they could not show is that
#: they hold for bytes that came off a disk.
LOSSY_CONTAINER = "testdata/lossy/FB_Foerderband.TcPOU"


def test_a_real_lossy_container_cannot_manufacture_a_difference() -> None:
    """`test_a_lossy_decode_cannot_manufacture_a_difference`, on real bytes.

    This is the property that makes `0035` decision 4 safe to ship: the same
    decode is applied to both sides, so bytes proven identical stay identical
    in the view. A lossy decode degrades legibility and never the proof.
    """
    raw = (REPO_ROOT / LOSSY_CONTAINER).read_bytes()

    with pytest.raises(UnicodeDecodeError):
        raw.decode("utf-8")

    result = diff_container(a_prepared_container(raw, raw))

    assert result.diff == ""
    assert result.lines_added == 0
    assert result.lines_removed == 0
    assert result.text_is_lossy is True


def test_a_change_inside_a_real_lossy_container_still_shows() -> None:
    """The mirror: degrading the view must not hide a real edit.

    The edited region is plain ASCII and the undecodable byte sits on another
    line, which is the ordinary case -- an engineer changes a setpoint in a
    file whose comments happen to be in German.
    """
    before = (REPO_ROOT / LOSSY_CONTAINER).read_bytes()

    assert before.count(b":= 100;") == 1, "the fixture's setpoint moved"
    after = before.replace(b":= 100;", b":= 90;")
    assert after != before

    result = diff_container(a_prepared_container(before, after))

    assert result.lines_added == 1
    assert result.lines_removed == 1
    assert result.text_is_lossy is True
