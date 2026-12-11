"""The repair trace's address, and the reader `read_trace` never had.

Block `P13-H2`, decisions `0102` and `0103`. What this module pins is not
"a route exists": it is that **the product can now read a repair trace at
all**. Before this block `backend.app.repair.store.read_trace` had zero
product callers -- a sweep found it only in its own module's definition and
`__all__`, and in `test_repair.py` -- while `write_trace` *was* called, from
the generation job. So the product wrote a trace on every repaired generation
and nothing in it could show one. That is `P13-H`'s producerless surface one
document over, and `0097` decision 1 named the gap when it left it:
*"`P13-H` adds the fetch address when it builds repair-iteration visibility."*

**Four answers, told apart by code and not by status** -- amended at `P13-H3`
under `0104`, not weakened. This module shipped with two refusals because
`0103` decision 3 proved the third unreachable: `GET /verify/{job_id}/result`
can draw it because `result_ref` proves a report was produced, while this
trace had no witness by design (`repair.store.write_trace` returns no ref, so
that no row advertises what no address resolves) and `JobModel` carries one
reference field already spent on the `GeneratedCode`.

**`0104` decision 2 does not overturn that reasoning -- it gives the machine
what the reasoning said was missing.** The witness is the trace FILE, not the
row: `repair.store.mark_loop_started` writes a placeholder before the loop
runs, so no file, a placeholder and a valid trace are three distinguishable
states where there had been two. The row is still not the witness, which
remains true and is still asserted below. `ERR_REPAIR_TRACE_INCOMPLETE` is
the third refusal that unlocks, and `ERR_REPAIR_TRACE_UNREADABLE` closes the
`500` `0103` decision 3 left standing for a stored file that will not parse.

**No live model call happens here, and no repair loop runs.** Every trace is
written to the store directly, which is what keeps this file on the path CI
runs. Whether the loop *helps* is `P13-L`'s question, not this module's.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path

import jsonschema
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

from backend.app.jobs import JobModel, job_store
from backend.app.main import app
from backend.app.repair.models import (
    RepairEdit,
    RepairFailure,
    RepairIteration,
    RepairTrace,
    TerminationReason,
)
from backend.app.repair.store import (
    LOOP_STARTED_KEY,
    mark_loop_started,
    read_trace,
    trace_path,
    write_trace,
)
from backend.app.routes import generate as generate_route
from backend.app.verification.models import (
    Counterexample,
    CounterexampleAssignment,
    CounterexampleState,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
HEADERS = {"Authorization": "Bearer test-token"}


def repair_path_for(job_id: str) -> str:
    """The address under test, built the way the page builds it."""
    return f"/generate/{job_id}/repair"


def a_trace(job_id: str) -> RepairTrace:
    """A populated trace, not a skeleton.

    Every field the page draws is filled, including the three `0097`
    decision 2 makes load-bearing -- `warnings`, `unknown_req_ids` and
    `identical_to_previous`. A trace with empty collections would validate
    against the schema while proving nothing about whether the page can read
    a real one.

    **`P14-I` adds the fourth and fifth**: a `counterexample` on the failure,
    which is the only record on the machine of a proof that drove a repair
    (`0115` decision 5), and `unverifiable` with its id list, which is the
    verdict only the engine produces. Both are populated here rather than left
    to a default, because the round trip in both directions below is only as
    strong as what this fixture actually carries -- the gap `F6` found in the
    schema comparison was invisible for exactly that reason.
    """
    return RepairTrace(
        job_id=job_id,
        termination=TerminationReason.CAP,
        reason="",
        max_iterations=2,
        deadline_seconds=120.0,
        agent_calls=5,
        seconds=41.5,
        iterations=(
            RepairIteration(
                index=0,
                answer_summary="Stop the pump on the high-level alarm.",
                edits=(
                    RepairEdit(
                        member_path="PlantLine/FB_Pump",
                        block_kind="body",
                        rationale="Added the alarm branch.",
                    ),
                ),
                total=2,
                passed=1,
                failed=1,
                unknown=0,
                failures=(
                    RepairFailure(
                        req_id="REQ-002",
                        requirement="Run reports whether the motor started.",
                        file="PlantLine/FB_Pump.TcPOU",
                        start_line=12,
                        end_line=18,
                        notes=(
                            "No assignment to Run was found. The verification "
                            "agent answered \"fail\"; the engine refuted the "
                            "formal property, and the refuting run is carried "
                            "on this item."
                        ),
                        snippet="IF bStart THEN",
                        counterexample=Counterexample(
                            engine="NuSMV.exe",
                            property="AG (bStart -> AF Run)",
                            states=(
                                CounterexampleState(
                                    assignments=(
                                        CounterexampleAssignment(
                                            symbol="PlantLine.FB_Pump.bStart",
                                            value="TRUE",
                                        ),
                                        # The same symbol twice in one state:
                                        # one name per write in a scan, which
                                        # 0110 decision 5 forbids a consumer
                                        # to collapse. A fixture that carried
                                        # it once could not tell a faithful
                                        # round trip from a de-duplicating one.
                                        CounterexampleAssignment(
                                            symbol="PlantLine.FB_Pump.Run",
                                            value="FALSE",
                                        ),
                                        CounterexampleAssignment(
                                            symbol="PlantLine.FB_Pump.Run",
                                            value="TRUE",
                                        ),
                                    )
                                ),
                            ),
                        ),
                    ),
                ),
                seconds=20.0,
            ),
            RepairIteration(
                index=1,
                answer_summary="Stop the pump on the high-level alarm.",
                total=2,
                passed=1,
                failed=1,
                unknown=1,
                unverifiable=1,
                unknown_req_ids=("REQ-003",),
                unverifiable_req_ids=("REQ-004",),
                warnings=("A comment in the code was addressed to the assistant.",),
                seconds=21.5,
                identical_to_previous=True,
            ),
        ),
    )


@pytest.fixture
def trace_env(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """A token, and no trace left behind for a later module to trip over."""
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    written: list[str] = []
    try:
        yield None
    finally:
        for job_id in written:  # pragma: no cover - defensive
            trace_path(job_id).unlink(missing_ok=True)


@pytest.fixture
def client(trace_env: None) -> Iterator[TestClient]:
    """An authenticated client with the executor running."""
    with TestClient(app) as test_client:
        test_client.headers.update(HEADERS)
        yield test_client


async def _make_generation_row() -> JobModel:
    return await job_store.create_job_async(generate_route.GENERATE_TASK_NAME)


@pytest.fixture
def generation_job() -> Iterator[JobModel]:
    """A real generation row, minted by the store rather than faked.

    The job id is what keys the trace, and it is minted by the store and never
    caller-supplied -- which is why `repair.store` has no path-containment
    policy to get wrong (`run-block` section 5).
    """
    job = job_store.create_job(generate_route.GENERATE_TASK_NAME)
    try:
        yield job
    finally:
        trace_path(job.id).unlink(missing_ok=True)


# --------------------------------------------------------------------------
# E4 (P13-H3) -- the 200 and the FOUR refusals, one test per outcome
# --------------------------------------------------------------------------


def test_the_stored_trace_comes_back_whole(
    client: TestClient, generation_job: JobModel
) -> None:
    """`0102` decision 2's `200`. The FIRST product read of a repair trace.

    Asserted field by field against what was stored rather than by comparing
    two serialisations, because the point is that every field the page draws
    survives the round trip -- including the three `0097` decision 2 makes
    load-bearing, which a shape check would pass over.
    """
    stored = a_trace(generation_job.id)
    write_trace(generation_job.id, stored.model_dump_json(exclude_none=True))

    response = client.get(repair_path_for(generation_job.id))

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["job_id"] == generation_job.id
    assert body["termination"] == "cap"
    assert body["max_iterations"] == 2
    assert body["deadline_seconds"] == 120.0
    assert body["agent_calls"] == 5
    assert len(body["iterations"]) == 2

    first, second = body["iterations"]
    assert first["index"] == 0
    assert first["edits"][0]["member_path"] == "PlantLine/FB_Pump"
    assert first["failures"][0]["req_id"] == "REQ-002"
    assert first["failures"][0]["snippet"] == "IF bStart THEN"

    # `E4`. The refuting run survives the round trip WHOLE and IN ORDER, with
    # the repeated symbol still repeated: `0110` decision 5 forbids collapsing
    # `assignments`, and a serialiser that keyed them would lose a row here
    # rather than failing anywhere a person would look.
    counterexample = first["failures"][0]["counterexample"]
    assert counterexample["engine"] == "NuSMV.exe"
    assert counterexample["property"] == "AG (bStart -> AF Run)"
    assert [
        (row["symbol"], row["value"])
        for row in counterexample["states"][0]["assignments"]
    ] == [
        ("PlantLine.FB_Pump.bStart", "TRUE"),
        ("PlantLine.FB_Pump.Run", "FALSE"),
        ("PlantLine.FB_Pump.Run", "TRUE"),
    ]
    # **The served form OMITS the key exactly as the stored file does**, since
    # `0127` decision 5 set `response_model_exclude_none=True` on the route --
    # the correction the old form of this pin anticipated when it said
    # "asserted rather than corrected: the route is in `routes/generate.py`,
    # which this block is forbidden to touch". `P14-I` measured the split
    # (served `null` where `repair/{job_id}.json` omits, `0116` decision 3);
    # this assertion now holds `0108` decision 6's *omitted rather than sent
    # as null* at BOTH addresses, and fails if the flag is ever removed.
    assert "loop_start" not in counterexample
    assert first["failures"][0]["counterexample"] is not None
    stored_json = json.loads(a_trace("job-1234abcd").model_dump_json(exclude_none=True))
    stored_failure = stored_json["iterations"][0]["failures"][0]
    assert "loop_start" not in stored_failure["counterexample"]

    # The three that exist so a person can see what the model never was told
    # (`0097` decision 2, extended to `unverifiable` by `0115` decision 4),
    # and the flag that exists instead of a fifth termination reason
    # (`0097` decision 6).
    assert second["unverifiable"] == 1
    assert second["unverifiable_req_ids"] == ["REQ-004"]
    assert second["unknown_req_ids"] == ["REQ-003"]
    assert second["warnings"] == [
        "A comment in the code was addressed to the assistant."
    ]
    assert second["identical_to_previous"] is True


def test_an_unknown_job_is_refused_with_the_code_the_family_already_uses(
    client: TestClient,
) -> None:
    """`0103` decision 3: `ERR_GENERATE_JOB_NOT_FOUND` is REUSED, not coined.

    `0035` decision 5's rule as `routes/generate.py` already applies it to the
    diff and apply endpoints: literally the same job lookup on the same job
    type raised from the same module, so a client switching on the code should
    see what it already sees from `/generate/{job_id}/result`.
    """
    response = client.get(repair_path_for("job-doesnotexist"))

    assert response.status_code == 404
    assert response.json()["code"] == generate_route.ERR_JOB_NOT_FOUND


def test_a_job_of_another_kind_does_not_resolve_here(client: TestClient) -> None:
    """An ingest job's id must not answer at a generation address.

    The lookup filters on `type` exactly as the three endpoints beside it do.
    Without it the route would read a trace keyed by an id this family never
    minted, and report it as that job's repair history.
    """
    other = job_store.create_job("ingest")

    response = client.get(repair_path_for(other.id))

    assert response.status_code == 404
    assert response.json()["code"] == generate_route.ERR_JOB_NOT_FOUND


def test_a_job_whose_loop_never_ran_is_refused_as_an_ordinary_state(
    client: TestClient, generation_job: JobModel
) -> None:
    """`0102` decision 2's second refusal, and **the ordinary case**.

    The loop is off unless `AUTOMATIONAI_REPAIR_ENABLED` is set (`0097`
    decision 6a), so a generation that ran without it writes no trace and
    almost every reader meets this first. `E2` is why it is told apart from
    the refusal above **by code and not by status** -- both are `404`s
    (`0032` decision 1) -- so the page can draw one as an ordinary state and
    the other as a mistake.
    """
    assert not trace_path(generation_job.id).exists()

    response = client.get(repair_path_for(generation_job.id))

    assert response.status_code == 404
    assert response.json()["code"] == generate_route.ERR_REPAIR_TRACE_NOT_FOUND


def test_a_loop_that_ran_and_lost_its_trace_is_refused_as_incomplete(
    client: TestClient, generation_job: JobModel
) -> None:
    """`P13-H3` `E4`, **the third refusal** -- `0102` decision 2's, reachable.

    A placeholder on disk and no trace over it is exactly what a generation
    leaves behind when the loop ran and `write_trace` raised: `generate_task`
    swallows that `OSError` on `0097` decision 6's safety property, so the job
    still succeeds and the trace is simply gone.

    Before `0104` this same on-disk state answered
    `ERR_REPAIR_TRACE_NOT_FOUND` -- *the loop did not run for it* -- which was
    the untruth this row exists to remove.
    """
    mark_loop_started(generation_job.id)

    response = client.get(repair_path_for(generation_job.id))

    assert response.status_code == 404
    assert response.json()["code"] == generate_route.ERR_REPAIR_TRACE_INCOMPLETE


def test_a_stored_file_that_will_not_parse_is_refused_by_name(
    client: TestClient, generation_job: JobModel
) -> None:
    """`P13-H3` `E4`, `0103` decision 3's open case, settled.

    `500` is `unhandled_exception_handler`'s envelope -- the code the product
    emits when it did *not* see the failure coming -- and this is a refusal the
    route makes deliberately, by name. That is `routes/requirements.py`'s own
    reasoning for `ERR_REQUIREMENTS_UNREADABLE`, applied one address over.
    """
    path = trace_path(generation_job.id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("{ not json at all", encoding="utf-8")

    response = client.get(repair_path_for(generation_job.id))

    assert response.status_code == 404
    assert response.json()["code"] == generate_route.ERR_REPAIR_TRACE_UNREADABLE


def test_a_json_object_that_is_not_a_trace_is_refused_the_same_way(
    client: TestClient, generation_job: JobModel
) -> None:
    """The other half of unreadable: it parses, and it is not a trace.

    Two different exceptions -- `ValueError` from `json` and `ValidationError`
    from the model -- reaching one code, because to a reader they are one
    thing: bytes are stored and this address cannot read them. Without this
    test the second path would be an unhandled `ValidationError` and a `500`.
    """
    write_trace(generation_job.id, json.dumps({"termination": "not-a-reason"}))

    response = client.get(repair_path_for(generation_job.id))

    assert response.status_code == 404
    assert response.json()["code"] == generate_route.ERR_REPAIR_TRACE_UNREADABLE


def test_the_four_refusals_are_distinguishable(
    client: TestClient, generation_job: JobModel
) -> None:
    """`E2`, stated as the property rather than left implied by four tests.

    All four are `404`. If any two ever collapse onto one code the page cannot
    tell "the loop did not run" -- which is fine -- from "you used the wrong
    id", which is not, nor either of those from "it ran and the record is
    gone", which is the distinction this block exists to draw. **No status
    check anywhere would notice**, which is why the property is asserted and
    not inferred.
    """
    codes = [client.get(repair_path_for("job-doesnotexist")).json()["code"]]
    codes.append(client.get(repair_path_for(generation_job.id)).json()["code"])

    mark_loop_started(generation_job.id)
    codes.append(client.get(repair_path_for(generation_job.id)).json()["code"])

    trace_path(generation_job.id).write_text("{ not json", encoding="utf-8")
    codes.append(client.get(repair_path_for(generation_job.id)).json()["code"])

    assert len(set(codes)) == 4, codes


#: Verbs that open an instruction. Matched only where a SENTENCE begins,
#: which is the whole subtlety: this module's own first draft scanned for the
#: bare substring `"run "` and failed on *"the loop did not run for it"* -- a
#: statement of fact carrying a past-tense verb. An imperative in these
#: messages always opens a sentence (`"Run the generation again."`,
#: `"Poll /jobs/{job_id} until it succeeds."`), and nothing else does.
IMPERATIVE_OPENERS = frozenset(
    {
        "add",
        "ask",
        "check",
        "confirm",
        "contact",
        "enter",
        "fetch",
        "open",
        "paste",
        "poll",
        "press",
        "remove",
        "restart",
        "run",
        "set",
        "start",
        "try",
        "turn",
        "use",
        "wait",
    }
)


def opens_with_an_instruction(message: str) -> bool:
    """Does any sentence of this message tell the reader to do something?"""
    return any(
        sentence.split()[0].lower().strip(",") in IMPERATIVE_OPENERS
        for sentence in message.split(". ")
        if sentence.split()
    )


def test_the_refusal_message_carries_the_fact_and_not_the_action(
    client: TestClient, generation_job: JobModel
) -> None:
    """`0102` decision 5, the finding `P13-H`'s drill produced.

    `app.js`'s `explainCode` composes a code's displayed text as
    *sentence(backend message) + sentence(ERROR_HELP sentence)*, so a backend
    message that carries ADVICE reaches the reader as the same instruction
    twice. No JS runner exists here (`0018` constraint 3) and no unit test can
    see the composed string, so what is pinned instead is the property that
    makes it safe: the backend states what is true, and names no remedy.

    The positive control is not decoration. A checker of this shape passes
    trivially if it is subtly wrong, and a test that cannot fail is the
    worst-kind-of-green `0077` decision 2 names -- so the sentence the product
    deliberately does NOT send is run through it too.
    """
    message = client.get(repair_path_for(generation_job.id)).json()["message"]

    assert generation_job.id in message
    assert not opens_with_an_instruction(message), message

    # The control: the same fact written as advice, which is what this route
    # must not send and what the checker must be able to see.
    assert opens_with_an_instruction(
        f"No repair trace is stored for generation job {generation_job.id}. "
        "Set AUTOMATIONAI_REPAIR_ENABLED and generate again."
    )


# --------------------------------------------------------------------------
# E5 -- protection is inherited, not added (F8)
# --------------------------------------------------------------------------


def test_a_token_less_request_is_refused(
    trace_env: None, generation_job: JobModel
) -> None:
    """`E5`. The new operation joins the EXISTING generate router, which
    `main.py` already mounts behind `protected_dependency`, so it inherits
    protection with no mount and no allowlist edit. `main.py` is byte-unchanged
    by this block and this is the assertion that makes that a property rather
    than an observation.
    """
    write_trace(generation_job.id, a_trace(generation_job.id).model_dump_json())

    with TestClient(app) as unauthenticated:
        response = unauthenticated.get(repair_path_for(generation_job.id))

    assert response.status_code == 401


# --------------------------------------------------------------------------
# E4 -- the schema and the model agree, both directions
# --------------------------------------------------------------------------


def _registry() -> Registry:
    """Every contract schema, addressable by file name and by `./name`."""
    resources = []
    for path in sorted(SCHEMAS_DIR.glob("*.json")):
        resource = Resource.from_contents(
            json.loads(path.read_text(encoding="utf-8")),
            default_specification=DRAFT7,
        )
        resources.append((path.name, resource))
        resources.append((f"./{path.name}", resource))
    return Registry().with_resources(resources)


def test_the_trace_validates_against_its_contract_schema() -> None:
    """`E4`, first direction: a POPULATED trace validates.

    The **serialised** form, not `model_dump()`: the models declare their
    collections as tuples, and `jsonschema` reads a Python tuple as neither an
    array nor an object. What travels the wire is JSON, and that is what the
    schema governs.

    `RepairTrace.schema.json` mirrors `backend.app.repair.models.RepairTrace`,
    and the direction of authority is fixed: **the model is not edited to fit
    the schema** (`0102`'s halt condition). If they disagree, the schema is
    wrong.
    """
    schema = json.loads(
        (SCHEMAS_DIR / "RepairTrace.schema.json").read_text(encoding="utf-8")
    )
    payload = json.loads(a_trace("job-1234abcd").model_dump_json(exclude_none=True))

    jsonschema.Draft7Validator(schema, registry=_registry()).validate(payload)


def test_the_SERVED_document_validates_against_the_schema_it_declares(
    client: TestClient, generation_job: JobModel
) -> None:
    """`E4`. The bytes that leave the machine, not only the ones on disk.

    The test above this one validates `model_dump_json(exclude_none=True)` --
    the STORED form -- and that is what `write_trace` writes. When `P14-I`
    wrote this test, the served form differed: FastAPI serialised the response
    model with nulls included, and this assertion is what found the split
    (`0116` decision 3). `0127` decision 5 closed it --
    `response_model_exclude_none=True` on the route -- and the schema's two
    null branches were tightened back in the same commit, so the validation
    below now runs against a schema that REFUSES a null where the old one
    admitted it.

    The null walk is the second half of the pin: a schema member that admits
    only `"object"` still passes an absent key, so validation alone would keep
    passing if the flag were removed AND the schema loosened together. Walking
    the real response body for any `null` anywhere fails on the flag's removal
    alone -- the served document must carry no null the stored file omits.
    """
    stored = a_trace(generation_job.id)
    write_trace(generation_job.id, stored.model_dump_json(exclude_none=True))

    response = client.get(repair_path_for(generation_job.id))
    assert response.status_code == 200, response.text

    schema = json.loads(
        (SCHEMAS_DIR / "RepairTrace.schema.json").read_text(encoding="utf-8")
    )
    body = response.json()
    jsonschema.Draft7Validator(schema, registry=_registry()).validate(body)

    def nulls_in(node: object, path: str = "$") -> list[str]:
        if node is None:
            return [path]
        if isinstance(node, dict):
            return [
                found
                for key, value in node.items()
                for found in nulls_in(value, f"{path}.{key}")
            ]
        if isinstance(node, list):
            return [
                found
                for index, value in enumerate(node)
                for found in nulls_in(value, f"{path}[{index}]")
            ]
        return []

    assert nulls_in(body) == []


def test_the_schema_refuses_a_trace_carrying_an_unexpected_key() -> None:
    """`E4`, second direction.

    A schema that validates everything proves nothing. `additionalProperties:
    false` at every level is what makes the first direction an assertion, and
    it mirrors `model_config = ConfigDict(extra="forbid")` on every model in
    `repair/models.py`.
    """
    schema = json.loads(
        (SCHEMAS_DIR / "RepairTrace.schema.json").read_text(encoding="utf-8")
    )
    payload = json.loads(a_trace("job-1234abcd").model_dump_json(exclude_none=True))
    validator = jsonschema.Draft7Validator(schema, registry=_registry())

    with pytest.raises(jsonschema.ValidationError):
        validator.validate({**payload, "unexpected": 1})

    nested = json.loads(json.dumps(payload))
    nested["iterations"][0]["unexpected"] = 1
    with pytest.raises(jsonschema.ValidationError):
        validator.validate(nested)

    # `E4`, at the level `F6` found uncovered. `additionalProperties: false`
    # was declared on the failure shape all along and nothing exercised it, so
    # the refusal is asserted at the failure level and inside the run it now
    # carries -- the two levels this block adds a field to.
    for pointer in (
        ("iterations", 0, "failures", 0),
        ("iterations", 0, "failures", 0, "counterexample"),
        ("iterations", 0, "failures", 0, "counterexample", "states", 0),
        (
            "iterations",
            0,
            "failures",
            0,
            "counterexample",
            "states",
            0,
            "assignments",
            0,
        ),
    ):
        deeper = json.loads(json.dumps(payload))
        node = deeper
        for step in pointer:
            node = node[step]
        node["unexpected"] = 1
        with pytest.raises(jsonschema.ValidationError):
            validator.validate(deeper)


def test_every_termination_reason_the_machine_has_is_in_the_schema() -> None:
    """The enum cannot drift. A reason the loop can terminate with and the
    schema does not declare would make a real trace fail to validate -- and
    the loop has exactly one place that would surface, which is a customer's
    page refusing to draw a run that completed."""
    schema = json.loads(
        (SCHEMAS_DIR / "RepairTrace.schema.json").read_text(encoding="utf-8")
    )

    assert set(schema["properties"]["termination"]["enum"]) == {
        reason.value for reason in TerminationReason
    }


# --------------------------------------------------------------------------
# E6 (P13-H3) -- where the witness lives, and where it deliberately does not
# --------------------------------------------------------------------------
#
# This section REPLACES the `0103` decision 3 banner that stood here, which
# shipped one test:
#
#     test_the_row_cannot_witness_a_trace_which_is_why_there_are_two_refusals
#
# `0104` decision 4 is why it was rewritten rather than left passing. Its two
# assertions fire only for a witness that is a second `*_ref` field on the job
# row -- and under `0104` decision 2's design, and equally under both designs
# decision 3 declined, writing a trace still leaves `result_ref` untouched and
# still leaves exactly one `_ref`-suffixed field. **It stayed green while its own
# docstring went false**, which `P13-H3`'s row had called this block's starting
# gun. It was not one. A test whose docstring asserts a reason nobody relies on
# any more reads as a live control and is one -- `0026` decision 8's failure in
# its mirror image, a control in the MACHINE whose stated purpose has expired.
#
# What survives the rewrite is the half that is still true and still worth
# holding: **the job row is not the witness.** What is added is the half that
# is new: **the file is.**


def test_the_witness_is_the_file_and_the_job_row_is_still_not(
    generation_job: JobModel,
) -> None:
    """`0104` decisions 2 and 4, held against the machine rather than asserted.

    The first two assertions are `0103` decision 3's, unchanged in substance:
    writing a trace changes **nothing** on the row, and `JobModel` still carries
    exactly one reference field, already spent on the `GeneratedCode`. That was
    never the thing `0104` overturned -- `0104` decision 3 declined a `JobModel`
    field explicitly, on `contracts/schemas/Job.schema.json`'s
    `additionalProperties: false`.

    The rest is the new truth: the three on-disk states are distinguishable
    **from the file alone**, which is what makes the third refusal reachable.

    **If the row ever grows a second `_ref` field, this fails** -- and that is
    now a warning that a declined design landed, not a starting gun.
    """
    before = job_store.get_job(generation_job.id)
    assert before is not None
    assert before.result_ref is None

    # 1. Nothing written: the loop never ran.
    assert not trace_path(generation_job.id).exists()

    # 2. The witness, written before the loop runs.
    mark_loop_started(generation_job.id)
    assert trace_path(generation_job.id).exists()
    assert LOOP_STARTED_KEY in read_trace(generation_job.id)

    # 3. The real trace, over the top of it. Same path, same producer.
    write_trace(generation_job.id, a_trace(generation_job.id).model_dump_json())
    stored = read_trace(generation_job.id)
    assert LOOP_STARTED_KEY not in stored
    assert RepairTrace.model_validate(stored).job_id == generation_job.id

    # And the row is untouched by all three, which is the half of `0103`
    # decision 3 that `0104` did NOT overturn.
    after = job_store.get_job(generation_job.id)
    assert after is not None
    assert after.result_ref == before.result_ref
    assert [
        name for name in JobModel.model_fields if name.endswith("_ref")
    ] == ["result_ref"]


def test_the_placeholder_reads_back_as_a_dict_rather_than_raising(
    generation_job: JobModel,
) -> None:
    """`E1`. The placeholder is a JSON **object**, and that is load-bearing.

    `read_trace` raises `ValueError` for anything that is not one, and the
    route reports that as `ERR_REPAIR_TRACE_UNREADABLE`. A placeholder written
    as a bare string or a list would therefore reach the reader as *stored and
    unreadable* instead of *the loop ran and the record is gone* -- true of the
    bytes, false about the world. The store writes bytes; **the route decides
    what a shape means** (`0104` decision 2).
    """
    path = mark_loop_started(generation_job.id)

    assert path == trace_path(generation_job.id)
    assert read_trace(generation_job.id) == {LOOP_STARTED_KEY: True}


def test_validation_refuses_the_placeholder_with_nothing_written_to_make_it_so(
    generation_job: JobModel,
) -> None:
    """`E2`. The discriminator is FREE, which is why this design is cheap.

    `RepairTrace` carries `model_config = ConfigDict(extra="forbid")`, so an
    object holding a key it does not declare is already rejected. Nothing in
    `repair/models.py` was written for this block -- and that file is on
    `P13-H3`'s forbidden list precisely because editing it would undo the
    property being asserted here.

    The route relies on this the other way round: it checks the discriminator
    **before** validating, because a placeholder failing validation would
    otherwise be reported as unreadable.
    """
    mark_loop_started(generation_job.id)
    placeholder = read_trace(generation_job.id)

    with pytest.raises(ValidationError):
        RepairTrace.model_validate(placeholder)

    assert RepairTrace.model_config["extra"] == "forbid"
    assert LOOP_STARTED_KEY not in RepairTrace.model_fields
