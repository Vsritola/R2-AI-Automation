"""AMS/TCP and ADS wire layouts for the product's own client: every number
as a named constant, the two headers, the port-registration frames, the six
command payloads, the symbol entry, and the ten PLC type codecs. Pure
functions and data only -- this module opens no socket, reads no clock and
holds no state (block `P16-D`, record `0136` decision 2).

**Independent of `backend/tools/ads_simulator` on purpose.** The simulated
target and this client are two implementations of one specification -- the
`P16-D` brief's *The shapes* section, read first-hand from the pyads 3.6.0
source, Beckhoff's own `adslib` and InfoSys -- and they share no module, so
a test that drives this client against the double checks the client against
the record rather than against itself. `test_sitl_ads_client.py` (`-k
hygiene`) pins the absence of the import; `-k wire` pins every layout below
against a hand-assembled literal.

Two error channels, and the order they are read in is the whole point
(`0135`'s two notes to `P16-D`): the AMS header's `error_code` first -- a
routing refusal carries no payload at all -- then the `Result` word that
leads every ADS payload, and only after both are zero is a `length` word
trusted. `AmsError` and `AdsError` are separate classes so a caller can tell
"the router could not reach the target" from "the target refused".

Little-endian throughout.
"""

from __future__ import annotations

import re
import struct
from dataclasses import dataclass
from typing import Any

# --------------------------------------------------------------------------
# Framing
# --------------------------------------------------------------------------

#: The AMS/TCP header: `u16 reserved` then `u32 length`, where length counts
#: the bytes that follow it.
AMS_TCP_HEADER_BYTES = 6

#: The AMS header proper.
AMS_HEADER_BYTES = 32

#: A reply whose declared length exceeds this is a protocol error and closes
#: the connection. One mebibyte is far above anything the six commands carry.
MAX_FRAME_BYTES = 1 << 20

#: AMS/TCP reserved words. `0x0000` carries an AMS command frame; `0x1000`
#: is the port-registration handshake a raw client performs against a local
#: router (request length 2, response length 8); `0x0001` asks the router to
#: drop the connection. The router-notification word `0x1001` and the
#: get-local-Net-ID word `0x1002` exist in one third-party client only:
#: this client sends neither and, as the brief fixes, IGNORES a frame
#: under either -- it reads the frame's declared bytes, discards them,
#: and keeps waiting for the reply it is owed. Any other word is a
#: protocol error.
AMS_TCP_COMMAND = 0x0000
AMS_TCP_PORT_CONNECT = 0x1000
AMS_TCP_PORT_CLOSE = 0x0001
AMS_TCP_ROUTER_NOTE = 0x1001
AMS_TCP_GET_LOCAL_NETID = 0x1002

#: The two words a router may send unsolicited; a frame under either is
#: read and discarded by the client.
AMS_TCP_IGNORED_WORDS = frozenset((AMS_TCP_ROUTER_NOTE, AMS_TCP_GET_LOCAL_NETID))

#: The registration request carries one `u16`, the requested port (0 = the
#: router chooses); the response carries the assigned Net ID and port.
PORT_CONNECT_REQUEST_BYTES = 2
PORT_CONNECT_RESPONSE_BYTES = 8

_AMS_TCP_HEADER = struct.Struct("<HI")
_AMS_HEADER = struct.Struct("<6sH6sHHHIII")
_PORT_CONNECT_REQUEST = struct.Struct("<H")
_PORT_CONNECT_RESPONSE = struct.Struct("<6sH")

# --------------------------------------------------------------------------
# Command ids
# --------------------------------------------------------------------------

CMD_READ_DEVICE_INFO = 0x0001
CMD_READ = 0x0002
CMD_WRITE = 0x0003
CMD_READ_STATE = 0x0004
CMD_WRITE_CONTROL = 0x0005
CMD_READ_WRITE = 0x0009

# --------------------------------------------------------------------------
# State flags
# --------------------------------------------------------------------------

