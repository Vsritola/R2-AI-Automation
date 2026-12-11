"""The MySQL driver seam (P17-E3, record 0186).

The only module in `backend.app.mysql` that imports `pymysql` (E4).

`ConnectionParams` carries a connection's six non-secret fields -- `name`,
`credential_name`, `host`, `port`, `user`, `database` -- the connect timeout,
and the password, which is kept out of the repr (the operator's answer S1-Q4) so a log line,
a traceback or a debugger that prints the object prints no secret. The two
labels are there so every `MysqlIntrospectionError` can name the connection
and the credential NAME (S1-Q7); the driver hands PyMySQL neither.

`PyMysqlDriver.connect` calls `pymysql.connect` with exactly eight arguments
(`host`, `port`, `user`, `password`, `database`, `connect_timeout`,
`autocommit=False`, `ssl`) and nothing else. `ssl` is a fresh
`ssl.create_default_context()` -- the operator's answer at P17-E3 session 2's
gate (S1-Q11 carried): "Verified TLS, Windows trust (Recommended)". It checks
the server's certificate against the certificates the operating system trusts
(on Windows, the Windows certificate store) and checks the host name --
Python's documented behaviour for that call; the tests pin the context's
settings, not a real handshake, which the live smoke owes (record 0186) -- and
handed a context PyMySQL requires TLS: a peer that offers none is refused
before the login is sent (connections.py 293-299, 935-939). Without it PyMySQL
falls back to a plain link and accepts any certificate, and a man in the
middle could take the password three ways (record 0186). PyMySQL 1.2.3 keeps the
password on its connection object to re-authenticate on reconnect
(connections.py 312-314); nothing here reconnects, so that copy is blanked
the moment `connect` returns (S1-Q1). Nothing here logs.
"""

from __future__ import annotations

import ssl
from dataclasses import dataclass, field
from typing import Any, Protocol

import pymysql


@dataclass(frozen=True, kw_only=True)
class ConnectionParams:
    """Everything one connection needs; the password never appears in the repr."""

    name: str
    credential_name: str
    host: str
    port: int
    user: str
    password: str = field(repr=False)
    database: str
    connect_timeout: int = 10


class Connection(Protocol):
    """One open connection: execute a text with a parameter tuple, fetch, close."""

    def execute(self, sql: str, params: tuple[object, ...]) -> None: ...

    def fetchall(self) -> list[tuple[object, ...]]: ...

    def close(self) -> None: ...


class Driver(Protocol):
    """Opens a `Connection`; the executor holds one and the tests inject a fake."""

    def connect(self, params: ConnectionParams) -> Connection: ...


class _PyMysqlConnection:
    """A PyMySQL connection and one cursor behind the `Connection` protocol."""

    def __init__(self, connection: Any) -> None:
        self._connection = connection
        self._cursor = connection.cursor()

    def execute(self, sql: str, params: tuple[object, ...]) -> None:
        self._cursor.execute(sql, params)

    def fetchall(self) -> list[tuple[object, ...]]:
        return [tuple(row) for row in self._cursor.fetchall()]

    def close(self) -> None:
        try:
            self._cursor.close()
        finally:
            self._connection.close()


class PyMysqlDriver:
    """The production `Driver`: PyMySQL over verified TLS, autocommit off."""

    def connect(self, params: ConnectionParams) -> Connection:
        connection = pymysql.connect(
            host=params.host,
            port=params.port,
            user=params.user,
            password=params.password,
            database=params.database,
            connect_timeout=params.connect_timeout,
            autocommit=False,
            ssl=ssl.create_default_context(),
        )
        connection.password = b""
        return _PyMysqlConnection(connection)
