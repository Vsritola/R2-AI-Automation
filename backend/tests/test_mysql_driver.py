"""P17-E3 (record 0186): the driver seam.

`PyMysqlDriver` hands `pymysql.connect` exactly eight arguments and nothing
else (E4, and the eighth, `ssl`, by the operator's answer at session 2's gate:
"Verified TLS, Windows trust (Recommended)"); the context it hands over checks
the server's certificate and host name, and with it PyMySQL requires TLS and
refuses a peer that offers none before a byte of the login is sent. It blanks
PyMySQL's own copy of the password the moment `connect` returns (S1-Q1);
`ConnectionParams` keeps the password out of its repr (S1-Q4); and
`driver.py` is the only module in the package that imports `pymysql` (E4).
No test here reaches a MySQL server: `pymysql.connect` is replaced, the real
PyMySQL connection objects are built with `defer_connect=True`, and one test
plays a server on a loopback socket that offers no TLS.
"""

from __future__ import annotations

import ast
import socket
import ssl
import struct
import threading
from pathlib import Path
from typing import Any

import pymysql
import pytest
from pymysql.constants import CLIENT

from backend.app.mysql import driver as driver_module
from backend.app.mysql.driver import ConnectionParams, PyMysqlDriver

SENTINEL = "p17e3-driver-sentinel-must-not-leak"
PACKAGE_DIR = Path(driver_module.__file__).resolve().parent


def make_params(password: str = SENTINEL) -> ConnectionParams:
    return ConnectionParams(
        name="PLANT",
        credential_name="plant-mysql",
        host="db.plant.local",
        port=3306,
        user="reader",
        password=password,
        database="mes",
    )


class StandInCursor:
    def __init__(self) -> None:
        self.executed: list[tuple[str, object]] = []
        self.closed = False

    def execute(self, sql: str, args: object) -> int:
        self.executed.append((sql, args))
        return 0

    def fetchall(self) -> tuple[tuple[object, ...], ...]:
        return (("orders", "BASE TABLE"), ("v_orders", "VIEW"))

    def close(self) -> None:
        self.closed = True


class StandInConnection:
    """What `pymysql.connect` returns, reduced: it keeps the password it was
    handed, as PyMySQL 1.2.3's `Connection.__init__` does (connections.py
    312-314)."""

    def __init__(self, **kwargs: Any) -> None:
        self.kwargs = kwargs
        self.password = str(kwargs["password"]).encode("latin1")
        self.cursor_made = StandInCursor()
        self.closed = False

    def cursor(self) -> StandInCursor:
        return self.cursor_made

    def close(self) -> None:
        self.closed = True


@pytest.fixture
def made(monkeypatch: pytest.MonkeyPatch) -> list[StandInConnection]:
    connections: list[StandInConnection] = []

    def recording_connect(**kwargs: Any) -> StandInConnection:
        connection = StandInConnection(**kwargs)
        connections.append(connection)
        return connection

    monkeypatch.setattr(pymysql, "connect", recording_connect)
    return connections


def test_pymysql_receives_exactly_the_eight_arguments(made: list[StandInConnection]) -> None:
    PyMysqlDriver().connect(make_params())

    assert len(made) == 1
    kwargs = dict(made[0].kwargs)
    context = kwargs.pop("ssl")
    assert kwargs == {
        "host": "db.plant.local",
        "port": 3306,
        "user": "reader",
        "password": SENTINEL,
        "database": "mes",
        "connect_timeout": 10,
        "autocommit": False,
    }
    assert isinstance(context, ssl.SSLContext)
    assert context.protocol == ssl.PROTOCOL_TLS_CLIENT
    assert context.verify_mode == ssl.CERT_REQUIRED
    assert context.check_hostname is True


def test_with_the_drivers_context_pymysql_requires_tls(made: list[StandInConnection]) -> None:
    """PyMySQL marks TLS REQUIRED when handed a context (connections.py 293-299)
    and then refuses a peer that offers no TLS (935-939). Without one it is
    PREFERRED: it falls back to a plain link (301-305, 941)."""
    PyMysqlDriver().connect(make_params())
    context = made[0].kwargs["ssl"]

    real = pymysql.connections.Connection(
        host="127.0.0.1", user="reader", password=SENTINEL, database="mes",
        ssl=context, defer_connect=True,
    )

    assert real._ssl_required is True
    assert real.ctx is context


