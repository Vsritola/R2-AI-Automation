"""Network exchange edge extraction.

Responsibility: extract NetVar publish/subscribe lists, ADSREAD/ADSWRITE/
ADSRDWRT literal NetID/port/symbol references, and EtherCAT bridge mappings,
as graph edges.

Blueprint anchor: §6 V2.3 — "the parser must scan TwinCAT Network Variable
publisher/subscriber lists, ADSREAD/ADSWRITE/ADSRDWRT usage (extracting
target NetID/port/symbol where literal), and EtherCAT bridge / I/O mappings
to emit `network_exchange` edges between controller projects in the same
repository".

Wave / deliverable: W5 / S2-9. Built at `P13-I` from `W5-G`'s design, which
`0094` decision 6 adopts rather than re-derives.

Frozen symbols this module must consume, never redefine: ``NetworkDetails``,
``NetworkProtocol``, ``NetworkDirection``, ``EdgeKind``, all from
``graph/models.py``. Adding a member to either network enum is a halt: they
mirror the JSON schema exactly.

Why this module scans source text rather than ``attrs``
-------------------------------------------------------
`W5-G` expected `ADSREAD` to reach this module as an ``attrs["calls"]``
entry. It does — but only as a *name*. Two facts about the ST parser, read
at `P13-I` rather than assumed, make the deferred-`attrs` route unable to
carry what §6 asks for:

* ``st_parser._extract_calls`` stores ``m.group(1)`` — the callee identifier
  alone. A call's argument list is never captured.
* ``st_parser._extract_writes_and_reads`` runs over ``segment_masked``, and
  masking blanks every string literal to spaces before the scan. A literal
  ``NETID := '5.62.36.10.1.1'`` is therefore *gone* by the time an `attrs`
  entry exists.

"Extracting target NetID/port/symbol where literal" cannot be satisfied from
`attrs`, so the three extractors here scan the file's own text. That is not
a parse gap and does not reach into ``parsers/**``: it is why the row calls
this module a *scanner*.

Two consequences worth stating so neither is rediscovered as a test failure:

* **Spans are original-source coordinates by construction.** The text handed
  to a scan is the original file's text — for a TwinCAT container, the
  container XML itself, whose ST bodies sit verbatim inside
  ``<Declaration>``/``<Implementation>``. No line map is consulted because
  none is needed; blueprint §5's rule holds without one.
* **This module masks comments but keeps string literals**, the exact
  inverse of the parser's masking policy, for the reason above.

The recognized declaration contract
-----------------------------------
The scanners recognize the forms below and nothing else. This list is the
fixture contract: `P13-J` authors the two-project NetVar fixture against it,
and `0094` decision 7 makes that fixture the sole end-to-end proof this
feature will ever have, because **neither corpus holds a single ADS call or
NetVar declaration** and the vendored tree has no ``.tsproj``/``.xti`` at all.

* **NetVar list** — a ``{attribute 'TcNetworkVariable' := 'Publisher'}`` or
  ``... := 'Subscriber'}`` pragma. The *list name* is the declaring file's
  stem, because a TwinCAT network variable list is the same GVL on both
  sides of the exchange; that is the join key, and it needs no second name
  to drift from the first. A pragma naming no role yields nothing — a list
  with no role has no ``NetworkDirection``.
* **ADS call** — ``ADSREAD``/``ADSWRITE``/``ADSRDWRT``, called either by
  type name or through an instance declared in the same file
  (``fbRead : ADSREAD;``), carrying **all three** of a literal ``NETID``
  string, a literal ``PORT`` number and a literal ``SYMBOL`` (or
  ``SYMBOLNAME``) string.
* **EtherCAT bridge / I/O mapping** — a ``{attribute 'TcLinkTo' := '...'}``
  pragma. Two mappings in *different* projects naming the same link path are
  the two ends of one bridge.

**Known limitation, not a defect to route around:** the authoritative
TwinCAT topology — publisher/subscriber boxes, AMS routes, bridge terminal
wiring — lives in ``.tsproj``/``.xti``, which v1 does not parse. Everything
above is what a controller project declares *in code*.

The rules that make an emitted edge trustworthy
-----------------------------------------------
* **There is no partial `network_exchange` edge.** ``NetworkDetails``
  requires all three of ``protocol``, ``direction`` and ``peer_project``,
  and `0010` records why: an impact query that cannot name them is not
  usable evidence. Completeness is structural here — a `NetworkCandidate`
  carries a `NetworkDetails`, never an optional one — so an extraction that
  cannot determine the peer project has nothing to return.
* **A non-literal ADS target is not an edge, and not a warning either.** A
  variable ``NETID`` is dropped in silence, exactly as `0016` Q10 treats an
  unresolvable reference: unresolvable references are the expected majority
  in a partial ingest, and one warning each would flood ``ingest_warnings``
  and make acceptance criteria 2 and 6 unfalsifiable.
* **The peer is another project.** An exchange resolving inside its own
  project is a local read, not §6's multi-PLC topology, and a
  ``peer_project`` equal to the source project would name nothing.
* **Both endpoints must exist as node rows.** ``edges.src``/``edges.dst``
  are FK-constrained to ``nodes(id)``, so a peer project absent from the
  graph cannot be given an edge however much §6 would want one. Nothing
  here works around that: every candidate's endpoints are nodes drawn from
  the scan set itself, so a peer outside the ingest set produces no
  candidate rather than an unwritable edge.
* **Resolution is `0016`'s ladder, unchanged.** ``resolve_reference`` is
  called with no ``alias_lookup``: this module resolves against the ingest
  set's nodes with no store behind it, which is that parameter's documented
  "do not try rung 3" case. An ADS symbol path resolves through its
  *leading* segment — the container that owns the variable — because
  `0016` Q10 records that a variable has no node of its own.

One edge per node pair
----------------------
``edges`` is keyed ``(src, dst, kind)``, so one pair of nodes has exactly
one `network_exchange` row. `to_edges` merges candidates onto that key
deterministically, because ingest order must not change the graph:

* every merged candidate's evidence is retained, sorted;
* two different directions between one pair collapse to ``BIDIRECTIONAL``,
  which is what that member means;
* two different protocols resolve by the fixed precedence in
  ``PROTOCOL_PRECEDENCE``, and the losing protocol's evidence still rides
  along, so the merge loses no span;
* confidence is the **minimum** across the merged candidates — still "how
  the match was made" per `0016` Q9, naming the weakest rung that
  contributed rather than inventing a degree of belief.

What the partial index buys
---------------------------
An edge is written from its ``src``'s point of view: ``direction`` is what
``src`` does, and ``peer_project`` is the project ``dst`` lives in. That
orientation is what makes ``idx_edges_network_peer`` — partial over
``(network_peer_project, src) WHERE kind = 'network_exchange'`` — answer
acceptance criterion 7, the reason ``INDEX_PURPOSE`` gives for its
existence. A symbol changing in project *P* asks two questions, and the
first is served from the index alone::

    SELECT src FROM edges
     WHERE kind = 'network_exchange' AND network_peer_project = ?

which SQLite plans as ``SEARCH edges USING COVERING INDEX
idx_edges_network_peer`` — every remote participant reaching into *P*,
without touching the table. Narrowing that to one symbol is the ordinary
inbound walk on ``dst`` (``TraversalDirection.INBOUND``), which
``idx_edges_dst`` already serves.

Emission
--------
`build_network_edges` returns edges for the caller's existing phase-2 pass
(`0016` Q1): ``upsert_edges`` in one batch, strictly after every phase-1
transaction, so both FK endpoints exist. **No store method is added** —
`0016` Q1 froze that surface and this module composes it.
"""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Sequence
from pathlib import PurePosixPath

