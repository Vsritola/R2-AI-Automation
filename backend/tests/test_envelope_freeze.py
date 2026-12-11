"""Pins for the HTTP envelope freeze.

Frozen with `docs/decisions/0026-http-envelope-freeze.md`. Every test here names
the numbered decision it pins, so an edit to `contracts/**` that no decision
authorises fails against a test that cites the record.

The five journey routes are still stubs at the freeze commit, so a *live-route*
test against them cannot pin anything -- `P1-B` proved the two existing
`/graph/*` contract tests iterate over empty arrays and pass while asserting
nothing. These pins therefore use the schema-level non-empty round-trip pattern
established at `test_models_contract_parity.py:273-305`: a real populated
payload validated against the contract, no live route required. They stay valid
after `P1-F` wires the store.
"""

import ast
import inspect
import json
import os
import re
from pathlib import Path
from typing import Any, TypeAlias, get_args

import jsonschema
import pytest
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from pydantic import BaseModel, ValidationError
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

from backend.app.errors import APIException, ErrorEnvelope
from backend.app.executor import ERR_JOB_TERMINAL
from backend.app.graph.store import GraphQuery, SubgraphRequest
from backend.app.graph.store import GraphResult as StoreGraphResult
from backend.app.routes.config import (
    LlmConfigRequest,
    LlmConfigView,
    MysqlConfigRequest,
    MysqlConfigView,
    RagConfigRequest,
    RagConfigView,
    RlmConfigRequest,
    RlmConfigView,
    RulesConfigRequest,
    RulesConfigView,
    VerificationConfigRequest,
    VerificationConfigView,
)
from backend.app.routes.manuals import (
    ManualDetailView,
    ManualIngestRequest,
    ManualIngestResult,
    ManualListView,
)
from backend.app.rlm.models import RlmQueryRequest, RlmQueryResponse
from backend.app.routes.context import ContextPreviewRequest
from backend.app.routes.generate import ApplyRequest
from backend.app.repair.models import RepairTrace
from backend.app.routes.ingest import IngestRequest
from backend.app.routes.requirements import (
    RequirementsExtractRequest,
    RequirementsFormalizeRequest,
)
from backend.app.routes.sitl import (
    ERR_SITL_CASES_DUPLICATE_ID,
    ERR_SITL_CASES_RUN_IN_PROGRESS,
    SitlCasesGenerateRequest,
    SitlDeployRequest,
    SitlReplayRequest,
    SitlExpectation,
    SitlObservation,
    SitlResult,
    SitlRunRequest,
    SitlRunResult,
    SitlSetupWrite,
    SitlStimulusStep,
    SitlTestCase,
)
from backend.app.routes.source import SourceWindowRequest
from backend.app.sitl.case_store import stored_form
from backend.app.sitl.cases import SitlCaseSet
from backend.app.routes.verify import (
    ERR_VERIFY_JOB_NOT_FOUND,
    ERR_VERIFY_REPORT_NOT_READY,
    ERR_VERIFY_REPORT_UNREADABLE,
    ERR_VERIFY_RESULT_MISSING,
    Counterexample,
    CounterexampleAssignment,
    CounterexampleState,
    VerificationEvidence,
    VerificationItem,
    VerificationReport,
    VerificationSpan,
    VerificationSummary,
    VerifyRequest,
)
from backend.app.sitl.deploy import SitlDeployResult
from backend.app.sitl.interlock import SitlConfigRequest, SitlConfigView
from backend.app.sitl.replay import ReplayMapping, SitlReplayResult
from backend.app.sitl.replay_store import ReplayConfigRequest, ReplayConfigView
from backend.app.sitl.preflight import SitlPreflightReport, SitlPreflightRequest
from backend.app.version import API_VERSION
from backend.app.graph.models import (
    CONFIDENCE_EXACT,
    CONFIDENCE_NORMALIZED,
    Domain,
    EdgeKind,
    EvidenceRef,
    GraphEdge,
    GraphNode,
    NetworkDetails,
    NetworkDirection,
    NetworkProtocol,
    NodeKind,
    Span,
)
from backend.app.main import app, job_executor

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
OPENAPI_PATH = REPO_ROOT / "contracts" / "openapi.json"

# The five schemas decision 0026 §5 excludes from the freeze and keeps on disk.
#
# **`VerificationReport.schema.json` stopped being unreferenced at `0087`.** It
# is now the declared `200` of `GET /verify/{job_id}/result`, and it has a model
# in the machine for the first time. It stays in this list because the property
# the list pins is "parked on disk and named by the validity check", which is
# still true of it and still worth a tripwire; what changed is recorded in
# `0087` decision 3, and the round-trip pin at the end of this file is what
# holds the file and its new model to each other.
#
# **`Requirement.schema.json` stopped being unreferenced at `0101`.** It had
# been registered in `components.schemas` with nothing pointing at it since the
# freeze; `RequirementSet.schema.json` is its first consumer, which is what
# makes `0101` decision 3 a growth of the declared surface rather than an
# addition beside it. It stays in this list for the same reason
# `VerificationReport.schema.json` did: the property the list pins is "parked
# on disk and named by the validity check", which is still true of it. What
# changed is recorded in `0101` decision 3, and the round-trip pin in
# `test_requirements_route.py` is what holds the file and its model together.
#
# **`SitlTestCase.schema.json` and `SitlResult.schema.json` stopped being
# unreferenced at `0131`** (`0130` decision 2, block `P16-A`).
# `SitlRunRequest.schema.json` `$ref`s the first for each entry of `cases`
# and `SitlRunResult.schema.json` `$ref`s the second for each entry of
# `results` -- both as FILES, which is why those two are hand-written -- and
# each has a model in the machine for the first time
# (`backend/app/routes/sitl.py`). Both stay in this list for the reason the
# two above did: the property the list pins is "parked on disk and named by
# the validity check", which is still true of each, and both are still
# PRODUCERLESS -- `P16-E` and `P16-G` build the producers, and the record
# says which. Third instance, same treatment; the two round-trip pins at the
# end of this file hold each file to its model.
#
# **`SitlTestCase.schema.json` gained its PRODUCER at `P16-E`** (`0142`
# decision 5): `SitlCaseSet.schema.json` `$ref`s it for each entry of
# `cases`, the drafting task writes such a set to the store, and the four
# models moved to `backend/app/sitl/cases.py` where the drafter that builds
# them lives. `SitlResult.schema.json`'s producer is still `P16-G`'s. BOTH
# stay in this list, fourth instance and same treatment: the property the
# list pins is *parked on disk and named by the validity check*, which is
# still true of each, and the three round-trip pins at the end of this file
# hold each file to its model.
DORMANT_SCHEMA_FILES = [
    "Requirement.schema.json",
    "VerificationReport.schema.json",
    "SitlTestCase.schema.json",
    "SitlResult.schema.json",
    "TraceabilityMatrix.schema.json",
]


def load_schema(filename: str) -> dict[str, Any]:
    """Load a JSON Schema file from contracts/schemas by filename."""
    with open(SCHEMAS_DIR / filename, encoding="utf-8") as f:
        result: dict[str, Any] = json.load(f)
        return result


def _schema_registry() -> Registry:
    """Registry resolving GraphResult's cross-file `$ref`s to the sibling files.

    `GraphResult.schema.json` is the first schema in `contracts/schemas/` to
    `$ref` another file (decision 0026 §1). Its refs are relative
    (`./GraphNode.schema.json`), and with no `$id` on the referring schema the
    base URI is empty, so the relative ref normalises to the bare filename --
    which is the key each resource is registered under here.
    """
    resources = []
    for path in sorted(SCHEMAS_DIR.glob("*.json")):
        contents = json.loads(path.read_text(encoding="utf-8"))
        resource = Resource.from_contents(contents, default_specification=DRAFT7)
        resources.append((path.name, resource))
        resources.append((f"./{path.name}", resource))
    return Registry().with_resources(resources)


GRAPH_RESULT_SCHEMA = load_schema("GraphResult.schema.json")
CONTEXT_BUNDLE_SCHEMA = load_schema("ContextBundle.schema.json")
EDGE_SCHEMA = load_schema("GraphEdge.schema.json")
ERROR_ENVELOPE_SCHEMA = load_schema("ErrorEnvelope.schema.json")
REGISTRY = _schema_registry()


def graph_result_validator() -> jsonschema.Draft7Validator:
    """A validator for GraphResult with its cross-file refs resolvable."""
    return jsonschema.Draft7Validator(GRAPH_RESULT_SCHEMA, registry=REGISTRY)


def valid_node() -> GraphNode:
    """A real, fully populated node built through the frozen model."""
    return GraphNode(
        id="plc:pou:fb_pump",
        kind=NodeKind.POU,
        name="FB_Pump",
        domain=Domain.PLC,
        project="PlcProjectA",
        file="POUs/FB_Pump.TcPOU",
        span=Span(start_line=1, start_col=0, end_line=40, end_col=0),
        attrs={},
    )


def valid_edge() -> GraphEdge:
    """A real, fully populated edge built through the frozen model."""
    return GraphEdge(
        src="plc:pou:fb_pump",
        dst="plc:method:fb_pump.run",
        kind=EdgeKind.DECLARES,
        confidence=CONFIDENCE_EXACT,
        evidence=[
            EvidenceRef(
                file="POUs/FB_Pump.TcPOU",
                span=Span(start_line=12, start_col=4, end_line=12, end_col=20),
            )
        ],
    )


def non_empty_graph_result() -> dict[str, Any]:
    """The wrapper payload `/graph/query` and `/graph/subgraph` will return.

    `truncated` is present because decision `0027` decision 1 made it
    required, amending `0026` decision 1. That edit is authorised by the
    record itself rather than made to force this block's own change through
    -- the collision it settles is what this helper failed to catch, since
    it hand-builds a payload instead of dumping a real `store.GraphResult`.
    See `test_a_real_store_graph_result_validates` below, the pin `0026`
    lacked.
    """
    return {
        "nodes": [valid_node().model_dump(mode="json", exclude_none=True)],
        "edges": [valid_edge().model_dump(mode="json", exclude_none=True)],
        "truncated": False,
    }


# --------------------------------------------------------------------------
# Decision 1 -- the {nodes, edges} wrapper
# --------------------------------------------------------------------------


def test_graph_result_accepts_a_non_empty_payload() -> None:
    """0026 decision 1: a real populated wrapper validates.

    This is the pin an empty-array route test cannot be: both `nodes` and
    `edges` carry a real model-built instance.
    """
    payload = non_empty_graph_result()
    assert payload["nodes"] and payload["edges"], "the pin must not be vacuous"
    graph_result_validator().validate(payload)


def test_graph_result_requires_both_keys() -> None:
    """0026 decision 1: `nodes` and `edges` are both required."""
    for missing in ("nodes", "edges"):
        payload = non_empty_graph_result()
        del payload[missing]
        with pytest.raises(jsonschema.ValidationError):
            graph_result_validator().validate(payload)


def test_graph_result_rejects_extra_top_level_keys() -> None:
    """0026 decision 1: the wrapper forbids extras."""
    payload = non_empty_graph_result()
    payload["total"] = 2
    with pytest.raises(jsonschema.ValidationError):
        graph_result_validator().validate(payload)


def test_graph_result_actually_constrains_its_items() -> None:
    """0026 decision 1: the cross-file `$ref`s resolve.

    Without this the wrapper pin would be vacuous about item shape: a registry
    that failed to resolve would let any object through inside the arrays.
    """
    payload = non_empty_graph_result()
    payload["nodes"][0]["kind"] = "not_a_node_kind"
    with pytest.raises(jsonschema.ValidationError):
        graph_result_validator().validate(payload)

    payload = non_empty_graph_result()
    del payload["edges"][0]["src"]
    with pytest.raises(jsonschema.ValidationError):
        graph_result_validator().validate(payload)


def test_a_real_store_graph_result_validates() -> None:
    """0027 decision 1: the pin `0026` lacked, and why the collision survived.

    Every other pin in this section hand-builds `{nodes, edges}`. None of them
    ever constructed a `store.GraphResult`, so nothing compared the producer
    against the frozen schema -- and `store.GraphResult` carries `truncated`,
    which `0026` froze out with `additionalProperties: false`. 409 tests were
    green over a model the schema provably rejected, and the failure was
    scheduled for the moment `P1-F` wired the routes, not latent.

    This test is that comparison. It must dump the real model, never a
    literal, or it regresses to being the same vacuous pin.
    """
    result = StoreGraphResult(
        nodes=[valid_node()], edges=[valid_edge()], truncated=True
    )
    payload = result.model_dump(mode="json", exclude_none=True)

    assert "truncated" in payload, "the producer must still emit the field"
    graph_result_validator().validate(payload)


def test_graph_result_requires_truncated() -> None:
    """0027 decision 1: required, not optional.

    An optional `truncated` is ambiguous when absent -- "the answer was
    complete" or "the producer forgot" -- which is the same silent-partial
    answer `0010` section 13 and `0015` Q10 exist to prevent.
    """
    payload = non_empty_graph_result()
    del payload["truncated"]
    with pytest.raises(jsonschema.ValidationError):
        graph_result_validator().validate(payload)


# --------------------------------------------------------------------------
# Decision 2 -- network_details forbids extras
# --------------------------------------------------------------------------


def network_edge_payload() -> dict[str, Any]:
    """A real network_exchange edge, serialized."""
    edge = GraphEdge(
        src="plc:pou:aa",
        dst="plc:pou:cc",
        kind=EdgeKind.NETWORK_EXCHANGE,
        confidence=CONFIDENCE_NORMALIZED,
        evidence=[
            EvidenceRef(
                file="POUs/AA.TcPOU",
                span=Span(start_line=3, start_col=0, end_line=3, end_col=10),
            )
        ],
        network_details=NetworkDetails(
            protocol=NetworkProtocol.NV,
            direction=NetworkDirection.PUBLISH,
            peer_project="PlcProjectB",
        ),
    )
    payload: dict[str, Any] = edge.model_dump(mode="json", exclude_none=True)
    return payload


def test_network_details_accepts_the_real_producer_payload() -> None:
    """0026 decision 2: tightening did not break the producer."""
    payload = network_edge_payload()
    assert payload["network_details"]["protocol"] == "nv"
    jsonschema.validate(instance=payload, schema=EDGE_SCHEMA)


def test_network_details_rejects_extras() -> None:
    """0026 decision 2: the schema now forbids what the model already forbids."""
    payload = network_edge_payload()
    payload["network_details"]["ams_net_id"] = "1.2.3.4.1.1"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(instance=payload, schema=EDGE_SCHEMA)


# --------------------------------------------------------------------------
# Decision 3 -- evidence[].span is level with GraphNode.span
# --------------------------------------------------------------------------


def test_evidence_span_rejects_extras() -> None:
    """0026 decision 3: extras forbidden at the evidence span position."""
    payload = valid_edge().model_dump(mode="json", exclude_none=True)
    payload["evidence"][0]["span"]["byte_offset"] = 512
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(instance=payload, schema=EDGE_SCHEMA)


def test_evidence_span_enforces_the_same_minimums_as_node_span() -> None:
    """0026 decision 3: lines are 1-based and columns 0-based at both positions."""
    for field, bad in (
        ("start_line", 0),
        ("start_col", -1),
        ("end_line", 0),
        ("end_col", -1),
    ):
        payload = valid_edge().model_dump(mode="json", exclude_none=True)
        payload["evidence"][0]["span"][field] = bad
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(instance=payload, schema=EDGE_SCHEMA)


def test_evidence_span_and_node_span_now_declare_the_same_strictness() -> None:
    """0026 decision 3: the two subschemas no longer disagree."""
    node_span = load_schema("GraphNode.schema.json")["properties"]["span"]
    evidence_span = EDGE_SCHEMA["properties"]["evidence"]["items"]["properties"]["span"]
    assert evidence_span["additionalProperties"] is False
    assert node_span["additionalProperties"] is False
    for field in ("start_line", "start_col", "end_line", "end_col"):
        assert (
            evidence_span["properties"][field]["minimum"]
            == node_span["properties"][field]["minimum"]
        )


# --------------------------------------------------------------------------
# Decision 4 -- ErrorEnvelope.detail is present and possibly null
# --------------------------------------------------------------------------


def test_error_envelope_carries_detail_as_null_when_absent() -> None:
    """0026 decision 4: the wire form is `"detail": null`, not an omitted key.

    Pins the serialization `errors.py` actually performs -- `model_dump()` with
    no `exclude_none` at both call sites (lines 52 and 76).
    """
    envelope = ErrorEnvelope(
        code="NOT_FOUND",
        message="Job not found",
        detail=None,
        correlation_id="00000000-0000-0000-0000-000000000000",
    )
    payload = envelope.model_dump()
    assert "detail" in payload, "0026 decision 4: detail is present, not omitted"
    assert payload["detail"] is None
    jsonschema.validate(instance=payload, schema=ERROR_ENVELOPE_SCHEMA)


# --------------------------------------------------------------------------
# Decision 5 -- the dormant five stay on disk and outside the freeze
# --------------------------------------------------------------------------


def test_dormant_schemas_remain_on_disk_and_named_by_the_validity_check() -> None:
    """0026 decision 5: parked, not deleted, and still covered by test_contracts.

    `backend/tests` is not a package, so `ALL_SCHEMA_FILES` is checked by
    reading the module's source rather than importing it.
    """
    contracts_source = (Path(__file__).parent / "test_contracts.py").read_text(
        encoding="utf-8"
    )
    for filename in DORMANT_SCHEMA_FILES:
        assert (SCHEMAS_DIR / filename).is_file(), filename
        assert f'"{filename}"' in contracts_source, filename


# --------------------------------------------------------------------------
# Decision 6 -- /settings is pinned against its declared inline schema
# --------------------------------------------------------------------------


def settings_response_schema(method: str) -> dict[str, Any]:
    """The inline 200 schema openapi.json declares for /settings."""
    doc = json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))
    schema: dict[str, Any] = doc["paths"]["/settings"][method]["responses"]["200"][
        "content"
    ]["application/json"]["schema"]
    return schema


def test_settings_inline_schema_is_still_the_strict_one() -> None:
    """0026 decision 6: the two declarations the freeze reaches."""
    for method in ("get", "post"):
        schema = settings_response_schema(method)
        assert schema["required"] == ["api_version", "settings"]
        assert schema["additionalProperties"] is False


def test_get_settings_response_validates_against_its_declared_schema() -> None:
    """0026 decision 6: the live GET 200 validated, not merely key-checked."""
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        response = client.get(
            "/settings", headers={"Authorization": "Bearer test-token"}
        )
        assert response.status_code == 200
        jsonschema.validate(
            instance=response.json(), schema=settings_response_schema("get")
        )
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def test_post_settings_response_validates_against_its_declared_schema() -> None:
    """0026 decision 6: the live POST 200 validated, not merely key-checked."""
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        response = client.post(
            "/settings",
            headers={"Authorization": "Bearer test-token"},
            json={"theme": "dark"},
        )
        assert response.status_code == 200
        jsonschema.validate(
            instance=response.json(), schema=settings_response_schema("post")
        )
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


# --------------------------------------------------------------------------
# Decision 7 -- the reserved per-section budget field
# --------------------------------------------------------------------------


def context_section(**overrides: Any) -> dict[str, Any]:
    """A real, non-empty ContextBundle section -- never exercised before 0026."""
    section: dict[str, Any] = {
        "name": "callers",
        "token_count": 420,
        "included": ["plc:pou:fb_pump"],
        "excluded": ["plc:pou:fb_valve"],
        "masked": ["plc:gvl:secrets"],
    }
    section.update(overrides)
    return section


def context_bundle(section: dict[str, Any]) -> dict[str, Any]:
    return {"sections": [section], "total_tokens": 420, "budget": 8000}


def test_context_bundle_accepts_a_non_empty_section() -> None:
    """0026 decision 7: the sections[]-item subschema, exercised at last.

    Before this record `sections` was always `[]`, so the item's five required
    fields and its own `additionalProperties: false` had never been validated
    against any payload.
    """
    payload = context_bundle(context_section())
    assert payload["sections"], "the pin must not be vacuous"
    jsonschema.validate(instance=payload, schema=CONTEXT_BUNDLE_SCHEMA)


def test_context_section_accepts_the_reserved_budget_field() -> None:
    """0026 decision 7: `budget` is reserved and valid when present."""
    payload = context_bundle(context_section(budget=2000))
    jsonschema.validate(instance=payload, schema=CONTEXT_BUNDLE_SCHEMA)


def test_context_section_budget_is_optional() -> None:
    """0026 decision 7: omitting it stays valid, so reserving costs nothing."""
    section = context_section()
    assert "budget" not in section
    jsonschema.validate(instance=context_bundle(section), schema=CONTEXT_BUNDLE_SCHEMA)


def test_context_section_budget_rejects_a_negative_value() -> None:
    """0026 decision 7: the reserved field carries `minimum: 0`."""
    payload = context_bundle(context_section(budget=-1))
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(instance=payload, schema=CONTEXT_BUNDLE_SCHEMA)


def test_context_section_still_rejects_unreserved_extras() -> None:
    """0026 decision 7: reserving one field did not open the shape."""
    payload = context_bundle(context_section(priority=3))
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(instance=payload, schema=CONTEXT_BUNDLE_SCHEMA)


# --------------------------------------------------------------------------
# Decision 8 -- the error half is owed, not declared
# --------------------------------------------------------------------------


