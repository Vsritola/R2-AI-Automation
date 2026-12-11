"""AMS/TCP and ADS wire layouts: named constants, the AMS header, and frame
encode/decode. Pure functions and data only -- this module opens no socket,
reads no clock and holds no state (block `P16-C`, record `0134` decision 2).

Every layout here is fixed by the `P16-C` brief's *The shapes* section, which
read them first-hand from the pyads 3.6.0 source (MIT; it bundles Beckhoff's
own `adslib` headers, MIT) and cross-checked them against Beckhoff InfoSys.
The executing session pins them as bytes in
`backend/tests/test_ads_simulator.py` (`-k frames`) rather than re-deriving
them, so the framing is checked against the record and not against the code
that produced it.

Two error channels, and they are not interchangeable (brief note 2):

* **Routing errors go in the AMS header's `error_code`** -- `0x6` target port
  not found, `0x7` target machine not found, `0x8` unknown command id. The
  data field is empty. A client reads the header first, as `adslib` does.
* **Device errors go in the ADS payload's leading `Result` word** -- `0x701`,
  `0x702`, `0x704`, `0x705`, `0x70B`, `0x710`. `Result` comes first in every
  response, including refusals, and a refusal carries nothing after it
  (brief note 3).

Little-endian throughout.
"""

from __future__ import annotations

import re
import struct
from dataclasses import dataclass

# --------------------------------------------------------------------------
# Framing
# --------------------------------------------------------------------------

#: The AMS/TCP header: `u16 reserved = 0` then `u32 length`, where length
#: counts the bytes that follow (the 32 AMS header bytes plus the payload).
AMS_TCP_HEADER_BYTES = 6

#: The AMS header proper.
AMS_HEADER_BYTES = 32

#: A frame whose declared length exceeds this closes the connection it
#: arrived on. One mebibyte is far above anything the six supported commands
#: can carry and far below anything worth buffering for a fake PLC.
MAX_FRAME_BYTES = 1 << 20

#: The TCP port a TwinCAT AMS router listens on. The standalone drill binds
#: it; the tests bind port 0. It is *not* part of an allowlist entry -- an
#: entry carries an AMS Net ID and an ADS port and nothing else (`0134`
#: decision 4), which is a design point this block hands to `P16-D`.
AMS_ROUTER_TCP_PORT = 48898

#: The AMS/TCP reserved words the double acts on (`0136` decision 3,
#: amending `0135` decision 1 row 9, which had the word read and not acted
#: on). `0x0000` carries a command frame. `0x1000` is the port-registration
#: handshake a raw client performs against a local router over loopback:
#: the request is length 2 carrying the requested port (0 = the router
#: chooses), the response length 8 carrying the router's own Net ID and the
#: assigned port, which the client then uses as its source address.
#: `0x0001` asks the router to drop the connection. Any other non-zero word
#: closes the connection too. Registration is OPTIONAL in the double: an
#: unregistered client is still answered, because that is what `P16-C`'s
#: own tests do and a real router's behaviour there is unconfirmed.
AMS_TCP_COMMAND = 0x0000
AMS_TCP_PORT_CONNECT = 0x1000
AMS_TCP_PORT_CLOSE = 0x0001
PORT_CONNECT_REQUEST_BYTES = 2
PORT_CONNECT_RESPONSE_BYTES = 8

#: The first port the double assigns to a client that let it choose. A
#: client that asked for a non-zero port is given that port.
FIRST_ASSIGNED_PORT = 32768

_AMS_TCP_HEADER = struct.Struct("<HI")
_AMS_HEADER = struct.Struct("<6sH6sHHHIII")
_PORT_CONNECT_REQUEST = struct.Struct("<H")
_PORT_CONNECT_RESPONSE = struct.Struct("<6sH")

# --------------------------------------------------------------------------
# Command ids
# --------------------------------------------------------------------------

CMD_INVALID = 0x0000
CMD_READ_DEVICE_INFO = 0x0001
CMD_READ = 0x0002
CMD_WRITE = 0x0003
CMD_READ_STATE = 0x0004
CMD_WRITE_CONTROL = 0x0005
CMD_ADD_DEVICE_NOTIFICATION = 0x0006
CMD_DELETE_DEVICE_NOTIFICATION = 0x0007
CMD_DEVICE_NOTIFICATION = 0x0008
CMD_READ_WRITE = 0x0009

