"""The simulated ADS target over the wire (`0134`; block `P16-C`).

Five groups, each the brief's exit criteria select by `-k`:

- ``frames`` (E2) -- every supported request and response pinned byte for
  byte against a hand-assembled literal, and since `P16-D` (`0136` decision
  3) the port-registration handshake with them. The literals in the FRAMES
  section are written out octet by octet from the brief's *The shapes* table
  and use **no constant and no packer from the package**: that is the whole
  point, so the framing is checked against the record rather than against
  the code that produced it.
- ``loopback`` (E3) -- a raw-socket client, written here because no product
  client existed when this module was written (the product's own is
  `backend/app/sitl/ads_client.py` since `P16-D`, and it is tested against
  this double in `test_sitl_ads_client.py`), round-trips against a live
  target: device info, state, a handle by name, symbol info by name, a
  typed read and write for every one of the ten PLC types, release, two
  clients at once -- and, since `P16-D`, a registered and an unregistered
  client alike, a port close, and the reserved words that close a
  connection.
- ``refusals`` (E4) -- every refusal read from the wire, in the right
  channel: routing errors in the AMS header, device errors in `Result`.
- ``scan`` (E5) -- the `RUN`-gated cycle, the logic callback, the two
  `PlcTaskSystemInfo` symbols, WriteControl's observable effect, and
  free-run starting and stopping cleanly.
- ``hygiene`` (E6, E7, E9) -- the structural absences: loopback-only by
  construction, no discovery form, no import of `backend.tools` from the
  product or the installer, no ADS library, no wall clock on the request
  path, and no socket in this module outside the deadline-bearing client.

**Deadline discipline** (brief F6). No test-timeout plugin is pinned, so a
socket that blocked would hang a CI leg until the runner killed it. Every
socket here is opened by `RawAdsClient` and carries `SOCKET_DEADLINE_S`;
every wait on a free-running counter is a bounded poll; `serve()`'s own
startup wait has its own deadline. `test_hygiene_this_module_opens_a_socket
_only_inside_the_deadline_bearing_client` pins the first of those.

These tests are **synchronous**. The target runs its asyncio loop on its own
thread precisely so they can be, which is why no `pytest.mark.anyio` appears
here (brief F7).
"""

import ast
import inspect
import re
import socket
import struct
import subprocess
import sys
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest

