"""Parity proof: backend.app.graph.models vs contracts/schemas/Graph*.json.

This is what makes the Wave 1 Block C freeze *demonstrated* rather than
asserted. Every assertion is driven by the schema files themselves, not by a
hardcoded field list, so editing a schema without editing the model fails
here instead of surfacing three waves later.

Frozen with `docs/decisions/0010-graph-and-parser-contract-freeze.md`.
"""

import enum
import json
from pathlib import Path
from typing import Any

import jsonschema
import pytest
from pydantic import BaseModel, ValidationError

from backend.app.graph.models import (
    CONFIDENCE_ALIAS,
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
    derive_node_id,
    normalized_name,
)

# backend/tests/graph/<this file> -> repository root is four levels up (the
# same derivation as backend/tests/test_contracts.py, one directory deeper).
REPO_ROOT = Path(__file__).resolve().parents[3]
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"


def load_schema(filename: str) -> dict[str, Any]:
    """Load a JSON Schema file from contracts/schemas by filename."""
    schema_path = SCHEMAS_DIR / filename
    with open(schema_path, encoding="utf-8") as f:
        result: dict[str, Any] = json.load(f)
        return result


NODE_SCHEMA = load_schema("GraphNode.schema.json")
EDGE_SCHEMA = load_schema("GraphEdge.schema.json")

SPAN_SUBSCHEMA = NODE_SCHEMA["properties"]["span"]
EVIDENCE_SUBSCHEMA = EDGE_SCHEMA["properties"]["evidence"]["items"]
EVIDENCE_SPAN_SUBSCHEMA = EVIDENCE_SUBSCHEMA["properties"]["span"]
NETWORK_SUBSCHEMA = EDGE_SCHEMA["properties"]["network_details"]

# (model, subschema, label) for the field/required parity sweeps.
PARITY_CASES: list[tuple[type[BaseModel], dict[str, Any], str]] = [
    (GraphNode, NODE_SCHEMA, "GraphNode"),
    (Span, SPAN_SUBSCHEMA, "GraphNode.span"),
    (GraphEdge, EDGE_SCHEMA, "GraphEdge"),
    (EvidenceRef, EVIDENCE_SUBSCHEMA, "GraphEdge.evidence[]"),
    (Span, EVIDENCE_SPAN_SUBSCHEMA, "GraphEdge.evidence[].span"),
    (NetworkDetails, NETWORK_SUBSCHEMA, "GraphEdge.network_details"),
]

# Deliberate stricter-producer asymmetry (decision 0010): the
# `network_details` sub-schema declares no `required` array, but an impact
# query that cannot name protocol/direction/peer_project is not evidence.
STRICTER_REQUIRED: dict[str, set[str]] = {
    "GraphEdge.network_details": {"protocol", "direction", "peer_project"},
}

ENUM_CASES: list[tuple[type[enum.StrEnum], list[str], str]] = [
    (NodeKind, NODE_SCHEMA["properties"]["kind"]["enum"], "NodeKind"),
    (Domain, NODE_SCHEMA["properties"]["domain"]["enum"], "Domain"),
    (EdgeKind, EDGE_SCHEMA["properties"]["kind"]["enum"], "EdgeKind"),
    (
        NetworkProtocol,
        NETWORK_SUBSCHEMA["properties"]["protocol"]["enum"],
        "NetworkProtocol",
    ),
    (
        NetworkDirection,
        NETWORK_SUBSCHEMA["properties"]["direction"]["enum"],
        "NetworkDirection",
    ),
]


def model_required(model: type[BaseModel]) -> set[str]:
    """Field names the model requires at construction time."""
    return {
        name
        for name, field in model.model_fields.items()
        if field.is_required()
    }


def valid_span() -> Span:
    return Span(start_line=10, start_col=0, end_line=12, end_col=4)


def valid_node() -> GraphNode:
    node_id = derive_node_id(
        kind=NodeKind.POU,
        domain=Domain.PLC,
        project="PlcProjectA",
        file="plc/PlcProjectA/POUs/FB_Pump.TcPOU",
        qualified_name="FB_Pump",
    )
    return GraphNode(
        id=node_id,
        kind=NodeKind.POU,
        name="FB_Pump",
        domain=Domain.PLC,
        project="PlcProjectA",
        file="plc/PlcProjectA/POUs/FB_Pump.TcPOU",
        span=valid_span(),
        attrs={"language": "st"},
    )


def valid_evidence() -> list[EvidenceRef]:
    return [
        EvidenceRef(
            file="plc/PlcProjectA/POUs/FB_Pump.TcPOU",
            span=valid_span(),
            snippet="fbPump(bEnable := TRUE);",
        )
    ]


@pytest.mark.parametrize(
    ("model", "schema", "label"),
    PARITY_CASES,
    ids=[case[2] for case in PARITY_CASES],
)
def test_model_fields_match_schema_properties(
    model: type[BaseModel], schema: dict[str, Any], label: str
) -> None:
    """Model field names equal the schema's properties keys, both ways."""
    assert set(model.model_fields) == set(schema["properties"]), label