from pydantic import BaseModel, ConfigDict

from backend.app.graph.identity import resolve_reference
from backend.app.graph.models import (
    CONFIDENCE_EXACT,
    Domain,
    EdgeKind,
    EvidenceRef,
    GraphEdge,
    GraphNode,
    NetworkDetails,
    NetworkDirection,
    NetworkProtocol,
    Span,
    fold_identifier,
    normalize_file_path,
)

# --- the recognized declaration contract ----------------------------------
# Documented in this module's docstring; `P13-J`'s fixture is authored
# against these names, so they are module-level constants rather than
# literals buried in a regex.

NETWORK_VARIABLE_ATTRIBUTE = "TcNetworkVariable"
"""Pragma attribute marking a GVL as a network variable list."""

LINK_ATTRIBUTE = "TcLinkTo"
"""Pragma attribute mapping a PLC variable onto an I/O path."""

NETVAR_ROLE_DIRECTIONS: dict[str, NetworkDirection] = {
    "publisher": NetworkDirection.PUBLISH,
    "subscriber": NetworkDirection.SUBSCRIBE,
}
"""`TcNetworkVariable` role value to the direction it gives the local end."""

ADS_CALL_DIRECTIONS: dict[str, NetworkDirection] = {
    "ADSREAD": NetworkDirection.READ,
    "ADSWRITE": NetworkDirection.WRITE,
    "ADSRDWRT": NetworkDirection.BIDIRECTIONAL,
}
"""The three §6 ADS function blocks, and what the caller does with each."""

