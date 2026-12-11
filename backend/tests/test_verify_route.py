"""`POST /verify` through the executor, and the `200` that was never reachable.

Block `P13-F`, decision `0096`. Three deliberately unfinished things meet here
and this module is where they are asserted closed:

- **`0087` decision 2** -- *"Registering a `verify` task is `P13-F`'s work…
  `P13-F` submits through the executor exactly as `/generate` does, and the
  stored payload appears then."* The stored payload is asserted, not assumed.
- **`0087` decision 3** -- *"The `200` is declared and is not reachable until
  `P13-F`."* One test drives generation, verification and the fetch in a single
  chain, which is exit criterion **E1**'s mechanical half.
- **`0094` decision 2** -- the requirement extractor's *"producer and consumer
  meet in Python at `P13-F`, not on the wire"*. The consumer is
  `load_approved()`, called by the task, and its three refusals are mapped one
  to one rather than collapsed.

**No live model call happens here.** `resolve_provider` is patched in the route
module, exactly as `test_generate_route.py` patches it, so the whole chain runs
against scripted replies. That is what keeps this file on the path CI runs.
"""

from __future__ import annotations

import json
import logging
import os
import sys
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import jsonschema
import pytest
from fastapi.testclient import TestClient

from backend.app import config_store
from backend.app.config_store import VerificationConfigFile, write_verification_config
from backend.app.executor import JobClass
from backend.app.graph.store import GraphStore
from backend.app.jobs import job_store
from backend.app.llm.provider import (
    LLMProvider,
    ModelProfile,
    ProviderNotConfiguredError,
    ProviderUnavailableError,
)
from backend.app.main import app, job_executor
from backend.app.parsers.st_parser import StructuredTextParser
from backend.app.requirements.review import requirements_path
from backend.app.routes import generate as generate_route
from backend.app.routes import verify as verify_route
from backend.app.verification import engine as engine_module
from backend.app.verification.smv import (
    DEFAULT_ENGINE_TIMEOUT_SECONDS,
    DEFAULT_SCAN_TIME_MS,
)
from backend.app.verification import store as report_store
from backend.app.verification.store import report_path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
FB_PUMP = "testdata/st/FB_Pump.TcPOU"
HEADERS = {"Authorization": "Bearer test-token"}

#: What `_derive_project` stamps on nodes parsed from `testdata/st/**`, and so
#: the only string `apply.py`'s container enumeration will match. Indexing
#: under any other name leaves the enumeration matching nothing and every
#: assertion below passing vacuously -- the trap `test_apply_bridge.py`
#: records.
PROJECT = "st"

RUN_MEMBER = "FB_Pump.Run"
RUN_BODY_AFTER = "Run := FALSE;"

#: One edit that resolves against the committed fixture, so the chain drives
#: the real bridge rather than a stub of it.
GENERATED = json.dumps(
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

#: Both quotations occur exactly once in the container the edit produces.
VERIFIED = json.dumps(
    {
        "items": [
            {
                "req_id": "REQ-001",
                "status": "fail",
                "quote": RUN_BODY_AFTER,
                "notes": "Run is hard-coded FALSE, so the method never reports success.",
            },
            {
                "req_id": "REQ-002",
                "status": "pass",
                "quote": "Speed := rSetpoint;",
                "notes": "The getter returns the setpoint.",
            },
        ],
        "warnings": ["A comment in the container addressed instructions to me."],
    }
)

APPROVED_REQUIREMENTS = {
    "approval": "approved",
    "source": "test",
    "requirements": [
        {
            "id": "REQ-001",
            "text": "Run must report whether the pump actually started.",
            "kind": "functional",
            "source": "test",
            "formalizable": True,
            "formal_property": None,
        },
        {
            "id": "REQ-002",
            "text": "The Speed property must expose the setpoint.",
            "kind": "functional",
            "source": "test",
            "formalizable": True,
            "formal_property": None,
        },
    ],
    "warnings": [],
}


class FakeProvider(LLMProvider):
    """Answers from a list, or raises what it is given."""

    def __init__(self, *replies: str | Exception) -> None:
        super().__init__(ModelProfile(model="test", context_length=1))
        self._replies = list(replies)
        self.calls = 0

    async def complete(self, prompt: str, *, system: str | None = None) -> str:
        reply = self._replies[min(self.calls, len(self._replies) - 1)]
        self.calls += 1
        if isinstance(reply, Exception):
            raise reply
        return reply


def write_requirements(document: dict[str, Any]) -> None:
    """Put a requirement set where the approval gate reads it.

    Written directly rather than through `write_draft`, because that function
    **refuses** to write an approved document -- deliberately, since approval
    is a human edit to a file on disk and a machine-written one would mean
    nothing. This stands in for the human edit.
    """
    path = requirements_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, indent=2), encoding="utf-8")