from backend.tools.ads_simulator import __main__ as cli
from backend.tools.ads_simulator.protocol import (
    ADS_ERR_INVALID_INDEX_GROUP,
    ADS_ERR_INVALID_PARAMETER_VALUES,
    ADS_ERR_NONE,
    ADS_ERR_NOT_PERMITTED,
    ADS_ERR_PARAMETER_SIZE,
    ADS_ERR_SERVICE_NOT_SUPPORTED,
    ADS_ERR_SYMBOL_NOT_FOUND,
    ADSSTATE_RUN,
    ADSSTATE_STOP,
    AMS_ERR_NONE,
    AMS_ERR_TARGET_MACHINE_NOT_FOUND,
    AMS_ERR_TARGET_PORT_NOT_FOUND,
    AMS_ERR_UNKNOWN_COMMAND_ID,
    AMS_HEADER_BYTES,
    AMS_TCP_HEADER_BYTES,
    AMS_TCP_PORT_CLOSE,
    AMS_TCP_PORT_CONNECT,
    CMD_ADD_DEVICE_NOTIFICATION,
    CMD_DELETE_DEVICE_NOTIFICATION,
    CMD_DEVICE_NOTIFICATION,
    CMD_READ,
    CMD_READ_DEVICE_INFO,
    CMD_READ_STATE,
    CMD_READ_WRITE,
    CMD_WRITE,
    CMD_WRITE_CONTROL,
    FIRST_ASSIGNED_PORT,
    IG_SYM_HANDLE_BY_NAME,
    IG_SYM_INFO_BY_NAME_EX,
    IG_SYM_RELEASE_HANDLE,
    IG_SYM_VALUE_BY_HANDLE,
    IG_SYM_VALUE_BY_NAME_RESERVED,
    MAX_FRAME_BYTES,
    AmsHeader,
    AmsNetIdError,
    format_ams_net_id,
    parse_ams_net_id,
)
from backend.tools.ads_simulator.server import (
    BIND_HOST,
    CYCLE_COUNT_SYMBOL,
    CYCLE_TIME_SYMBOL,
    HUNDRED_NS_PER_MS,
    Endpoint,
    Scan,
    SimulatedAdsTarget,
)
from backend.tools.ads_simulator.symbols import (
    BOOL,
    BYTE,
    DINT,
    INT,
    LINT,
    LREAL,
    REAL,
    UDINT,
    UINT,
    PlcType,
    SymbolTable,
    string_type,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
PACKAGE = REPO_ROOT / "backend" / "tools" / "ads_simulator"
PRODUCT = REPO_ROOT / "backend" / "app"
INSTALLER = REPO_ROOT / "installer"
SELF = Path(__file__).resolve()

#: Every socket in this module carries this deadline. Nothing here may block
#: a CI leg (brief F6).
SOCKET_DEADLINE_S = 5.0

#: A bounded poll's ceiling, for the one test that waits on wall time.
POLL_DEADLINE_S = 5.0

#: How long a cycle driven from another thread may take before the test
#: calls it a deadlock rather than waiting for the runner to kill the job.
CYCLE_DEADLINE_S = 5.0

TARGET_NET_ID = "127.0.0.1.1.1"
TARGET_ADS_PORT = 851
CLIENT_NET_ID = "10.0.0.1.1.1"
CLIENT_ADS_PORT = 33000


# --------------------------------------------------------------------------
# The raw client -- the ONLY place this module opens a socket
# --------------------------------------------------------------------------


class RawAdsClient:
    """A raw AMS/TCP client, written here because no product client exists
    yet -- `P16-D` builds that one, and what it should be built on is
    `P16-D`'s record, not this fixture's.

    Every socket it opens carries `SOCKET_DEADLINE_S`. It is the only place
    in this module that opens one, and a grep pin says so.
    """

    def __init__(
        self,
        endpoint: Endpoint,
        source_net_id: str = CLIENT_NET_ID,
        source_port: int = CLIENT_ADS_PORT,
    ) -> None:
        self._socket = socket.create_connection(
            (endpoint.host, endpoint.port), timeout=SOCKET_DEADLINE_S
        )
        self._socket.settimeout(SOCKET_DEADLINE_S)
        self._source_net_id = parse_ams_net_id(source_net_id)
        self._source_port = source_port

    def __enter__(self) -> "RawAdsClient":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()

    def close(self) -> None:
        self._socket.close()

    # -- raw bytes --------------------------------------------------------

    def send_bytes(self, raw: bytes) -> None:
        self._socket.sendall(raw)

    def receive_exactly(self, count: int) -> bytes:
        chunks = []
        remaining = count
        while remaining > 0:
            chunk = self._socket.recv(remaining)
            if not chunk:
                raise ConnectionAbortedError("the target closed the connection early")
            chunks.append(chunk)
            remaining -= len(chunk)
        return b"".join(chunks)

    def receive_frame_bytes(self) -> bytes:
        """One whole frame, AMS/TCP header included, exactly as it arrived."""
        head = self.receive_exactly(AMS_TCP_HEADER_BYTES)
        return head + self.receive_exactly(int.from_bytes(head[2:6], "little"))

    def closed_by_peer(self) -> bool:
        """True once the target has closed this connection."""
        try:
            return self._socket.recv(1) == b""
        except OSError:
            return False

    # -- framed requests --------------------------------------------------

    def request(
        self,
        command_id: int,
        data: bytes = b"",
        target_net_id: str = TARGET_NET_ID,
        target_port: int = TARGET_ADS_PORT,
        invoke_id: int = 1,
    ) -> tuple[AmsHeader, bytes]:
        """Send one request, read one response. Returns header and payload."""
        header = (
            parse_ams_net_id(target_net_id)
            + struct.pack("<H", target_port)
            + self._source_net_id
            + struct.pack("<H", self._source_port)
            + struct.pack("<HHIII", command_id, 0x0004, len(data), 0, invoke_id)
        )
        self.send_bytes(
            struct.pack("<HI", 0, AMS_HEADER_BYTES + len(data)) + header + data
        )
        raw = self.receive_frame_bytes()
        body = raw[AMS_TCP_HEADER_BYTES:]
        return AmsHeader.unpack(body[:AMS_HEADER_BYTES]), body[AMS_HEADER_BYTES:]


@contextmanager
def running(
    symbols: SymbolTable | None = None,
    logic: Any = None,
    cycle_time_ms: int = 10,
) -> Iterator[tuple[SimulatedAdsTarget, Endpoint]]:
    """A live target on an ephemeral loopback port, stopped on the way out."""
    target = SimulatedAdsTarget(
        TARGET_NET_ID,
        TARGET_ADS_PORT,
        symbols=symbols,
        logic=logic,
        cycle_time_ms=cycle_time_ms,
    )
    with target.serve() as endpoint:
        yield target, endpoint


def table_with(*declarations: tuple[str, Any, Any]) -> SymbolTable:
    table = SymbolTable()
    for name, plc_type, initial in declarations:
        table.add(name, plc_type, initial)
    return table


def indexed(group: int, offset: int, length: int, data: bytes = b"") -> bytes:
    """A Read or Write payload: group, offset, length, then any data."""
    return struct.pack("<III", group, offset, length) + data


def read_write(group: int, offset: int, read_length: int, written: bytes) -> bytes:
    """A ReadWrite payload: group, offset, read length, write length, data."""
    return struct.pack("<IIII", group, offset, read_length, len(written)) + written


def wire_name(name: str) -> bytes:
    return name.encode("windows-1252") + b"\x00"


def result_of(payload: bytes) -> int:
    """The leading `Result` word, which every response carries first."""
    return int(struct.unpack("<I", payload[:4])[0])


def acquire_handle(client: RawAdsClient, name: str) -> int:
    header, payload = client.request(
        CMD_READ_WRITE, read_write(IG_SYM_HANDLE_BY_NAME, 0, 4, wire_name(name))
    )
    assert header.error_code == AMS_ERR_NONE
    assert result_of(payload) == ADS_ERR_NONE
    return int(struct.unpack("<I", payload[8:12])[0])


def read_handle(client: RawAdsClient, handle: int, length: int) -> tuple[AmsHeader, bytes]:
    return client.request(CMD_READ, indexed(IG_SYM_VALUE_BY_HANDLE, handle, length))


def write_handle(client: RawAdsClient, handle: int, raw: bytes) -> tuple[AmsHeader, bytes]:
    return client.request(
        CMD_WRITE, indexed(IG_SYM_VALUE_BY_HANDLE, handle, len(raw), raw)
    )


def package_sources() -> list[Path]:
    return sorted(PACKAGE.rglob("*.py"))


# ==========================================================================
# E2 -- frames: hand-assembled literals, octet by octet
#
# Nothing below this banner and above the next one uses a constant or a
# packer from the package. Each literal is written out from the brief's
# *The shapes* table, so a change in the code that framed a response is a
# failure here rather than a self-consistent pair.
# ==========================================================================

_T_NET = b"\x7f\x00\x00\x01\x01\x01"  # 127.0.0.1.1.1
_T_PORT = b"\x53\x03"  # 851
_C_NET = b"\x0a\x00\x00\x01\x01\x01"  # 10.0.0.1.1.1
_C_PORT = b"\xe8\x80"  # 33000
_INVOKE = b"\x44\x33\x22\x11"  # 0x11223344
_REQUEST = b"\x04\x00"  # state flags: request
_RESPONSE = b"\x05\x00"  # state flags: request | 0x0001
_NO_ERROR = b"\x00\x00\x00\x00"

#: The symbol the frames tests address, and the value it starts at.
FRAMES_SYMBOL = "MAIN.nCount"
FRAMES_INITIAL = 0x0A0B0C0D
#: The first handle a fresh table hands out.
FRAMES_HANDLE = b"\x10\x27\x00\x00"  # 10000

# -- ReadDeviceInfo, command 0x0001 ----------------------------------------

READ_DEVICE_INFO_REQUEST = (
    b"\x00\x00\x20\x00\x00\x00"
    + _T_NET
    + _T_PORT
    + _C_NET
    + _C_PORT
    + b"\x01\x00"
    + _REQUEST
    + b"\x00\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
)
READ_DEVICE_INFO_RESPONSE = (
    b"\x00\x00\x38\x00\x00\x00"
    + _C_NET
    + _C_PORT
    + _T_NET
    + _T_PORT
    + b"\x01\x00"
    + _RESPONSE
    + b"\x18\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
    + b"\x00\x00\x00\x00"
    + b"\x03"
    + b"\x01"
    + b"\xb8\x0f"
    + b"SimulatedPLC\x00\x00\x00\x00"
)

# -- ReadState, command 0x0004 ---------------------------------------------

READ_STATE_REQUEST = (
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
READ_STATE_RESPONSE_RUN = (
    b"\x00\x00\x28\x00\x00\x00"
    + _C_NET
    + _C_PORT
    + _T_NET
    + _T_PORT
    + b"\x04\x00"
    + _RESPONSE
    + b"\x08\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
    + b"\x00\x00\x00\x00"
    + b"\x05\x00"
    + b"\x00\x00"
)

# -- WriteControl, command 0x0005 ------------------------------------------

WRITE_CONTROL_STOP_REQUEST = (
    b"\x00\x00\x28\x00\x00\x00"
    + _T_NET
    + _T_PORT
    + _C_NET
    + _C_PORT
    + b"\x05\x00"
    + _REQUEST
    + b"\x08\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
    + b"\x06\x00"
    + b"\x00\x00"
    + b"\x00\x00\x00\x00"
)
WRITE_CONTROL_STOP_RESPONSE = (
    b"\x00\x00\x24\x00\x00\x00"
    + _C_NET
    + _C_PORT
    + _T_NET
    + _T_PORT
    + b"\x05\x00"
    + _RESPONSE
    + b"\x04\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
    + b"\x00\x00\x00\x00"
)

# -- ReadWrite, command 0x0009: handle by name (0xF003) --------------------

HANDLE_BY_NAME_REQUEST = (
    b"\x00\x00\x3c\x00\x00\x00"
    + _T_NET
    + _T_PORT
    + _C_NET
    + _C_PORT
    + b"\x09\x00"
    + _REQUEST
    + b"\x1c\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
    + b"\x03\xf0\x00\x00"
    + b"\x00\x00\x00\x00"
    + b"\x04\x00\x00\x00"
    + b"\x0c\x00\x00\x00"
    + b"MAIN.nCount\x00"
)
HANDLE_BY_NAME_RESPONSE = (
    b"\x00\x00\x2c\x00\x00\x00"
    + _C_NET
    + _C_PORT
    + _T_NET
    + _T_PORT
    + b"\x09\x00"
    + _RESPONSE
    + b"\x0c\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
    + b"\x00\x00\x00\x00"
    + b"\x04\x00\x00\x00"
    + FRAMES_HANDLE
)

# -- ReadWrite, command 0x0009: symbol info by name (0xF009) ---------------
#
# entryLength = 30 + len("MAIN.nCount") + len("UDINT") + len("") + 3
#             = 30 + 11 + 5 + 0 + 3 = 49 = 0x31.

SYMBOL_ENTRY = (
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
INFO_BY_NAME_REQUEST = (
    b"\x00\x00\x3c\x00\x00\x00"
    + _T_NET
    + _T_PORT
    + _C_NET
    + _C_PORT
    + b"\x09\x00"
    + _REQUEST
    + b"\x1c\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
    + b"\x09\xf0\x00\x00"
    + b"\x00\x00\x00\x00"
    + b"\x00\x04\x00\x00"
    + b"\x0c\x00\x00\x00"
    + b"MAIN.nCount\x00"
)
INFO_BY_NAME_RESPONSE = (
    b"\x00\x00\x59\x00\x00\x00"
    + _C_NET
    + _C_PORT
    + _T_NET
    + _T_PORT
    + b"\x09\x00"
    + _RESPONSE
    + b"\x39\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
    + b"\x00\x00\x00\x00"
    + b"\x31\x00\x00\x00"
    + SYMBOL_ENTRY
)

# -- Read, command 0x0002: value by handle (0xF005) ------------------------

READ_BY_HANDLE_REQUEST = (
    b"\x00\x00\x2c\x00\x00\x00"
    + _T_NET
    + _T_PORT
    + _C_NET
    + _C_PORT
    + b"\x02\x00"
    + _REQUEST
    + b"\x0c\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
    + b"\x05\xf0\x00\x00"
    + FRAMES_HANDLE
    + b"\x04\x00\x00\x00"
)
READ_BY_HANDLE_RESPONSE = (
    b"\x00\x00\x2c\x00\x00\x00"
    + _C_NET
    + _C_PORT
    + _T_NET
    + _T_PORT
    + b"\x02\x00"
    + _RESPONSE
    + b"\x0c\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
    + b"\x00\x00\x00\x00"
    + b"\x04\x00\x00\x00"
    + b"\x0d\x0c\x0b\x0a"
)

# -- Write, command 0x0003: value by handle (0xF005) -----------------------

WRITE_BY_HANDLE_REQUEST = (
    b"\x00\x00\x30\x00\x00\x00"
    + _T_NET
    + _T_PORT
    + _C_NET
    + _C_PORT
    + b"\x03\x00"
    + _REQUEST
    + b"\x10\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
    + b"\x05\xf0\x00\x00"
    + FRAMES_HANDLE
    + b"\x04\x00\x00\x00"
    + b"\x2a\x00\x00\x00"
)
WRITE_BY_HANDLE_RESPONSE = (
    b"\x00\x00\x24\x00\x00\x00"
    + _C_NET
    + _C_PORT
    + _T_NET
    + _T_PORT
    + b"\x03\x00"
    + _RESPONSE
    + b"\x04\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
    + b"\x00\x00\x00\x00"
)

# -- A device refusal and a routing refusal --------------------------------

RESERVED_GROUP_READ_REQUEST = (
    b"\x00\x00\x2c\x00\x00\x00"
    + _T_NET
    + _T_PORT
    + _C_NET
    + _C_PORT
    + b"\x02\x00"
    + _REQUEST
    + b"\x0c\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
    + b"\x04\xf0\x00\x00"
    + b"\x00\x00\x00\x00"
    + b"\x04\x00\x00\x00"
)
RESERVED_GROUP_READ_RESPONSE = (
    b"\x00\x00\x24\x00\x00\x00"
    + _C_NET
    + _C_PORT
    + _T_NET
    + _T_PORT
    + b"\x02\x00"
    + _RESPONSE
    + b"\x04\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
    + b"\x02\x07\x00\x00"
)

_WRONG_NET = b"\x0a\x0b\x0c\x0d\x01\x01"
WRONG_TARGET_REQUEST = (
    b"\x00\x00\x20\x00\x00\x00"
    + _WRONG_NET
    + _T_PORT
    + _C_NET
    + _C_PORT
    + b"\x04\x00"
    + _REQUEST
    + b"\x00\x00\x00\x00"
    + _NO_ERROR
    + _INVOKE
)
WRONG_TARGET_RESPONSE = (
    b"\x00\x00\x20\x00\x00\x00"
    + _C_NET
    + _C_PORT
    + _WRONG_NET
    + _T_PORT
    + b"\x04\x00"
    + _RESPONSE
    + b"\x00\x00\x00\x00"
    + b"\x07\x00\x00\x00"
    + _INVOKE
)

# -- The port-registration handshake (0136 decision 3, since P16-D) --------
#
# Reserved word 0x1000, length 2, the requested port (0 = the double
# chooses); answered under the same word, length 8, with the double's own
# Net ID and the assigned port -- the first assigned is 32768 = 0x8000, the
# next 32769. A requested port is echoed. Reserved word 0x0001 is a close.

PORT_CONNECT_ANY_REQUEST = b"\x00\x10\x02\x00\x00\x00" + b"\x00\x00"
PORT_CONNECT_FIRST_RESPONSE = b"\x00\x10\x08\x00\x00\x00" + _T_NET + b"\x00\x80"
PORT_CONNECT_SECOND_RESPONSE = b"\x00\x10\x08\x00\x00\x00" + _T_NET + b"\x01\x80"
PORT_CONNECT_ASKED_REQUEST = b"\x00\x10\x02\x00\x00\x00" + _C_PORT
PORT_CONNECT_ASKED_RESPONSE = b"\x00\x10\x08\x00\x00\x00" + _T_NET + _C_PORT
PORT_CLOSE_FRAME = b"\x01\x00\x00\x00\x00\x00"


@contextmanager
def frames_client() -> Iterator[RawAdsClient]:
    """A fresh target holding exactly the symbol the literals address, so the
    first handle it ever hands out is 10000."""
    table = table_with((FRAMES_SYMBOL, UDINT, FRAMES_INITIAL))
    with running(symbols=table) as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            yield client


def test_frames_the_ams_tcp_header_is_six_bytes_of_reserved_then_length() -> None:
    """`u16 reserved = 0`, then `u32 length` counting everything after it."""
    head = READ_STATE_REQUEST[:6]
    assert len(head) == 6
    assert head[:2] == b"\x00\x00"
    assert head[2:] == b"\x20\x00\x00\x00"
    assert int.from_bytes(head[2:], "little") == 32
    assert len(READ_STATE_REQUEST) == 6 + 32


def test_frames_the_ams_header_is_thirty_two_bytes_in_the_documented_order() -> None:
    """Target Net ID, target port, source Net ID, source port, command id,
    state flags, data length, error code, invoke id -- and the package reads
    exactly those out of the hand-assembled bytes."""
    raw = READ_STATE_REQUEST[6:]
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


def test_frames_every_wire_number_is_the_documented_one() -> None:
    """The command ids, state flags, index groups, ADS states, ADST ids and
    both channels' error codes, each against the literal from the brief's
    *The shapes* table.

    Without this the refusal tests would be self-consistent: they compare a
    response against the package's own constant, so a constant changed in
    the package and read back by the test would agree with itself. Here the
    numbers are written out, so they cannot.
    """
    assert (CMD_READ_DEVICE_INFO, CMD_READ, CMD_WRITE) == (0x0001, 0x0002, 0x0003)
    assert (CMD_READ_STATE, CMD_WRITE_CONTROL, CMD_READ_WRITE) == (0x0004, 0x0005, 0x0009)
    assert CMD_ADD_DEVICE_NOTIFICATION == 0x0006
    assert CMD_DELETE_DEVICE_NOTIFICATION == 0x0007
    assert CMD_DEVICE_NOTIFICATION == 0x0008

    assert (IG_SYM_HANDLE_BY_NAME, IG_SYM_VALUE_BY_NAME_RESERVED) == (0xF003, 0xF004)
    assert (IG_SYM_VALUE_BY_HANDLE, IG_SYM_RELEASE_HANDLE) == (0xF005, 0xF006)
    assert IG_SYM_INFO_BY_NAME_EX == 0xF009

    assert (ADSSTATE_RUN, ADSSTATE_STOP) == (5, 6)

    # Routing errors: the AMS header channel.
    assert AMS_ERR_NONE == 0x0
    assert AMS_ERR_TARGET_PORT_NOT_FOUND == 0x6
    assert AMS_ERR_TARGET_MACHINE_NOT_FOUND == 0x7
    assert AMS_ERR_UNKNOWN_COMMAND_ID == 0x8

    # Device errors: the `Result` channel.
    assert ADS_ERR_NONE == 0x0
    assert ADS_ERR_SERVICE_NOT_SUPPORTED == 0x701
    assert ADS_ERR_INVALID_INDEX_GROUP == 0x702
    assert ADS_ERR_NOT_PERMITTED == 0x704
    assert ADS_ERR_PARAMETER_SIZE == 0x705
    assert ADS_ERR_INVALID_PARAMETER_VALUES == 0x70B
    assert ADS_ERR_SYMBOL_NOT_FOUND == 0x710

    assert MAX_FRAME_BYTES == 1048576
    assert (AMS_TCP_HEADER_BYTES, AMS_HEADER_BYTES) == (6, 32)
    assert HUNDRED_NS_PER_MS == 10000

    # The AMS/TCP reserved words the double acts on since P16-D, and the
    # first port it assigns.
    assert (AMS_TCP_PORT_CONNECT, AMS_TCP_PORT_CLOSE, FIRST_ASSIGNED_PORT) == (0x1000, 0x0001, 32768)

    # The ten PLC types: name, wire size and ADST data-type id.
    declared = [(t.name, t.size, t.adst_id) for t, _v in TYPE_CASES]
    assert declared == [
        ("BOOL", 1, 33),
        ("BYTE", 1, 17),
        ("INT", 2, 2),
        ("UINT", 2, 18),
        ("DINT", 4, 3),
        ("UDINT", 4, 19),
        ("LINT", 8, 20),
        ("REAL", 4, 4),
        ("LREAL", 8, 5),
        ("STRING(20)", 21, 30),
    ]


def test_frames_read_device_info_is_pinned_byte_for_byte() -> None:
    with frames_client() as client:
        client.send_bytes(READ_DEVICE_INFO_REQUEST)
        assert client.receive_frame_bytes() == READ_DEVICE_INFO_RESPONSE


def test_frames_read_state_is_pinned_byte_for_byte() -> None:
    with frames_client() as client:
        client.send_bytes(READ_STATE_REQUEST)
        assert client.receive_frame_bytes() == READ_STATE_RESPONSE_RUN


def test_frames_write_control_is_pinned_byte_for_byte() -> None:
    with frames_client() as client:
        client.send_bytes(WRITE_CONTROL_STOP_REQUEST)
        assert client.receive_frame_bytes() == WRITE_CONTROL_STOP_RESPONSE


def test_frames_handle_by_name_is_pinned_byte_for_byte() -> None:
    with frames_client() as client:
        client.send_bytes(HANDLE_BY_NAME_REQUEST)
        assert client.receive_frame_bytes() == HANDLE_BY_NAME_RESPONSE


def test_frames_symbol_info_by_name_is_pinned_byte_for_byte() -> None:
    """Thirty fixed bytes then the three NUL-terminated strings, with
    `entryLength` counting the header, the strings and the three
    terminators."""
    with frames_client() as client:
        client.send_bytes(INFO_BY_NAME_REQUEST)
        assert client.receive_frame_bytes() == INFO_BY_NAME_RESPONSE
    assert len(SYMBOL_ENTRY) == 49
    assert int.from_bytes(SYMBOL_ENTRY[:4], "little") == len(SYMBOL_ENTRY)


def test_frames_read_by_handle_is_pinned_byte_for_byte() -> None:
    with frames_client() as client:
        client.send_bytes(HANDLE_BY_NAME_REQUEST)
        assert client.receive_frame_bytes() == HANDLE_BY_NAME_RESPONSE
        client.send_bytes(READ_BY_HANDLE_REQUEST)
        assert client.receive_frame_bytes() == READ_BY_HANDLE_RESPONSE


def test_frames_write_by_handle_is_pinned_byte_for_byte() -> None:
    with frames_client() as client:
        client.send_bytes(HANDLE_BY_NAME_REQUEST)
        assert client.receive_frame_bytes() == HANDLE_BY_NAME_RESPONSE
        client.send_bytes(WRITE_BY_HANDLE_REQUEST)
        assert client.receive_frame_bytes() == WRITE_BY_HANDLE_RESPONSE
        client.send_bytes(READ_BY_HANDLE_REQUEST)
        written = client.receive_frame_bytes()
        assert written[-4:] == b"\x2a\x00\x00\x00"


def test_frames_a_device_refusal_carries_result_and_nothing_after_it() -> None:
    """Brief note 3: `Result` comes first in every response, and a refusal
    carries no further data -- four payload bytes, not four plus a zero
    length."""
    with frames_client() as client:
        client.send_bytes(RESERVED_GROUP_READ_REQUEST)
        assert client.receive_frame_bytes() == RESERVED_GROUP_READ_RESPONSE


def test_frames_a_routing_refusal_carries_its_code_in_the_ams_header() -> None:
    """Brief note 2: routing errors go in the header, device errors in
    `Result`. The response swaps source and target the way a real router
    does -- it answers as the address the client asked for."""
    with frames_client() as client:
        client.send_bytes(WRONG_TARGET_REQUEST)
        assert client.receive_frame_bytes() == WRONG_TARGET_RESPONSE


def test_frames_the_port_registration_handshake_is_pinned_byte_for_byte() -> None:
    """`0136` decision 3: `00 10 02 00 00 00 00 00` is answered with
    `00 10 08 00 00 00 <netid> 00 80`; the next client is handed 32769; a
    client that asked for a port is handed that port."""
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint) as first:
            first.send_bytes(PORT_CONNECT_ANY_REQUEST)
            assert first.receive_exactly(14) == PORT_CONNECT_FIRST_RESPONSE
            with RawAdsClient(endpoint) as second:
                second.send_bytes(PORT_CONNECT_ANY_REQUEST)
                assert second.receive_exactly(14) == PORT_CONNECT_SECOND_RESPONSE
            with RawAdsClient(endpoint) as asked:
                asked.send_bytes(PORT_CONNECT_ASKED_REQUEST)
                assert asked.receive_exactly(14) == PORT_CONNECT_ASKED_RESPONSE


# ==========================================================================
# E3 -- loopback: a live round trip for everything the double serves
# ==========================================================================

#: The ten PLC types, each with a value to write and read back.
TYPE_CASES: list[tuple[PlcType, Any]] = [
    (BOOL, True),
    (BYTE, 200),
    (INT, -1234),
    (UINT, 60000),
    (DINT, -70000),
    (UDINT, 4000000000),
    (LINT, -9007199254740993),
    (REAL, 1.5),
    (LREAL, 3.141592653589793),
    (string_type(20), "Hallo Welt"),
]


def test_loopback_a_registered_client_is_answered_at_its_assigned_address() -> None:
    """The handshake first, then a command carrying the assigned address as
    its source: the reply comes back addressed to exactly that."""
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint, source_net_id=TARGET_NET_ID, source_port=32768) as client:
            client.send_bytes(PORT_CONNECT_ANY_REQUEST)
            assigned = client.receive_exactly(14)
            assert assigned[6:12] == b"\x7f\x00\x00\x01\x01\x01"
            assert assigned[12:14] == b"\x00\x80"
            header, payload = client.request(CMD_READ_STATE)
            assert header.error_code == AMS_ERR_NONE
            assert header.target_net_id == b"\x7f\x00\x00\x01\x01\x01"
            assert header.target_port == 32768
            assert struct.unpack("<IHH", payload) == (ADS_ERR_NONE, ADSSTATE_RUN, 0)


def test_loopback_an_unregistered_client_is_still_answered() -> None:
    """Registration is OPTIONAL in the double (`0136` decision 3): every
    other test in this group speaks without it, and this one says so."""
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            header, payload = client.request(CMD_READ_STATE)
            assert header.error_code == AMS_ERR_NONE
            assert struct.unpack("<IHH", payload) == (ADS_ERR_NONE, ADSSTATE_RUN, 0)


def test_loopback_a_port_close_frame_closes_that_connection_and_nothing_else() -> None:
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint) as leaving, RawAdsClient(endpoint) as staying:
            leaving.send_bytes(PORT_CLOSE_FRAME)
            assert leaving.closed_by_peer()
            header, _payload = staying.request(CMD_READ_STATE)
            assert header.error_code == AMS_ERR_NONE