ADS_NETID_ARGUMENT = "NETID"
ADS_PORT_ARGUMENT = "PORT"
ADS_SYMBOL_ARGUMENTS = ("SYMBOL", "SYMBOLNAME")
"""The argument names an ADS call must carry, all literal, or yield nothing."""

PROTOCOL_PRECEDENCE: tuple[NetworkProtocol, ...] = (
    NetworkProtocol.NV,
    NetworkProtocol.ECAT_BRIDGE,
    NetworkProtocol.ADS,
    NetworkProtocol.OPCUA,
)
"""Merge order when one node pair is described by two protocols.

Declaration-level facts (a list, a link) outrank a call site, which is
inferred from arguments that may be rebuilt at runtime. `OPCUA` is last and
unused: no extractor emits it, and adding one is a new block, not a new
enum member.
"""

_MAX_SNIPPET_CHARS = 200

_ATTRIBUTE_RE = re.compile(
    r"\{\s*attribute\s+'([^']*)'\s*(?::=\s*'([^']*)'\s*)?\}",
    re.IGNORECASE,
)
_ADS_INSTANCE_RE = re.compile(
    r"\b(\w+)\s*:\s*(" + "|".join(ADS_CALL_DIRECTIONS) + r")\b",
    re.IGNORECASE,
)
_CALL_RE = re.compile(r"\b(\w+)\s*\(")
_STRING_LITERAL_RE = re.compile(r"^'([^']*)'$")
_NUMERIC_LITERAL_RE = re.compile(r"^(?:[0-9]+#[0-9A-Fa-f_]+|[0-9_]+)$")
_WHITESPACE_RE = re.compile(r"\s+")


# --- inputs and outputs ---------------------------------------------------


class FileScan(BaseModel):
    """One file's text and the nodes the parser derived from it.

    `nodes` is what pins an emitted edge to a real node id without this
    module deriving one of its own: an endpoint is always a node the caller
    already has, which is what keeps `edges`' foreign keys satisfiable.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    project: str
    file: str
    text: str
    nodes: tuple[GraphNode, ...] = ()


class NetVarList(BaseModel):
    """One `TcNetworkVariable` list declaration, with its local role."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    project: str
    file: str
    node_id: str
    list_name: str
    direction: NetworkDirection
    span: Span
    snippet: str


class LinkMapping(BaseModel):
    """One `TcLinkTo` I/O mapping declaration."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    project: str
    file: str
    node_id: str
    link_path: str
    span: Span
    snippet: str


class AdsReference(BaseModel):
    """One fully literal ADS call site.

    A reference exists only when the call carried all three literals; a call
    that did not is never represented, so there is no half-populated ADS
    reference for a later stage to mistake for one.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    project: str
    file: str
    node_id: str
    net_id: str
    port: str
    symbol: str
    direction: NetworkDirection
    span: Span
    snippet: str

    @property
    def container(self) -> str:
        """The symbol path's leading segment — the part that owns a node.

        `0016` Q10: `NodeKind` has no `variable` member, so
        `GVL_Data.rActualSpeed` can only ever resolve as `GVL_Data`.
        """
        return self.symbol.split(".", 1)[0]


