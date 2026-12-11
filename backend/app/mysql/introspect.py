"""The MySQL introspection producer, and the one function that loads the secret (P17-E3, record 0186).

SAFETY-CRITICAL -- the credential path. `connect_named` is the only function in
the package that calls `load_api_key`: it loads the password by credential
NAME, hands it to the driver inside `ConnectionParams`, and unbinds both in a
`finally` before it returns. ANY failure to load (a missing name, an unreadable
store, anything else the store raises) becomes a `MysqlIntrospectionError` at
stage `credential` naming the credential NAME and never a value, raised outside
the `except` so nothing the store said rides along (the operator's answers
S1-Q2 and S1-Q10).

`introspect` runs the six `QUERIES` in a fixed order on an executor that is
already open and builds one `ParserResult` on the SQL reader's shape: a file
node keyed `mysql://<name>/<database>` (Q2), `db_table`, `db_column` and
`db_routine` nodes, `declares` edges at `CONFIDENCE_EXACT`, every span
(1, 0, 1, 0), ids through `derive_node_id` with the connection's name as the
project; an id already read is dropped, first kept, as the reader does. An
empty `version` answer is an error at its own stage, as a missing schema is;
a `bytes` row value is decoded UTF-8 with replacement. It never sees the
password. `write_introspection` copies `runtime.py`'s
open / apply_schema / close sequence around ONE call of the store's existing
`index_file` and adds nothing to the store.
"""

from __future__ import annotations

import json
from typing import Any

from backend.app.config_store import MysqlConnection
from backend.app.graph.models import (
    CONFIDENCE_EXACT,
    Domain,
    EdgeKind,
    EvidenceRef,
    GraphEdge,
    GraphNode,
    NodeKind,
    Span,
    derive_node_id,
)
from backend.app.graph.store import GraphStore
from backend.app.llm.credentials import load_api_key
from backend.app.mysql.driver import ConnectionParams, Driver
from backend.app.mysql.executor import MysqlIntrospectionError, ReadOnlyExecutor
from backend.app.parsers.base import (
    DegradationStage,
    ParserResult,
    ParserWarning,
    content_hash_bytes,
)

PARSER_NAME = "mysql_introspection"
PARSER_VERSION = "1.0.0"
WARN_ORPHAN_COLUMN = "WARN_MYSQL_ORPHAN_COLUMN"
_SPAN = Span(start_line=1, start_col=0, end_line=1, end_col=0)
_SOURCE = "introspection"


def _credential_error(connection: MysqlConnection) -> MysqlIntrospectionError:
    return MysqlIntrospectionError(
        name=connection.name,
        host=connection.host,
        port=connection.port,
        database=connection.database,
        user=connection.user,
        credential_name=connection.credential_name,
        stage="credential",
    )


def connect_named(driver: Driver, connection: MysqlConnection) -> ReadOnlyExecutor:
    """Load the named credential, open a read-only session with it, and drop it."""
    try:
        password: str | None = load_api_key(connection.credential_name)
    except Exception:
        password = None
    if password is None:
        raise _credential_error(connection)
    params = ConnectionParams(
        name=connection.name,
        credential_name=connection.credential_name,
        host=connection.host,
        port=connection.port,
        user=connection.user,
        password=password,
        database=connection.database,
    )
    executor = ReadOnlyExecutor(driver)
    try:
        executor.open(params)
    finally:
        del password, params
    return executor


def file_key(connection: MysqlConnection) -> str:
    """The synthetic file every introspected node carries (Q2)."""
    return f"mysql://{connection.name}/{connection.database}"


def _stage_error(connection: MysqlConnection, stage: str) -> MysqlIntrospectionError:
    return MysqlIntrospectionError(
        name=connection.name,
        host=connection.host,
        port=connection.port,
        database=connection.database,
        user=connection.user,
        credential_name=connection.credential_name,
        stage=stage,
    )


def _value(value: object) -> str | int | None:
    """One row value as JSON can hold it: text decoded, integers kept."""
    if value is None or isinstance(value, (str, int)):
        return value
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).decode("utf-8", errors="replace")
    return str(value)


def _text(value: object) -> str:
    return "" if value is None else str(_value(value))