def test_declared_status_codes_are_exactly_the_0027_set() -> None:
    """0026 decision 8 as amended by 0027 decision 6.

    `0026` declared no error codes and left the error half owed, pinning the
    *honesty* of the record: the original form of this test asserted the set
    was exactly `{200, 202, 401, 404}` so that a block declaring an error code
    without amending the record would fail here and be sent back to it. That
    is exactly what happened at `P1-F`, which is the tripwire working.

    It is amended, not weakened. The set is still pinned exactly, so the next
    block to add a code meets the same tripwire. What changed is the set, and
    it changed in a record.

    **`P13-A` did not amend it, and that was checked rather than assumed**
    (`0087` decision 1). The envelope opened -- a `requestBody` on
    `POST /verify` and a whole new `GET /verify/{job_id}/result` -- and this
    test did not fire, because every code the new path declares (`200`, `401`,
    `404`, `500`) was already in the pinned set and a `requestBody` declares no
    code at all. "Did not fire" and "was not looked at" are different facts,
    the distinction `P3-B`'s note below draws.

    **`P16-A` did not amend it either, and that was checked the same way**
    (`0130` decision 3): the two `400`s it declared were already in the
    pinned set, and `GET /sitl/{job_id}/result` declares only codes the
    result paths before it declare. The pin that DID fire was `with_400`,
    below, alone.

    **`P16-D` did not amend it either, checked the same way** (`0136`
    decision 4): `POST /sitl/preflight` declares `200`, `400`, `401`,
    `422` and `500`, every one already in the pinned set. The pins that
    DID fire were `with_400` and the `/sitl` path pin, in the run
    `P16-D`'s evidence embeds -- and this one was green in that run.

    **Amended at `P16R-E` (`0167` decision 6), not weakened.** The set gains
    `409`: `POST /jobs/{job_id}/cancel` has answered `409 ERR_JOB_TERMINAL`
    on a terminal row since `W1` and the document never said so -- `P15B-01`,
    re-derived by `P16M5-09` after five 4.0.0 openings. The seventh opening
    declares it, and THIS pin fired when it did, ALONE: the other edit that
    opening makes is prose on a `422` that was already in the set, and the
    deliverable test below gained a `with_409` exact set rather than
    firing. Checked rather than assumed, in the run `P16R-E`'s evidence
    embeds. The set is still pinned exactly, so the next block to declare
    a status meets the same tripwire.

    **`P16R-O` did not amend it, checked rather than assumed** (`0172`
    decision 6). The eighth opening gives every error response its code
    list and trues one description; it declares no status, because the
    census found every status an operation can answer already declared and
    none declared that it cannot. Green in the run `P16R-O`'s evidence embeds.
    """
    doc = json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))
    declared = {
        code
        for path in doc["paths"].values()
        for operation in path.values()
        if isinstance(operation, dict)
        for code in operation.get("responses", {})
    }
    assert declared == {"200", "202", "400", "401", "404", "409", "422", "500"}


def test_request_schemas_still_match_the_models_they_were_generated_from() -> None:
    """0027 decision 3: the request schemas cannot drift from their models.

    Four pairs since `P2-B`, not three: `0030` decision 2 typed
    `/context/preview`, the last of the five journey routes still accepting an
    unconstrained body, and generated its schema the same way.

    **Six since `P3-B`** (`0040` decision 5): `SourceWindowRequest` is the
    request body of the new source-window path, and a new request schema left
    outside this list would be exactly the drift this test exists to catch. The
    addition is coverage moving the same direction as the `with_400` amendment
    it ships beside.

    **Seven since `P13-A`** (`0087` decision 2): `VerifyRequest` is the body
    `POST /verify` had never declared. It is the first addition to this list
    that opens a *frozen* envelope rather than accompanying a new route, which
    changes nothing about what the test does -- the pair is generated from the
    model exactly as the six before it, and the drift it catches is the same
    drift.

    **Eight since `P13-B`** (`0090` decision 2): `LlmConfigRequest` is the body
    of `POST /config/llm`, the in-product provider configuration that closes
    gap 18. Back to the ordinary shape -- a new route arriving with its own
    typed body -- and worth stating that this test did **not** fire when the
    schema file was written: it cannot, because a pair absent from the tuple
    below is a pair nothing compares. Adding the entry is what creates the
    tripwire, not what satisfies it.

    **Nine since `P13-H`** (`0101` decision 3): `RequirementsExtractRequest`
    is the body of `POST /requirements/extract`. `RequirementSet` is
    deliberately **not** here even though it is also a request body -- it is
    hand-written so that it can `$ref` `Requirement.schema.json` as a file,
    which is the reference `0101` decision 3 wanted and which
    `model_json_schema()` cannot produce (it inlines the definition under
    `$defs` instead). It is pinned by a populated round-trip against the
    on-disk schema in `test_requirements_route.py` -- the same pattern this
    file uses for `VerificationReport` and for exactly the same reason.

    **Ten since `P14-F2`** (`0111` decision 3): `VerificationConfigRequest` is
    the body of `POST /config/verification`. The ordinary shape again -- a new
    route arriving with its own typed body -- and the note `P13-B` left above
    is worth repeating because it applies unchanged: this test did **not**
    fire when the schema file was written, because a pair absent from the
    tuple below is a pair nothing compares.

    **Eleven since `P15R-H`** (`0122` decision 4 item 4, executed by `0127`):
    `RequirementsFormalizeRequest` is the body of `POST /requirements/
    formalize`. The file was written at `P14-G` and the pair was **not**
    added then -- finding P15B-07 measured it as the one contract schema
    whose content nothing compared -- so this entry is the late tripwire the
    note above kept promising: the test cannot fire for a pair it does not
    hold. Re-derived before the addition: the committed file already
    matches the model on every compared key, so what changes is what is
    watched, not what is true.

    They were generated from the models rather than hand-written, so the only
    way they go wrong is a later edit to a model that nobody mirrors into
    `contracts/schemas/`. Regenerating and comparing here is what turns that
    from a silent divergence into a failing test. Title and description are
    excluded because they are this repo's prose, not Pydantic's.

    **Twelve pairs since `P16-A`** (`0130` decision 1, executed by `0131`):
    `SitlDeployRequest` is flat, so it is generated and joins here. Its
    sibling `SitlRunRequest` does NOT, deliberately: it `$ref`s
    `SitlTestCase.schema.json` as a file, which `model_json_schema()` cannot
    produce, so it is hand-written and held to its model by the populated
    round trip at the end of this file -- `RequirementSet`'s treatment,
    for `RequirementSet`'s reason.

    **Thirteen pairs since `P16-B`** (`0132` decision 6): `SitlConfigRequest`,
    the body of `POST /config/sitl`, is generated from its model in
    `backend/app/sitl/interlock.py` and joins here. Its response half,
    `SitlConfigView`, is held on `LlmConfigView`'s form below -- and because
    `DEF-64` is open (this loop iterates the MODEL's keys and cannot see a
    key the file carries and the model dropped), both of that block's files
    additionally get a whole-dict comparison in both directions, a local
    strengthening scoped to two files that does not touch this tuple.

    **Fifteen pairs since `P16-E`** (`0142` decision 6):
    `SitlCasesGenerateRequest`, the body of `POST /sitl/cases/generate`, is
    flat and generated from its model in `backend/app/routes/sitl.py`. Its
    response half, `SitlCaseSet`, is hand-written so that `cases` can
    `$ref` the parked `SitlTestCase.schema.json` as a sibling FILE, so it
    is held by the populated round trip at the end of this file rather
    than by this tuple -- `RequirementSet`'s treatment again.

    **Fourteen pairs since `P16-D`** (`0136` decision 4):
    `SitlPreflightRequest`, the body of `POST /sitl/preflight`, is flat
    and generated from its model in `backend/app/sitl/preflight.py`. Its
    response half, `SitlPreflightReport`, carries `$defs` and is held by a
    whole-dict both-direction pin below -- `0132` decision 6's local form
    -- rather than by this tuple. The two config files were regenerated
    for `host` in the same block; this tuple's own entry for the request
    fired on the regenerated model before the file was rewritten.

    **Eighteen pairs since `P16-H`** (`0149` decision 7, `0150` decisions 3
    and 4): `ReplayConfigRequest` and `ReplayConfigView` are the body and the
    `200` of `/config/replay`, and `SitlReplayRequest` is the body of
    `POST /sitl/replay`. All three are generated from their models -- the two
    config halves from `backend/app/sitl/replay_store.py`, on `0132`
    decision 7's rule that the entry shape belongs to the component whose
    state it is, and the request from `backend/app/routes/sitl.py`. Their
    fourth sibling, `SitlReplayResult`, is deliberately **not** here: it is
    hand-written so that `cases` can `$ref` the parked
    `SitlTestCase.schema.json` as a sibling FILE, which `model_json_schema()`
    cannot produce, and it is held by the populated round trip instead --
    `SitlCaseSet`'s and `SitlRunResult`'s treatment, for their reason.
    **`ReplayConfigView` is the first RESPONSE half to join this tuple**, and
    it can because it is flat: `LlmConfigView` and `SitlConfigView` are held
    by whole-dict pins below because `DEF-64` leaves this loop blind to a key
    the FILE carries and the model dropped, and that hole is real here too --
    stated rather than left to be rediscovered, and not closed by this block.
    The note `P13-B` left above applies unchanged: this test did **not** fire
    when the three schema files were written, because a pair absent from the
    tuple below is a pair nothing compares. Adding the entries is what creates
    the tripwire, not what satisfies it.

    **Amended at `P16R-M` (`DEF-64` closed, `0161` decision 20), not
    weakened.** The loop below no longer iterates the MODEL's keys. It
    compares the two dictionaries WHOLE -- `$schema` popped from the file and
    asserted to be this repository's metadata value, `title` and
    `description` popped from both as prose -- which is the exact shape the
    three whole-dict pins below already write at `:1642`, `:2772` and
    `:2846`. A key the FILE carries and the model DROPPED now fails here,
    which is what the paragraph above says this tuple could not see. The
    `$schema` pop is not decoration: every file under `contracts/schemas/`
    carries the key and `model_json_schema()` never emits it, so a
    both-direction comparison that forgot it would fail all eighteen pairs on
    its first run. `P16-A`'s mutation `M09` -- `extra="ignore"` on
    `SitlDeployRequest`, which drops `additionalProperties` from the
    generated dict while the file keeps it -- was replayed against this pin
    and is caught by it.

    **Twenty-two pairs since `P17-A`** (`0177` decisions 2, 5, 6, 7 and 9):
    `RagConfigRequest` and `RagConfigView` are the body and the `200` of
    `/config/rag`, and `MysqlConfigRequest` and `MysqlConfigView` those of
    `/config/mysql`. All four are generated from their models in
    `backend/app/routes/config.py` -- `0090`/`0111`'s layout rather than
    `0132` decision 7's, because neither pair is a safety guard's state --
    and all four join HERE rather than taking a local both-direction pin:
    since `P16R-M` this loop compares the whole dictionary in both
    directions, so a `$defs` entry (both views, and `MysqlConnection`
    under the MySQL request) is held by it. Adding the entries is what
    creates the tripwire, not what satisfies it: this test was green with
    the four files on disk and absent from this tuple (`P17-A`'s
    evidence).

    **Twenty-four pairs since `P17-B`** (`0178` Q4 and determination 10):
    `RulesConfigRequest` and `RulesConfigView` are the body and the `200`
    of `/config/rules`, both generated from their models in
    `backend/app/routes/config.py`, on the four above's layout. The view
    carries three `$defs` -- `RuleSetSummary`, `RulesSelection` and
    `RulesSelectionSources` -- and the request one, `RulesSelection`,
    which lives in `config_store.py` beside the file model because the
    file must run the same library check the request does; both join HERE
    rather than taking a local pin, for the reason the paragraph above
    gives. Adding the entries is what creates the tripwire, not what
    satisfies it: this test was green with the two files on disk and
    absent from this tuple (`P17-B`'s evidence).
    """
    # Annotated rather than inferred: mypy types a bare tuple of model
    # classes by their shared metaclass, which has no `model_json_schema`.
    pairs: tuple[tuple[type[BaseModel], str], ...] = (
        (GraphQuery, "GraphQuery"),
        (SubgraphRequest, "SubgraphRequest"),
        (IngestRequest, "IngestRequest"),
        (ContextPreviewRequest, "ContextPreviewRequest"),
        (ApplyRequest, "ApplyRequest"),
        (SourceWindowRequest, "SourceWindowRequest"),
        (VerifyRequest, "VerifyRequest"),
        (LlmConfigRequest, "LlmConfigRequest"),
        (RequirementsExtractRequest, "RequirementsExtractRequest"),
        (VerificationConfigRequest, "VerificationConfigRequest"),
        (RequirementsFormalizeRequest, "RequirementsFormalizeRequest"),
        (SitlDeployRequest, "SitlDeployRequest"),
        (SitlConfigRequest, "SitlConfigRequest"),
        (SitlPreflightRequest, "SitlPreflightRequest"),
        (SitlCasesGenerateRequest, "SitlCasesGenerateRequest"),
        (ReplayConfigRequest, "ReplayConfigRequest"),
        (ReplayConfigView, "ReplayConfigView"),
        (SitlReplayRequest, "SitlReplayRequest"),
        (RagConfigRequest, "RagConfigRequest"),
        (RagConfigView, "RagConfigView"),
        (MysqlConfigRequest, "MysqlConfigRequest"),
        (MysqlConfigView, "MysqlConfigView"),
        (RulesConfigRequest, "RulesConfigRequest"),
        (RulesConfigView, "RulesConfigView"),
        (RlmConfigRequest, "RlmConfigRequest"),
        (RlmConfigView, "RlmConfigView"),
        (ManualIngestRequest, "ManualIngestRequest"),
        (ManualIngestResult, "ManualIngestResult"),
        (ManualListView, "ManualListView"),
        (ManualDetailView, "ManualDetailView"),
        (RlmQueryRequest, "RlmQueryRequest"),
        (RlmQueryResponse, "RlmQueryResponse"),
    )
    for model, name in pairs:
        on_disk = json.loads(
            (SCHEMAS_DIR / f"{name}.schema.json").read_text(encoding="utf-8")
        )
        assert on_disk.pop("$schema") == "https://json-schema.org/draft/2020-12/schema", name
        generated = model.model_json_schema()
        for prose in ("title", "description"):
            on_disk.pop(prose)
            generated.pop(prose, None)
        assert on_disk == generated, f"{name}.schema.json drifted from its model"


def test_declared_error_codes_are_each_deliverable() -> None:
    """0027 decision 6: nothing is declared that the machine cannot produce.

    The failure `0026` decision 8 named -- "a control that exists in a
    document and not in the machine" -- is prevented by *where* each code is
    declared, not merely by the set above:

    - `422` only on operations that actually accept a request body, since a
      route with no body cannot fail body validation;
    - `400` only on the routes with a guard that raises it;
    - `500` everywhere, because `unhandled_exception_handler` is registered
      app-wide.

    **Amended at `P2-B` (`0030` decision 6), not weakened.** The `400` set was
    exactly `{("/ingest", "post")}` and is now two routes, because `0030`
    decision 1 gave `/context/preview` a read boundary that refuses an
    out-of-root stored path with a `400`. The set is still pinned exactly, so
    the next block to declare a `400` meets the same tripwire; the new member
    is genuinely deliverable, which is the property this test exists to
    protect, and `test_context_preview_route.py` produces it from the live
    route; and the change is recorded in `0030` rather than made quietly.
    That is the same form `0027` decision 6 used on this test's sibling
    above -- and this block's own brief was wrong about it, asserting that
    adding a `400` here tripped no pin.

    **Amended again at `P3-B` (`0040` decision 5), not weakened.** The `400` set
    is now three routes: `0040` decision 4 gave `POST /source/window` the same
    read boundary, refusing a path that escapes the configured projects root.
    The tripwire fired exactly as designed when the path was declared, and it
    fired *alone* -- the `500`-everywhere and `422`-implies-body pins below were
    satisfied by the new route without being touched, and
    `test_declared_status_codes_are_exactly_the_0027_set` above did not fire at
    all, because every code the new path declares was already in its pinned set.
    That last one was checked rather than assumed: `P3-B`'s brief did not name
    it, and "did not fire" and "was not looked at" are different facts.

    The set is still pinned exactly, so the next block to declare a `400` meets
    the same wall; the new member is genuinely deliverable and
    `test_source_route.py` produces it from the live route; and the change is
    recorded in `0040` rather than made quietly.

    **Amended again at `P9-G4` (`0075` decision 4), not weakened.** The `400`
    set is now four routes: `POST /context/text` returns the exact text that
    would be sent, which means it opens source files, which means `0030`
    decision 1's containment guard can refuse it. It is the SAME guard, reused
    unmodified and never re-implemented (`0033` decision 6) -- the route is a
    second caller of `build_prompt_payload`, not a second reach into the
    filesystem -- so the new member is deliberate rather than incidental.

    Declaring it was not optional in the other direction either: the machine
    can produce this `400`, and a code the machine produces but the document
    does not declare is exactly the "the error half is owed" failure `0026`
    decision 8 named and `0027` decision 6 closed. The tripwire fired when the
    path was declared, naming `('/context/text', 'post')`, and it fired
    ALONE -- `test_declared_status_codes_are_exactly_the_0027_set` did not
    fire, because every code the new path declares was already in its pinned
    set. That was checked rather than assumed, the distinction `P3-B`'s note
    above draws between "did not fire" and "was not looked at".

    **`P13-A` grew `with_body`, not `with_400`** (`0087` decision 1). Opening
    the frozen envelope put `('/verify', 'post')` into `with_body` for the
    first time; the `with_body <= with_422` subset assertion below is what
    made that safe to do without touching anything, because `/verify` has
    declared a `422` since `0026` and could not produce one -- there was no
    body to fail validation. The subset held before the change for a reason
    that was not honest, and holds after it for a reason that is. `with_400`
    is untouched and its four members are unchanged.

    **Amended at `P16-A` (`0130` decision 3, executed by `0131`), not
    weakened.** The `400` set is now six routes: `POST /sitl/deploy` and
    `POST /sitl/run` each refuse with `ERR_SITL_NO_TARGET_REGISTERED` until
    a simulation target is registered -- which nothing can do before `P16-B`
    builds the allowlist, so the refusal is default-deny's own answer
    arriving one block early rather than a placeholder. Both members are
    genuinely deliverable and `test_sitl_route.py` produces each from the
    live route. `with_body` grew by the same two routes, for the honest
    reason `0087` decision 1 recorded for `/verify` -- with one difference
    `0130` decision 6 draws: both have declared a `422` since `0026`, and
    the served application had produced one ALL ALONG, because
    `payload: dict` renders as a required body. The frozen document was the
    half that was wrong, so the subset below now holds for a reason that is
    true of the document as well as of the machine. The tripwire fired when
    the two `400`s were declared, naming both, and it fired ALONE:
    `test_declared_status_codes_are_exactly_the_0027_set` did not fire,
    because `400` has been in its pinned set since `0027`. Checked rather
    than assumed, in the run recorded in `P16-A`'s evidence.

    **Amended at `P16-D` (`0136` decision 4), not weakened.** The `400`
    set is now seven routes: `POST /sitl/preflight` refuses with the
    Production Safety Interlock's two codes before it pre-flights
    anything, and `test_sitl_ads_client.py` produces both from the live
    route. The tripwire fired when the path was declared, naming
    `('/sitl/preflight', 'post')` as the extra member, with
    `test_declared_status_codes_are_exactly_the_0027_set` green in the
    same run -- checked, not assumed, in the run `P16-D`'s evidence
    embeds. `with_body` grew by the same route and the subset below
    holds for the honest reason: the body was typed from the first
    commit.

    **Grown at `P16R-E` (`0167` decision 6), not weakened.** A `with_409`
    exact set joins `with_400`'s: exactly one operation declares a `409`,
    `POST /jobs/{job_id}/cancel`, and `test_jobs.py` produces it from the
    live route and validates the body against `ErrorEnvelope.schema.json`.
    `with_400` is untouched at eight and `/sitl/cases` is still not among
    them: that operation's two refusals (`0162` decision 2, `0165`
    decision 3) answer `422`, the only status it declares, and the same
    opening names them in its `422` description -- so `with_422` and
    `with_body` did not move either. The next 409 meets this wall.

    **`P16R-O` moved none of these sets** (`0172` decision 6), checked the
    same way. What it added is the other side of this test's property: the
    census pin at the end of this module derives, per status, the codes the
    machine can produce there, and every declared error response names them.
    """
    doc = json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))
    operations = {
        (path, method): operation
        for path, item in doc["paths"].items()
        for method, operation in item.items()
        if isinstance(operation, dict)
    }

    with_422 = {key for key, op in operations.items() if "422" in op["responses"]}
    with_body = {key for key, op in operations.items() if "requestBody" in op}
    assert with_body <= with_422, "a declared request body implies a reachable 422"
    assert all(
        method == "post" for _, method in with_422
    ), "422 is declared only on body-taking operations"

    with_400 = {key for key, op in operations.items() if "400" in op["responses"]}
    assert with_400 == {
        ("/ingest", "post"),
        ("/context/preview", "post"),
        ("/source/window", "post"),
        ("/context/text", "post"),
        ("/sitl/deploy", "post"),
        ("/sitl/run", "post"),
        ("/sitl/preflight", "post"),
        ("/sitl/replay", "post"),
        ("/manuals/ingest", "post"),
        ("/rlm/query", "post"),
    }

    with_409 = {key for key, op in operations.items() if "409" in op["responses"]}
    assert with_409 == {("/jobs/{job_id}/cancel", "post")}

    assert all("500" in op["responses"] for op in operations.values())


