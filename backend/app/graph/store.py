"""`GraphStore` — the frozen interface over the graph database (§6 storage).

Implemented at W5 (S2-7). The DDL these methods apply is frozen in
`backend.app.graph.schema`, and the rationale for both the DDL and this
store's design is in `docs/decisions/0010-graph-and-parser-contract-freeze.md`
and `docs/decisions/0015-graphstore-implementation.md`.

**Connection model — frozen, and the subtlest thing in this block.**

* The store owns **exactly one writer connection**, serialized by an explicit
  lock. WAL's readers-don't-block-writers property holds *only across
  separate connections*, so a design that shares one connection for reads and
  writes silently serializes everything and then presents as a performance
  problem in M5 rather than as the design error it is.
* Read paths use their **own** connections.
* `schema.CONNECTION_PRAGMAS` are applied on **every** connection the store
  opens — `foreign_keys` is off by default in SQLite, so the schema's cascade
  clauses are inert on any connection that forgets them.
* No connection is shared across threads or event loops.
* Each file's rows (`files`, `nodes`, `edges`, `ingest_warnings`) are written
  in **one transaction per file**, so a crash mid-ingest can never leave a
  half-indexed file. The executor's single-writer lease is the outer
  guarantee; this is the inner one.

Query parameters travel as typed, frozen request models rather than as
`dict[str, Any]`: an untyped query surface is how W7 would end up inventing
the contract this freeze exists to prevent.
"""

from __future__ import annotations

import datetime
import enum
import json
import sqlite3
import struct
import threading
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from backend.app.graph import schema
from backend.app.graph.models import (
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
    fold_identifier,
    normalize_file_path,
)
from backend.app.graph.schema import (
    DEFAULT_SCHEMA_MISMATCH_POLICY,
    SchemaMismatchPolicy,
    graph_db_path,
)
from backend.app.graph.vec_runtime import load_sqlite_vec
from backend.app.parsers.base import (
    DegradationStage,
    ParserResult,
    ParserWarning,
)
from backend.app.parsers.line_map import LineMap

# Read-shape caps. §12 targets p95 < 500 ms for a graph query, which is only
# reachable if a pathological request cannot ask for the whole graph.
DEFAULT_QUERY_LIMIT = 200
MAX_QUERY_LIMIT = 5000
MAX_TRAVERSAL_DEPTH = 6
MAX_SUBGRAPH_NODES = 2000

# Batch width for the traversal helpers' IN-lists (DEF-62, 0158 decision 3).
# MEASURED, not copied, at P16-R2 -- the harness and its full output are in
# docs/verification/evidence/v2-p16r2-seed-cap.txt. The lines below are that
# output, verbatim:
#   FLOOR 2N+7+1<=999 -> N<=495
#   BATCH size=100 statements=400 rows=7982 median_s=1.939
#   BATCH size=200 statements=100 rows=7982 median_s=1.914
#   BATCH size=250 statements=64 rows=7982 median_s=1.894
#   BATCH size=400 statements=25 rows=7982 median_s=1.896
#   BATCH size=495 statements=25 rows=7982 median_s=1.894
#   BATCH size=496 OperationalError too many SQL variables
#   CHOSEN size=495 statements=25 median_s=1.894 rule=fewest-statements-within-10pct-then-largest
#   SEEDS size=500 statements=4 rows=2000 median_s=0.002
#   SEEDS size=495 statements=5 rows=2000 median_s=0.002
#   UNIFY yes -- _existing_seed_ids shares the constant
# The edge lookup binds both ends of an edge plus up to seven kinds plus one
# confidence, so 2N + 8 must fit SQLITE_LIMIT_VARIABLE_NUMBER on a build where
# that limit is 999 (it was, before SQLite 3.32); the measurement decides at or
# below that floor. UNIFY was yes, so `_existing_seed_ids` gave up its own 500
# and shares this constant.
_IN_LIST_BATCH_SIZE = 495


def _batches(ids: Sequence[str], size: int = _IN_LIST_BATCH_SIZE) -> Iterator[list[str]]:
    """Consecutive slices of `ids`, each at most `size` long, in order."""
    id_list = list(ids)
    for start in range(0, len(id_list), size):
        yield id_list[start : start + size]


class TraversalDirection(enum.StrEnum):
    """Which way `subgraph` walks edges from its seeds.

    `INBOUND` is what an impact query needs: "who reads this symbol" walks
    edges backwards, including `network_exchange` edges into other projects.
    """

    OUTBOUND = "outbound"
    INBOUND = "inbound"
    BOTH = "both"


class FileChangeReason(enum.StrEnum):
    """Why a file must be re-parsed (§6 incremental indexing).

    `PARSER_CHANGED` is not optional cleverness: when a parser improves,
    unchanged files must be re-parsed, and a content-only comparison would
    keep the previous milestone's output forever.
    """

    NEW = "new"
    CONTENT_CHANGED = "content_changed"
    PARSER_CHANGED = "parser_changed"


class FileIndexState(BaseModel):
    """The identity of one file as the index knows (or would know) it."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(min_length=1)
    content_hash: str = Field(min_length=64, max_length=64)
    parser_name: str = Field(min_length=1)
    parser_version: str = Field(min_length=1)


class FileChange(BaseModel):
    """One file that needs re-parsing, and why."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(min_length=1)
    reason: FileChangeReason


class GraphQuery(BaseModel):
    """Filtered node lookup — the shape behind `POST /graph/query`.

    Empty collections mean "no filter on this field". `name` matches exactly;
    `name_normalized` matches the identity ladder's normalized rung.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    domains: tuple[Domain, ...] = ()
    kinds: tuple[NodeKind, ...] = ()
    projects: tuple[str, ...] = ()
    files: tuple[str, ...] = ()
    name: str | None = None
    name_normalized: str | None = None
    limit: int = Field(default=DEFAULT_QUERY_LIMIT, ge=1, le=MAX_QUERY_LIMIT)


class SubgraphRequest(BaseModel):
    """Seeded traversal — the shape behind `POST /graph/subgraph`.

    `max_nodes` is capped rather than optional: a traversal that can return
    the whole graph is a UI freeze and a blown query budget, not a feature.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    seed_ids: tuple[str, ...] = Field(min_length=1)
    depth: int = Field(default=1, ge=1, le=MAX_TRAVERSAL_DEPTH)
    edge_kinds: tuple[EdgeKind, ...] = ()
    direction: TraversalDirection = TraversalDirection.BOTH
    min_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    max_nodes: int = Field(
        default=MAX_SUBGRAPH_NODES, ge=1, le=MAX_SUBGRAPH_NODES
    )


class GraphResult(BaseModel):
    """Nodes and edges returned by a read.

    `truncated` is explicit so a capped result is never mistaken for a
    complete one — an honest partial answer, per the §5 preview discipline.
    """

    model_config = ConfigDict(extra="forbid")

    nodes: list[GraphNode]
    edges: list[GraphEdge]
    truncated: bool = False


class ProjectFindings(BaseModel):
    """What one ingest left behind for a project: its warnings, and the
    PLC project names the parser stamped on the files it walked.

    Two things in one result because they answer one question — *"what did
    the ingest make of my project"* — and because `run-block` §5 lets
    `P9-G2`'s brief name exactly one new public method on this module. A
    second read would need a second method, which is a halt line; and
    reporting stamped names from the whole index instead of from this
    project's own files would answer a different question than the caller
    asked.

    `stamped_projects` is the second limb of the operator's answer on audit
    gap 22 (`0075` decision 6), handed to `P9-G2` by `P9-G`. It matters
    because `GraphNode.project` — not the name the ingest reports — is what
    `GraphQuery.projects` and `GenerateRequest.project` filter on, so these
    are the only values a caller can go on to use.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Every persisted warning for this project's files, in insertion order.
    #: Duplicates are returned rather than collapsed: `append_warnings` is
    #: deliberately not idempotent and a reader that hid that would make a
    #: double-append invisible.
    warnings: tuple[ParserWarning, ...] = ()

    #: Distinct `GraphNode.project` values stamped on this project's files,
    #: sorted. Empty when the project was never ingested.
    stamped_projects: tuple[str, ...] = ()


class SchemaCheck(BaseModel):
    """Outcome of the §12 version check for one component."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    component: str
    found_version: int | None
    expected_version: int
    action: SchemaMismatchPolicy | None = None

    @property
    def matches(self) -> bool:
        """Whether the stamped version is exactly the expected one."""
        return self.found_version == self.expected_version