@pytest.mark.parametrize(
    "head",
    [
        b"\x02\x00\x20\x00\x00\x00",
        b"\x01\x10\x20\x00\x00\x00",
        b"\x00\x10\x03\x00\x00\x00",
        b"\x00\x10\x00\x00\x00\x00",
    ],
    ids=["reserved-two", "reserved-notification", "registration-length-three", "registration-length-zero"],
)
def test_loopback_any_other_reserved_word_or_a_malformed_registration_closes_the_connection(
    head: bytes,
) -> None:
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            client.send_bytes(head)
            assert client.closed_by_peer()


def test_loopback_device_info_and_state_round_trip() -> None:
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            header, payload = client.request(CMD_READ_DEVICE_INFO)
            assert header.error_code == AMS_ERR_NONE
            assert header.state_flags == 0x0005
            assert header.invoke_id == 1
            code, major, minor, build, name = struct.unpack("<IBBH16s", payload)
            assert code == ADS_ERR_NONE
            assert (major, minor, build) == (3, 1, 4024)
            assert name.split(b"\x00", 1)[0] == b"SimulatedPLC"

            header, payload = client.request(CMD_READ_STATE)
            code, ads_state, device_state = struct.unpack("<IHH", payload)
            assert (code, ads_state, device_state) == (ADS_ERR_NONE, ADSSTATE_RUN, 0)


