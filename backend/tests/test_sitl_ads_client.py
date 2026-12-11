"""The product's ADS client and connection pre-flight, against the simulated
target and through the live routes (`0136`; block `P16-D`).

Five groups, each the brief's exit criteria select by `-k`:

- ``wire`` (E1) -- every frame the client sends and parses, pinned byte for
  byte against a hand-assembled literal written out from the brief's *The
  shapes* table, and every protocol number asserted against a written-down
  literal rather than against the module. Nothing in that section uses a
  packer from the package to build an expectation, so a change in the code
  that framed a request is a failure here rather than a self-consistent pair
  (`0135` decision 2's lesson).
- ``client_`` (E2) -- the client against a live double on port 0: loopback
  registration, device info, state, handles, symbol info, a typed read and
  write for every one of the ten PLC types, release, and every refusal in
  the channel it travels in. **The token carries a trailing underscore
  because pytest matches `-k` against the module's own name too**, and this
  module's name contains `client`: `-k client` selects every test in the
  file, measured before the group was named, and `client_` selects exactly
  the tests whose names begin with it.
- ``preflight`` (E3) -- the report as a value: ok against a `RUN` double,
  reachable-but-not-ok after `STOP`, and one failed step per way a target
  can be unreachable, with the guidance sentence for each.
- ``routes`` (E4) -- `POST /sitl/preflight` answers a report at `200`
  whatever it met; both write routes refuse in the fixed order, guard
  first, with the report in `detail` where the table says so, and no job
  row is created by any of the three.
- ``hygiene`` (E8) -- the structural absences and the pinned positives: no
  UDP socket, no `48899`, no environment name, no any-address wildcard, no
  discovery or route-adding form, no product call passing `router_port`,
  every socket the product opens under a deadline, no import of
  `backend.tools`, pure ASCII, and the five groups a partition.

**Deadline discipline** (brief F11). No test-timeout plugin is pinned. Every
socket this module opens is created in one helper, `_listener`, with
`SOCKET_DEADLINE_S` on it; the client's own `CONNECT_TIMEOUT_S` and
`REQUEST_TIMEOUT_S` bound every product socket; the one wait on wall time
is the timeout case, and it shortens the request deadline to
`SHORT_DEADLINE_S` first.

These tests are **synchronous**: the double runs its asyncio loop on its own
thread, and the routes are driven through `TestClient`.
"""

import ast
import inspect
import json
import re
import socket
import sqlite3
import struct
import subprocess
import sys
import threading
import time
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
from pathlib import Path
from typing import Any

import jsonschema
import pytest
from fastapi.testclient import TestClient

from backend.app.errors import ERR_REQUEST_VALIDATION
from backend.app.graph.store import GraphStore
from backend.app.jobs import JobStore
from backend.app.main import app
from backend.app.parsers.st_parser import StructuredTextParser
from backend.app.routes import sitl as sitl_route
from backend.app.routes.sitl import (
    ERR_SITL_TARGET_NOT_RUNNING,
    ERR_SITL_TARGET_UNREACHABLE,
)
from backend.app.sitl import ads_client, ams, interlock
from backend.app.sitl.ads_client import (
    CONNECT_TIMEOUT_S,
    PRODUCT_AMS_PORT,
    REQUEST_TIMEOUT_S,
    ROUTER_TCP_PORT,
    AdsConnection,
    is_loopback_host,
    network_source_address,
    open_ads_connection,
    source_address_for,
)
from backend.app.sitl.ams import (
    ADS_STATE_NAMES,
    ADSSTATE_RUN,
    ADSSTATE_STOP,
    BOOL,
    BYTE,
    CODEC_ERRORS,
    DINT,
    INT,
    LINT,
    LREAL,
    REAL,
    UDINT,
    UINT,
    AdsClientError,
    AdsError,
    AdsProtocolError,
    AdsTimeout,
    AmsAddr,
    AmsError,
    AmsHeader,
    DeviceInfo,
    DeviceState,
    SymbolEntry,
    WriteAck,
    ads_state_name,
    decode_handle,
    decode_port_connect,
    decode_read_device_info_response,
    decode_read_response,
    decode_read_state_response,
    decode_read_write_response,
    decode_tcp_header,
    decode_write_control_response,
    decode_write_response,
    encode_frame,
    encode_handle,
    encode_port_connect,
    encode_read_device_info_request,
    encode_read_request,
    encode_read_state_request,
    encode_read_write_request,
    encode_write_control_request,
    encode_write_request,
    format_ams_net_id,
    parse_ams_net_id,
    plc_type_for,
    string_type,
    wire_name,
)
from backend.app.sitl.interlock import (
    ERR_SITL_NO_TARGET_REGISTERED,
    ERR_SITL_TARGET_NOT_REGISTERED,
    AdsTarget,
    AllowlistedTarget,
    SitlConfigFile,
    require_simulation_target,
    write_sitl_config,
)
from backend.app.sitl.preflight import SitlPreflightReport, run_preflight
from backend.tools.ads_simulator import symbols as double_symbols
from backend.tools.ads_simulator.server import Endpoint, SimulatedAdsTarget

REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_APP = REPO_ROOT / "backend" / "app"
SITL_PACKAGE = BACKEND_APP / "sitl"
NEW_MODULES = (SITL_PACKAGE / "ams.py", SITL_PACKAGE / "ads_client.py", SITL_PACKAGE / "preflight.py")
SEAM_MODULES = (SITL_PACKAGE / "ads_client.py", SITL_PACKAGE / "preflight.py")
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
SELF = Path(__file__).resolve()

#: Every socket this module opens carries this deadline.
SOCKET_DEADLINE_S = 5.0

#: The request deadline the timeout cases shorten the client to, so a
#: silent listener costs half a second rather than five.
SHORT_DEADLINE_S = 0.5

TARGET_NET_ID = "127.0.0.1.1.1"
TARGET_ADS_PORT = 851

#: The canonical entry, with the `host` this block added (`0136` decision 3).
SIM: dict[str, Any] = {
    "transport": "ads",
    "id": "sim-1",
    "ams_net_id": TARGET_NET_ID,
    "port": TARGET_ADS_PORT,
    "host": "127.0.0.1",
}

DEPLOY_BODY: dict[str, Any] = {"project": "PlantLine_PLC", "target_id": "sim-1"}

#: One container of the bundled corpus, indexed so the deploy route's project
#: check passes. `P16-F` put that check between the guard and the pre-flight
#: (`0138` decision 4), so a deploy body naming an unindexed project is now
#: refused before the network is touched -- which is what the `indexed`
#: fixture below exists to get past. The name is what `_derive_project`
#: stamps from the nearest ancestor `.plcproj`, not the folder that was
#: ingested: `PlantLine_PLC` against `PlantLine` (`CONTEXT.md`, sense 3).
CORPUS_CONTAINER = "testdata/project/PlantLine/PlantLine_PLC/POUs/MAIN.TcPOU"
RUN_BODY: dict[str, Any] = {
    "target_id": "sim-1",
    "cases": [
        {
            "id": "CASE-001",
            "req_ids": ["REQ-001"],
            "setup": [{"var": "FB_Pump.bStart", "value": False}],
            "stimulus": [{"type": "write", "var": "FB_Pump.bStart", "value": True}],
            "expectations": [{"var": "FB_Pump.Run", "expected_value": True}],
        }
    ],
}
PREFLIGHT_PATH = "/sitl/preflight"
DEPLOY_PATH = "/sitl/deploy"
RUN_PATH = "/sitl/run"
CONFIG_PATH = "/config/sitl"

ERROR_ENVELOPE_SCHEMA = json.loads(
    (SCHEMAS_DIR / "ErrorEnvelope.schema.json").read_text(encoding="utf-8")
)


def _schema(name: str) -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(
        (SCHEMAS_DIR / f"{name}.schema.json").read_text(encoding="utf-8")
    )
    return loaded


# --------------------------------------------------------------------------
# Fixtures and helpers
# --------------------------------------------------------------------------


