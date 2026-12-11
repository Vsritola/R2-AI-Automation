"""Graph builder: ParserResult to nodes/edges (W5 / S2-8, blueprint §6).

The two-phase resolution engine `0016` decides and `0024` / `0025` amend:

- **Phase 1, per file** — `build_file` validates one `ParserResult` (refusing
  absolute paths, `0016` Q8), passes its nodes and locally derivable edges
  through, and harvests the unresolved references `0012` W3-D1 deferred onto
  `attrs`. The caller hands the same `ParserResult` to `GraphStore.index_file`;
  this module never writes phase-1 rows itself.
- **Phase 2, per project, strictly after every phase-1 transaction** —
  `resolve_references` re-points captured user aliases (`0016` Q5, via the
  `0024` Q1 capture read), runs every reference down the §6 identity ladder
  (`identity.resolve_reference`, `0016` Q9), and writes the resulting
  confidence-carrying edges with `GraphStore.upsert_edges` (`0016` Q1, Q10).
  Warnings are *returned*, never persisted here: the ingest caller (P1-F)
  persists them with `GraphStore.append_warnings` after phase 2 (`0024` Q3).

Frozen symbols this module consumes, never redefines: `GraphNode`,
`GraphEdge`, `NodeKind`, `EdgeKind`, `Domain`, `derive_node_id`, the three
confidence constants (via `identity.Rung`), all from `graph/models.py`. The
store surface it composes is the `0016` "Not changed" nine plus the exactly
two methods `0024` adds (`aliases_for_file`, `append_warnings`).
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence

from pydantic import BaseModel, ConfigDict, Field

from backend.app.graph.identity import (
    Outcome,
    Resolution,
    WARN_REFERENCE_AMBIGUOUS,
    resolve_reference,
    strip_dereference,
)
from backend.app.graph.models import (
    Domain,
    EdgeKind,
    EvidenceRef,
    GraphEdge,
    GraphNode,
    Span,
    fold_identifier,
    normalize_file_path,
)
from backend.app.graph.store import (
    AliasRow,
    GraphQuery,
    GraphStore,
    MAX_QUERY_LIMIT,
    _check_repository_relative,
)
from backend.app.parsers.base import DegradationStage, ParserResult, ParserWarning

# Emitted when a captured user alias cannot be re-pointed after its target
# file's re-index (`0016` Q5). Registered in that record, matching `base.py`'s
# frozen `WARN_CODE_PATTERN`; `0024` Q3 gives it this channel. Declared here
# because the builder is the only producer of the condition.
WARN_ALIAS_TARGET_MISSING = "WARN_ALIAS_TARGET_MISSING"

# Which deferred-`attrs` key becomes which edge kind (`0016` Q10). The other
# four keys (`pragmas`, `direct_addresses`, `std_fb_instances`, `vars`) yield
# no edge by the same table. `tag_bind` has no harvest key in W5: its producer
# (InTouch tag-dictionary ingestion) is W6-C, and phase 2 consumes hand-built
# `UnresolvedReference`s for it until then — the mechanism is kind-agnostic.
_HARVEST_EDGE_KINDS: dict[str, EdgeKind] = {
    "calls": EdgeKind.CALLS,
    "reads": EdgeKind.READS,
    "writes": EdgeKind.WRITES,
}

# `0016` Q10: a read/write entry is resolved "only if the entry's text is a
# single identifier or dotted path" — `0012` captures the RHS as a whole
# expression string, and a multi-token expression was never a reference
# claim. Applied after `strip_dereference`, so `THIS^.bDone` is judged as
# `bDone`.
_IDENTIFIER_OR_DOTTED_RE = re.compile(
    r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)*$"
)


class ProjectTooLargeError(RuntimeError):
    """The project's node set exceeded one `GraphStore.query` page.

    Phase 2's candidate set is the project's nodes (`0016` Q4's
    project-scoped scan), enumerated through the frozen `query` surface,
    which caps a result at `MAX_QUERY_LIMIT` rows and reports overflow via
    `GraphResult.truncated`. Resolving against a silently truncated
    candidate set would emit wrong edges (a reference could resolve
    "uniquely" only because its other candidate was cut off), so the builder
    refuses loudly instead. Raising here is the honest failure; the
    escalation path — a reverse-reference index and a schema bump — is
    already recorded in `0016` Q4 as a W7/M5 decision.
    """


class UnresolvedReference(BaseModel):
    """One reference harvested from `attrs`, awaiting phase-2 resolution.

    The element shape `0024` Q3 leaves to this module, carrying its required
    minimum — the reference text, its already-resolved `Span`, the
    referencing node's id, and the `EdgeKind` its `attrs` key maps to — plus
    the two fields resolution itself needs: `domain` (the domain the ladder
    resolves within; the referencing node's own domain for harvested ST
    references, the *target* domain for hand-built cross-domain references
    such as `tag_bind`) and `file` (the referencing node's normalized file,
    which scopes `0016` Q10 rule 1's file-first pass, keys the
    `WARN_REFERENCE_AMBIGUOUS` row, and decides C-membership in Q4's
    dependents derivation).

    `text` is the reference as written in source; `strip_dereference` is
    applied at resolution time, so a warning can still name what the source
    says.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    text: str
    span: Span
    src_node_id: str
    kind: EdgeKind
    domain: Domain
    file: str