class NetworkCandidate(BaseModel):
    """One exchange, complete, before it is merged onto the edge key.

    `details` is required rather than optional: this is where "no partial
    `network_exchange` edge" stops being a convention and becomes a type.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    src: str
    dst: str
    details: NetworkDetails
    confidence: float
    evidence: tuple[EvidenceRef, ...]


# --- text handling --------------------------------------------------------


def mask_comments(text: str) -> str:
    """Blank `(* *)` and `//` comments, **keeping string literals intact**.

    Deliberately the inverse of `st_parser._mask_comments_and_strings`,
    which blanks strings too: the literals this module exists to read are
    exactly what that function destroys. Length and newlines are preserved,
    so every offset into the result is still valid against the original.

    Nested `(* (* *) *)` is counted, matching the parser's own tolerance. A
    quote inside a comment does not open a string, which is why the comment
    branch is tested before the quote branch.
    """
    out = list(text)
    length = len(text)
    index = 0
    depth = 0
    in_line_comment = False
    quote: str | None = None

    while index < length:
        char = text[index]
        if in_line_comment:
            if char == "\n":
                in_line_comment = False
            else:
                out[index] = " "
            index += 1
            continue
        if quote is not None:
            if char == quote:
                quote = None
            index += 1
            continue
        if depth:
            if text.startswith("(*", index):
                depth += 1
                out[index] = out[index + 1] = " "
                index += 2
                continue
            if text.startswith("*)", index):
                depth -= 1
                out[index] = out[index + 1] = " "
                index += 2
                continue
            if char != "\n":
                out[index] = " "
            index += 1
            continue
        if text.startswith("(*", index):
            depth = 1
            out[index] = out[index + 1] = " "
            index += 2
            continue
        if text.startswith("//", index):
            in_line_comment = True
            out[index] = out[index + 1] = " "
            index += 2
            continue
        if char in "'\"":
            quote = char
            index += 1
            continue
        index += 1

    return "".join(out)


def _line_col(text: str, index: int) -> tuple[int, int]:
    """1-based line and 0-based column of `index`, the parser's convention."""
    line = text.count("\n", 0, index) + 1
    return line, index - (text.rfind("\n", 0, index) + 1)


def _span_at(text: str, start: int, end: int) -> Span:
    """A `Span` over `text[start:end]`, in that text's own coordinates."""
    start_line, start_col = _line_col(text, start)
    end_line, end_col = _line_col(text, max(start, end))
    return Span(
        start_line=start_line,
        start_col=start_col,
        end_line=end_line,
        end_col=end_col,
    )


def _snippet(text: str, start: int, end: int) -> str:
    """The matched source, whitespace-collapsed and capped."""
    raw = _WHITESPACE_RE.sub(" ", text[start:end]).strip()
    return raw[:_MAX_SNIPPET_CHARS]


def _owning_node(scan: FileScan, line: int) -> GraphNode | None:
    """The narrowest node whose span contains `line`.

    A `.TcGVL` yields only its `FILE` node (the parser has no `NodeKind`
    member for a bare global variable list), so a NetVar list's owner is
    that file node; a POU body's owner is the POU. Ties break on `id` so the
    choice cannot depend on node order.
    """
    best: GraphNode | None = None
    for node in scan.nodes:
        if not node.span.start_line <= line <= node.span.end_line:
            continue
        if best is None:
            best = node
            continue
        width = node.span.end_line - node.span.start_line
        best_width = best.span.end_line - best.span.start_line
        if (width, node.id) < (best_width, best.id):
            best = node
    return best


def _evidence(item: NetVarList | LinkMapping | AdsReference) -> EvidenceRef:
    return EvidenceRef(file=item.file, span=item.span, snippet=item.snippet)


# --- scanners -------------------------------------------------------------


def scan_netvar_lists(scan: FileScan) -> list[NetVarList]:
    """The `TcNetworkVariable` list declarations in one file.

    The list name is the file's stem: a TwinCAT network variable list is the
    same GVL on both ends of the exchange, so its name is already the join
    key. A pragma carrying no role, or a role this module does not
    recognize, yields nothing.
    """
    masked = mask_comments(scan.text)
    list_name = PurePosixPath(normalize_file_path(scan.file)).stem
    found: list[NetVarList] = []

    for match in _ATTRIBUTE_RE.finditer(masked):
        if not _is_attribute(match.group(1), NETWORK_VARIABLE_ATTRIBUTE):
            continue
        value = match.group(2)
        if value is None:
            continue
        direction = NETVAR_ROLE_DIRECTIONS.get(value.strip().casefold())
        if direction is None:
            continue
        line, _ = _line_col(scan.text, match.start())
        node = _owning_node(scan, line)
        if node is None:
            continue
        found.append(
            NetVarList(
                project=scan.project,
                file=scan.file,
                node_id=node.id,
                list_name=list_name,
                direction=direction,
                span=_span_at(scan.text, match.start(), match.end()),
                snippet=_snippet(scan.text, match.start(), match.end()),
            )
        )
    return found