STATE_FLAG_REQUEST = 0x0004
STATE_FLAG_RESPONSE = 0x0005

# --------------------------------------------------------------------------
# Error codes -- AMS header channel (routing)
# --------------------------------------------------------------------------

AMS_ERR_NONE = 0x0
AMS_ERR_TARGET_PORT_NOT_FOUND = 0x6
AMS_ERR_TARGET_MACHINE_NOT_FOUND = 0x7
AMS_ERR_UNKNOWN_COMMAND_ID = 0x8
AMS_ERR_HOST_UNREACHABLE = 0x1B

# --------------------------------------------------------------------------
# Error codes -- ADS `Result` channel (device)
# --------------------------------------------------------------------------

ADS_ERR_NONE = 0x0
ADS_ERR_SERVICE_NOT_SUPPORTED = 0x701
ADS_ERR_INVALID_INDEX_GROUP = 0x702
ADS_ERR_NOT_PERMITTED = 0x704
ADS_ERR_PARAMETER_SIZE = 0x705
ADS_ERR_INVALID_PARAMETER_VALUES = 0x70B
ADS_ERR_SYMBOL_NOT_FOUND = 0x710
ADS_ERR_INVALID_STATE = 0x712

# --------------------------------------------------------------------------
# Index groups
# --------------------------------------------------------------------------

#: Handle by name, via ReadWrite: write the NUL-terminated name, read 4.
IG_SYM_HANDLE_BY_NAME = 0xF003

#: Value by handle, via Read and Write: offset = handle, length = the size.
IG_SYM_VALUE_BY_HANDLE = 0xF005

#: Release a handle, via Write: data = the handle.
IG_SYM_RELEASE_HANDLE = 0xF006

#: Symbol info by name, via ReadWrite: write the NUL-terminated name, read
#: an `AdsSymbolEntry`.
IG_SYM_INFO_BY_NAME_EX = 0xF009

#: How much a symbol-info request offers to read. A runtime answers with the
#: entry's own length; the double refuses a read shorter than the entry, and
#: 1024 bytes is what its own tests offer. Pinned as a literal by `-k wire`.
SYMBOL_INFO_READ_LENGTH = 1024

#: A handle on the wire.
HANDLE_BYTES = 4

# --------------------------------------------------------------------------
# ADS state
# --------------------------------------------------------------------------

ADSSTATE_INVALID = 0
ADSSTATE_IDLE = 1
ADSSTATE_RESET = 2
ADSSTATE_INIT = 3
ADSSTATE_START = 4
ADSSTATE_RUN = 5
ADSSTATE_STOP = 6
ADSSTATE_SAVECFG = 7
ADSSTATE_LOADCFG = 8
ADSSTATE_POWERFAILURE = 9
ADSSTATE_POWERGOOD = 10
ADSSTATE_ERROR = 11
ADSSTATE_SHUTDOWN = 12
ADSSTATE_SUSPEND = 13
ADSSTATE_RESUME = 14
ADSSTATE_CONFIG = 15
ADSSTATE_RECONFIG = 16
ADSSTATE_STOPPING = 17
ADSSTATE_INCOMPATIBLE = 18
ADSSTATE_EXCEPTION = 19

ADS_STATE_NAMES: dict[int, str] = {
    ADSSTATE_INVALID: "INVALID",
    ADSSTATE_IDLE: "IDLE",
    ADSSTATE_RESET: "RESET",
    ADSSTATE_INIT: "INIT",
    ADSSTATE_START: "START",
    ADSSTATE_RUN: "RUN",
    ADSSTATE_STOP: "STOP",
    ADSSTATE_SAVECFG: "SAVECFG",
    ADSSTATE_LOADCFG: "LOADCFG",
    ADSSTATE_POWERFAILURE: "POWERFAILURE",
    ADSSTATE_POWERGOOD: "POWERGOOD",
    ADSSTATE_ERROR: "ERROR",
    ADSSTATE_SHUTDOWN: "SHUTDOWN",
    ADSSTATE_SUSPEND: "SUSPEND",
    ADSSTATE_RESUME: "RESUME",
    ADSSTATE_CONFIG: "CONFIG",
    ADSSTATE_RECONFIG: "RECONFIG",
    ADSSTATE_STOPPING: "STOPPING",
    ADSSTATE_INCOMPATIBLE: "INCOMPATIBLE",
    ADSSTATE_EXCEPTION: "EXCEPTION",
}