class BuildResult(BaseModel):
    """Phase 1's return contract (`0024` Q3).

    Not persisted, not a wire type, and never present in `contracts/**`: a
    `warnings` field on the job envelope would be a frozen-contract change
    owned by P1-B/P1-E. The four fields are exactly what a caller may rely
    on:

    - `nodes` — what phase 1 hands `index_file` (`0016` Q1).
    - `edges` — the locally derivable edges only (`declares`, parent→child).
      Phase-2 edges are written by `upsert_edges`, never carried here.
    - `unresolved` — the references harvested from `attrs` for phase 2.
    - `warnings` — `ParserWarning`s with `stage = STRUCTURED` (`0024` Q2).
      Empty list, never `None`; build_file itself currently emits none (both
      registered builder codes are phase-2 conditions).
    """

    model_config = ConfigDict(extra="forbid")

    nodes: list[GraphNode]
    edges: list[GraphEdge]
    unresolved: list[UnresolvedReference]
    warnings: list[ParserWarning] = Field(default_factory=list)


def build_file(result: ParserResult, project: str) -> BuildResult:
    """Phase 1: validate one parse and harvest its deferred references.

    Refuses any absolute `node.file` or `warning.file` with the frozen
    `AbsolutePathRejectedError`, raising before anything is returned
    (`0016` Q8): normalization is separator-only and cannot make
    `C:/Users/...` repository-relative, so an absolute path would otherwise
    be stored verbatim as a key — the DEF-18 defect class. The store's own
    `source_file` check remains the backstop; the builder is the producer
    and the producer refuses first.

    `project` is accepted for signature parity with `index_file` (`0016` Q1
    names the pair `build_file(result, project)` / `index_file(result,
    project)`); phase 1 derives nothing from it today.
    """
    del project  # reserved by `0016` Q1's signature; unused in phase 1
    for node in result.nodes:
        _check_repository_relative(node.file)
    for warning in result.warnings:
        _check_repository_relative(warning.file)

    unresolved: list[UnresolvedReference] = []
    for node in result.nodes:
        unresolved.extend(_harvest_references(node))

    return BuildResult(
        nodes=list(result.nodes),
        edges=list(result.edges),
        unresolved=unresolved,
        warnings=[],
    )