def scan_link_mappings(scan: FileScan) -> list[LinkMapping]:
    """The `TcLinkTo` I/O mapping declarations in one file."""
    masked = mask_comments(scan.text)
    found: list[LinkMapping] = []

    for match in _ATTRIBUTE_RE.finditer(masked):
        if not _is_attribute(match.group(1), LINK_ATTRIBUTE):
            continue
        value = match.group(2)
        if value is None or not value.strip():
            continue
        line, _ = _line_col(scan.text, match.start())
        node = _owning_node(scan, line)
        if node is None:
            continue
        found.append(
            LinkMapping(
                project=scan.project,
                file=scan.file,
                node_id=node.id,
                link_path=value.strip(),
                span=_span_at(scan.text, match.start(), match.end()),
                snippet=_snippet(scan.text, match.start(), match.end()),
            )
        )
    return found


def scan_ads_references(scan: FileScan) -> list[AdsReference]:
    """The fully literal ADS call sites in one file.

    A call reached through an instance (`fbRead : ADSREAD;`) counts, because
    that is how an ADS function block is used; the declaration is looked for
    in the same file, which is where a `VAR` block lives.

    A call missing any of `NETID`, `PORT` and `SYMBOL`, or carrying a
    variable where a literal belongs, returns nothing **and warns nothing**
    (`0016` Q10).
    """
    masked = mask_comments(scan.text)
    directions = _ads_call_directions(masked)
    found: list[AdsReference] = []

    for match in _CALL_RE.finditer(masked):
        direction = directions.get(match.group(1).casefold())
        if direction is None:
            continue
        arguments = _call_arguments(masked, match.end() - 1)
        if arguments is None:
            continue
        net_id = _string_literal(arguments.get(ADS_NETID_ARGUMENT, ""))
        port = _numeric_literal(arguments.get(ADS_PORT_ARGUMENT, ""))
        symbol = _first_symbol_literal(arguments)
        if net_id is None or port is None or symbol is None:
            continue
        end = _closing_paren(masked, match.end() - 1)
        if end is None:
            continue
        line, _ = _line_col(scan.text, match.start())
        node = _owning_node(scan, line)
        if node is None:
            continue
        found.append(
            AdsReference(
                project=scan.project,
                file=scan.file,
                node_id=node.id,
                net_id=net_id,
                port=port,
                symbol=symbol,
                direction=direction,
                span=_span_at(scan.text, match.start(), end + 1),
                snippet=_snippet(scan.text, match.start(), end + 1),
            )
        )
    return found


def _is_attribute(name: str | None, wanted: str) -> bool:
    return name is not None and name.strip().casefold() == wanted.casefold()


def _ads_call_directions(masked: str) -> dict[str, NetworkDirection]:
    """Callee name (case-folded) to direction, types and instances alike."""
    directions = {
        name.casefold(): direction
        for name, direction in ADS_CALL_DIRECTIONS.items()
    }
    for match in _ADS_INSTANCE_RE.finditer(masked):
        instance, fb_type = match.group(1), match.group(2)
        directions[instance.casefold()] = ADS_CALL_DIRECTIONS[fb_type.upper()]
    return directions


def _closing_paren(masked: str, open_index: int) -> int | None:
    """Index of the `)` matching `masked[open_index]`, or None if unbalanced."""
    depth = 0
    quote: str | None = None
    for index in range(open_index, len(masked)):
        char = masked[index]
        if quote is not None:
            if char == quote:
                quote = None
            continue
        if char in "'\"":
            quote = char
            continue
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                return index
    return None


def _call_arguments(masked: str, open_index: int) -> dict[str, str] | None:
    """`NAME := VALUE` arguments of one call, upper-cased keys.

    Output assignments (`=>`) and positional arguments are ignored: §6 asks
    only for the three named inputs, and a positional ADS call cannot name
    which of them it is passing.
    """
    close = _closing_paren(masked, open_index)
    if close is None:
        return None

    arguments: dict[str, str] = {}
    for part in _split_arguments(masked[open_index + 1 : close]):
        if ":=" not in part:
            continue
        name, _, value = part.partition(":=")
        if name.strip().endswith("=") or not name.strip():
            continue
        arguments[name.strip().upper()] = value.strip()
    return arguments