@pytest.fixture()
def data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """An isolated data directory, per test -- `test_sitl_interlock.py`'s form."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    yield tmp_path


@pytest.fixture()
def api(data_dir: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    """An authenticated `TestClient` against the isolated data directory."""
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    test_client = TestClient(app)
    test_client.headers.update({"Authorization": "Bearer test-token"})
    yield test_client


@pytest.fixture()
def indexed(
    tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> Iterator[GraphStore]:
    """A store holding ONE indexed container of the bundled corpus.

    `P16-F` gave the deploy route a project check, so without this the deploy
    leg of the fixed-order pin below stops at `ERR_SITL_PROJECT_NOT_INDEXED`
    and never reaches the pre-flight it is there to exercise. The chdir is
    load-bearing: stored paths are relative to the process working directory.
    """
    monkeypatch.chdir(REPO_ROOT)
    # NOT under `tmp_path`: the `data_dir` fixture makes that directory the
    # data directory, and one test below asserts exactly which files land in
    # it. A graph database beside them would be a file the routes did not write.
    store = GraphStore(db_path=tmp_path_factory.mktemp("graph") / "graph.db")
    store.open()
    store.apply_schema()
    store.index_file(
        StructuredTextParser().parse(Path(CORPUS_CONTAINER)), project="PlantLine_PLC"
    )
    monkeypatch.setattr(sitl_route, "get_graph_store", lambda: store)
    try:
        yield store
    finally:
        store.close()


def registered(entry: dict[str, Any]) -> AllowlistedTarget:
    """A capability obtained the only honest way: written to the allowlist
    and returned by the guard. Nothing here constructs one."""
    write_sitl_config(SitlConfigFile(targets=(AdsTarget(**entry),)))
    return require_simulation_target(entry["id"])


def _listener(host: str) -> socket.socket:
    """The ONE place this module opens a socket: a listening TCP socket on
    `host` at an ephemeral port, under the module deadline."""
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.settimeout(SOCKET_DEADLINE_S)
    server.bind((host, 0))
    server.listen()
    return server


@contextmanager
def running(
    symbols: Any = None, net_id: str = TARGET_NET_ID, port: int = TARGET_ADS_PORT
) -> Iterator[tuple[SimulatedAdsTarget, Endpoint]]:
    """A live double on an ephemeral loopback port, stopped on the way out."""
    target = SimulatedAdsTarget(net_id, port, symbols=symbols)
    with target.serve() as endpoint:
        yield target, endpoint


@contextmanager
def silent_listener(host: str = "127.0.0.1") -> Iterator[Endpoint]:
    """A listener that accepts and never writes: the shape of a router with
    no route back, or of a loopback router whose AMS TCP loopback is off."""
    server = _listener(host)
    server.settimeout(0.1)
    stop = threading.Event()
    accepted: list[socket.socket] = []

    def accept_until_stopped() -> None:
        while not stop.is_set():
            try:
                connection, _peer = server.accept()
            except TimeoutError:
                continue
            except OSError:
                return
            connection.settimeout(SOCKET_DEADLINE_S)
            accepted.append(connection)

    thread = threading.Thread(target=accept_until_stopped, name="silent-listener", daemon=True)
    thread.start()
    try:
        yield Endpoint(host, int(server.getsockname()[1]))
    finally:
        stop.set()
        server.close()
        for connection in accepted:
            connection.close()
        thread.join(SOCKET_DEADLINE_S)


@contextmanager
def scripted_peer(steps: list[tuple[int, bytes]], hold_open: bool = True) -> Iterator[Endpoint]:
    """A peer that, for each step, reads exactly `count` bytes and answers
    with the given bytes -- so a mis-framed reply can be produced on purpose.
    With `hold_open` false it closes as soon as the steps are done."""
    server = _listener("127.0.0.1")
    outcome: list[BaseException] = []

    def serve_once() -> None:
        try:
            connection, _peer = server.accept()
        except OSError as exc:
            outcome.append(exc)
            return
        connection.settimeout(SOCKET_DEADLINE_S)
        try:
            for count, reply in steps:
                remaining = count
                while remaining > 0:
                    chunk = connection.recv(remaining)
                    if not chunk:
                        return
                    remaining -= len(chunk)
                if reply:
                    connection.sendall(reply)
            if hold_open:
                # Hold the connection open until the test is done with it.
                try:
                    connection.recv(1)
                except OSError:
                    pass
        except OSError as exc:
            outcome.append(exc)
        finally:
            connection.close()

    thread = threading.Thread(target=serve_once, name="scripted-peer", daemon=True)
    thread.start()
    try:
        yield Endpoint("127.0.0.1", int(server.getsockname()[1]))
    finally:
        server.close()
        thread.join(SOCKET_DEADLINE_S)


@contextmanager
def trickling_peer(reply: bytes, interval_s: float) -> Iterator[Endpoint]:
    """A peer that reads the 8-byte registration request and then sends
    `reply` one byte at a time, `interval_s` apart, until the client goes
    away: the shape of a link that delivers, but never fast enough."""
    server = _listener("127.0.0.1")
    stop = threading.Event()

    def serve_once() -> None:
        try:
            connection, _peer = server.accept()
        except OSError:
            return
        connection.settimeout(SOCKET_DEADLINE_S)
        try:
            remaining = 8
            while remaining > 0:
                chunk = connection.recv(remaining)
                if not chunk:
                    return
                remaining -= len(chunk)
            for offset in range(len(reply)):
                if stop.wait(interval_s):
                    return
                connection.sendall(reply[offset : offset + 1])
        except OSError:
            return
        finally:
            connection.close()

    thread = threading.Thread(target=serve_once, name="trickling-peer", daemon=True)
    thread.start()
    try:
        yield Endpoint("127.0.0.1", int(server.getsockname()[1]))
    finally:
        stop.set()
        server.close()
        thread.join(SOCKET_DEADLINE_S)


def closed_port() -> int:
    """A loopback port nothing listens on: bound, read, and released."""
    server = _listener("127.0.0.1")
    port = int(server.getsockname()[1])
    server.close()
    return port


def own_non_loopback_ipv4() -> str | None:
    """This machine's first non-loopback IPv4 address that a listener can
    actually bind, or None. Resolvability and bindability are different
    facts: a runner whose name resolves to an address on no interface must
    skip with the address named, not error at the bind (the review)."""
    try:
        infos = socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET, socket.SOCK_STREAM)
    except OSError:
        return None
    for info in infos:
        address = str(info[4][0])
        if address.startswith("127."):
            continue
        try:
            probe = _listener(address)
        except OSError:
            continue
        probe.close()
        return address
    return None


def table_with(*declarations: tuple[str, Any, Any]) -> Any:
    table = double_symbols.SymbolTable()
    for name, plc_type, initial in declarations:
        table.add(name, plc_type, initial)
    return table


# ==========================================================================
# E1 -- wire: hand-assembled literals, octet by octet
#
# Nothing below this banner and above the next one builds an EXPECTATION
# with a packer from the package. Each literal is written out from the
# brief's *The shapes* table, so a change in the code that framed a request
# is a failure here rather than a self-consistent pair.
# ==========================================================================

_T_NET = b"\x7f\x00\x00\x01\x01\x01"  # 127.0.0.1.1.1
_T_PORT = b"\x53\x03"  # 851
_C_NET = b"\x0a\x00\x00\x01\x01\x01"  # 10.0.0.1.1.1
_C_PORT = b"\xe8\x80"  # 33000
_INVOKE = b"\x44\x33\x22\x11"  # 0x11223344
_REQUEST = b"\x04\x00"
_RESPONSE = b"\x05\x00"
_NO_ERROR = b"\x00\x00\x00\x00"
_HANDLE_10000 = b"\x10\x27\x00\x00"

TARGET = AmsAddr("127.0.0.1.1.1", 851)
SOURCE = AmsAddr("10.0.0.1.1.1", 33000)

READ_STATE_REQUEST_FRAME = (
    b"\x00\x00\x20\x00\x00\x00"
    + _T_NET
    + _T_PORT
    + _C_NET
    + _C_PORT
    + b"\x04\x00"
    + _REQUEST
    + b"\x00\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
)

SYMBOL_ENTRY_BYTES = (
    b"\x31\x00\x00\x00"
    + b"\x05\xf0\x00\x00"
    + b"\x00\x00\x00\x00"
    + b"\x04\x00\x00\x00"
    + b"\x13\x00\x00\x00"
    + b"\x00\x00\x00\x00"
    + b"\x0b\x00"
    + b"\x05\x00"
    + b"\x00\x00"
    + b"MAIN.nCount\x00"
    + b"UDINT\x00"
    + b"\x00"
)


def test_wire_the_ams_tcp_header_is_reserved_then_length() -> None:
    """`u16 reserved`, `u32 length`; `0` for a command frame, `0x1000` for
    the registration handshake, `0x0001` for a close."""
    header = AmsHeader.request(TARGET, SOURCE, 0x0004, 0, 0x11223344)
    frame = encode_frame(header, b"")
    assert frame[:6] == b"\x00\x00\x20\x00\x00\x00"
    assert frame == READ_STATE_REQUEST_FRAME
    assert decode_tcp_header(b"\x00\x00\x20\x00\x00\x00") == (0, 32)
    assert decode_tcp_header(b"\x00\x10\x08\x00\x00\x00") == (0x1000, 8)
    assert decode_tcp_header(b"\x01\x00\x00\x00\x00\x00") == (0x0001, 0)
    with pytest.raises(AdsProtocolError):
        decode_tcp_header(b"\x00\x00\x20\x00\x00")


def test_wire_the_port_registration_request_and_response_are_pinned() -> None:
    """`00 10 02 00 00 00 00 00` out; `00 10 08 00 00 00 <netid> <port>` back."""
    assert encode_port_connect() == b"\x00\x10\x02\x00\x00\x00\x00\x00"
    assert encode_port_connect(0) == b"\x00\x10\x02\x00\x00\x00\x00\x00"
    assert encode_port_connect(33000) == b"\x00\x10\x02\x00\x00\x00\xe8\x80"
    assert decode_port_connect(b"\x7f\x00\x00\x01\x01\x01\x00\x80") == AmsAddr(
        "127.0.0.1.1.1", 32768
    )
    assert decode_port_connect(b"\x05\x2c\x57\xdf\x01\x01\xe8\x80") == AmsAddr(
        "5.44.87.223.1.1", 33000
    )
    with pytest.raises(AdsProtocolError):
        decode_port_connect(b"\x7f\x00\x00\x01\x01\x01\x00")


def test_wire_the_ams_header_is_thirty_two_bytes_in_the_documented_order() -> None:
    """Target Net ID, target port, source Net ID, source port, command id,
    state flags, data length, error code, invoke id."""
    raw = READ_STATE_REQUEST_FRAME[6:]
    assert len(raw) == 32
    assert raw[0:6] == _T_NET
    assert raw[6:8] == _T_PORT
    assert raw[8:14] == _C_NET
    assert raw[14:16] == _C_PORT
    assert raw[16:18] == b"\x04\x00"
    assert raw[18:20] == b"\x04\x00"
    assert raw[20:24] == b"\x00\x00\x00\x00"
    assert raw[24:28] == b"\x00\x00\x00\x00"
    assert raw[28:32] == b"\x44\x33\x22\x11"

    header = AmsHeader.unpack(raw)
    assert header.target_net_id == _T_NET
    assert header.target_port == 851
    assert header.source_net_id == _C_NET
    assert header.source_port == 33000
    assert header.command_id == 0x0004
    assert header.state_flags == 0x0004
    assert header.data_length == 0
    assert header.error_code == 0
    assert header.invoke_id == 0x11223344
    assert header.pack() == raw

    # A router's refusal: swapped addresses, the response flag, the code.
    refusal = header.reply(0x7, 0).pack()
    assert refusal == (
        _C_NET + _C_PORT + _T_NET + _T_PORT + b"\x04\x00" + _RESPONSE + b"\x00\x00\x00\x00"
        + b"\x07\x00\x00\x00" + _INVOKE
    )
    with pytest.raises(AdsProtocolError):
        AmsHeader.unpack(raw[:31])


def test_wire_every_protocol_number_is_the_documented_one() -> None:
    """Command ids, state flags, both error channels, the index groups, the
    ADS states, the ADST ids, the sizes and the ports -- each against the
    literal from the brief's *The shapes* table, never against the module."""
    assert (ams.AMS_TCP_HEADER_BYTES, ams.AMS_HEADER_BYTES, ams.MAX_FRAME_BYTES) == (6, 32, 1048576)
    assert (ams.AMS_TCP_COMMAND, ams.AMS_TCP_PORT_CONNECT, ams.AMS_TCP_PORT_CLOSE) == (
        0x0000,
        0x1000,
        0x0001,
    )
    assert (ams.PORT_CONNECT_REQUEST_BYTES, ams.PORT_CONNECT_RESPONSE_BYTES) == (2, 8)
    # The two words a router may send unsolicited, which the client reads and
    # discards (the brief's shapes table); any other foreign word is an error.
    assert (ams.AMS_TCP_ROUTER_NOTE, ams.AMS_TCP_GET_LOCAL_NETID) == (0x1001, 0x1002)
    assert ams.AMS_TCP_IGNORED_WORDS == frozenset({0x1001, 0x1002})

    assert (ams.CMD_READ_DEVICE_INFO, ams.CMD_READ, ams.CMD_WRITE) == (0x0001, 0x0002, 0x0003)
    assert (ams.CMD_READ_STATE, ams.CMD_WRITE_CONTROL, ams.CMD_READ_WRITE) == (
        0x0004,
        0x0005,
        0x0009,
    )
    assert (ams.STATE_FLAG_REQUEST, ams.STATE_FLAG_RESPONSE) == (0x0004, 0x0005)

    # Routing errors: the AMS header channel.
    assert ams.AMS_ERR_NONE == 0x0
    assert ams.AMS_ERR_TARGET_PORT_NOT_FOUND == 0x6
    assert ams.AMS_ERR_TARGET_MACHINE_NOT_FOUND == 0x7
    assert ams.AMS_ERR_UNKNOWN_COMMAND_ID == 0x8
    assert ams.AMS_ERR_HOST_UNREACHABLE == 0x1B

    # Device errors: the `Result` channel.
    assert ams.ADS_ERR_NONE == 0x0
    assert ams.ADS_ERR_SERVICE_NOT_SUPPORTED == 0x701
    assert ams.ADS_ERR_INVALID_INDEX_GROUP == 0x702
    assert ams.ADS_ERR_NOT_PERMITTED == 0x704
    assert ams.ADS_ERR_PARAMETER_SIZE == 0x705
    assert ams.ADS_ERR_INVALID_PARAMETER_VALUES == 0x70B
    assert ams.ADS_ERR_SYMBOL_NOT_FOUND == 0x710
    assert ams.ADS_ERR_INVALID_STATE == 0x712

    assert (ams.IG_SYM_HANDLE_BY_NAME, ams.IG_SYM_VALUE_BY_HANDLE) == (0xF003, 0xF005)
    assert (ams.IG_SYM_RELEASE_HANDLE, ams.IG_SYM_INFO_BY_NAME_EX) == (0xF006, 0xF009)
    assert (ams.SYMBOL_INFO_READ_LENGTH, ams.HANDLE_BYTES, ams.DEVICE_NAME_BYTES) == (1024, 4, 16)
    assert ams.SYMBOL_ENTRY_HEADER_BYTES == 30
    assert ams.STRING_ENCODING == "windows-1252"

    assert (ams.ADSSTATE_RUN, ams.ADSSTATE_STOP, ams.ADSSTATE_CONFIG) == (5, 6, 15)
    assert (ams.ADST_INT16, ams.ADST_INT32, ams.ADST_REAL32, ams.ADST_REAL64) == (2, 3, 4, 5)
    assert (ams.ADST_UINT8, ams.ADST_UINT16, ams.ADST_UINT32, ams.ADST_INT64) == (17, 18, 19, 20)
    assert (ams.ADST_STRING, ams.ADST_BIT) == (30, 33)

    # The client's own numbers: the router port, the fixed network source
    # port, the two deadlines.
    assert ROUTER_TCP_PORT == 48898
    assert PRODUCT_AMS_PORT == 32750
    assert ads_client.NETWORK_NET_ID_SUFFIX == ".1.1"
    assert (CONNECT_TIMEOUT_S, REQUEST_TIMEOUT_S) == (3.0, 5.0)