#: The three notification commands. Each answers `0x701` *service not
#: supported* -- refused with the real ADS error, never stubbed (`0134`
#: decision 2). `CMD_DEVICE_NOTIFICATION` is a server-to-client command; a
#: client that sends one gets the same refusal.
NOTIFICATION_COMMANDS = frozenset(
    {
        CMD_ADD_DEVICE_NOTIFICATION,
        CMD_DELETE_DEVICE_NOTIFICATION,
        CMD_DEVICE_NOTIFICATION,
    }
)

# --------------------------------------------------------------------------
# State flags
# --------------------------------------------------------------------------

#: A request. Bit 2 set, response bit clear.
STATE_FLAG_REQUEST = 0x0004

#: A response: the request flag with bit 0 set.
STATE_FLAG_RESPONSE = 0x0005

# --------------------------------------------------------------------------
# Error codes -- AMS header channel (routing)
# --------------------------------------------------------------------------

AMS_ERR_NONE = 0x0
AMS_ERR_TARGET_PORT_NOT_FOUND = 0x6
AMS_ERR_TARGET_MACHINE_NOT_FOUND = 0x7
AMS_ERR_UNKNOWN_COMMAND_ID = 0x8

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

# --------------------------------------------------------------------------
# Index groups
# --------------------------------------------------------------------------

#: Handle by name, via ReadWrite.
IG_SYM_HANDLE_BY_NAME = 0xF003

#: Reserved on Beckhoff's own index-group page. Refused with `0x702`; it is
#: NOT a fourth served group (`0134` decision 2).
IG_SYM_VALUE_BY_NAME_RESERVED = 0xF004

#: Value by handle, via Read and Write.
IG_SYM_VALUE_BY_HANDLE = 0xF005

#: Release a handle, via Write.
IG_SYM_RELEASE_HANDLE = 0xF006

#: Symbol info by name, via ReadWrite.
IG_SYM_INFO_BY_NAME_EX = 0xF009

#: The sum-up groups. Every one is refused with `0x702`; batching is not in
#: this block's scope and a stub would be worse than a refusal.
IG_SUMUP_RANGE = range(0xF080, 0xF087)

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

#: The highest state WriteControl accepts. Anything above answers `0x70B`.
ADSSTATE_MAX = ADSSTATE_RECONFIG

# --------------------------------------------------------------------------
# ADST data-type ids
# --------------------------------------------------------------------------

ADST_INT16 = 2
ADST_INT32 = 3
ADST_REAL32 = 4
ADST_REAL64 = 5
ADST_INT8 = 16
ADST_UINT8 = 17
ADST_UINT16 = 18
ADST_UINT32 = 19
ADST_INT64 = 20
ADST_UINT64 = 21
ADST_STRING = 30
ADST_BIT = 33

# --------------------------------------------------------------------------
# Device identity
# --------------------------------------------------------------------------

#: The name ReadDeviceInfo answers, NUL-padded to 16 bytes on the wire. It
#: says what this is: a simulation, never a real runtime.
DEVICE_NAME = "SimulatedPLC"
DEVICE_NAME_BYTES = 16
DEVICE_VERSION_MAJOR = 3
DEVICE_VERSION_MINOR = 1
DEVICE_VERSION_BUILD = 4024

#: The ADS port of TC3 PLC runtime 1 -- the standalone default and the value
#: the blueprint's *"default 851, localhost"* panel names.
DEFAULT_ADS_PORT = 851

#: The AMS Net ID the blueprint names for a local runtime.
DEFAULT_AMS_NET_ID = "127.0.0.1.1.1"

# --------------------------------------------------------------------------
# AMS Net ID
# --------------------------------------------------------------------------

#: Six dot-separated decimal octets, each 0-255 -- character for character
#: the grammar `AdsTarget.ams_net_id` enforces in
#: `backend/app/sitl/interlock.py` (brief F8). The double is identified by
#: exactly the `(ams_net_id, port)` pair an allowlist entry carries, so the
#: two grammars must not drift apart.
_AMS_OCTET = re.compile(r"^(0|[1-9][0-9]{0,2})$")
_AMS_OCTET_COUNT = 6


class AmsNetIdError(ValueError):
    """A string that is not six dot-separated decimal octets, each 0-255."""