def _split_arguments(text: str) -> list[str]:
    """Split on top-level commas, respecting nesting and string literals."""
    parts: list[str] = []
    depth = 0
    quote: str | None = None
    start = 0
    for index, char in enumerate(text):
        if quote is not None:
            if char == quote:
                quote = None
            continue
        if char in "'\"":
            quote = char
        elif char in "([":
            depth += 1
        elif char in ")]":
            depth -= 1
        elif char == "," and depth == 0:
            parts.append(text[start:index])
            start = index + 1
    parts.append(text[start:])
    return [part for part in parts if part.strip()]


def _string_literal(value: str) -> str | None:
    match = _STRING_LITERAL_RE.match(value.strip())
    return match.group(1) if match else None


def _numeric_literal(value: str) -> str | None:
    stripped = value.strip()
    return stripped if _NUMERIC_LITERAL_RE.match(stripped) else None


def _first_symbol_literal(arguments: dict[str, str]) -> str | None:
    for name in ADS_SYMBOL_ARGUMENTS:
        literal = _string_literal(arguments.get(name, ""))
        if literal:
            return literal
    return None


# --- extractors -----------------------------------------------------------


def extract_netvar_exchanges(
    scans: Sequence[FileScan],
) -> list[NetworkCandidate]:
    """Pair publisher lists with subscriber lists of the same name.

    A pair exists only across two *different* projects: the same list
    published and subscribed inside one project is a local wiring choice,
    not §6's multi-PLC topology. Both ends are emitted — the publisher's
    edge names the subscriber's project, and the subscriber's names the
    publisher's — so an impact query reaches the remote end from either
    side.

    Endpoint ids are the declaring files' own nodes, so the match is exact
    in `0016` Q9's sense (`derive_node_id` equality) and takes
    `CONFIDENCE_EXACT`. No ladder is consulted: nothing was guessed.
    """
    declarations = [entry for scan in scans for entry in scan_netvar_lists(scan)]
    by_name: dict[str, list[NetVarList]] = defaultdict(list)
    for entry in declarations:
        by_name[fold_identifier(entry.list_name, Domain.PLC)].append(entry)

    candidates: list[NetworkCandidate] = []
    for _, entries in sorted(by_name.items()):
        for local in entries:
            for remote in entries:
                if remote.project == local.project:
                    continue
                if remote.direction is local.direction:
                    continue
                candidates.append(
                    NetworkCandidate(
                        src=local.node_id,
                        dst=remote.node_id,
                        details=NetworkDetails(
                            protocol=NetworkProtocol.NV,
                            direction=local.direction,
                            peer_project=remote.project,
                        ),
                        confidence=CONFIDENCE_EXACT,
                        evidence=(_evidence(local), _evidence(remote)),
                    )
                )
    return candidates


def extract_ecat_exchanges(
    scans: Sequence[FileScan],
) -> list[NetworkCandidate]:
    """Pair `TcLinkTo` mappings in different projects onto the same path.

    A bridge carries data both ways by construction, so each end takes
    `BIDIRECTIONAL`. As with NetVar lists, both endpoint ids are the
    declaring files' own nodes, so the pairing is exact.
    """
    mappings = [entry for scan in scans for entry in scan_link_mappings(scan)]
    by_path: dict[str, list[LinkMapping]] = defaultdict(list)
    for entry in mappings:
        by_path[entry.link_path.casefold()].append(entry)

    candidates: list[NetworkCandidate] = []
    for _, entries in sorted(by_path.items()):
        for local in entries:
            for remote in entries:
                if remote.project == local.project:
                    continue
                candidates.append(
                    NetworkCandidate(
                        src=local.node_id,
                        dst=remote.node_id,
                        details=NetworkDetails(
                            protocol=NetworkProtocol.ECAT_BRIDGE,
                            direction=NetworkDirection.BIDIRECTIONAL,
                            peer_project=remote.project,
                        ),
                        confidence=CONFIDENCE_EXACT,
                        evidence=(_evidence(local), _evidence(remote)),
                    )
                )
    return candidates