def _harvest_references(node: GraphNode) -> list[UnresolvedReference]:
    """The deferred `{text, span}` entries of one node, as references.

    Entry shape is the `0016` Q2 contract (`span` a JSON object,
    reconstructed with `Span(**entry["span"])`). An entry under a harvested
    key that lacks that shape is skipped: `attrs` is `dict[str, Any]` and a
    malformed entry is not a reference claim.

    `0016` Q10's per-key rules, applied here:

    - `reads`/`writes` — only a single identifier or dotted path (after
      dereference stripping) is a reference claim; anything else is dropped
      silently, no warning.
    - `calls` — a call whose (stripped, domain-folded) text names one of the
      same node's `std_fb_instances` is an FB *instance* invocation. Rule 2:
      instances resolve to their type, the type is a standard-library FB
      with no node, so the call yields no edge — and must not be allowed to
      accidentally resolve to some unrelated node that shares the instance's
      name. Skipped at harvest.
    """
    attrs = node.attrs
    # A `std_fb_instances` entry's text is the declaration as written —
    # `"tonRun : TON"` from the real parser, though a bare `"tonRun"` is
    # tolerated — so the instance *name* is the segment before the colon.
    instance_names = {
        fold_identifier(entry["text"].split(":", 1)[0].strip(), node.domain)
        for entry in attrs.get("std_fb_instances", [])
        if isinstance(entry, dict) and isinstance(entry.get("text"), str)
    }
    node_file = normalize_file_path(node.file)

    harvested: list[UnresolvedReference] = []
    for key, kind in _HARVEST_EDGE_KINDS.items():
        for entry in attrs.get(key, []):
            if not isinstance(entry, dict):
                continue
            text = entry.get("text")
            span_payload = entry.get("span")
            if not isinstance(text, str) or not isinstance(span_payload, dict):
                continue
            stripped = strip_dereference(text)
            if kind in (EdgeKind.READS, EdgeKind.WRITES):
                if not _IDENTIFIER_OR_DOTTED_RE.match(stripped):
                    continue
            if kind is EdgeKind.CALLS:
                if fold_identifier(stripped, node.domain) in instance_names:
                    continue
            harvested.append(
                UnresolvedReference(
                    text=text,
                    span=Span(**span_payload),
                    src_node_id=node.id,
                    kind=kind,
                    domain=node.domain,
                    file=node_file,
                )
            )
    return harvested