def test_loopback_symbol_info_by_name_carries_type_size_and_data_type_id() -> None:
    table = table_with(("MAIN.rSetpoint", REAL, 0.0))
    with running(symbols=table) as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            header, payload = client.request(
                CMD_READ_WRITE,
                read_write(IG_SYM_INFO_BY_NAME_EX, 0, 1024, wire_name("MAIN.rSetpoint")),
            )
            assert header.error_code == AMS_ERR_NONE
            assert result_of(payload) == ADS_ERR_NONE
            length = int(struct.unpack("<I", payload[4:8])[0])
            entry = payload[8 : 8 + length]
            (
                entry_length,
                group,
                offset,
                size,
                data_type,
                flags,
                name_length,
                type_length,
                comment_length,
            ) = struct.unpack("<IIIIIIHHH", entry[:30])
            assert entry_length == length == len(entry)
            assert group == IG_SYM_VALUE_BY_HANDLE
            assert offset == 0
            assert (size, data_type) == (4, 4)
            assert flags == 0
            strings = entry[30:]
            assert strings[:name_length] == b"MAIN.rSetpoint"
            assert strings[name_length + 1 : name_length + 1 + type_length] == b"REAL"
            assert comment_length == 0
            assert entry_length == 30 + name_length + type_length + comment_length + 3


