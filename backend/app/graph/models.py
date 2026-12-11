"""Graph core models — the frozen mirror of `contracts/schemas/Graph*.json`.

Implements blueprint §5 (Data Model & API Contracts) and the §6 graph model
and identity ladder. Frozen at Milestone 2 Wave 1 Block C; every choice here
is justified in `docs/decisions/0010-graph-and-parser-contract-freeze.md`.

Clean-room (decision 0006): the only authorized design inputs are blueprint
§5/§6/§12 and the JSON Schemas under `contracts/schemas/`.

Two invariants the JSON Schemas cannot express are enforced here:

1. `GraphEdge.network_details` is present if and only if the edge kind is
   `network_exchange` (blueprint §5: `network_exchange` edges "additionally
   carry" those fields; every other kind must not).
2. Node ids are derived by a pure, deterministic function of the node's
   qualification — never by `hash()`, `uuid` or a timestamp — because §6's
   hash-based incremental re-index and cross-domain edge resolution both
   break if two ingests of unchanged content mint different ids.

Wire serialization rule: optional fields are absent, never null. Producers
dump with `exclude_none=True` (a JSON `null` fails the schemas' declared
property types).
"""

from __future__ import annotations

import enum
import hashlib
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

# --- Identity-ladder confidence constants (§6 identity resolution) ---------
# THE single definition in this repository. W5's identity resolution imports
# these and never re-literals them.
CONFIDENCE_EXACT = 1.0
CONFIDENCE_NORMALIZED = 0.8
CONFIDENCE_ALIAS = 0.6


class NodeKind(enum.StrEnum):
    """Node kinds, mirroring GraphNode.schema.json `kind` exactly."""

    FILE = "file"
    POU = "pou"
    FUNCTION = "function"
    CLASS = "class"
    METHOD = "method"
    SCRIPT = "script"
    HMI_TAG = "hmi_tag"
    DB_TABLE = "db_table"
    DB_COLUMN = "db_column"
    DB_ROUTINE = "db_routine"


class Domain(enum.StrEnum):
    """System domains, mirroring GraphNode.schema.json `domain` exactly."""

    PLC = "plc"
    HMI = "hmi"
    SQL = "sql"
    APP = "app"


class EdgeKind(enum.StrEnum):
    """Edge kinds, mirroring GraphEdge.schema.json `kind` exactly."""

    CALLS = "calls"
    DECLARES = "declares"
    READS = "reads"
    WRITES = "writes"
    SQL_TOUCHES = "sql_touches"
    TAG_BIND = "tag_bind"
    NETWORK_EXCHANGE = "network_exchange"


class NetworkProtocol(enum.StrEnum):
    """`network_exchange` protocols (blueprint §5, §6 multi-PLC topology)."""

    NV = "nv"
    ADS = "ads"
    ECAT_BRIDGE = "ecat_bridge"
    OPCUA = "opcua"


class NetworkDirection(enum.StrEnum):
    """`network_exchange` directions (blueprint §5)."""

    PUBLISH = "publish"
    SUBSCRIBE = "subscribe"
    READ = "read"
    WRITE = "write"
    BIDIRECTIONAL = "bidirectional"


# --- Per-domain case-folding policy ---------------------------------------
# Blueprint §6: "IEC identifiers are matched case-insensitively", so `plc`
# folds. SQL identifiers are case-insensitive in practice for the dialects in
# scope, so `sql` folds. HMI tag dictionaries are case-insensitive, and tag
# names must fold to bind to PLC symbols at all, so `hmi` folds. `app`
# (C#/C++) is case-sensitive and must NOT fold: folding would merge two
# genuinely distinct symbols into one node.
CASE_FOLDING_DOMAINS: frozenset[Domain] = frozenset(
    {Domain.PLC, Domain.SQL, Domain.HMI}
)

# Version tag mixed into every derived id. Bumping it makes an identity-scheme
# change detectable instead of silently producing colliding namespaces.
NODE_ID_SCHEME_VERSION = "n1"

# ASCII unit separator: cannot occur in a path or identifier, so the joined
# payload is unambiguous and two different field splits cannot collide.
_NODE_ID_FIELD_SEPARATOR = "\x1f"

# Hex characters of the SHA-256 digest kept in an id (128 bits).
NODE_ID_DIGEST_CHARS = 32


def folds_case(domain: Domain) -> bool:
    """Whether identifiers in `domain` are matched case-insensitively."""
    return domain in CASE_FOLDING_DOMAINS


def fold_identifier(text: str, domain: Domain) -> str:
    """Apply the per-domain case-folding policy to one identifier."""
    return text.casefold() if folds_case(domain) else text