def resolve_references(
    store: GraphStore,
    build_results: Sequence[BuildResult],
    changed_files: Iterable[str],
    captured_aliases: Mapping[str, Sequence[AliasRow]] | None = None,
) -> list[ParserWarning]:
    """Phase 2: aliases re-pointed, references resolved, edges written.

    Runs strictly after `index_file` has completed for every file in the
    ingest set (`0016` Q1 — phase-2 edges have FK targets only then), over
    the resolution set `C ∪ dependents(C)` (`0016` Q4):

    1. **Re-point captured aliases first** (`0016` Q5). `captured_aliases`
       maps each re-indexed file to the `AliasRow`s read by
       `aliases_for_file` *before* that file's `index_file` cascaded them
       away. A row whose captured `node_id` still exists is restored by
       direct hand-off (`0024` Q1); otherwise the alias text is resolved
       through the ladder against the new node set (candidates only — an
       alias must not re-point through another alias) and re-pointed with
       `upsert_alias`; one that neither branch can place has genuinely lost
       its target and becomes a `WARN_ALIAS_TARGET_MISSING` warning carrying
       the alias text. Re-pointing precedes reference resolution
       deliberately: rung 3 consults the live `aliases` table, and a
       reference that resolved through a user alias before the re-index must
       resolve through it after.
    2. **Resolve the ingest set's own references** — the in-memory harvest
       on `build_results` (`0024` Q3). A dereference form (`SUPER^.Init`)
       resolves its member path within the referencing file's node set
       first, then the project (`0016` Q10 rule 1); ambiguity at either
       scope stops the reference (`0016` Q9 — no fall-through past an
       ambiguous rung, no warning-free guess). Resolved references become
       edges carrying the winning rung's confidence and an `EvidenceRef`
       from the reference's already-resolved span; duplicates collapse onto
       one `(src, dst, kind)` edge with every span retained in `evidence`
       (`0016` Q10). A `reads`/`writes` reference resolving to its own
       source node emits no edge and no warning (`0025` Q1 — the ST
       return-value idiom; guarded in `_merge`). Ambiguous references warn
       `WARN_REFERENCE_AMBIGUOUS`; unresolved references drop silently —
       the expected majority.
    3. **Re-derive dependents' inbound edges** (`0016` Q4). Every stored
       node outside `C` is re-harvested from its durable `attrs`; a
       reference that resolves to a node in a changed file re-derives that
       edge (the one probe 1 showed the cascade destroying). This pass emits
       edges only, never warnings: a warning describes one resolution run
       over one version of *its own* file (`0024` Q3's lifecycle — wiped by
       that file's next `index_file`), and appending a non-ingested file's
       ambiguity on every neighbour's re-index would both flood
       `ingest_warnings` and duplicate rows on each run. Pinned by
       `test_dependents_pass_appends_no_warnings_for_unchanged_files`.

    Edges are written in one `upsert_edges` batch. Warnings are **returned**,
    not persisted: the ingest caller appends them exactly once, after this
    function returns (`0024` Q3 — the sink is P1-F's `append_warnings` call).

    **The project scope is derived from the ingest set itself** — the
    distinct `node.project` values on `build_results`' nodes — never taken
    as a parameter. Two project notions coexist in the store: `index_file`'s
    `project` argument keys the `files` row, while every *node* carries the
    project its parser derived (`0012` — for ST, the nearest `.plcproj`
    ancestor), and `query(projects=...)` filters on the latter. A caller
    passing its bookkeeping string here would enumerate zero candidates and
    every reference would go silently unresolved — a vacuous pass, the exact
    silent-failure shape DEF-23 had. Deriving the scope from the nodes being
    resolved is the only reading under which C's own nodes are candidates at
    all, which `0016` Q4's C ↔ C resolution requires. Pinned by the P1-C
    evidence probe (real parser output resolves with nobody passing the
    parser-derived project string).

    Raises:
        ProjectTooLargeError: if the scope's node set overflows one `query`
            page (`MAX_QUERY_LIMIT`); resolving against a silently truncated
            candidate set would emit wrong edges.
    """
    changed = {normalize_file_path(path) for path in changed_files}

    projects = tuple(
        sorted(
            {
                node.project
                for build_result in build_results
                for node in build_result.nodes
            }
        )
    )
    if projects:
        enumeration = store.query(
            GraphQuery(projects=projects, limit=MAX_QUERY_LIMIT)
        )
        if enumeration.truncated:
            raise ProjectTooLargeError(
                f"projects {projects!r} hold more than {MAX_QUERY_LIMIT} "
                "nodes; phase 2 refuses to resolve against a truncated "
                "candidate set"
            )
        candidates = enumeration.nodes
    else:
        candidates = []
    nodes_by_id = {node.id: node for node in candidates}

    warnings: list[ParserWarning] = []

    # 1. Alias re-point (`0016` Q5), before any rung-3 lookup can run.
    #
    # Two branches, reconciling the two records' descriptions of this step.
    # An alias is the user's own text, not derived from source — it need not
    # resemble its target's name at all. So: if the captured `node_id` still
    # exists (derive_node_id is content-addressed, so a surviving id is the
    # same identity), the re-point is `0024` Q1's "direct hand-off" of the
    # row's own fields to `upsert_alias`. Only when the id is gone (member
    # renamed, file moved — both change the derivation) is the alias text
    # resolved through the Q9 ladder against the new nodes, `0016` Q5's
    # sentence. An alias neither branch can place has genuinely lost its
    # target and warns. Text resolution alone would falsely warn on — and
    # silently drop — every alias whose text does not echo its target's
    # name, which is the exact loss Q5 exists to prevent. Pinned by
    # `test_rung_3_edge_survives_reindex_because_repoint_runs_first` (id
    # branch) and `test_alias_round_trip_capture_reindex_repoint_resolve`
    # (text branch).
    for capture_file, rows in (captured_aliases or {}).items():
        warning_file = normalize_file_path(capture_file)
        for row in rows:
            if row.node_id in nodes_by_id:
                store.upsert_alias(row.alias, row.domain, row.node_id, row.source)
                continue
            outcome = resolve_reference(row.alias, row.domain, candidates)
            if outcome.outcome is Outcome.RESOLVED:
                assert outcome.node_id is not None  # RESOLVED invariant
                store.upsert_alias(row.alias, row.domain, outcome.node_id, row.source)
            else:
                detail = (
                    f"matched {outcome.candidate_count} candidates"
                    if outcome.outcome is Outcome.AMBIGUOUS
                    else "matched no node"
                )
                warnings.append(
                    ParserWarning(
                        code=WARN_ALIAS_TARGET_MISSING,
                        message=(
                            f"user alias '{row.alias}' ({row.domain.value}) could "
                            f"not be re-pointed after re-index: {detail}"
                        ),
                        file=warning_file,
                        span=None,
                        stage=DegradationStage.STRUCTURED,
                    )
                )

    # Accumulated phase-2 edges, keyed by the `edges` table's natural key so
    # duplicate references collapse onto one edge with all spans retained.
    pending: dict[tuple[str, str, EdgeKind], _PendingEdge] = {}

    def _merge(reference: UnresolvedReference, resolution: Resolution) -> None:
        assert resolution.node_id is not None and resolution.confidence is not None
        # `0025` Q1 — `0016` Q10's fourth rule. A `reads`/`writes` reference
        # resolving to the very node that carries it is ST's return-value
        # idiom (`Run := TRUE` inside METHOD `Run`), not a relationship
        # between two nodes, and it inflates degree — the live ranking
        # mechanism now that W5-H's pagerank is `cut`. Discarded here, before
        # the key is built, so no `_PendingEdge` is created and no
        # `EvidenceRef` span accumulates either. **No warning**, deliberately:
        # the construct fires on every function in the corpus (`0025` probe
        # 3), so Q9's flood argument applies and `0025` registers no `WARN_`
        # code. `_merge` is named by that record because it is the single
        # point both phase-2 passes funnel through — the two call sites would
        # need the guard twice, and `_resolve_one` is the wrong place because
        # resolution is not what changes, emission is. Kind-scoped: a `calls`
        # self-edge is genuine recursion and must survive (`0025` Q2);
        # `declares` is phase-1 and never reaches here.
        if resolution.node_id == reference.src_node_id and reference.kind in (
            EdgeKind.READS,
            EdgeKind.WRITES,
        ):
            return
        key = (reference.src_node_id, resolution.node_id, reference.kind)
        entry = pending.get(key)
        evidence = EvidenceRef(file=reference.file, span=reference.span)
        if entry is None:
            pending[key] = _PendingEdge(
                confidence=resolution.confidence, evidence=[evidence]
            )
        else:
            entry.confidence = max(entry.confidence, resolution.confidence)
            entry.evidence.append(evidence)

    # 2. The ingest set's own references (phase-1 harvest, `0024` Q3).
    for build_result in build_results:
        for reference in build_result.unresolved:
            resolution = _resolve_one(reference, candidates, store)
            if resolution.outcome is Outcome.RESOLVED:
                _merge(reference, resolution)
            elif resolution.outcome is Outcome.AMBIGUOUS:
                warnings.append(
                    ParserWarning(
                        code=WARN_REFERENCE_AMBIGUOUS,
                        message=(
                            f"reference '{reference.text}' matched "
                            f"{resolution.candidate_count} candidates; no edge "
                            "emitted"
                        ),
                        file=reference.file,
                        span=reference.span,
                        stage=DegradationStage.STRUCTURED,
                    )
                )
            # UNRESOLVED: silent by design (`0016` Q9/Q10 — the majority).

    # 3. Dependents: re-derive edges into C from unchanged files' `attrs`.
    for node in candidates:
        if node.file in changed:
            continue
        for reference in _harvest_references(node):
            resolution = _resolve_one(reference, candidates, store)
            if resolution.outcome is not Outcome.RESOLVED:
                continue
            assert resolution.node_id is not None
            target = nodes_by_id.get(resolution.node_id)
            if target is None or target.file not in changed:
                continue
            _merge(reference, resolution)

    store.upsert_edges(
        [
            GraphEdge(
                src=src,
                dst=dst,
                kind=kind,
                confidence=entry.confidence,
                evidence=entry.evidence,
            )
            for (src, dst, kind), entry in pending.items()
        ]
    )
    return warnings


