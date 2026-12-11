"""The product's own AMS/TCP client: one blocking socket with a deadline on
every operation, opened only on a target the Production Safety Interlock
returned (block `P16-D`, record `0136` decisions 2 and 3).

**It takes the capability and never an address** (`0132` standing obligation
3). `open_ads_connection` is annotated on the capability type the guard
returns and constructs nothing: a client cannot be opened on a target the
guard did not return, and the node-granular token pin in
`test_sitl_interlock.py` keeps that type's bare name an import or an
annotation everywhere under `backend/app/` -- this docstring included, which
is why it does not spell the name.

**The endpoint is `host:48898`, and there is exactly one way to point the
client anywhere else** (`0136` decision 3). `ROUTER_TCP_PORT` is the constant
below; the `router_port` keyword on the two entry points -- this module's
`open_ads_connection` and `preflight.run_preflight` -- is the test seam, and
`None` means the constant read AT CALL TIME so a monkeypatched constant is
honoured. No environment variable, no configuration key and no request field
names a TCP port or a host, and no product call passes the keyword; an AST
pin in `test_sitl_ads_client.py` (`-k hygiene`) asserts both.

**Two source-address modes, chosen by whether `host` is loopback
(`127.0.0.0/8`) and by nothing else.** Over loopback the client registers
with the local router first -- reserved word `0x1000`, requested port 0 --
and uses the Net ID and port the router assigns; that is Beckhoff's own
loopback feature as every raw client uses it, and the double learned the
handshake so it is testable in CI. Over any other host no registration is
attempted (its acceptance by a remote router is unconfirmed): the source is
this machine's own IPv4 address plus `.1.1` at the fixed port
`PRODUCT_AMS_PORT`, which is `adslib`'s own convention and the shape an
engineer expects in the static route the pre-flight tells them to add.

**The product never adds a route.** No UDP socket, no route port, no route
management of any kind, however spelled; the pre-flight report names the
route to add by hand.

Every reply is read **header first**: an AMS error in the header raises
`AmsError` before `Result` is looked at; a non-zero `Result` raises
`AdsError` before `length` is trusted; a frame under 32 AMS bytes, over the
cap, or carrying an invoke id other than the one outstanding is
`AdsProtocolError` and closes the connection. A frame under one of the two
router words -- `0x1001` router notification, `0x1002` get-local-Net-ID --
is read to its declared length and discarded, as the brief fixes, and the
wait for the reply continues; any other foreign word is a protocol error.

**The request deadline is per operation, not per read.** The socket timeout
is re-armed with the REMAINING budget before every read, so a peer that
trickles bytes cannot hold a request thread past `REQUEST_TIMEOUT_S`; a
budget that runs out mid-frame is `AdsTimeout`. A connection lives for one
`with` block; nothing pools.
"""

from __future__ import annotations

import ipaddress
import socket
import time
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from backend.app.sitl.ams import (
    AMS_ERR_NONE,
    AMS_HEADER_BYTES,
    AMS_TCP_COMMAND,
    AMS_TCP_HEADER_BYTES,
    AMS_TCP_IGNORED_WORDS,
    AMS_TCP_PORT_CONNECT,
    CMD_READ,
    CMD_READ_DEVICE_INFO,
    CMD_READ_STATE,
    CMD_READ_WRITE,
    CMD_WRITE,
    CMD_WRITE_CONTROL,
    CODEC_ERRORS,
    HANDLE_BYTES,
    IG_SYM_HANDLE_BY_NAME,
    IG_SYM_INFO_BY_NAME_EX,
    IG_SYM_RELEASE_HANDLE,
    IG_SYM_VALUE_BY_HANDLE,
    MAX_FRAME_BYTES,
    PORT_CONNECT_RESPONSE_BYTES,
    SYMBOL_INFO_READ_LENGTH,
    AdsClientError,
    AdsProtocolError,
    AdsTimeout,
    AmsAddr,
    AmsError,
    AmsHeader,
    DeviceInfo,
    SymbolEntry,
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
    plc_type_for,
    wire_name,
)
from backend.app.sitl.interlock import AllowlistedTarget

#: The TCP port a TwinCAT AMS router listens on. The ONLY way to connect
#: elsewhere is the `router_port` keyword below, which product code never
#: passes (`0136` decision 3).
ROUTER_TCP_PORT = 48898