def _handshake_offering_no_tls() -> bytes:
    """A MySQL 8 protocol-10 greeting whose capability flags leave out SSL."""
    capabilities = (
        CLIENT.LONG_PASSWORD | CLIENT.PROTOCOL_41 | CLIENT.SECURE_CONNECTION | CLIENT.PLUGIN_AUTH
    )
    salt = b"0123456789abcdefghij"
    body = (
        b"\x0a8.0.99-no-tls\x00"
        + struct.pack("<I", 1)
        + salt[:8]
        + b"\x00"
        + struct.pack("<H", capabilities & 0xFFFF)
        + b"\x21"
        + struct.pack("<H", 2)
        + struct.pack("<H", capabilities >> 16)
        + bytes([len(salt) + 1])
        + b"\x00" * 10
        + salt[8:]
        + b"\x00"
        + b"caching_sha2_password\x00"
    )
    return struct.pack("<I", len(body))[:3] + b"\x00" + body


def test_a_peer_offering_no_tls_is_refused_before_the_login_is_sent() -> None:
    """Plays the server, or anyone in between who strips TLS: the driver's
    connect fails on the greeting and the peer receives nothing at all."""
    listener = socket.create_server(("127.0.0.1", 0))
    port = listener.getsockname()[1]
    received = bytearray()

    def serve() -> None:
        peer, _address = listener.accept()
        with peer:
            peer.settimeout(3)
            peer.sendall(_handshake_offering_no_tls())
            try:
                while chunk := peer.recv(4096):
                    received.extend(chunk)
            except OSError:
                pass

    server = threading.Thread(target=serve, daemon=True)
    server.start()
    params = ConnectionParams(
        name="PLANT", credential_name="plant-mysql", host="127.0.0.1", port=port,
        user="reader", password=SENTINEL, database="mes", connect_timeout=5,
    )
    try:
        with pytest.raises(pymysql.err.OperationalError, match="SSL is required"):
            PyMysqlDriver().connect(params)
    finally:
        server.join(timeout=10)
        listener.close()

    assert SENTINEL.encode("latin1") not in bytes(received)
    assert bytes(received) == b""


def test_pymysql_copy_of_the_password_is_blanked_once_connect_returns(
    made: list[StandInConnection],
) -> None:
    PyMysqlDriver().connect(make_params())

    assert made[0].password == b""


def test_a_real_pymysql_connection_keeps_the_password_where_the_driver_blanks_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The blanking targets the attribute PyMySQL really uses: a real,
    never-connected `Connection` holds the password there, and after the
    driver's `connect` it holds nothing. A rename in a later PyMySQL fails
    the first assertion."""
    real = pymysql.connections.Connection(
        host="127.0.0.1", user="reader", password=SENTINEL, database="mes", defer_connect=True
    )
    assert real.password == SENTINEL.encode("latin1")

    monkeypatch.setattr(pymysql, "connect", lambda **_kwargs: real)
    PyMysqlDriver().connect(make_params())

    assert real.password == b""


def test_the_connection_passes_text_and_tuple_through_unchanged(
    made: list[StandInConnection],
) -> None:
    connection = PyMysqlDriver().connect(make_params())
    connection.execute("SELECT SCHEMA_NAME FROM information_schema.SCHEMATA", ("mes",))
    rows = connection.fetchall()
    connection.close()

    cursor = made[0].cursor_made
    assert cursor.executed == [("SELECT SCHEMA_NAME FROM information_schema.SCHEMATA", ("mes",))]
    assert rows == [("orders", "BASE TABLE"), ("v_orders", "VIEW")]
    assert cursor.closed is True
    assert made[0].closed is True


def test_connection_params_never_print_the_password() -> None:
    params = make_params()

    assert SENTINEL not in repr(params)
    assert SENTINEL not in str(params)
    assert params.password == SENTINEL


def test_driver_is_the_only_module_in_the_package_that_imports_pymysql() -> None:
    importers = set()
    for path in sorted(PACKAGE_DIR.glob("*.py")):
        tree = ast.parse(path.read_bytes().decode("utf-8"), filename=str(path))
        for node in ast.walk(tree):
            names: list[str] = []
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module is not None:
                names = [node.module]
            if any(name == "pymysql" or name.startswith("pymysql.") for name in names):
                importers.add(path.name)

    assert importers == {"driver.py"}


def test_no_module_in_the_package_turns_on_pymysqls_packet_dump() -> None:
    """PyMySQL has no logger; it prints every packet, the login among them, when
    a module flag is set (connections.py 49 and 758-759, _auth.py 19,
    protocol.py 11). The recording fake never reaches PyMySQL, so this pin is
    what covers that path: importing the whole package leaves all three off."""
    for module in ("driver", "executor", "introspect", "__main__"):
        __import__(f"backend.app.mysql.{module}")

    assert pymysql.connections.DEBUG is False
    assert pymysql._auth.DEBUG is False
    assert pymysql.protocol.DEBUG is False