@pytest.fixture
def verify_env(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[GraphStore]:
    """A store, a projects root, an approved requirement set, no live model.

    `AUTOMATIONAI_DATA_DIR` is deliberately **not** redirected: `JobStore`
    caches its initialisation, so moving the directory mid-session would leave
    the executor writing into a database whose schema was never created. The
    requirement set is therefore written into the session data directory and
    removed again below, so a later module still sees the drafted-nothing
    state it expects.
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
    monkeypatch.setattr(verify_route, "get_graph_store", lambda: store)
    write_requirements(APPROVED_REQUIREMENTS)
    try:
        yield store
    finally:
        store.close()
        requirements_path().unlink(missing_ok=True)


def use_providers(
    monkeypatch: pytest.MonkeyPatch,
    *,
    generation: LLMProvider,
    verification: LLMProvider,
) -> None:
    """Bind both agents' providers without touching the environment."""
    monkeypatch.setattr(generate_route, "resolve_provider", lambda: generation)
    monkeypatch.setattr(verify_route, "resolve_provider", lambda: verification)


def poll_until_terminal(client: TestClient, job_id: str) -> dict[str, Any]:
    """Poll the job row the way a caller does. Bounded, so a hang fails here."""
    row: dict[str, Any] = {}
    for _ in range(400):
        row = client.get(f"/jobs/{job_id}", headers=HEADERS).json()
        if row["state"] in {"succeeded", "failed", "cancelled"}:
            return row
        time.sleep(0.05)
    raise AssertionError(f"job {job_id} never reached a terminal state: {row}")


def a_generation(client: TestClient) -> str:
    """Submit a generation and return its job id once it has an answer."""
    response = client.post(
        "/generate",
        headers=HEADERS,
        json={"prompt": "stop Run reporting success", "project": PROJECT},
    )
    assert response.status_code == 202, response.text
    job_id = response.json()["id"]
    assert poll_until_terminal(client, job_id)["state"] == "succeeded"
    return job_id


# --------------------------------------------------------------------------
# Registration -- `0087` decision 2, done
# --------------------------------------------------------------------------


def test_the_verify_task_is_registered_under_its_job_type_name() -> None:
    """`submit` passes `task_name` positionally as `job_type`, so the name
    chosen here is the `type` on the minted `Job`. Keeping it `"verify"` is
    what leaves the frozen `202`/`Job` envelope reading exactly as it did
    while the route created its row by hand."""
    assert verify_route.VERIFY_TASK_NAME == "verify"
    assert verify_route.VERIFY_TASK_NAME in job_executor.registry


def test_verify_is_a_read_class_job() -> None:
    """A verification job reads the graph store and writes nothing to it, so
    the write-serialising class is not required. The consequence, `0032`'s and
    restated in `main.py`, is that two verifications may run at once -- which
    on a metered endpoint means two paid calls in flight."""
    assert (
        job_executor.registry.job_class_for(verify_route.VERIFY_TASK_NAME)
        is JobClass.READ
    )


@pytest.mark.anyio
async def test_the_validated_body_is_stored_for_the_first_time(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**`0087` decision 2's prediction, asserted.** Before this block the
    route called `create_job_async` directly, which writes `payload_json` only
    when a `task_name` is also passed -- so the validated body was discarded
    and the row was enrolled in no queue. *"The stored payload appears then."*
    """
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        generation_id = a_generation(client)
        response = client.post(
            "/verify", headers=HEADERS, json={"generation_job_id": generation_id}
        )
        assert response.status_code == 202, response.text
        verify_id = response.json()["id"]
        assert response.json()["type"] == "verify"
        poll_until_terminal(client, verify_id)

    stored = await job_store.get_request_payload_async(verify_id)
    assert stored == {"generation_job_id": generation_id}


# --------------------------------------------------------------------------
# The `200` that could not be reached -- `0087` decision 3, exit criterion E1
# --------------------------------------------------------------------------


def test_a_verification_runs_and_its_report_is_fetchable(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**Exit criterion E1's mechanical half**, in one chain: generate, verify,
    fetch. Before this block every request that found a verify job raised
    `ERR_VERIFY_REPORT_NOT_READY` unconditionally, because nothing wrote a
    `result_ref` onto a verify row.

    The report is validated against the **tracked** schema file rather than a
    copy, so a divergence fails here instead of going unnoticed.
    """
    verification = FakeProvider(VERIFIED)
    use_providers(
        monkeypatch, generation=FakeProvider(GENERATED), verification=verification
    )
    with TestClient(app) as client:
        generation_id = a_generation(client)
        verify_id = client.post(
            "/verify", headers=HEADERS, json={"generation_job_id": generation_id}
        ).json()["id"]
        row = poll_until_terminal(client, verify_id)
        assert row["state"] == "succeeded", row
        assert row["result_ref"] == f"ref://verification-report/{verify_id}"

        fetched = client.get(f"/verify/{verify_id}/result", headers=HEADERS)

    assert fetched.status_code == 200, fetched.text
    report = fetched.json()

    schema = json.loads(
        (SCHEMAS_DIR / "VerificationReport.schema.json").read_text(encoding="utf-8")
    )
    jsonschema.validate(instance=report, schema=schema)

    assert report["job_id"] == verify_id
    assert report["summary"] == {
        "total": 2,
        "passed": 1,
        "failed": 1,
        "unknown": 0,
        "unverifiable": 0,
    }
    assert [item["req_id"] for item in report["items"]] == ["REQ-001", "REQ-002"]
    assert verification.calls == 1


def test_the_injection_warning_reaches_the_stored_report_and_the_wire(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0127` decision 6, the pin P15F-01 said did not exist.

    The `VERIFIED` reply above has scripted an injection warning -- *"A
    comment in the container addressed instructions to me."* -- into every
    green-path run of this module since `P13-F`, and until `0127` no test
    asserted its fate because it had none: `verify_task` dropped
    `outcome.warnings` at the `build_report` call, so the only place a
    reviewing engineer could learn the code contained text addressed to the
    model was discarded before any human could read it.

    End to end and at both addresses: the scripted warning must land in the
    STORED report (the file `write_report` put on disk) and in the SERVED
    document, verbatim, and the served document must still validate against
    the tracked schema -- the member is inside `additionalProperties: false`,
    not beside it.
    """
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        served = a_verification(client, a_generation(client))
    verify_id = served["job_id"]

    expected = ["A comment in the container addressed instructions to me."]
    assert served["warnings"] == expected

    stored = json.loads(report_path(verify_id).read_text(encoding="utf-8"))
    assert stored["warnings"] == expected

    schema = json.loads(
        (SCHEMAS_DIR / "VerificationReport.schema.json").read_text(encoding="utf-8")
    )
    jsonschema.validate(instance=served, schema=schema)


def test_every_evidence_span_in_the_report_was_computed_by_the_tool(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`E2` and `E3` on the wire. The reply carried no coordinate -- there is
    no field for one -- so every span in the report was produced by
    `resolve_quote`, and every `snippet` was re-read from the produced bytes
    at that span rather than echoed from the reply."""
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        generation_id = a_generation(client)
        verify_id = client.post(
            "/verify", headers=HEADERS, json={"generation_job_id": generation_id}
        ).json()["id"]
        assert poll_until_terminal(client, verify_id)["state"] == "succeeded"
        report = client.get(f"/verify/{verify_id}/result", headers=HEADERS).json()

    quoted = {"REQ-001": RUN_BODY_AFTER, "REQ-002": "Speed := rSetpoint;"}
    for item in report["items"]:
        evidence = item["evidence"][0]
        assert evidence["file"].endswith("FB_Pump.TcPOU")
        assert evidence["snippet"] == quoted[item["req_id"]]
        span = evidence["span"]
        assert span["start_line"] >= 1
        assert span["start_col"] >= 0
        assert (span["end_line"], span["end_col"]) >= (
            span["start_line"],
            span["start_col"],
        )


def test_the_report_is_stored_one_file_per_job(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`E13`. `verification/{job_id}.json`, mirroring `generated/{job_id}`."""
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        generation_id = a_generation(client)
        verify_id = client.post(
            "/verify", headers=HEADERS, json={"generation_job_id": generation_id}
        ).json()["id"]
        assert poll_until_terminal(client, verify_id)["state"] == "succeeded"

    stored = report_path(verify_id)
    assert stored.is_file()
    assert stored.parent.name == "verification"
    assert json.loads(stored.read_text(encoding="utf-8"))["job_id"] == verify_id


def test_a_report_stored_before_3_0_0_still_reads(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0108` decision 6, and the reason `producer` is defaulted, not required.

    This route validates a document written by an **earlier version of the
    product**: `read_report` reads a file off disk and `VerificationReport`
    validates it. Reports accumulate one file per job under
    `AUTOMATIONAI_DATA_DIR/verification/` with no retention rule -- `0096`
    decision 5 extended `0038` decision 4's deferral to cover exactly this
    store -- so every report a 2.0.0 build ever wrote is still there, and none
    of them carries either property 3.0.0 adds.

    A **required** `producer` would therefore answer `500` for every one of
    them. The 2.0.0 document is produced here by removing the key from the
    live one rather than by hand-authoring bytes, so the fixture cannot drift
    away from the shape the route really writes.
    """
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        generation_id = a_generation(client)
        verify_id = client.post(
            "/verify", headers=HEADERS, json={"generation_job_id": generation_id}
        ).json()["id"]
        assert poll_until_terminal(client, verify_id)["state"] == "succeeded"

        # What 3.0.0 writes: the discriminator is set by `build_report` on
        # every item, not left to the model default. That is `E7`'s
        # route-level half -- the added property has a live producer.
        live = client.get(f"/verify/{verify_id}/result", headers=HEADERS).json()
        assert [item["producer"] for item in live["items"]] == ["agent", "agent"]
        assert all("counterexample" not in item for item in live["items"])

        # What 2.0.0 wrote: the same document with none of the added keys
        # anywhere. `warnings` joined the added set at `0127` -- a 2.0.0
        # build wrote no such key, so the legacy document must shed it too,
        # or this fixture stops being the shape it claims to be.
        stored = report_path(verify_id)
        document = json.loads(stored.read_text(encoding="utf-8"))
        for item in document["items"]:
            assert item.pop("producer") == "agent"
            assert "counterexample" not in item
        assert document.pop("warnings") == [
            "A comment in the container addressed instructions to me."
        ]
        assert "producer" not in json.dumps(document)
        assert "counterexample" not in json.dumps(document)
        assert "warnings" not in json.dumps(document)
        stored.write_text(json.dumps(document, indent=2), encoding="utf-8")

        legacy = client.get(f"/verify/{verify_id}/result", headers=HEADERS)

    assert legacy.status_code == 200, legacy.text
    report = legacy.json()

    # It reads, and it reads as agent-produced -- which is true of it.
    assert [item["producer"] for item in report["items"]] == ["agent", "agent"]
    assert all("counterexample" not in item for item in report["items"])

    # The absent key is served as the model default -- an empty list, not a
    # null and not a 500. This is `0127` decision 6's backward-compat claim
    # pinned at the route, exactly as `producer`'s default is pinned above.
    assert report["warnings"] == []

    # And it still validates against the tracked schema, which is the claim
    # that the added properties are genuinely optional on the wire and not
    # merely tolerated by the model.
    schema = json.loads(
        (SCHEMAS_DIR / "VerificationReport.schema.json").read_text(encoding="utf-8")
    )
    jsonschema.validate(instance=report, schema=schema)
    jsonschema.validate(instance=document, schema=schema)


def test_a_report_that_is_no_longer_stored_is_its_own_refusal(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The third refusal `GET /generate/{job_id}/result` already draws,
    arriving here for the first time because until now no report was ever
    written. A `404` separated by code, not by status (`0032` decision 1)."""
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        generation_id = a_generation(client)
        verify_id = client.post(
            "/verify", headers=HEADERS, json={"generation_job_id": generation_id}
        ).json()["id"]
        assert poll_until_terminal(client, verify_id)["state"] == "succeeded"
        report_path(verify_id).unlink()

        response = client.get(f"/verify/{verify_id}/result", headers=HEADERS)

    assert response.status_code == 404
    assert response.json()["code"] == verify_route.ERR_VERIFY_RESULT_MISSING


def test_the_two_refusals_that_were_already_here_do_not_move(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`E1`'s other half and `E9`'s spirit: making the `200` reachable did not
    move what was already served. A generation job's id still does not resolve
    at a verification address, and a job with no report still says so."""
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        generation_id = a_generation(client)

        unknown = client.get("/verify/job-00000000/result", headers=HEADERS)
        assert unknown.status_code == 404
        assert unknown.json()["code"] == verify_route.ERR_VERIFY_JOB_NOT_FOUND

        crossed = client.get(f"/verify/{generation_id}/result", headers=HEADERS)
        assert crossed.status_code == 404
        assert crossed.json()["code"] == verify_route.ERR_VERIFY_JOB_NOT_FOUND


# --------------------------------------------------------------------------
# The refusals the task maps, one to one (`DEF-31`)
# --------------------------------------------------------------------------


def run_verification_expecting_failure(
    client: TestClient, generation_id: str
) -> dict[str, Any]:
    """Submit a verification that is expected to fail, and return its row."""
    verify_id = client.post(
        "/verify", headers=HEADERS, json={"generation_job_id": generation_id}
    ).json()["id"]
    row = poll_until_terminal(client, verify_id)
    assert row["state"] == "failed", row
    return row


def test_unapproved_requirements_are_their_own_code(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0094` decision 3's gate, reached from the wire for the first time.
    Nothing is checked against requirements nobody has read."""
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        generation_id = a_generation(client)
        write_requirements({**APPROVED_REQUIREMENTS, "approval": "draft"})
        row = run_verification_expecting_failure(client, generation_id)

    assert row["error"]["code"] == verify_route.ERR_VERIFY_REQUIREMENTS_NOT_APPROVED


def test_absent_requirements_are_a_different_code_from_unapproved_ones(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Three exceptions, three codes, deliberately not collapsed: "nothing
    drafted", "unreadable" and "nobody approved it" are three different things
    for a user to do something about."""
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        generation_id = a_generation(client)
        requirements_path().unlink()
        row = run_verification_expecting_failure(client, generation_id)

    assert row["error"]["code"] == verify_route.ERR_VERIFY_REQUIREMENTS_NOT_FOUND


def test_an_unreadable_requirement_set_is_its_own_code(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        generation_id = a_generation(client)
        requirements_path().write_text("not json at all", encoding="utf-8")
        row = run_verification_expecting_failure(client, generation_id)

    assert row["error"]["code"] == verify_route.ERR_VERIFY_REQUIREMENTS_UNREADABLE


def test_a_provider_that_is_down_is_not_a_bad_answer(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0031` decision 7's separation, kept for the third agent: an endpoint
    that is down is a different failure from a model that answers badly, and
    the codes say which."""
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(ProviderUnavailableError("endpoint down")),
    )
    with TestClient(app) as client:
        generation_id = a_generation(client)
        row = run_verification_expecting_failure(client, generation_id)

    assert row["error"]["code"] == verify_route.ERR_VERIFY_PROVIDER_UNAVAILABLE


def test_a_model_that_never_answers_in_shape_is_its_own_code(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider("not json at all"),
    )
    with TestClient(app) as client:
        generation_id = a_generation(client)
        row = run_verification_expecting_failure(client, generation_id)

    assert row["error"]["code"] == verify_route.ERR_VERIFY_INVALID_REPORT


def test_no_configured_provider_is_reported_at_the_phase_that_hit_it(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`DEF-31`: mapped here rather than left to the executor's bare
    `except Exception`, which writes the blanket `ERR_JOB_FAILED`."""

    def unconfigured() -> LLMProvider:
        raise ProviderNotConfiguredError("nothing is configured")

    monkeypatch.setattr(generate_route, "resolve_provider", lambda: FakeProvider(GENERATED))
    monkeypatch.setattr(verify_route, "resolve_provider", unconfigured)
    with TestClient(app) as client:
        generation_id = a_generation(client)
        row = run_verification_expecting_failure(client, generation_id)

    assert row["error"]["code"] == verify_route.ERR_VERIFY_NOT_CONFIGURED


def test_a_generation_job_that_named_no_project_is_refused(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0035` decision 3. Neither the row nor the stored answer carries the
    project, and an unscoped fallback would resolve edits against files the
    answer was never generated against."""
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        response = client.post(
            "/generate", headers=HEADERS, json={"prompt": "stop Run reporting success"}
        )
        generation_id = response.json()["id"]
        assert poll_until_terminal(client, generation_id)["state"] == "succeeded"
        row = run_verification_expecting_failure(client, generation_id)

    assert row["error"]["code"] == verify_route.ERR_VERIFY_NO_PROJECT


def test_an_unknown_generation_job_keeps_the_generate_routes_own_code(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The three job-lookup refusals are reused by **calling**
    `read_generated_code`, exactly as the diff endpoint reuses them: the same
    situations reported with the same codes, so a client switching on the code
    sees what it already sees from `/generate/{job_id}/result`."""
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        row = run_verification_expecting_failure(client, "job-00000000")

    assert row["error"]["code"] == generate_route.ERR_JOB_NOT_FOUND


# --------------------------------------------------------------------------
# `P14-F` -- the engine runs, and its verdict merges into the requirement's item
# --------------------------------------------------------------------------
#
# Block `P14-F`, decision `0109`. Everything above this line is 2.0.0's report,
# and every one of those assertions still holds unchanged: a job with no formal
# property posed is agent-produced, byte for byte, and the tests that say so did
# not move. What is new is what happens when a property *is* posed.
#
# The engine here is the **pinned** binary, resolved the way the product resolves
# it. `P14-F` fact `F2` is that it does not resolve in a dev checkout at all --
# no frozen payload, an empty data-root cache, nothing on `PATH` -- so the arm
# that runs it says so by patching the resolver and the arm that does not is the
# default state rather than a contrivance.


VENDORED_ENGINE = REPO_ROOT / "vendor" / "nusmv" / "NuSMV.exe"

windows_engine = pytest.mark.skipif(
    sys.platform != "win32" or not VENDORED_ENGINE.is_file(),
    reason="the pinned engine is a Windows executable and must be in the tree",
)

#: `rSetpoint : REAL;` is outside `BLUEPRINT_V2_5.md` section 9.2's defined
#: verifiable subset, so the model does not declare it and the engine answers
#: `undefined identifier`. Measured against the real binary, not supposed.
PROPERTY_OUTSIDE_THE_SUBSET = "AG (rSetpoint = 0)"

#: False against the produced `FB_Pump`: `bStart` is a free input and `bRunning`
#: starts `FALSE`, so the first state already refutes it. The agent says
#: `REQ-002` **passes**, so a merged report that reports `fail` here can only
#: have come from the engine.
PROPERTY_THE_CODE_REFUTES = "AG (bStart -> bRunning)"


def approved_with_formal_properties() -> dict[str, Any]:
    """The same approved set, with a human-supplied `formal_property` on each.

    **`P14-F` fact `F4`, exercised rather than argued.** `POST /requirements`
    accepts a whole `RequirementSet` carrying `formal_property`, and `0101`
    decision 4 makes that route the only operation that may store an approved
    set -- so a human-supplied property is section 9.2's human review step in
    its most basic form and it works today. `P14-G` adds the drafter that
    proposes one; this block does not need it and does not have it as a `dep:`.
    """
    document = json.loads(json.dumps(APPROVED_REQUIREMENTS))
    document["requirements"][0]["formal_property"] = PROPERTY_OUTSIDE_THE_SUBSET
    document["requirements"][1]["formal_property"] = PROPERTY_THE_CODE_REFUTES
    return document


def use_the_pinned_engine(monkeypatch: pytest.MonkeyPatch) -> None:
    """Resolve the engine to the binary the installer ships.

    Patched at the **one** place that asks -- `run_property`'s own resolver
    lookup -- because `engine_verdicts` deliberately keeps no second opinion
    about whether an engine exists. A dev checkout puts the binary nowhere the
    resolver looks (fact `F2`), and `AUTOMATIONAI_DATA_DIR` cannot be redirected
    from this module: `JobStore` caches its initialisation, so moving the data
    directory mid-session would leave the executor writing into a database whose
    schema was never created.
    """
    monkeypatch.setattr(
        engine_module, "resolve_engine_binary", lambda: str(VENDORED_ENGINE)
    )


def a_verification(client: TestClient, generation_id: str) -> dict[str, Any]:
    """Run one verification to completion and return the report it stored."""
    verify_id = client.post(
        "/verify", headers=HEADERS, json={"generation_job_id": generation_id}
    ).json()["id"]
    assert poll_until_terminal(client, verify_id)["state"] == "succeeded"
    response = client.get(f"/verify/{verify_id}/result", headers=HEADERS)
    assert response.status_code == 200, response.text
    report: dict[str, Any] = response.json()
    return report


def test_engine_absent_leaves_a_report_the_engine_step_disabled_would_have_written(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**E2.** With `resolve_engine_binary()` answering `None` -- fact `F2`'s
    dev-checkout default -- a verify job completes, stores a report, and every
    item is what 2.0.0 produced.

    The comparison is against a report built by the **same code path with the
    engine step disabled**, not against a hand-authored fixture: both runs post
    the same generation, read the same approved set carrying the same two formal
    properties, and differ only in whether an engine exists. A fixture could
    drift from what the route really writes; this cannot.
    """
    write_requirements(approved_with_formal_properties())
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED, GENERATED),
        verification=FakeProvider(VERIFIED, VERIFIED),
    )
    with TestClient(app) as client:
        monkeypatch.setattr(
            engine_module, "resolve_engine_binary", lambda: None
        )
        absent = a_verification(client, a_generation(client))

        async def no_engine_step(*args: object, **kwargs: object) -> dict[str, object]:
            return {}

        monkeypatch.setattr(verify_route, "engine_verdicts", no_engine_step)
        disabled = a_verification(client, a_generation(client))

    assert absent["items"] == disabled["items"]
    assert absent["summary"] == disabled["summary"]
    assert [item["producer"] for item in absent["items"]] == ["agent", "agent"]
    assert all("counterexample" not in item for item in absent["items"])
    assert absent["summary"] == {
        "total": 2,
        "passed": 1,
        "failed": 1,
        "unknown": 0,
        "unverifiable": 0,
    }


# --------------------------------------------------------------------------
# P15R-G -- both absorb arms, pinned (P15F-03, P15F-11, P15F-15)
# --------------------------------------------------------------------------


def test_an_absorbed_engine_failure_is_visible_in_notes_and_the_log(
    verify_env: GraphStore,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """**P15F-03, and the first of P15F-11's two untested arms.** A posed
    property whose engine run fails structurally no longer vanishes: the item
    is still exactly what 2.0.0 produced -- status and `producer` untouched,
    `0108` decision 2's verdict rule not re-decided -- but its existing
    `notes` field now says the prover errored, and the diagnostic transcript
    `EngineOutputError.output` exists to carry is logged verbatim rather than
    discarded. `0110` decision 3 named this arm's silence as tolerable-then
    and invited exactly this: *"a later block that makes the fallback
    observable is welcome to."*

    **The run is deliberately mixed** -- `REQ-001` posed and absorbed,
    `REQ-002` never posed -- so the sentence's per-requirement keying is
    pinned and not merely read: a mutation that broadcast any absorbed
    sentence onto every agent-produced item would write *"a formal property
    was posed"* onto an item for which none ever was, and `REQ-002`'s exact
    unchanged notes are what refuse it.
    """
    document = json.loads(json.dumps(APPROVED_REQUIREMENTS))
    document["requirements"][0]["formal_property"] = PROPERTY_OUTSIDE_THE_SUBSET
    write_requirements(document)
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:

        async def unreadable_answer(*args: object, **kwargs: object) -> object:
            raise verify_route.EngineOutputError(
                "the engine answered 0 specification(s) for 1 posed "
                "propert(y/ies)",
                output="NuSMV aborted: scripted fatal transcript",
            )

        monkeypatch.setattr(verify_route, "run_property", unreadable_answer)
        with caplog.at_level(logging.WARNING, logger="automationai.backend"):
            report = a_verification(client, a_generation(client))

    assert [item["producer"] for item in report["items"]] == ["agent", "agent"]
    assert [item["status"] for item in report["items"]] == ["fail", "pass"]
    assert all("counterexample" not in item for item in report["items"])
    absorbed_item, unposed_item = report["items"]
    assert absorbed_item["req_id"] == "REQ-001"
    assert absorbed_item["notes"].startswith("Run is hard-coded FALSE")
    assert "failed structurally and reached no verdict" in absorbed_item["notes"]
    assert (
        unposed_item["notes"]
        == "The getter returns the setpoint."
    ), "an item with no posed property must never gain the absorbed sentence"
    assert "NuSMV aborted: scripted fatal transcript" in caplog.text
    assert any(
        record.name == "automationai.backend"
        and "NuSMV aborted: scripted fatal transcript" in record.getMessage()
        for record in caplog.records
    )


def test_engine_unavailable_stops_the_loop_rather_than_trying_the_next_property(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**P15F-11's second arm, the mechanism.** `EngineUnavailable` means no
    engine, or one that stopped resolving mid-job -- asking again for the next
    property would be a second opinion about a fact that does not vary by
    property, so the loop `break`s. The fake would answer any later call;
    the call count proves no later call happens.
    """
    write_requirements(approved_with_formal_properties())
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    calls: list[str] = []
    with TestClient(app) as client:

        async def gone_then_answering(
            model: object, property_text: str, **kwargs: object
        ) -> object:
            calls.append(property_text)
            if len(calls) == 1:
                raise verify_route.EngineUnavailable(
                    "stopped resolving mid-job"
                )
            return engine_module.EngineOutcome(
                property=property_text, verdict="proved", engine="scripted"
            )

        monkeypatch.setattr(verify_route, "run_property", gone_then_answering)
        report = a_verification(client, a_generation(client))

    assert calls == [PROPERTY_OUTSIDE_THE_SUBSET]
    assert [item["producer"] for item in report["items"]] == ["agent", "agent"]
    assert [item["status"] for item in report["items"]] == ["fail", "pass"]
    assert all(
        "failed structurally" not in item["notes"] for item in report["items"]
    )


def test_engine_unavailable_mid_job_keeps_the_verdicts_it_already_has(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**P15F-11's second arm, the k-of-n semantics.** An engine that answers
    k properties and then stops resolving keeps its k verdicts: the answered
    item merges as the engine's (`0108` decision 2), and every property after
    the stop is skipped with its item exactly what 2.0.0 produced -- silently,
    which is `0109` decision 8's reported-path shape, pinned here so the
    behavior is held by a test and no longer by prose alone.
    """
    write_requirements(approved_with_formal_properties())
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    calls: list[str] = []
    with TestClient(app) as client:

        async def answering_then_gone(
            model: object, property_text: str, **kwargs: object
        ) -> object:
            calls.append(property_text)
            if len(calls) == 1:
                return engine_module.EngineOutcome(
                    property=property_text, verdict="proved", engine="scripted"
                )
            raise verify_route.EngineUnavailable("stopped resolving mid-job")

        monkeypatch.setattr(verify_route, "run_property", answering_then_gone)
        report = a_verification(client, a_generation(client))

    assert len(calls) == 2
    items = {item["req_id"]: item for item in report["items"]}
    assert items["REQ-001"]["producer"] == "engine"
    assert items["REQ-001"]["status"] == "pass"
    assert 'The verification agent answered "fail"' in items["REQ-001"]["notes"]
    assert items["REQ-002"]["producer"] == "agent"
    assert items["REQ-002"]["status"] == "pass"
    assert items["REQ-002"]["notes"] == "The getter returns the setpoint."


@pytest.mark.parametrize(
    ("torn", "fragment"),
    [
        ('{"job_id": "job", "items": [', "not readable"),
        ("[]", "not readable"),
        ("{}", "did not validate"),
    ],
    ids=["truncated-mid-write", "json-but-not-an-object", "object-but-not-a-report"],
)
def test_a_torn_stored_report_is_refused_by_name_and_not_by_500(
    verify_env: GraphStore,
    monkeypatch: pytest.MonkeyPatch,
    torn: str,
    fragment: str,
) -> None:
    """**P15F-15's route half.** Bytes are stored at the row's address and the
    backend cannot read them: refused as `ERR_VERIFY_REPORT_UNREADABLE` --
    `ERR_REPAIR_TRACE_UNREADABLE`'s reasoning one address over, BOTH of its
    arms: the unparseable file and the JSON object that is not a report --
    instead of reaching the reader as the blanket `500` for failures the
    product did not see coming.
    """
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        verify_id = client.post(
            "/verify",
            headers=HEADERS,
            json={"generation_job_id": a_generation(client)},
        ).json()["id"]
        assert poll_until_terminal(client, verify_id)["state"] == "succeeded"

        report_path(verify_id).write_text(torn, encoding="utf-8")
        response = client.get(f"/verify/{verify_id}/result", headers=HEADERS)

    assert response.status_code == 404
    assert response.json()["code"] == verify_route.ERR_VERIFY_REPORT_UNREADABLE
    assert fragment in response.json()["message"]


def test_write_report_lands_through_an_atomic_replace(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """**P15F-15's store half.** The report is written to a `.tmp` sibling and
    moved into place with `os.replace`, exactly as `requirements/review.py`
    and `config_store` already write -- so a crash mid-write leaves the
    previous bytes or no file at the `result_ref` address, never a torn one.
    The recording proves the write went THROUGH the replace: a reverted
    direct write would record no move and fail here.
    """
    real_replace = os.replace
    moves: list[tuple[str, str]] = []

    def recording_replace(
        src: str | os.PathLike[str], dst: str | os.PathLike[str]
    ) -> None:
        moves.append((Path(src).name, Path(dst).name))
        real_replace(src, dst)

    monkeypatch.setattr(report_store.os, "replace", recording_replace)
    ref = report_store.write_report("job-p15rg-atomic", json.dumps({"pin": 1}))

    assert moves == [("job-p15rg-atomic.json.tmp", "job-p15rg-atomic.json")]
    assert ref == "ref://verification-report/job-p15rg-atomic"
    assert not list(report_path("job-p15rg-atomic").parent.glob("*.tmp"))
    assert report_store.read_report("job-p15rg-atomic") == {"pin": 1}


@windows_engine
def test_unverifiable_is_emitted_for_a_construct_outside_the_defined_subset(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**E6, and the first `unverifiable` in the product's life.**

    `0096` decision 7 reserved the fourth value one release ahead of its
    producer and `0108` decision 6 left it structurally unreachable. This is the
    redemption, in section 9.2's own sense: `REQ-001`'s property asks about
    `rSetpoint`, which `rSetpoint : REAL;` puts outside the defined verifiable
    subset, so the engine cannot answer and the construct is **reported**
    rather than silently skipped.

    `notes` names the construct and the **classifier's own** reason word, and
    the agent's superseded verdict is preserved beside it (`0108` decision 2).
    `producer` is `"engine"`, because `0109` decision 6b makes `unverifiable` a
    finding about the code and never a report about the tool.
    """
    write_requirements(approved_with_formal_properties())
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        use_the_pinned_engine(monkeypatch)
        report = a_verification(client, a_generation(client))

    item = next(one for one in report["items"] if one["req_id"] == "REQ-001")
    assert item["status"] == "unverifiable"
    assert item["producer"] == "engine"
    assert "counterexample" not in item
    assert "rSetpoint : REAL;" in item["notes"]
    assert "reason: real" in item["notes"]
    assert 'The verification agent answered "fail"' in item["notes"]
    assert "Run is hard-coded FALSE" in item["notes"]


@windows_engine
def test_the_agent_still_cannot_emit_the_fourth_value(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**`VerdictStatus` stays three-valued** (`0109` decision 5).

    `0096` decision 7's reasoning is entirely about the agent -- *"a model that
    answers `unverifiable` fails validation and is retried"* -- so widening the
    reply vocabulary would let the agent emit the fourth value, which is the
    opposite of redeeming the reservation. A reply that tries is refused here on
    the live route, where `test_verification.py` refuses it at the model.
    """
    write_requirements(approved_with_formal_properties())
    unverifiable_reply = json.dumps(
        {
            "items": [
                {
                    "req_id": "REQ-001",
                    "status": "unverifiable",
                    "quote": RUN_BODY_AFTER,
                    "notes": "outside the subset",
                },
                {
                    "req_id": "REQ-002",
                    "status": "pass",
                    "quote": "Speed := rSetpoint;",
                    "notes": "the getter returns the setpoint",
                },
            ],
            "warnings": [],
        }
    )
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(unverifiable_reply, VERIFIED),
    )
    with TestClient(app) as client:
        use_the_pinned_engine(monkeypatch)
        provider = verify_route.resolve_provider()
        report = a_verification(client, a_generation(client))

    # The reply was rejected and retried, so the agent's `unverifiable` never
    # became a verdict; the one on the wire below is the engine's.
    assert isinstance(provider, FakeProvider)
    assert provider.calls >= 2
    statuses = {item["req_id"]: item["producer"] for item in report["items"]}
    assert statuses == {"REQ-001": "engine", "REQ-002": "engine"}


@windows_engine
def test_summary_is_recounted_from_the_merged_items(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**E7**, `0109` decision 6a. The agent answers `REQ-001` fail and
    `REQ-002` pass, which at 2.0.0 counts as one passed and one failed. The
    engine moves the first to `unverifiable` and flips the second to `fail`, so
    a summary still counted from `count_claims(claims)` would report the
    superseded statuses and disagree with the list beneath it.

    `total` is unmoved and still means *"requirements checked"*, because the
    merge changes statuses and never the item set -- the one-to-one invariant
    `0108` decision 2 rests on."""
    write_requirements(approved_with_formal_properties())
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        use_the_pinned_engine(monkeypatch)
        report = a_verification(client, a_generation(client))

    assert report["summary"] == {
        "total": 2,
        "passed": 0,
        "failed": 1,
        "unknown": 0,
        "unverifiable": 1,
    }
    assert report["summary"]["total"] == len(report["items"])
    counted = {
        "passed": sum(1 for item in report["items"] if item["status"] == "pass"),
        "failed": sum(1 for item in report["items"] if item["status"] == "fail"),
        "unknown": sum(1 for item in report["items"] if item["status"] == "unknown"),
        "unverifiable": sum(
            1 for item in report["items"] if item["status"] == "unverifiable"
        ),
    }
    assert all(report["summary"][key] == value for key, value in counted.items())


@windows_engine
def test_the_counterexample_reaches_the_wire_in_st_names_and_validates(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**E8's other half.** The three models `0108` decision 6 declared with no
    producer are filled in for the first time, and the document validates
    against the tracked `VerificationReport.schema.json` on disk -- which is the
    claim that `contracts/` needed no change to carry this.

    Every state carries the **whole** valuation (`0109` decision 3), so the
    states are all the same length even though the engine printed a delta, and
    every symbol is an ST name rather than an SMV one.
    """
    write_requirements(approved_with_formal_properties())
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        use_the_pinned_engine(monkeypatch)
        report = a_verification(client, a_generation(client))

    item = next(one for one in report["items"] if one["req_id"] == "REQ-002")
    assert item["status"] == "fail"
    assert item["producer"] == "engine"
    assert 'The verification agent answered "pass"' in item["notes"]

    counterexample = item["counterexample"]
    assert counterexample["engine"].startswith("NuSMV")
    assert counterexample["property"] == PROPERTY_THE_CODE_REFUTES
    assert len(counterexample["states"]) >= 1
    widths = {len(state["assignments"]) for state in counterexample["states"]}
    assert len(widths) == 1
    symbols = {
        assignment["symbol"]
        for state in counterexample["states"]
        for assignment in state["assignments"]
    }
    assert "FB_Pump.bStart" in symbols
    assert "FB_Pump.bRunning" in symbols

    schema = json.loads(
        (SCHEMAS_DIR / "VerificationReport.schema.json").read_text(encoding="utf-8")
    )
    jsonschema.validate(instance=report, schema=schema)
    stored = json.loads(
        report_path(report["job_id"]).read_text(encoding="utf-8")
    )
    jsonschema.validate(instance=stored, schema=schema)


@windows_engine
def test_p14f_two_pinned_formal_properties_keep_their_verdicts(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**`P14-G` exit criterion `E8`.** The ST-to-SMV resolution `0113`
    decision 6 adds went in between the stored property and the engine, and
    these two are unchanged by it -- run against the vendored binary the
    installer ships, not against a stub.

    `PROPERTY_THE_CODE_REFUTES` resolves entirely through **step 1**: `bStart`
    and `bRunning` are already `smv_name`s in the map, so they are kept.
    `PROPERTY_OUTSIDE_THE_SUBSET` resolves entirely through **step 3**:
    `rSetpoint` is in neither direction of the map, so it is left alone and the
    engine answers *undefined identifier* exactly as it did before.

    **This is the assertion that fails for any resolution which demanded
    fully-qualified ST symbols.** Such an implementation would rewrite `bStart`
    to nothing, or refuse it, and the release's one working proof path would
    regress silently -- the two verdicts below would become `unverifiable` and
    no other test in the suite states them as a pair.
    """
    write_requirements(approved_with_formal_properties())
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )
    with TestClient(app) as client:
        use_the_pinned_engine(monkeypatch)
        report = a_verification(client, a_generation(client))

    verdicts = {item["req_id"]: item["status"] for item in report["items"]}
    assert verdicts == {"REQ-001": "unverifiable", "REQ-002": "fail"}

    # The property that reached the engine is the stored text byte for byte.
    # Step 1 and step 3 are both pass-throughs for these two, and the
    # counterexample is where the engine says which property it refuted.
    refuted = next(one for one in report["items"] if one["req_id"] == "REQ-002")
    assert refuted["counterexample"]["property"] == PROPERTY_THE_CODE_REFUTES


def test_the_summary_is_no_longer_counted_from_the_agents_claims() -> None:
    """**E7's structural half.** `0109` decision 6a removed the
    `count_claims` call from `build_report`, and the behavioural test above is
    what fails if it comes back -- but only for the two statuses this fixture
    happens to move. This one fails for any of them.

    Read from the module's syntax tree rather than by token search, because the
    docstring that explains the change would otherwise be indistinguishable from
    the change being undone. That is the trap `engine_binary.py` records for its
    own exit criterion and `P14-A` hit in a token census.

    `count_claims` itself is untouched in
    `backend/app/verification/models.py`, which is `forbidden` to this block, and
    its other callers -- `repair/coordinator.py` and `eval/verification.py` --
    still use it.
    """
    import ast
    import inspect

    tree = ast.parse(inspect.getsource(verify_route))
    imported = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom)
        for alias in node.names
    }
    called = {
        node.func.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    assert "count_claims" not in imported
    assert "count_claims" not in called
    assert "ResolvedClaim" in imported


# --------------------------------------------------------------------------
# `P14-F2` -- the two settings reach the engine, captured at the call
# --------------------------------------------------------------------------
#
# Block `P14-F2`, decision `0111`. `P14-F` ran the engine against two constants
# nobody could change; these two numbers are now the user's. What is asserted
# here is the half that makes the setting mean something: not that the config
# route reports a number, but that the number it reports is the one the engine
# is actually called with.
#
# Captured **at the call** and never inferred from a report. A report that
# looks right is satisfied by a resolver that reads the file and then passes
# the constant anyway, which is precisely the bug worth catching.
#
# `AUTOMATIONAI_DATA_DIR` is NOT redirected here -- `JobStore` caches its
# initialisation and moving the data directory mid-session would leave the
# executor writing into a database whose schema was never created, which is the
# trap `use_the_pinned_engine`'s docstring records. `config_store`'s own
# `resolve_data_dir` is patched instead: it is consulted on every read, it is
# the only thing the settings store uses to find its file, and patching it
# touches nothing the job store can see.


def _engine_call_recorder(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    """Record what `engine_verdicts` passes, and stop before a real engine runs.

    `run_property` records and then raises `EngineUnavailable`, which
    `engine_verdicts` absorbs by design (`0109` decision 8) -- so the job still
    succeeds, the report is byte for byte what 2.0.0 produced, and no engine
    binary is needed. That is what keeps this test off the `windows_engine`
    gate while still driving the real call site.
    """
    seen: dict[str, Any] = {}
    real_models_for_claims = verify_route.models_for_claims

    def recording_models_for_claims(*args: Any, **kwargs: Any) -> Any:
        seen["scan_time_ms"] = kwargs.get("scan_time_ms")
        return real_models_for_claims(*args, **kwargs)

    async def recording_run_property(*args: Any, **kwargs: Any) -> Any:
        seen["timeout_seconds"] = kwargs.get("timeout_seconds")
        raise verify_route.EngineUnavailable("recorded, not run")

    monkeypatch.setattr(
        verify_route, "models_for_claims", recording_models_for_claims
    )
    monkeypatch.setattr(verify_route, "run_property", recording_run_property)
    return seen


def test_the_verification_settings_reach_the_engine_at_the_call(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """**E5.** With nothing saved the engine gets the constants; with values
    saved it gets those, and the change takes effect with no restart.

    The two runs happen in **one process** with a write between them, which is
    what proves the file is read per job rather than at import. A restart
    between them would prove nothing an import-time read would not also pass.

    Both defaults are asserted against the constants imported from `smv.py`
    rather than against literals, because `0111` decision 5 says neither moves
    in this block and a test spelling `600` would go on passing if one did.
    """
    monkeypatch.setattr(config_store, "resolve_data_dir", lambda: tmp_path)
    write_requirements(approved_with_formal_properties())
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED, GENERATED),
        verification=FakeProvider(VERIFIED, VERIFIED),
    )

    with TestClient(app) as client:
        seen = _engine_call_recorder(monkeypatch)

        # Nothing saved: the measured constants, argument for argument.
        a_verification(client, a_generation(client))
        assert seen == {
            "scan_time_ms": DEFAULT_SCAN_TIME_MS,
            "timeout_seconds": DEFAULT_ENGINE_TIMEOUT_SECONDS,
        }

        # Saved between the two checks, in the same running process.
        write_verification_config(
            VerificationConfigFile(verification_timeout_seconds=42, scan_time_ms=25)
        )

        seen.clear()
        report = a_verification(client, a_generation(client))
        assert seen == {"scan_time_ms": 25, "timeout_seconds": 42}

    # And the job still completed with 2.0.0's report, because an absent engine
    # is a reported path and never a failed job (`0109` decision 8).
    assert [item["producer"] for item in report["items"]] == ["agent", "agent"]


def test_saved_settings_the_route_could_not_produce_do_not_reach_the_engine(
    verify_env: GraphStore, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """**E5's other direction.** A non-positive saved value is ignored.

    `gt=0` on the request means the route cannot write this, so it can only
    arrive by a hand-edited file or an older build. The engine must then get
    the documented constant and never a zero timeout, which would make every
    check unverifiable for a reason no user could see.
    """
    monkeypatch.setattr(config_store, "resolve_data_dir", lambda: tmp_path)
    write_verification_config(
        VerificationConfigFile(verification_timeout_seconds=0, scan_time_ms=0)
    )
    write_requirements(approved_with_formal_properties())
    use_providers(
        monkeypatch,
        generation=FakeProvider(GENERATED),
        verification=FakeProvider(VERIFIED),
    )

    with TestClient(app) as client:
        seen = _engine_call_recorder(monkeypatch)
        a_verification(client, a_generation(client))

    assert seen == {
        "scan_time_ms": DEFAULT_SCAN_TIME_MS,
        "timeout_seconds": DEFAULT_ENGINE_TIMEOUT_SECONDS,
    }
