"""The read-only MySQL executor (P17-E3, record 0186) -- SAFETY-CRITICAL.

It runs one fixed preamble and six fixed SELECTs and nothing else: `QUERIES` maps six ids to
texts, five on `information_schema` with the schema passed as `%s` beside
the text, and `SELECT VERSION()` with no parameter. `run` takes a query id
and a parameter tuple and never SQL text; an id outside `QUERIES` raises
before the driver is touched. The first statement on every connection is
`SET SESSION TRANSACTION READ ONLY`; if it fails the connection is closed
and every later query is refused (the operator's answer S1-Q8). An import-time
census refuses any text that does not begin `SELECT `, does not name
`information_schema.` (the `version` text excepted by name), holds a `;`, or
holds a `%` that is not `%s`, and refuses a seventh id. The census is a floor,
not a proof of read-only: it would pass a SELECT that writes a file on the
server or takes a lock. What holds the six texts is the word-for-word pin in
`test_mysql_executor.py` (the operator's answer, record 0186). A seventh
query, a changed preamble or any text beyond these six is a record's edit,
never a decision in flight.

`MysqlIntrospectionError` composes its message from the connection's six
non-secret fields and the stage alone (S1-Q7). It is raised outside the
`except` block that caught the driver's failure, so it carries neither a
`__cause__` nor a `__context__`: nothing the driver said -- which can hold a
password -- rides along (S1-Q2). Nothing here logs. The executor object keeps
only the six non-secret fields; `open`'s own frame holds `params`, password
included, for the call, and on a `connect` or `preamble` error that frame rides
on the error's traceback until the error is dropped (record 0186, finding (a)).
"""

from __future__ import annotations

import contextlib
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from backend.app.mysql.driver import Connection, ConnectionParams, Driver

QUERIES: Mapping[str, str] = MappingProxyType(
    {
        "tables": (
            "SELECT TABLE_NAME, TABLE_TYPE FROM information_schema.TABLES "
            "WHERE TABLE_SCHEMA = %s ORDER BY TABLE_NAME"
        ),
        "columns": (
            "SELECT TABLE_NAME, COLUMN_NAME, ORDINAL_POSITION, COLUMN_TYPE, IS_NULLABLE "
            "FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = %s "
            "ORDER BY TABLE_NAME, ORDINAL_POSITION"
        ),
        "routines": (
            "SELECT ROUTINE_NAME, ROUTINE_TYPE FROM information_schema.ROUTINES "
            "WHERE ROUTINE_SCHEMA = %s ORDER BY ROUTINE_NAME"
        ),
        "views": (
            "SELECT TABLE_NAME FROM information_schema.VIEWS WHERE TABLE_SCHEMA = %s "
            "ORDER BY TABLE_NAME"
        ),
        "schema_exists": (
            "SELECT SCHEMA_NAME FROM information_schema.SCHEMATA WHERE SCHEMA_NAME = %s"
        ),
        "version": "SELECT VERSION()",
    }
)

READ_ONLY_PREAMBLE = "SET SESSION TRANSACTION READ ONLY"

_QUERY_COUNT = 6
_NOT_ON_INFORMATION_SCHEMA = frozenset({"version"})


def _check_queries(queries: Mapping[str, str]) -> None:
    """Refuse any query set that is not six single SELECTs on `information_schema`."""
    if len(queries) != _QUERY_COUNT:
        raise ValueError(f"QUERIES must hold exactly six texts; it holds {len(queries)}")
    for query_id, text in queries.items():
        if not text.startswith("SELECT "):
            raise ValueError(f"QUERIES[{query_id!r}] does not begin with SELECT")
        if query_id not in _NOT_ON_INFORMATION_SCHEMA and "information_schema." not in text:
            raise ValueError(f"QUERIES[{query_id!r}] does not read information_schema")
        if ";" in text:
            raise ValueError(f"QUERIES[{query_id!r}] holds a semicolon")
        if "%" in text.replace("%s", ""):
            raise ValueError(f"QUERIES[{query_id!r}] holds a % that is not %s")


_check_queries(QUERIES)


class MysqlIntrospectionError(Exception):
    """A connection, preamble, query or credential failure, named by its six fields and stage."""

    def __init__(
        self,
        *,
        name: str,
        host: str,
        port: int,
        database: str,
        user: str,
        credential_name: str,
        stage: str,
    ) -> None:
        self.name = name
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.credential_name = credential_name
        self.stage = stage
        super().__init__(
            f"{stage} failed for MySQL connection {name!r} "
            f"({user}@{host}:{port}/{database}, credential {credential_name!r})"
        )


@dataclass(frozen=True)
class _Where:
    """The six non-secret fields an error names: never the password."""

    name: str
    host: str
    port: int
    database: str
    user: str
    credential_name: str

    @classmethod
    def of(cls, params: ConnectionParams) -> _Where:
        return cls(
            name=params.name,
            host=params.host,
            port=params.port,
            database=params.database,
            user=params.user,
            credential_name=params.credential_name,
        )

    def error(self, stage: str) -> MysqlIntrospectionError:
        return MysqlIntrospectionError(
            name=self.name,
            host=self.host,
            port=self.port,
            database=self.database,
            user=self.user,
            credential_name=self.credential_name,
            stage=stage,
        )


_NOWHERE = _Where(name="?", host="?", port=0, database="?", user="?", credential_name="?")


def _close_quietly(connection: Connection) -> None:
    with contextlib.suppress(Exception):
        connection.close()


class ReadOnlyExecutor:
    """Opens one read-only session and runs the six `QUERIES` by id; nothing else."""

    def __init__(self, driver: Driver) -> None:
        self._driver = driver
        self._connection: Connection | None = None
        self._where = _NOWHERE

    def open(self, params: ConnectionParams) -> None:
        """Connect, then run the READ ONLY preamble before anything else."""
        self.close()
        self._where = _Where.of(params)
        try:
            connection: Connection | None = self._driver.connect(params)
        except Exception:
            connection = None
        if connection is None:
            raise self._where.error("connect")
        try:
            connection.execute(READ_ONLY_PREAMBLE, ())
            accepted = True
        except Exception:
            accepted = False
        if not accepted:
            _close_quietly(connection)
            raise self._where.error("preamble")
        self._connection = connection

    def run(self, query_id: str, params: tuple[str, ...] = ()) -> list[tuple[object, ...]]:
        """Run `QUERIES[query_id]` with `params` beside it and return its rows."""
        text = QUERIES.get(query_id)
        if text is None:
            raise self._where.error("query")
        connection = self._connection
        if connection is None:
            raise self._where.error(f"query:{query_id}")
        try:
            connection.execute(text, params)
            rows: list[tuple[object, ...]] | None = connection.fetchall()
        except Exception:
            rows = None
        if rows is None:
            raise self._where.error(f"query:{query_id}")
        return rows

    def close(self) -> None:
        """Close the connection if one is open; a driver error while closing is dropped."""
        connection, self._connection = self._connection, None
        if connection is not None:
            _close_quietly(connection)