def test_wire_ads_state_names_are_the_documented_twenty() -> None:
    documented = [
        "INVALID",
        "IDLE",
        "RESET",
        "INIT",
        "START",
        "RUN",
        "STOP",
        "SAVECFG",
        "LOADCFG",
        "POWERFAILURE",
        "POWERGOOD",
        "ERROR",
        "SHUTDOWN",
        "SUSPEND",
        "RESUME",
        "CONFIG",
        "RECONFIG",
        "STOPPING",
        "INCOMPATIBLE",
        "EXCEPTION",
    ]
    assert [ADS_STATE_NAMES[n] for n in range(20)] == documented
    assert sorted(ADS_STATE_NAMES) == list(range(20))
    assert ads_state_name(5) == "RUN"
    assert ads_state_name(20) == "UNKNOWN(20)"


def test_wire_read_device_info_payloads_are_pinned() -> None:
    """No request payload; `Result`, major, minor, build, name[16]."""
    assert encode_read_device_info_request() == b""
    payload = b"\x00\x00\x00\x00" + b"\x03" + b"\x01" + b"\xb8\x0f" + b"SimulatedPLC\x00\x00\x00\x00"
    info = decode_read_device_info_response(payload)
    assert info == DeviceInfo(name="SimulatedPLC", major=3, minor=1, build=4024)
    assert info.version == "3.1.4024"
    with pytest.raises(AdsProtocolError):
        decode_read_device_info_response(payload[:-1])


def test_wire_read_and_write_payloads_are_pinned() -> None:
    """Read: group, offset, length -> `Result`, length, data. Write: group,
    offset, length, data -> `Result`."""
    assert encode_read_request(0xF005, 10000, 4) == b"\x05\xf0\x00\x00" + _HANDLE_10000 + b"\x04\x00\x00\x00"
    read = decode_read_response(b"\x00\x00\x00\x00" + b"\x04\x00\x00\x00" + b"\x0d\x0c\x0b\x0a")
    assert read.data == b"\x0d\x0c\x0b\x0a"
    assert encode_write_request(0xF005, 10000, b"\x2a\x00\x00\x00") == (
        b"\x05\xf0\x00\x00" + _HANDLE_10000 + b"\x04\x00\x00\x00" + b"\x2a\x00\x00\x00"
    )
    assert decode_write_response(b"\x00\x00\x00\x00") == WriteAck()
    assert encode_write_request(0xF006, 0, _HANDLE_10000) == (
        b"\x06\xf0\x00\x00" + b"\x00\x00\x00\x00" + b"\x04\x00\x00\x00" + _HANDLE_10000
    )


def test_wire_read_state_and_write_control_payloads_are_pinned() -> None:
    assert encode_read_state_request() == b""
    assert decode_read_state_response(b"\x00\x00\x00\x00" + b"\x05\x00" + b"\x00\x00") == DeviceState(
        ads_state=5, device_state=0
    )
    assert encode_write_control_request(6) == b"\x06\x00" + b"\x00\x00" + b"\x00\x00\x00\x00"
    assert encode_write_control_request(5, 0, b"ab") == b"\x05\x00\x00\x00\x02\x00\x00\x00ab"
    assert decode_write_control_response(b"\x00\x00\x00\x00") == WriteAck()
    with pytest.raises(AdsProtocolError):
        decode_read_state_response(b"\x00\x00\x00\x00\x05\x00")


def test_wire_read_write_payloads_and_the_by_name_forms_are_pinned() -> None:
    """ReadWrite: group, offset, read length, write length, data -> `Result`,
    length, data. A handle by name reads 4; the name is NUL-terminated."""
    assert wire_name("MAIN.nCount") == b"MAIN.nCount\x00"
    assert encode_read_write_request(0xF003, 0, 4, b"MAIN.nCount\x00") == (
        b"\x03\xf0\x00\x00" + b"\x00\x00\x00\x00" + b"\x04\x00\x00\x00" + b"\x0c\x00\x00\x00"
        + b"MAIN.nCount\x00"
    )
    assert encode_read_write_request(0xF009, 0, 1024, b"MAIN.nCount\x00")[8:12] == b"\x00\x04\x00\x00"
    answered = decode_read_write_response(b"\x00\x00\x00\x00" + b"\x04\x00\x00\x00" + _HANDLE_10000)
    assert answered.data == _HANDLE_10000
    assert decode_handle(_HANDLE_10000) == 10000
    assert encode_handle(10000) == _HANDLE_10000
    with pytest.raises(AdsProtocolError):
        decode_handle(b"\x10\x27\x00")


def test_wire_the_symbol_entry_is_decoded_from_the_documented_layout() -> None:
    """Thirty fixed bytes -- six `u32`, three `u16` -- then name, type and
    comment, each NUL-terminated, `entryLength` counting all of it."""
    entry = SymbolEntry.decode(SYMBOL_ENTRY_BYTES)
    assert entry.entry_length == 49 == len(SYMBOL_ENTRY_BYTES)
    assert entry.index_group == 0xF005
    assert entry.index_offset == 0
    assert entry.size == 4
    assert entry.data_type == 19
    assert entry.flags == 0
    assert (entry.name, entry.type_name, entry.comment) == ("MAIN.nCount", "UDINT", "")
    with pytest.raises(AdsProtocolError):
        SymbolEntry.decode(SYMBOL_ENTRY_BYTES[:29])
    with pytest.raises(AdsProtocolError):
        SymbolEntry.decode(SYMBOL_ENTRY_BYTES[:40])


def test_wire_result_is_read_before_length_and_both_channels_carry_their_code() -> None:
    """`Result` first: a four-byte refusal is an `AdsError` and no length is
    ever looked at; a length that the bytes do not honour is a protocol
    error; a header code is an `AmsError` with the code on it."""
    with pytest.raises(AdsError) as refused:
        decode_read_response(b"\x02\x07\x00\x00")
    assert refused.value.code == 0x702
    with pytest.raises(AdsError) as not_found:
        decode_read_write_response(b"\x10\x07\x00\x00")
    assert not_found.value.code == 0x710
    with pytest.raises(AdsProtocolError):
        decode_read_response(b"\x00\x00\x00\x00" + b"\x08\x00\x00\x00" + b"\x01\x02")
    with pytest.raises(AdsProtocolError):
        decode_read_response(b"\x00\x00\x00\x00")
    with pytest.raises(AdsProtocolError):
        decode_write_response(b"\x00\x00")
    assert AmsError(0x7).code == 0x7
    assert "0x7" in str(AmsError(0x7))
    assert issubclass(AmsError, AdsClientError)
    assert issubclass(AdsError, AdsClientError)
    assert issubclass(AdsTimeout, AdsClientError)
    assert issubclass(AdsProtocolError, AdsClientError)