def ads_state_name(state: int) -> str:
    """The documented name of an ADS state, or `UNKNOWN(n)` for one outside
    the table -- a report never fails to name what it saw."""
    return ADS_STATE_NAMES.get(state, f"UNKNOWN({state})")


# --------------------------------------------------------------------------
# ADST data-type ids, and the device identity
# --------------------------------------------------------------------------

ADST_INT16 = 2
ADST_INT32 = 3
ADST_REAL32 = 4
ADST_REAL64 = 5
ADST_UINT8 = 17
ADST_UINT16 = 18
ADST_UINT32 = 19
ADST_INT64 = 20
ADST_STRING = 30
ADST_BIT = 33

#: TwinCAT strings are single-byte windows-1252, NUL-padded on the wire.
STRING_ENCODING = "windows-1252"

#: ReadDeviceInfo's name field, NUL-padded to 16 bytes.
DEVICE_NAME_BYTES = 16

# --------------------------------------------------------------------------
# Errors
# --------------------------------------------------------------------------


class AdsClientError(Exception):
    """Base class for what the client raises once a connection exists.

    Two things a caller must know are NOT under it (`P16R-B`, closing the
    review's `P16M2-04`). `connect_to_router` raises the socket's own
    `OSError` -- refused, unreachable, timed out -- BY DESIGN, exactly as
    the standard library does; `test_sitl_ads_client.py` pins that contract
    and the run executor catches `OSError` beside this class at the connect.
    And the codec's own exceptions, `CODEC_ERRORS` below, leave
    `PlcType.encode` as themselves; `AdsConnection.write_symbol` raises them
    as this class, so on the write path everything the client raises IS
    under it, and a caller that catches this class around a write catches a
    value the wire cannot carry.
    """


class AmsError(AdsClientError):
    """A non-zero error code in the AMS header: the ROUTER answered, and
    could not reach the target. `0x6` target port not found, `0x7` target
    machine not found, `0x8` unknown command id."""

    def __init__(self, code: int) -> None:
        self.code = code
        super().__init__(f"AMS error 0x{code:X} in the reply header")


class AdsError(AdsClientError):
    """A non-zero `Result` word: the DEVICE answered, and refused. `0x701`
    service not supported, `0x702` invalid index group, `0x704` not
    permitted, `0x705` parameter size, `0x710` symbol not found."""

    def __init__(self, code: int) -> None:
        self.code = code
        super().__init__(f"ADS error 0x{code:X} in the reply's Result word")


class AdsTimeout(AdsClientError):
    """No reply within the deadline. Over the network this is what a
    missing static route on the PLC looks like -- silence, not a code."""


class AdsProtocolError(AdsClientError):
    """The peer answered something that is not a well-formed reply: a frame
    under 32 AMS bytes or over the cap, a stray invoke id, a length word
    that does not match the bytes, a connection closed mid-frame."""


# --------------------------------------------------------------------------
# AMS Net ID -- the interlock's grammar, character for character
# --------------------------------------------------------------------------

#: Six dot-separated decimal octets, each 0-255, each in its one canonical
#: spelling -- the grammar `AdsTarget.ams_net_id` enforces in
#: `backend/app/sitl/interlock.py`. Repeated here rather than imported so
#: this module stays free of the interlock, and pinned equal by `-k wire`.
_AMS_OCTET = re.compile(r"^(0|[1-9][0-9]{0,2})$")
_AMS_OCTET_COUNT = 6