def test_loopback_every_plc_type_reads_and_writes_by_handle() -> None:
    """All ten types, each declared, read at its zero, written and read back
    -- over the wire, by handle, with the size the type declares."""
    table = SymbolTable()
    for index, (plc_type, _value) in enumerate(TYPE_CASES):
        table.add(f"MAIN.v{index}", plc_type)
    with running(symbols=table) as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            for index, (plc_type, value) in enumerate(TYPE_CASES):
                name = f"MAIN.v{index}"
                handle = acquire_handle(client, name)
                header, payload = read_handle(client, handle, plc_type.size)
                assert result_of(payload) == ADS_ERR_NONE, plc_type.name
                assert int(struct.unpack("<I", payload[4:8])[0]) == plc_type.size
                assert plc_type.decode(payload[8:]) == plc_type.decode(
                    plc_type.encode(None if plc_type.is_string else 0)
                )

                _header, payload = write_handle(client, handle, plc_type.encode(value))
                assert result_of(payload) == ADS_ERR_NONE, plc_type.name

                _header, payload = read_handle(client, handle, plc_type.size)
                assert plc_type.decode(payload[8:]) == value, plc_type.name


def test_loopback_a_string_is_windows_1252_nul_padded_and_truncated_on_write() -> None:
    """The brief fixes STRING as `n+1` bytes, windows-1252, NUL-padded,
    truncated on write. Each of those four is a separate way to be wrong, so
    each is asserted: the code page by a character whose 1252 encoding is one
    byte and whose UTF-8 encoding is two, the padding by reading the wire
    bytes after the text, and the truncation by a value longer than the
    declared length.
    """
    short = string_type(5)
    assert short.size == 6
    assert short.encode("abcdefgh") == b"abcde\x00"
    assert short.decode(short.encode("abcdefgh")) == "abcde"

    # Two characters that separate the code pages, written as escapes so this
    # source file stays pure ASCII: U+00FC LATIN SMALL LETTER U WITH DIAERESIS
    # and U+00DF LATIN SMALL LETTER SHARP S. Both are one byte in windows-1252
    # and two in UTF-8, which is what makes the assertions below discriminate.
    text = "Gr\u00fc\u00dfe"
    assert len(text) == 5
    assert len(text.encode("windows-1252")) == 5
    assert len(text.encode("utf-8")) == 7

    table = table_with(("MAIN.sName", string_type(20), ""))
    with running(symbols=table) as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            handle = acquire_handle(client, "MAIN.sName")
            _header, payload = write_handle(client, handle, string_type(20).encode(text))
            assert result_of(payload) == ADS_ERR_NONE

            _header, payload = read_handle(client, handle, 21)
            raw = payload[8:]
            assert len(raw) == 21
            assert raw[:5] == text.encode("windows-1252")
            assert raw[5:] == b"\x00" * 16
            assert string_type(20).decode(raw) == text

            # A value longer than the declaration keeps its first 20 characters.
            long_value = "0123456789abcdefghijKLMNOP"
            _header, payload = write_handle(client, handle, string_type(20).encode(long_value))
            assert result_of(payload) == ADS_ERR_NONE
            _header, payload = read_handle(client, handle, 21)
            assert string_type(20).decode(payload[8:]) == long_value[:20]


def test_loopback_releasing_a_handle_makes_it_unknown() -> None:
    table = table_with(("MAIN.nValue", DINT, 7))
    with running(symbols=table) as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            handle = acquire_handle(client, "MAIN.nValue")
            _header, payload = read_handle(client, handle, 4)
            assert struct.unpack("<i", payload[8:])[0] == 7

            _header, payload = client.request(
                CMD_WRITE,
                indexed(IG_SYM_RELEASE_HANDLE, 0, 4, struct.pack("<I", handle)),
            )
            assert result_of(payload) == ADS_ERR_NONE

            _header, payload = read_handle(client, handle, 4)
            assert result_of(payload) == ADS_ERR_SYMBOL_NOT_FOUND


def test_loopback_two_clients_hold_independent_handles() -> None:
    """Two connections at once, each with its own handle for the same symbol.
    A fresh handle per request is what TwinCAT does, and it is why releasing
    one client's handle leaves the other's usable."""
    table = table_with(("MAIN.nShared", UDINT, 11))
    with running(symbols=table) as (_target, endpoint):
        with RawAdsClient(endpoint) as first, RawAdsClient(
            endpoint, source_port=33001
        ) as second:
            first_handle = acquire_handle(first, "MAIN.nShared")
            second_handle = acquire_handle(second, "MAIN.nShared")
            assert first_handle != second_handle

            _header, payload = first.request(
                CMD_WRITE,
                indexed(IG_SYM_RELEASE_HANDLE, 0, 4, struct.pack("<I", first_handle)),
            )
            assert result_of(payload) == ADS_ERR_NONE

            _header, payload = read_handle(second, second_handle, 4)
            assert result_of(payload) == ADS_ERR_NONE
            assert struct.unpack("<I", payload[8:])[0] == 11

            _header, payload = read_handle(first, first_handle, 4)
            assert result_of(payload) == ADS_ERR_SYMBOL_NOT_FOUND


def test_loopback_a_write_from_one_client_is_visible_to_the_other() -> None:
    table = table_with(("MAIN.nShared", UDINT, 0))
    with running(symbols=table) as (_target, endpoint):
        with RawAdsClient(endpoint) as first, RawAdsClient(
            endpoint, source_port=33002
        ) as second:
            first_handle = acquire_handle(first, "MAIN.nShared")
            second_handle = acquire_handle(second, "MAIN.nShared")
            write_handle(first, first_handle, struct.pack("<I", 4242))
            _header, payload = read_handle(second, second_handle, 4)
            assert struct.unpack("<I", payload[8:])[0] == 4242


# ==========================================================================
# E4 -- refusals: every one read from the wire, in the right channel
# ==========================================================================


def test_refusals_a_wrong_target_net_id_is_ams_header_error_seven() -> None:
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            header, payload = client.request(
                CMD_READ_STATE, target_net_id="10.11.12.13.1.1"
            )
            assert header.error_code == AMS_ERR_TARGET_MACHINE_NOT_FOUND
            assert header.data_length == 0
            assert payload == b""


def test_refusals_a_wrong_target_port_is_ams_header_error_six() -> None:
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            header, payload = client.request(CMD_READ_STATE, target_port=852)
            assert header.error_code == AMS_ERR_TARGET_PORT_NOT_FOUND
            assert header.data_length == 0
            assert payload == b""


def test_refusals_the_net_id_is_checked_before_the_port() -> None:
    """Both wrong answers `0x7`: the machine is not found, so its ports are
    not a question that arises."""
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            header, _payload = client.request(
                CMD_READ_STATE, target_net_id="10.11.12.13.1.1", target_port=852
            )
            assert header.error_code == AMS_ERR_TARGET_MACHINE_NOT_FOUND


def test_refusals_an_unknown_command_id_is_ams_header_error_eight() -> None:
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            for command_id in (0x0000, 0x000A, 0x00FF, 0xFFFF):
                header, payload = client.request(command_id)
                assert header.error_code == AMS_ERR_UNKNOWN_COMMAND_ID, hex(command_id)
                assert payload == b""


def test_refusals_the_three_notification_commands_answer_service_not_supported() -> None:
    """Add, delete, and a client-sent DeviceNotification. Refused with the
    real ADS error, never stubbed (`0134` decision 2)."""
    commands = (
        CMD_ADD_DEVICE_NOTIFICATION,
        CMD_DELETE_DEVICE_NOTIFICATION,
        CMD_DEVICE_NOTIFICATION,
    )
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            for command_id in commands:
                header, payload = client.request(command_id, b"\x00" * 16)
                assert header.error_code == AMS_ERR_NONE, hex(command_id)
                assert payload == struct.pack("<I", ADS_ERR_SERVICE_NOT_SUPPORTED)