def extract_ads_exchanges(
    scans: Sequence[FileScan],
) -> list[NetworkCandidate]:
    """Resolve literal ADS call sites against the other projects' nodes.

    The NetID and port are carried as evidence, not as the peer key: inside
    one repository it is the *symbol* that names the code being read, and a
    NetID resolves to a project only through the `.tsproj` routing this
    build does not parse. The symbol's leading segment is resolved down
    `0016` Q9's ladder against every node outside the calling project;
    ambiguity and non-resolution both yield nothing, in silence.
    """
    by_id = {node.id: node for scan in scans for node in scan.nodes}
    by_project: dict[str, list[GraphNode]] = defaultdict(list)
    for scan in scans:
        by_project[scan.project].extend(scan.nodes)
    candidates: list[NetworkCandidate] = []

    for scan in scans:
        foreign = [
            node
            for project, nodes in sorted(by_project.items())
            if project != scan.project
            for node in nodes
        ]
        for reference in scan_ads_references(scan):
            source = by_id.get(reference.node_id)
            if source is None:
                continue
            resolution = resolve_reference(
                reference.container, source.domain, foreign
            )
            if not resolution.is_resolved or resolution.node_id is None:
                continue
            target = by_id.get(resolution.node_id)
            confidence = resolution.confidence
            if target is None or confidence is None:
                continue
            candidates.append(
                NetworkCandidate(
                    src=reference.node_id,
                    dst=target.id,
                    details=NetworkDetails(
                        protocol=NetworkProtocol.ADS,
                        direction=reference.direction,
                        peer_project=target.project,
                    ),
                    confidence=confidence,
                    evidence=(_evidence(reference),),
                )
            )
    return candidates


def extract_network_exchanges(
    scans: Sequence[FileScan],
) -> list[NetworkCandidate]:
    """Every candidate the three extractors find, in a stable order."""
    return [
        *extract_netvar_exchanges(scans),
        *extract_ecat_exchanges(scans),
        *extract_ads_exchanges(scans),
    ]


# --- emission -------------------------------------------------------------


def to_edges(candidates: Sequence[NetworkCandidate]) -> list[GraphEdge]:
    """Merge candidates onto the `(src, dst, kind)` natural key.

    The merge rules are in this module's docstring; each one exists because
    `edges` admits exactly one `network_exchange` row per node pair and
    ingest order must not decide which.
    """
    grouped: dict[tuple[str, str], list[NetworkCandidate]] = defaultdict(list)
    for candidate in candidates:
        grouped[(candidate.src, candidate.dst)].append(candidate)

    edges: list[GraphEdge] = []
    for (src, dst), group in sorted(grouped.items()):
        directions = {item.details.direction for item in group}
        direction = (
            next(iter(directions))
            if len(directions) == 1
            else NetworkDirection.BIDIRECTIONAL
        )
        protocols = {item.details.protocol for item in group}
        protocol = next(
            candidate
            for candidate in PROTOCOL_PRECEDENCE
            if candidate in protocols
        )
        edges.append(
            GraphEdge(
                src=src,
                dst=dst,
                kind=EdgeKind.NETWORK_EXCHANGE,
                confidence=min(item.confidence for item in group),
                evidence=_merged_evidence(group),
                network_details=NetworkDetails(
                    protocol=protocol,
                    direction=direction,
                    peer_project=group[0].details.peer_project,
                ),
            )
        )
    return edges


def _merged_evidence(group: Sequence[NetworkCandidate]) -> list[EvidenceRef]:
    """Every merged candidate's spans, de-duplicated and ordered."""
    seen: dict[tuple[str, int, int, int, int], EvidenceRef] = {}
    for candidate in group:
        for reference in candidate.evidence:
            key = (
                reference.file,
                reference.span.start_line,
                reference.span.start_col,
                reference.span.end_line,
                reference.span.end_col,
            )
            seen.setdefault(key, reference)
    return [seen[key] for key in sorted(seen)]


def build_network_edges(scans: Sequence[FileScan]) -> list[GraphEdge]:
    """The edges one ingest set's phase-2 pass should write.

    Handed to `GraphStore.upsert_edges` in a single batch, strictly after
    every phase-1 transaction (`0016` Q1) — this module adds no store
    method and writes nothing itself.
    """
    return to_edges(extract_network_exchanges(scans))