def parse_ams_net_id(text: str) -> bytes:
    """Six dot-separated decimal octets to the six wire bytes, in order."""
    octets = text.split(".")
    # `fullmatch`, not `match`: `$` would accept a trailing newline.
    if len(octets) != _AMS_OCTET_COUNT or not all(
        _AMS_OCTET.fullmatch(octet) and int(octet) <= 255 for octet in octets
    ):
        raise AdsClientError(
            "an AMS Net ID is six dot-separated decimal octets, each 0-255, "
            f"for example 127.0.0.1.1.1; got {text!r}"
        )
    return bytes(int(octet) for octet in octets)


def format_ams_net_id(raw: bytes) -> str:
    """The six wire bytes back to their dotted form."""
    if len(raw) != _AMS_OCTET_COUNT:
        raise AdsProtocolError(f"an AMS Net ID is {_AMS_OCTET_COUNT} bytes; got {len(raw)}")
    return ".".join(str(octet) for octet in raw)


@dataclass(frozen=True, slots=True)
class AmsAddr:
    """One AMS address: a Net ID in its dotted form and a port."""

    net_id: str
    port: int

    @property
    def net_id_bytes(self) -> bytes:
        return parse_ams_net_id(self.net_id)


# --------------------------------------------------------------------------
# The AMS header
# --------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class AmsHeader:
    """The 32 bytes between the AMS/TCP header and the ADS payload, in wire
    order: target Net ID, target port, source Net ID, source port, command
    id, state flags, data length, error code, invoke id."""

    target_net_id: bytes
    target_port: int
    source_net_id: bytes
    source_port: int
    command_id: int
    state_flags: int
    data_length: int
    error_code: int
    invoke_id: int

    @classmethod
    def request(
        cls,
        target: AmsAddr,
        source: AmsAddr,
        command_id: int,
        data_length: int,
        invoke_id: int,
    ) -> AmsHeader:
        """A request header: the request flag, no error, the given invoke id."""
        return cls(
            target_net_id=target.net_id_bytes,
            target_port=target.port,
            source_net_id=source.net_id_bytes,
            source_port=source.port,
            command_id=command_id,
            state_flags=STATE_FLAG_REQUEST,
            data_length=data_length,
            error_code=AMS_ERR_NONE,
            invoke_id=invoke_id,
        )

    def pack(self) -> bytes:
        """The 32 wire bytes."""
        return _AMS_HEADER.pack(
            self.target_net_id,
            self.target_port,
            self.source_net_id,
            self.source_port,
            self.command_id,
            self.state_flags,
            self.data_length,
            self.error_code,
            self.invoke_id,
        )

    @classmethod
    def unpack(cls, raw: bytes) -> AmsHeader:
        """Read 32 wire bytes back into a header."""
        if len(raw) != AMS_HEADER_BYTES:
            raise AdsProtocolError(f"an AMS header is {AMS_HEADER_BYTES} bytes; got {len(raw)}")
        (
            target_net_id,
            target_port,
            source_net_id,
            source_port,
            command_id,
            state_flags,
            data_length,
            error_code,
            invoke_id,
        ) = _AMS_HEADER.unpack(raw)
        return cls(
            target_net_id=target_net_id,
            target_port=target_port,
            source_net_id=source_net_id,
            source_port=source_port,
            command_id=command_id,
            state_flags=state_flags,
            data_length=data_length,
            error_code=error_code,
            invoke_id=invoke_id,
        )

    def reply(self, error_code: int, data_length: int) -> AmsHeader:
        """The header a peer answers this one with: source and target
        swapped, command id and invoke id echoed, the response flag set.
        What a test expects back, and what a router sends -- it answers as
        the address the client asked for, even when no such target exists."""
        return AmsHeader(
            target_net_id=self.source_net_id,
            target_port=self.source_port,
            source_net_id=self.target_net_id,
            source_port=self.target_port,
            command_id=self.command_id,
            state_flags=STATE_FLAG_RESPONSE,
            data_length=data_length,
            error_code=error_code,
            invoke_id=self.invoke_id,
        )