def test_refusals_every_unserved_index_group_answers_invalid_index_group() -> None:
    """The reserved `0xF004`, the sum-up groups, the upload groups, and a
    served group asked for through the wrong command."""
    unserved = [
        IG_SYM_VALUE_BY_NAME_RESERVED,
        0xF00B,
        0xF00C,
        0xF00E,
        0xF00F,
        *range(0xF080, 0xF087),
        0x4020,
        0x0000,
    ]
    table = table_with(("MAIN.nValue", UDINT, 1))
    with running(symbols=table) as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            for group in unserved:
                _header, payload = client.request(CMD_READ, indexed(group, 0, 4))
                assert result_of(payload) == ADS_ERR_INVALID_INDEX_GROUP, hex(group)
                assert len(payload) == 4, hex(group)

                _header, payload = client.request(
                    CMD_WRITE, indexed(group, 0, 4, b"\x00\x00\x00\x00")
                )
                assert result_of(payload) == ADS_ERR_INVALID_INDEX_GROUP, hex(group)

                _header, payload = client.request(
                    CMD_READ_WRITE, read_write(group, 0, 4, b"\x00")
                )
                assert result_of(payload) == ADS_ERR_INVALID_INDEX_GROUP, hex(group)

            # A served group reached through a command that does not serve it
            # is the same refusal: the handle and info groups are ReadWrite's,
            # the release group is Write's, the value group is Read's and
            # Write's.
            for group in (
                IG_SYM_HANDLE_BY_NAME,
                IG_SYM_INFO_BY_NAME_EX,
                IG_SYM_RELEASE_HANDLE,
            ):
                _header, payload = client.request(CMD_READ, indexed(group, 0, 4))
                assert result_of(payload) == ADS_ERR_INVALID_INDEX_GROUP, hex(group)
            for group in (IG_SYM_HANDLE_BY_NAME, IG_SYM_INFO_BY_NAME_EX):
                _header, payload = client.request(
                    CMD_WRITE, indexed(group, 0, 4, b"\x00\x00\x00\x00")
                )
                assert result_of(payload) == ADS_ERR_INVALID_INDEX_GROUP, hex(group)
            for group in (IG_SYM_VALUE_BY_HANDLE, IG_SYM_RELEASE_HANDLE):
                _header, payload = client.request(
                    CMD_READ_WRITE, read_write(group, 0, 4, b"\x00")
                )
                assert result_of(payload) == ADS_ERR_INVALID_INDEX_GROUP, hex(group)


def test_refusals_a_frame_level_size_error_is_answered_before_the_group() -> None:
    """A Write whose payload does not match its own declared length is
    refused as a size error, whatever group it names -- the frame has to be
    consistent before what it asks for can be read at all."""
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            _header, payload = client.request(CMD_WRITE, indexed(0xDEAD, 0, 4))
            assert result_of(payload) == ADS_ERR_PARAMETER_SIZE
            _header, payload = client.request(
                CMD_WRITE, indexed(0xDEAD, 0, 4, b"\x00\x00\x00\x00")
            )
            assert result_of(payload) == ADS_ERR_INVALID_INDEX_GROUP


def test_refusals_an_unknown_handle_answers_symbol_not_found() -> None:
    table = table_with(("MAIN.nValue", UDINT, 1))
    with running(symbols=table) as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            _header, payload = read_handle(client, 424242, 4)
            assert result_of(payload) == ADS_ERR_SYMBOL_NOT_FOUND

            _header, payload = write_handle(client, 424242, b"\x01\x00\x00\x00")
            assert result_of(payload) == ADS_ERR_SYMBOL_NOT_FOUND

            _header, payload = client.request(
                CMD_WRITE, indexed(IG_SYM_RELEASE_HANDLE, 0, 4, struct.pack("<I", 424242))
            )
            assert result_of(payload) == ADS_ERR_SYMBOL_NOT_FOUND


def test_refusals_an_unknown_name_answers_symbol_not_found() -> None:
    table = table_with(("MAIN.nValue", UDINT, 1))
    with running(symbols=table) as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            for group in (IG_SYM_HANDLE_BY_NAME, IG_SYM_INFO_BY_NAME_EX):
                _header, payload = client.request(
                    CMD_READ_WRITE, read_write(group, 0, 1024, wire_name("MAIN.nMissing"))
                )
                assert result_of(payload) == ADS_ERR_SYMBOL_NOT_FOUND, hex(group)


def test_refusals_a_length_that_is_not_the_symbol_size_answers_parameter_size() -> None:
    table = table_with(("MAIN.nValue", UDINT, 1))
    with running(symbols=table) as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            handle = acquire_handle(client, "MAIN.nValue")
            for length in (2, 8):
                _header, payload = read_handle(client, handle, length)
                assert result_of(payload) == ADS_ERR_PARAMETER_SIZE, length
            for raw in (b"\x01\x00", b"\x01\x00\x00\x00\x00"):
                _header, payload = write_handle(client, handle, raw)
                assert result_of(payload) == ADS_ERR_PARAMETER_SIZE, len(raw)

            # A handle request that asks for other than four bytes, and an
            # info request whose buffer cannot hold the entry.
            _header, payload = client.request(
                CMD_READ_WRITE, read_write(IG_SYM_HANDLE_BY_NAME, 0, 8, wire_name("MAIN.nValue"))
            )
            assert result_of(payload) == ADS_ERR_PARAMETER_SIZE
            _header, payload = client.request(
                CMD_READ_WRITE, read_write(IG_SYM_INFO_BY_NAME_EX, 0, 8, wire_name("MAIN.nValue"))
            )
            assert result_of(payload) == ADS_ERR_PARAMETER_SIZE


def test_refusals_a_truncated_ads_payload_answers_parameter_size() -> None:
    """A payload too short to hold its own fixed fields, and one whose
    declared write length disagrees with what followed it."""
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            for command_id in (CMD_READ, CMD_WRITE, CMD_WRITE_CONTROL, CMD_READ_WRITE):
                _header, payload = client.request(command_id, b"\x00\x00")
                assert result_of(payload) == ADS_ERR_PARAMETER_SIZE, hex(command_id)

            _header, payload = client.request(
                CMD_WRITE, struct.pack("<III", IG_SYM_VALUE_BY_HANDLE, 1, 99) + b"\x00"
            )
            assert result_of(payload) == ADS_ERR_PARAMETER_SIZE

            _header, payload = client.request(
                CMD_READ_WRITE,
                struct.pack("<IIII", IG_SYM_HANDLE_BY_NAME, 0, 4, 99) + b"\x00",
            )
            assert result_of(payload) == ADS_ERR_PARAMETER_SIZE


def test_refusals_a_write_to_a_system_symbol_answers_not_permitted() -> None:
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            for name in (CYCLE_COUNT_SYMBOL, CYCLE_TIME_SYMBOL):
                handle = acquire_handle(client, name)
                _header, payload = write_handle(client, handle, b"\x63\x00\x00\x00")
                assert result_of(payload) == ADS_ERR_NOT_PERMITTED, name


def test_refusals_an_out_of_range_ads_state_answers_invalid_parameter_values() -> None:
    with running() as (target, endpoint):
        with RawAdsClient(endpoint) as client:
            _header, payload = client.request(
                CMD_WRITE_CONTROL, struct.pack("<HHI", 17, 0, 0)
            )
            assert result_of(payload) == ADS_ERR_INVALID_PARAMETER_VALUES
            assert target.ads_state == ADSSTATE_RUN

            _header, payload = client.request(
                CMD_WRITE_CONTROL, struct.pack("<HHI", 16, 0, 0)
            )
            assert result_of(payload) == ADS_ERR_NONE
            assert target.ads_state == 16


def test_refusals_a_short_frame_closes_that_connection_and_nothing_else() -> None:
    """Fewer than 32 AMS bytes: the connection closes, the server keeps
    listening, and the next client is served normally."""
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint) as doomed:
            doomed.send_bytes(struct.pack("<HI", 0, 20) + b"\x00" * 20)
            assert doomed.closed_by_peer()
        with RawAdsClient(endpoint) as survivor:
            header, payload = survivor.request(CMD_READ_STATE)
            assert header.error_code == AMS_ERR_NONE
            assert result_of(payload) == ADS_ERR_NONE


def test_refusals_a_length_above_the_cap_closes_that_connection_and_nothing_else() -> None:
    """A declared length above 1 MiB is never buffered; the connection closes
    and the server answers the next client."""
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint) as doomed:
            doomed.send_bytes(struct.pack("<HI", 0, MAX_FRAME_BYTES + 1))
            assert doomed.closed_by_peer()
        with RawAdsClient(endpoint) as survivor:
            header, _payload = survivor.request(CMD_READ_DEVICE_INFO)
            assert header.error_code == AMS_ERR_NONE