def test_wire_the_ten_plc_types_encode_and_decode_the_documented_sizes() -> None:
    declared = [(t.name, t.size, t.struct_format, t.adst_id) for t in (BOOL, BYTE, INT, UINT, DINT, UDINT, LINT, REAL, LREAL, string_type(20))]
    assert declared == [
        ("BOOL", 1, "<?", 33),
        ("BYTE", 1, "<B", 17),
        ("INT", 2, "<h", 2),
        ("UINT", 2, "<H", 18),
        ("DINT", 4, "<i", 3),
        ("UDINT", 4, "<I", 19),
        ("LINT", 8, "<q", 20),
        ("REAL", 4, "<f", 4),
        ("LREAL", 8, "<d", 5),
        ("STRING(20)", 21, "", 30),
    ]
    assert BOOL.encode(True) == b"\x01"
    assert BOOL.decode(b"\x00") is False
    assert INT.encode(-1234) == b"\x2e\xfb"
    assert UDINT.encode(0x0A0B0C0D) == b"\x0d\x0c\x0b\x0a"
    assert UDINT.decode(b"\x0d\x0c\x0b\x0a") == 0x0A0B0C0D
    assert REAL.encode(1.5) == b"\x00\x00\xc0\x3f"
    assert LINT.decode(LINT.encode(-9007199254740993)) == -9007199254740993
    assert LREAL.decode(LREAL.encode(3.141592653589793)) == 3.141592653589793
    text = string_type(20)
    assert text.encode("Hallo Welt") == b"Hallo Welt" + b"\x00" * 11
    assert len(text.encode("x" * 40)) == 21
    assert text.decode(b"Hallo\x00" + b"\x00" * 15) == "Hallo"
    with pytest.raises(AdsProtocolError):
        UDINT.decode(b"\x01\x02")

    assert plc_type_for("UDINT", 4) is UDINT
    assert plc_type_for("BOOL", 1) is BOOL
    assert plc_type_for("STRING(20)", 21) == string_type(20)
    assert plc_type_for("STRING", 81).length == 80
    for name, size in (("UDINT", 2), ("STRING(20)", 20), ("WORD", 2), ("ARRAY [0..3] OF INT", 8)):
        with pytest.raises(AdsClientError):
            plc_type_for(name, size)


def test_wire_the_codec_refuses_a_string_the_code_page_cannot_spell_instead_of_substituting() -> None:
    """**`P16R-B`, closing intake C39's codec half (`P16M2-01`).**

    `STRING` is windows-1252 on the wire. The first codec encoded with
    replacement, so a character the code page has no spelling for reached
    the controller as a question mark -- the bytes the target held were not
    the bytes a person approved (`0144` decision 2), and nothing at any layer
    said so. The encode is strict now: the value is refused at the codec,
    the one place the fact is known first, with the position named. The
    fixture string is the one `test_sitl_run.py`'s run-level pin uses, built
    from its code point because this module is pinned pure ASCII.
    """
    text = string_type(20)
    approved = "ab" + chr(0x65E5) + "d"
    assert approved.encode("windows-1252", errors="replace") == b"ab?d", (
        "the substitution this refusal exists to stop"
    )
    with pytest.raises(UnicodeEncodeError) as refused:
        text.encode(approved)
    assert refused.value.start == 2
    assert CODEC_ERRORS == (struct.error, OverflowError, TypeError, UnicodeEncodeError)

    # What the code page CAN spell still encodes to its one byte, and a value
    # over the declared length is still truncated (the review's P16M2-05, a
    # candidate; the run executor refuses that case before the first write).
    assert text.encode("caf" + chr(0xE9)) == b"caf\xe9" + b"\x00" * 17
    assert text.encode("x" * 40) == b"x" * 20 + b"\x00"
    umlauts = "Gr" + chr(0xFC) + chr(0xDF) + "e"
    assert text.decode(text.encode(umlauts)) == umlauts


def test_wire_the_error_base_class_says_what_is_not_under_it() -> None:
    """The review's `P16M2-04`, direction two: `connect_to_router` raises the
    socket's own `OSError` by design and the pin two groups down keeps it
    that way, so the base class's docstring says so instead of claiming
    everything -- and names the write-path wrap that closes direction one."""
    doc = AdsClientError.__doc__ or ""
    assert "OSError" in doc and "connect_to_router" in doc
    assert "write_symbol" in doc and "CODEC_ERRORS" in doc
    assert "everything the client raises." not in doc


def test_wire_the_ams_net_id_grammar_is_the_interlocks() -> None:
    """Six canonical decimal octets: the same pattern, character for
    character, as `AdsTarget.ams_net_id` enforces."""
    assert parse_ams_net_id("127.0.0.1.1.1") == b"\x7f\x00\x00\x01\x01\x01"
    assert format_ams_net_id(b"\x7f\x00\x00\x01\x01\x01") == "127.0.0.1.1.1"
    assert AmsAddr("5.44.87.223.1.1", 851).net_id_bytes == b"\x05\x2c\x57\xdf\x01\x01"
    for bad in ("127.0.0.1", "127.0.0.1.1.1.1", "127.0.0.1.1.256", "127.0.0.1.1.01", "", "127.0.0.1.1.1\n"):
        with pytest.raises(AdsClientError):
            parse_ams_net_id(bad)
    with pytest.raises(AdsProtocolError):
        format_ams_net_id(b"\x7f\x00\x00\x01\x01")
    assert ams._AMS_OCTET.pattern == interlock._AMS_OCTET.pattern == r"^(0|[1-9][0-9]{0,2})$"


# ==========================================================================
# E2 -- client_: the product client against a live double
# ==========================================================================

#: The ten PLC types, each with an initial value and one to write.
TYPE_CASES: list[tuple[str, Any, Any, Any]] = [
    ("MAIN.bFlag", double_symbols.BOOL, False, True),
    ("MAIN.byMask", double_symbols.BYTE, 7, 200),
    ("MAIN.nInt", double_symbols.INT, -1, -1234),
    ("MAIN.nUint", double_symbols.UINT, 1, 60000),
    ("MAIN.nDint", double_symbols.DINT, -2, -70000),
    ("MAIN.nUdint", double_symbols.UDINT, 3, 4000000000),
    ("MAIN.nLint", double_symbols.LINT, -4, -9007199254740993),
    ("MAIN.rReal", double_symbols.REAL, 0.5, 2.25),
    ("MAIN.lrReal", double_symbols.LREAL, 0.25, 3.141592653589793),
    ("MAIN.sText", double_symbols.string_type(20), "Hallo Welt", "Servus"),
]


def _ten_type_table() -> Any:
    return table_with(*((name, plc_type, initial) for name, plc_type, initial, _new in TYPE_CASES))


def test_client_registers_over_loopback_and_adopts_the_assigned_address(data_dir: Path) -> None:
    """The handshake first, then the router's Net ID and port as the source;
    a second connection is handed the next port."""
    with running() as (_target, endpoint):
        with open_ads_connection(registered(SIM), router_port=endpoint.port) as connection:
            assert connection.source == AmsAddr("127.0.0.1.1.1", 32768)
            assert connection.target == AmsAddr("127.0.0.1.1.1", 851)
            assert connection.is_open
            with open_ads_connection(registered(SIM), router_port=endpoint.port) as second:
                assert second.source == AmsAddr("127.0.0.1.1.1", 32769)
        assert not connection.is_open


def test_client_reads_device_info_and_state(data_dir: Path) -> None:
    with running() as (_target, endpoint):
        with open_ads_connection(registered(SIM), router_port=endpoint.port) as connection:
            info = connection.read_device_info()
            assert info == DeviceInfo(name="SimulatedPLC", major=3, minor=1, build=4024)
            assert info.version == "3.1.4024"
            assert connection.read_state() == (ADSSTATE_RUN, 0)


def test_client_handle_info_typed_read_and_write_for_every_plc_type(data_dir: Path) -> None:
    """Info by name, a handle by name, a raw read by handle, release, then
    the typed pair -- for each of the ten types the double serves."""
    with running(symbols=_ten_type_table()) as (_target, endpoint):
        with open_ads_connection(registered(SIM), router_port=endpoint.port) as connection:
            for name, plc_type, initial, new_value in TYPE_CASES:
                entry = connection.symbol_info(name)
                assert (entry.name, entry.type_name, entry.size) == (name, plc_type.name, plc_type.size)
                assert entry.index_group == 0xF005
                handle = connection.get_handle(name)
                assert isinstance(handle, int) and handle >= 10000
                assert len(connection.read_by_handle(handle, plc_type.size)) == plc_type.size
                connection.release_handle(handle)
                with pytest.raises(AdsError) as released:
                    connection.read_by_handle(handle, plc_type.size)
                assert released.value.code == 0x710

                assert connection.read_symbol(name) == initial
                connection.write_symbol(name, new_value)
                assert connection.read_symbol(name) == new_value