# --------------------------------------------------------------------------
# Frames
# --------------------------------------------------------------------------


def encode_frame(header: AmsHeader, data: bytes) -> bytes:
    """One complete command frame: AMS/TCP header, AMS header, payload."""
    return _AMS_TCP_HEADER.pack(AMS_TCP_COMMAND, AMS_HEADER_BYTES + len(data)) + header.pack() + data


def decode_tcp_header(raw: bytes) -> tuple[int, int]:
    """The reserved word and the declared byte count of a 6-byte AMS/TCP
    header. The reserved word is returned so the caller can act on it:
    skip a frame under one of the two router words, refuse any other word
    but the one expected as a protocol error."""
    if len(raw) != AMS_TCP_HEADER_BYTES:
        raise AdsProtocolError(f"an AMS/TCP header is {AMS_TCP_HEADER_BYTES} bytes; got {len(raw)}")
    reserved, length = _AMS_TCP_HEADER.unpack(raw)
    return int(reserved), int(length)


def encode_port_connect(requested: int = 0) -> bytes:
    """The port-registration request: `00 10 02 00 00 00` then the requested
    port as `u16` (0 = the router chooses)."""
    return _AMS_TCP_HEADER.pack(
        AMS_TCP_PORT_CONNECT, PORT_CONNECT_REQUEST_BYTES
    ) + _PORT_CONNECT_REQUEST.pack(requested)


def decode_port_connect(data: bytes) -> AmsAddr:
    """The 8 bytes after a registration response's header: the router's
    own Net ID and the port it assigned, which become the source address."""
    if len(data) != PORT_CONNECT_RESPONSE_BYTES:
        raise AdsProtocolError(
            f"a port-registration response carries {PORT_CONNECT_RESPONSE_BYTES} bytes; "
            f"got {len(data)}"
        )
    raw_net_id, port = _PORT_CONNECT_RESPONSE.unpack(data)
    return AmsAddr(format_ams_net_id(raw_net_id), int(port))


# --------------------------------------------------------------------------
# Command payloads -- `Result` first in every response, always
# --------------------------------------------------------------------------

_RESULT = struct.Struct("<I")
_DEVICE_INFO_RESPONSE = struct.Struct("<BBH16s")
_INDEXED_REQUEST = struct.Struct("<III")
_READ_WRITE_REQUEST = struct.Struct("<IIII")
_LENGTH = struct.Struct("<I")
_READ_STATE_RESPONSE = struct.Struct("<HH")
_WRITE_CONTROL_REQUEST = struct.Struct("<HHI")
_HANDLE = struct.Struct("<I")


@dataclass(frozen=True, slots=True)
class DeviceInfo:
    """What ReadDeviceInfo answers: a name and a three-part version."""

    name: str
    major: int
    minor: int
    build: int

    @property
    def version(self) -> str:
        """`3.1.4024` for major 3, minor 1, build 4024."""
        return f"{self.major}.{self.minor}.{self.build}"


@dataclass(frozen=True, slots=True)
class DeviceState:
    """What ReadState answers: the ADS state and the device state."""

    ads_state: int
    device_state: int


@dataclass(frozen=True, slots=True)
class ReadData:
    """The bytes a Read or ReadWrite answered with, after `Result` and `length`."""

    data: bytes


@dataclass(frozen=True, slots=True)
class WriteAck:
    """A Write or WriteControl answered with `Result` 0 and nothing after it."""


def _after_result(payload: bytes) -> bytes:
    """`Result` first, always: raise `AdsError` on a non-zero word and hand
    back what follows it. Nothing after `Result` is looked at before this."""
    if len(payload) < _RESULT.size:
        raise AdsProtocolError(
            f"a response carries a {_RESULT.size}-byte Result word first; got {len(payload)} bytes"
        )
    (code,) = _RESULT.unpack(payload[: _RESULT.size])
    if code != ADS_ERR_NONE:
        raise AdsError(int(code))
    return payload[_RESULT.size :]