def test_refusals_a_device_error_never_appears_in_the_routing_channel() -> None:
    """Brief note 2, stated as an assertion: a device refusal leaves the AMS
    header's error code at zero, and a routing refusal leaves no payload to
    read a `Result` out of. A client that reads the wrong channel is reading
    a zero for a failure."""
    with running() as (_target, endpoint):
        with RawAdsClient(endpoint) as client:
            header, payload = client.request(CMD_READ, indexed(0xDEAD, 0, 4))
            assert header.error_code == AMS_ERR_NONE
            assert result_of(payload) == ADS_ERR_INVALID_INDEX_GROUP

            header, payload = client.request(CMD_READ_STATE, target_port=999)
            assert header.error_code == AMS_ERR_TARGET_PORT_NOT_FOUND
            assert payload == b""


# ==========================================================================
# E5 -- scan: the RUN-gated cycle on a simulated clock
# ==========================================================================


def stop_over_the_wire(client: RawAdsClient, state: int) -> None:
    _header, payload = client.request(CMD_WRITE_CONTROL, struct.pack("<HHI", state, 0, 0))
    assert result_of(payload) == ADS_ERR_NONE


def test_scan_logic_runs_once_per_advanced_cycle_in_run() -> None:
    seen: list[int] = []
    target = SimulatedAdsTarget(
        TARGET_NET_ID, TARGET_ADS_PORT, logic=lambda scan: seen.append(scan.cycle)
    )
    target.advance(4)
    assert seen == [1, 2, 3, 4]
    assert target.cycle == 4


def test_scan_advance_of_zero_runs_nothing() -> None:
    seen: list[int] = []
    target = SimulatedAdsTarget(
        TARGET_NET_ID, TARGET_ADS_PORT, logic=lambda scan: seen.append(scan.cycle)
    )
    target.advance(0)
    assert seen == []
    assert target.cycle == 0
    with pytest.raises(ValueError):
        target.advance(-1)


def test_scan_a_bool_raised_after_three_cycles_is_invisible_until_the_third() -> None:
    """The brief's own example, read over ADS rather than off the object."""
    table = table_with(("MAIN.bDone", BOOL, False))

    def logic(scan: Scan) -> None:
        if scan.cycle >= 3:
            scan.write("MAIN.bDone", True)

    with running(symbols=table, logic=logic) as (target, endpoint):
        with RawAdsClient(endpoint) as client:
            handle = acquire_handle(client, "MAIN.bDone")

            target.advance(2)
            _header, payload = read_handle(client, handle, 1)
            assert payload[8:] == b"\x00"

            target.advance(1)
            _header, payload = read_handle(client, handle, 1)
            assert payload[8:] == b"\x01"


def test_scan_the_logic_does_not_run_in_stop() -> None:
    calls: list[int] = []
    with running(logic=lambda scan: calls.append(scan.cycle)) as (target, endpoint):
        with RawAdsClient(endpoint) as client:
            target.advance(3)
            assert calls == [1, 2, 3]

            stop_over_the_wire(client, ADSSTATE_STOP)
            target.advance(5)
            assert calls == [1, 2, 3]
            assert target.cycle == 3


def test_scan_the_two_system_symbols_read_over_ads_and_refuse_a_write() -> None:
    with running(cycle_time_ms=7) as (target, endpoint):
        with RawAdsClient(endpoint) as client:
            target.advance(5)

            count_handle = acquire_handle(client, CYCLE_COUNT_SYMBOL)
            _header, payload = read_handle(client, count_handle, 4)
            assert struct.unpack("<I", payload[8:])[0] == 5

            time_handle = acquire_handle(client, CYCLE_TIME_SYMBOL)
            _header, payload = read_handle(client, time_handle, 4)
            assert struct.unpack("<I", payload[8:])[0] == 7 * HUNDRED_NS_PER_MS

            for handle in (count_handle, time_handle):
                _header, payload = write_handle(client, handle, b"\x00\x00\x00\x00")
                assert result_of(payload) == ADS_ERR_NOT_PERMITTED


def test_scan_write_control_freezes_the_counter_and_run_resumes_it() -> None:
    with running() as (target, endpoint):
        with RawAdsClient(endpoint) as client:
            target.advance(3)
            assert target.cycle == 3

            stop_over_the_wire(client, ADSSTATE_STOP)
            _header, payload = client.request(CMD_READ_STATE)
            assert struct.unpack("<IHH", payload)[1] == ADSSTATE_STOP

            target.advance(5)
            assert target.cycle == 3

            stop_over_the_wire(client, ADSSTATE_RUN)
            _header, payload = client.request(CMD_READ_STATE)
            assert struct.unpack("<IHH", payload)[1] == ADSSTATE_RUN

            target.advance(2)
            assert target.cycle == 5


def test_scan_the_clock_is_derived_from_the_cycle_count() -> None:
    """`time_ms = cycle * cycle_time_ms`. Wall time passing changes nothing;
    only cycles do."""
    target = SimulatedAdsTarget(TARGET_NET_ID, TARGET_ADS_PORT, cycle_time_ms=7)
    assert target.time_ms == 0
    target.advance(6)
    assert target.time_ms == 42
    time.sleep(0.05)
    assert target.time_ms == 42
    target.advance(1)
    assert target.time_ms == 49


def test_scan_logic_may_read_and_write_the_table_under_the_cycle_lock() -> None:
    """The callback runs inside the cycle, holding the table's lock, and
    reads and writes through it. Driven from another thread with a deadline
    so a lock that stopped being re-entrant fails this test instead of
    hanging a CI leg."""
    table = table_with(("MAIN.nIn", UDINT, 5), ("MAIN.nOut", UDINT, 0))

    def logic(scan: Scan) -> None:
        scan.write("MAIN.nOut", scan.read("MAIN.nIn") * scan.cycle)

    target = SimulatedAdsTarget(TARGET_NET_ID, TARGET_ADS_PORT, symbols=table, logic=logic)
    finished = threading.Event()

    def drive() -> None:
        target.advance(3)
        finished.set()

    worker = threading.Thread(target=drive, name="cycle-lock-drill", daemon=True)
    worker.start()
    assert finished.wait(CYCLE_DEADLINE_S), "advance() did not return: the table lock deadlocked"
    assert table.read("MAIN.nOut") == 15


def test_scan_free_run_advances_the_counter_and_stops_cleanly() -> None:
    """Wall time drives the counter, a bounded poll observes it, and the
    port is released when `serve()` exits -- proven by the next connection
    being refused, not by opening a socket outside the client."""
    with running(cycle_time_ms=1) as (target, endpoint):
        with target.free_run():
            deadline = time.monotonic() + POLL_DEADLINE_S
            while target.cycle == 0 and time.monotonic() < deadline:
                time.sleep(0.005)
            assert target.cycle > 0, "free_run() advanced no cycle within the deadline"
        stopped_at = target.cycle
        time.sleep(0.05)
        assert target.cycle == stopped_at

    assert not [
        thread
        for thread in threading.enumerate()
        if thread.name in ("ads-simulator", "ads-simulator-free-run")
    ]
    with pytest.raises(OSError):
        RawAdsClient(endpoint).close()
    with pytest.raises(RuntimeError):
        _ = target.endpoint


def test_scan_a_target_may_be_served_again_after_it_stops() -> None:
    target = SimulatedAdsTarget(TARGET_NET_ID, TARGET_ADS_PORT)
    with target.serve() as first:
        with RawAdsClient(first) as client:
            assert client.request(CMD_READ_STATE)[0].error_code == AMS_ERR_NONE
    with target.serve() as second:
        with RawAdsClient(second) as client:
            assert client.request(CMD_READ_STATE)[0].error_code == AMS_ERR_NONE
    assert second.host == BIND_HOST


def test_scan_serving_twice_at_once_is_refused() -> None:
    target = SimulatedAdsTarget(TARGET_NET_ID, TARGET_ADS_PORT)
    with target.serve():
        with pytest.raises(RuntimeError):
            with target.serve():
                pass


# ==========================================================================
# E6, E7, E9 -- hygiene: the structural absences
# ==========================================================================

#: Built from parts so this module cannot match itself when it greps the
#: package for the any-address wildcard.
ANY_ADDRESS = ".".join(["0"] * 4)