@pytest.mark.parametrize(
    ("model", "schema", "label"),
    PARITY_CASES,
    ids=[case[2] for case in PARITY_CASES],
)
def test_model_required_matches_schema_required(
    model: type[BaseModel], schema: dict[str, Any], label: str
) -> None:
    """Required fields equal the schema's `required` array.

    The one exception is the frozen stricter-producer set, which must be a
    strict superset of what the schema demands.
    """
    schema_required = set(schema.get("required", []))
    required = model_required(model)
    if label in STRICTER_REQUIRED:
        assert required == STRICTER_REQUIRED[label], label
        assert required > schema_required, label
    else:
        assert required == schema_required, label


@pytest.mark.parametrize(
    ("enum_type", "schema_values", "label"),
    ENUM_CASES,
    ids=[case[2] for case in ENUM_CASES],
)
def test_enum_members_match_schema_enum(
    enum_type: type[enum.StrEnum], schema_values: list[str], label: str
) -> None:
    """Enum members equal the schema's enum array, both directions."""
    assert {member.value for member in enum_type} == set(schema_values), label


@pytest.mark.parametrize(
    "build",
    [valid_span, valid_node],
    ids=["Span", "GraphNode"],
)
def test_unknown_field_rejected_where_schema_forbids_extras(
    build: Any,
) -> None:
    """`additionalProperties: false` is mirrored by `extra="forbid"`."""
    payload = build().model_dump()
    payload["unexpected_key"] = "x"
    with pytest.raises(ValidationError):
        type(build())(**payload)


def test_unknown_field_rejected_on_edge_and_subobjects() -> None:
    """Extras are forbidden on the edge and on both sub-objects.

    Built from payload dicts rather than keyword arguments: an unknown
    keyword is a *static* error too, and the point here is to prove the
    runtime contract rejects it.
    """
    with pytest.raises(ValidationError):
        GraphEdge.model_validate(
            {
                "src": "a",
                "dst": "b",
                "kind": EdgeKind.CALLS.value,
                "confidence": CONFIDENCE_EXACT,
                "evidence": [],
                "unexpected_key": "x",
            }
        )
    with pytest.raises(ValidationError):
        EvidenceRef.model_validate(
            {
                "file": "f",
                "span": valid_span().model_dump(),
                "unexpected_key": "x",
            }
        )
    with pytest.raises(ValidationError):
        NetworkDetails.model_validate(
            {
                "protocol": NetworkProtocol.NV.value,
                "direction": NetworkDirection.PUBLISH.value,
                "peer_project": "PlcProjectB",
                "unexpected_key": "x",
            }
        )


@pytest.mark.parametrize("confidence", [1.5, -0.1])
def test_confidence_bounds_enforced(confidence: float) -> None:
    """`confidence` is clamped by the contract's 0..1 bounds, not by luck."""
    with pytest.raises(ValidationError):
        GraphEdge(
            src="a",
            dst="b",
            kind=EdgeKind.CALLS,
            confidence=confidence,
            evidence=[],
        )


def test_confidence_bounds_inclusive() -> None:
    """0 and 1 are legal values (`minimum`/`maximum`, not exclusive)."""
    for value in (0.0, 1.0):
        edge = GraphEdge(
            src="a",
            dst="b",
            kind=EdgeKind.CALLS,
            confidence=value,
            evidence=[],
        )
        assert edge.confidence == value


def test_span_bounds_enforced() -> None:
    """Lines are 1-based and columns are 0-based, per the schema minimums."""
    with pytest.raises(ValidationError):
        Span(start_line=0, start_col=0, end_line=1, end_col=0)
    with pytest.raises(ValidationError):
        Span(start_line=1, start_col=-1, end_line=1, end_col=0)
    with pytest.raises(ValidationError):
        Span(start_line=1, start_col=0, end_line=0, end_col=0)
    with pytest.raises(ValidationError):
        Span(start_line=1, start_col=0, end_line=1, end_col=-1)


def test_node_round_trips_through_its_json_schema() -> None:
    """A model-built node validates as JSON and reloads unchanged."""
    node = valid_node()
    payload = node.model_dump(mode="json", exclude_none=True)
    jsonschema.validate(instance=payload, schema=NODE_SCHEMA)
    assert GraphNode.model_validate(payload) == node


def test_edges_round_trip_through_their_json_schema() -> None:
    """Both edge shapes validate as JSON and reload unchanged."""
    plain = GraphEdge(
        src="plc:pou:aa",
        dst="plc:method:bb",
        kind=EdgeKind.CALLS,
        confidence=CONFIDENCE_EXACT,
        evidence=valid_evidence(),
    )
    network = GraphEdge(
        src="plc:pou:aa",
        dst="plc:pou:cc",
        kind=EdgeKind.NETWORK_EXCHANGE,
        confidence=CONFIDENCE_NORMALIZED,
        evidence=valid_evidence(),
        network_details=NetworkDetails(
            protocol=NetworkProtocol.NV,
            direction=NetworkDirection.PUBLISH,
            peer_project="PlcProjectB",
        ),
    )
    for edge in (plain, network):
        payload = edge.model_dump(mode="json", exclude_none=True)
        jsonschema.validate(instance=payload, schema=EDGE_SCHEMA)
        assert GraphEdge.model_validate(payload) == edge