def test_client_write_symbol_raises_the_codecs_four_exceptions_as_ads_client_error(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**`P16R-B`, closing the review's `P16M2-04` and intake C21 at its
    source.** `AdsClientError` said it was the base class for everything the
    client raises, and `write_symbol` let the codec's own exceptions out
    around it. Each of the four is driven through the typed write against
    the double: the client raises `AdsClientError` with the codec's error as
    its cause, the only frame that reaches the wire is the symbol lookup --
    no handle is taken, so none is released -- and the table still holds
    what it held.
    """
    with running(symbols=_ten_type_table()) as (target, endpoint):
        seen: list[int] = []
        original = target.respond

        def recorder(body: bytes) -> bytes:
            seen.append(AmsHeader.unpack(body[:32]).command_id)
            return original(body)

        monkeypatch.setattr(target, "respond", recorder)
        with open_ads_connection(registered(SIM), router_port=endpoint.port) as connection:
            refused: list[tuple[str, Any, type[BaseException]]] = [
                ("MAIN.sText", "ab" + chr(0x65E5) + "d", UnicodeEncodeError),
                ("MAIN.nInt", 40000, struct.error),
                ("MAIN.rReal", 3.5e38, OverflowError),
            ]
            for name, value, codec_error in refused:
                held = target.symbols.read(name)
                before = len(seen)
                with pytest.raises(AdsClientError) as caught:
                    connection.write_symbol(name, value)
                assert isinstance(caught.value.__cause__, codec_error), name
                assert name in str(caught.value) and repr(value) in str(caught.value)
                # 0x0009 ReadWrite is the symbol lookup by name; nothing follows it.
                assert seen[before:] == [0x0009], name
                assert target.symbols.read(name) == held, "the refused value reached the table"
                assert connection.is_open

            # TypeError, the fourth member of the set, does not come out of
            # struct.pack for any single value the ten formats take; it is
            # driven through a codec that raises it, so the wrap is pinned
            # for the whole set and not only for the three the double can
            # provoke.
            class Raising:
                name = "INT"

                def encode(self, value: Any) -> bytes:
                    raise TypeError("driven")

            monkeypatch.setattr(ads_client, "plc_type_for", lambda type_name, size: Raising())
            with pytest.raises(AdsClientError) as typed:
                connection.write_symbol("MAIN.nInt", 1)
            assert isinstance(typed.value.__cause__, TypeError)
            assert "driven" in str(typed.value)
            monkeypatch.undo()

            # And a value the codec carries still writes, through the same path.
            connection.write_symbol("MAIN.nInt", -5)
            assert connection.read_symbol("MAIN.nInt") == -5


def test_client_write_control_stops_the_double_and_run_resumes_it(data_dir: Path) -> None:
    with running() as (target, endpoint):
        with open_ads_connection(registered(SIM), router_port=endpoint.port) as connection:
            connection.write_control(ADSSTATE_STOP)
            assert connection.read_state() == (ADSSTATE_STOP, 0)
            frozen = target.cycle
            target.advance(3)
            assert target.cycle == frozen
            connection.write_control(ADSSTATE_RUN)
            target.advance(3)
            assert target.cycle == frozen + 3


def test_client_every_refusal_arrives_in_its_channel_as_its_exception(data_dir: Path) -> None:
    """AMS 0x7 and 0x6 from the header as `AmsError`; 0x701, 0x702, 0x704,
    0x705 and 0x710 from `Result` as `AdsError` -- each read from the wire
    against the real double, not mocked."""
    with running(symbols=table_with(("MAIN.nCount", double_symbols.UDINT, 1))) as (_target, endpoint):
        wrong_net_id = {**SIM, "ams_net_id": "10.11.12.13.1.1"}
        with open_ads_connection(registered(wrong_net_id), router_port=endpoint.port) as connection:
            with pytest.raises(AmsError) as machine:
                connection.read_device_info()
            assert machine.value.code == 0x7
            assert connection.is_open, "a routing refusal is not a protocol error"

        wrong_port = {**SIM, "port": 852}
        with open_ads_connection(registered(wrong_port), router_port=endpoint.port) as connection:
            with pytest.raises(AmsError) as port:
                connection.read_state()
            assert port.value.code == 0x6

        with open_ads_connection(registered(SIM), router_port=endpoint.port) as connection:
            with pytest.raises(AdsError) as unknown:
                connection.get_handle("MAIN.nope")
            assert unknown.value.code == 0x710

            handle = connection.get_handle("MAIN.nCount")
            with pytest.raises(AdsError) as size:
                connection.read_by_handle(handle, 1)
            assert size.value.code == 0x705

            counter = connection.get_handle("TwinCAT_SystemInfoVarList._TaskInfo[1].CycleCount")
            with pytest.raises(AdsError) as permitted:
                connection.write_by_handle(counter, b"\x00\x00\x00\x00")
            assert permitted.value.code == 0x704

            with pytest.raises(AdsError) as group:
                connection.read(0xF004, 0, 4)
            assert group.value.code == 0x702

            with pytest.raises(AdsError) as service:
                decode_write_response(connection.request(0x0006, b""))
            assert service.value.code == 0x701

            with pytest.raises(AdsClientError):
                connection.read_symbol("MAIN.nope")
            assert connection.is_open


def test_client_a_reply_to_another_invoke_id_is_a_protocol_error_and_closes(data_dir: Path) -> None:
    """A scripted peer registers the client honestly, then answers the first
    command with invoke id 99."""
    registration = b"\x00\x10\x08\x00\x00\x00" + _T_NET + b"\x00\x80"
    stray = (
        b"\x00\x00\x20\x00\x00\x00"
        + _T_NET + b"\x00\x80" + _T_NET + _T_PORT
        + b"\x01\x00" + _RESPONSE + b"\x00\x00\x00\x00" + _NO_ERROR + b"\x63\x00\x00\x00"
    )
    with scripted_peer([(8, registration), (38, stray)]) as endpoint:
        with open_ads_connection(registered(SIM), router_port=endpoint.port) as connection:
            with pytest.raises(AdsProtocolError) as mismatch:
                connection.read_device_info()
            assert "99" in str(mismatch.value)
            assert not connection.is_open
            with pytest.raises(AdsClientError):
                connection.read_state()


@pytest.mark.parametrize(
    "declared",
    [b"\x00\x00\x1f\x00\x00\x00", b"\x00\x00\x01\x00\x10\x00", b"\x00\x10\x20\x00\x00\x00"],
    ids=["under-thirty-two", "over-one-mebibyte", "wrong-reserved-word"],
)
def test_client_a_misframed_reply_is_a_protocol_error(data_dir: Path, declared: bytes) -> None:
    registration = b"\x00\x10\x08\x00\x00\x00" + _T_NET + b"\x00\x80"
    with scripted_peer([(8, registration), (38, declared)]) as endpoint:
        with open_ads_connection(registered(SIM), router_port=endpoint.port) as connection:
            with pytest.raises(AdsProtocolError):
                connection.read_device_info()
            assert not connection.is_open


def test_client_a_router_note_or_a_get_local_netid_frame_is_read_and_discarded(
    data_dir: Path,
) -> None:
    """The brief fixes it: the client sends neither router word and IGNORES
    a frame under either. A 0x1001 router note (length 4) ahead of the
    registration answer and a 0x1002 get-local-Net-ID frame (length 6)
    ahead of the ReadDeviceInfo reply are each read to their declared
    length and discarded; the replies decode and the connection stays
    open. The review found the first form of the client closing on both."""
    note = b"\x01\x10\x04\x00\x00\x00" + b"\x01\x00\x00\x00"
    local = b"\x02\x10\x06\x00\x00\x00" + _T_NET
    registration = b"\x00\x10\x08\x00\x00\x00" + _T_NET + b"\x00\x80"
    device_info = (
        b"\x00\x00\x38\x00\x00\x00"
        + _T_NET + b"\x00\x80" + _T_NET + _T_PORT
        + b"\x01\x00" + _RESPONSE + b"\x18\x00\x00\x00" + _NO_ERROR + b"\x01\x00\x00\x00"
        + b"\x00\x00\x00\x00" + b"\x03" + b"\x01" + b"\xb8\x0f" + b"SimulatedPLC\x00\x00\x00\x00"
    )
    with scripted_peer([(8, note + registration), (38, local + device_info)]) as endpoint:
        with open_ads_connection(registered(SIM), router_port=endpoint.port) as connection:
            assert connection.source == AmsAddr("127.0.0.1.1.1", 32768)
            assert connection.read_device_info() == DeviceInfo(name="SimulatedPLC", major=3, minor=1, build=4024)
            assert connection.is_open


def test_client_a_trickling_peer_cannot_stretch_one_operation_past_the_deadline(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The deadline is per operation, not per read: a peer that delivers the
    14-byte registration answer one byte every 0.15 s takes 2.1 s, and each
    read on its own sits inside a 0.5 s per-read timeout -- the first form
    of the client returned after the 2.1 s. The socket timeout is now
    re-armed with the remaining budget before every read, so this is
    AdsTimeout inside the deadline. The review found this one."""
    monkeypatch.setattr(ads_client, "REQUEST_TIMEOUT_S", SHORT_DEADLINE_S)
    registration = b"\x00\x10\x08\x00\x00\x00" + _T_NET + b"\x00\x80"
    with trickling_peer(registration, 0.15) as endpoint:
        started = time.monotonic()
        with pytest.raises(AdsTimeout):
            with open_ads_connection(registered(SIM), router_port=endpoint.port):
                pass
        elapsed = time.monotonic() - started
    assert elapsed < SHORT_DEADLINE_S + 1.0, elapsed


def test_client_a_silent_listener_is_a_timeout_within_the_deadline(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A listener that accepts and never answers the registration: `AdsTimeout`
    within the request deadline, and nothing hangs."""
    monkeypatch.setattr(ads_client, "REQUEST_TIMEOUT_S", SHORT_DEADLINE_S)
    with silent_listener() as endpoint:
        started = time.monotonic()
        with pytest.raises(AdsTimeout):
            with open_ads_connection(registered(SIM), router_port=endpoint.port):
                pass
        assert time.monotonic() - started < SHORT_DEADLINE_S + SOCKET_DEADLINE_S


def test_client_a_closed_port_raises_the_standard_librarys_error(data_dir: Path) -> None:
    with pytest.raises(OSError):
        with open_ads_connection(registered(SIM), router_port=closed_port()):
            pass


def test_client_a_network_host_uses_own_ipv4_plus_1_1_and_the_fixed_port_without_registering(
    data_dir: Path,
) -> None:
    """The one branch on `host`: a non-loopback host derives the source from
    the connected socket and sends nothing first -- and the double, which
    does not require registration, still answers such a client."""
    assert is_loopback_host("127.0.0.1") and is_loopback_host("127.255.0.9")
    assert not is_loopback_host("192.168.10.20") and not is_loopback_host("10.0.0.1")
    with running() as (target, endpoint):
        sock = ads_client.connect_to_router("127.0.0.1", endpoint.port)
        try:
            source = source_address_for(sock, "192.168.10.20")
            assert source == AmsAddr("127.0.0.1.1.1", PRODUCT_AMS_PORT)
            assert source == network_source_address(sock)
            connection = AdsConnection(sock, source=source, target=AmsAddr(TARGET_NET_ID, TARGET_ADS_PORT))
            assert connection.read_state() == (ADSSTATE_RUN, 0)
        finally:
            sock.close()
        # No registration was consumed: the next registering client is
        # still handed the first assigned port.
        with open_ads_connection(registered(SIM), router_port=endpoint.port) as registered_one:
            assert registered_one.source.port == 32768
        assert target.ads_state == ADSSTATE_RUN


def test_client_the_network_source_is_the_sockets_own_address_and_not_the_peers(
    data_dir: Path,
) -> None:
    """Drill M08 escaped over 127.0.0.1, where the socket's own address and
    the peer's are the same string. A loopback ALIAS tells them apart: a
    listener on 127.0.0.2 is reached from 127.0.0.1, so a source derived
    from the peer would read 127.0.0.2.1.1 and the right one reads
    127.0.0.1.1.1 -- the address a PLC's static route must name."""
    with silent_listener("127.0.0.2") as endpoint:
        sock = ads_client.connect_to_router("127.0.0.2", endpoint.port)
        try:
            assert str(sock.getpeername()[0]) == "127.0.0.2"
            assert str(sock.getsockname()[0]) == "127.0.0.1"
            assert network_source_address(sock) == AmsAddr("127.0.0.1.1.1", PRODUCT_AMS_PORT)
            assert source_address_for(sock, "192.168.10.20") == AmsAddr(
                "127.0.0.1.1.1", PRODUCT_AMS_PORT
            )
        finally:
            sock.close()


def test_client_a_reply_whose_header_length_disagrees_with_its_bytes_is_a_protocol_error(
    data_dir: Path,
) -> None:
    """The AMS header's own data_length word is honoured too, beyond the
    three framing rules the brief fixes: a reply declaring 36 bytes under
    the AMS/TCP header whose AMS header then says 0 data bytes carries 4
    bytes nobody declared, and that is a protocol error that closes."""
    registration = b"\x00\x10\x08\x00\x00\x00" + _T_NET + b"\x00\x80"
    disagreeing = (
        b"\x00\x00\x24\x00\x00\x00"
        + _T_NET + b"\x00\x80" + _T_NET + _T_PORT
        + b"\x01\x00" + _RESPONSE + b"\x00\x00\x00\x00" + _NO_ERROR + b"\x01\x00\x00\x00"
        + b"\x00\x00\x00\x00"
    )
    with scripted_peer([(8, registration), (38, disagreeing)]) as endpoint:
        with open_ads_connection(registered(SIM), router_port=endpoint.port) as connection:
            with pytest.raises(AdsProtocolError) as mismatch:
                connection.read_device_info()
            assert "declares 0 bytes and carries 4" in str(mismatch.value)
            assert not connection.is_open


def test_client_the_router_port_default_is_read_at_call_time(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`None` resolves to the module constant INSIDE the function, so a
    monkeypatched constant is honoured and no default froze 48898."""
    with running() as (_target, endpoint):
        monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", endpoint.port)
        with open_ads_connection(registered(SIM)) as connection:
            assert connection.read_state() == (ADSSTATE_RUN, 0)
    signature = inspect.signature(open_ads_connection)
    assert list(signature.parameters) == ["target", "router_port"]
    assert signature.parameters["target"].annotation == "AllowlistedTarget"
    assert signature.parameters["router_port"].kind is inspect.Parameter.KEYWORD_ONLY
    assert signature.parameters["router_port"].default is None


# ==========================================================================
# E3 -- preflight: the report as a value
# ==========================================================================


def _valid_report(report: SitlPreflightReport) -> dict[str, Any]:
    """The report as JSON, validated against its generated schema."""
    as_json: dict[str, Any] = report.model_dump(mode="json")
    jsonschema.validate(instance=as_json, schema=_schema("SitlPreflightReport"))
    return as_json


def _step_summary(report: SitlPreflightReport) -> list[tuple[str, str]]:
    return [(step.name, step.status) for step in report.steps]


def test_preflight_is_ok_against_a_running_double(data_dir: Path) -> None:
    with running() as (_target, endpoint):
        report = run_preflight(registered(SIM), router_port=endpoint.port)
    assert report.ok and report.reachable
    assert _step_summary(report) == [
        ("connect", "ok"),
        ("register", "ok"),
        ("device_info", "ok"),
        ("state", "ok"),
    ]
    assert (report.target_id, report.ams_net_id, report.port, report.host) == (
        "sim-1",
        TARGET_NET_ID,
        TARGET_ADS_PORT,
        "127.0.0.1",
    )
    assert report.tcp_port == endpoint.port
    assert (report.source_ams_net_id, report.source_port) == ("127.0.0.1.1.1", 32768)
    assert (report.device_name, report.device_version) == ("SimulatedPLC", "3.1.4024")
    assert (report.ads_state, report.ads_state_name) == (5, "RUN")
    assert report.guidance == ""
    as_json = _valid_report(report)
    assert list(as_json) == [
        "target_id",
        "ams_net_id",
        "port",
        "host",
        "tcp_port",
        "source_ams_net_id",
        "source_port",
        "steps",
        "device_name",
        "device_version",
        "ads_state",
        "ads_state_name",
        "reachable",
        "ok",
        "guidance",
    ]


def test_preflight_is_reachable_but_not_ok_after_write_control_stop(data_dir: Path) -> None:
    with running() as (_target, endpoint):
        with open_ads_connection(registered(SIM), router_port=endpoint.port) as connection:
            connection.write_control(ADSSTATE_STOP)
        report = run_preflight(registered(SIM), router_port=endpoint.port)
    assert report.reachable and not report.ok
    assert _step_summary(report)[-1] == ("state", "ok")
    assert (report.ads_state, report.ads_state_name) == (6, "STOP")
    assert "STOP" in report.guidance and "TwinCAT" in report.guidance
    _valid_report(report)


def test_preflight_connect_fails_on_a_closed_port(data_dir: Path) -> None:
    port = closed_port()
    report = run_preflight(registered(SIM), router_port=port)
    assert not report.reachable and not report.ok
    assert _step_summary(report) == [("connect", "failed")]
    assert report.tcp_port == port
    assert (report.source_ams_net_id, report.source_port) == (None, None)
    assert report.ads_state is None and report.device_name is None
    assert f"Nothing is listening at 127.0.0.1:{port}" in report.guidance
    _valid_report(report)


def test_preflight_register_fails_against_a_silent_listener_over_loopback(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(ads_client, "REQUEST_TIMEOUT_S", SHORT_DEADLINE_S)
    with silent_listener() as endpoint:
        report = run_preflight(registered(SIM), router_port=endpoint.port)
    assert not report.reachable
    assert _step_summary(report) == [("connect", "ok"), ("register", "failed")]
    assert "AMS TCP loopback" in report.guidance and "4024.5" in report.guidance
    _valid_report(report)


def test_preflight_device_info_fails_with_seven_for_a_wrong_net_id_and_six_for_a_wrong_port(
    data_dir: Path,
) -> None:
    with running() as (_target, endpoint):
        machine = run_preflight(
            registered({**SIM, "ams_net_id": "10.11.12.13.1.1"}), router_port=endpoint.port
        )
        port = run_preflight(registered({**SIM, "port": 852}), router_port=endpoint.port)
    assert _step_summary(machine) == [("connect", "ok"), ("register", "ok"), ("device_info", "failed")]
    assert "0x7" in machine.steps[-1].detail
    assert "no route to AMS Net ID 10.11.12.13.1.1" in machine.guidance
    assert not machine.reachable
    assert _step_summary(port) == [("connect", "ok"), ("register", "ok"), ("device_info", "failed")]
    assert "0x6" in port.steps[-1].detail
    assert "port 852" in port.guidance
    _valid_report(machine)
    _valid_report(port)


def test_preflight_over_a_non_loopback_host_skips_register_and_a_timeout_names_the_route(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The network mode, end to end on this machine's own address: no
    registration, the fixed source, and -- against a listener that never
    answers, which is what a PLC with no route back looks like -- the exact
    static route to add, in the guidance."""
    own = own_non_loopback_ipv4()
    if own is None:
        pytest.skip(
            "this runner has no bindable non-loopback IPv4 address; looked through "
            f"socket.getaddrinfo({socket.gethostname()!r}) and found none a listener could bind"
        )
    monkeypatch.setattr(ads_client, "REQUEST_TIMEOUT_S", SHORT_DEADLINE_S)
    with silent_listener(own) as endpoint:
        report = run_preflight(registered({**SIM, "host": own}), router_port=endpoint.port)
    assert _step_summary(report) == [("connect", "ok"), ("register", "skipped"), ("device_info", "failed")]
    assert (report.source_ams_net_id, report.source_port) == (f"{own}.1.1", PRODUCT_AMS_PORT)
    assert f"{own}.1.1" in report.steps[1].detail
    assert f"a static route for AMS Net ID {own}.1.1 at address {own}" in report.guidance
    assert not report.reachable
    _valid_report(report)


def test_preflight_never_raises_for_a_target_failure_and_never_sends_a_write(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every command the pre-flight sends is recorded at the double: only
    ReadDeviceInfo and ReadState, never Write or WriteControl; and a peer
    that closes at once is a failed step, not an exception."""
    with running() as (target, endpoint):
        seen: list[int] = []
        original = target.respond

        def recording(body: bytes) -> bytes:
            seen.append(AmsHeader.unpack(body[:32]).command_id)
            return original(body)

        monkeypatch.setattr(target, "respond", recording)
        report = run_preflight(registered(SIM), router_port=endpoint.port)
        assert report.ok
        assert set(seen) == {0x0001, 0x0004}
        assert target.ads_state == ADSSTATE_RUN

    with scripted_peer([(8, b"")], hold_open=False) as endpoint:
        closed = run_preflight(registered(SIM), router_port=endpoint.port)
    assert not closed.reachable
    assert _step_summary(closed) == [("connect", "ok"), ("register", "failed")]
    assert "closed the connection" in closed.steps[-1].detail
    # The generic sentence for a malformed reply, pinned (the review found
    # it unpinned): it names the address and says what was wrong.
    assert "was not a well-formed AMS frame" in closed.guidance
    assert f"127.0.0.1:{endpoint.port}" in closed.guidance
    _valid_report(closed)


def test_preflight_the_generic_guidance_names_the_code_for_an_ams_error_and_for_an_ads_refusal(
    data_dir: Path,
) -> None:
    """The brief's six sentences cover the six failures it names; the three
    generic ones -- an AMS error other than 0x6 and 0x7, an ADS refusal, a
    malformed reply -- were unpinned until the review said so. A scripted
    peer answers the registration honestly and then refuses two ways."""
    registration = b"\x00\x10\x08\x00\x00\x00" + _T_NET + b"\x00\x80"
    header = _T_NET + b"\x00\x80" + _T_NET + _T_PORT + b"\x01\x00" + _RESPONSE
    ams_error = (
        b"\x00\x00\x20\x00\x00\x00" + header + b"\x00\x00\x00\x00" + b"\x01\x00\x00\x00"
        + b"\x01\x00\x00\x00"
    )
    with scripted_peer([(8, registration), (38, ams_error)]) as endpoint:
        routing = run_preflight(registered(SIM), router_port=endpoint.port)
    assert _step_summary(routing) == [("connect", "ok"), ("register", "ok"), ("device_info", "failed")]
    assert "answered AMS error 0x1" in routing.guidance and "127.0.0.1" in routing.guidance
    _valid_report(routing)

    ads_refusal = (
        b"\x00\x00\x24\x00\x00\x00" + header + b"\x04\x00\x00\x00" + _NO_ERROR
        + b"\x01\x00\x00\x00" + b"\x01\x07\x00\x00"
    )
    with scripted_peer([(8, registration), (38, ads_refusal)]) as endpoint:
        refused = run_preflight(registered(SIM), router_port=endpoint.port)
    assert _step_summary(refused) == [("connect", "ok"), ("register", "ok"), ("device_info", "failed")]
    assert "refused with ADS error 0x701" in refused.guidance and "port 851" in refused.guidance
    _valid_report(refused)


def test_preflight_a_loopback_timeout_after_registration_names_the_route_back_not_the_loopback_setting(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Silence AT the registration step is the loopback setting (the silent-
    listener case above pins that sentence); silence AFTER a successful
    registration cannot be, because the report's own register step just
    proved the loopback works -- the router forwarded the request and
    nothing came back. The review found the first form giving the loopback
    sentence for both."""
    monkeypatch.setattr(ads_client, "REQUEST_TIMEOUT_S", SHORT_DEADLINE_S)
    registration = b"\x00\x10\x08\x00\x00\x00" + _T_NET + b"\x00\x80"
    with scripted_peer([(8, registration), (38, b"")]) as endpoint:
        report = run_preflight(registered(SIM), router_port=endpoint.port)
    assert _step_summary(report) == [("connect", "ok"), ("register", "ok"), ("device_info", "failed")]
    assert "no reply within" in report.steps[-1].detail
    assert "after the router accepted the registration" in report.guidance
    assert "127.0.0.1.1.1" in report.guidance and "static route back" in report.guidance
    assert "loopback is disabled" not in report.guidance
    _valid_report(report)


def test_preflight_takes_the_capability_and_router_port_is_keyword_only() -> None:
    signature = inspect.signature(run_preflight)
    assert list(signature.parameters) == ["target", "router_port"]
    assert signature.parameters["target"].annotation == "AllowlistedTarget"
    assert signature.parameters["router_port"].kind is inspect.Parameter.KEYWORD_ONLY
    assert signature.parameters["router_port"].default is None
    assert signature.return_annotation == "SitlPreflightReport"


# ==========================================================================
# E4 -- routes: the pre-flight path, and the write path's refusals
# ==========================================================================


def _envelope(response: Any) -> dict[str, Any]:
    body: dict[str, Any] = response.json()
    jsonschema.validate(instance=body, schema=ERROR_ENVELOPE_SCHEMA)
    assert body["correlation_id"]
    return body


def _refusal(api: TestClient, path: str, body: dict[str, Any]) -> dict[str, Any]:
    answered = api.post(path, json=body)
    assert answered.status_code == 400, (path, answered.json())
    return _envelope(answered)


def _register(api: TestClient, targets: list[dict[str, Any]]) -> None:
    answered = api.post(CONFIG_PATH, json={"targets": targets})
    assert answered.status_code == 200, answered.json()


def test_routes_the_pre_flight_path_answers_200_for_a_reachable_and_an_unreachable_target_alike(
    api: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _register(api, [SIM])
    with running() as (_target, endpoint):
        monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", endpoint.port)
        reachable = api.post(PREFLIGHT_PATH, json={"target_id": "sim-1"})
        assert reachable.status_code == 200, reachable.json()
        report = reachable.json()
        jsonschema.validate(instance=report, schema=_schema("SitlPreflightReport"))
        assert report["ok"] is True and report["reachable"] is True
        assert report["tcp_port"] == endpoint.port
        assert report["ads_state_name"] == "RUN"

    monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", closed_port())
    unreachable = api.post(PREFLIGHT_PATH, json={"target_id": "sim-1"})
    assert unreachable.status_code == 200, "an unreachable target is the report's content"
    report = unreachable.json()
    jsonschema.validate(instance=report, schema=_schema("SitlPreflightReport"))
    assert report["ok"] is False and report["reachable"] is False
    assert [s["name"] for s in report["steps"]] == ["connect"]


def test_routes_the_pre_flight_path_refuses_with_the_guards_two_codes_and_no_other(
    api: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", closed_port())
    empty = _refusal(api, PREFLIGHT_PATH, {"target_id": "sim-1"})
    assert empty["code"] == ERR_SITL_NO_TARGET_REGISTERED and empty["detail"] is None

    _register(api, [SIM])
    unknown = _refusal(api, PREFLIGHT_PATH, {"target_id": "plant-plc"})
    assert unknown["code"] == ERR_SITL_TARGET_NOT_REGISTERED and unknown["detail"] is None

    for bad in ({"target_id": "sim-1", "whatever": True}, {}, {"target_id": ""}, [1]):
        refused = api.post(PREFLIGHT_PATH, json=bad)
        assert refused.status_code == 422, bad
        assert _envelope(refused)["code"] == ERR_REQUEST_VALIDATION

    anonymous = TestClient(app)
    assert anonymous.post(PREFLIGHT_PATH, json={"target_id": "sim-1"}).status_code == 401
    assert api.get(PREFLIGHT_PATH).status_code == 405


def test_routes_both_write_paths_refuse_in_the_fixed_order_with_the_report_in_detail(
    api: TestClient, indexed: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Guard first, then not reachable, then not in RUN, then nothing to hand
    it to -- one code per situation, read from the `ErrorEnvelope`.

    **Re-aimed at `P16-F` (`0138` decision 4), not weakened.** The two write
    paths stopped agreeing here: a staged deploy ACCEPTS a reachable target
    whose runtime is stopped or not yet activated, because waiting for the
    engineer to activate it is the whole job, so `ERR_SITL_TARGET_NOT_RUNNING`
    and `ERR_SITL_NO_EXECUTOR` left that route. The deploy leg below therefore
    stops at `UNREACHABLE`, and the `200` it now answers instead is pinned in
    `test_sitl_deploy.py` -- which is where it can honestly be pinned, because
    it needs the lifespan worker and this module's per-test data directory
    cannot have one (the job store latches its initialisation while its path
    re-resolves).

    **Re-aimed again at `P16-G` (`0144` decision 8 row 1), not weakened.**
    The run leg's third refusal has gone the same way the deploy's two did,
    and for the same kind of reason: it said the target was fine and this
    version had nothing to hand it to, and the run executor is what it was
    waiting for. The run leg now stops at NOT_RUNNING, which it still
    refuses because a run drives a program that has to be executing, and
    the `202` it answers instead is pinned in `test_sitl_run_route.py`.
    """
    assert (ERR_SITL_TARGET_UNREACHABLE, ERR_SITL_TARGET_NOT_RUNNING) == (
        "ERR_SITL_TARGET_UNREACHABLE",
        "ERR_SITL_TARGET_NOT_RUNNING",
    )
    monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", closed_port())

    # Guard first: with nothing registered the network is never touched.
    for path, body in ((DEPLOY_PATH, DEPLOY_BODY), (RUN_PATH, RUN_BODY)):
        assert _refusal(api, path, body)["code"] == ERR_SITL_NO_TARGET_REGISTERED
    _register(api, [SIM])
    for path, body in ((DEPLOY_PATH, DEPLOY_BODY), (RUN_PATH, RUN_BODY)):
        unknown = _refusal(api, path, {**body, "target_id": "plant-plc"})
        assert unknown["code"] == ERR_SITL_TARGET_NOT_REGISTERED

    # Not reachable: the report is the detail.
    for path, body in ((DEPLOY_PATH, DEPLOY_BODY), (RUN_PATH, RUN_BODY)):
        unreachable = _refusal(api, path, body)
        assert unreachable["code"] == ERR_SITL_TARGET_UNREACHABLE, path
        assert "'sim-1'" in unreachable["message"]
        jsonschema.validate(instance=unreachable["detail"], schema=_schema("SitlPreflightReport"))
        assert unreachable["detail"]["reachable"] is False

    with running() as (_target, endpoint):
        monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", endpoint.port)
        # Not in RUN: stopped over the wire, the report is the detail. The RUN
        # path only -- the deploy accepts this target and answers a job.
        with open_ads_connection(registered(SIM), router_port=endpoint.port) as connection:
            connection.write_control(ADSSTATE_STOP)
        stopped = _refusal(api, RUN_PATH, RUN_BODY)
        assert stopped["code"] == ERR_SITL_TARGET_NOT_RUNNING
        assert "STOP" in stopped["message"]
        jsonschema.validate(instance=stopped["detail"], schema=_schema("SitlPreflightReport"))
        assert stopped["detail"]["reachable"] is True and stopped["detail"]["ads_state"] == 6

        # A reachable, RUNNING target is no longer refused by either write
        # path: `P16-F` replaced the deploy's third refusal with the deploy
        # and `P16-G` replaced the run's with the run, so both answer a job.
        # **That cannot honestly be asserted here**, and the reason is this
        # module's own wiring rather than a gap: every test in it redirects
        # `AUTOMATIONAI_DATA_DIR` per test and points the route module at a
        # FRESH `JobStore`, which never gets the queue columns the executor
        # applies at `start()` -- so a row write raises `no such column:
        # task_name` before anything about the route is proven. Measured, not
        # assumed: the first draft of this edit asserted the `202` here and
        # failed exactly that way. The `202` and its leasable row are pinned
        # in `test_sitl_deploy.py` and `test_sitl_run_route.py`, which run
        # against the session store with the lifespan worker; what this test
        # owns is the ORDER of the refusals above it, and it still owns it.


def test_routes_no_job_row_is_created_by_the_pre_flight_or_the_run_path(
    api: TestClient, data_dir: Path, indexed: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**Restricted at `P16-F` (`0138` decision 4), not weakened.** It named
    three routes; two of them still create no row and are still pinned here.
    The third now creates exactly one, on purpose, and that assertion lives in
    `test_sitl_deploy.py` -- it cannot honestly live here, because this test
    runs under a per-test data-directory redirect with a FRESH job store and
    the deploy's `200` path needs the lifespan worker against the session
    store (the job store latches its initialisation while its `db_path`
    re-resolves on every call). The deploy is exercised below as far as it
    goes without writing a row: refused by the pre-flight.

    **Restricted again at `P16-G` (`0144`), and for the same reason.** The
    run route now writes a row too, so what is pinned here is the run path
    REFUSED -- unreachable, at both ends of the block below -- and the row it
    writes when it is not refused is counted in `test_sitl_deploy.py` and
    `test_sitl_run_route.py`. `POST /sitl/preflight` still creates no row
    under any circumstances, which is the half of this test that never moved.
    """
    fresh = JobStore(db_path=str(data_dir / "jobs.db"))
    assert fresh.get_job("job-00000000") is None
    monkeypatch.setattr(sitl_route, "job_store", fresh)
    _register(api, [SIM])

    def files() -> list[str]:
        # The store's own WAL sidecars come and go with sqlite's checkpoints
        # and are nothing the routes wrote; every other name is compared.
        sidecars = {"jobs.db-wal", "jobs.db-shm"}
        return sorted(p.name for p in data_dir.iterdir() if p.name not in sidecars)

    before = files()
    config_before = (data_dir / "sitl-config.json").read_bytes()

    with running() as (_target, endpoint):
        monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", endpoint.port)
        assert api.post(PREFLIGHT_PATH, json={"target_id": "sim-1"}).status_code == 200
    monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", closed_port())
    assert _refusal(api, DEPLOY_PATH, DEPLOY_BODY)["code"] == ERR_SITL_TARGET_UNREACHABLE
    assert _refusal(api, RUN_PATH, RUN_BODY)["code"] == ERR_SITL_TARGET_UNREACHABLE

    with closing(sqlite3.connect(fresh.db_path)) as conn:
        assert conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] == 0
    assert files() == before == ["jobs.db", "sitl-config.json"]
    assert (data_dir / "sitl-config.json").read_bytes() == config_before


# ==========================================================================
# E8 -- hygiene: the structural absences, and the pinned positives
# ==========================================================================

#: Composed rather than written out, so this module cannot match itself.
ANY_ADDRESS = ".".join(["0"] * 4)
ROUTE_PORT = str(48000 + 899)
ENV_NAME = "AUTOMATIONAI" + "_ADS"
DGRAM = "SOCK_" + "DGRAM"

#: The interlock's own no-auto-discovery pattern, character for character.
DISCOVERY_FORM = re.compile(r"(add_route_to_plc|broadcast|discover|scan)[a-z_]*\(")

SEAM_NAMES = ("open_ads_connection", "run_preflight", "connect_to_router")


def _product_sources() -> list[Path]:
    return sorted(BACKEND_APP.rglob("*.py"))


def test_hygiene_no_udp_socket_no_route_port_no_env_name_and_no_any_address_under_the_product() -> None:
    """`0136` decision 3: the product never speaks the route-adding protocol,
    and no environment name or wildcard bind exists anywhere under it."""
    forbidden = (DGRAM, ROUTE_PORT, ENV_NAME, ANY_ADDRESS)
    hits = [
        f"{module.relative_to(REPO_ROOT)}:{number}: {token}"
        for module in _product_sources()
        for number, line in enumerate(module.read_text(encoding="utf-8").splitlines(), 1)
        for token in forbidden
        if token in line
    ]
    assert hits == []


def test_hygiene_no_code_shaped_discovery_or_route_adding_form_under_the_package() -> None:
    """The interlock pin's pattern, over the package that now holds three
    more modules; and no identifier in them begins with the tokens."""
    hits = [
        f"{module.relative_to(REPO_ROOT)}:{number}"
        for module in sorted(SITL_PACKAGE.rglob("*.py"))
        for number, line in enumerate(module.read_text(encoding="utf-8").splitlines(), 1)
        if DISCOVERY_FORM.search(line)
    ]
    assert hits == []
    forbidden_prefixes = ("scan", "discover", "broadcast", "add_route")
    named: list[str] = []
    for module in NEW_MODULES:
        for node in ast.walk(ast.parse(module.read_text(encoding="utf-8"))):
            name = getattr(node, "name", None) or getattr(node, "id", None) or getattr(node, "attr", None)
            if isinstance(name, str) and name.lower().startswith(forbidden_prefixes):
                named.append(f"{module.name}: {name}")
    assert named == []


def _called_name(call: ast.Call) -> str | None:
    callee = call.func
    if isinstance(callee, ast.Name):
        return callee.id
    if isinstance(callee, ast.Attribute):
        return callee.attr
    return None


def _calls_to(tree: ast.AST, names: tuple[str, ...]) -> list[tuple[ast.Call, list[ast.expr]]]:
    """Every call of one of `names`, direct or through `run_in_threadpool`
    (which is how a route calls a blocking function), with the positional
    arguments that reach the named function."""
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        called = _called_name(node)
        if called in names:
            found.append((node, list(node.args)))
        elif called == "run_in_threadpool" and node.args:
            first = node.args[0]
            if isinstance(first, ast.Name) and first.id in names:
                found.append((node, list(node.args[1:])))
    return found


def test_hygiene_no_product_call_passes_router_port_and_the_seam_is_a_bare_pass_through() -> None:
    """`0136` decision 3, by AST: outside the two modules that define the
    seam, no call to an entry point -- direct, or through the thread pool
    as the routes call it -- names `router_port` or supplies a second
    argument; inside them, the only value ever passed as `router_port` is
    the bare name `router_port` -- a pass-through, never a literal, a
    constant or a lookup. And the pin is not vacuous: five product calls
    reach the seam, and every one of them is counted.

    **Amended at `P16-F` from three to five, not weakened** (`0138`). The
    three were the three routes calling `run_preflight` once each. The
    staged deploy's task adds two: its watch calls `run_preflight` from one
    site on every poll, and its probe opens the one connection that
    release's job is allowed to open. Neither passes `router_port`, which is
    what this pin is for; the count moved because the product grew a caller,
    and it is stated exactly so that a caller ARRIVING unnoticed still fails
    here.

    **Amended again at `P16-G` from five to six, not weakened** (`0144`
    decision 8 row 7). The run executor opens ONE connection for a whole
    batch -- not one per case, and nothing pools -- so it adds exactly one
    call, and a second `open_ads_connection` appearing in that module would
    fail here by count before anyone noticed it by reading."""
    offences: list[str] = []
    product_calls = 0
    for module in _product_sources():
        tree = ast.parse(module.read_text(encoding="utf-8"))
        inside_seam = module in SEAM_MODULES
        for call, positional in _calls_to(tree, SEAM_NAMES):
            keyword = next((k for k in call.keywords if k.arg == "router_port"), None)
            second = positional[1] if len(positional) > 1 else None
            if not inside_seam:
                if keyword is not None or second is not None:
                    offences.append(f"{module.relative_to(REPO_ROOT)}:{call.lineno}")
                product_calls += 1
                continue
            for value in (keyword.value if keyword is not None else None, second):
                if value is not None and not (isinstance(value, ast.Name) and value.id == "router_port"):
                    offences.append(f"{module.relative_to(REPO_ROOT)}:{call.lineno}: {ast.dump(value)}")
    assert offences == []
    assert product_calls == 6, (
        "three routes call run_preflight once each, the staged deploy's task "
        "calls it once and opens one connection (P16-F), and the run task "
        "opens one connection for the whole batch (P16-G)"
    )


def test_hygiene_the_three_modules_read_no_environment_and_import_stdlib_and_the_package_only() -> None:
    allowed = {
        "__future__",
        "backend",
        "collections",
        "contextlib",
        "dataclasses",
        "ipaddress",
        "pydantic",
        "re",
        "socket",
        "struct",
        "time",
        "typing",
    }
    env_tokens = ("os." + "environ", "get" + "env(", "import " + "os")
    for module in NEW_MODULES:
        source = module.read_text(encoding="utf-8")
        assert not any(token in source for token in env_tokens), module.name
        imported: set[str] = set()
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                imported.add(node.module.split(".")[0])
        assert imported <= allowed, (module.name, sorted(imported - allowed))
        forms = ("from backend.tools", "import backend.tools")
        assert not any(line.lstrip().startswith(forms) for line in source.splitlines()), module.name


def test_hygiene_every_socket_the_product_opens_carries_a_deadline() -> None:
    """One opener in the three modules, `socket.create_connection` with a
    `timeout=` keyword, followed by `settimeout` -- so every product socket
    is bounded at connect and on every read."""
    openers: list[str] = []
    for module in NEW_MODULES:
        tree = ast.parse(module.read_text(encoding="utf-8"))
        for call, _positional in _calls_to(tree, ("socket", "create_connection")):
            callee = call.func
            if isinstance(callee, ast.Attribute) and isinstance(callee.value, ast.Name) and callee.value.id == "socket":
                # The VALUE, not the keyword's presence: timeout=None would
                # have passed a presence check (the review found that).
                timeout = next((k.value for k in call.keywords if k.arg == "timeout"), None)
                bound = isinstance(timeout, ast.Name) and timeout.id == "CONNECT_TIMEOUT_S"
                openers.append(f"{module.name}:{call.lineno}:{callee.attr}:{bound}")
    # The needles are composed so this module's own socket pin below cannot
    # match these lines.
    connector = "socket." + "create_connection("
    raw_opener = "socket." + "socket("
    expected_line = _line_of(connector, SITL_PACKAGE / "ads_client.py")
    assert openers == [f"ads_client.py:{expected_line}:create_connection:True"]
    client_source = (SITL_PACKAGE / "ads_client.py").read_text(encoding="utf-8")
    assert "sock.settimeout(REQUEST_TIMEOUT_S)" in client_source
    assert raw_opener not in client_source
    # And no way to clear a deadline once set: a blocking-mode switch or a
    # None timeout anywhere in the module fails here.
    assert "setblocking(" not in client_source
    assert "settimeout(None" not in client_source


def _line_of(needle: str, path: Path) -> int:
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if needle in line:
            return number
    raise AssertionError(f"{needle!r} not in {path.name}")


def test_hygiene_the_three_new_modules_and_this_one_are_pure_ascii_with_no_lone_cr() -> None:
    """Pure ASCII, and line endings that are CONSISTENT: all LF or all CRLF,
    never a mixed file and never a lone CR. Not "LF": the stored form is
    LF, but what a checkout holds is the checkout's doing (brief F15), and
    a windows-latest runner under autocrlf writes CRLF. The first form of
    this pin asserted no CR byte at all and went red on exactly that leg
    with every other test green; the second form, no lone CR, let a mixed
    file through in the drill (M33), so the consistency check was added."""
    for path in (*NEW_MODULES, SELF):
        raw = path.read_bytes()
        cr, crlf, lf = raw.count(b"\r"), raw.count(b"\r\n"), raw.count(b"\n")
        assert cr == crlf and cr in (0, lf), path.name
        assert all(byte < 128 for byte in raw), path.name


def test_hygiene_this_module_opens_a_socket_only_inside_the_deadline_bearing_helper() -> None:
    """Every socket here is created in `_listener`, which sets the deadline."""
    source = SELF.read_text(encoding="utf-8")
    tree = ast.parse(source)
    helper = next(
        node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == "_listener"
    )
    assert helper.end_lineno is not None
    inside = range(helper.lineno, helper.end_lineno + 1)
    module = "socket"
    openers = (module + ".socket(", module + ".create_connection(")
    hits = [
        f"{number}: {line.strip()}"
        for number, line in enumerate(source.splitlines(), 1)
        if any(opener in line for opener in openers) and number not in inside
    ]
    assert hits == []
    assert SOCKET_DEADLINE_S > 0 and SHORT_DEADLINE_S > 0


def test_hygiene_the_five_groups_partition_this_module_exactly() -> None:
    """E10 by collection, not by counting: each `-k` group as a set of node
    ids, no test in two groups, none in none, the union the whole module."""
    groups = ("wire", "client_", "preflight", "routes", "hygiene")

    def collect(expression: str | None) -> set[str]:
        command = [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", str(SELF)]
        if expression is not None:
            command += ["-k", expression]
        completed = subprocess.run(command, cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=120)
        assert completed.returncode == 0, completed.stdout + completed.stderr
        return {line.strip() for line in completed.stdout.splitlines() if "::" in line}

    # Six collections, run side by side: each imports the application, and
    # in series they would be the slowest thing in this module.
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = {group: pool.submit(collect, group) for group in groups}
        whole = pool.submit(collect, None)
        everything = whole.result()
        collected = {group: future.result() for group, future in futures.items()}
    for first in groups:
        for second in groups:
            if first < second:
                assert collected[first].isdisjoint(collected[second]), (first, second)
    union = set().union(*collected.values())
    assert union == everything, sorted(everything ^ union)
    assert all(collected[group] for group in groups)