#: A quoted dotted-quad, and only a quoted dotted-quad: the closing quote
#: right after the fourth octet is what keeps `127.0.0.1.1.1` out of the
#: census, since a six-octet AMS Net ID is not an address to bind.
ADDRESS_LITERAL = re.compile(r'"(\d{1,3}(?:\.\d{1,3}){3})"')

#: The interlock's own no-auto-discovery pattern, character for character
#: (`backend/tests/test_sitl_interlock.py`, brief F9). The package is outside
#: that pin's reach, so it carries the identical pattern here.
DISCOVERY_FORM = re.compile(r"(add_route_to_plc|broadcast|discover|scan)[a-z_]*\(")

#: Any wall clock. The request path reads none, and neither does anything
#: else in the package: `free_run()` waits on an `Event`, which is a timeout
#: rather than a reading.
WALL_CLOCK = re.compile(r"\b(?:time\.(?:time|monotonic|perf_counter)|datetime\.(?:now|utcnow))\(")

DEPENDENCY_DECLARATIONS = (
    REPO_ROOT / "backend" / "requirements.txt",
    REPO_ROOT / "backend" / "requirements-runtime.txt",
    REPO_ROOT / "backend" / "pyproject.toml",
)
ADS_LIBRARY = re.compile(r"pyads|asyncua", re.IGNORECASE)


def test_hygiene_the_only_address_literal_in_the_package_is_the_local_one() -> None:
    """`0134` decision 4. One address, and it is not a default that can be
    overridden -- it is the only one written down."""
    found: set[str] = set()
    for module in package_sources():
        found.update(ADDRESS_LITERAL.findall(module.read_text(encoding="utf-8")))
    assert found == {"127.0.0.1"}
    assert BIND_HOST == "127.0.0.1"


def test_hygiene_the_package_never_names_the_any_address_wildcard() -> None:
    offenders = [
        str(module.relative_to(REPO_ROOT))
        for module in package_sources()
        if ANY_ADDRESS in module.read_text(encoding="utf-8")
    ]
    assert offenders == []


def test_hygiene_serve_takes_no_host_and_the_cli_offers_no_host_option() -> None:
    """There is no way to ask for another interface, which is what makes
    loopback-only a construction rather than a default."""
    parameters = list(inspect.signature(SimulatedAdsTarget.serve).parameters)
    assert parameters == ["self", "tcp_port"]
    assert "host" not in inspect.signature(SimulatedAdsTarget.__init__).parameters

    help_text = cli.build_parser().format_help()
    assert "--host" not in help_text
    assert "--interface" not in help_text
    for option in ("--net-id", "--ads-port", "--tcp-port", "--cycle-ms", "--symbols"):
        assert option in help_text, option


def test_hygiene_the_standalone_cli_announces_its_endpoint_to_a_pipe() -> None:
    """The endpoint line has to reach a supervising process, not sit in a
    block buffer.

    Python block-buffers stdout when it is a pipe rather than a terminal, so
    a parent that waits for the endpoint before connecting waits for a buffer
    that never fills. Driving the module from a parent process is what found
    it; a terminal run cannot, because a terminal is line-buffered. Bounded
    by a deadline, so a regression fails here instead of hanging a CI leg.
    """
    child = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "backend.tools.ads_simulator",
            "--tcp-port",
            "0",
            "--cycle-ms",
            "5",
        ],
        cwd=str(REPO_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        stream = child.stdout
        assert stream is not None
        announced: list[str] = []
        reader = threading.Thread(target=lambda: announced.append(stream.readline()), daemon=True)
        reader.start()
        reader.join(SOCKET_DEADLINE_S)
        assert announced, "the CLI did not announce its endpoint within the deadline"
        assert "listening on 127.0.0.1:" in announced[0], announced[0]
    finally:
        child.terminate()
        try:
            child.wait(timeout=SOCKET_DEADLINE_S)
        except subprocess.TimeoutExpired:
            child.kill()


def test_hygiene_a_live_target_reports_a_local_endpoint() -> None:
    with running() as (target, endpoint):
        assert endpoint.host == "127.0.0.1"
        assert target.endpoint == endpoint
        assert endpoint.port > 0


def test_hygiene_no_code_shaped_discovery_form_exists_in_the_package() -> None:
    """`0128` decision 2, `0132` decision 4: the absence IS the requirement,
    and the package carries the interlock pin's own pattern because the
    interlock pin greps `backend/app/sitl` and cannot see this tree."""
    hits = [
        f"{module.relative_to(REPO_ROOT)}:{number}"
        for module in package_sources()
        for number, line in enumerate(module.read_text(encoding="utf-8").splitlines(), 1)
        if DISCOVERY_FORM.search(line)
    ]
    assert hits == []


def test_hygiene_nothing_in_the_product_or_the_installer_imports_backend_tools() -> None:
    """Brief F2 and F3, kept true. PyInstaller collects what
    `backend/app/main.py` imports, so this absence is what keeps the double
    out of the shipped bundle."""
    forms = ("from backend.tools", "import backend.tools")
    hits = [
        f"{module.relative_to(REPO_ROOT)}:{number}"
        for root in (PRODUCT, INSTALLER)
        for module in sorted(root.rglob("*.py"))
        for number, line in enumerate(module.read_text(encoding="utf-8").splitlines(), 1)
        if line.lstrip().startswith(forms)
    ]
    assert hits == []


def test_hygiene_no_ads_library_is_pinned_in_any_dependency_declaration() -> None:
    """This block adds no dependency, so `0128`'s library question stays
    `P16-D`'s, unprejudiced."""
    hits = [
        f"{path.relative_to(REPO_ROOT)}:{number}"
        for path in DEPENDENCY_DECLARATIONS
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if ADS_LIBRARY.search(line)
    ]
    assert hits == []


def test_hygiene_the_package_reads_no_wall_clock() -> None:
    """`0134` decision 3: the clock is derived, never read. `time_ms` is
    `cycle * cycle_time_ms`, and free-run waits on an `Event` timeout rather
    than reading a clock at all."""
    hits = [
        f"{module.relative_to(REPO_ROOT)}:{number}"
        for module in package_sources()
        for number, line in enumerate(module.read_text(encoding="utf-8").splitlines(), 1)
        if WALL_CLOCK.search(line)
    ]
    assert hits == []


def test_hygiene_this_module_opens_a_socket_only_inside_the_client() -> None:
    """Brief F6 and Method step 8. Every socket carries a deadline because
    every socket is opened in one place; this is what makes that claim
    checkable rather than a convention."""
    source = SELF.read_text(encoding="utf-8")
    tree = ast.parse(source)
    client_class = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.ClassDef) and node.name == RawAdsClient.__name__
    )
    assert client_class.end_lineno is not None
    inside = range(client_class.lineno, client_class.end_lineno + 1)
    # Composed rather than written out, so this line is not its own first hit.
    module = "socket"
    openers = (module + ".socket(", module + ".create_connection(")
    hits = [
        f"{number}: {line.strip()}"
        for number, line in enumerate(source.splitlines(), 1)
        if any(opener in line for opener in openers) and number not in inside
    ]
    assert hits == []
    assert SOCKET_DEADLINE_S > 0


def test_hygiene_the_ams_net_id_grammar_is_the_interlock_grammar() -> None:
    """Brief F8. The double is identified by exactly the `(ams_net_id, port)`
    an allowlist entry carries, so the two grammars must not drift."""
    assert parse_ams_net_id("127.0.0.1.1.1") == b"\x7f\x00\x00\x01\x01\x01"
    assert format_ams_net_id(b"\x7f\x00\x00\x01\x01\x01") == "127.0.0.1.1.1"
    for bad in ("127.0.0.1", "127.0.0.1.1.1.1", "127.0.0.1.1.256", "127.0.0.1.1.01", ""):
        with pytest.raises(AmsNetIdError):
            parse_ams_net_id(bad)
    with pytest.raises(AmsNetIdError):
        parse_ams_net_id("127.0.0.1.1.1\n")


def test_hygiene_the_package_declares_no_third_party_import() -> None:
    """Stdlib only (brief F11): nothing here may drag a package into the
    dev environment, let alone the bundle."""
    allowed = {
        "argparse",
        "asyncio",
        "backend",
        "collections",
        "contextlib",
        "dataclasses",
        "json",
        "pathlib",
        "re",
        "socket",
        "struct",
        "threading",
        "typing",
        "__future__",
    }
    imported: set[str] = set()
    for module in package_sources():
        tree = ast.parse(module.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                imported.add(node.module.split(".")[0])
    assert imported <= allowed, sorted(imported - allowed)