def test_network_details_required_iff_network_exchange() -> None:
    """The invariant the JSON Schema cannot express (blueprint §5)."""
    with pytest.raises(ValidationError):
        GraphEdge(
            src="a",
            dst="b",
            kind=EdgeKind.NETWORK_EXCHANGE,
            confidence=CONFIDENCE_EXACT,
            evidence=[],
        )
    with pytest.raises(ValidationError):
        GraphEdge(
            src="a",
            dst="b",
            kind=EdgeKind.CALLS,
            confidence=CONFIDENCE_EXACT,
            evidence=[],
            network_details=NetworkDetails(
                protocol=NetworkProtocol.ADS,
                direction=NetworkDirection.READ,
                peer_project="PlcProjectB",
            ),
        )


def test_confidence_constants_are_the_frozen_identity_ladder() -> None:
    """§6's exact -> normalized -> alias ladder, defined exactly once."""
    assert (CONFIDENCE_EXACT, CONFIDENCE_NORMALIZED, CONFIDENCE_ALIAS) == (
        1.0,
        0.8,
        0.6,
    )


def test_node_id_derivation_is_deterministic() -> None:
    """Identical inputs yield an identical id (no hash(), uuid or clock)."""
    kwargs: dict[str, Any] = {
        "kind": NodeKind.POU,
        "domain": Domain.PLC,
        "project": "PlcProjectA",
        "file": "plc/PlcProjectA/POUs/FB_Pump.TcPOU",
        "qualified_name": "FB_Pump",
    }
    assert derive_node_id(**kwargs) == derive_node_id(**kwargs)


@pytest.mark.parametrize("domain", [Domain.PLC, Domain.SQL, Domain.HMI])
def test_case_insensitive_domains_fold_to_one_id(domain: Domain) -> None:
    """§6: IEC (and SQL/HMI tag) identifiers match case-insensitively."""
    lower = derive_node_id(
        kind=NodeKind.FUNCTION,
        domain=domain,
        project="ProjectA",
        file="src/thing.txt",
        qualified_name="main.fb_pump",
    )
    upper = derive_node_id(
        kind=NodeKind.FUNCTION,
        domain=domain,
        project="ProjectA",
        file="src/thing.txt",
        qualified_name="MAIN.FB_Pump",
    )
    assert lower == upper


def test_app_domain_is_case_sensitive() -> None:
    """C#/C++ symbols differing only in case are different nodes."""
    lower = derive_node_id(
        kind=NodeKind.METHOD,
        domain=Domain.APP,
        project="AppA",
        file="src/Thing.cs",
        qualified_name="Thing.run",
    )
    upper = derive_node_id(
        kind=NodeKind.METHOD,
        domain=Domain.APP,
        project="AppA",
        file="src/Thing.cs",
        qualified_name="Thing.Run",
    )
    assert lower != upper


def test_node_id_qualification_separates_kinds_and_projects() -> None:
    """Domain, kind, project, file and member path all qualify the id."""
    base: dict[str, Any] = {
        "kind": NodeKind.METHOD,
        "domain": Domain.APP,
        "project": "AppA",
        "file": "src/Thing.cs",
        "qualified_name": "Thing.Run",
    }
    baseline = derive_node_id(**base)
    for field, other in (
        ("kind", NodeKind.FUNCTION),
        ("domain", Domain.SQL),
        ("project", "AppB"),
        ("file", "src/Other.cs"),
        ("qualified_name", "Other.Run"),
    ):
        variant = dict(base)
        variant[field] = other
        assert derive_node_id(**variant) != baseline, field


def test_node_id_ignores_path_separator_style() -> None:
    """A Windows-style path and its POSIX form are the same node."""
    posix = derive_node_id(
        kind=NodeKind.FILE,
        domain=Domain.APP,
        project="AppA",
        file="src/sub/Thing.cs",
        qualified_name="Thing",
    )
    windows = derive_node_id(
        kind=NodeKind.FILE,
        domain=Domain.APP,
        project="AppA",
        file=".\\src\\sub\\Thing.cs",
        qualified_name="Thing",
    )
    assert posix == windows


def test_normalized_name_is_case_and_underscore_insensitive() -> None:
    """The 0.8 rung's form, exposed on the node for store indexing."""
    assert normalized_name("FB_Pump") == normalized_name("fbpump")
    assert valid_node().name_normalized == "fbpump"
    assert "name_normalized" not in GraphNode.model_fields