class _Build:
    """The nodes and edges of one introspection, first id kept (the reader's rule)."""

    def __init__(self, connection: MysqlConnection) -> None:
        self.project = connection.name
        self.file = file_key(connection)
        self.nodes: list[GraphNode] = []
        self.edges: list[GraphEdge] = []
        self._seen: set[str] = set()

    def add(
        self, kind: NodeKind, name: str, qualified_name: str, attrs: dict[str, Any]
    ) -> GraphNode | None:
        """The new node, or `None` when its id was already read here."""
        node_id = derive_node_id(
            kind=kind,
            domain=Domain.SQL,
            project=self.project,
            file=self.file,
            qualified_name=qualified_name,
        )
        if node_id in self._seen:
            return None
        self._seen.add(node_id)
        node = GraphNode(
            id=node_id,
            kind=kind,
            name=name,
            domain=Domain.SQL,
            project=self.project,
            file=self.file,
            span=_SPAN,
            attrs=attrs,
        )
        self.nodes.append(node)
        return node

    def declares(self, parent_id: str, child: GraphNode) -> None:
        self.edges.append(
            GraphEdge(
                src=parent_id,
                dst=child.id,
                kind=EdgeKind.DECLARES,
                confidence=CONFIDENCE_EXACT,
                evidence=[EvidenceRef(file=child.file, span=child.span)],
            )
        )


def introspect(executor: ReadOnlyExecutor, connection: MysqlConnection) -> ParserResult:
    """Run the six queries on an open executor and build the result on the reader's shape."""
    database = connection.database
    schema = (database,)
    rows: dict[str, list[tuple[object, ...]]] = {}
    rows["schema_exists"] = executor.run("schema_exists", schema)
    if not rows["schema_exists"]:
        raise _stage_error(connection, "query:schema_exists")
    rows["version"] = executor.run("version")
    if not rows["version"] or not rows["version"][0]:
        raise _stage_error(connection, "query:version")
    rows["tables"] = executor.run("tables", schema)
    rows["views"] = executor.run("views", schema)
    rows["columns"] = executor.run("columns", schema)
    rows["routines"] = executor.run("routines", schema)

    views = {_text(row[0]) for row in rows["views"]}
    tables = [_text(row[0]) for row in rows["tables"]]
    column_counts: dict[str, int] = {}
    for row in rows["columns"]:
        column_counts[_text(row[0])] = column_counts.get(_text(row[0]), 0) + 1

    build = _Build(connection)
    file_node = build.add(
        NodeKind.FILE,
        database,
        build.file,
        {
            "object": "database",
            "source": _SOURCE,
            "server_version": _text(rows["version"][0][0]),
            "table_count": sum(1 for name in tables if name not in views),
            "view_count": sum(1 for name in tables if name in views),
            "routine_count": len(rows["routines"]),
        },
    )
    assert file_node is not None, "the first node read cannot repeat an id"
    table_nodes: dict[str, GraphNode | None] = {}
    for name in tables:
        table = build.add(
            NodeKind.DB_TABLE,
            name,
            f"{database}.{name}",
            {
                "object": "view" if name in views else "table",
                "schema": database,
                "column_count": column_counts.get(name, 0),
                "source": _SOURCE,
            },
        )
        table_nodes.setdefault(name, table)
        if table is not None:
            build.declares(file_node.id, table)

    warnings: list[ParserWarning] = []
    for row in rows["columns"]:
        table_name, column_name = _text(row[0]), _text(row[1])
        if table_name not in table_nodes:
            warnings.append(
                ParserWarning(
                    code=WARN_ORPHAN_COLUMN,
                    message=(
                        f"column {column_name!r} names table {table_name!r}, which the "
                        "tables query did not return; the column is dropped"
                    ),
                    file=build.file,
                    span=_SPAN,
                    stage=DegradationStage.STRUCTURED,
                )
            )
            continue
        owner = table_nodes[table_name]
        if owner is None:
            continue
        column = build.add(
            NodeKind.DB_COLUMN,
            column_name,
            f"{database}.{table_name}.{column_name}",
            {
                "table": f"{database}.{table_name}",
                "data_type": _text(row[3]),
                "nullable": _text(row[4]).upper() == "YES",
                "position": int(_text(row[2])),
                "source": _SOURCE,
            },
        )
        if column is not None:
            build.declares(owner.id, column)

    for row in rows["routines"]:
        name = _text(row[0])
        routine = build.add(
            NodeKind.DB_ROUTINE,
            name,
            f"{database}.{name}",
            {"routine_type": _text(row[1]).lower(), "schema": database, "source": _SOURCE},
        )
        if routine is not None:
            build.declares(file_node.id, routine)

    canonical = json.dumps(
        {query_id: [[_value(v) for v in row] for row in found] for query_id, found in rows.items()},
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return ParserResult(
        source_file=build.file,
        nodes=build.nodes,
        edges=build.edges,
        warnings=warnings,
        line_map=None,
        stage=DegradationStage.STRUCTURED,
        content_hash=content_hash_bytes(canonical),
        parser_name=PARSER_NAME,
        parser_version=PARSER_VERSION,
    )


def write_introspection(result: ParserResult, project: str) -> int:
    """Write one result through the store's existing `index_file`; the node count."""
    store = GraphStore()
    store.open()
    try:
        store.apply_schema()
        store.index_file(result, project)
    finally:
        store.close()
    return len(result.nodes)