#: The fixed source AMS port over the network -- the port an engineer sees
#: in the static route the pre-flight tells them to add. Over loopback the
#: router assigns one instead.
PRODUCT_AMS_PORT = 32750

#: What the network-mode source Net ID appends to this machine's IPv4
#: address: `adslib`'s own convention.
NETWORK_NET_ID_SUFFIX = ".1.1"

#: Seconds. Each is a deadline: nothing here may block a request thread or
#: a CI leg, and no test-timeout plugin is pinned to catch it if it did.
CONNECT_TIMEOUT_S = 3.0
REQUEST_TIMEOUT_S = 5.0


def is_loopback_host(host: str) -> bool:
    """`127.0.0.0/8`, decided by `ipaddress` and by nothing else."""
    return ipaddress.IPv4Address(host).is_loopback


def resolve_router_port(router_port: int | None) -> int:
    """`None` means `ROUTER_TCP_PORT`, read here and now -- so a test that
    monkeypatches the constant is honoured, and no default evaluated at
    definition time can freeze 48898 into a signature. The pre-flight asks
    this rather than copying the constant, so what its report names as the
    TCP port is the port the connection actually went to."""
    return ROUTER_TCP_PORT if router_port is None else router_port


def connect_to_router(host: str, router_port: int | None = None) -> socket.socket:
    """TCP to `host:router_port` under `CONNECT_TIMEOUT_S`, the request
    deadline set on the socket for everything after. Raises `OSError` --
    refused, unreachable, timed out -- exactly as the standard library does;
    the pre-flight turns that into a step, and the routes never see it."""
    sock = socket.create_connection(
        (host, resolve_router_port(router_port)), timeout=CONNECT_TIMEOUT_S
    )
    sock.settimeout(REQUEST_TIMEOUT_S)
    return sock


def _deadline() -> float:
    """The instant one operation must be complete by: the request deadline,
    read from the module at call time, from now."""
    return time.monotonic() + REQUEST_TIMEOUT_S


def _send(sock: socket.socket, raw: bytes) -> None:
    try:
        sock.settimeout(REQUEST_TIMEOUT_S)
        sock.sendall(raw)
    except TimeoutError as exc:
        raise AdsTimeout(f"no room to send within {REQUEST_TIMEOUT_S:g}s") from exc
    except OSError as exc:
        raise AdsProtocolError(f"the connection failed while sending: {exc}") from exc


def _receive_exactly(sock: socket.socket, count: int, deadline: float) -> bytes:
    """Exactly `count` bytes before `deadline`, a `time.monotonic()` instant.
    The socket timeout is re-armed with the remaining budget before every
    read, so the deadline bounds the whole operation and not each read on
    its own. The peer closing early is a protocol error -- a reply was owed
    and did not arrive whole."""
    chunks: list[bytes] = []
    remaining = count
    while remaining > 0:
        budget = deadline - time.monotonic()
        if budget <= 0:
            raise AdsTimeout(f"no reply within {REQUEST_TIMEOUT_S:g}s")
        sock.settimeout(budget)
        try:
            chunk = sock.recv(remaining)
        except TimeoutError as exc:
            raise AdsTimeout(f"no reply within {REQUEST_TIMEOUT_S:g}s") from exc
        except OSError as exc:
            raise AdsProtocolError(f"the connection failed while receiving: {exc}") from exc
        if not chunk:
            raise AdsProtocolError("the peer closed the connection before the reply was whole")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def _read_frame_header(sock: socket.socket, deadline: float) -> tuple[int, int]:
    """The next AMS/TCP header the caller should act on. A frame under one
    of the two router words is read to its declared length and discarded,
    as the brief fixes, and the wait continues under the same deadline;
    every other word is returned for the caller to accept or refuse."""
    while True:
        reserved, length = decode_tcp_header(
            _receive_exactly(sock, AMS_TCP_HEADER_BYTES, deadline)
        )
        if reserved not in AMS_TCP_IGNORED_WORDS:
            return reserved, length
        if length > MAX_FRAME_BYTES:
            raise AdsProtocolError(
                f"a router frame under reserved word 0x{reserved:04X} declaring {length} bytes"
            )
        if length:
            _receive_exactly(sock, length, deadline)