class AliasRow(BaseModel):
    """One alias row as `aliases_for_file` returns it (decision 0024 Q1).

    A store-local frozen model on `SchemaCheck`'s precedent rather than a
    4-tuple: all four values are strings, `alias` and `node_id` are
    interchangeable by type, and a transposition in a tuple unpack would
    type-check and silently re-point the wrong alias — a silent-wrong-answer
    defect in the exact code path `0016` Q5 exists to make visible. `domain`
    is validated back into a `Domain` here, once, at the boundary, because
    every consumer (`upsert_alias`, `lookup_by_alias`) takes a `Domain`.

    Field order is deliberately `upsert_alias`'s parameter order, so the Q5
    re-point reads as a direct hand-off. `created_at` is deliberately not
    returned: the re-point cannot restore it (`0024` Q1's named limitation),
    and returning it would invite the attempt.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    alias: str
    domain: Domain
    node_id: str
    source: str


# --- Exception taxonomy (decision 0015, Q14) -------------------------------
# A module-local base, per the W4 house precedent (`SerializerError` in
# serializer_twincat.py) rather than reusing `backend.app.errors.APIException`
# — that class is HTTP-facing, and binding persistence to transport is W7's
# job, not this wave's. This family is an *addition* to store.py's surface:
# no existing method's name, signature or return type changes because of it.
class GraphStoreError(Exception):
    """Base class for every error `GraphStore` raises across its boundary.

    No raw `sqlite3.IntegrityError` or `sqlite3.OperationalError` should ever
    reach a caller outside this module; every write and read path wraps those
    two exception types at its own boundary into one of this family's named
    subclasses.
    """


class GraphIntegrityError(GraphStoreError):
    """A write violated a foreign-key or CHECK constraint."""


class GraphOperationalError(GraphStoreError):
    """A write or read could not complete against the database engine.

    Defensive wrap: under WAL with `busy_timeout` set, lock contention beyond
    the timeout is the anticipated (if rare) trigger.
    """


class AbsolutePathRejectedError(GraphStoreError):
    """`index_file` was given a non-repository-relative `source_file`.

    Raised before any write. `index_file` verifies and refuses; it never
    normalizes an absolute path on the caller's behalf (decision 0015, Q12).
    """


class GraphRebuildBlockedError(GraphStoreError):
    """`rebuild()` was called while a store-opened reader connection is open.

    A real refusal, not a race-prone detection: on Windows, unlinking a file
    with a live reader handle fails outright, so refusing before teardown
    starts is the only design that cannot leave the database half-deleted.
    """


class GraphRebuildFailedError(GraphStoreError):
    """`rebuild()` could not remove a database file during teardown.

    Wraps an `OSError` raised by `Path.unlink()` (review finding F-10) —
    Windows raises `PermissionError` for a file with a live handle (e.g. an
    externally-held `-wal` file); any platform can raise it for an ordinary
    permission or I/O failure. This error always leaves the store closed:
    `close()` has already run by the time any unlink is attempted, and
    `rebuild()` does not reopen on failure. The graph index is entirely
    derived from the source files on disk, so a partially-removed file set
    is not corruption of a source of truth — the caller's recovery is to
    call `rebuild()` again, not to inspect or repair the database files.
    """


class VectorExtensionUnavailableError(GraphStoreError):
    """The sqlite-vec runtime capability probe failed.

    Raised by `ensure_vector_table` when `enable_load_extension`,
    `sqlite_vec.load`, or the `CREATE VIRTUAL TABLE` step fails at runtime —
    never swallowed, never given a silent fallback vector implementation.
    """


class GraphStoreNotOpenError(GraphStoreError):
    """A write or lifecycle method was called before `open()`.

    Replaces a bare `assert self._writer_conn is not None` at nine call
    sites (review finding F-23): `assert` is elided under `python -O` —
    the PyInstaller-packaged build's own condition — which would turn a
    named refusal into an `AttributeError: 'NoneType' object has no
    attribute 'execute'`. Un-elided, `assert` raises `AssertionError`,
    which is not a member of this taxonomy either.
    """



# --- Module-level helpers (no `self`; pure translation / validation) -------
_NODE_SELECT_COLUMNS = (
    "id, kind, name, domain, project, file, "
    "span_start_line, span_start_col, span_end_line, span_end_col, "
    "attrs_json"
)
_EDGE_SELECT_COLUMNS = (
    "src, dst, kind, confidence, evidence_json, "
    "network_protocol, network_direction, network_peer_project"
)


def _in_clause(column: str, count: int) -> str:
    """`column IN (?, ?, ...)` for `count` placeholders."""
    return f"{column} IN ({','.join(['?'] * count)})"


def _check_repository_relative(source_file: str) -> None:
    """Verify-and-refuse per decision 0015 Q12. Never normalizes.

    Raises:
        AbsolutePathRejectedError: if `source_file` is a POSIX absolute path,
            a Windows drive-letter/UNC form, or contains a backslash at all.
    """
    if source_file.startswith("/") or "\\" in source_file:
        raise AbsolutePathRejectedError(
            f"source_file must be repository-relative: {source_file!r}"
        )
    if len(source_file) >= 2 and source_file[1] == ":" and source_file[0].isalpha():
        raise AbsolutePathRejectedError(
            f"source_file must be repository-relative: {source_file!r}"
        )


def _safe_rollback(conn: sqlite3.Connection) -> None:
    """Roll back only if a transaction is active; never mask the original error.

    ``ROLLBACK`` issued with no transaction active raises
    `sqlite3.OperationalError: cannot rollback - no transaction is active`,
    which would silently replace the exception that triggered the rollback in
    the first place (decision 0015 Q14; review finding F-01). Swallowing that
    secondary failure here is the fix: the caller must see the original
    `IntegrityError` / `OperationalError`, never this one.
    """
    try:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
    except sqlite3.Error:
        pass


def _node_from_row(row: tuple[Any, ...]) -> GraphNode:
    """Reconstruct a `GraphNode` from a row shaped like `_NODE_SELECT_COLUMNS`."""
    return GraphNode(
        id=row[0],
        kind=NodeKind(row[1]),
        name=row[2],
        domain=Domain(row[3]),
        project=row[4],
        file=row[5],
        span=Span(
            start_line=row[6], start_col=row[7], end_line=row[8], end_col=row[9]
        ),
        attrs=json.loads(row[10]),
    )


def _edge_from_row(row: tuple[Any, ...]) -> GraphEdge:
    """Reconstruct a `GraphEdge` from a row shaped like `_EDGE_SELECT_COLUMNS`."""
    network_protocol = row[5]
    details = None
    if network_protocol is not None:
        details = NetworkDetails(
            protocol=NetworkProtocol(network_protocol),
            direction=NetworkDirection(row[6]),
            peer_project=row[7],
        )
    evidence = [EvidenceRef.model_validate(item) for item in json.loads(row[4])]
    return GraphEdge(
        src=row[0],
        dst=row[1],
        kind=EdgeKind(row[2]),
        confidence=row[3],
        evidence=evidence,
        network_details=details,
    )


def _direction_columns(
    direction: TraversalDirection,
) -> tuple[tuple[str, str], ...]:
    """(anchor column, candidate column) pairs to query for one direction.

    `BOTH` returns both pairs so `subgraph` walks outbound and inbound edges
    from the same frontier in one level.
    """
    if direction is TraversalDirection.OUTBOUND:
        return (("src", "dst"),)
    if direction is TraversalDirection.INBOUND:
        return (("dst", "src"),)
    return (("src", "dst"), ("dst", "src"))


class GraphStore:
    """Owner of the graph database file and of its single writer connection.

    Implemented at W5 (S2-7) strictly inside this interface. Constructing a
    store performs no I/O; `open()` is explicit so a caller decides when the
    file is created and when the version check runs.
    """

    def __init__(self, db_path: Path | None = None) -> None:
        """Bind a store to a database file.

        Args:
            db_path: database file to use. Defaults to
                `schema.graph_db_path()`, i.e. the per-user data directory
                resolved by `backend.app.jobs.resolve_data_dir`. Tests pass a
                temporary path; nothing else should.
        """
        self.db_path: Path = db_path if db_path is not None else graph_db_path()
        self._writer_conn: sqlite3.Connection | None = None
        self._writer_lock = threading.Lock()
        self._reader_count_lock = threading.Lock()
        self._open_reader_count = 0

    # --- lifecycle --------------------------------------------------------
    def open(self) -> None:
        """Open the writer connection, applying every per-connection pragma.

        Creates the database file if absent. Does not apply the schema and
        does not check the version stamp; those are separate, explicit calls.
        Idempotent: calling `open()` on an already-open store is a no-op.
        """
        if self._writer_conn is not None:
            return
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            conn = sqlite3.connect(
                str(self.db_path), check_same_thread=True, isolation_level=None
            )
            for pragma in schema.CONNECTION_PRAGMAS:
                conn.execute(pragma)
        except sqlite3.Error as exc:
            raise GraphOperationalError(str(exc)) from exc
        self._writer_conn = conn

    def _require_writer(self) -> sqlite3.Connection:
        """Return the writer connection, refusing if `open()` has not run.

        Replaces a bare `assert self._writer_conn is not None` at nine call
        sites (review finding F-23): `assert` is elided under `python -O`,
        which would turn a named refusal into an `AttributeError` on `None`
        in exactly the packaged build the installer ships. Returning a
        non-optional `sqlite3.Connection` is what keeps mypy clean without
        the assert acting as a type-narrowing crutch.
        """
        if self._writer_conn is None:
            raise GraphStoreNotOpenError("GraphStore.open() must run first")
        return self._writer_conn

    def apply_schema(self) -> None:
        """Apply `schema.SCHEMA_STATEMENTS` and stamp `schema_meta`.

        Idempotent: every statement is `IF NOT EXISTS`, and the persistent
        WAL pragma is set once at creation.
        """
        conn = self._require_writer()
        with self._writer_lock:
            try:
                for pragma in schema.PERSISTENT_PRAGMAS:
                    conn.execute(pragma)
                for statement in schema.SCHEMA_STATEMENTS:
                    conn.execute(statement)
                from backend.app.manuals.schema import ensure_manual_and_fts_schema

                ensure_manual_and_fts_schema(conn)
                now = datetime.datetime.now(datetime.timezone.utc).isoformat()
                conn.executemany(
                    schema.UPSERT_SCHEMA_META_SQL,
                    schema.initial_schema_meta_rows(now),
                )
            except sqlite3.Error as exc:
                raise GraphOperationalError(str(exc)) from exc

    def check_schema_version(self) -> SchemaCheck:
        """Compare the stamped graph version against `GRAPH_SCHEMA_VERSION`.

        Never proceeds against an unrecognised or newer stamp: it reports the
        mismatch with the action the caller must take (§12 — default
        `SchemaMismatchPolicy.REBUILD`, migrate opt-in, never silent
        corruption). A missing row (never `apply_schema()`'d) is reported as
        `found_version=None` with `action=None` — a distinct condition from a
        version mismatch, per decision 0015 Q6: it means "run apply_schema()",
        not "rebuild a wrong version".
        """
        conn = self._require_writer()
        with self._writer_lock:
            try:
                row = conn.execute(
                    schema.SELECT_SCHEMA_META_SQL, (schema.SCHEMA_COMPONENT_GRAPH,)
                ).fetchone()
            except sqlite3.Error as exc:
                raise GraphOperationalError(str(exc)) from exc

        expected = schema.GRAPH_SCHEMA_VERSION
        found_version: int | None = row[1] if row is not None else None
        action: SchemaMismatchPolicy | None = None
        if found_version is not None and found_version != expected:
            action = SchemaMismatchPolicy.REBUILD
        return SchemaCheck(
            component=schema.SCHEMA_COMPONENT_GRAPH,
            found_version=found_version,
            expected_version=expected,
            action=action,
        )

    def rebuild(
        self, policy: SchemaMismatchPolicy = DEFAULT_SCHEMA_MISMATCH_POLICY
    ) -> None:
        """Discard and recreate the index per §12's migrate-or-rebuild.

        Refused, not merely detected, while a store-opened reader connection
        is still open (decision 0015 Q7): on Windows, unlinking a file with a
        live reader handle fails outright, so detecting an open reader after
        starting teardown is already too late. `_reader_count_lock` is held
        across this entire method — the check, `close()`, every unlink, and
        the subsequent `open()`/`apply_schema()` (review finding F-10): the
        check-then-act race the review named is closed by holding the same
        lock `_reader_connection` now acquires before it ever opens a handle
        (see that method's docstring), so no new reader can open in the
        window between the check and the unlinks. `policy` is accepted for
        the §12 surface but M2 ships exactly one schema version, so there is
        no migration path yet to select between `REBUILD` and `MIGRATE`;
        both currently perform the same full rebuild.

        Raises:
            GraphRebuildBlockedError: a store-opened reader connection is
                still open.
            GraphRebuildFailedError: an `OSError` unlinking one of the
                database's files (main, `-wal`, `-shm`). By the time this
                can happen, `close()` has already run and this method does
                not reopen on failure, so the store is left **closed**. The
                index is derived data, not a source of truth, so a
                partially-removed file set is not corruption — the caller's
                recovery is simply to call `rebuild()` again.
        """
        with self._reader_count_lock:
            if self._open_reader_count != 0:
                raise GraphRebuildBlockedError(
                    "rebuild() refused: a reader connection is still open"
                )
            del policy  # no registered migration exists yet (decision 0015 Q6)
            if self._writer_conn is not None:
                self.close()
            for suffix in ("-wal", "-shm", ""):
                candidate = self.db_path.with_name(self.db_path.name + suffix)
                try:
                    if candidate.exists():
                        candidate.unlink()
                except OSError as exc:
                    raise GraphRebuildFailedError(
                        f"rebuild() could not remove {candidate}: {exc}"
                    ) from exc
            self.open()
            self.apply_schema()

    def close(self) -> None:
        """Close the writer connection. Safe to call when never opened."""
        with self._writer_lock:
            if self._writer_conn is not None:
                self._writer_conn.close()
                self._writer_conn = None

    # --- internal: reader connections --------------------------------------
    @contextmanager
    def _reader_connection(self) -> Iterator[sqlite3.Connection]:
        """Open a private, self-contained connection for one read.

        Applies `schema.CONNECTION_PRAGMAS` (readers reset them too — Q2), and
        tracks the open-reader count `rebuild()` refuses against (Q7).
        `_reader_count_lock` is held across connect, pragmas and the
        increment itself (review finding F-10's lock-order note in decision
        0015): no reader handle can exist that the count does not know
        about, and no `rebuild()` teardown can begin in the gap between a
        reader opening its connection and this method recording it.
        """
        conn: sqlite3.Connection | None = None
        with self._reader_count_lock:
            try:
                conn = sqlite3.connect(str(self.db_path), check_same_thread=True)
                for pragma in schema.CONNECTION_PRAGMAS:
                    conn.execute(pragma)
            except sqlite3.Error as exc:
                if conn is not None:
                    conn.close()
                raise GraphOperationalError(str(exc)) from exc
            self._open_reader_count += 1
        try:
            yield conn
        finally:
            with self._reader_count_lock:
                self._open_reader_count -= 1
            conn.close()

    # --- internal: raw SQL execution, no locking (caller-managed) ----------
    def _execute_node_upserts(
        self, conn: sqlite3.Connection, nodes: list[GraphNode]
    ) -> None:
        if not nodes:
            return
        sql = (
            "INSERT INTO nodes ("
            "id, kind, name, name_normalized, domain, project, file, "
            "span_start_line, span_start_col, span_end_line, span_end_col, "
            "attrs_json"
            ") VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET "
            "kind = excluded.kind, "
            "name = excluded.name, "
            "name_normalized = excluded.name_normalized, "
            "domain = excluded.domain, "
            "project = excluded.project, "
            "file = excluded.file, "
            "span_start_line = excluded.span_start_line, "
            "span_start_col = excluded.span_start_col, "
            "span_end_line = excluded.span_end_line, "
            "span_end_col = excluded.span_end_col, "
            "attrs_json = excluded.attrs_json"
        )
        rows = [
            (
                node.id,
                node.kind.value,
                node.name,
                node.name_normalized,
                node.domain.value,
                node.project,
                normalize_file_path(node.file),
                node.span.start_line,
                node.span.start_col,
                node.span.end_line,
                node.span.end_col,
                json.dumps(node.attrs),
            )
            for node in nodes
        ]
        conn.executemany(sql, rows)

    def _execute_edge_upserts(
        self, conn: sqlite3.Connection, edges: list[GraphEdge]
    ) -> None:
        if not edges:
            return
        sql = (
            "INSERT INTO edges ("
            "src, dst, kind, confidence, evidence_json, "
            "network_protocol, network_direction, network_peer_project"
            ") VALUES (?, ?, ?, ?, ?, ?, ?, ?) "
            "ON CONFLICT(src, dst, kind) DO UPDATE SET "
            "confidence = excluded.confidence, "
            "evidence_json = excluded.evidence_json, "
            "network_protocol = excluded.network_protocol, "
            "network_direction = excluded.network_direction, "
            "network_peer_project = excluded.network_peer_project"
        )
        rows = []
        for edge in edges:
            details = edge.network_details
            rows.append(
                (
                    edge.src,
                    edge.dst,
                    edge.kind.value,
                    edge.confidence,
                    json.dumps(
                        [
                            ref.model_dump(mode="json", exclude_none=True)
                            for ref in edge.evidence
                        ]
                    ),
                    details.protocol.value if details else None,
                    details.direction.value if details else None,
                    details.peer_project if details else None,
                )
            )
        conn.executemany(sql, rows)

    def _execute_warning_inserts(
        self, conn: sqlite3.Connection, warnings: list[ParserWarning]
    ) -> None:
        if not warnings:
            return
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        rows = []
        for warning in warnings:
            span = warning.span
            rows.append(
                (
                    normalize_file_path(warning.file),
                    warning.code,
                    warning.message,
                    warning.stage.value,
                    span.start_line if span is not None else None,
                    span.start_col if span is not None else None,
                    span.end_line if span is not None else None,
                    span.end_col if span is not None else None,
                    now,
                )
            )
        conn.executemany(
            "INSERT INTO ingest_warnings ("
            "file, code, message, stage, "
            "span_start_line, span_start_col, span_end_line, span_end_col, "
            "created_at"
            ") VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            rows,
        )

    def _execute_file_row_upsert(
        self, conn: sqlite3.Connection, result: ParserResult, project: str, path: str
    ) -> None:
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        line_map_json = (
            result.line_map.model_dump_json() if result.line_map is not None else None
        )
        conn.execute(
            "INSERT INTO files ("
            "path, project, content_hash, parser_name, parser_version, "
            "stage, indexed_at, line_map_json"
            ") VALUES (?, ?, ?, ?, ?, ?, ?, ?) "
            "ON CONFLICT(path) DO UPDATE SET "
            "project = excluded.project, "
            "content_hash = excluded.content_hash, "
            "parser_name = excluded.parser_name, "
            "parser_version = excluded.parser_version, "
            "stage = excluded.stage, "
            "indexed_at = excluded.indexed_at, "
            "line_map_json = excluded.line_map_json",
            (
                path,
                project,
                result.content_hash,
                result.parser_name,
                result.parser_version,
                result.stage.value,
                now,
                line_map_json,
            ),
        )

    # --- writes (single writer connection, one transaction per file) ------
    def index_file(self, result: ParserResult, project: str) -> None:
        """Persist one parse in a single transaction.

        Writes the `files` row (content hash, parser identity, degradation
        stage, and the serialized line map), replaces that file's nodes and
        edges, and appends its warnings. All-or-nothing: a crash mid-ingest
        leaves the previous state, never a half-indexed file.

        Verifies `result.source_file` is repository-relative before writing
        anything (decision 0015 Q12); never normalizes an absolute path.
        Separator/`./`-prefix canonicalization (decision 0015 Q12, second
        half) is applied to the verified value before it is used as a
        storage key, so `./src/a.st` and `src/a.st` never become two rows
        (review finding F-02/F-14).
        """
        _check_repository_relative(result.source_file)
        normalized_source_file = normalize_file_path(result.source_file)
        conn = self._require_writer()
        with self._writer_lock:
            try:
                conn.execute("BEGIN IMMEDIATE")
                conn.execute(
                    "DELETE FROM nodes WHERE file = ?", (normalized_source_file,)
                )
                conn.execute(
                    "DELETE FROM ingest_warnings WHERE file = ?",
                    (normalized_source_file,),
                )
                self._execute_node_upserts(conn, result.nodes)
                self._execute_edge_upserts(conn, result.edges)
                self._execute_warning_inserts(conn, result.warnings)
                self._execute_file_row_upsert(
                    conn, result, project, normalized_source_file
                )
                conn.execute("COMMIT")
            except sqlite3.IntegrityError as exc:
                _safe_rollback(conn)
                raise GraphIntegrityError(str(exc)) from exc
            except sqlite3.Error as exc:
                _safe_rollback(conn)
                raise GraphOperationalError(str(exc)) from exc
            except Exception:
                _safe_rollback(conn)
                raise

    def upsert_nodes(self, nodes: list[GraphNode]) -> int:
        """Upsert nodes by id, returning the number of rows written.

        The whole batch runs inside one `BEGIN IMMEDIATE`/`COMMIT` with
        `_safe_rollback` on failure (review finding F-22): the writer
        connection is `isolation_level=None`, so an `executemany` with no
        surrounding transaction commits each row independently, and a
        mid-batch failure would otherwise leave a partial batch on disk.
        """
        if not nodes:
            return 0
        conn = self._require_writer()
        with self._writer_lock:
            try:
                conn.execute("BEGIN IMMEDIATE")
                self._execute_node_upserts(conn, nodes)
                conn.execute("COMMIT")
            except sqlite3.IntegrityError as exc:
                _safe_rollback(conn)
                raise GraphIntegrityError(str(exc)) from exc
            except sqlite3.Error as exc:
                _safe_rollback(conn)
                raise GraphOperationalError(str(exc)) from exc
            except Exception:
                _safe_rollback(conn)
                raise
        return len(nodes)

    def upsert_edges(self, edges: list[GraphEdge]) -> int:
        """Upsert edges by the (src, dst, kind) natural key.

        Re-ingest therefore updates confidence and evidence instead of
        accumulating duplicate edges.

        The whole batch runs inside one `BEGIN IMMEDIATE`/`COMMIT` with
        `_safe_rollback` on failure (review finding F-22), mirroring
        `upsert_nodes` and `write_scores`.
        """
        if not edges:
            return 0
        conn = self._require_writer()
        with self._writer_lock:
            try:
                conn.execute("BEGIN IMMEDIATE")
                self._execute_edge_upserts(conn, edges)
                conn.execute("COMMIT")
            except sqlite3.IntegrityError as exc:
                _safe_rollback(conn)
                raise GraphIntegrityError(str(exc)) from exc
            except sqlite3.Error as exc:
                _safe_rollback(conn)
                raise GraphOperationalError(str(exc)) from exc
            except Exception:
                _safe_rollback(conn)
                raise
        return len(edges)

    def delete_file_rows(self, path: str) -> None:
        """Remove one file's nodes (cascading to its edges), warnings and
        its `files` row.

        No direct `DELETE` against `edges`, `aliases`, `node_scores` or
        `node_vectors`: every one of those tables declares
        `ON DELETE CASCADE` against `nodes(id)` (decision 0015 Q5), so
        deleting the node rows is what removes the rest. `files` has no
        foreign key to `nodes` and so never cascades (review finding F-08):
        left standing, `changed_files` would keep reading the stale row and
        never report the deleted file as `NEW` again.

        All three statements run inside one `BEGIN IMMEDIATE`/`COMMIT` with
        `_safe_rollback` on failure (review finding F-22), mirroring
        `index_file` and `write_scores`: on the `isolation_level=None`
        writer connection each bare statement autocommits independently, so
        a failure mid-sequence previously left a file's nodes removed while
        its warnings or `files` row survived.
        """
        normalized_path = normalize_file_path(path)
        conn = self._require_writer()
        with self._writer_lock:
            try:
                conn.execute("BEGIN IMMEDIATE")
                conn.execute(
                    "DELETE FROM nodes WHERE file = ?", (normalized_path,)
                )
                conn.execute(
                    "DELETE FROM ingest_warnings WHERE file = ?", (normalized_path,)
                )
                conn.execute(
                    "DELETE FROM files WHERE path = ?", (normalized_path,)
                )
                conn.execute("COMMIT")
            except sqlite3.IntegrityError as exc:
                _safe_rollback(conn)
                raise GraphIntegrityError(str(exc)) from exc
            except sqlite3.Error as exc:
                _safe_rollback(conn)
                raise GraphOperationalError(str(exc)) from exc
            except Exception:
                _safe_rollback(conn)
                raise

    def write_scores(
        self, scores: dict[str, float], seed: str | None = None
    ) -> None:
        """Replace the PageRank scoring run (§6), recording its seed.

        Delete-then-insert runs inside one explicit transaction (mirroring
        `index_file`'s pattern, with the same `_safe_rollback` helper) so a
        crash mid-write cannot leave the table empty (decision 0015 Q14;
        review finding F-12).
        """
        conn = self._require_writer()
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        with self._writer_lock:
            try:
                conn.execute("BEGIN IMMEDIATE")
                conn.execute("DELETE FROM node_scores")
                conn.executemany(
                    "INSERT INTO node_scores (node_id, score, seed, computed_at) "
                    "VALUES (?, ?, ?, ?)",
                    [
                        (node_id, score, seed, now)
                        for node_id, score in scores.items()
                    ],
                )
                conn.execute("COMMIT")
            except sqlite3.IntegrityError as exc:
                _safe_rollback(conn)
                raise GraphIntegrityError(str(exc)) from exc
            except sqlite3.Error as exc:
                _safe_rollback(conn)
                raise GraphOperationalError(str(exc)) from exc
            except Exception:
                _safe_rollback(conn)
                raise

    def upsert_alias(
        self, alias: str, domain: Domain, node_id: str, source: str
    ) -> None:
        """Add or update a user-maintained alias (identity ladder rung 3).

        `alias_normalized` uses the frozen per-domain case-folding policy
        (`fold_identifier`) — the same function `derive_node_id` folds
        `qualified_name` through — so an alias in a case-folding domain (PLC,
        SQL, HMI) matches regardless of case, while an `app`-domain alias
        stays case-sensitive.
        """
        conn = self._require_writer()
        alias_normalized = fold_identifier(alias, domain)
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        with self._writer_lock:
            try:
                conn.execute(
                    "INSERT INTO aliases ("
                    "alias_normalized, domain, node_id, alias, source, "
                    "created_at"
                    ") VALUES (?, ?, ?, ?, ?, ?) "
                    "ON CONFLICT(alias_normalized, domain) DO UPDATE SET "
                    "node_id = excluded.node_id, "
                    "alias = excluded.alias, "
                    "source = excluded.source",
                    (alias_normalized, domain.value, node_id, alias, source, now),
                )
            except sqlite3.IntegrityError as exc:
                raise GraphIntegrityError(str(exc)) from exc
            except sqlite3.Error as exc:
                raise GraphOperationalError(str(exc)) from exc

    def append_warnings(self, warnings: list[ParserWarning]) -> int:
        """Append builder warnings to `ingest_warnings` (decision 0024 Q3/Q4).

        The durable sink for phase-2 warnings (`WARN_ALIAS_TARGET_MISSING`,
        `WARN_REFERENCE_AMBIGUOUS`): acceptance criteria 2 and 6 are proven by
        *querying* these rows, and a warning that exists only in a log file
        cannot be asserted. The row shape is `_execute_warning_inserts`'
        existing one, reused unchanged — there remains exactly one place that
        builds an `ingest_warnings` row.

        It appends and never deletes: `index_file` owns the per-file
        `DELETE FROM ingest_warnings WHERE file = ?`, so this method is
        **not idempotent** — the caller invokes it exactly once per ingest,
        strictly *after* `index_file` has run for every file its warnings
        name, or phase 1's delete silently erases them (`0024` Q3). An
        appended warning is wiped by its file's next `index_file`; that is
        regenerate-per-ingest behaviour, pinned by `0024` probe 3. Warnings
        naming paths `index_file` never runs for — walk-time and read-time
        skips — are reaped instead by `reap_walk_warnings` at the next
        ingest of the same directory (`P15R-A`, finding P15A-08); no other
        expiry mechanism exists or is authorized.

        Refuses an absolute `warning.file` before opening the transaction
        (`0024` Q4): `_execute_warning_inserts` only normalizes separators,
        so an absolute path would be stored verbatim as a key — the DEF-18
        defect class `0016` Q8 exists to close.

        Returns the number of rows written; `0` on an empty list without
        touching the writer connection, mirroring `upsert_edges`.
        """
        if not warnings:
            return 0
        for warning in warnings:
            _check_repository_relative(warning.file)
        conn = self._require_writer()
        with self._writer_lock:
            try:
                conn.execute("BEGIN IMMEDIATE")
                self._execute_warning_inserts(conn, warnings)
                conn.execute("COMMIT")
            except sqlite3.IntegrityError as exc:
                _safe_rollback(conn)
                raise GraphIntegrityError(str(exc)) from exc
            except sqlite3.Error as exc:
                _safe_rollback(conn)
                raise GraphOperationalError(str(exc)) from exc
            except Exception:
                _safe_rollback(conn)
                raise
        return len(warnings)

    def reap_walk_warnings(self, directory: str, code: str) -> int:
        """Delete one directory's walk-scoped warnings before a re-ingest.

        The reaper `P13-P` recorded as a wart and could not write — its
        forbidden list covered this module (`P15R-A`, finding P15A-08).
        Walk-time and read-time skips name paths `index_file` never runs
        for, so phase 1's per-file `DELETE` cannot reap them and every
        re-ingest of the same troubled tree would append the same rows
        again. Called once at ingest start by both persistence paths in
        `project_walk`, which restores regenerate-per-ingest semantics
        (`0024` Q3) for the one warning family phase 1 cannot reach.

        `directory` is the walked project directory, repository-relative
        with forward slashes and no trailing slash — the same form
        `append_warnings` requires of `warning.file`, checked the same way.
        `code` scopes the delete to the caller's own warning family; the
        constant lives beside its producer in `project_walk`, so it is
        taken as an argument rather than duplicated here. The prefix match
        is `substr`, not `LIKE`, because a directory name may contain
        `_` or `%` and those are wildcards to `LIKE`.

        Returns the number of rows deleted; `0` when there was nothing to
        reap, which is the common case.
        """
        _check_repository_relative(directory)
        prefix = directory + "/"
        conn = self._require_writer()
        with self._writer_lock:
            try:
                conn.execute("BEGIN IMMEDIATE")
                cursor = conn.execute(
                    "DELETE FROM ingest_warnings "
                    "WHERE code = ? "
                    "AND (file = ? OR substr(file, 1, ?) = ?)",
                    (code, directory, len(prefix), prefix),
                )
                reaped = cursor.rowcount
                conn.execute("COMMIT")
            except sqlite3.Error as exc:
                _safe_rollback(conn)
                raise GraphOperationalError(str(exc)) from exc
            except Exception:
                _safe_rollback(conn)
                raise
        return reaped

    def warnings_for_project(self, project: str) -> ProjectFindings:
        """Read back what one ingest left for `project` (`0075` decision 6).

        The counterpart `append_warnings` never had. Until `P9-G2` this
        module held one INSERT into `ingest_warnings`, two DELETEs and no
        SELECT at all, so every `WARN_*` an ingest wrote was read by nobody:
        `0024` Q3 named the sink and nothing named the tap.

        `project` is the name the **ingest** used — `files.project`, which
        `index_file` writes from the walked directory's own name and which
        `IngestSummary.project` reports. It is deliberately **not**
        `GraphNode.project`, and those two are routinely different strings:
        `'PlantLine'` against `'PlantLine_PLC'` on the bundled corpus. This
        method answers *"what did the ingest find"*, and the ingest's own
        name is the only one its caller is holding — so that is the key, and
        `stamped_projects` is how the caller learns the other one.

        Duplicate rows are returned, not collapsed. `append_warnings` is
        explicitly not idempotent (see its docstring): a caller that appends
        twice has two rows, and hiding that here would make the condition
        undetectable from outside the database.

        An unknown project is not an error: both fields come back empty. The
        refusal that tells a caller their project name is wrong is
        `apply.check_project_is_indexed`, added by `P9-G`; this is a report,
        not a gate.

        Two arms select the warnings (`P15R-A`, finding P15A-01). A warning
        naming an **indexed** file joins through `files` on the walked
        name, as it always did. A warning naming a path **no** `files` row
        matches — a walk-time or read-time skip, whose whole point is that
        `index_file` never ran — is returned when `project` appears as a
        directory segment of its path, which it always does: the walked
        directory's own name is `files.project`, and every skip names that
        directory or a path under it. The inner-`JOIN`-only shape this
        replaces made every `WARN_WALK_PATH_UNREADABLE` row structurally
        unreachable, and an unreadable *root* indistinguishable on the wire
        from a project never ingested. The segment match is `instr`, not
        `LIKE`, so `_` and `%` in a project name stay literal.
        """
        with self._reader_connection() as conn:
            try:
                warning_rows = conn.execute(
                    "SELECT w.file, w.code, w.message, w.stage, "
                    "w.span_start_line, w.span_start_col, "
                    "w.span_end_line, w.span_end_col "
                    "FROM ingest_warnings AS w "
                    "LEFT JOIN files AS f ON f.path = w.file "
                    "WHERE f.project = ? "
                    "OR (f.path IS NULL AND "
                    "instr('/' || w.file || '/', '/' || ? || '/') > 0) "
                    "ORDER BY w.id",
                    (project, project),
                ).fetchall()
                stamped_rows = conn.execute(
                    "SELECT DISTINCT n.project "
                    "FROM nodes AS n "
                    "JOIN files AS f ON f.path = n.file "
                    "WHERE f.project = ? "
                    "ORDER BY n.project",
                    (project,),
                ).fetchall()
            except sqlite3.Error as exc:
                raise GraphOperationalError(str(exc)) from exc

        warnings = tuple(
            ParserWarning(
                file=row[0],
                code=row[1],
                message=row[2],
                stage=DegradationStage(row[3]),
                span=(
                    Span(
                        start_line=row[4],
                        start_col=row[5],
                        end_line=row[6],
                        end_col=row[7],
                    )
                    if row[4] is not None
                    else None
                ),
            )
            for row in warning_rows
        )
        return ProjectFindings(
            warnings=warnings,
            stamped_projects=tuple(row[0] for row in stamped_rows),
        )

    # --- internal: subgraph traversal helpers ------------------------------
    def _existing_seed_ids(
        self, conn: sqlite3.Connection, seed_ids: tuple[str, ...]
    ) -> set[str]:
        """Which of `seed_ids` are real node ids (review finding F-13).

        Chunked at `_IN_LIST_BATCH_SIZE` placeholders per statement:
        `seed_ids` carries only `min_length=1` with no maximum, and SQLite's
        default bound-variable limit is a real ceiling a single unchunked
        `IN (...)` could hit.
        """
        existing: set[str] = set()
        id_list = list(seed_ids)
        for chunk in _batches(id_list):
            sql = f"SELECT id FROM nodes WHERE {_in_clause('id', len(chunk))}"
            try:
                rows = conn.execute(sql, chunk).fetchall()
            except sqlite3.Error as exc:
                raise GraphOperationalError(str(exc)) from exc
            existing.update(row[0] for row in rows)
        return existing

    def _expand_frontier(
        self,
        conn: sqlite3.Connection,
        frontier: set[str],
        request: SubgraphRequest,
    ) -> set[str]:
        """One BFS level: candidate node ids reachable from `frontier`.

        The anchor IN-list is asked in batches of `_IN_LIST_BATCH_SIZE`
        (`DEF-62`, `0158` decision 3), so a frontier wider than SQLite's
        bound-variable limit is a union of statements rather than a crash.
        """
        candidates: set[str] = set()
        anchors = sorted(frontier)
        for anchor_col, other_col in _direction_columns(request.direction):
            for batch in _batches(anchors):
                clauses = [_in_clause(anchor_col, len(batch))]
                params: list[Any] = list(batch)
                if request.edge_kinds:
                    clauses.append(_in_clause("kind", len(request.edge_kinds)))
                    params.extend(k.value for k in request.edge_kinds)
                clauses.append("confidence >= ?")
                params.append(request.min_confidence)
                sql = (
                    f"SELECT {other_col} FROM edges WHERE "
                    f"{' AND '.join(clauses)}"
                )
                try:
                    rows = conn.execute(sql, params).fetchall()
                except sqlite3.Error as exc:
                    raise GraphOperationalError(str(exc)) from exc
                candidates.update(row[0] for row in rows)
        return candidates

    def _fetch_nodes_by_id(
        self, conn: sqlite3.Connection, ids: set[str]
    ) -> list[tuple[Any, ...]]:
        if not ids:
            return []
        rows: list[tuple[Any, ...]] = []
        for batch in _batches(sorted(ids)):
            sql = (
                f"SELECT {_NODE_SELECT_COLUMNS} FROM nodes WHERE "
                f"{_in_clause('id', len(batch))}"
            )
            try:
                rows.extend(conn.execute(sql, batch).fetchall())
            except sqlite3.Error as exc:
                raise GraphOperationalError(str(exc)) from exc
        return rows

    def _fetch_edges_among(
        self,
        conn: sqlite3.Connection,
        ids: set[str],
        request: SubgraphRequest,
    ) -> list[tuple[Any, ...]]:
        """The edges with both ends in `ids`, asked pair of batch by pair.

        Each batch of `src` ids is run against each batch of `dst` ids
        (`DEF-62`, `0158` decision 3): an edge inside the set has its `src`
        in exactly one batch and its `dst` in exactly one batch, so it is
        returned exactly once and the result is the same multiset a single
        unbatched statement returned -- no order was ever promised.
        """
        if not ids:
            return []
        id_list = sorted(ids)
        rows: list[tuple[Any, ...]] = []
        for src_batch in _batches(id_list):
            for dst_batch in _batches(id_list):
                clauses = [
                    _in_clause("src", len(src_batch)),
                    _in_clause("dst", len(dst_batch)),
                ]
                params: list[Any] = list(src_batch) + list(dst_batch)
                if request.edge_kinds:
                    clauses.append(_in_clause("kind", len(request.edge_kinds)))
                    params.extend(k.value for k in request.edge_kinds)
                clauses.append("confidence >= ?")
                params.append(request.min_confidence)
                sql = (
                    f"SELECT {_EDGE_SELECT_COLUMNS} FROM edges WHERE "
                    f"{' AND '.join(clauses)}"
                )
                try:
                    rows.extend(conn.execute(sql, params).fetchall())
                except sqlite3.Error as exc:
                    raise GraphOperationalError(str(exc)) from exc
        return rows

    # --- reads (each on its own connection) -------------------------------
    def query(self, request: GraphQuery) -> GraphResult:
        """Filtered node lookup behind `POST /graph/query`."""
        clauses: list[str] = []
        params: list[Any] = []
        if request.domains:
            clauses.append(_in_clause("domain", len(request.domains)))
            params.extend(d.value for d in request.domains)
        if request.kinds:
            clauses.append(_in_clause("kind", len(request.kinds)))
            params.extend(k.value for k in request.kinds)
        if request.projects:
            clauses.append(_in_clause("project", len(request.projects)))
            params.extend(request.projects)
        if request.files:
            clauses.append(_in_clause("file", len(request.files)))
            params.extend(request.files)
        if request.name is not None:
            clauses.append("name = ?")
            params.append(request.name)
        if request.name_normalized is not None:
            clauses.append("name_normalized = ?")
            params.append(request.name_normalized)

        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = (
            f"SELECT {_NODE_SELECT_COLUMNS} FROM nodes {where} "
            "ORDER BY id LIMIT ?"
        )
        params.append(request.limit + 1)

        with self._reader_connection() as conn:
            try:
                rows = conn.execute(sql, params).fetchall()
            except sqlite3.Error as exc:
                raise GraphOperationalError(str(exc)) from exc

        truncated = len(rows) > request.limit
        if truncated:
            rows = rows[: request.limit]
        return GraphResult(
            nodes=[_node_from_row(row) for row in rows],
            edges=[],
            truncated=truncated,
        )

    def subgraph(self, request: SubgraphRequest) -> GraphResult:
        """Seeded traversal behind `POST /graph/subgraph`, capped.

        Iterative BFS with an explicit visited set (decision 0015 Q9), not a
        recursive CTE: `UNION ALL` does not deduplicate, so a depth-only
        guard re-expands every cycle. A node is added to the result (and
        never queried as a frontier member again) the first time it is
        reached, which is what makes a cycle terminate.

        Nonexistent seed ids are dropped before traversal starts, not
        refused, and never consume `max_nodes` capacity (review finding
        F-13): a caller detects a dropped seed by comparing the ids it sent
        against the returned node ids. `truncated` is unrelated to dropped
        seeds — it means only that `max_nodes` cut the traversal short.

        `truncated` is `True` if and only if `max_nodes` cut off nodes the
        traversal would otherwise have reached within the requested depth
        and filters; reaching `depth` in the ordinary course of a traversal
        does not set it.

        The seed set counts against `max_nodes` (`DEF-62`, `0158` decision
        1): a seed set wider than the cap keeps the first `max_nodes` seeds
        by id order and marks the result `truncated`, so seeding can no
        longer walk past the ceiling that exists to stop one request
        returning the whole graph. The traversal helpers ask their IN-lists
        in batches of `_IN_LIST_BATCH_SIZE`, so a wide set is a union of
        statements rather than a bound-variable crash.
        """
        truncated = False

        with self._reader_connection() as conn:
            visited = self._existing_seed_ids(conn, request.seed_ids)
            if not visited:
                return GraphResult(nodes=[], edges=[], truncated=False)
            if len(visited) > request.max_nodes:
                visited = set(sorted(visited)[:request.max_nodes])
                truncated = True
            frontier = set(visited)

            for _level in range(request.depth):
                if not frontier:
                    break
                candidates = self._expand_frontier(conn, frontier, request)
                new_candidates = candidates - visited
                if not new_candidates:
                    frontier = set()
                    continue
                remaining_capacity = request.max_nodes - len(visited)
                if remaining_capacity <= 0:
                    truncated = True
                    frontier = set()
                    continue
                if len(new_candidates) > remaining_capacity:
                    truncated = True
                    chosen = set(sorted(new_candidates)[:remaining_capacity])
                else:
                    chosen = new_candidates
                visited |= chosen
                frontier = chosen

            node_rows = self._fetch_nodes_by_id(conn, visited)
            edge_rows = self._fetch_edges_among(conn, visited, request)

        return GraphResult(
            nodes=[_node_from_row(row) for row in node_rows],
            edges=[_edge_from_row(row) for row in edge_rows],
            truncated=truncated,
        )

    def line_map_for(self, path: str) -> LineMap | None:
        """Return the persisted line map for a container file, if any.

        This is what W8's jump-to-line reads; it never re-parses the XML.
        `path` is canonicalized (decision 0015 Q12) before the lookup, so it
        matches the normalized key `index_file` wrote (review finding F-02).
        """
        normalized_path = normalize_file_path(path)
        with self._reader_connection() as conn:
            try:
                row = conn.execute(
                    "SELECT line_map_json FROM files WHERE path = ?",
                    (normalized_path,),
                ).fetchone()
            except sqlite3.Error as exc:
                raise GraphOperationalError(str(exc)) from exc
        if row is None or row[0] is None:
            return None
        return LineMap.model_validate_json(row[0])

    def file_index_state(self, path: str) -> FileIndexState | None:
        """Return the identity the index holds for one file, if any.

        This is a **read**. `path` is canonicalized (decision 0015 Q12)
        before the lookup, so it matches the normalized key `index_file`
        wrote, exactly as `line_map_for` does. `None` means the index
        holds no row for that path — nothing was stored, so nothing can be
        vouched for (decision 0140 D4).

        This is what the context read boundary asks before it slices a
        file, so a file edited after ingest is caught rather than sent to
        the model as the node's own source (`DEF-61`, decision 0140 D3).
        """
        normalized_path = normalize_file_path(path)
        with self._reader_connection() as conn:
            try:
                row = conn.execute(
                    "SELECT path, content_hash, parser_name, parser_version "
                    "FROM files WHERE path = ?",
                    (normalized_path,),
                ).fetchone()
            except sqlite3.Error as exc:
                raise GraphOperationalError(str(exc)) from exc
        if row is None:
            return None
        return FileIndexState(
            path=row[0],
            content_hash=row[1],
            parser_name=row[2],
            parser_version=row[3],
        )

    def changed_files(
        self, candidates: list[FileIndexState]
    ) -> list[FileChange]:
        """Which candidates are new, content-changed or parser-stale (§6).

        Per decision 0015 Q13: content is compared first, so a file whose
        content *and* parser identity both changed is reported
        `CONTENT_CHANGED`, not `PARSER_CHANGED` — content change always
        requires re-parsing regardless of parser version.

        The lookup key is canonicalized (decision 0015 Q12) before the
        query; the returned `FileChange.path` still echoes the caller's
        original `candidate.path` verbatim, unchanged (review finding F-02).
        """
        changes: list[FileChange] = []
        with self._reader_connection() as conn:
            for candidate in candidates:
                normalized_path = normalize_file_path(candidate.path)
                try:
                    row = conn.execute(
                        "SELECT content_hash, parser_name, parser_version "
                        "FROM files WHERE path = ?",
                        (normalized_path,),
                    ).fetchone()
                except sqlite3.Error as exc:
                    raise GraphOperationalError(str(exc)) from exc
                if row is None:
                    changes.append(
                        FileChange(path=candidate.path, reason=FileChangeReason.NEW)
                    )
                    continue
                if row[0] != candidate.content_hash:
                    changes.append(
                        FileChange(
                            path=candidate.path,
                            reason=FileChangeReason.CONTENT_CHANGED,
                        )
                    )
                    continue
                if (
                    row[1] != candidate.parser_name
                    or row[2] != candidate.parser_version
                ):
                    changes.append(
                        FileChange(
                            path=candidate.path,
                            reason=FileChangeReason.PARSER_CHANGED,
                        )
                    )
        return changes

    def lookup_by_alias(self, alias: str, domain: Domain) -> str | None:
        """Resolve an alias to a node id (identity ladder rung 3, 0.6)."""
        alias_normalized = fold_identifier(alias, domain)
        with self._reader_connection() as conn:
            try:
                row = conn.execute(
                    "SELECT node_id FROM aliases "
                    "WHERE alias_normalized = ? AND domain = ?",
                    (alias_normalized, domain.value),
                ).fetchone()
            except sqlite3.Error as exc:
                raise GraphOperationalError(str(exc)) from exc
        return row[0] if row is not None else None

    def aliases_for_file(self, path: str) -> list[AliasRow]:
        """Every alias row whose target node lives in `path` (decision 0024 Q1).

        The `0016` Q5 capture read: before phase 1's `DELETE FROM nodes WHERE
        file = ?` cascades a file's alias rows away, the builder captures them
        with this method so phase 2 can re-point each one against the new node
        set. `lookup_by_alias` cannot serve that — it is a point lookup that
        requires already knowing the alias text.

        `path` is canonicalized (decision 0015 Q12) before the lookup, exactly
        as `line_map_for` does, so it matches the normalized key `index_file`
        wrote (review finding F-02). A file with no aliases and a file never
        indexed both return `[]`: absence of aliases and absence of the file
        are the same answer to this question, and the Q5 capture step treats
        them identically.

        The SQL is pinned index-served by `0024` probe 1 (`idx_nodes_file`
        then `idx_aliases_node` — the read the latter's `INDEX_PURPOSE` entry
        was written for).
        """
        normalized_path = normalize_file_path(path)
        with self._reader_connection() as conn:
            try:
                rows = conn.execute(
                    "SELECT a.alias, a.domain, a.node_id, a.source "
                    "FROM aliases a JOIN nodes n ON a.node_id = n.id "
                    "WHERE n.file = ?",
                    (normalized_path,),
                ).fetchall()
            except sqlite3.Error as exc:
                raise GraphOperationalError(str(exc)) from exc
        return [
            AliasRow(
                alias=row[0], domain=Domain(row[1]), node_id=row[2], source=row[3]
            )
            for row in rows
        ]

    def top_scored_nodes(
        self, limit: int = DEFAULT_QUERY_LIMIT
    ) -> list[GraphNode]:
        """Highest-scoring nodes, for context assembly (§6 → §7).

        Raises:
            ValueError: if `limit` is outside `1..MAX_QUERY_LIMIT`. Unlike
                `GraphQuery.limit`/`SubgraphRequest`'s fields, `limit` here is
                a bare parameter, not a pydantic-validated frozen-model
                field, so decision 0015 Q10's no-reclamp rule does not bar
                validating it — and a negative value means *unlimited* to
                SQLite's `LIMIT`, which would otherwise be an unbounded read
                (review finding F-04).
        """
        if not 1 <= limit <= MAX_QUERY_LIMIT:
            raise ValueError(
                f"limit must be between 1 and {MAX_QUERY_LIMIT}, got {limit}"
            )
        columns = ", ".join(f"nodes.{col}" for col in _NODE_SELECT_COLUMNS.split(", "))
        sql = (
            f"SELECT {columns} FROM node_scores "
            "JOIN nodes ON nodes.id = node_scores.node_id "
            "ORDER BY node_scores.score DESC LIMIT ?"
        )
        with self._reader_connection() as conn:
            try:
                rows = conn.execute(sql, (limit,)).fetchall()
            except sqlite3.Error as exc:
                raise GraphOperationalError(str(exc)) from exc
        return [_node_from_row(row) for row in rows]

    # --- vector index (D5, lazily dimension-bound) ------------------------
    def ensure_vector_table(self, dimension: int) -> None:
        """Create the `vec0` table at `dimension` if it does not exist.

        `vec0` fixes its dimension at creation and no embedding model is
        chosen before M3, so the table cannot be part of the static schema. A
        dimension change is a rebuild of the vector index, never an in-place
        migration; the active dimension is stamped in `schema_meta`.

        Performs the full runtime capability check itself (decision 0015
        Q11): `enable_load_extension`, `sqlite_vec.load`, then the `CREATE
        VIRTUAL TABLE`. `sqlite_vec` is imported *inside* this method, not at
        module scope — a platform where the import itself fails (e.g. a
        missing compiled wheel) must not break every other `GraphStore`
        method, only this one.

        Raises:
            ValueError: if `dimension` is not an `int` (excluding `bool`,
                which is an `int` subclass but not a meaningful dimension —
                review finding F-06), or if it is outside
                `schema.vector_table_ddl`'s usable range. Neither check is
                wrapped: both originate from this store's own validation or
                the frozen `schema.py` contract, not from a sqlite-level
                condition this store is translating.
            VectorExtensionUnavailableError: if the capability probe fails at
                any step, including the `schema_meta` stamp — the stamp now
                runs inside the same `try` as the capability probe (review
                finding F-05), so a stamp failure can never leave the table
                created but unstamped.
        """
        if not isinstance(dimension, int) or isinstance(dimension, bool):
            raise ValueError(
                f"dimension must be an int, got {type(dimension).__name__}"
            )
        ddl = schema.vector_table_ddl(dimension)
        conn = self._require_writer()
        with self._writer_lock:
            try:
                load_sqlite_vec(conn)
                conn.execute(ddl)
                now = datetime.datetime.now(datetime.timezone.utc).isoformat()
                conn.execute(
                    schema.UPSERT_SCHEMA_META_SQL,
                    (
                        schema.SCHEMA_COMPONENT_VECTOR,
                        schema.VECTOR_SCHEMA_VERSION,
                        dimension,
                        now,
                        now,
                    ),
                )
            except Exception as exc:
                raise VectorExtensionUnavailableError(str(exc)) from exc

    def vector_dimension(self) -> int | None:
        """The stamped embedding dimension, or None if never created."""
        with self._reader_connection() as conn:
            try:
                row = conn.execute(
                    schema.SELECT_SCHEMA_META_SQL,
                    (schema.SCHEMA_COMPONENT_VECTOR,),
                ).fetchone()
            except sqlite3.Error as exc:
                raise GraphOperationalError(str(exc)) from exc
        if row is None:
            return None
        return row[2]

    def upsert_node_vectors(
        self,
        vectors: Sequence[tuple[str, Sequence[float]]],
    ) -> int:
        """Store or update embeddings for graph nodes in ``vec_nodes``.

        Automatically initializes ``vec_nodes`` on the first non-empty write
        using the length of the first vector as the table dimension.
        """
        if not vectors:
            return 0
        dim = len(vectors[0][1])
        if dim < 1:
            raise ValueError("embedding vectors must have at least 1 dimension")
        existing_dim = self.vector_dimension()
        if existing_dim is None:
            self.ensure_vector_table(dim)
        elif existing_dim != dim:
            raise ValueError(
                f"embedding dimension mismatch: index expects {existing_dim}, got {dim}"
            )

        conn = self._require_writer()
        written = 0
        with self._writer_lock:
            load_sqlite_vec(conn)
            for node_id, vec in vectors:
                if len(vec) != dim:
                    raise ValueError(
                        f"vector for {node_id!r} has dimension {len(vec)}, expected {dim}"
                    )
                exists = conn.execute(
                    "SELECT 1 FROM nodes WHERE id = ?",
                    (node_id,),
                ).fetchone()
                if exists is None:
                    continue
                packed = struct.pack(f"{dim}f", *(float(x) for x in vec))
                mapped = conn.execute(
                    "SELECT vec_rowid FROM node_vectors WHERE node_id = ?",
                    (node_id,),
                ).fetchone()
                if mapped is not None:
                    vec_rowid = int(mapped[0])
                    conn.execute(
                        f"DELETE FROM {schema.VECTOR_TABLE_NAME} WHERE rowid = ?",
                        (vec_rowid,),
                    )
                else:
                    max_row = conn.execute(
                        "SELECT COALESCE(MAX(vec_rowid), 0) FROM node_vectors"
                    ).fetchone()
                    vec_rowid = int(max_row[0]) + 1
                    conn.execute(
                        "INSERT INTO node_vectors (node_id, vec_rowid) VALUES (?, ?)",
                        (node_id, vec_rowid),
                    )
                conn.execute(
                    f"INSERT INTO {schema.VECTOR_TABLE_NAME} (rowid, {schema.VECTOR_EMBEDDING_COLUMN}) VALUES (?, ?)",
                    (vec_rowid, packed),
                )
                written += 1
            conn.commit()
        return written

    def query_similar_nodes(
        self,
        query_embedding: Sequence[float],
        *,
        limit: int = 20,
    ) -> list[tuple[str, float]]:
        """Run exact-k KNN search in ``vec_nodes`` returning ``(node_id, distance)``."""
        dim = self.vector_dimension()
        if dim is None or not query_embedding or limit < 1:
            return []
        if len(query_embedding) != dim:
            raise ValueError(
                f"query embedding dimension {len(query_embedding)} does not match index {dim}"
            )
        packed = struct.pack(f"{dim}f", *(float(x) for x in query_embedding))
        with self._reader_connection() as conn:
            try:
                load_sqlite_vec(conn)
                rows = conn.execute(
                    "WITH knn AS ("
                    f" SELECT rowid AS vec_rowid, distance FROM {schema.VECTOR_TABLE_NAME}"
                    " WHERE embedding MATCH ? AND k = ?"
                    ") SELECT node_vectors.node_id, knn.distance FROM knn "
                    "JOIN node_vectors USING (vec_rowid) "
                    "ORDER BY knn.distance ASC",
                    (packed, int(limit)),
                ).fetchall()
            except Exception as exc:
                raise VectorExtensionUnavailableError(str(exc)) from exc
        return [(str(r[0]), float(r[1])) for r in rows]