def parse_ams_net_id(text: str) -> bytes:
    """Six dot-separated decimal octets to the six wire bytes, in order.

    `127.0.0.1.1.1` becomes `b"\\x7f\\x00\\x00\\x01\\x01\\x01"`.
    """
    octets = text.split(".")
    # `fullmatch`, not `match`: `$` would accept a trailing newline. Same
    # reason the interlock's validator uses it.
    if len(octets) != _AMS_OCTET_COUNT or not all(
        _AMS_OCTET.fullmatch(octet) and int(octet) <= 255 for octet in octets
    ):
        raise AmsNetIdError(
            "an AMS Net ID is six dot-separated decimal octets, each 0-255, "
            f"for example {DEFAULT_AMS_NET_ID}; got {text!r}"
        )
    return bytes(int(octet) for octet in octets)


def format_ams_net_id(raw: bytes) -> str:
    """The six wire bytes back to their dotted form."""
    if len(raw) != _AMS_OCTET_COUNT:
        raise AmsNetIdError(f"an AMS Net ID is {_AMS_OCTET_COUNT} bytes; got {len(raw)}")
    return ".".join(str(octet) for octet in raw)


# --------------------------------------------------------------------------
# The AMS header
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class AmsHeader:
    """The 32 bytes between the AMS/TCP header and the ADS payload.

    Field order is the wire order and is pinned byte-for-byte by the `frames`
    tests: target Net ID, target port, source Net ID, source port, command id,
    state flags, data length, error code, invoke id.
    """

    target_net_id: bytes
    target_port: int
    source_net_id: bytes
    source_port: int
    command_id: int
    state_flags: int
    data_length: int
    error_code: int
    invoke_id: int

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
            raise ValueError(f"an AMS header is {AMS_HEADER_BYTES} bytes; got {len(raw)}")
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
        """The response header for this request: source and target swapped,
        command id and invoke id echoed, the response state flag set.

        A routing refusal uses the same swap, which is what a real router
        does -- it answers *as* the address the client asked for, even when
        no such target exists.
        """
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
    """One complete frame: AMS/TCP header, AMS header, payload.

    The AMS/TCP length counts the AMS header plus the payload. `header`'s own
    `data_length` is written as given -- callers build it with `reply()`,
    which sets it from the payload they are about to send.
    """
    return _AMS_TCP_HEADER.pack(0, AMS_HEADER_BYTES + len(data)) + header.pack() + data


def decode_tcp_header(raw: bytes) -> tuple[int, int]:
    """The reserved word and the declared byte count of a 6-byte AMS/TCP
    header. Since `P16-D` (`0136` decision 3) the server acts on the word:
    `0` is a command frame, `0x1000` a port registration, `0x0001` a close,
    anything else closes the connection."""
    if len(raw) != AMS_TCP_HEADER_BYTES:
        raise ValueError(f"an AMS/TCP header is {AMS_TCP_HEADER_BYTES} bytes; got {len(raw)}")
    reserved, length = _AMS_TCP_HEADER.unpack(raw)
    return int(reserved), int(length)


def decode_frame_header(raw: bytes) -> int:
    """The declared byte count alone, for a caller that has already looked
    at the reserved word through `decode_tcp_header`. Kept beside it because
    the length is still what keeps a reader in sync with the stream."""
    return decode_tcp_header(raw)[1]


def decode_port_connect_request(data: bytes) -> int:
    """The requested port carried by a registration frame: `u16`, 0 = any."""
    if len(data) != PORT_CONNECT_REQUEST_BYTES:
        raise ValueError(
            f"a port-registration request carries {PORT_CONNECT_REQUEST_BYTES} bytes; got {len(data)}"
        )
    (requested,) = _PORT_CONNECT_REQUEST.unpack(data)
    return int(requested)


def encode_port_connect_response(net_id: bytes, port: int) -> bytes:
    """The registration answer: reserved word `0x1000`, length 8, then the
    router's own Net ID and the assigned port -- `00 10 08 00 00 00 <netid
    x6> <port lo> <port hi>`."""
    return _AMS_TCP_HEADER.pack(
        AMS_TCP_PORT_CONNECT, PORT_CONNECT_RESPONSE_BYTES
    ) + _PORT_CONNECT_RESPONSE.pack(net_id, port)


def result(code: int) -> bytes:
    """A refusal payload: the `Result` word alone, nothing after it."""
    return struct.pack("<I", code)