def register_with_router(sock: socket.socket) -> AmsAddr:
    """The loopback handshake: ask the router for a port and adopt the Net
    ID and port it answers with as this connection's source address. One
    operation, one deadline."""
    deadline = _deadline()
    _send(sock, encode_port_connect(0))
    reserved, length = _read_frame_header(sock, deadline)
    if reserved != AMS_TCP_PORT_CONNECT or length != PORT_CONNECT_RESPONSE_BYTES:
        raise AdsProtocolError(
            "the router did not answer the port registration: reserved word "
            f"0x{reserved:04X}, length {length}"
        )
    return decode_port_connect(_receive_exactly(sock, length, deadline))


def network_source_address(sock: socket.socket) -> AmsAddr:
    """The fixed source over the network: the connected socket's own IPv4
    address plus `.1.1`, at `PRODUCT_AMS_PORT`. Nothing is sent."""
    own_address = str(sock.getsockname()[0])
    return AmsAddr(own_address + NETWORK_NET_ID_SUFFIX, PRODUCT_AMS_PORT)


def source_address_for(sock: socket.socket, host: str) -> AmsAddr:
    """The one branch on `host`: register over loopback, derive otherwise."""
    if is_loopback_host(host):
        return register_with_router(sock)
    return network_source_address(sock)