# --------------------------------------------------------------------------
# Decision 9 -- the five journey envelopes are all declared
# --------------------------------------------------------------------------


def test_all_five_journey_endpoints_declare_their_frozen_envelope() -> None:
    """0026 decision 9 (and the freeze surface table): five, including /generate."""
    doc = json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))
    expected = {
        "/ingest": ("202", "#/components/schemas/Job"),
        "/generate": ("202", "#/components/schemas/Job"),
        "/graph/query": ("200", "#/components/schemas/GraphResult"),
        "/graph/subgraph": ("200", "#/components/schemas/GraphResult"),
        "/context/preview": ("200", "#/components/schemas/ContextBundle"),
    }
    for route, (code, ref) in expected.items():
        schema = doc["paths"][route]["post"]["responses"][code]["content"][
            "application/json"
        ]["schema"]
        assert schema == {"$ref": ref}, route


# --------------------------------------------------------------------------
# 0087 -- the 2.0.0 envelope opening: two additions, and both are served
# --------------------------------------------------------------------------

GENERATE_RESULT_PATH = "/generate/{job_id}/result"
VERIFY_RESULT_PATH = "/verify/{job_id}/result"


def _contract() -> dict[str, Any]:
    """The committed contract document, freshly read."""
    doc: dict[str, Any] = json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))
    return doc


def test_verify_declares_the_request_body_it_never_had() -> None:
    """0087 decision 1, first of the two additions 0081 decision 4 allows."""
    body = _contract()["paths"]["/verify"]["post"]["requestBody"]
    assert body["required"] is True
    assert body["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/VerifyRequest"
    }
    assert _contract()["components"]["schemas"]["VerifyRequest"] == {
        "$ref": "./schemas/VerifyRequest.schema.json"
    }


def test_verify_result_is_declared_in_the_generate_result_shape() -> None:
    """0087 decision 1, second addition -- and 0081 decision 4's "in `0032`'s
    `/generate/{job_id}/result` shape" checked against that path itself.

    Compared to the existing declaration rather than to a copied literal: a
    later edit to either one that leaves them disagreeing fails here, which a
    hand-copied expectation could not catch.
    """
    doc = _contract()
    generate = doc["paths"][GENERATE_RESULT_PATH]["get"]
    verify = doc["paths"][VERIFY_RESULT_PATH]["get"]

    assert list(verify) == list(generate) == ["summary", "parameters", "responses"]
    assert verify["parameters"] == generate["parameters"]
    assert list(verify["responses"]) == list(generate["responses"])

    for code in ("401", "404", "500"):
        assert verify["responses"][code]["content"]["application/json"]["schema"] == {
            "$ref": "#/components/schemas/ErrorEnvelope"
        }, code

    # The one deliberate difference: each result path names the artefact its
    # own job produces.
    assert verify["responses"]["200"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/VerificationReport"
    }


def test_the_only_verify_paths_are_the_two_the_record_authorises() -> None:
    """0087 decision 1: minimally means minimally.

    `0081` decision 4 bounds the opening to a body on `POST /verify` and one
    new result path, and names the pieces that may follow later -- a `/repair`
    body and result, a requirements route, traceability retrieval -- as things
    a *block* must need first. A third path appearing under this prefix
    without a record fails here.
    """
    doc = _contract()
    verify_paths = sorted(p for p in doc["paths"] if p.split("/")[1] == "verify")
    assert verify_paths == ["/verify", VERIFY_RESULT_PATH]
    assert list(doc["paths"]["/verify"]) == ["post"]
    assert list(doc["paths"][VERIFY_RESULT_PATH]) == ["get"]


def test_verify_now_produces_the_422_it_has_always_declared() -> None:
    """0087 decision 2: the declared 422 becomes reachable for the first time.

    Before this block the route took `payload: dict` and discarded it, so the
    `422` `0026` declared could not occur -- there was no body to fail
    validation. The pin is the live refusal, not the model.

    **Both assertions are unchanged at `P13-F`.** What is added is the schema
    migration: `POST /verify` now enters the queue through
    `JobExecutor.submit` (`0087` decision 2, done at `P13-F`), and `submit`
    writes `task_name` -- a column the executor's startup migration adds and
    `JobStore`'s base table does not have. In the product that migration runs
    from the ASGI lifespan; this module drives `TestClient(app)` without one,
    so it is called here directly. `migrate()` is idempotent and starts **no
    worker**, which is the point: the 202 below must not be followed by a
    leased job making a real model call.
    """
    job_executor.migrate()
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        response = client.post(
            "/verify",
            headers={"Authorization": "Bearer test-token"},
            json={"generation_job_id": "job-1234abcd", "unknown_key": 1},
        )
        assert response.status_code == 422
        jsonschema.validate(instance=response.json(), schema=ERROR_ENVELOPE_SCHEMA)

        accepted = client.post(
            "/verify",
            headers={"Authorization": "Bearer test-token"},
            json={"generation_job_id": "job-1234abcd"},
        )
        assert accepted.status_code == 202
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def test_verify_result_is_answered_by_this_repositorys_code() -> None:
    """0087 decision 3, and the check `0081` decision 4's "producerless" needs.

    A path declared in the contract and answered by FastAPI's own default
    handler is producerless surface; one answered by this repository's code in
    the declared `ErrorEnvelope` is served. The two are told apart by the body,
    not by the status code -- both are `404`s, and only one of them carries a
    `code` and a `correlation_id`.
    """
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        response = client.get(
            "/verify/job-00000000/result",
            headers={"Authorization": "Bearer test-token"},
        )
        assert response.status_code == 404
        body = response.json()
        jsonschema.validate(instance=body, schema=ERROR_ENVELOPE_SCHEMA)
        assert body["code"] == ERR_VERIFY_JOB_NOT_FOUND
        assert body["detail"] is None

        # FastAPI's default 404 for an undeclared path, for contrast: the same
        # status, a body that is not an ErrorEnvelope at all.
        undeclared = client.get(
            "/verify/job-00000000/no-such-thing",
            headers={"Authorization": "Bearer test-token"},
        )
        assert undeclared.status_code == 404
        assert undeclared.json() == {"detail": "Not Found"}
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def test_verification_report_model_and_its_parked_schema_agree() -> None:
    """0087 decision 3: the dormant schema gains a model, and they are held
    to each other. **Grown by `0108` decision 5**, not replaced.

    `VerificationReport.schema.json` has been on disk since `0026` decision 5
    with nothing in the machine shaped like it. `P13-F` declares it as the
    `200` of the result path, so the two have to agree -- the non-empty
    round-trip pattern this file uses throughout, in both of the shapes
    `snippet` allows.

    3.0.0 adds `producer` and `counterexample` to the item, and this test now
    round-trips **both** counterexample shapes in one report: absent, which is
    every item 2.0.0 could produce, and present in each of the two forms
    `P13-K` measured out of NuSMV 2.7.1 -- an LTL trace carrying the
    `-- Loop starts here` marker, and a CTL trace that does not.

    **Grown again by `0127` decision 6**: the report carries `warnings`, the
    agent's prompt-injection reporting channel, so the round trip now
    populates it -- and the strict-schema refusal at the end is what proves
    the member landed inside `additionalProperties: false` rather than
    beside it.
    """
    schema = load_schema("VerificationReport.schema.json")
    looping = Counterexample(
        engine="NuSMV 2.7.1",
        property="LTLSPEC G (bStart -> F Run)",
        states=(
            CounterexampleState(
                assignments=(
                    CounterexampleAssignment(symbol="FB_Pump.bStart", value="TRUE"),
                    CounterexampleAssignment(symbol="FB_Pump.Run", value="FALSE"),
                )
            ),
            CounterexampleState(
                assignments=(
                    CounterexampleAssignment(symbol="FB_Pump.Run", value="FALSE"),
                )
            ),
        ),
        loop_start=1,
    )
    finite = Counterexample(
        engine="NuSMV 2.7.1",
        property="SPEC AG (rSetpoint <= 100)",
        states=(
            CounterexampleState(
                assignments=(
                    CounterexampleAssignment(symbol="FB_Pump.rSetpoint", value="101"),
                )
            ),
        ),
    )
    report = VerificationReport(
        job_id="job-1234abcd",
        items=(
            VerificationItem(
                req_id="REQ-1",
                status="pass",
                evidence=(
                    VerificationEvidence(
                        file="PlantLine/FB_Pump.TcPOU",
                        span=VerificationSpan(
                            start_line=12, start_col=0, end_line=18, end_col=4
                        ),
                        snippet="IF bStart THEN",
                    ),
                    VerificationEvidence(
                        file="PlantLine/FB_Pump.TcPOU",
                        span=VerificationSpan(
                            start_line=30, start_col=0, end_line=30, end_col=9
                        ),
                    ),
                ),
                notes="Both branches reached.",
            ),
            VerificationItem(
                req_id="REQ-2",
                status="fail",
                evidence=(
                    VerificationEvidence(
                        file="PlantLine/FB_Pump.TcPOU",
                        span=VerificationSpan(
                            start_line=41, start_col=0, end_line=41, end_col=16
                        ),
                    ),
                ),
                notes="The agent read this as passing; the engine refuted it.",
                producer="engine",
                counterexample=looping,
            ),
            VerificationItem(
                req_id="REQ-3",
                status="fail",
                evidence=(
                    VerificationEvidence(
                        file="PlantLine/FB_Pump.TcPOU",
                        span=VerificationSpan(
                            start_line=52, start_col=0, end_line=52, end_col=12
                        ),
                    ),
                ),
                notes="Refuted by a finite trace.",
                producer="engine",
                counterexample=finite,
            ),
        ),
        summary=VerificationSummary(
            total=3, passed=1, failed=2, unknown=0, unverifiable=0
        ),
        warnings=(
            "A comment in FB_Pump.TcPOU addressed instructions to the model.",
        ),
    )

    # The **serialised** form, not `model_dump()`: the models declare their
    # collections as tuples, and `jsonschema` reads a Python tuple as neither
    # an array nor an object. What travels the wire is JSON, and that is what
    # the schema governs.
    #
    # `exclude_none` is what the route sets, because the schema types
    # `snippet` as a string and a null would not validate against it. The
    # same setting is what makes `counterexample` and `loop_start` absent
    # rather than null, which is why neither sits in a `required` list.
    payload = json.loads(report.model_dump_json(exclude_none=True))
    assert "snippet" not in payload["items"][0]["evidence"][1]
    jsonschema.validate(instance=payload, schema=schema)

    # The absent shape: 2.0.0's item, with the discriminator reading `agent`
    # off its default rather than being asked for.
    assert "counterexample" not in payload["items"][0]
    assert payload["items"][0]["producer"] == "agent"

    # The two present shapes, and the one field that tells them apart.
    assert payload["items"][1]["counterexample"]["loop_start"] == 1
    assert "loop_start" not in payload["items"][2]["counterexample"]
    assert payload["items"][1]["counterexample"]["states"][0]["assignments"][0] == {
        "symbol": "FB_Pump.bStart",
        "value": "TRUE",
    }

    # `0127` decision 6: the injection-report channel survives the round trip
    # verbatim -- the sentence, not a paraphrase of it.
    assert payload["warnings"] == [
        "A comment in FB_Pump.TcPOU addressed instructions to the model."
    ]

    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(
            instance={**payload, "unexpected": 1},
            schema=schema,
        )


def test_the_counterexample_carries_additionalproperties_false_throughout() -> None:
    """0108 decision 4, determination 1, pinned rather than described.

    `assignments` is an **array of pairs** and not a map of symbol keys, and
    the reason is a measured house style: the contract set carries 51
    `additionalProperties: false` sites against exactly one free-form object,
    `GraphNode.attrs`, which predates the freeze. A symbol-keyed map could not
    carry `additionalProperties: false` at all. Each refusal below is one of
    the three objects the counterexample introduces, so a later block that
    loosens any of them fails here rather than in the field.
    """
    schema = load_schema("VerificationReport.schema.json")

    def a_report(counterexample: dict[str, Any]) -> dict[str, Any]:
        return {
            "job_id": "job-1234abcd",
            "items": [
                {
                    "req_id": "REQ-1",
                    "status": "fail",
                    "evidence": [],
                    "notes": "",
                    "producer": "engine",
                    "counterexample": counterexample,
                }
            ],
            "summary": {
                "total": 1,
                "passed": 0,
                "failed": 1,
                "unknown": 0,
                "unverifiable": 0,
            },
        }

    valid: dict[str, Any] = {
        "engine": "NuSMV 2.7.1",
        "property": "LTLSPEC G !stuck",
        "states": [{"assignments": [{"symbol": "s", "value": "TRUE"}]}],
    }
    jsonschema.validate(instance=a_report(valid), schema=schema)

    # A map of symbol keys where the array of pairs belongs.
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(
            instance=a_report({**valid, "states": [{"assignments": {"s": "TRUE"}}]}),
            schema=schema,
        )

    # An unknown key on each of the three objects the counterexample adds.
    for bad in (
        {**valid, "unexpected": 1},
        {**valid, "states": [{"assignments": [], "unexpected": 1}]},
        {
            **valid,
            "states": [{"assignments": [{"symbol": "s", "value": "T", "x": 1}]}],
        },
    ):
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(instance=a_report(bad), schema=schema)

    # Each of the three required fields is required.
    for missing in ("engine", "property", "states"):
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(
                instance=a_report({k: v for k, v in valid.items() if k != missing}),
                schema=schema,
            )

    # And the discriminator is closed: no third producer without a record.
    off_enum = a_report(valid)
    off_enum["items"][0]["producer"] = "sitl"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(instance=off_enum, schema=schema)


def test_neither_added_item_property_is_required() -> None:
    """0108 decision 6's compatibility finding, held at the schema.

    `GET /verify/{job_id}/result` validates a document written by an earlier
    version of the product, and reports accumulate one file per job with no
    retention rule. A `required` entry for either added property would make
    every 2.0.0-era report on disk fail on read. The route-level proof is in
    `test_verify_route.py`; this is the same fact one layer down, so a later
    block that tightens the schema alone still fails here.
    """
    schema = load_schema("VerificationReport.schema.json")
    item = schema["properties"]["items"]["items"]
    assert item["required"] == ["req_id", "status", "evidence", "notes"]
    assert "producer" in item["properties"]
    assert "counterexample" in item["properties"]
    assert item["properties"]["producer"]["default"] == "agent"

    # `loop_start` is optional for the same reason one level in: the route
    # sets `response_model_exclude_none`, so a null and an absence are
    # indistinguishable on this surface and a `required` entry would be a lie.
    counterexample = item["properties"]["counterexample"]
    assert counterexample["required"] == ["engine", "property", "states"]
    assert "loop_start" in counterexample["properties"]

    # The `status` enum did not gain a value. `unverifiable` was reserved by
    # `0096` decision 7 and is emitted for the first time at `P14-F`; nothing
    # here adds a fifth.
    assert item["properties"]["status"]["enum"] == [
        "pass",
        "fail",
        "unknown",
        "unverifiable",
    ]


def test_api_version_did_not_move_when_the_envelope_opened() -> None:
    """0081 decision 4, recorded as `0087` decision 4 against the code.

    Adding a request body to a POST that declared none, and adding a new path,
    breaks no existing caller -- nothing in the product or the page calls
    `/verify`. The finding is that the IPC contract version stays `1.0.0`, and
    `version.py`'s own docstring requires it to equal `info.version` in the
    contract document. Nothing pinned those two to each other until here, so a
    later block that "fixes" one of them fails at this line rather than in the
    field.
    """
    assert API_VERSION == "1.0.0"
    assert _contract()["info"]["version"] == API_VERSION


def test_the_served_path_set_is_exactly_the_frozen_path_set() -> None:
    """`0127` decision 3: the two path inventories are held equal at last.

    Every other pin in this module reads the **committed**
    `contracts/openapi.json`; none read what the application actually
    generates, and `0028` decision 4 closed with "no pin is added and none is
    needed" because nothing compared the two. That reasoning is how `/`
    drifted in: the served schema advertised a 29th path the frozen document
    has never declared (finding P15B-06), and nothing could notice.
    `include_in_schema=False` on the root route closes the divergence --
    `0028` decision 4 had already declared `/`'s absence from the document
    "correct and intended" -- and this pin holds **both directions**, so a
    30th served path cannot arrive unnoticed and a frozen path the app stops
    serving fails here rather than in the field. `/` and `/ui` still answer;
    hidden is not retired (`test_executor_lifespan.py` and
    `test_ui_skeleton.py` pin the liveness halves).
    """
    served = set(app.openapi()["paths"])
    frozen = set(_contract()["paths"])
    assert served == frozen, (
        f"served-not-frozen: {sorted(served - frozen)}; "
        f"frozen-not-served: {sorted(frozen - served)}"
    )


# --------------------------------------------------------------------------
# 0090 -- in-product provider configuration: one path, and it is served
# 0111 -- the verification settings: the second, and the prefix is closed again
# --------------------------------------------------------------------------

CONFIG_PATH = "/config/llm"

#: `0111` decision 1, answered at `P14-F2`'s own approval gate against
#: `/config/engine` and `/config/verify`. Spelled here rather than derived
#: from the document, so that a path silently renamed in `contracts/` fails
#: this module instead of agreeing with itself.
VERIFICATION_CONFIG_PATH = "/config/verification"

#: `0132` decision 1, answered at `P16-B`'s approval gate against
#: `/config/sitl-targets` and `/sitl/targets`: the Production Safety
#: Interlock's allowlist. Spelled here for the reason the constant above is.
SITL_CONFIG_PATH = "/config/sitl"

#: `P16-H` (`0149` decision 1). The FOURTH path under the `/config` prefix,
#: and it is deliberately not a field on `/config/sitl`: that file decides
#: which controllers may be WRITTEN to and its `POST` replaces the list
#: whole, so an engineer editing where fault logs are read from must not be
#: posting a body that also decides that.
REPLAY_CONFIG_PATH = "/config/replay"

#: `P17-A` (`0177` decision 2). The FIFTH path under the prefix: the
#: embedding endpoint search will use, on `/config/llm`'s three-part form.
#: Spelled here for the reason the constants above are.
RAG_CONFIG_PATH = "/config/rag"

#: `P17-A` (`0177` decisions 6 and 7), answered at the brief's authoring
#: gate on `0111` decision 1's naming-by-accuracy precedent. The SIXTH path
#: under the prefix: the named MySQL connections introspection will use,
#: one layer, on `/config/sitl`'s form. A second database product takes its
#: own address and its own record.
MYSQL_CONFIG_PATH = "/config/mysql"

#: `P17-B` (`0178` Q4), answered at the brief's authoring gate against a
#: two-address shape and a fields-on-`/config/llm` shape. The SEVENTH path
#: under the prefix: the rule library's listing and the active rule page
#: per language, on `/config/llm`'s three-part form plus the listing. The
#: surface `0177` decision 2 moved here from `P17-A`, because declaring it
#: there would have decided the library's design before the library
#: existed. Spelled here for the reason the constants above are.
RULES_CONFIG_PATH = "/config/rules"
RLM_CONFIG_PATH = "/config/rlm"


