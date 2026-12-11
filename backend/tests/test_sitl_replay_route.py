"""`P16-H` (`0149`, `0150`): the two replay routes, end to end.

Two sections, one per exit criterion, and the `-k` selector the brief names is
the first word of each section's test names:

1. **`writes_nothing`** (`E8`) -- the property the whole design rests on. After
   a completed import the stored test-case file is **byte-identical** to what
   it held before, **including when it held an APPROVED set**;
   `case_store.write_reviewed` still has exactly one caller and `write_draft`
   gains none; and the built cases are readable only from
   `GET /sitl/replay/{job_id}/result`.
2. **`ordinary_cases`** (`E9`) -- what the import produces is an ordinary
   `SitlTestCase`: it validates against the **frozen**
   `SitlTestCase.schema.json` unchanged, carries `req_ids []` and a `source`
   naming the import job, and a set built from it is accepted by
   `POST /sitl/cases` with no schema movement anywhere.

The route's own refusals are pinned below the two sections: the guard's two
`400`s, and the result address's three `404`s, which are the import's OWN codes
and not the run's (`0150` decision 4).
"""

from __future__ import annotations

import ast
import json
import shutil
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import jsonschema
import pytest
from fastapi.testclient import TestClient
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

from backend.app.executor import JobClass
from backend.app.graph.store import GraphStore
from backend.app.llm.provider import (
    LLMProvider,
    ModelProfile,
    ProviderError,
    ProviderNotConfiguredError,
)
from backend.app.llm.structured import STRUCTURED_MAX_ATTEMPTS
from backend.app.main import app, job_executor
from backend.app.parsers.st_parser import StructuredTextParser
from backend.app.requirements.models import ApprovalState
from backend.app.routes import generate as generate_route
from backend.app.routes import sitl as sitl_route
from backend.app.sitl import case_store, replay_store
from backend.app.sitl.cases import (
    ST_RESERVED_WORDS,
    SitlCaseSet,
    SitlSetupWrite,
    SitlTestCase,
)
from backend.app.sitl.replay import (
    ERR_REPLAY_NO_ROOT_REGISTERED,
    ERR_REPLAY_PATH_NOT_ALLOWED,
    REPLAY_SOURCE_PREFIX,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
BACKEND_APP = REPO_ROOT / "backend" / "app"
CORPUS = REPO_ROOT / "testdata" / "st" / "FB_Pump.TcPOU"
INDEXED_REL = "projects/P/FB_Pump.TcPOU"
PROJECT = "P"

REPLAY_PATH = "/sitl/replay"
CASES_PATH = "/sitl/cases"
REPLAY_CONFIG_PATH = "/config/replay"
HEADERS = {"Authorization": "Bearer test-token"}


def _registry() -> Registry:
    """Every contract schema, so a `$ref` to a sibling FILE resolves."""
    resources = [
        (
            f"./{path.name}",
            Resource.from_contents(
                json.loads(path.read_text(encoding="utf-8")),
                default_specification=DRAFT7,
            ),
        )
        for path in sorted(SCHEMAS_DIR.glob("*.schema.json"))
    ]
    return Registry().with_resources(resources)


class CountingProvider(LLMProvider):
    def __init__(self, replies: list[str] | None = None) -> None:
        super().__init__(ModelProfile(model="fake-model", context_length=8192))
        self._replies = list(replies or [])
        self.calls = 0
        self.prompts: list[str] = []

    async def complete(self, prompt: str, *, system: str | None = None) -> str:
        self.calls += 1
        self.prompts.append(prompt)
        if not self._replies:
            raise AssertionError("more replies were asked for than were scripted")
        return self._replies.pop(0)


@pytest.fixture
def replay_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[GraphStore]:
    """`test_sitl_replay.py`'s fixture; the graph store is patched BY NAME."""
    monkeypatch.chdir(tmp_path)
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

    copy = tmp_path / INDEXED_REL
    copy.parent.mkdir(parents=True)
    shutil.copyfile(CORPUS, copy)

    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    store.index_file(StructuredTextParser().parse(Path(INDEXED_REL)), project=PROJECT)
    monkeypatch.setattr(sitl_route, "get_graph_store", lambda: store)

    case_store.cases_path().unlink(missing_ok=True)
    replay_store.write_replay_config(replay_store.ReplayConfigFile())
    try:
        yield store
    finally:
        store.close()
        case_store.cases_path().unlink(missing_ok=True)
        replay_store.write_replay_config(replay_store.ReplayConfigFile())


@pytest.fixture
def client(replay_env: GraphStore) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        test_client.headers.update(HEADERS)
        yield test_client


def poll_until_terminal(client: TestClient, job_id: str) -> dict[str, Any]:
    row: dict[str, Any] = {}
    for _ in range(400):
        row = client.get(f"/jobs/{job_id}").json()
        if row["state"] in {"succeeded", "failed", "cancelled"}:
            return row
        time.sleep(0.05)
    raise AssertionError(f"job {job_id} never reached a terminal state: {row}")


def a_log(tmp_path: Path) -> Path:
    """A log whose columns ARE symbol paths, so no model is involved."""
    root = tmp_path / "logs"
    root.mkdir(parents=True, exist_ok=True)
    path = root / "fault.csv"
    path.write_text(
        "time_ms,bRunning,bStart\n0,0,0\n10,1,1\n20,1,0\n30,0,0\n",
        encoding="utf-8",
    )
    replay_store.write_replay_config(
        replay_store.ReplayConfigFile(roots=(str(root),))
    )
    return path


def an_approved_set() -> SitlCaseSet:
    """An approved set stored the only way the product allows: through review."""
    return SitlCaseSet(
        approval=ApprovalState.APPROVED,
        source="sitl-cases-generate:job-1234abcd",
        cases=(
            SitlTestCase(
                id="CASE-001",
                req_ids=("REQ-001",),
                setup=(SitlSetupWrite(var="bRunning", value=False),),
                stimulus=(),
                expectations=(),
            ),
        ),
    )


def run_import(client: TestClient, log: Path, **body: Any) -> dict[str, Any]:
    submitted = client.post(
        REPLAY_PATH, json={"log_path": str(log), "project": PROJECT, **body}
    )
    assert submitted.status_code == 202, submitted.text
    job_id = submitted.json()["id"]
    row = poll_until_terminal(client, job_id)
    assert row["state"] == "succeeded", row
    return {"job_id": job_id, "row": row}


# --------------------------------------------------------------------------
# 1. E8 -- the import writes NOTHING that is a test-case set
# --------------------------------------------------------------------------


def test_writes_nothing_leaves_the_cases_file_byte_identical(
    client: TestClient, tmp_path: Path
) -> None:
    """`E8`. **Byte-identical**, not merely still-a-draft or still-parseable.

    Bytes rather than a parsed comparison deliberately: a re-serialisation
    that preserved meaning and changed the file would still mean the import
    had written to the store, and that is the thing this must catch.
    """
    log = a_log(tmp_path)
    case_store.write_draft(
        SitlCaseSet(source="sitl-cases-generate:job-1234abcd", cases=())
    )
    before = case_store.cases_path().read_bytes()

    run_import(client, log)

    assert case_store.cases_path().read_bytes() == before


def test_writes_nothing_over_an_APPROVED_set(client: TestClient, tmp_path: Path) -> None:
    """`E8`, and the case that would actually hurt.

    `write_draft` replaces whatever is there **including an approved set** and
    the replacement is a draft -- which is right for the DRAFTER, whose whole
    job is to produce a new set for review. An import must not have that
    power: an engineer's approval is what stands between a model and a
    controller write, and an import silently returning it to draft would
    destroy the one thing the interlock is downstream of.
    """
    log = a_log(tmp_path)
    case_store.write_reviewed(an_approved_set())
    before = case_store.cases_path().read_bytes()

    run_import(client, log)

    assert case_store.cases_path().read_bytes() == before
    assert case_store.read_document().approval is ApprovalState.APPROVED


def test_writes_nothing_when_no_set_is_stored_at_all(
    client: TestClient, tmp_path: Path
) -> None:
    """`E8`. An import must not CREATE the file either.

    The byte-comparison above cannot see this case -- there are no bytes to
    compare -- so absence is asserted separately. Without it an importer that
    wrote a fresh draft onto an empty store would pass every other pin here.
    """
    log = a_log(tmp_path)
    case_store.cases_path().unlink(missing_ok=True)

    run_import(client, log)

    assert not case_store.cases_path().exists()


def test_writes_nothing_and_the_case_store_gains_no_caller(
    client: TestClient, tmp_path: Path
) -> None:
    """`E8`, `F3`. **We did not touch it** and **it still holds** differ.

    An AST census rather than a text search: a call is counted by node, so a
    same-line call, an aliased import and a call inside a comment-free string
    are all classified correctly. `write_reviewed` keeps its ONE caller,
    `POST /sitl/cases`; `write_draft` keeps the drafting task's.
    """
    calls: dict[str, list[str]] = {"write_reviewed": [], "write_draft": []}
    direct_imports: list[str] = []
    for module in sorted(BACKEND_APP.rglob("*.py")):
        where = str(module.relative_to(REPO_ROOT)).replace("\\", "/")
        tree = ast.parse(module.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            # A QUALIFIED call: `case_store.write_reviewed(...)`. Matching on
            # the bare attribute name is wrong and was measured to be wrong --
            # `backend/app/requirements/review.py` exports a `write_reviewed`
            # of its own and `routes/requirements.py` calls it, so a name-only
            # census reports two callers for a function that has one.
            if isinstance(node, ast.Call):
                func = node.func
                if (
                    isinstance(func, ast.Attribute)
                    and isinstance(func.value, ast.Name)
                    and func.value.id == "case_store"
                    and func.attr in calls
                ):
                    calls[func.attr].append(where)
            # The alias hole a qualified census cannot see: a module that did
            # `from backend.app.sitl.case_store import write_draft` would call
            # it under a bare name and be invisible above. Nothing does, and
            # this is what keeps the census above meaningful.
            if isinstance(node, ast.ImportFrom) and node.module and (
                node.module.endswith("sitl.case_store")
            ):
                for alias in node.names:
                    if alias.name in calls:
                        direct_imports.append(f"{where}:{alias.name}")

    assert sorted(calls["write_reviewed"]) == ["backend/app/routes/sitl.py"], (
        "write_reviewed must keep EXACTLY ONE caller"
    )
    assert sorted(calls["write_draft"]) == ["backend/app/routes/sitl.py"], (
        "write_draft must gain no caller"
    )
    assert direct_imports == [], (
        "a direct import would let a module call these under a bare name, "
        f"which the qualified census above cannot see: {direct_imports}"
    )

    # By AST, never by substring. `replay.py`'s own docstring says in prose
    # that it never calls `case_store`, so a substring search finds the token
    # in the sentence promising it is absent and fails -- the file's own prose
    # matching its own check. Imports are nodes; prose is not.
    imported: list[str] = []
    replay_tree = ast.parse(
        (BACKEND_APP / "sitl" / "replay.py").read_text(encoding="utf-8")
    )
    for node in ast.walk(replay_tree):
        if isinstance(node, ast.Import):
            imported += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            imported += [f"{node.module}.{alias.name}" for alias in node.names]

    assert not [name for name in imported if "case_store" in name], (
        f"the importer must not even import the case store: {imported}"
    )


def test_writes_nothing_but_the_cases_are_readable_from_the_result_address(
    client: TestClient, tmp_path: Path
) -> None:
    """`E8`. Writing nothing is only acceptable because the cases are somewhere.

    The other half of the property: an import that wrote nothing AND produced
    nothing readable would satisfy every assertion above and be useless.
    """
    log = a_log(tmp_path)
    imported = run_import(client, log)

    result = client.get(f"{REPLAY_PATH}/{imported['job_id']}/result")
    assert result.status_code == 200, result.text
    body = result.json()
    assert len(body["cases"]) == 1
    assert body["source"] == REPLAY_SOURCE_PREFIX + imported["job_id"]
    assert imported["row"]["result_ref"] == replay_store.result_ref(
        imported["job_id"]
    )


def test_writes_nothing_and_the_result_is_named_by_ITS_OWN_job_id(
    client: TestClient, tmp_path: Path
) -> None:
    """`E8`, and why this is a producer rather than a fixed key (`0150` D1).

    Two imports, two results, and the FIRST job's address still answers with
    the first job's cases. Under a self-overwriting file it would answer with
    the second's -- the *"row that lies"* `0032` decision 1 exists to prevent,
    and the shape declined for the fourth time at `0150`'s gate.
    """
    first = run_import(client, a_log(tmp_path))
    (tmp_path / "logs" / "fault.csv").write_text(
        "time_ms,bRunning\n0,1\n10,0\n", encoding="utf-8"
    )
    second = run_import(client, tmp_path / "logs" / "fault.csv")
    assert first["job_id"] != second["job_id"]

    one = client.get(f"{REPLAY_PATH}/{first['job_id']}/result").json()
    two = client.get(f"{REPLAY_PATH}/{second['job_id']}/result").json()

    assert one["source"].endswith(first["job_id"])
    assert two["source"].endswith(second["job_id"])
    assert {item["column"] for item in one["mapping"]} == {"bRunning", "bStart"}
    assert {item["column"] for item in two["mapping"]} == {"bRunning"}


# --------------------------------------------------------------------------
# 2. E9 -- what comes out is an ORDINARY SitlTestCase
# --------------------------------------------------------------------------


def test_ordinary_cases_validate_against_the_FROZEN_schema(
    client: TestClient, tmp_path: Path
) -> None:
    """`E9`. Against `contracts/schemas/SitlTestCase.schema.json` **unchanged**.

    That file is `forbidden` to this block and is neither tightened nor
    loosened (`0149` decision 5). Validating the served case against the file
    on disk is what makes *"no new schema"* -- the blueprint clause every
    decision in `0149` was checked against -- a test rather than a claim.
    """
    imported = run_import(client, a_log(tmp_path))
    body = client.get(f"{REPLAY_PATH}/{imported['job_id']}/result").json()

    schema = json.loads(
        (SCHEMAS_DIR / "SitlTestCase.schema.json").read_text(encoding="utf-8")
    )
    validator = jsonschema.Draft7Validator(schema, registry=_registry())
    for case in body["cases"]:
        validator.validate(case)


def test_ordinary_cases_carry_an_empty_req_ids_and_that_is_LEGAL(
    client: TestClient, tmp_path: Path
) -> None:
    """`E9`, `0149` decision 5.

    A replay reproduces a fault that happened; it is not derived from a
    requirement, and requiring an approved requirement id would make the
    importer unusable in exactly the case it exists for. Legal at the wire
    because the frozen schema declares **no `minItems`** on `req_ids` -- which
    is asserted here against the FILE, so a later tightening of it breaks this
    test instead of silently invalidating every replay ever imported.
    """
    schema = json.loads(
        (SCHEMAS_DIR / "SitlTestCase.schema.json").read_text(encoding="utf-8")
    )
    assert "minItems" not in schema["properties"]["req_ids"]

    imported = run_import(client, a_log(tmp_path))
    body = client.get(f"{REPLAY_PATH}/{imported['job_id']}/result").json()

    assert [case["req_ids"] for case in body["cases"]] == [[]]


def test_ordinary_cases_are_accepted_by_POST_sitl_cases_unchanged(
    client: TestClient, tmp_path: Path
) -> None:
    """`E9`, and the whole promotion path in one test.

    The engineer reviews the imported cases and stores them through the route
    that already exists -- **which keeps `POST /sitl/cases` the single place in
    the product that can store an approved set**. Nothing about that route
    moved for this block, so the cases are posted exactly as they were served.
    """
    imported = run_import(client, a_log(tmp_path))
    body = client.get(f"{REPLAY_PATH}/{imported['job_id']}/result").json()

    posted = client.post(
        CASES_PATH,
        json={
            "approval": "approved",
            "source": body["source"],
            "cases": body["cases"],
        },
    )
    assert posted.status_code == 200, posted.text

    stored = case_store.read_document()
    assert stored.approval is ApprovalState.APPROVED
    assert stored.source == body["source"]
    assert [case.id for case in stored.cases] == ["CASE-001"]
    assert stored.cases[0].req_ids == ()


def test_ordinary_cases_stamp_a_source_a_reader_can_go_and_look_at(
    client: TestClient, tmp_path: Path
) -> None:
    """`E9`, `0094` decision 5. Stamped by the tool and never by the model.

    `GET /jobs/{job_id}` must resolve the id the `source` names, otherwise the
    provenance is a string that looks like a locator and is not one.
    """
    imported = run_import(client, a_log(tmp_path))
    body = client.get(f"{REPLAY_PATH}/{imported['job_id']}/result").json()

    assert body["source"].startswith(REPLAY_SOURCE_PREFIX)
    job_id = body["source"][len(REPLAY_SOURCE_PREFIX) :]
    resolved = client.get(f"/jobs/{job_id}")
    assert resolved.status_code == 200
    assert resolved.json()["type"] == sitl_route.SITL_REPLAY_TASK_NAME


# --------------------------------------------------------------------------
# The route's own refusals
# --------------------------------------------------------------------------


def test_the_guard_refuses_at_the_route_before_a_job_row_exists(
    client: TestClient, tmp_path: Path
) -> None:
    """`0149` decision 1, `0101` decision 5's rule: refuse before anything is spent.

    A `400` and **no row**, so a refused import does not leave a failed job
    for the engineer to wonder about.
    """
    log = a_log(tmp_path)
    replay_store.write_replay_config(replay_store.ReplayConfigFile())

    refused = client.post(REPLAY_PATH, json={"log_path": str(log)})

    assert refused.status_code == 400
    assert refused.json()["code"] == ERR_REPLAY_NO_ROOT_REGISTERED
    # No row: the body carries an error envelope and not a Job, so there is no
    # id to poll. This product declares no jobs LISTING (only /jobs/{job_id}),
    # so the absence is asserted on the response shape rather than on a count.
    assert "id" not in refused.json()


def test_the_guard_refuses_a_path_outside_a_registered_folder_at_the_route(
    client: TestClient, tmp_path: Path
) -> None:
    """`0149` decision 1. Registered is not the same as anywhere."""
    a_log(tmp_path)
    outside = tmp_path / "elsewhere.csv"
    outside.write_text("time_ms,bRunning\n0,1\n", encoding="utf-8")

    refused = client.post(REPLAY_PATH, json={"log_path": str(outside)})

    assert refused.status_code == 400
    assert refused.json()["code"] == ERR_REPLAY_PATH_NOT_ALLOWED


def test_the_result_address_draws_its_OWN_three_codes(
    client: TestClient, tmp_path: Path
) -> None:
    """`0150` decision 4. An import is not a run, so the run's codes are not reused.

    All three are `404` and are told apart by CODE, not by status (`0032`
    decision 1): a job of the wrong kind, an import that has not got there,
    and a stored result that is there and broken.
    """
    unknown = client.get(f"{REPLAY_PATH}/job-deadbeef/result")
    assert unknown.status_code == 404
    assert unknown.json()["code"] == sitl_route.ERR_REPLAY_JOB_NOT_FOUND

    imported = run_import(client, a_log(tmp_path))
    job_id = imported["job_id"]

    replay_store.replay_path(job_id).write_text("{ not json", encoding="utf-8")
    torn = client.get(f"{REPLAY_PATH}/{job_id}/result")
    assert torn.status_code == 404
    assert torn.json()["code"] == sitl_route.ERR_REPLAY_RESULT_UNREADABLE

    replay_store.replay_path(job_id).unlink()
    gone = client.get(f"{REPLAY_PATH}/{job_id}/result")
    assert gone.status_code == 404
    assert gone.json()["code"] == sitl_route.ERR_REPLAY_RESULT_NOT_READY


#: `P16R-F` (`P16M4-13`), `test_verify_route.py:1005-1019`'s template again.
#: BYTES, because the fourth shape is a file that is not UTF-8 -- the one
#: `write_text` cannot produce, which is why no test wrote one before.
BROKEN_REPLAY_SHAPES: tuple[tuple[bytes, str], ...] = (
    (b'{"result": {"job_id": "j", "cases": [', "not readable JSON"),
    (b"[]", "not a JSON object"),
    (b"{}", "did not validate"),
    (b"\xff\xfe{}", "not readable JSON"),
)

BROKEN_REPLAY_IDS = (
    "truncated-mid-write",
    "json-but-not-an-object",
    "object-but-not-a-result",
    "not-utf-8",
)


@pytest.mark.parametrize(
    ("torn", "fragment"), BROKEN_REPLAY_SHAPES, ids=BROKEN_REPLAY_IDS
)
def test_a_broken_stored_result_is_refused_by_name_and_not_by_500(
    client: TestClient, tmp_path: Path, torn: bytes, fragment: str
) -> None:
    """**`P16R-F`**, closing `P16M3-11`, `P16M4-01` and intake C9.

    The test above writes `{ not json` -- the ONE broken shape that already
    drew the declared code. These four answered `500` with the message
    withheld: `read_replay`'s `read_text` sat above its own `try` and the
    route's `model_validate` sat outside any `try`, so an import whose stored
    result is not UTF-8, or is a JSON value that is not an object, or is an
    object with no `result` in it, reached the caller as the code for a
    failure the product did not see coming.

    The import is real, not a written row: the address's third refusal is
    about a file a SUCCEEDED import left, and driving it any other way would
    make this a test about the job store.
    """
    imported = run_import(client, a_log(tmp_path))
    job_id = imported["job_id"]

    replay_store.replay_path(job_id).write_bytes(torn)
    response = client.get(f"{REPLAY_PATH}/{job_id}/result")

    assert response.status_code == 404
    body = response.json()
    assert body["code"] == sitl_route.ERR_REPLAY_RESULT_UNREADABLE
    assert fragment in body["message"], body["message"]


def test_the_result_address_refuses_a_job_of_another_kind(
    client: TestClient, tmp_path: Path
) -> None:
    """`0150` decision 4. A drafting job's id must not resolve here."""
    submitted = client.post("/sitl/cases/generate", json={"project": PROJECT})
    assert submitted.status_code == 202, submitted.text

    answered = client.get(f"{REPLAY_PATH}/{submitted.json()['id']}/result")
    assert answered.status_code == 404
    assert answered.json()["code"] == sitl_route.ERR_REPLAY_JOB_NOT_FOUND


def test_registration_the_import_is_the_tenth_task_and_reads(
    client: TestClient,
) -> None:
    """`0149` decision 8. READ, because it reaches no controller.

    `0144` decision 12's warning does not transfer: that consequence was two
    runs driving one PLC, and two concurrent imports produce two independent
    job results and collide over nothing.
    """
    names = job_executor.registry.names()
    assert len(names) == 10
    assert names[9] == "sitl_replay_import"

    spec = job_executor.registry.get("sitl_replay_import")
    assert spec.job_class is JobClass.READ
    assert spec.payload_model is sitl_route.SitlReplayRequest
    assert spec.handler is sitl_route.sitl_replay_task


def test_the_replay_config_route_round_trips_and_replaces_whole(
    client: TestClient, tmp_path: Path
) -> None:
    """`0149` decision 1. Replaced whole, and re-read from the file.

    An empty list is a valid body that denies every import, which is what
    makes removing a folder possible at all: there is no remove-one operation.
    """
    first = client.post(REPLAY_CONFIG_PATH, json={"roots": [str(tmp_path / "a")]})
    assert first.status_code == 200
    assert first.json() == {"roots": [str(tmp_path / "a")]}

    replaced = client.post(REPLAY_CONFIG_PATH, json={"roots": [str(tmp_path / "b")]})
    assert replaced.json() == {"roots": [str(tmp_path / "b")]}
    assert client.get(REPLAY_CONFIG_PATH).json() == {"roots": [str(tmp_path / "b")]}

    emptied = client.post(REPLAY_CONFIG_PATH, json={"roots": []})
    assert emptied.json() == {"roots": []}


def test_the_replay_config_is_its_own_file_and_never_the_interlocks(
    client: TestClient, tmp_path: Path
) -> None:
    """`0149` decision 1 -- the SAFETY property, asserted rather than asserted-in-prose.

    Posting log folders must not disturb a byte of the allowlist that decides
    which controllers may be written to. That is why they are two files behind
    two routes, and this is the test that would fail if they were ever folded
    together.
    """
    from backend.app.sitl.interlock import SITL_CONFIG_FILENAME, read_sitl_config

    from backend.app.jobs import resolve_data_dir

    interlock_file = resolve_data_dir() / SITL_CONFIG_FILENAME
    before = interlock_file.read_bytes() if interlock_file.exists() else None
    targets_before = read_sitl_config().targets

    client.post(REPLAY_CONFIG_PATH, json={"roots": [str(tmp_path / "logs")]})

    after = interlock_file.read_bytes() if interlock_file.exists() else None
    assert after == before
    assert read_sitl_config().targets == targets_before
    assert (
        replay_store.REPLAY_CONFIG_FILENAME != SITL_CONFIG_FILENAME
    ), "two allowlists, two files"


# --------------------------------------------------------------------------
# 3. The model call's three codes (`0150` decision 4)
# --------------------------------------------------------------------------
#
# **These three exist because ruff found one of them undefined.**
# `ERR_REPLAY_PROVIDER_UNAVAILABLE` was used in the task and never imported,
# and every test above passed anyway -- because every one of them drives a log
# whose columns match deterministically, so no test had ever entered the branch.
# A `NameError` on the unhappy path of a route is exactly the shape that ships.
# The three tests below enter all three branches.


def a_residual_log(tmp_path: Path) -> Path:
    """A log with a column NOTHING can match by name, so the model is reached.

    `PLANT1_PUMP_PRESS` is the blueprint's own Historian example and is the
    case the model exists for; `bRunning` beside it matches exactly, so these
    tests also prove the residual is what reaches the provider and not the
    whole file.
    """
    root = tmp_path / "logs"
    root.mkdir(parents=True, exist_ok=True)
    path = root / "historian.csv"
    path.write_text(
        "time_ms,bRunning,PLANT1_PUMP_PRESS\n0,0,3.1\n10,1,3.2\n20,1,5.9\n",
        encoding="utf-8",
    )
    replay_store.write_replay_config(
        replay_store.ReplayConfigFile(roots=(str(root),))
    )
    return path


def failed_import(client: TestClient, log: Path) -> dict[str, Any]:
    submitted = client.post(
        REPLAY_PATH, json={"log_path": str(log), "project": PROJECT}
    )
    assert submitted.status_code == 202, submitted.text
    row = poll_until_terminal(client, submitted.json()["id"])
    assert row["state"] == "failed", row
    return row


def test_the_model_branch_refuses_when_no_provider_is_configured(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0150` decision 4. Its own code, not the drafter's.

    Borrowing `ERR_SITL_CASES_NOT_CONFIGURED` would tell the engineer *"You
    can still write test cases by hand and store them"* -- advice about a
    different feature.
    """

    def unconfigured() -> LLMProvider:
        raise ProviderNotConfiguredError("no provider is configured")

    monkeypatch.setattr(sitl_route, "resolve_provider", unconfigured)

    row = failed_import(client, a_residual_log(tmp_path))
    assert row["error"]["code"] == "ERR_REPLAY_NOT_CONFIGURED"


def test_the_model_branch_refuses_when_the_provider_call_fails(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0150` decision 4, and **the branch that shipped with an undefined name**.

    Nothing is imported and the stored cases are untouched -- asserted, because
    a failure that half-wrote would be worse than one that refused.
    """

    class FailingProvider(LLMProvider):
        def __init__(self) -> None:
            super().__init__(ModelProfile(model="fake-model", context_length=8192))

        async def complete(self, prompt: str, *, system: str | None = None) -> str:
            raise ProviderError("the endpoint refused the connection")

    monkeypatch.setattr(sitl_route, "resolve_provider", FailingProvider)
    case_store.write_reviewed(an_approved_set())
    before = case_store.cases_path().read_bytes()

    row = failed_import(client, a_residual_log(tmp_path))

    assert row["error"]["code"] == "ERR_REPLAY_PROVIDER_UNAVAILABLE"
    assert case_store.cases_path().read_bytes() == before


def test_the_model_branch_refuses_an_unusable_mapping_after_its_retries(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0150` decision 4. The bounded retry budget is spent, then it refuses.

    **A reply that is well-formed and names an invented variable is NOT
    retried** -- that is `E6`'s safety refusal and it stands on the first
    reply. What retries here is a malformed reply, which is what the budget is
    for.
    """
    provider = CountingProvider(["not json at all"] * 8)
    monkeypatch.setattr(sitl_route, "resolve_provider", lambda: provider)

    row = failed_import(client, a_residual_log(tmp_path))

    assert row["error"]["code"] == "ERR_REPLAY_NO_MAPPING"
    assert provider.calls == STRUCTURED_MAX_ATTEMPTS, (
        "the budget is bounded and is spent in full before refusing"
    )


def test_the_model_branch_binds_only_the_residual_and_the_engineer_confirms(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`E3`/`E4` end to end: exactly ONE call, and only the residual in it.

    The deterministic half is done before the provider is reached, so the
    matched column never appears as a column in the prompt -- only as a
    candidate name. Asserted on the prompt that was actually sent.
    """
    reply = json.dumps(
        {
            "mappings": [
                {
                    "column": "PLANT1_PUMP_PRESS",
                    "var": "rSetpoint",
                    "how": "model",
                }
            ]
        }
    )
    provider = CountingProvider([reply])
    monkeypatch.setattr(sitl_route, "resolve_provider", lambda: provider)

    log = a_residual_log(tmp_path)
    imported = run_import(client, log)
    assert provider.calls == 1

    sent = provider.prompts[0]
    assert "column: PLANT1_PUMP_PRESS" in sent
    assert "column: bRunning" not in sent, "a MATCHED column is never summarised"

    body = client.get(f"{REPLAY_PATH}/{imported['job_id']}/result").json()
    how = {item["column"]: item["how"] for item in body["mapping"]}
    assert how == {"bRunning": "exact", "PLANT1_PUMP_PRESS": "model"}


def test_the_engineers_confirmed_mapping_is_never_sent_to_the_model(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0149` decision 2: the engineer's answer outranks the tool's and the model's.

    With every column confirmed there is no residual, so **no call is made at
    all** -- and the confirmed binding still passes the same identifier check
    every other one does (`E6`).
    """
    provider = CountingProvider()
    monkeypatch.setattr(sitl_route, "resolve_provider", lambda: provider)

    log = a_residual_log(tmp_path)
    imported = run_import(
        client,
        log,
        mapping=[
            {"column": "PLANT1_PUMP_PRESS", "var": "rSetpoint", "how": "confirmed"}
        ],
    )

    assert provider.calls == 0
    body = client.get(f"{REPLAY_PATH}/{imported['job_id']}/result").json()
    how = {item["column"]: item["how"] for item in body["mapping"]}
    assert how == {"bRunning": "exact", "PLANT1_PUMP_PRESS": "confirmed"}


def test_a_reply_that_writes_confirmed_is_served_as_model_and_a_fifth_word_is_refused(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0167` decisions 1 and 2 (`P16M3-04`, `P16M4-08`; `0149` decision 2,
    SAFETY-CRITICAL): the word `confirmed` is a person's word.

    Until `P16R-E` the reply validated into an open `str` and the route
    appended it unchanged, so a reply spelling `how: "confirmed"` on its own
    column guess was served as a confirmed mapping and the page's promote gate
    believed it. Two things now hold, both driven end to end through
    `POST /sitl/replay` with a scripted provider:

    - **the re-stamp**: a reply that writes `confirmed` is served as `model`,
      because the route rebuilds every accepted proposal with the tool's own
      word at the merge, whatever the reply spelled -- so `confirmed` can be
      produced by `match_columns`' first arm alone, a column the engineer
      sent on the request (the sibling test above);
    - **the enum**: a reply that writes a fifth word fails validation inside
      `propose_mappings`, takes the malformed-reply path it already had --
      fed back once per attempt, then refused with `ERR_REPLAY_NO_MAPPING`
      after the bounded budget -- and the budget is spent in full, which is
      asserted so a reply the model cannot mend is not refused early and a
      reply it could mend is not accepted late.

    The prompt still tells the model `how` is always `"model"`; that sentence
    is an instruction to untrusted output and is no longer what holds the
    word.
    """
    reply = json.dumps(
        {
            "mappings": [
                {"column": "PLANT1_PUMP_PRESS", "var": "rSetpoint", "how": "confirmed"}
            ]
        }
    )
    provider = CountingProvider([reply])
    monkeypatch.setattr(sitl_route, "resolve_provider", lambda: provider)

    imported = run_import(client, a_residual_log(tmp_path))
    assert provider.calls == 1

    body = client.get(f"{REPLAY_PATH}/{imported['job_id']}/result").json()
    how = {item["column"]: item["how"] for item in body["mapping"]}
    assert how == {"bRunning": "exact", "PLANT1_PUMP_PRESS": "model"}, (
        "the reply's own word reached the served result; the route must write "
        "`model` onto every proposal it accepts"
    )

    fifth = json.dumps(
        {
            "mappings": [
                {"column": "PLANT1_PUMP_PRESS", "var": "rSetpoint", "how": "anything"}
            ]
        }
    )
    refusing = CountingProvider([fifth] * STRUCTURED_MAX_ATTEMPTS)
    monkeypatch.setattr(sitl_route, "resolve_provider", lambda: refusing)

    row = failed_import(client, a_residual_log(tmp_path))
    assert row["error"]["code"] == "ERR_REPLAY_NO_MAPPING"
    assert refusing.calls == STRUCTURED_MAX_ATTEMPTS, (
        "a fifth word is a malformed reply: retried to the budget, then refused"
    )


def test_the_model_branch_is_shown_the_codes_names_and_no_keyword_and_the_result_says_what_was_not_addressed(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0164` decisions 2 and 4 through the route, asserted on the prompt that
    was actually sent and the result that was actually stored.

    The corpus is `FB_Pump.TcPOU` alone, whose masked text holds
    `FUNCTION_BLOCK`, `VAR_INPUT`, `BOOL` and `END_VAR` as bare words: before
    this row every one of them was on the candidate list and could be vouched
    for. Now the list between the markers holds the code's names and no
    reserved word. And a function block declares nothing at program scope, so
    the model's binding is left as typed and the result says so, naming the
    project and the name -- the warning only `qualify_mappings` writes.
    """
    reply = json.dumps(
        {"mappings": [{"column": "PLANT1_PUMP_PRESS", "var": "rSetpoint", "how": "model"}]}
    )
    provider = CountingProvider([reply])
    monkeypatch.setattr(sitl_route, "resolve_provider", lambda: provider)

    imported = run_import(client, a_residual_log(tmp_path))
    assert provider.calls == 1

    sent = provider.prompts[0]
    listed = sent.split("BEGIN CANDIDATES -----\n", 1)[1]
    candidates = set(listed.split("\n----- END CANDIDATES", 1)[0].splitlines())
    assert {"bRunning", "rSetpoint", "bStart"} <= candidates
    leaked = {name for name in candidates if name.upper() in ST_RESERVED_WORDS}
    assert leaked == set(), leaked

    body = client.get(f"{REPLAY_PATH}/{imported['job_id']}/result").json()
    assert {item["var"] for item in body["mapping"]} == {"bRunning", "rSetpoint"}
    left = [note for note in body["warnings"] if "left as spelled" in note]
    assert len(left) == 1, body["warnings"]
    assert f"project {PROJECT!r}" in left[0]
    assert "rSetpoint" in left[0] and "bRunning" in left[0]