def normalize_file_path(file: str) -> str:
    """Canonical repository-relative form of a file path.

    Separator normalization only: paths are compared as written (minus
    `./` prefixes and backslashes) in every domain, because a path is not an
    identifier and case-folding it would merge distinct files on
    case-sensitive filesystems.
    """
    path = file.replace("\\", "/")
    while path.startswith("./"):
        path = path[2:]
    return path


def normalized_name(name: str) -> str:
    """The §6 *normalized-match* rung: case- and underscore-insensitive.

    Deliberately looser than the per-domain identity policy and applied in
    every domain, because this form only ever backs a `CONFIDENCE_NORMALIZED`
    (0.8) match, never an exact one. The store indexes this value.
    """
    return name.casefold().replace("_", "")


def derive_node_id(
    *,
    kind: NodeKind,
    domain: Domain,
    project: str,
    file: str,
    qualified_name: str,
) -> str:
    """Derive a node's stable `id`. Pure, deterministic, process-independent.

    The qualification is (scheme version, domain, kind, project, file,
    qualified name) — enough to be unique inside one repository, which may
    contain several PLC/HMI/app projects with identically named members.
    `project` and `qualified_name` are folded per `CASE_FOLDING_DOMAINS`;
    the file path is separator-normalized only.

    `qualified_name` is the caller's dotted member path (for example
    `MAIN.FB_Pump.Run`), not the bare `name` — two methods named `Run` in one
    file must not collide.
    """
    payload = _NODE_ID_FIELD_SEPARATOR.join(
        (
            NODE_ID_SCHEME_VERSION,
            domain.value,
            kind.value,
            fold_identifier(project, domain),
            normalize_file_path(file),
            fold_identifier(qualified_name, domain),
        )
    )
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    return f"{domain.value}:{kind.value}:{digest[:NODE_ID_DIGEST_CHARS]}"


class Span(BaseModel):
    """A source range.

    Blueprint §5: spans are **always in original source-file coordinates**.
    For TwinCAT XML containers this means a span is resolved through the §6
    line map (`backend.app.parsers.line_map`) *before* a node or evidence
    reference is constructed — never patched afterwards.
    """

    model_config = ConfigDict(extra="forbid")

    start_line: int = Field(ge=1)
    start_col: int = Field(ge=0)
    end_line: int = Field(ge=1)
    end_col: int = Field(ge=0)


class EvidenceRef(BaseModel):
    """One evidence span behind an edge (GraphEdge.schema.json `evidence`).

    The sub-schema does not declare `additionalProperties: false`; this model
    forbids extras anyway — a stricter producer against a permissive contract
    is safe, and the asymmetry is recorded in decision 0010.
    """

    model_config = ConfigDict(extra="forbid")

    file: str
    span: Span
    snippet: str | None = None


class NetworkDetails(BaseModel):
    """`network_exchange` metadata (blueprint §5, §6 multi-PLC topology).

    All three fields are required here although the sub-schema declares no
    `required` array: an impact query that cannot name the protocol, the
    direction or the peer project is not usable evidence. Recorded in 0010 as
    a deliberate stricter-producer asymmetry.
    """

    model_config = ConfigDict(extra="forbid")

    protocol: NetworkProtocol
    direction: NetworkDirection
    peer_project: str


class GraphNode(BaseModel):
    """A graph node, mirroring GraphNode.schema.json exactly."""

    model_config = ConfigDict(extra="forbid")

    id: str
    kind: NodeKind
    name: str
    domain: Domain
    project: str
    file: str
    span: Span
    attrs: dict[str, Any]

    @property
    def name_normalized(self) -> str:
        """The §6 normalized-match form of `name` (store-indexed).

        A derivation rather than a field: the schema declares
        `additionalProperties: false`, so the wire shape must not grow a
        column that only the store needs.
        """
        return normalized_name(self.name)


class GraphEdge(BaseModel):
    """A graph edge, mirroring GraphEdge.schema.json exactly.

    Adds the one invariant the schema cannot express: `network_details` is
    present if and only if `kind == network_exchange`.
    """

    model_config = ConfigDict(extra="forbid")

    src: str
    dst: str
    kind: EdgeKind
    confidence: float = Field(ge=0.0, le=1.0)
    evidence: list[EvidenceRef]
    network_details: NetworkDetails | None = None

    @model_validator(mode="after")
    def _network_details_iff_network_exchange(self) -> GraphEdge:
        """Enforce the presence rule that makes impact queries trustworthy.

        A `network_exchange` edge without details cannot answer "which remote
        project reads this symbol"; details on any other kind means the
        producer mislabelled the edge.
        """
        is_network = self.kind is EdgeKind.NETWORK_EXCHANGE
        if is_network and self.network_details is None:
            raise ValueError(
                "network_exchange edges require network_details "
                "(protocol, direction, peer_project)"
            )
        if not is_network and self.network_details is not None:
            raise ValueError(
                f"network_details is only valid on network_exchange edges, "
                f"not on '{self.kind.value}'"
            )
        return self