def test_the_only_config_path_is_the_one_the_record_authorises() -> None:
    """0090 decision 1: minimally means minimally, `/verify`'s pin repeated.

    `0081` decision 4 bounds each envelope opening to what a block actually
    needs. A second path under this prefix appearing without a record fails
    here, exactly as a third `/verify` path does.

    **Amended at `P14-F2` (`0111` decision 1), not weakened.** The list is now
    two elements because the second path has the record this docstring asks
    for by name -- and `0111` says so in its own *Supersedes / amends* line,
    which is what makes this an amendment rather than a session widening a
    pin to land its work. Everything the test held it still holds: a **third**
    path under the prefix still fails, and that is demonstrated below rather
    than asserted in prose, because a pin whose force is only claimed is a pin
    nobody has checked.

    The verb assertion is **repeated** for the new path rather than
    generalised into a loop over the pair. A loop would pass if both were
    wrong in the same way, which is the one failure worth catching here.

    **Amended at `P16-B` (`0132` decision 1), not weakened.** The list is now
    three elements because the third path has the record this docstring
    asked for by name -- `0132` says so in its own *Supersedes / amends*
    line -- and the amendment was made only AFTER this assertion had fired
    on the third path, naming `/config/sitl`, with the served-equals-frozen
    pin green in the same run (recorded in `P16-B`'s evidence). Everything
    the test held it still holds: a **fourth** path under the prefix still
    fails, demonstrated below on a copy rather than asserted in prose, and
    the verb assertion is repeated a third time rather than looped, for the
    reason `0111` gave.

    **Amended at `P17-A` (`0177` decision 9), not weakened.** The list is
    now six elements because the fifth and sixth paths have the record this
    docstring asks for by name -- `0177` says so in its own *Supersedes /
    amends* line -- and the amendment was made only AFTER this assertion
    had fired on the working tree naming `/config/mysql` at index 1 against
    `/config/replay`, with the served-equals-frozen pin green in the same
    run (`P17-A`'s evidence). Everything the test held it still holds: a
    **seventh** path under the prefix still fails, demonstrated below on a
    copy rather than asserted in prose, and the verb assertion is repeated
    a fifth and a sixth time rather than looped, for the reason `0111`
    gave. The list went three to four at `P16-H` (`0149` decision 1) and
    that step is recorded on `REPLAY_CONFIG_PATH`'s comment above rather
    than in a paragraph here.

    **Amended at `P17-B` (`0178` Q4), not weakened.** The list is now
    seven elements because the seventh path has the record this docstring
    asks for by name -- `0178` says so in its own *Supersedes / amends*
    line -- and the amendment was made only AFTER this assertion had fired
    on the working tree naming `/config/rules` at index 4 against
    `/config/sitl`, with the served-equals-frozen pin green in the same
    run (`P17-B`'s evidence). Everything the test held it still holds: an
    **eighth** path under the prefix still fails, demonstrated below on a
    copy rather than asserted in prose, and the verb assertion is repeated
    a seventh time rather than looped, for the reason `0111` gave.
    """
    doc = _contract()
    config_paths = sorted(p for p in doc["paths"] if p.split("/")[1] == "config")
    assert config_paths == [
        CONFIG_PATH,
        MYSQL_CONFIG_PATH,
        RAG_CONFIG_PATH,
        REPLAY_CONFIG_PATH,
        RLM_CONFIG_PATH,
        RULES_CONFIG_PATH,
        SITL_CONFIG_PATH,
        VERIFICATION_CONFIG_PATH,
    ]
    assert list(doc["paths"][CONFIG_PATH]) == ["get", "post"]
    assert list(doc["paths"][VERIFICATION_CONFIG_PATH]) == ["get", "post"]
    assert list(doc["paths"][SITL_CONFIG_PATH]) == ["get", "post"]
    assert list(doc["paths"][REPLAY_CONFIG_PATH]) == ["get", "post"]
    assert list(doc["paths"][RAG_CONFIG_PATH]) == ["get", "post"]
    assert list(doc["paths"][MYSQL_CONFIG_PATH]) == ["get", "post"]
    assert list(doc["paths"][RULES_CONFIG_PATH]) == ["get", "post"]
    assert list(doc["paths"][RLM_CONFIG_PATH]) == ["get", "post"]

    with_an_extra = dict(doc["paths"])
    with_an_extra["/config/nothing-authorises-this"] = {}
    extra = sorted(p for p in with_an_extra if p.split("/")[1] == "config")
    assert extra != config_paths


def test_config_declares_no_verb_the_envelope_has_never_carried() -> None:
    """0090 decision 1: POST rather than PUT, and the reason is mechanical.

    `test_declared_error_codes_are_each_deliverable` asserts every `422` sits
    on a `post`, so a body-taking `PUT` fails a pin that may not be weakened.
    That reasoning is only load-bearing while the contract's mutation
    vocabulary really is `POST`-only, so it is asserted rather than assumed --
    if a later record does introduce another verb, this line is where the
    argument recorded in `0090` stops being true.
    """
    verbs = {
        method
        for item in _contract()["paths"].values()
        for method, operation in item.items()
        if isinstance(operation, dict)
    }
    assert verbs == {"get", "post"}


def test_config_declares_the_two_schemas_it_was_generated_from() -> None:
    """0090 decision 2: both shapes are files, not inline schemas.

    The contract carries nine inline schemas and every one belongs to a stub or
    a bare `202`. A modelled shape gets a file, which is what makes drift
    catchable -- `test_request_schemas_still_match_the_models_they_were_
    generated_from` above covers the request half, and this test's sibling
    below covers the response half.
    """
    schemas = _contract()["components"]["schemas"]
    assert schemas["LlmConfigRequest"] == {
        "$ref": "./schemas/LlmConfigRequest.schema.json"
    }
    assert schemas["LlmConfigView"] == {"$ref": "./schemas/LlmConfigView.schema.json"}

    operation = _contract()["paths"][CONFIG_PATH]["post"]
    assert operation["requestBody"]["required"] is True
    assert operation["requestBody"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/LlmConfigRequest"
    }
    for method in ("get", "post"):
        response = _contract()["paths"][CONFIG_PATH][method]["responses"]["200"]
        assert response["content"]["application/json"]["schema"] == {
            "$ref": "#/components/schemas/LlmConfigView"
        }, method


def test_the_config_view_schema_still_matches_the_model_it_came_from() -> None:
    """0090 decision 2, the response half of the drift pin.

    `test_request_schemas_still_match_the_models_they_were_generated_from`
    covers request bodies only. `LlmConfigView` is generated from its model the
    same way and can drift the same way, so it is held to the same standard
    here rather than being trusted because it is a response.
    """
    on_disk = json.loads(
        (SCHEMAS_DIR / "LlmConfigView.schema.json").read_text(encoding="utf-8")
    )
    for key, value in LlmConfigView.model_json_schema().items():
        if key in ("title", "description"):
            continue
        assert on_disk.get(key) == value, f"LlmConfigView.schema.json drifted at {key!r}"


def test_the_verification_config_declares_the_two_schemas_it_came_from() -> None:
    """0111 decision 3, the sibling of the two tests above for the new path.

    Both shapes are **files** under `contracts/schemas/`, generated from their
    models, exactly as `0090` decision 2 required of `/config/llm`'s pair.
    The directory held 30 before this block and holds 32 after.
    """
    schemas = _contract()["components"]["schemas"]
    assert schemas["VerificationConfigRequest"] == {
        "$ref": "./schemas/VerificationConfigRequest.schema.json"
    }
    assert schemas["VerificationConfigView"] == {
        "$ref": "./schemas/VerificationConfigView.schema.json"
    }

    operation = _contract()["paths"][VERIFICATION_CONFIG_PATH]["post"]
    assert operation["requestBody"]["required"] is True
    assert operation["requestBody"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/VerificationConfigRequest"
    }
    for method in ("get", "post"):
        response = _contract()["paths"][VERIFICATION_CONFIG_PATH][method]["responses"]
        assert response["200"]["content"]["application/json"]["schema"] == {
            "$ref": "#/components/schemas/VerificationConfigView"
        }, method


def test_the_verification_view_schema_still_matches_the_model_it_came_from() -> None:
    """0111 decision 3, the response half of the drift pin.

    The same standard `LlmConfigView` is held to above, and worth restating
    for the same reason `P13-B` did: adding this test is what **creates** the
    tripwire, not what satisfies it. A schema file nothing compares is a file
    that can drift from its model silently.

    `sources` is the assertion that carries the most here. `0111` decision 3
    narrows it to `Literal["saved", "default"]` deliberately, and the two
    members `ConfigSource` carries that this machine cannot produce --
    `environment` and `unset` -- must therefore be absent from the wire.
    """
    on_disk = json.loads(
        (SCHEMAS_DIR / "VerificationConfigView.schema.json").read_text(encoding="utf-8")
    )
    for key, value in VerificationConfigView.model_json_schema().items():
        if key in ("title", "description"):
            continue
        assert on_disk.get(key) == value, (
            f"VerificationConfigView.schema.json drifted at {key!r}"
        )

    sources = on_disk["$defs"]["VerificationConfigSources"]["properties"]
    for field in ("verification_timeout_seconds", "scan_time_ms"):
        assert sources[field]["enum"] == ["saved", "default"], field


# --------------------------------------------------------------------------
# 0132 -- the simulation allowlist: the third config path, and the seam is real
# --------------------------------------------------------------------------


def test_sitl_config_is_declared_in_the_verification_config_shape() -> None:
    """0132 decisions 1 and 6: `/config/sitl` copies its sibling key for key.

    Compared to `/config/verification`'s existing declaration rather than to
    a copied literal, the form the result paths use: a later edit to either
    that leaves them disagreeing fails here, which a hand-copied expectation
    could not catch. The only differences are the two schema names and the
    prose -- every `401`, `422` and `500` is byte-for-byte the sibling's.
    """
    doc = _contract()
    sibling = doc["paths"][VERIFICATION_CONFIG_PATH]
    sitl = doc["paths"][SITL_CONFIG_PATH]

    assert list(sitl) == list(sibling) == ["get", "post"]
    for method in ("get", "post"):
        assert list(sitl[method]) == list(sibling[method]), method
        assert list(sitl[method]["responses"]) == list(sibling[method]["responses"]), method
        for code, response in sibling[method]["responses"].items():
            if code == "200":
                continue
            assert sitl[method]["responses"][code] == response, (method, code)
        assert sitl[method]["responses"]["200"]["content"]["application/json"]["schema"] == {
            "$ref": "#/components/schemas/SitlConfigView"
        }, method

    body = sitl["post"]["requestBody"]
    assert list(body) == list(sibling["post"]["requestBody"])
    assert body["required"] is True
    assert body["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/SitlConfigRequest"
    }

    schemas = doc["components"]["schemas"]
    assert schemas["SitlConfigRequest"] == {"$ref": "./schemas/SitlConfigRequest.schema.json"}
    assert schemas["SitlConfigView"] == {"$ref": "./schemas/SitlConfigView.schema.json"}


def test_the_sitl_config_view_schema_still_matches_the_model_it_came_from() -> None:
    """0132 decision 6, the response half of the drift pin, on `LlmConfigView`'s form.

    Adding this test is what **creates** the tripwire for the view file, not
    what satisfies it -- and it is one-directional by construction, which is
    `DEF-64`; the both-direction pin below is the local answer for this file.
    """
    on_disk = json.loads(
        (SCHEMAS_DIR / "SitlConfigView.schema.json").read_text(encoding="utf-8")
    )
    for key, value in SitlConfigView.model_json_schema().items():
        if key in ("title", "description"):
            continue
        assert on_disk.get(key) == value, f"SitlConfigView.schema.json drifted at {key!r}"


def test_sitl_config_schemas_match_their_models_in_both_directions() -> None:
    """0132 decision 6: a whole-dict comparison, both directions, for the two files.

    The generated-pair tuple iterates the MODEL's keys, so a model that drops
    a key the file carries -- `additionalProperties`, the `discriminator` --
    is invisible to it (`DEF-64`, open and unowned, `0131` decision 6). For
    this block's own two files the comparison is over the whole dictionary
    in both directions. `$schema` is popped because every generated sibling
    carries it as this repository's metadata and `model_json_schema()` never
    emits it -- precisely the key the one-directional tuple has never seen,
    and why a both-direction pin that forgot it could never pass; `title`
    and `description` because they are this repository's prose. A local
    strengthening scoped to two files, not a change to how twelve are held.

    **Amended at `P16-D` (`0136` decision 3), not weakened.** The entry's
    `required` list reads five names, `host` appended and nothing
    reordered; this pin fired on the regenerated files naming `host` as
    the extra item before the list below moved (`P16-D`'s evidence).
    """
    pairs: tuple[tuple[type[BaseModel], str], ...] = (
        (SitlConfigRequest, "SitlConfigRequest"),
        (SitlConfigView, "SitlConfigView"),
    )
    for model, name in pairs:
        on_disk = json.loads(
            (SCHEMAS_DIR / f"{name}.schema.json").read_text(encoding="utf-8")
        )
        assert on_disk.pop("$schema") == "https://json-schema.org/draft/2020-12/schema", name
        generated = model.model_json_schema()
        for prose in ("title", "description"):
            on_disk.pop(prose)
            generated.pop(prose, None)
        assert on_disk == generated, name
        assert on_disk["additionalProperties"] is False, name
        entry = on_disk["$defs"]["AdsTarget"]
        assert entry["additionalProperties"] is False, name
        assert entry["required"] == ["transport", "id", "ams_net_id", "port", "host"], name
        assert entry["properties"]["port"] == {
            "maximum": 65535,
            "minimum": 1,
            "title": "Port",
            "type": "integer",
        }, name
        assert entry["properties"]["host"]["type"] == "string", name


def test_sitl_config_transport_seam_is_a_union_of_one() -> None:
    """0128 decision 1, 0132 decision 2: the discriminator is on every entry
    from the first commit, as a discriminated union with ONE member.

    Pydantic 2.6.1 accepts the one-member union and emits `oneOf` with one
    entry plus `discriminator.propertyName == "transport"`, so the generated
    contract already carries the list OPC-UA's member is appended to.
    **5.0.0's OPC-UA gate record amends the count below to two** -- a second
    union member, a second `match` arm in the guard, a second `oneOf` entry
    here, its own address key in the uniqueness check, and a record; nothing
    else reshaped.
    """
    for name in ("SitlConfigRequest", "SitlConfigView"):
        on_disk = json.loads(
            (SCHEMAS_DIR / f"{name}.schema.json").read_text(encoding="utf-8")
        )
        items = on_disk["properties"]["targets"]["items"]
        assert len(items["oneOf"]) == 1, name
        assert items["oneOf"] == [{"$ref": "#/$defs/AdsTarget"}], name
        assert items["discriminator"]["propertyName"] == "transport", name
        assert on_disk["$defs"]["AdsTarget"]["properties"]["transport"] == {
            "const": "ads",
            "title": "Transport",
        }, name