class AdsConnection:
    """One open connection to one target, speaking the six commands.

    Every request carries a fresh invoke id and the reply is read header
    first. The typed pair `read_symbol` / `write_symbol` is the recipe a
    real runtime serves -- info, handle, value, release -- and is what
    `P16-G`'s executor calls.
    """

    def __init__(self, sock: socket.socket, *, source: AmsAddr, target: AmsAddr) -> None:
        self._socket = sock
        self.source = source
        self.target = target
        self._invoke_id = 0
        self._open = True

    @property
    def is_open(self) -> bool:
        return self._open

    def close(self) -> None:
        self._open = False
        self._socket.close()

    # -- one request, one reply ---------------------------------------------

    def request(self, command_id: int, data: bytes = b"") -> bytes:
        """Send one command, read one reply, return its payload.

        Header first: a reply under the wrong reserved word (the two router
        words having been skipped), outside the length bounds, or carrying
        another invoke id is `AdsProtocolError` and closes the connection; a
        non-zero AMS error code is `AmsError` and the connection stays open;
        the payload's own `Result` is the decoder's to read, after this. One
        operation, one deadline: the send, the header and the body share it.
        """
        if not self._open:
            raise AdsClientError("this connection is closed")
        self._invoke_id += 1
        invoke_id = self._invoke_id
        header = AmsHeader.request(self.target, self.source, command_id, len(data), invoke_id)
        deadline = _deadline()
        try:
            _send(self._socket, encode_frame(header, data))
            reserved, length = _read_frame_header(self._socket, deadline)
            if reserved != AMS_TCP_COMMAND:
                raise AdsProtocolError(f"a reply under reserved word 0x{reserved:04X}")
            if length < AMS_HEADER_BYTES or length > MAX_FRAME_BYTES:
                raise AdsProtocolError(f"a reply declaring {length} bytes")
            body = _receive_exactly(self._socket, length, deadline)
            reply = AmsHeader.unpack(body[:AMS_HEADER_BYTES])
            if reply.invoke_id != invoke_id:
                raise AdsProtocolError(
                    f"a reply to invoke id {reply.invoke_id} while {invoke_id} was outstanding"
                )
        except (AdsProtocolError, AdsTimeout):
            self.close()
            raise
        if reply.error_code != AMS_ERR_NONE:
            raise AmsError(reply.error_code)
        payload = body[AMS_HEADER_BYTES:]
        if len(payload) != reply.data_length:
            self.close()
            raise AdsProtocolError(
                f"the reply header declares {reply.data_length} bytes and carries {len(payload)}"
            )
        return payload

    # -- the six commands -----------------------------------------------------

    def read_device_info(self) -> DeviceInfo:
        return decode_read_device_info_response(
            self.request(CMD_READ_DEVICE_INFO, encode_read_device_info_request())
        )

    def read_state(self) -> tuple[int, int]:
        """`(ads_state, device_state)`."""
        state = decode_read_state_response(self.request(CMD_READ_STATE, encode_read_state_request()))
        return state.ads_state, state.device_state

    def write_control(self, ads_state: int, device_state: int = 0) -> None:
        decode_write_control_response(
            self.request(CMD_WRITE_CONTROL, encode_write_control_request(ads_state, device_state))
        )

    def read(self, group: int, offset: int, length: int) -> bytes:
        return decode_read_response(self.request(CMD_READ, encode_read_request(group, offset, length))).data

    def write(self, group: int, offset: int, data: bytes) -> None:
        decode_write_response(self.request(CMD_WRITE, encode_write_request(group, offset, data)))

    def read_write(self, group: int, offset: int, read_length: int, data: bytes) -> bytes:
        return decode_read_write_response(
            self.request(CMD_READ_WRITE, encode_read_write_request(group, offset, read_length, data))
        ).data

    # -- symbols ----------------------------------------------------------------

    def get_handle(self, name: str) -> int:
        return decode_handle(self.read_write(IG_SYM_HANDLE_BY_NAME, 0, HANDLE_BYTES, wire_name(name)))

    def release_handle(self, handle: int) -> None:
        self.write(IG_SYM_RELEASE_HANDLE, 0, encode_handle(handle))

    def read_by_handle(self, handle: int, size: int) -> bytes:
        return self.read(IG_SYM_VALUE_BY_HANDLE, handle, size)

    def write_by_handle(self, handle: int, data: bytes) -> None:
        self.write(IG_SYM_VALUE_BY_HANDLE, handle, data)

    def symbol_info(self, name: str) -> SymbolEntry:
        return SymbolEntry.decode(
            self.read_write(IG_SYM_INFO_BY_NAME_EX, 0, SYMBOL_INFO_READ_LENGTH, wire_name(name))
        )

    def read_symbol(self, name: str) -> Any:
        """A typed value by name: info, handle, value, release."""
        entry = self.symbol_info(name)
        plc_type = plc_type_for(entry.type_name, entry.size)
        handle = self.get_handle(name)
        try:
            return plc_type.decode(self.read_by_handle(handle, plc_type.size))
        finally:
            self._release_quietly(handle)

    def write_symbol(self, name: str, value: Any) -> None:
        """A typed value by name: info, encode, handle, value, release.

        The value is encoded BEFORE a handle is taken, and a value the codec
        refuses is raised as `AdsClientError` naming the symbol, its type and
        the value (`P16R-B`, closing the review's `P16M2-04` and intake C21
        at its source). `PlcType.encode` raises `CODEC_ERRORS` -- the three
        `struct.pack` exceptions for a fixed-size value and
        `UnicodeEncodeError` for a `STRING` outside windows-1252 -- and none
        of them was under this client's base class, so a caller catching
        `AdsClientError` around a write let all four through. Nothing but the
        symbol lookup reaches the wire for a refused value: no handle is
        requested, so none is released, and the controller is untouched.
        """
        entry = self.symbol_info(name)
        plc_type = plc_type_for(entry.type_name, entry.size)
        try:
            raw = plc_type.encode(value)
        except CODEC_ERRORS as exc:
            raise AdsClientError(
                f"{name} is {plc_type.name} and cannot carry {value!r}: {exc}"
            ) from exc
        handle = self.get_handle(name)
        try:
            self.write_by_handle(handle, raw)
        finally:
            self._release_quietly(handle)

    def _release_quietly(self, handle: int) -> None:
        """Release on the way out of a typed operation without masking the
        exception that is already travelling, if one is."""
        if not self._open:
            return
        try:
            self.release_handle(handle)
        except AdsClientError:
            pass


@contextmanager
def open_ads_connection(
    target: AllowlistedTarget, *, router_port: int | None = None
) -> Iterator[AdsConnection]:
    """One connection to a registered target, for one `with` block.

    Connect to the entry's `host` at the router port, choose the source
    address by where the host is, and hand back a connection addressed to
    the entry's Net ID and port. The socket is closed on the way out
    whatever happened inside. `router_port` is the test seam and nothing
    in the product passes it.
    """
    entry = target.entry
    sock = connect_to_router(entry.host, router_port)
    connection: AdsConnection | None = None
    try:
        source = source_address_for(sock, entry.host)
        connection = AdsConnection(
            sock, source=source, target=AmsAddr(entry.ams_net_id, entry.port)
        )
        yield connection
    finally:
        if connection is not None:
            connection.close()
        else:
            sock.close()