def _length_then_data(rest: bytes) -> bytes:
    """A `length` word and exactly that many bytes -- trusted only after
    `Result`, and only when the bytes are really there."""
    if len(rest) < _LENGTH.size:
        raise AdsProtocolError(f"a read response carries a length word; got {len(rest)} bytes")
    (length,) = _LENGTH.unpack(rest[: _LENGTH.size])
    data = rest[_LENGTH.size :]
    if len(data) != length:
        raise AdsProtocolError(f"the reply declares {length} data bytes and carries {len(data)}")
    return data


def encode_read_device_info_request() -> bytes:
    """ReadDeviceInfo carries no payload."""
    return b""


def decode_read_device_info_response(payload: bytes) -> DeviceInfo:
    """`Result`; major u8; minor u8; build u16; name u8[16] NUL-padded."""
    rest = _after_result(payload)
    if len(rest) != _DEVICE_INFO_RESPONSE.size:
        raise AdsProtocolError(
            f"a device-info response carries {_DEVICE_INFO_RESPONSE.size} bytes after "
            f"Result; got {len(rest)}"
        )
    major, minor, build, raw_name = _DEVICE_INFO_RESPONSE.unpack(rest)
    name = raw_name.split(b"\x00", 1)[0].decode(STRING_ENCODING, errors="replace")
    return DeviceInfo(name=name, major=int(major), minor=int(minor), build=int(build))


def encode_read_request(group: int, offset: int, length: int) -> bytes:
    """Read: index group, index offset, length to read."""
    return _INDEXED_REQUEST.pack(group, offset, length)


def decode_read_response(payload: bytes) -> ReadData:
    """`Result`; length u32; data."""
    return ReadData(_length_then_data(_after_result(payload)))


def encode_write_request(group: int, offset: int, data: bytes) -> bytes:
    """Write: index group, index offset, length, then the data itself."""
    return _INDEXED_REQUEST.pack(group, offset, len(data)) + data


def decode_write_response(payload: bytes) -> WriteAck:
    """`Result` and nothing after it."""
    _after_result(payload)
    return WriteAck()


def encode_read_state_request() -> bytes:
    """ReadState carries no payload."""
    return b""


def decode_read_state_response(payload: bytes) -> DeviceState:
    """`Result`; ADS state u16; device state u16."""
    rest = _after_result(payload)
    if len(rest) != _READ_STATE_RESPONSE.size:
        raise AdsProtocolError(
            f"a read-state response carries {_READ_STATE_RESPONSE.size} bytes after "
            f"Result; got {len(rest)}"
        )
    ads_state, device_state = _READ_STATE_RESPONSE.unpack(rest)
    return DeviceState(ads_state=int(ads_state), device_state=int(device_state))


def encode_write_control_request(ads_state: int, device_state: int = 0, data: bytes = b"") -> bytes:
    """WriteControl: ADS state u16, device state u16, length u32, data."""
    return _WRITE_CONTROL_REQUEST.pack(ads_state, device_state, len(data)) + data


def decode_write_control_response(payload: bytes) -> WriteAck:
    """`Result` and nothing after it."""
    _after_result(payload)
    return WriteAck()


def encode_read_write_request(group: int, offset: int, read_length: int, data: bytes) -> bytes:
    """ReadWrite: index group, index offset, read length, write length, data."""
    return _READ_WRITE_REQUEST.pack(group, offset, read_length, len(data)) + data


def decode_read_write_response(payload: bytes) -> ReadData:
    """`Result`; length u32; data."""
    return ReadData(_length_then_data(_after_result(payload)))


def encode_handle(handle: int) -> bytes:
    """A handle as the 4 wire bytes a release or a by-handle offset carries."""
    return _HANDLE.pack(handle)


def decode_handle(data: bytes) -> int:
    """The 4 bytes a handle-by-name request reads back."""
    if len(data) != HANDLE_BYTES:
        raise AdsProtocolError(f"a handle is {HANDLE_BYTES} bytes; got {len(data)}")
    (handle,) = _HANDLE.unpack(data)
    return int(handle)


