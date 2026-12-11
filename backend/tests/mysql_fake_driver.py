"""The recording fake MySQL driver for P17-E3's pins (record 0186).

Imported as `backend.tests.mysql_fake_driver`; no `test_` prefix, so pytest
never collects it. It never imports `pymysql`.

`RecordingDriver(rows_by_query_id, *, raise_on=None)` implements the `Driver`
protocol. Every `(sql, params)` any of its connections executes is recorded,
in order, on `driver.calls`. `fetchall` answers from the rows keyed by the
EXACT query text (`QUERIES[id]`), so a text a drill edits, or a text with a
value formatted into it, finds no rows. It keeps no password: `connect`
records a SHA-256 of the one it was handed (the operator's answer S1-Q3), so
an attribute census over the driver finds no secret. `raise_on` names a stage
-- `connect`, `preamble` or `query:<id>` -- at which it raises `RuntimeError`
whose message carries the sentinel password ON PURPOSE (E14 drill 7).
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from backend.app.mysql.driver import ConnectionParams
from backend.app.mysql.executor import QUERIES, READ_ONLY_PREAMBLE

SENTINEL_PASSWORD = "p17e3-sentinel-password-must-not-leak"


def password_digest(password: str) -> str:
    """SHA-256 hex of a password: how the fake proves arrival without keeping it."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class ConnectRecord:
    """What one `connect` call was handed, with the password as a digest only."""

    name: str
    credential_name: str
    host: str
    port: int
    user: str
    database: str
    connect_timeout: int
    password_sha256: str


class FakeConnection:
    def __init__(self, driver: RecordingDriver) -> None:
        self._driver = driver
        self._pending: list[tuple[object, ...]] = []
        self.closed = False

    def execute(self, sql: str, params: tuple[object, ...]) -> None:
        self._driver.calls.append((sql, params))
        stage = self._driver.stage_of(sql)
        if stage == self._driver.raise_on:
            raise RuntimeError(
                f"fake driver refused at {stage}: password={SENTINEL_PASSWORD}"
            )
        self._pending = list(self._driver.rows_for(sql))

    def fetchall(self) -> list[tuple[object, ...]]:
        rows, self._pending = self._pending, []
        return rows

    def close(self) -> None:
        self.closed = True


class RecordingDriver:
    def __init__(
        self,
        rows_by_query_id: Mapping[str, Sequence[tuple[object, ...]]],
        *,
        raise_on: str | None = None,
    ) -> None:
        self._rows_by_text = {
            QUERIES[query_id]: tuple(rows) for query_id, rows in rows_by_query_id.items()
        }
        self.raise_on = raise_on
        self.calls: list[tuple[str, tuple[object, ...]]] = []
        self.connects: list[ConnectRecord] = []
        self.connections: list[FakeConnection] = []

    def connect(self, params: ConnectionParams) -> FakeConnection:
        self.connects.append(
            ConnectRecord(
                name=params.name,
                credential_name=params.credential_name,
                host=params.host,
                port=params.port,
                user=params.user,
                database=params.database,
                connect_timeout=params.connect_timeout,
                password_sha256=password_digest(params.password),
            )
        )
        if self.raise_on == "connect":
            raise RuntimeError(f"fake driver refused at connect: password={params.password}")
        connection = FakeConnection(self)
        self.connections.append(connection)
        return connection

    def stage_of(self, sql: str) -> str:
        if sql == READ_ONLY_PREAMBLE:
            return "preamble"
        for query_id, text in QUERIES.items():
            if sql == text:
                return f"query:{query_id}"
        return "query:?"

    def rows_for(self, sql: str) -> tuple[tuple[object, ...], ...]:
        return self._rows_by_text.get(sql, ())