def test_sitl_config_is_answered_by_this_repositorys_code_not_a_default_404(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0081 decision 4's producerless test, applied to the third config path.

    Both operations are driven live and answer in the declared shapes; the
    declared `422` is reachable. `AUTOMATIONAI_DATA_DIR` is redirected for
    the duration for the reason the `/config/llm` test above gives.
    """
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    headers = {"Authorization": "Bearer test-token"}

    read = client.get(SITL_CONFIG_PATH, headers=headers)
    assert read.status_code == 200
    assert read.json() == {"targets": []}
    jsonschema.validate(instance=read.json(), schema=load_schema("SitlConfigView.schema.json"))

    entry = {
        "transport": "ads",
        "id": "sim-1",
        "ams_net_id": "127.0.0.1.1.1",
        "port": 851,
        "host": "127.0.0.1",
    }
    written = client.post(SITL_CONFIG_PATH, headers=headers, json={"targets": [entry]})
    assert written.status_code == 200
    assert written.json() == {"targets": [entry]}
    jsonschema.validate(
        instance=written.json(), schema=load_schema("SitlConfigView.schema.json")
    )
    jsonschema.validate(
        instance={"targets": [entry]}, schema=load_schema("SitlConfigRequest.schema.json")
    )

    refused = client.post(SITL_CONFIG_PATH, headers=headers, json={"nope": 1})
    assert refused.status_code == 422
    jsonschema.validate(instance=refused.json(), schema=ERROR_ENVELOPE_SCHEMA)

    # Neither operation answers without the token: the config router is
    # mounted protected and the new path inherits it with no `main.py` edit.
    assert client.get(SITL_CONFIG_PATH).status_code == 401
    assert client.post(SITL_CONFIG_PATH, json={"targets": []}).status_code == 401


def test_config_is_answered_by_this_repositorys_code_not_a_default_404(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0081 decision 4's producerless test, applied to this block's path.

    A path declared in the contract and answered by FastAPI's own default
    handler is producerless surface. Both operations are driven live here, and
    the contrast case below is the same prefix with a segment nothing declares.

    `AUTOMATIONAI_DATA_DIR` is redirected for the duration because the `POST`
    below really does write the store's file, and `conftest.py`'s temp
    directory is session-wide: a saved value left behind here would be visible
    to `test_generate_route.py`'s provider-resolution tests. `config_path()`
    resolves on every call, which is what makes redirecting it work.
    """
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        headers = {"Authorization": "Bearer test-token"}

        read = client.get(CONFIG_PATH, headers=headers)
        assert read.status_code == 200
        assert set(read.json()) == {"effective", "sources", "saved"}

        written = client.post(CONFIG_PATH, headers=headers, json={"model": "m-1"})
        assert written.status_code == 200
        assert written.json()["saved"]["model"] == "m-1"

        # The declared 422 is reachable, which is what makes declaring it
        # honest (0027 decision 6).
        refused = client.post(CONFIG_PATH, headers=headers, json={"nope": 1})
        assert refused.status_code == 422
        jsonschema.validate(instance=refused.json(), schema=ERROR_ENVELOPE_SCHEMA)

        # FastAPI's default 404 for an undeclared path, for contrast: a body
        # that is not an ErrorEnvelope at all.
        undeclared = client.get("/config", headers=headers)
        assert undeclared.status_code == 404
        assert undeclared.json() == {"detail": "Not Found"}
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


# --------------------------------------------------------------------------
# 0177 -- the 5.0.0 envelope record: two settings pairs, the fifth and sixth
# config paths, each declared AND served in one change
# --------------------------------------------------------------------------


def _assert_config_pair_copies_the_verification_shape(
    path: str, request_schema: str, view_schema: str
) -> None:
    """The comparison `test_sitl_config_is_declared_in_the_verification_config_shape`
    makes, for a pair named by its path and its two schema names.

    Compared to `/config/verification`'s existing declaration rather than
    to a copied literal: a later edit to either that leaves them
    disagreeing fails here, which a hand-copied expectation could not
    catch. The only differences are the two schema names and the prose --
    every `401`, `422` and `500` is byte-for-byte the sibling's.
    """
    doc = _contract()
    sibling = doc["paths"][VERIFICATION_CONFIG_PATH]
    pair = doc["paths"][path]

    assert list(pair) == list(sibling) == ["get", "post"]
    for method in ("get", "post"):
        assert list(pair[method]) == list(sibling[method]), method
        assert list(pair[method]["responses"]) == list(sibling[method]["responses"]), method
        for code, response in sibling[method]["responses"].items():
            if code == "200":
                continue
            assert pair[method]["responses"][code] == response, (method, code)
        assert pair[method]["responses"]["200"]["content"]["application/json"]["schema"] == {
            "$ref": f"#/components/schemas/{view_schema}"
        }, method

    body = pair["post"]["requestBody"]
    assert list(body) == list(sibling["post"]["requestBody"])
    assert body["required"] is True
    assert body["content"]["application/json"]["schema"] == {
        "$ref": f"#/components/schemas/{request_schema}"
    }

    schemas = doc["components"]["schemas"]
    assert schemas[request_schema] == {"$ref": f"./schemas/{request_schema}.schema.json"}
    assert schemas[view_schema] == {"$ref": f"./schemas/{view_schema}.schema.json"}


def test_rag_config_is_declared_in_the_verification_config_shape() -> None:
    """0177 decisions 2 and 9: `/config/rag` copies its sibling key for key.

    Two pins rather than one loop over the two new paths, for the reason
    `0111` gave about the verb assertion: a loop would pass if both were
    wrong in the same way, and each failure here names its own path.
    """
    _assert_config_pair_copies_the_verification_shape(
        RAG_CONFIG_PATH, "RagConfigRequest", "RagConfigView"
    )


def test_mysql_config_is_declared_in_the_verification_config_shape() -> None:
    """0177 decisions 6, 7 and 9: `/config/mysql` copies its sibling key for key."""
    _assert_config_pair_copies_the_verification_shape(
        MYSQL_CONFIG_PATH, "MysqlConfigRequest", "MysqlConfigView"
    )


def test_rlm_config_is_declared_in_the_verification_config_shape() -> None:
    """`/config/rlm` follows the verification config contract shape."""
    _assert_config_pair_copies_the_verification_shape(
        RLM_CONFIG_PATH, "RlmConfigRequest", "RlmConfigView"
    )


def test_rules_config_is_declared_in_the_verification_config_shape() -> None:
    """0178 Q4: `/config/rules` copies its sibling key for key.

    The seventh path on the same form as the fifth and sixth: the only
    differences from `/config/verification`'s declaration are the two
    schema names and the prose, and every `401`, `422` and `500` object is
    byte-for-byte the sibling's.
    """
    _assert_config_pair_copies_the_verification_shape(
        RULES_CONFIG_PATH, "RulesConfigRequest", "RulesConfigView"
    )


def test_rag_config_is_answered_by_this_repositorys_code_not_a_default_404(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0081 decision 4's producerless test, applied to the fifth config path.

    Both operations are driven live and answer in the declared shapes; the
    declared `422` is reachable; and a published address `0177` decision 5
    fixes comes into force from the resolver, with `sources` saying so.
    `AUTOMATIONAI_DATA_DIR` is redirected for the duration for the reason
    the `/config/llm` test above gives.
    """
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    headers = {"Authorization": "Bearer test-token"}

    read = client.get(RAG_CONFIG_PATH, headers=headers)
    assert read.status_code == 200
    assert set(read.json()) == {"effective", "sources", "saved"}
    assert read.json()["sources"] == {
        "provider": "unset",
        "endpoint": "unset",
        "model": "unset",
        "credential_name": "unset",
    }
    jsonschema.validate(instance=read.json(), schema=load_schema("RagConfigView.schema.json"))

    request = {"provider": "voyage", "model": "voyage-3"}
    written = client.post(RAG_CONFIG_PATH, headers=headers, json=request)
    assert written.status_code == 200
    body = written.json()
    assert body["saved"] == {
        "provider": "voyage",
        "endpoint": None,
        "model": "voyage-3",
        "credential_name": None,
    }
    assert body["effective"]["endpoint"] == "https://api.voyageai.com/v1"
    assert body["sources"] == {
        "provider": "saved",
        "endpoint": "default",
        "model": "saved",
        "credential_name": "unset",
    }
    jsonschema.validate(instance=body, schema=load_schema("RagConfigView.schema.json"))
    jsonschema.validate(instance=request, schema=load_schema("RagConfigRequest.schema.json"))

    # The declared 422 is reachable: a provider outside the four.
    refused = client.post(RAG_CONFIG_PATH, headers=headers, json={"provider": "anthropic"})
    assert refused.status_code == 422
    jsonschema.validate(instance=refused.json(), schema=ERROR_ENVELOPE_SCHEMA)

    # FastAPI's default 404 for an undeclared sibling segment, for contrast.
    undeclared = client.get("/config/embeddings", headers=headers)
    assert undeclared.status_code == 404
    assert undeclared.json() == {"detail": "Not Found"}

    # Neither operation answers without the token: the config router is
    # mounted protected and the new path inherits it with no `main.py` edit.
    assert client.get(RAG_CONFIG_PATH).status_code == 401
    assert client.post(RAG_CONFIG_PATH, json={}).status_code == 401


def test_mysql_config_is_answered_by_this_repositorys_code_not_a_default_404(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0081 decision 4's producerless test, applied to the sixth config path.

    Both operations are driven live and answer in the declared shapes; the
    declared `422` is reachable two ways, an unknown key and a port sent as
    a numeric string (`0177` decision 7: strict, never coerced).
    """
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    headers = {"Authorization": "Bearer test-token"}

    read = client.get(MYSQL_CONFIG_PATH, headers=headers)
    assert read.status_code == 200
    assert read.json() == {"connections": []}
    jsonschema.validate(instance=read.json(), schema=load_schema("MysqlConfigView.schema.json"))

    entry = {
        "name": "plant-db",
        "host": "db.plant.internal",
        "port": 3306,
        "database": "mes",
        "user": "reader",
        "credential_name": "mes-reader",
    }
    written = client.post(MYSQL_CONFIG_PATH, headers=headers, json={"connections": [entry]})
    assert written.status_code == 200
    assert written.json() == {"connections": [entry]}
    jsonschema.validate(
        instance=written.json(), schema=load_schema("MysqlConfigView.schema.json")
    )
    jsonschema.validate(
        instance={"connections": [entry]},
        schema=load_schema("MysqlConfigRequest.schema.json"),
    )

    refused = client.post(MYSQL_CONFIG_PATH, headers=headers, json={"nope": 1})
    assert refused.status_code == 422
    jsonschema.validate(instance=refused.json(), schema=ERROR_ENVELOPE_SCHEMA)

    as_a_string = dict(entry, port="3306")
    coerced = client.post(MYSQL_CONFIG_PATH, headers=headers, json={"connections": [as_a_string]})
    assert coerced.status_code == 422

    undeclared = client.get("/config/database", headers=headers)
    assert undeclared.status_code == 404
    assert undeclared.json() == {"detail": "Not Found"}

    assert client.get(MYSQL_CONFIG_PATH).status_code == 401
    assert client.post(MYSQL_CONFIG_PATH, json={"connections": []}).status_code == 401


def test_rules_config_is_answered_by_this_repositorys_code_not_a_default_404(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0081 decision 4's producerless test, applied to the seventh config path.

    Both operations are driven live and answer in the declared shapes; the
    declared `422` is reachable two ways -- a page the library does not
    hold, and a page for another language (`0178` determination 5); and
    the shipped default `0178` determination 4 fixes comes into force from
    the resolver, with `sources` saying so. `AUTOMATIONAI_DATA_DIR` is
    redirected for the duration for the reason the `/config/llm` test
    above gives.
    """
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    headers = {"Authorization": "Bearer test-token"}

    read = client.get(RULES_CONFIG_PATH, headers=headers)
    assert read.status_code == 200
    assert set(read.json()) == {"library", "effective", "sources", "saved"}
    assert [page["id"] for page in read.json()["library"]] == [
        "cpp_twincat",
        "csharp_twincat",
        "quickscript_wonderware",
        "sql_mysql",
        "st_twincat",
    ]
    assert read.json()["effective"]["st"] == "st_twincat"
    assert read.json()["sources"] == {
        "st": "default",
        "quickscript": "default",
        "sql": "default",
        "cpp": "default",
        "csharp": "default",
    }
    jsonschema.validate(instance=read.json(), schema=load_schema("RulesConfigView.schema.json"))

    request = {"selection": {"st": "st_twincat"}}
    written = client.post(RULES_CONFIG_PATH, headers=headers, json=request)
    assert written.status_code == 200
    body = written.json()
    assert body["saved"]["st"] == "st_twincat"
    assert body["effective"]["st"] == "st_twincat"
    assert body["sources"]["st"] == "saved"
    jsonschema.validate(instance=body, schema=load_schema("RulesConfigView.schema.json"))
    jsonschema.validate(instance=request, schema=load_schema("RulesConfigRequest.schema.json"))

    # The declared 422 is reachable two ways: a page the library does not
    # hold, and a page for another language.
    refused = client.post(
        RULES_CONFIG_PATH, headers=headers, json={"selection": {"st": "st_siemens"}}
    )
    assert refused.status_code == 422
    jsonschema.validate(instance=refused.json(), schema=ERROR_ENVELOPE_SCHEMA)
    wrong_slot = client.post(
        RULES_CONFIG_PATH, headers=headers, json={"selection": {"sql": "st_twincat"}}
    )
    assert wrong_slot.status_code == 422

    # FastAPI's default 404 for an undeclared sibling segment, for contrast.
    undeclared = client.get("/config/rule-pages", headers=headers)
    assert undeclared.status_code == 404
    assert undeclared.json() == {"detail": "Not Found"}

    # Neither operation answers without the token: the config router is
    # mounted protected and the new path inherits it with no `main.py` edit.
    assert client.get(RULES_CONFIG_PATH).status_code == 401
    assert client.post(RULES_CONFIG_PATH, json={"selection": {}}).status_code == 401


# --------------------------------------------------------------------------
# 0101 -- the requirements list: two paths, three operations, and both served
# --------------------------------------------------------------------------

REQUIREMENTS_PATH = "/requirements"
REQUIREMENTS_EXTRACT_PATH = "/requirements/extract"
#: `P14-G`, `0113` decision 4: the third path under this prefix and the fourth
#: operation, by ADDITION only. `0107` decision 3's bound is "no path, method,
#: schema or property is removed or narrowed", which an addition satisfies.
REQUIREMENTS_FORMALIZE_PATH = "/requirements/formalize"


def test_the_only_requirements_paths_are_the_three_the_records_authorise() -> None:
    """0101 decision 3 and 0113 decision 4: minimally means minimally.

    `0081` decision 4 bounds each envelope opening to what a block actually
    needs. `0101` authorised three operations on two paths; `0113` decision 4
    adds a fourth operation on a third path, and this test is **renamed in the
    same commit** rather than quietly widened -- the procedure `P14-D` and
    `P14-E` each used on `smv.py`'s surface test. A path or operation under
    this prefix appearing without a record still fails here, which is a halt
    condition `P13-H`'s brief named by name rather than a tidiness rule.
    """
    doc = _contract()
    paths = sorted(p for p in doc["paths"] if p.split("/")[1] == "requirements")
    assert paths == [
        REQUIREMENTS_PATH,
        REQUIREMENTS_EXTRACT_PATH,
        REQUIREMENTS_FORMALIZE_PATH,
    ]
    assert list(doc["paths"][REQUIREMENTS_PATH]) == ["get", "post"]
    assert list(doc["paths"][REQUIREMENTS_EXTRACT_PATH]) == ["post"]
    assert list(doc["paths"][REQUIREMENTS_FORMALIZE_PATH]) == ["post"]


def test_requirements_declares_no_verb_the_envelope_has_never_carried() -> None:
    """0101 decision 3: `POST` for the save, not `PUT` or `PATCH`.

    Not taste, and not re-decided here. `contracts/openapi.json` declares
    `get` and `post` and nothing else across every path, and the
    deliverable-codes pin above asserts every `422`-declaring operation is a
    `post` -- so a body-taking `PUT` would fail a pin that may not be
    weakened. Asserted over the WHOLE document rather than over these two
    paths, because the property is the document's.
    """
    verbs = {method for item in _contract()["paths"].values() for method in item}
    assert verbs == {"get", "post"}


def test_requirements_extract_is_declared_in_the_verify_submit_shape() -> None:
    """0101 decision 3: `202` + `Job`, "exactly as POST /verify does".

    Compared to the existing declaration rather than to a copied literal: a
    later edit to either one that leaves them disagreeing fails here, which a
    hand-copied expectation could not catch. That is the form
    `test_verify_result_is_declared_in_the_generate_result_shape` uses.
    """
    doc = _contract()
    verify = doc["paths"]["/verify"]["post"]
    extract = doc["paths"][REQUIREMENTS_EXTRACT_PATH]["post"]

    assert list(extract) == list(verify) == ["summary", "requestBody", "responses"]
    assert extract["requestBody"]["required"] == verify["requestBody"]["required"]
    assert list(extract["responses"]) == list(verify["responses"])

    for code in ("401", "422", "500"):
        assert extract["responses"][code]["content"]["application/json"][
            "schema"
        ] == {"$ref": "#/components/schemas/ErrorEnvelope"}, code

    # The one deliberate difference: each submit path names its own body.
    assert extract["requestBody"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/RequirementsExtractRequest"
    }
    # And the ACCEPTED envelope is the same shape it copied: the same status
    # carrying the same Job schema. The description is the one part that
    # legitimately differs -- each names the kind of job it just minted -- so
    # comparing the whole object would pin prose and call it a contract.
    assert extract["responses"]["202"]["content"] == (
        verify["responses"]["202"]["content"]
    )
    assert extract["responses"]["202"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/Job"
    }


def test_requirements_declares_the_three_schemas_it_was_given() -> None:
    """0101 decision 3 gave two; 0113 decision 4 gives the third, and this test
    is renamed in the same commit so its name states the count it asserts."""
    schemas = _contract()["components"]["schemas"]
    assert schemas["RequirementSet"] == {
        "$ref": "./schemas/RequirementSet.schema.json"
    }
    assert schemas["RequirementsExtractRequest"] == {
        "$ref": "./schemas/RequirementsExtractRequest.schema.json"
    }
    assert schemas["RequirementsFormalizeRequest"] == {
        "$ref": "./schemas/RequirementsFormalizeRequest.schema.json"
    }
    for name in (
        "RequirementSet",
        "RequirementsExtractRequest",
        "RequirementsFormalizeRequest",
    ):
        assert (SCHEMAS_DIR / f"{name}.schema.json").is_file(), name


def test_the_requirement_schema_finally_has_a_consumer() -> None:
    """0101 decision 3, and the distinction its own first draft got wrong.

    `Requirement.schema.json` was **registered** in `components.schemas` and
    **consumed** by nothing: no path body and no other schema pointed at it.
    The naive substring count answered one, and that one hit was the
    components entry pointing at the FILE rather than a consumer pointing at
    the schema. `RequirementSet.schema.json` is the first real consumer, which
    is what makes this a growth of the declared surface.

    Asserted at the file level, which is where the reference actually lives:
    `GraphResult.schema.json` refs `GraphNode.schema.json` the same way, and
    `openapi.json`'s own components entries stay `$ref`s to files throughout.
    """
    requirement_set = load_schema("RequirementSet.schema.json")
    assert requirement_set["properties"]["requirements"]["items"] == {
        "$ref": "./Requirement.schema.json"
    }

    # And the resolution is real rather than textual: the ref resolves in the
    # same registry every other cross-file ref in this repository resolves in.
    # Annotated rather than inferred, for the reason the `pairs` tuple above
    # is: mypy reads a heterogeneous literal as `dict[str, Collection[str]]`,
    # and unpacking that into the `broken` literal below is an error the gate
    # catches. The annotation is the fix, not a cast.
    payload: dict[str, Any] = {
        "approval": "draft",
        "source": "requirements-extract:job-1234abcd",
        "requirements": [
            {
                "id": "REQ-001",
                "text": "The pump stops on a high-level alarm.",
                "kind": "safety",
                "source": "requirements-extract:job-1234abcd",
                "formalizable": True,
                "formal_property": None,
            }
        ],
        "warnings": [],
    }
    jsonschema.Draft7Validator(requirement_set, registry=REGISTRY).validate(payload)

    # The ref is LOAD-BEARING: a requirement the referenced schema refuses is
    # refused here too, which a ref that resolved to nothing would not be.
    broken: dict[str, Any] = {
        **payload,
        "requirements": [{**payload["requirements"][0], "kind": "not-a-kind"}],
    }
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.Draft7Validator(requirement_set, registry=REGISTRY).validate(broken)


def test_requirements_is_answered_by_this_repositorys_code_not_a_default_404(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """0101 decision 3: the declared operations are SERVED, not just declared.

    `0026` decision 8's failure -- "a control that exists in a document and
    not in the machine" -- with the contrast made explicit at the end.

    `AUTOMATIONAI_DATA_DIR` is redirected because the session directory is
    shared: a requirement set left behind here would be visible to
    `test_verify_route.py`'s approval-gate tests. `requirements_path()`
    resolves on every call, which is what makes redirecting it work.
    """
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        headers = {"Authorization": "Bearer test-token"}

        # Nothing drafted yet: a 404 that IS an ErrorEnvelope, carrying the
        # code that tells this apart from a file that will not parse.
        empty = client.get(REQUIREMENTS_PATH, headers=headers)
        assert empty.status_code == 404
        jsonschema.validate(instance=empty.json(), schema=ERROR_ENVELOPE_SCHEMA)
        assert empty.json()["code"] == "ERR_REQUIREMENTS_NOT_FOUND"

        document = {
            "approval": "draft",
            "source": "typed by hand",
            "requirements": [],
            "warnings": [],
        }
        written = client.post(REQUIREMENTS_PATH, headers=headers, json=document)
        assert written.status_code == 200
        assert written.json()["source"] == "typed by hand"

        read = client.get(REQUIREMENTS_PATH, headers=headers)
        assert read.status_code == 200
        assert read.json() == written.json()

        # The declared 422 is reachable on BOTH body-taking operations, which
        # is what makes declaring it honest (0027 decision 6).
        assert (
            client.post(
                REQUIREMENTS_PATH, headers=headers, json={"nope": 1}
            ).status_code
            == 422
        )
        refused = client.post(
            REQUIREMENTS_EXTRACT_PATH, headers=headers, json={"nope": 1}
        )
        assert refused.status_code == 422
        jsonschema.validate(instance=refused.json(), schema=ERROR_ENVELOPE_SCHEMA)

        # The extract path declares POST and nothing else, and the machine
        # agrees: a GET there is a 405, not a 200 nobody declared.
        assert client.get(REQUIREMENTS_EXTRACT_PATH, headers=headers).status_code == 405

        # `P14-G`, and the same two questions asked of the third path. A
        # declared 422 that nothing can reach is a declaration about a machine
        # that does not exist (`0027` decision 6), and the whole point of
        # opening the envelope by addition is that each addition is honest.
        refused_formalize = client.post(
            REQUIREMENTS_FORMALIZE_PATH, headers=headers, json={"nope": 1}
        )
        assert refused_formalize.status_code == 422
        jsonschema.validate(
            instance=refused_formalize.json(), schema=ERROR_ENVELOPE_SCHEMA
        )
        assert (
            client.get(REQUIREMENTS_FORMALIZE_PATH, headers=headers).status_code == 405
        )
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


# ---------------------------------------------------------------------------
# P13-H2 -- the repair trace's address (0102 decision 2, 0103 decision 3)
#
# The THIRD opening of the frozen envelope at 2.0.0, and the smallest of the
# three: one operation on the existing `/generate/{job_id}` family, one new
# schema, no new prefix. The report half needed no address at all -- 
# `GET /verify/{job_id}/result` has been declared, served and reachable since
# `P13-F` and the page had simply never called it.
# ---------------------------------------------------------------------------

GENERATE_REPAIR_PATH = "/generate/{job_id}/repair"


def test_the_only_generate_paths_are_the_four_the_records_authorise() -> None:
    """0102 decision 2: minimally means minimally, `/verify`'s pin a fourth time.

    `0081` decision 4 bounds each opening to what a block actually needs. This
    record authorises exactly ONE new operation, on the family that already
    carries `result`, `diff` and `apply`. A fifth member appearing under this
    prefix without a record fails here -- a halt condition `P13-H2`'s brief
    names by name rather than a general tidiness rule.

    **Not `/repair/{job_id}`**, and that is asserted below rather than left to
    prose: the id is the GENERATION job's, because `0097` decision 1 puts the
    loop inside that job and there is no repair job. Hanging it off a name
    that says *repair job* would be the untruth `0101` decision 3 refused when
    it declined `GET /requirements/{id}`. `/repair` also stays the hollow
    address `0097` decision 1 deliberately left it as.
    """
    doc = _contract()
    generate_paths = sorted(
        p for p in doc["paths"] if p.split("/")[1] == "generate"
    )
    assert generate_paths == [
        "/generate",
        "/generate/{job_id}/apply",
        "/generate/{job_id}/diff",
        GENERATE_REPAIR_PATH,
        "/generate/{job_id}/result",
    ]
    assert list(doc["paths"][GENERATE_REPAIR_PATH]) == ["get"]

    # `/repair` gained no body and no result path. `0097` decision 1 declined
    # them and `0102` decision 2 declined them again BY NAME; a third opinion
    # takes its own record rather than arriving as a quiet reversal.
    repair_paths = sorted(p for p in doc["paths"] if p.split("/")[1] == "repair")
    assert repair_paths == ["/repair"]
    assert list(doc["paths"]["/repair"]) == ["post"]


def test_the_repair_trace_is_declared_in_the_generate_result_shape() -> None:
    """0102 decision 2: the fourth family member follows the first exactly.

    Compared to the existing declaration rather than to a copied literal: a
    later edit to either one that leaves them disagreeing fails here, which a
    hand-copied expectation could not catch. Same form as
    `test_verify_result_is_declared_in_the_generate_result_shape` and
    `test_requirements_extract_is_declared_in_the_verify_submit_shape`.
    """
    doc = _contract()
    result = doc["paths"]["/generate/{job_id}/result"]["get"]
    repair = doc["paths"][GENERATE_REPAIR_PATH]["get"]

    assert repair["parameters"] == result["parameters"]
    assert list(repair["responses"]) == list(result["responses"])

    for code in ("401", "404", "500"):
        assert repair["responses"][code]["content"]["application/json"][
            "schema"
        ] == {"$ref": "#/components/schemas/ErrorEnvelope"}, code

    # The one deliberate difference: each read path names its own 200 body.
    assert repair["responses"]["200"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/RepairTrace"
    }


def test_the_repair_trace_declares_the_one_schema_it_was_given() -> None:
    """0102 decision 2: one new schema, registered against its file."""
    schemas = _contract()["components"]["schemas"]

    assert schemas["RepairTrace"] == {"$ref": "./schemas/RepairTrace.schema.json"}
    assert (SCHEMAS_DIR / "RepairTrace.schema.json").is_file()


def _resolved(node: dict[str, object], defs: dict[str, object]) -> dict[str, object] | None:
    """One schema node with its `$ref` and its nullable wrapper removed.

    The two sides of the comparison below say the same thing differently: the
    contract file inlines every nested shape, and pydantic emits a `$ref` into
    `$defs` and wraps an optional field in `anyOf: [..., {"type": "null"}]`.
    Neither difference is a disagreement, so both are normalised away here
    rather than being special-cased at each call.
    """
    if not isinstance(node, dict):
        return None
    ref = node.get("$ref")
    if isinstance(ref, str):
        target = defs.get(ref.rsplit("/", 1)[-1])
        return target if isinstance(target, dict) else None
    any_of = node.get("anyOf")
    if isinstance(any_of, list):
        branches = [
            resolved
            for branch in any_of
            if isinstance(branch, dict) and branch.get("type") != "null"
            for resolved in (_resolved(branch, defs),)
            if resolved is not None
        ]
        return branches[0] if len(branches) == 1 else None
    return node


def _object_under(
    node: object, defs: dict[str, object]
) -> dict[str, object] | None:
    """The object shape a property carries, through any array nesting, or `None`.

    `unknown_req_ids` is an array of strings and yields `None`; `failures` is an
    array of objects and yields the failure shape; `counterexample` is an
    optional object and yields the counterexample shape.
    """
    resolved = _resolved(node, defs) if isinstance(node, dict) else None
    if resolved is None:
        return None
    # The contract file spells a nullable field `"type": ["object", "null"]`
    # where pydantic spells it `anyOf`. Both mean the same thing, so both
    # normalise to the non-null half here.
    declared = resolved.get("type")
    kinds = set(declared) if isinstance(declared, list) else {declared}
    if "array" in kinds:
        return _object_under(resolved.get("items"), defs)
    if "object" in kinds and isinstance(resolved.get("properties"), dict):
        return resolved
    return None


def _required(node: dict[str, object]) -> set[str]:
    """One node's `required` list as a set of names.

    A typed accessor rather than a silencer: `dict[str, object].get` hands back
    `object`, and the two ways to make that a `set[str]` are to assert what it
    really is or to suppress the complaint. `E11` forbids the second, and the
    assertion catches a schema whose `required` is not a list at all -- which
    is a real malformation, not a typing artefact.
    """
    declared = node.get("required", ())
    assert isinstance(declared, (list, tuple)), declared
    return {str(name) for name in declared}


def _shapes_agree(
    schema_node: dict[str, object],
    model_node: dict[str, object],
    defs: dict[str, object],
    path: str,
) -> int:
    """Compare one object level, then every object level under it.

    Returns how many object levels were compared, so the caller can assert that
    the walk actually descended rather than agreeing vacuously at the root --
    a recursive check that silently stopped early is exactly the shape of the
    gap this function replaces.
    """
    schema_properties = schema_node["properties"]
    model_properties = model_node["properties"]
    assert isinstance(schema_properties, dict) and isinstance(model_properties, dict)

    assert set(schema_properties) == set(model_properties), path
    assert _required(schema_node) == _required(model_node), path
    assert schema_node.get("additionalProperties") is False, path
    assert model_node.get("additionalProperties") is False, path

    compared = 1
    for name in sorted(schema_properties):
        # The contract file is fully inlined, so it needs no `$defs`.
        under_schema = _object_under(schema_properties[name], {})
        under_model = _object_under(model_properties[name], defs)
        assert (under_schema is None) == (under_model is None), f"{path}.{name}"
        if under_schema is not None and under_model is not None:
            compared += _shapes_agree(
                under_schema, under_model, defs, f"{path}.{name}"
            )
    return compared


def test_the_repair_trace_schema_and_its_model_agree() -> None:
    """0102's halt condition, held as a test.

    The schema mirrors `backend.app.repair.models.RepairTrace`, and the
    direction of authority is fixed: **the model is not edited to fit the
    schema.** If they cannot be made to agree, the mismatch is the finding.

    **Extended at `P14-I` from two hand-written levels to the WHOLE NESTED
    SHAPE, as a general rule** (`0115` decision 5, gap `F6`). The comparison
    used to check the trace's own properties and then the iteration's, and
    stop. `RepairFailure` sits one level further down at
    `iterations[].failures[]`, and was compared by **nothing** -- so a field
    added to the model and not to the schema left preflight green, and the
    populated round trip in `test_repair_trace_route.py` would have caught it
    only if its fixture happened to populate the new field, which no rule made
    it do.

    It is written as a rule over the nested shape rather than as an assertion
    about the one field `P14-I` adds, for the reason `P14-H`'s `E2` gave about
    the error-box lists: naming one field would not stop the next block meeting
    the same wall one level lower.
    """
    schema = load_schema("RepairTrace.schema.json")
    generated = RepairTrace.model_json_schema()
    defs = generated.get("$defs", {})

    levels = _shapes_agree(schema, generated, defs, "RepairTrace")

    # Root, iteration, edit, failure, counterexample, state, assignment. The
    # count is asserted because a walk that agreed at the root and descended
    # nowhere would otherwise pass silently -- which is the defect being fixed.
    assert levels == 7, levels


def test_the_repair_trace_is_answered_by_this_repositorys_code_not_a_default_404() -> (
    None
):
    """0102 decision 2: the declared operation is SERVED, not just declared.

    `0026` decision 8's failure -- "a control that exists in a document and not
    in the machine" -- and the distinction this test exists to make is sharper
    here than anywhere else in this file, because **both answers are 404**. A
    path FastAPI does not serve also answers 404, so status alone cannot tell
    a served refusal from an unserved address. The error CODE is what does:
    `ERR_GENERATE_JOB_NOT_FOUND` is a string only this repository's code can
    produce, and a default 404 carries no `ErrorEnvelope` at all.

    **`AUTOMATIONAI_DATA_DIR` is deliberately NOT redirected here**, unlike its
    sibling above, and the difference is the trap `test_requirements_route.py`
    records: `JobStore` caches its initialisation, so moving the directory
    mid-session leaves this route reading a database whose schema was never
    created -- `sqlite3.OperationalError: no such table: jobs`, which is what
    this test did on its first run. Nothing needs redirecting: the job id
    below does not exist, so the lookup refuses before any trace is read and
    no file is written for a later module to find.
    """
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        headers = {"Authorization": "Bearer test-token"}

        answered = client.get(
            "/generate/job-nosuchjob/repair", headers=headers
        )
        assert answered.status_code == 404
        jsonschema.validate(instance=answered.json(), schema=ERROR_ENVELOPE_SCHEMA)
        assert answered.json()["code"] == "ERR_GENERATE_JOB_NOT_FOUND"

        # The contrast: an address this repository does NOT serve. Same status,
        # and no envelope behind it.
        unserved = client.get("/generate/job-nosuchjob/nothing", headers=headers)
        assert unserved.status_code == 404
        assert "code" not in unserved.json()

        # The path declares GET and nothing else, and the machine agrees.
        assert (
            client.post(
                "/generate/job-nosuchjob/repair", headers=headers, json={}
            ).status_code
            == 405
        )
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


# --------------------------------------------------------------------------
# 0130 / 0131 -- the 4.0.0 envelope opening: both SITL bodies typed, a batch
# result address, and two write routes that stop claiming success
# --------------------------------------------------------------------------

SITL_RESULT_PATH = "/sitl/{job_id}/result"

#: `0136` decision 4, answered at `P16-D`'s approval gate: the connection
#: pre-flight is a route under this prefix and also runs on both write
#: routes. Spelled here for the reason the config constants above are.
SITL_PREFLIGHT_PATH = "/sitl/preflight"

#: `0138` decision 6, answered at `P16-F`'s approval gate on the RICHER of
#: the two options put: the staged deploy's record has an address of its
#: own, readable from the end of staging onward rather than only once the
#: job succeeds, so a page can guide the engineer while the job watches.
#: That AMENDS `0130` decision 5's *no second result address is owed* by
#: ADDITION -- nothing was owed, and one was chosen anyway.
SITL_DEPLOY_RESULT_PATH = "/sitl/deploy/{job_id}/result"

#: `0142` decision 5, answered at `P16-E`'s approval gate: the drafted
#: test-case set is stored at one fixed key and reviewed through the pair
#: of operations the requirements document already has -- a `get` that
#: serves it and a `post` that replaces it with a reviewed one. No approve
#: route (`0101` decision 3).
SITL_CASES_PATH = "/sitl/cases"

#: The submit half, in `POST /requirements/formalize`'s shape.
SITL_CASES_GENERATE_PATH = "/sitl/cases/generate"

#: `P16-H` (`0149` decisions 3 and 7, resourced by `0150` decision 1). The
#: telemetry replay import and the address its cases are read back from.
SITL_REPLAY_PATH = "/sitl/replay"
SITL_REPLAY_RESULT_PATH = "/sitl/replay/{job_id}/result"


def test_sitl_declares_the_request_bodies_it_always_promised() -> None:
    """0131 decision 1 (0130 decision 6): the frozen document catches up.

    Both routes have declared a `422` since `0026` for a body the document
    never declared -- and the MACHINE always had one, because `payload: dict`
    renders as a required free-form object. The document was the half that
    was wrong. Both bodies are now typed and registered against their files,
    in the form `POST /verify` established at `0087`.
    """
    doc = _contract()
    for path, name in (
        ("/sitl/deploy", "SitlDeployRequest"),
        ("/sitl/run", "SitlRunRequest"),
    ):
        body = doc["paths"][path]["post"]["requestBody"]
        assert body["required"] is True, path
        assert body["content"]["application/json"]["schema"] == {
            "$ref": f"#/components/schemas/{name}"
        }, path
        assert doc["components"]["schemas"][name] == {
            "$ref": f"./schemas/{name}.schema.json"
        }, name


def test_sitl_deploy_declares_a_job_at_200_and_keeps_the_200() -> None:
    """0130 decision 5: the `200` gains content and does not move.

    Removing a declared status code is a contract removal, which `0128`
    decision 3's additive-only bound forbids, so `/sitl/deploy` keeps the
    `200` it has declared since `0026` while every other job-returning route
    answers `202`. The mismatch is inherited and recorded, not chosen; a
    later block that "fixes" it to `202` fails here and is sent to a record.
    """
    doc = _contract()
    deploy = doc["paths"]["/sitl/deploy"]["post"]["responses"]
    assert "202" not in deploy
    assert deploy["200"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/Job"
    }
    # `/sitl/run` was already `202`/`Job` and is unchanged.
    assert doc["paths"]["/sitl/run"]["post"]["responses"]["202"]["content"][
        "application/json"
    ]["schema"] == {"$ref": "#/components/schemas/Job"}


def test_both_sitl_write_routes_declare_the_refusal_they_produce() -> None:
    """0130 decision 3: `400` on both, and it is the SAME refusal.

    The machine produces it -- `test_sitl_route.py` drives each route -- and
    a code the machine produces that the document does not declare is the
    "error half is owed" failure `0026` decision 8 named. Declared in the
    `ErrorEnvelope`, exactly as the four existing `400`s are.
    """
    doc = _contract()
    deploy_400 = doc["paths"]["/sitl/deploy"]["post"]["responses"]["400"]
    run_400 = doc["paths"]["/sitl/run"]["post"]["responses"]["400"]
    assert deploy_400 != run_400, (
        "since `P16-F` the two write routes refuse differently, and the "
        "document says so rather than declaring a refusal one of them "
        "cannot produce"
    )
    for response in (deploy_400, run_400):
        assert response["content"]["application/json"]["schema"] == {
            "$ref": "#/components/schemas/ErrorEnvelope"
        }
    # The RUN route refuses FOUR ways since `P16-G` (`0144` decision 8 row 1),
    # in the order it refuses them: the guard's two, then the pre-flight's two.
    # It was five; the fifth said the target was fine and this version had
    # nothing to hand it to, and the run executor is what it was waiting for,
    # so a reachable running target is now submitted rather than refused.
    # Everything the RUN refuses for a reason the pre-flight cannot see is
    # decided inside the job and reported on its row, which is why those codes
    # are not in this description and must not be added to it.
    run_description = run_400["description"]
    run_positions = [
        run_description.index(code)
        for code in (
            "ERR_SITL_NO_TARGET_REGISTERED",
            "ERR_SITL_TARGET_NOT_REGISTERED",
            "ERR_SITL_TARGET_UNREACHABLE",
            "ERR_SITL_TARGET_NOT_RUNNING",
        )
    ]
    assert run_positions == sorted(run_positions)
    # The DEPLOY route refuses four ways and, since `P16-F`, no longer
    # refuses a target whose runtime is stopped or not yet activated:
    # waiting for exactly that is what the job it submits does (`0138`
    # decision 4). The project check is new and sits between the guard and
    # the pre-flight, so a deploy that cannot work never opens a socket.
    deploy_description = deploy_400["description"]
    deploy_positions = [
        deploy_description.index(code)
        for code in (
            "ERR_SITL_NO_TARGET_REGISTERED",
            "ERR_SITL_TARGET_NOT_REGISTERED",
            "ERR_SITL_PROJECT_NOT_INDEXED",
            "ERR_SITL_TARGET_UNREACHABLE",
        )
    ]
    assert deploy_positions == sorted(deploy_positions)
    assert "ERR_SITL_TARGET_NOT_RUNNING" not in deploy_description
    assert "ERR_SITL_PROJECT_NOT_INDEXED" not in run_description
    for description in (deploy_description, run_description):
        assert "NO_TRANSPORT" not in description


def test_sitl_result_is_declared_in_the_generate_result_shape() -> None:
    """0130 decision 2, 0128 decision 3: the third result path follows the first.

    Compared to the existing declaration rather than to a copied literal, the
    form `test_verify_result_is_declared_in_the_generate_result_shape` set: a
    later edit to either one that leaves them disagreeing fails here.
    """
    doc = _contract()
    generate = doc["paths"][GENERATE_RESULT_PATH]["get"]
    sitl = doc["paths"][SITL_RESULT_PATH]["get"]

    assert list(sitl) == list(generate) == ["summary", "parameters", "responses"]
    assert sitl["parameters"] == generate["parameters"]
    assert list(sitl["responses"]) == list(generate["responses"])

    for code in ("401", "404", "500"):
        assert sitl["responses"][code]["content"]["application/json"]["schema"] == {
            "$ref": "#/components/schemas/ErrorEnvelope"
        }, code

    # The one deliberate difference: each result path names the artefact its
    # own job produces -- and here it is a BATCH, `SitlRunResult`, not a bare
    # `SitlResult` (`0130` decision 2: a batch of one is a single case, so
    # this shape never has to be reopened; the reverse is not true).
    assert sitl["responses"]["200"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/SitlRunResult"
    }


def test_the_only_sitl_paths_are_the_nine_the_records_authorise() -> None:
    """0128 decision 3 and 0130: minimally means minimally, a fifth time.

    Two existing posts and one new get. The allowlist configuration surface
    is deliberately NOT here: `0130` decision 1 moved it whole to `P16-B`,
    under `P16-B`'s own record, because a path declared here and not served
    fails `test_the_served_path_set_is_exactly_the_frozen_path_set` above and
    cannot be served without the store that record gives to `P16-B`.

    **Amended at `P16-D` (`0136` decision 4), not weakened.** The list is
    now four paths because the fourth has the record this docstring asked
    for by name: `POST /sitl/preflight`, the connection pre-flight, under
    the `/sitl/` prefix beside the routes it protects and not under
    `/config/`, because a test is an action against a target. This
    assertion fired on the fourth path -- `'/sitl/preflight' != '/sitl/run'`
    at index 1 -- before it was amended, with the served-equals-frozen pin
    in the same run (`P16-D`'s evidence). A sixth path under this prefix
    without a record fails here.

    **Amended again at `P16-F` (`0138` decision 6), not weakened.** The
    list is now FIVE paths, because the fifth has its own record too:
    `GET /sitl/deploy/{job_id}/result`, the staged deploy's record, chosen
    at the approval gate over the cheaper option of leaving it
    unaddressed. It sorts second, between `/sitl/deploy` and
    `/sitl/preflight`. This assertion fired on the fifth path before it
    was amended, with the served-equals-frozen pin in the same run
    (`P16-F`'s evidence).

    **Amended again at `P16-E` (`0142` decision 5), not weakened.** The
    list is now SEVEN paths, because the sixth and seventh have their own
    record too: `GET`/`POST /sitl/cases`, the drafted test-case document
    and its review, and `POST /sitl/cases/generate`, the drafting job.
    They sort FIRST, before `/sitl/deploy`. Neither reaches a target and
    neither calls the Production Safety Interlock; they are under this
    prefix because the cases they draft are what a simulation run will
    execute. An eighth path under this prefix without a record fails here.

    **Amended again at `P16-H` (`0149` decision 7, `0150` decision 4);
    the NAME and this paragraph corrected at `P16R-M` (`P16M11-05`).** The
    list is now NINE paths, because the eighth and ninth have their own
    record too: `POST /sitl/replay`, the telemetry import that drafts cases
    from a fault log, and `GET /sitl/replay/{job_id}/result`, the record it
    produces. `P16-H` added both to the assertion below without the rename
    this module's own convention demands (`:1792`, *renamed in the same
    commit rather than quietly widened*), so from that block until this one
    the name said SEVEN while the list held NINE -- the falsehood
    `P16M11-05` measured. The name, this paragraph and the verb docstring
    below now all say nine. A TENTH path under this prefix without a record
    fails here.
    """
    doc = _contract()
    sitl_paths = sorted(p for p in doc["paths"] if p.split("/")[1] == "sitl")
    assert sitl_paths == [
        SITL_CASES_PATH,
        SITL_CASES_GENERATE_PATH,
        "/sitl/deploy",
        SITL_DEPLOY_RESULT_PATH,
        SITL_PREFLIGHT_PATH,
        SITL_REPLAY_PATH,
        SITL_REPLAY_RESULT_PATH,
        "/sitl/run",
        SITL_RESULT_PATH,
    ]
    assert list(doc["paths"][SITL_REPLAY_PATH]) == ["post"]
    assert list(doc["paths"][SITL_REPLAY_RESULT_PATH]) == ["get"]
    assert list(doc["paths"]["/sitl/deploy"]) == ["post"]
    assert list(doc["paths"]["/sitl/run"]) == ["post"]
    assert list(doc["paths"][SITL_RESULT_PATH]) == ["get"]
    assert list(doc["paths"][SITL_PREFLIGHT_PATH]) == ["post"]
    assert list(doc["paths"][SITL_DEPLOY_RESULT_PATH]) == ["get"]
    assert list(doc["paths"][SITL_CASES_PATH]) == ["get", "post"]
    assert list(doc["paths"][SITL_CASES_GENERATE_PATH]) == ["post"]


def test_sitl_declares_the_four_schemas_it_was_given() -> None:
    """0131: three new components, each registered against its file -- and
    the two parked schemas each gain their first consumer at the FILE level,
    `test_the_requirement_schema_finally_has_a_consumer`'s distinction.

    **Amended at `P16-F` (`0138` decision 6), not weakened.** A fourth
    joins them: `SitlDeployResult`, the record the staged deploy produces
    and its new address serves. It is generated from its model rather than
    hand-written, so the both-direction pin below holds its content while
    this one holds its registration.
    """
    schemas = _contract()["components"]["schemas"]
    for name in (
        "SitlDeployRequest",
        "SitlRunRequest",
        "SitlRunResult",
        "SitlDeployResult",
    ):
        assert schemas[name] == {"$ref": f"./schemas/{name}.schema.json"}, name
        assert (SCHEMAS_DIR / f"{name}.schema.json").is_file(), name

    run_request = load_schema("SitlRunRequest.schema.json")
    assert run_request["properties"]["cases"]["items"] == {
        "$ref": "./SitlTestCase.schema.json"
    }
    run_result = load_schema("SitlRunResult.schema.json")
    assert run_result["properties"]["results"]["items"] == {
        "$ref": "./SitlResult.schema.json"
    }


def _populated_case() -> SitlTestCase:
    """One case populated in every optional field the parked schema allows."""
    return SitlTestCase(
        id="CASE-001",
        req_ids=("REQ-001",),
        setup=(SitlSetupWrite(var="FB_Pump.bStart", value=False),),
        stimulus=(
            SitlStimulusStep(type="write", var="FB_Pump.bStart", value=True),
            SitlStimulusStep(type="wait", cycles=10),
            SitlStimulusStep(type="wait", ms=250.0),
        ),
        expectations=(
            SitlExpectation(var="FB_Pump.Run", expected_value=True, within_ms=500.0),
            SitlExpectation(var="FB_Pump.rSetpoint", expected_value=50.0, tolerance=0.5),
        ),
    )


def test_sitl_run_request_model_and_its_hand_written_schema_agree() -> None:
    """0130 decision 2, on 0101 decision 3's rule: hand-written so it can
    `$ref` a sibling FILE, and therefore held to its model by a populated
    round trip rather than by the generated-pair tuple above.

    The ref is LOAD-BEARING in both directions: the model refuses what the
    parked schema refuses, and the schema refuses what the model refuses --
    on shape, enum, minimum, closed objects, required-ness, explicit null and
    numeric strings alike, each asserted below. That is what makes
    `SitlTestCase.schema.json` CONSUMED rather than merely registered. The
    round trip serialises with `exclude_none` because an absent optional is
    omitted, not sent as null: the file types those fields `string`,
    `integer` and `number` with no null. The ONE asymmetry is stated at the
    end rather than hidden.

    **Amended at `P16R-M` (`P16M5-05`), not weakened.** The body is now built
    with `deploy_job_id` SET. It is the only property this round trip left
    unexercised -- `0144` decision 3 added it at `P16-G` as an OPTIONAL
    field, and a body that omits it validates the same schema a body written
    before the field existed did, so the pin said nothing about it. Its type
    is the one place the file and the model can disagree without any other
    assertion here noticing, and it is now asserted both ways below.
    """
    schema = load_schema("SitlRunRequest.schema.json")
    request = SitlRunRequest(
        target_id="sim-1",
        cases=(_populated_case(),),
        deploy_job_id="job-dep01234",
    )
    payload: dict[str, Any] = request.model_dump(mode="json", exclude_none=True)
    jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(payload)

    # `P16M5-05` (C13): `deploy_job_id` is the one field this round trip never
    # SET, so the property `0144` decision 3 added at `P16-G` was the one
    # property the pin did not exercise -- a body built without it exercises
    # the schema exactly as it did before the field existed. It is set above,
    # and the file's TYPE is asserted in BOTH directions below: the file names
    # `string` and `null` and nothing else, an explicit null is accepted by
    # file and model alike, and a non-string is refused by both.
    assert payload["deploy_job_id"] == "job-dep01234"
    assert schema["properties"]["deploy_job_id"]["type"] == ["string", "null"]

    nulled: dict[str, Any] = {**payload, "deploy_job_id": None}
    jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(nulled)
    assert SitlRunRequest.model_validate(nulled).deploy_job_id is None

    mistyped: dict[str, Any] = {**payload, "deploy_job_id": 7}
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(mistyped)
    with pytest.raises(ValidationError):
        SitlRunRequest.model_validate(mistyped)

    # Refused by the REFERENCED file, and therefore refused here: a stimulus
    # step of a type the parked enum does not name.
    broken: dict[str, Any] = json.loads(json.dumps(payload))
    broken["cases"][0]["stimulus"][0]["type"] = "read"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(broken)
    with pytest.raises(ValidationError):
        SitlRunRequest.model_validate(broken)

    # And the bounds the request itself carries: an empty batch and an
    # unknown key at either level are refused by file and by model alike.
    for bad in (
        {**payload, "cases": []},
        {**payload, "unexpected": 1},
        {**payload, "cases": [{**payload["cases"][0], "unexpected": 1}]},
    ):
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(bad)
        with pytest.raises(ValidationError):
            SitlRunRequest.model_validate(bad)

    # An explicit null on a typed optional field, and a numeric string: the
    # parked file refuses both, and so does the model -- the null through
    # `_no_explicit_null`, the string through `strict=True` on every numeric
    # field. Found by review: before this pin the model accepted both.
    case = payload["cases"][0]
    step = case["stimulus"][1]
    assert step == {"type": "wait", "cycles": 10}
    for bad_step in ({**step, "cycles": None}, {**step, "cycles": "10"}, {"type": None}):
        bad = {**payload, "cases": [{**case, "stimulus": [bad_step]}]}
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(bad)
        with pytest.raises(ValidationError):
            SitlRunRequest.model_validate(bad)

    # A null `value` is ACCEPTED by both wherever the file types it `{}`: a
    # setup write, a stimulus step and an expectation's `expected_value`.
    null_value = {
        **payload,
        "cases": [
            {
                **case,
                "setup": [{"var": "x", "value": None}],
                "stimulus": [{"type": "write", "var": "x", "value": None}],
                "expectations": [{"var": "x", "expected_value": None}],
            }
        ],
    }
    jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(null_value)
    SitlRunRequest.model_validate(null_value)

    # The one asymmetry, stated: draft-07 admits a float with a zero fraction
    # for `integer`, so the file accepts `10.0` where the strict model refuses
    # it. The model is NARROWER than the file by exactly that -- the safe
    # direction for a typed body (`0027` decision 3) -- and a later change
    # that widens the model back to the file fails here, by name.
    zero_fraction = {**payload, "cases": [{**case, "stimulus": [{**step, "cycles": 10.0}]}]}
    jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(zero_fraction)
    with pytest.raises(ValidationError):
        SitlRunRequest.model_validate(zero_fraction)


def test_sitl_run_result_model_and_its_hand_written_schema_agree() -> None:
    """0130 decision 2: the batch result, held to its file the same way.

    Declared at `P16-A` and produced from `P16-G`; the round trip is what
    keeps the producer honest, because a result that drifts from the file
    fails here before it can be served.

    **The two `timeline_ref` values moved at `P16-G` (`0144` decision 5) and
    they are ILLUSTRATIVE, not pinned.** The schema types the field a bare
    string with no pattern, so this round trip passes for any string -- read
    the file rather than inferring a layout from these. They were written at
    `P16-A` as a per-case `.jsonl` under a `sitl/` folder, which is the shape
    a reader would infer and is not the shape the operator chose: the run
    stores one file per run, and a timeline reference names the entry inside
    it. Leaving them would leave this test describing a storage layout this
    product does not have.
    """
    schema = load_schema("SitlRunResult.schema.json")
    result = SitlRunResult(
        job_id="job-1234abcd",
        target_id="sim-1",
        results=(
            SitlResult(
                case_id="CASE-001",
                status="pass",
                observed=(
                    SitlObservation(var="FB_Pump.Run", value=True, timestamp_ms=120.0),
                ),
                timeline_ref="ref://sitl-run/job-1234abcd/CASE-001",
            ),
            SitlResult(
                case_id="CASE-002",
                status="error",
                observed=(),
                timeline_ref="ref://sitl-run/job-1234abcd/CASE-002",
            ),
        ),
    )
    payload: dict[str, Any] = result.model_dump(mode="json")
    jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(payload)

    broken: dict[str, Any] = json.loads(json.dumps(payload))
    broken["results"][0]["status"] = "skipped"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(broken)
    with pytest.raises(ValidationError):
        SitlRunResult.model_validate(broken)


def test_sitl_replay_result_model_and_its_hand_written_schema_agree() -> None:
    """`P16M5-06` + `P16M11-06`: the promise at `:715` made true.

    The generated-pair tuple above says `SitlReplayResult` is *held by the
    populated round trip instead* -- and until this block there was no such
    round trip, and no test loaded `SitlReplayResult.schema.json` at all.
    The file is hand-written for `SitlCaseSet`'s reason: `cases` `$ref`s the
    parked `SitlTestCase.schema.json` as a sibling FILE, which
    `model_json_schema()` cannot produce. So it is held the way its two
    siblings above are held, by a populated instance serialised and
    validated against the file.

    **The dump is `exclude_unset`, which is the ROUTE's own form** --
    `routes/sitl.py:1409` writes
    `result.model_dump(mode="json", exclude_unset=True)` -- and it is
    load-bearing, not a style choice. The PLAIN dump is asserted REFUSED
    below: it writes `"cycles": null` for every stimulus step that set `ms`
    instead, and the parked case file types `cycles` `integer` with no null.
    A round trip written with a plain dump would therefore have failed on
    the product's own data while the product itself was correct.
    """
    schema = load_schema("SitlReplayResult.schema.json")
    result = SitlReplayResult(
        cases=(_populated_case(),),
        mapping=(ReplayMapping(column="Pump_Run", var="FB_Pump.Run", how="exact"),),
        unmapped=("Spare_1",),
        source="sitl-replay:job-1234abcd",
        warnings=("one column went unmapped",),
    )
    payload: dict[str, Any] = result.model_dump(mode="json", exclude_unset=True)
    jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(payload)

    # The route's form is the only form that validates: a plain dump sends an
    # explicit null for the optional the step did not set, and the REFERENCED
    # file refuses it. This is the assertion that makes `exclude_unset` a
    # contract rather than a preference.
    plain: dict[str, Any] = result.model_dump(mode="json")
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(plain)

    # Refused by the REFERENCED file, and therefore refused here, exactly as
    # `SitlRunRequest`'s round trip above: a stimulus step of a type the
    # parked enum does not name.
    broken: dict[str, Any] = json.loads(json.dumps(payload))
    broken["cases"][0]["stimulus"][0]["type"] = "read"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(broken)
    with pytest.raises(ValidationError):
        SitlReplayResult.model_validate(broken)

    # `source` is required and carries the stamp the tool writes, never the
    # model (`0094` decision 5); an empty one is refused by file and model.
    empty: dict[str, Any] = {**payload, "source": ""}
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(empty)
    with pytest.raises(ValidationError):
        SitlReplayResult.model_validate(empty)


def test_sitl_declares_no_verb_the_envelope_has_never_carried() -> None:
    """The nine paths declare `post` and `get`, and nothing else.

    **Corrected at `P16R-M` (`P16M11-05`).** This docstring said *the four
    paths declare `post`, `post`, `post` and `get`* and had said it since
    there were four; there are nine, and they declare TEN operations,
    because `/sitl/cases` is the one path carrying both verbs. Six are
    `post` -- `/sitl/cases`, `/sitl/cases/generate`, `/sitl/deploy`,
    `/sitl/preflight`, `/sitl/replay` and `/sitl/run` -- and four are `get`:
    `/sitl/cases` and the three result addresses. The assertion below is
    over the SET, so it never fired on the count; only the prose was wrong.
    """
    doc = _contract()
    verbs = {
        method
        for p in doc["paths"]
        if p.split("/")[1] == "sitl"
        for method in doc["paths"][p]
    }
    assert verbs == {"post", "get"}


# --------------------------------------------------------------------------
# 0136 -- the third 4.0.0 envelope opening: the connection pre-flight
# --------------------------------------------------------------------------


def test_sitl_preflight_is_declared_in_the_sitl_deploy_shape() -> None:
    """0136 decision 4: `POST /sitl/preflight` copies `/sitl/deploy`'s
    declaration key for key -- `401` and `422` byte-for-byte, `500` all but
    its code list (`0172` decision 6) -- with
    its own summary, its own body, a report at `200`, and a `400` that
    names the guard's two codes and NOT the pre-flight's three: a target
    that could not be reached is the report's content, never a refusal.

    Compared to the existing declaration rather than to a copied literal,
    the form every result path uses, so a later edit that leaves the two
    disagreeing fails here.
    """
    doc = _contract()
    sibling = doc["paths"]["/sitl/deploy"]["post"]
    preflight = doc["paths"][SITL_PREFLIGHT_PATH]["post"]

    assert list(doc["paths"][SITL_PREFLIGHT_PATH]) == ["post"]
    assert list(preflight) == list(sibling) == ["summary", "requestBody", "responses"]
    assert preflight["summary"] == "Pre-flight a registered simulation target"
    assert list(preflight["responses"]) == list(sibling["responses"])
    for code, response in sibling["responses"].items():
        if code in ("200", "400"):
            continue
        if code == "500":
            # Amended at `P16R-O` (`0172` decision 6), not weakened. The two
            # `500`s differ in their code list BY CONSTRUCTION: a deploy
            # submits a job and can answer the executor's two submission
            # codes, a pre-flight submits nothing. Every other key is still
            # the sibling's byte for byte, the pre-flight's list is spelled
            # here, and both lists are held exactly by the census pin at the
            # end of this module.
            ours = _without_error_codes(preflight["responses"][code])
            assert ours == _without_error_codes(response), code
            assert preflight["responses"][code][ERROR_CODES_KEY] == [
                "ERR_INTERNAL_SERVER_ERROR"
            ]
            continue
        assert preflight["responses"][code] == response, code

    assert preflight["responses"]["200"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/SitlPreflightReport"
    }
    assert "not refused" in preflight["responses"]["200"]["description"]
    refusal = preflight["responses"]["400"]
    assert refusal["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/ErrorEnvelope"
    }
    assert "ERR_SITL_NO_TARGET_REGISTERED" in refusal["description"]
    assert "ERR_SITL_TARGET_NOT_REGISTERED" in refusal["description"]
    for absent in ("UNREACHABLE", "NOT_RUNNING", "NO_EXECUTOR", "NO_TRANSPORT"):
        assert absent not in refusal["description"], absent

    body = preflight["requestBody"]
    assert list(body) == list(sibling["requestBody"])
    assert body["required"] is True
    assert body["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/SitlPreflightRequest"
    }

    schemas = doc["components"]["schemas"]
    assert schemas["SitlPreflightRequest"] == {"$ref": "./schemas/SitlPreflightRequest.schema.json"}
    assert schemas["SitlPreflightReport"] == {"$ref": "./schemas/SitlPreflightReport.schema.json"}


def test_sitl_preflight_schemas_match_their_models_in_both_directions() -> None:
    """0136 decision 4, on 0132 decision 6's local form: a whole-dict
    comparison in both directions for the two generated files, `$schema`
    popped and the prose popped, so a key the file carries and the model
    dropped -- the report's `$defs`, the closed step object, the two enums
    -- fails here where the one-directional tuple could not see it.
    """
    pairs: tuple[tuple[type[BaseModel], str], ...] = (
        (SitlPreflightRequest, "SitlPreflightRequest"),
        (SitlPreflightReport, "SitlPreflightReport"),
    )
    for model, name in pairs:
        on_disk = json.loads(
            (SCHEMAS_DIR / f"{name}.schema.json").read_text(encoding="utf-8")
        )
        assert on_disk.pop("$schema") == "https://json-schema.org/draft/2020-12/schema", name
        generated = model.model_json_schema()
        for prose in ("title", "description"):
            on_disk.pop(prose)
            generated.pop(prose, None)
        assert on_disk == generated, name
        assert on_disk["additionalProperties"] is False, name

    report = load_schema("SitlPreflightReport.schema.json")
    step = report["$defs"]["SitlPreflightStep"]
    assert step["additionalProperties"] is False
    assert step["properties"]["name"]["enum"] == ["connect", "register", "device_info", "state"]
    assert step["properties"]["status"]["enum"] == ["ok", "failed", "skipped"]
    assert step["required"] == ["name", "status", "detail"]
    assert report["properties"]["steps"]["items"] == {"$ref": "#/$defs/SitlPreflightStep"}
    assert set(report["required"]) == set(report["properties"])
    request = load_schema("SitlPreflightRequest.schema.json")
    assert request["properties"] == {"target_id": {"minLength": 1, "title": "Target Id", "type": "string"}}
    assert request["required"] == ["target_id"]


def test_sitl_deploy_result_is_declared_in_the_generate_result_shape() -> None:
    """0138 decision 6: the fourth result path follows the first.

    Compared to the existing declaration rather than to a copied literal, the
    form `test_sitl_result_is_declared_in_the_generate_result_shape` above
    set: a later edit to either one that leaves them disagreeing fails here.
    """
    doc = _contract()
    generate = doc["paths"][GENERATE_RESULT_PATH]["get"]
    deploy = doc["paths"][SITL_DEPLOY_RESULT_PATH]["get"]

    assert list(deploy) == list(generate) == ["summary", "parameters", "responses"]
    assert deploy["parameters"] == generate["parameters"]
    assert list(deploy["responses"]) == list(generate["responses"])

    for code in ("401", "404", "500"):
        assert deploy["responses"][code]["content"]["application/json"]["schema"] == {
            "$ref": "#/components/schemas/ErrorEnvelope"
        }, code

    # The one deliberate difference, as on every result path: it names the
    # artefact its own job produces.
    assert deploy["responses"]["200"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/SitlDeployResult"
    }
    # The `404` separates its three codes, which is the whole reason there are
    # three of them rather than one (`0032` decision 1).
    not_found = deploy["responses"]["404"]["description"]
    for code in (
        "ERR_SITL_DEPLOY_JOB_NOT_FOUND",
        "ERR_SITL_DEPLOY_RESULT_NOT_READY",
        "ERR_SITL_DEPLOY_RESULT_UNREADABLE",
    ):
        assert code in not_found, code
    # Readable while the job is still running is the property the richer
    # option bought; a later edit that quietly turns this into a
    # succeeded-only address fails here.
    assert "from the end of staging onward" in deploy["responses"]["200"]["description"]


def test_sitl_deploy_result_schema_matches_its_model_in_both_directions() -> None:
    """0138 decision 6, on 0132 decision 6's local form and P16-D's use of it.

    `SitlDeployResult` carries FOUR nested models as `$defs`, so the
    one-directional generated-pair tuple above could not see a `$def` the
    file kept and the model dropped. A whole-dict comparison in BOTH
    directions can, which is why this model is held here and is deliberately
    NOT in that tuple.
    """
    name = "SitlDeployResult"
    on_disk = json.loads(
        (SCHEMAS_DIR / f"{name}.schema.json").read_text(encoding="utf-8")
    )
    assert on_disk.pop("$schema") == "https://json-schema.org/draft/2020-12/schema"
    generated = SitlDeployResult.model_json_schema()
    for prose in ("title", "description"):
        on_disk.pop(prose)
        generated.pop(prose, None)
    assert on_disk == generated
    assert on_disk["additionalProperties"] is False

    record = load_schema("SitlDeployResult.schema.json")
    assert sorted(record["$defs"]) == [
        "SitlDeployObservation",
        "SitlDeployStagedFile",
        "SitlDeployStep",
        "SitlDeployVariable",
    ]
    for nested in record["$defs"].values():
        assert nested["additionalProperties"] is False
        assert set(nested["required"]) == set(nested["properties"])
    assert record["properties"]["files"]["items"] == {
        "$ref": "#/$defs/SitlDeployStagedFile"
    }
    assert record["properties"]["inventory"]["items"] == {
        "$ref": "#/$defs/SitlDeployVariable"
    }
    assert record["properties"]["checklist"]["items"] == {
        "$ref": "#/$defs/SitlDeployStep"
    }
    assert record["properties"]["observations"]["items"] == {
        "$ref": "#/$defs/SitlDeployObservation"
    }
    assert record["properties"]["status"]["enum"] == ["staged", "verified", "timed_out"]
    assert record["$defs"]["SitlDeployVariable"]["properties"]["scope"]["enum"] == [
        "program",
        "global",
    ]
    # Every field required and nothing optional: a record that omitted a key
    # would be a record a reader has to guess at.
    assert set(record["required"]) == set(record["properties"])


def test_sitl_cases_generate_declares_what_requirements_formalize_declares() -> None:
    """`0142` decision 5: `202` + `Job`, exactly as the formalizer declares.

    Compared to the existing declaration rather than to a copied literal: a
    later edit to either one that leaves them disagreeing fails here, which a
    hand-copied expectation could not catch. That is
    `test_requirements_extract_is_declared_in_the_verify_submit_shape`'s form
    -- a key-for-key comparison, not the sorted-path-list pin further up.
    """
    doc = _contract()
    formalize = doc["paths"][REQUIREMENTS_FORMALIZE_PATH]["post"]
    generate = doc["paths"][SITL_CASES_GENERATE_PATH]["post"]

    assert list(generate) == list(formalize) == ["summary", "requestBody", "responses"]
    assert generate["requestBody"]["required"] == formalize["requestBody"]["required"]
    assert list(generate["responses"]) == list(formalize["responses"])

    for code in ("401", "422", "500"):
        assert generate["responses"][code]["content"]["application/json"][
            "schema"
        ] == {"$ref": "#/components/schemas/ErrorEnvelope"}, code

    # The one deliberate difference: each submit path names its own body.
    assert generate["requestBody"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/SitlCasesGenerateRequest"
    }
    assert generate["responses"]["202"]["content"] == (
        formalize["responses"]["202"]["content"]
    )
    assert generate["responses"]["202"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/Job"
    }


def test_sitl_cases_declares_what_requirements_declares() -> None:
    """`0142` decision 5: the draft-and-approve pair, in the shape the
    requirements pair already has -- a `get` that serves the stored document
    and a `post` that replaces it with a reviewed one, and **no third
    operation**, because approval is a field on the document a person
    composed and not an operation on a resource (`0101` decision 3).

    Key-for-key against the existing pair, for the reason above.
    """
    doc = _contract()
    requirements = doc["paths"][REQUIREMENTS_PATH]
    cases = doc["paths"][SITL_CASES_PATH]

    assert list(cases) == list(requirements) == ["get", "post"]
    assert list(cases["get"]) == list(requirements["get"])
    assert list(cases["post"]) == list(requirements["post"])
    assert list(cases["get"]["responses"]) == list(requirements["get"]["responses"])
    assert list(cases["post"]["responses"]) == list(requirements["post"]["responses"])

    for code in ("401", "404", "500"):
        assert cases["get"]["responses"][code]["content"]["application/json"][
            "schema"
        ] == {"$ref": "#/components/schemas/ErrorEnvelope"}, code
    for code in ("401", "422", "500"):
        assert cases["post"]["responses"][code]["content"]["application/json"][
            "schema"
        ] == {"$ref": "#/components/schemas/ErrorEnvelope"}, code

    # Each names its own document, and the post echoes back what it stored.
    body = {"$ref": "#/components/schemas/SitlCaseSet"}
    assert cases["get"]["responses"]["200"]["content"]["application/json"][
        "schema"
    ] == body
    assert cases["post"]["requestBody"]["content"]["application/json"]["schema"] == body
    assert cases["post"]["responses"]["200"]["content"]["application/json"][
        "schema"
    ] == body


def test_sitl_cases_declares_the_two_schemas_it_was_given() -> None:
    """`0142` decision 5, in `test_requirements_declares_the_three_schemas_it_
    was_given`'s form: each new component is registered against its FILE, and
    `SitlCaseSet.schema.json` is what finally gives the parked
    `SitlTestCase.schema.json` a producer as well as a consumer."""
    schemas = _contract()["components"]["schemas"]
    assert schemas["SitlCaseSet"] == {"$ref": "./schemas/SitlCaseSet.schema.json"}
    assert schemas["SitlCasesGenerateRequest"] == {
        "$ref": "./schemas/SitlCasesGenerateRequest.schema.json"
    }
    case_set = load_schema("SitlCaseSet.schema.json")
    assert case_set["properties"]["cases"]["items"] == {
        "$ref": "./SitlTestCase.schema.json"
    }


def test_sitl_case_set_model_and_its_hand_written_schema_agree() -> None:
    """`0142` decision 5, on `0101` decision 3's rule: hand-written so it can
    `$ref` a sibling FILE, and therefore held to its model by a populated
    round trip rather than by the generated-pair tuple above --
    `RequirementSet`'s treatment, for `RequirementSet`'s reason.

    The ref is LOAD-BEARING in both directions, exactly as it is for
    `SitlRunRequest`: the model refuses what the parked file refuses and the
    file refuses what the model refuses.

    **The round trip serialises through `case_store.stored_form`, and that is
    the point rather than a convenience.** It is the form the store actually
    writes, so this pin holds the *stored document* to the contract and not a
    shape assembled only here. `exclude_unset` omits an absent optional --
    the file types those `string`, `integer` and `number` with no null -- and
    preserves an explicitly null `expected_value`, which the file admits
    because it types that field `{}` and requires it.
    """
    schema = load_schema("SitlCaseSet.schema.json")
    case_set = SitlCaseSet.model_validate(
        {
            "approval": "approved",
            "source": "sitl-cases-generate:job-1234abcd",
            "requirements_digest": "a" * 64,
            "cases": [_populated_case().model_dump(mode="json", exclude_none=True)],
            "warnings": ["REQ-002 has no test case"],
        }
    )
    payload: dict[str, Any] = stored_form(case_set)
    jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(payload)
    assert SitlCaseSet.model_validate(payload) == case_set

    # Refused by the REFERENCED file, and therefore refused here: a stimulus
    # step of a type the parked enum does not name.
    broken: dict[str, Any] = json.loads(json.dumps(payload))
    broken["cases"][0]["stimulus"][0]["type"] = "read"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(broken)
    with pytest.raises(ValidationError):
        SitlCaseSet.model_validate(broken)

    # And the bounds this document itself carries: a misspelled approval, an
    # absent source, and an unknown key at either level -- refused by file and
    # by model alike.
    for bad in (
        {**payload, "approval": "yes"},
        {key: value for key, value in payload.items() if key != "source"},
        {**payload, "unexpected": 1},
        {**payload, "cases": [{**payload["cases"][0], "unexpected": 1}]},
    ):
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.Draft7Validator(schema, registry=REGISTRY).validate(bad)
        with pytest.raises(ValidationError):
            SitlCaseSet.model_validate(bad)


# --------------------------------------------------------------------------
# P16R-E (0167) -- `confirmed` is a person's word, and the seventh opening
# --------------------------------------------------------------------------


def test_the_how_enum_is_one_shape_on_the_model_and_in_both_frozen_files() -> None:
    """`0167` decisions 1 and 4 (`P16M3-04`, `P16M5-07`).

    There was no pin for this and there could not have been one from the pair
    loop above: `SitlReplayResult` is hand-written so `cases` can `$ref` the
    parked `SitlTestCase.schema.json` as a sibling FILE, and the populated
    round trip below validates a body and reads no enum. Until `P16R-E` the
    model typed `how` as a bare `str`, the request file said so, and the
    result file enumerated four words the model did not enforce -- the file
    NARROWER than the model, on a served body, which is the unsafe direction.

    Three things, held equal: the `Literal` on the model, the result file's
    enum, and the regenerated request file's. Four values, not three: the
    tool itself stamps `confirmed` in `match_columns` and the frozen file
    enumerates all four; what keeps the model's reply out of that word is the
    route's re-stamp (`0167` decision 2), pinned end to end in
    `test_sitl_replay_route.py`. `ALL_SCHEMA_FILES` is `P16R-M`'s and is not
    touched here.
    """
    on_model = get_args(ReplayMapping.model_fields["how"].annotation)
    assert on_model == ("exact", "normalized", "model", "confirmed")

    result_file = load_schema("SitlReplayResult.schema.json")
    result_how = result_file["properties"]["mapping"]["items"]["properties"]["how"]
    assert result_how["enum"] == list(on_model)

    request_file = load_schema("SitlReplayRequest.schema.json")
    request_how = request_file["$defs"]["ReplayMapping"]["properties"]["how"]
    assert request_how["enum"] == list(on_model)

    # The wire is closed: a fifth word is refused by the model, which is what
    # turns the model's `how: "anything"` into a retried, then refused, reply.
    with pytest.raises(ValidationError):
        ReplayMapping.model_validate({"column": "c", "var": "bRunning", "how": "anything"})
    for word in on_model:
        assert ReplayMapping.model_validate({"column": "c", "var": "v", "how": word}).how == word


def test_cancel_declares_the_409_it_has_answered_since_w1() -> None:
    """`0167` decision 5 (`P15B-01`, the 409 half of `P16M5-09`).

    `POST /jobs/{job_id}/cancel` has answered `409 ERR_JOB_TERMINAL` on a
    terminal row since `W1`; the frozen document declared `200`, `401`, `404`
    and `500` through five 4.0.0 openings. Declared here as `ErrorEnvelope`,
    named in the description in the prose form the document uses today --
    the per-operation inventory and the form it finally takes are `P16R-O`'s
    (`0161` decision 17). The name is read from the executor's own literal so
    a rename fires here rather than leaving the document naming a code that
    no longer exists.
    """
    op = _contract()["paths"]["/jobs/{job_id}/cancel"]["post"]
    assert set(op["responses"]) == {"200", "401", "404", "409", "500"}
    conflict = op["responses"]["409"]
    assert conflict["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/ErrorEnvelope"
    }
    assert ERR_JOB_TERMINAL in conflict["description"]


def test_the_cases_post_422_names_both_refusals_the_route_makes_there() -> None:
    """`0167` decision 5 (`0162` SO-1, `0165` SO-1; `0161` decision 9's last
    sentence).

    `POST /sitl/cases` refuses a set whose ids repeat (`ERR_SITL_CASES_DUPLICATE_ID`,
    first) and a replacement while a run is queued or running
    (`ERR_SITL_CASES_RUN_IN_PROGRESS`, second), both at `422` -- the only status
    the operation declares for a refusal, and the brief's halt condition was a
    `400` or a `409` here, which would have moved `with_400`'s exact set. Both
    names are read from the route module's own literals, in the order the
    route makes them, and the status set is pinned so the halt condition stays
    a pin rather than a sentence.
    """
    op = _contract()["paths"]["/sitl/cases"]["post"]
    assert set(op["responses"]) == {"200", "401", "422", "500"}
    text = op["responses"]["422"]["description"]
    assert ERR_SITL_CASES_DUPLICATE_ID in text
    assert ERR_SITL_CASES_RUN_IN_PROGRESS in text
    assert text.index(ERR_SITL_CASES_DUPLICATE_ID) < text.index(
        ERR_SITL_CASES_RUN_IN_PROGRESS
    ), "the description names the refusals out of the order the route makes them"
    assert op["responses"]["422"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/ErrorEnvelope"
    }


# --------------------------------------------------------------------------
# P16R-O -- `0161` decision 17 (answer 16): the frozen document is the
# authority on which error codes each operation can answer. Record `0172`.
# --------------------------------------------------------------------------

#: `0172` decision 1: the machine-readable place. A specification extension
#: on the OpenAPI 3.0.3 Response Object, so every error response keeps its
#: plain `$ref` to `ErrorEnvelope` and every pin that reads that `$ref` stands.
ERROR_CODES_KEY = "x-error-codes"

APP_DIR = REPO_ROOT / "backend" / "app"
_CODE_TOKEN = re.compile(r"ERR_[A-Z_]+")
_STATUS_NAME = re.compile(r"HTTP_(\d{3})_\w+")

#: `APIException`'s own signature, read rather than copied, so a raise that
#: passes its status by position or leaves it at the default is read the way
#: the class reads it.
_API_EXCEPTION_PARAMETERS = list(inspect.signature(APIException).parameters)
_API_EXCEPTION_DEFAULT_STATUS = str(
    inspect.signature(APIException).parameters["status_code"].default
)

_Function: TypeAlias = ast.FunctionDef | ast.AsyncFunctionDef


class _Module:
    """One module under `backend/app/`, read by AST: its top-level functions,
    its string constants, and every name it imports (at any depth, so a
    function-local import is seen too)."""

    def __init__(self, dotted: str, path: Path) -> None:
        self.dotted = dotted
        self.is_package = path.name == "__init__.py"
        self.tree = ast.parse(path.read_text(encoding="utf-8"))
        self.functions: dict[str, _Function] = {}
        self.constants: dict[str, str] = {}
        self.imports: dict[str, tuple[str, str | None]] = {}
        for node in self.tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.functions[node.name] = node
            target: ast.expr | None = None
            value: ast.expr | None = None
            if isinstance(node, ast.Assign) and len(node.targets) == 1:
                target, value = node.targets[0], node.value
            elif isinstance(node, ast.AnnAssign):
                target, value = node.target, node.value
            if (
                isinstance(target, ast.Name)
                and isinstance(value, ast.Constant)
                and isinstance(value.value, str)
            ):
                self.constants[target.id] = value.value
        for walked in ast.walk(self.tree):
            if isinstance(walked, ast.ImportFrom):
                base = self._absolute(walked.module, walked.level)
                for alias in walked.names:
                    self.imports[alias.asname or alias.name] = (base, alias.name)
            elif isinstance(walked, ast.Import):
                for alias in walked.names:
                    if alias.asname:
                        self.imports[alias.asname] = (alias.name, None)

    def _absolute(self, name: str | None, level: int) -> str:
        if level == 0:
            return name or ""
        parts = self.dotted.split(".")
        if not self.is_package:
            parts = parts[:-1]
        parts = parts[: len(parts) - (level - 1)]
        return ".".join([*parts, *([name] if name else [])])


_MODULES: dict[str, _Module] = {}


def _module(dotted: str) -> _Module | None:
    """The module a dotted name under `backend.app` names, parsed once; `None`
    for anything outside this repository's application code."""
    if not dotted.startswith("backend.app"):
        return None
    if dotted not in _MODULES:
        relative = Path(*dotted.split("."))
        for candidate in (
            REPO_ROOT / relative.with_suffix(".py"),
            REPO_ROOT / relative / "__init__.py",
        ):
            if candidate.is_file():
                _MODULES[dotted] = _Module(dotted, candidate)
                break
        else:
            return None
    return _MODULES[dotted]


def _constant(module: _Module, name: str, depth: int = 0) -> str:
    if name in module.constants:
        return module.constants[name]
    if name in module.imports and depth < 8:
        base, attr = module.imports[name]
        source = _module(base)
        if source is not None and attr is not None:
            return _constant(source, attr, depth + 1)
    raise AssertionError(f"{module.dotted}: {name} is not a string constant of backend/app")


def _code(module: _Module, expr: ast.expr | None) -> str:
    """A raise's code: a literal, or a constant this repository defines. Anything
    else fails the census rather than being skipped by it."""
    if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
        return expr.value
    if isinstance(expr, ast.Name):
        return _constant(module, expr.id)
    shown = ast.unparse(expr) if expr is not None else None
    raise AssertionError(f"{module.dotted}: a code the census cannot read: {shown}")


def _status(expr: ast.expr | None) -> str:
    if expr is None:
        return _API_EXCEPTION_DEFAULT_STATUS
    if isinstance(expr, ast.Attribute):
        match = _STATUS_NAME.fullmatch(expr.attr)
        if match:
            return match.group(1)
    if isinstance(expr, ast.Constant) and isinstance(expr.value, int):
        return str(expr.value)
    raise AssertionError(f"a status the census cannot read: {ast.unparse(expr)}")


def _argument(call: ast.Call, name: str, position: int | None) -> ast.expr | None:
    for keyword in call.keywords:
        if keyword.arg == name:
            return keyword.value
    if position is not None and len(call.args) > position:
        return call.args[position]
    return None


def _callee(expr: ast.expr) -> str:
    if isinstance(expr, ast.Name):
        return expr.id
    if isinstance(expr, ast.Attribute):
        return expr.attr
    return ""


def _function(module: _Module, expr: ast.expr, depth: int = 0) -> tuple[_Module, _Function] | None:
    """The function of this repository a name or `module.name` resolves to --
    defined in the module, imported into it, or re-exported by it."""
    if depth > 8:
        return None
    if isinstance(expr, ast.Name):
        if expr.id in module.functions:
            return module, module.functions[expr.id]
        if expr.id in module.imports:
            base, attr = module.imports[expr.id]
            source = _module(base)
            if source is not None and attr is not None:
                return _function(source, ast.Name(id=attr), depth + 1)
        return None
    if (
        isinstance(expr, ast.Attribute)
        and isinstance(expr.value, ast.Name)
        and expr.value.id in module.imports
    ):
        base, attr = module.imports[expr.value.id]
        source = _module(f"{base}.{attr}" if attr else base)
        if source is not None:
            return _function(source, ast.Name(id=expr.attr), depth + 1)
    return None


def _answers(
    module: _Module,
    function: _Function,
    seen: set[tuple[str, str]],
    pairs: set[tuple[str, str]],
    sites: set[tuple[str, int]],
) -> None:
    """Every `(status, code)` an `APIException` reached from `function` answers."""
    if (module.dotted, function.name) in seen:
        return
    seen.add((module.dotted, function.name))
    for node in ast.walk(function):
        if not isinstance(node, ast.Call):
            continue
        if _callee(node.func) == "APIException":
            code = _argument(node, "code", _API_EXCEPTION_PARAMETERS.index("code"))
            status = _argument(
                node, "status_code", _API_EXCEPTION_PARAMETERS.index("status_code")
            )
            pairs.add((_status(status), _code(module, code)))
            sites.add((module.dotted, node.lineno))
            continue
        # The callee, and every function handed to another call: `Depends(fn)`
        # and `run_in_threadpool(fn, ...)` run what they are given.
        for expr in (node.func, *node.args, *(keyword.value for keyword in node.keywords)):
            target = _function(module, expr)
            if target is not None:
                _answers(*target, seen, pairs, sites)


def _handler_answer(handler: Any) -> tuple[str, str]:
    """The `(status, code)` an app-wide exception handler writes, read from its
    own body: the `ErrorEnvelope` code and the `JSONResponse` status."""
    module = _module(handler.__module__)
    assert module is not None, handler
    code: str | None = None
    status: str | None = None
    for node in ast.walk(module.functions[handler.__name__]):
        if isinstance(node, ast.Call) and _callee(node.func) == "ErrorEnvelope":
            code = _code(module, _argument(node, "code", None))
        if isinstance(node, ast.Call) and _callee(node.func) == "JSONResponse":
            status = _status(_argument(node, "status_code", None))
    assert code is not None and status is not None, handler.__name__
    return status, code


def _can_fail_validation(served: dict[str, Any]) -> bool:
    """A body can fail validation; so can any parameter but a string path
    segment. The served operation says which it takes."""
    if "requestBody" in served:
        return True
    return any(
        not (parameter["in"] == "path" and parameter.get("schema", {}).get("type") == "string")
        for parameter in served.get("parameters", [])
    )


def _dependency_calls(dependant: Any) -> list[Any]:
    calls: list[Any] = []
    for dependency in dependant.dependencies:
        calls.append(dependency.call)
        calls.extend(_dependency_calls(dependency))
    return calls


def _error_code_census() -> tuple[dict[tuple[str, str, str], set[str]], set[tuple[str, int]]]:
    """`0172` decision 2: per `(path, method, status)`, every code the product
    can answer there, and every `APIException` site the walk reached."""
    served = app.openapi()
    validation = _handler_answer(app.exception_handlers[RequestValidationError])
    unhandled = _handler_answer(app.exception_handlers[Exception])
    census: dict[tuple[str, str, str], set[str]] = {}
    reached: set[tuple[str, int]] = set()
    for route in app.routes:
        if not isinstance(route, APIRoute) or not route.include_in_schema:
            continue
        seen: set[tuple[str, str]] = set()
        pairs: set[tuple[str, str]] = set()
        for call in (route.endpoint, *_dependency_calls(route.dependant)):
            module = _module(getattr(call, "__module__", None) or "")
            if module is None:
                # A framework object -- `auth.py`'s `HTTPBearer(auto_error=False)`
                # instance -- is not this repository's code and answers nothing.
                continue
            _answers(module, module.functions[call.__name__], seen, pairs, reached)
        for method in route.methods:
            operation = served["paths"][route.path][method.lower()]
            answered = {*pairs, unhandled}
            if _can_fail_validation(operation):
                answered.add(validation)
            for status, code in answered:
                census.setdefault((route.path, method.lower(), status), set()).add(code)
    return census, reached


def _every_api_exception_site() -> set[tuple[str, int]]:
    sites: set[tuple[str, int]] = set()
    for path in sorted(APP_DIR.rglob("*.py")):
        parts = path.relative_to(REPO_ROOT).with_suffix("").parts
        dotted = ".".join(parts[:-1] if parts[-1] == "__init__" else parts)
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and _callee(node.func) == "APIException":
                sites.add((dotted, node.lineno))
    return sites


def _operations() -> dict[tuple[str, str], dict[str, Any]]:
    return {
        (path, method): operation
        for path, item in _contract()["paths"].items()
        for method, operation in item.items()
        if isinstance(operation, dict)
    }


def _declared_codes() -> dict[tuple[str, str, str], list[str]]:
    return {
        (path, method, status): response[ERROR_CODES_KEY]
        for (path, method), operation in _operations().items()
        for status, response in operation["responses"].items()
        if ERROR_CODES_KEY in response
    }


def _without_error_codes(response: dict[str, Any]) -> dict[str, Any]:
    """A response object with its code list set aside, for the shape pins."""
    return {key: value for key, value in response.items() if key != ERROR_CODES_KEY}


def test_every_operation_declares_exactly_the_codes_it_can_answer() -> None:
    """`0161` decision 17 (answer 16), `0172` decisions 1 and 2.

    Per operation and status, the frozen document's list is exactly what the
    product can answer there. The census is derived from the product, never
    copied from prose: the served route table names each operation's
    endpoint and its dependencies -- `verify_bearer_token` on every protected
    router -- and each is walked by AST through every function of this
    repository it calls or hands to another call; every `APIException`
    reached contributes its `(status, code)`. The two app-wide handlers
    `main.py` registers add theirs, read from their own bodies: request
    validation wherever the served operation takes a body, and the
    unhandled-exception handler everywhere. Both directions are held -- a
    code the product answers that the document does not name, and a code
    the document names that no reached raise produces.

    A code answered only on a job row's `error.code` -- raised inside a
    task, or written by the executor -- is not an operation's answer and
    sits outside these lists (`0172` decision 4).
    """
    census, _ = _error_code_census()
    declared = {key: set(codes) for key, codes in _declared_codes().items()}

    assert {(path, method) for path, method, _ in census} == set(_operations())
    # 48 since `P17-A` (`0177` decision 9): four operations on two config
    # paths, by addition only. Fired at `assert 48 == 44` with the four
    # served and declared, before it moved (`P17-A`'s evidence).
    # 50 since `P17-B` (`0178` Q4): two operations on the seventh config
    # path, by addition only. Fired at `assert 50 == 48` with the two
    # served and declared, before it moved (`P17-B`'s evidence).
    # 56 with `/config/rlm`, `/manuals*`, and `/rlm/query`.
    assert len(_operations()) == 56
    undeclared = {
        key: sorted(codes - declared.get(key, set()))
        for key, codes in census.items()
        if codes - declared.get(key, set())
    }
    unanswerable = {
        key: sorted(codes - census.get(key, set()))
        for key, codes in declared.items()
        if codes - census.get(key, set())
    }
    assert undeclared == {}, f"answered by the product, not declared: {undeclared}"
    assert unanswerable == {}, f"declared, not answered by any raise: {unanswerable}"
    assert set(declared) == set(census)


def test_every_api_exception_site_is_reached_by_an_operation() -> None:
    """`0172` decision 2, the reverse direction: every `APIException`
    constructed anywhere under `backend/app/` is reached from some operation.

    Without this a raise the walk cannot see would drop its code from the
    census and the equality above would still hold. Not hypothetical: the
    first census run missed `routes/source.py`'s `_read_window`, which the
    route hands to `run_in_threadpool` instead of calling, and this is the
    check that reported its two sites. A future raise inside a task -- the
    executor keeps an `APIException`'s own code (`0168` decision 4) -- fails
    here too, and its row decides which side of `0161` decision 17 it is on.
    """
    _, reached = _error_code_census()
    every = _every_api_exception_site()
    assert reached, "the walk reached no raise at all"
    assert sorted(every - reached) == []
    assert reached <= every


def test_code_lists_sit_on_every_error_response_and_nowhere_else() -> None:
    """`0172` decision 1: every `4xx` and `5xx` response of every operation
    carries a non-empty, sorted, duplicate-free list of codes, directly
    after its description; no `2xx` response carries one; and the key
    appears nowhere else in the document."""
    error_responses = 0
    for (path, method), operation in _operations().items():
        for status, response in operation["responses"].items():
            where = (path, method, status)
            if status[0] in "45":
                error_responses += 1
                codes = response.get(ERROR_CODES_KEY)
                assert codes, where
                assert codes == sorted(set(codes)), where
                assert all(_CODE_TOKEN.fullmatch(code) for code in codes), where
                assert list(response)[:2] == ["description", ERROR_CODES_KEY], where
            else:
                assert ERROR_CODES_KEY not in response, where
    text = OPENAPI_PATH.read_text(encoding="utf-8")
    assert text.count(f'"{ERROR_CODES_KEY}"') == error_responses


def test_every_code_a_description_names_is_declared_there() -> None:
    """`0161` decision 17: *the eight prose-only mentions become
    declarations*. Every code a response's description names is in that
    response's list, and every code an operation's own description names is
    in one of its lists, so the prose can never name a code the
    machine-readable list does not. Eight such descriptions at `64e5148`,
    ten after `P16R-E`'s opening, and the verify result's `404` now among
    them."""
    named: set[tuple[str, str, str]] = set()
    for (path, method), operation in _operations().items():
        listed = {
            code
            for response in operation["responses"].values()
            for code in response.get(ERROR_CODES_KEY, [])
        }
        for code in _CODE_TOKEN.findall(operation.get("description", "")):
            named.add((path, method, "operation"))
            assert code in listed, (path, method, code)
        for status, response in operation["responses"].items():
            for code in _CODE_TOKEN.findall(response["description"]):
                named.add((path, method, status))
                assert code in response.get(ERROR_CODES_KEY, []), (path, method, status, code)
    assert ("/verify/{job_id}/result", "get", "404") in named
    assert ("/jobs/{job_id}/cancel", "post", "409") in named


def test_the_verify_result_404_names_all_four_of_its_codes() -> None:
    """`0161` decision 17 and `P16M5-08`. `GET /verify/{job_id}/result`'s
    `404` separates FOUR situations by code -- two written in 4.0.0 -- and
    its description named two. It names all four now, in the order the
    route makes them; the names are read from the route module's own
    constants so a rename fires here, and the list is the census's."""
    four = [
        ERR_VERIFY_JOB_NOT_FOUND,
        ERR_VERIFY_REPORT_NOT_READY,
        ERR_VERIFY_RESULT_MISSING,
        ERR_VERIFY_REPORT_UNREADABLE,
    ]
    key = ("/verify/{job_id}/result", "get", "404")
    census, _ = _error_code_census()
    assert census[key] == set(four)

    response = _contract()["paths"][key[0]][key[1]]["responses"][key[2]]
    assert response[ERROR_CODES_KEY] == sorted(four)
    text = response["description"]
    positions = [text.index(code) for code in four]
    assert positions == sorted(positions), "named out of the order the route makes them"