def wire_name(name: str) -> bytes:
    """A symbol name as the by-name groups take it: encoded, NUL-terminated."""
    return name.encode(STRING_ENCODING, errors="replace") + b"\x00"


# --------------------------------------------------------------------------
# The symbol entry -- what info-by-name answers
# --------------------------------------------------------------------------

#: `AdsSymbolEntry`'s fixed header: six `u32` then three `u16`, 30 bytes,
#: then the name, the type and the comment, each NUL-terminated.
_SYMBOL_ENTRY_HEADER = struct.Struct("<IIIIIIHHH")
SYMBOL_ENTRY_HEADER_BYTES = _SYMBOL_ENTRY_HEADER.size


@dataclass(frozen=True, slots=True)
class SymbolEntry:
    """One symbol as the runtime describes it: where it lives, how big it is,
    what type it carries."""

    entry_length: int
    index_group: int
    index_offset: int
    size: int
    data_type: int
    flags: int
    name: str
    type_name: str
    comment: str

    @classmethod
    def decode(cls, data: bytes) -> SymbolEntry:
        """The bytes a ReadWrite on `IG_SYM_INFO_BY_NAME_EX` answered with."""
        if len(data) < SYMBOL_ENTRY_HEADER_BYTES:
            raise AdsProtocolError(
                f"a symbol entry starts with {SYMBOL_ENTRY_HEADER_BYTES} bytes; got {len(data)}"
            )
        (
            entry_length,
            index_group,
            index_offset,
            size,
            data_type,
            flags,
            name_length,
            type_length,
            comment_length,
        ) = _SYMBOL_ENTRY_HEADER.unpack(data[:SYMBOL_ENTRY_HEADER_BYTES])
        strings = data[SYMBOL_ENTRY_HEADER_BYTES:]
        needed = name_length + type_length + comment_length + 3
        if len(strings) < needed:
            raise AdsProtocolError(
                f"a symbol entry declares {needed} string bytes and carries {len(strings)}"
            )
        name = strings[:name_length]
        type_name = strings[name_length + 1 : name_length + 1 + type_length]
        comment_start = name_length + 1 + type_length + 1
        comment = strings[comment_start : comment_start + comment_length]
        return cls(
            entry_length=int(entry_length),
            index_group=int(index_group),
            index_offset=int(index_offset),
            size=int(size),
            data_type=int(data_type),
            flags=int(flags),
            name=name.decode(STRING_ENCODING, errors="replace"),
            type_name=type_name.decode(STRING_ENCODING, errors="replace"),
            comment=comment.decode(STRING_ENCODING, errors="replace"),
        )


# --------------------------------------------------------------------------
# The ten PLC types
# --------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class PlcType:
    """One PLC data type: its declared name, its wire size, how to pack it,
    and the ADST id the symbol entry carries. `STRING(n)` is the one
    parameterised type: `n` characters occupy `n + 1` bytes, NUL-padded."""

    name: str
    size: int
    struct_format: str
    adst_id: int
    length: int | None = None

    @property
    def is_string(self) -> bool:
        return self.length is not None

    def encode(self, value: Any) -> bytes:
        """A Python value to exactly `size` wire bytes.

        Raises:
            UnicodeEncodeError: a `STRING` value holds a character that
                windows-1252 cannot spell. The encode is STRICT (`P16R-B`,
                closing intake C39's codec half, `P16M2-01`): the lenient
                form wrote a question mark to the controller in that
                character's place, so the bytes the target held were not
                the bytes a person approved -- `0144` decision 2's promise,
                broken at the last layer with no error anywhere. The error
                carries the position; `AdsConnection.write_symbol` raises it
                as `AdsClientError`.
            struct.error, OverflowError, TypeError: a fixed-size value the
                format cannot pack, as `struct.pack` reports it.

        A `STRING` longer than its declared length is still truncated here
        (the review's `P16M2-05`, a candidate); the run executor's value
        check refuses that case before the first write.
        """
        if self.length is not None:
            text = "" if value is None else str(value)
            raw = text.encode(STRING_ENCODING)[: self.length]
            return raw + b"\x00" * (self.size - len(raw))
        return struct.pack(self.struct_format, value)

    def decode(self, raw: bytes) -> Any:
        """Exactly `size` wire bytes back to a Python value."""
        if len(raw) != self.size:
            raise AdsProtocolError(f"{self.name} is {self.size} bytes; got {len(raw)}")
        if self.length is not None:
            return raw.split(b"\x00", 1)[0].decode(STRING_ENCODING, errors="replace")
        return struct.unpack(self.struct_format, raw)[0]


