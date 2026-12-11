"""Contract tests validating live API responses against the JSON Schemas in /contracts."""

import json
import os
from collections.abc import Iterator
from pathlib import Path

import jsonschema
import pytest
from fastapi.testclient import TestClient

from backend.app.graph.runtime import get_graph_store
from backend.app.graph.store import GraphQuery, GraphStore
from backend.app.main import app
from backend.app.parsers.st_parser import StructuredTextParser

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"

# Repository-relative and never resolved: `derive_node_id` folds the path
# string into every node id, so an absolute path makes each id
# machine-dependent (DEF-18, decision 0013).
FB_PUMP = "testdata/st/FB_Pump.TcPOU"


@pytest.fixture()
def graph_backed_store(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[GraphStore]:
    """A store holding real parser output, bound to the live `/graph/*` routes.

    Overrides the `get_graph_store` dependency rather than resetting module
    state, so nothing leaks into another test. Real `StructuredTextParser`
    output, never a hand-built `ParserResult` -- the DEF-23 lesson: fixtures
    that hand-build hid a defect from both sides of the seam.
    """
    monkeypatch.chdir(REPO_ROOT)
    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    store.index_file(StructuredTextParser().parse(Path(FB_PUMP)), project="P")

    app.dependency_overrides[get_graph_store] = lambda: store
    try:
        yield store
    finally:
        app.dependency_overrides.pop(get_graph_store, None)
        store.close()

ALL_SCHEMA_FILES = [
    "ErrorEnvelope.schema.json",
    "Job.schema.json",
    "GraphNode.schema.json",
    "GraphEdge.schema.json",
    "GraphResult.schema.json",
    "Requirement.schema.json",
    "VerificationReport.schema.json",
    "SitlTestCase.schema.json",
    "SitlResult.schema.json",
    "ContextBundle.schema.json",
    "TraceabilityMatrix.schema.json",
    "IngestFindings.schema.json",
    "ContextText.schema.json",
    # `0090` decision 2 -- the request and response shapes of `/config/llm`,
    # both generated from their models rather than hand-written. A new schema
    # file missing from this list is a file nothing checks, which is the whole
    # reason the list is explicit rather than a directory glob.
    "LlmConfigRequest.schema.json",
    "LlmConfigView.schema.json",
    # `0101` decision 3 -- the requirements list. `RequirementsExtractRequest`
    # is generated from its model; `RequirementSet` is hand-written so that it
    # can `$ref` `Requirement.schema.json` as a file, which is what makes that
    # schema consumed for the first time since the freeze parked it. Both are
    # listed here for the reason the note above gives, and it is worth
    # restating that adding the entry is what CREATES the check rather than
    # what satisfies it: a file absent from this list is a file nothing reads.
    "RequirementSet.schema.json",
    "RequirementsExtractRequest.schema.json",
    # `0111` decision 3 -- the request and response shapes of
    # `/config/verification`, both generated from their models on
    # `/config/llm`'s precedent above. Listed for the reason that note gives,
    # and it bears the same restatement: adding the entry is what creates the
    # check, not what satisfies it.
    "VerificationConfigRequest.schema.json",
    "VerificationConfigView.schema.json",
    # `0122` decision 4 item 4, executed by `0127` -- the body of
    # `POST /requirements/formalize`. The file was written at `P14-G` and this
    # entry was not added then (finding P15B-07): the one contract schema
    # whose content nothing compared. Same restatement a third time, earned
    # the hard way: adding the entry is what creates the check.
    "RequirementsFormalizeRequest.schema.json",
    # `0130` decisions 2 and 5, executed by `0131` -- the 4.0.0 envelope
    # record. `SitlDeployRequest` is generated from its model, the twelfth
    # pair; `SitlRunRequest` and `SitlRunResult` are hand-written so that
    # each can `$ref` a parked sibling file (`SitlTestCase.schema.json` and
    # `SitlResult.schema.json`) as a FILE, which is what makes those two
    # schemas consumed for the first time since `0026` parked them. Same
    # restatement a fourth time: adding the entry is what creates the
    # check, not what satisfies it.
    "SitlDeployRequest.schema.json",
    "SitlRunRequest.schema.json",
    "SitlRunResult.schema.json",
    # `0132` decisions 1 and 6, executed at `P16-B` -- the request and response
    # shapes of `/config/sitl`, the Production Safety Interlock's allowlist,
    # both generated from their models in `backend/app/sitl/interlock.py` on
    # `/config/llm`'s precedent. Same restatement a fifth time: adding the
    # entry is what creates the check, not what satisfies it.
    "SitlConfigRequest.schema.json",
    "SitlConfigView.schema.json",
    # `0136` decision 4, executed at `P16-D` -- the request body and the
    # `200` of `POST /sitl/preflight`, the connection pre-flight, both
    # generated from their models in `backend/app/sitl/preflight.py`. The
    # two config files above were regenerated for `host` in the same block
    # and stay listed as they were. Same restatement a sixth time: adding
    # the entry is what creates the check, not what satisfies it.
    "SitlPreflightRequest.schema.json",
    "SitlPreflightReport.schema.json",
    # `0138` decision 6, executed at `P16-F` -- the `200` of
    # `GET /sitl/deploy/{job_id}/result`, the record a staged deploy
    # produces, generated from its model in `backend/app/sitl/deploy.py`.
    # It carries four nested models as `$defs`, so it is held whole and in
    # both directions by `test_envelope_freeze.py` rather than by the flat
    # generated-pair tuple there. Same restatement a seventh time: adding
    # the entry is what creates the check, not what satisfies it.
    "SitlDeployResult.schema.json",
    # `0142` decision 5, executed at `P16-E` -- the stored test-case document
    # and the body that asks for one. `SitlCaseSet.schema.json` is
    # HAND-WRITTEN so that `cases` can `$ref` the parked
    # `SitlTestCase.schema.json` as a sibling FILE (`0101` decision 3): a
    # generated schema would inline the definition under `$defs` and leave
    # that file unconsumed, which is the opposite of what this block does to
    # it. It is therefore held to its model by a populated round trip in
    # `test_envelope_freeze.py`, `RequirementSet`'s treatment for
    # `RequirementSet`'s reason; `SitlCasesGenerateRequest.schema.json` is
    # flat and generated, and joins the pair tuple there. Same restatement an
    # eighth time: adding the entry is what creates the check, not what
    # satisfies it.
    "SitlCaseSet.schema.json",
    "SitlCasesGenerateRequest.schema.json",
    # `0149` decision 7 and `0150` decision 4, executed at `P16-H` --
    # telemetry replay: the two halves of `/config/replay`, the body of
    # `POST /sitl/replay`, and the record that import produces. Added here at
    # `P16R-M` (`P16M5-06`): all four shipped without joining this list, so
    # the parse-and-title check below had never read one of them.
    # `ReplayConfigRequest`, `ReplayConfigView` and `SitlReplayRequest` are
    # GENERATED and are held to their models by the whole-dict tuple in
    # `test_envelope_freeze.py`; `SitlReplayResult` is HAND-WRITTEN so that
    # `cases` can `$ref` the parked `SitlTestCase.schema.json` as a sibling
    # FILE (`0101` decision 3), and is held there by a populated round trip,
    # `SitlCaseSet`'s treatment for `SitlCaseSet`'s reason. Same restatement
    # a ninth time: adding the entry is what creates the check, not what
    # satisfies it.
    "ReplayConfigRequest.schema.json",
    "ReplayConfigView.schema.json",
    "SitlReplayRequest.schema.json",
    "SitlReplayResult.schema.json",
    # `0177` decisions 2, 5, 6, 7 and 9, executed at `P17-A` -- the 5.0.0
    # envelope record: the request and response shapes of `/config/rag`, the
    # embedding endpoint, and of `/config/mysql`, the named MySQL connections.
    # All four are GENERATED from their models in
    # `backend/app/routes/config.py` and are held to them by the whole-dict
    # tuple in `test_envelope_freeze.py`, which since `P16R-M` compares in
    # both directions and so holds a `$defs` entry too. Same restatement a
    # tenth time: adding the entry is what creates the check, not what
    # satisfies it -- 34 entries before this block, 38 after.
    "RagConfigRequest.schema.json",
    "RagConfigView.schema.json",
    "MysqlConfigRequest.schema.json",
    "MysqlConfigView.schema.json",
    # `0178` Q4 and determination 10, executed at `P17-B` -- the rule-library
    # footing: the request and response shapes of `/config/rules`, the
    # listing and the active rule page per language. Both are GENERATED from
    # their models in `backend/app/routes/config.py` and are held to them by
    # the whole-dict tuple in `test_envelope_freeze.py`, which holds the
    # view's three `$defs` and the request's one. Same restatement an
    # eleventh time: adding the entry is what creates the check, not what
    # satisfies it -- 38 entries before this block, 40 after.
    "RulesConfigRequest.schema.json",
    "RulesConfigView.schema.json",
    "RlmConfigRequest.schema.json",
    "RlmConfigView.schema.json",
    "ManualIngestRequest.schema.json",
    "ManualIngestResult.schema.json",
    "ManualListView.schema.json",
    "ManualDetailView.schema.json",
    "RlmQueryRequest.schema.json",
    "RlmQueryResponse.schema.json",
]


def load_schema(filename: str) -> dict:
    """Load a JSON Schema file from contracts/schemas by filename."""
    schema_path = SCHEMAS_DIR / filename
    with open(schema_path, encoding="utf-8") as f:
        return json.load(f)


def test_all_contract_schemas_parse_as_valid_json():
    """Verify every schema file in contracts/schemas parses as valid JSON."""
    for filename in ALL_SCHEMA_FILES:
        schema = load_schema(filename)
        assert isinstance(schema, dict)
        assert "title" in schema


def test_dummy_job_response_matches_job_schema():
    """Verify a real submitted dummy job response validates against Job.schema.json.

    `with TestClient(app)` since `P9-G3`: `0075` decision 3 routed
    `/jobs/dummy` through the real executor, and `JobExecutor.start()` is
    what migrates the queue's additive columns. The subject is unchanged and
    is the point of this test -- the envelope is still validated through a
    REAL submitted job rather than a hand-built dict.
    """
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        headers = {"Authorization": "Bearer test-token"}
        with TestClient(app) as lifespan_client:
            response = lifespan_client.post("/jobs/dummy", headers=headers)
        assert response.status_code == 202

        job_schema = load_schema("Job.schema.json")
        jsonschema.validate(instance=response.json(), schema=job_schema)
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def test_job_not_found_response_matches_error_envelope_schema():
    """Verify a real 404 error response validates against ErrorEnvelope.schema.json."""
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        headers = {"Authorization": "Bearer test-token"}
        response = client.get("/jobs/non-existent-job-id", headers=headers)
        assert response.status_code == 404

        error_schema = load_schema("ErrorEnvelope.schema.json")
        jsonschema.validate(instance=response.json(), schema=error_schema)
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def test_context_preview_response_matches_context_bundle_schema():
    """Verify a real /context/preview response validates against ContextBundle.schema.json."""
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        headers = {"Authorization": "Bearer test-token"}
        response = client.post("/context/preview", headers=headers, json={})
        assert response.status_code == 200

        context_bundle_schema = load_schema("ContextBundle.schema.json")
        jsonschema.validate(instance=response.json(), schema=context_bundle_schema)
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def test_graph_query_response_nodes_and_edges_validate_against_schemas(
    graph_backed_store,
):
    """/graph/query returns store-backed nodes that validate item-by-item.

    Was vacuous until `P1-F`: the route returned a hardcoded
    `{"nodes": [], "edges": []}`, so both loops below iterated zero times and
    the test passed while asserting nothing about either schema (`0026`
    Consequences; `P1-B` proved it). It now runs against a store holding real
    parser output, so the loops execute.
    """
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        headers = {"Authorization": "Bearer test-token"}
        response = client.post(
            "/graph/query", headers=headers, json={"files": [FB_PUMP]}
        )
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data["nodes"], list)
        assert isinstance(data["edges"], list)
        assert data["nodes"], "the pin must not be vacuous: nodes came back empty"

        # Decision 0027 decision 2: connections are /graph/subgraph's answer.
        # Asserted rather than left untested, so the emptiness is a pinned
        # property and not an accident nobody noticed.
        assert data["edges"] == []
        assert data["truncated"] is False

        node_schema = load_schema("GraphNode.schema.json")
        edge_schema = load_schema("GraphEdge.schema.json")
        for node in data["nodes"]:
            jsonschema.validate(instance=node, schema=node_schema)
        for edge in data["edges"]:
            jsonschema.validate(instance=edge, schema=edge_schema)
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def test_graph_subgraph_response_nodes_and_edges_validate_against_schemas(
    graph_backed_store,
):
    """/graph/subgraph returns store-backed nodes AND edges.

    The same vacuous pin as above, and the one endpoint of the two that does
    return connections (decision `0027` decision 2), so both loops execute
    here.
    """
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        headers = {"Authorization": "Bearer test-token"}
        seeds = [node.id for node in graph_backed_store.query(GraphQuery()).nodes]
        assert seeds, "fixture produced no nodes to seed a traversal with"

        response = client.post(
            "/graph/subgraph", headers=headers, json={"seed_ids": seeds}
        )
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data["nodes"], list)
        assert isinstance(data["edges"], list)
        assert data["nodes"], "the pin must not be vacuous: nodes came back empty"
        assert data["edges"], "the pin must not be vacuous: edges came back empty"
        assert data["truncated"] is False

        node_schema = load_schema("GraphNode.schema.json")
        edge_schema = load_schema("GraphEdge.schema.json")
        for node in data["nodes"]:
            jsonschema.validate(instance=node, schema=node_schema)
        for edge in data["edges"]:
            jsonschema.validate(instance=edge, schema=edge_schema)
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def test_subgraph_rejects_a_body_the_frozen_request_shape_forbids(
    graph_backed_store,
):
    """0027 decision 3: the request bodies are constrained now.

    Before this block every route took `payload: dict`, so `{}` reached the
    handler and was discarded. `SubgraphRequest.seed_ids` has `min_length=1`,
    so an empty body is a validation failure -- returned as an ErrorEnvelope,
    not FastAPI's default shape (decision `0027` decision 6).
    """
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        headers = {"Authorization": "Bearer test-token"}
        response = client.post("/graph/subgraph", headers=headers, json={})
        assert response.status_code == 422
        jsonschema.validate(
            instance=response.json(), schema=load_schema("ErrorEnvelope.schema.json")
        )
        assert response.json()["code"] == "ERR_REQUEST_VALIDATION"
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def test_the_422_detail_drops_pydantics_link_and_keeps_everything_else():
    """`0075` decision 5, both limbs, because either alone is a bad test.

    Pydantic v2 puts a `url` on every validation error pointing at its own
    online documentation. This tool is offline-first and installed on machines
    that may never reach the internet, so a link the operator cannot open is a
    wrong note in the one place the product is already apologising.

    **Absence alone would pass on an empty detail**, which is exactly what
    `0027` decision 6 forbids -- it put the detail on the envelope on purpose,
    because it describes the caller's own request body and so leaks nothing
    the sender did not send. So the survival of the informative keys is
    asserted here too, and a request is used whose error carries a real `ctx`
    and a real `input` rather than a bare missing-field.
    """
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        headers = {"Authorization": "Bearer test-token"}
        response = client.post(
            "/graph/query", headers=headers, json={"limit": 99999}
        )
        assert response.status_code == 422

        detail = response.json()["detail"]
        assert detail, "an empty detail would pass the absence limb vacuously"

        for error in detail:
            assert "url" not in error, f"pydantic's doc link survived: {error}"

        first = detail[0]
        assert first["type"] == "less_than_equal"
        assert first["loc"] == ["body", "limit"]
        assert first["input"] == 99999
        assert first["ctx"] == {"le": 5000}
        assert "less than or equal to 5000" in first["msg"]
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def test_get_settings_response_matches_declared_shape():
    """Verify GET /settings returns {api_version, settings} rather than the
    previous ad-hoc {"message": ...} stub shape."""
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        headers = {"Authorization": "Bearer test-token"}
        response = client.get("/settings", headers=headers)
        assert response.status_code == 200

        data = response.json()
        assert "api_version" in data
        assert isinstance(data["settings"], dict)
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def test_post_settings_response_echoes_payload_in_declared_shape():
    """Verify POST /settings echoes the submitted payload under 'settings'."""
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        headers = {"Authorization": "Bearer test-token"}
        response = client.post(
            "/settings", headers=headers, json={"theme": "dark"}
        )
        assert response.status_code == 200

        data = response.json()
        assert "api_version" in data
        assert data["settings"] == {"theme": "dark"}
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