class _PendingEdge:
    """Mutable accumulator for one `(src, dst, kind)` edge under merge."""

    __slots__ = ("confidence", "evidence")

    def __init__(self, confidence: float, evidence: list[EvidenceRef]) -> None:
        self.confidence = confidence
        self.evidence = evidence


def _resolve_one(
    reference: UnresolvedReference,
    candidates: Sequence[GraphNode],
    store: GraphStore,
) -> Resolution:
    """Run one reference down the ladder with `0016` Q10 rule 1's scoping.

    A dereference form (`SUPER^.x` / `THIS^.x`) resolves its member path
    within the referencing file's node set first, then the project. Only an
    *unresolved* file pass falls through to the project: an ambiguous file
    pass stops the reference, because descending past an ambiguity is
    forbidden (`0016` Q9) at scope boundaries exactly as at rung boundaries.
    The file pass carries no alias lookup — rung 3 is domain-global and
    belongs to the project pass.
    """
    stripped = strip_dereference(reference.text)
    if stripped != reference.text:
        file_candidates = [
            node for node in candidates if node.file == reference.file
        ]
        file_pass = resolve_reference(stripped, reference.domain, file_candidates)
        if file_pass.outcome is not Outcome.UNRESOLVED:
            return file_pass
    return resolve_reference(
        stripped, reference.domain, candidates, alias_lookup=store.lookup_by_alias
    )