#: What `PlcType.encode` raises for a value it cannot carry, as one name:
#: `struct.pack`'s three for a fixed-size value -- `struct.error` for a wrong
#: kind or an integer out of range, `OverflowError` for a float the format
#: cannot hold, `TypeError` as the standard library documents it -- and the
#: strict windows-1252 encode's `UnicodeEncodeError` for a `STRING` holding a
#: character the code page cannot spell. `AdsConnection.write_symbol` raises
#: exactly this set as `AdsClientError`; the run executor's value check
#: refuses the same set before the first write.
CODEC_ERRORS: tuple[type[Exception], ...] = (
    struct.error,
    OverflowError,
    TypeError,
    UnicodeEncodeError,
)

BOOL = PlcType("BOOL", 1, "<?", ADST_BIT)
BYTE = PlcType("BYTE", 1, "<B", ADST_UINT8)
INT = PlcType("INT", 2, "<h", ADST_INT16)
UINT = PlcType("UINT", 2, "<H", ADST_UINT16)
DINT = PlcType("DINT", 4, "<i", ADST_INT32)
UDINT = PlcType("UDINT", 4, "<I", ADST_UINT32)
LINT = PlcType("LINT", 8, "<q", ADST_INT64)
REAL = PlcType("REAL", 4, "<f", ADST_REAL32)
LREAL = PlcType("LREAL", 8, "<d", ADST_REAL64)


def string_type(length: int) -> PlcType:
    """`STRING(length)`: `length + 1` bytes on the wire."""
    if length < 0:
        raise AdsClientError(f"a STRING length is not negative; got {length}")
    return PlcType(f"STRING({length})", length + 1, "", ADST_STRING, length=length)


#: The nine fixed-size types by name; `STRING(n)` is derived from the entry.
FIXED_PLC_TYPES: dict[str, PlcType] = {
    plc_type.name: plc_type for plc_type in (BOOL, BYTE, INT, UINT, DINT, UDINT, LINT, REAL, LREAL)
}

#: `STRING(80)` is what a bare `STRING` declares in TwinCAT.
DEFAULT_STRING_LENGTH = 80

_STRING_TYPE_NAME = re.compile(r"^STRING(?:\((\d+)\))?$")


def plc_type_for(type_name: str, size: int) -> PlcType:
    """The codec for a symbol, chosen from its entry's type name and size.

    The size is checked against the name rather than trusted alone, so an
    entry whose two facts disagree is refused rather than half-decoded. An
    unknown name is `AdsClientError`: the ten types are the ten the double
    serves (`0134` decision 2), and a structure, an array or an enum is an
    addition under a later record.
    """
    fixed = FIXED_PLC_TYPES.get(type_name)
    if fixed is not None:
        if fixed.size != size:
            raise AdsClientError(f"{type_name} is {fixed.size} bytes; the entry says {size}")
        return fixed
    matched = _STRING_TYPE_NAME.fullmatch(type_name)
    if matched is None:
        raise AdsClientError(f"no codec for PLC type {type_name!r}")
    length = int(matched.group(1)) if matched.group(1) is not None else DEFAULT_STRING_LENGTH
    if size != length + 1:
        raise AdsClientError(f"STRING({length}) is {length + 1} bytes; the entry says {size}")
    return string_type(length)
