"""`SimulatedAdsTarget`: a loopback-only fake Beckhoff PLC that speaks the
six ADS commands the rest of Phase 16 needs, holds a typed symbol table, and
advances a `RUN`-gated cycle on a simulated clock (block `P16-C`, record
`0134` decisions 2, 3 and 4).

**Loopback only, and not by policy but by construction** (`0134` decision 4).
`serve()` takes no host, the CLI offers no host option, and `BIND_HOST` below
is the one address literal in this package. A fake controller reachable from
the network is the single thing this fixture must never become, and E6 pins
the absence rather than trusting this paragraph.

**Identified by exactly `(ams_net_id, ads_port)`** -- the two values an
allowlist entry carries (brief F8) and nothing else about the address. A
frame addressed to another Net ID draws AMS-header error `0x7`; one addressed
to another ADS port draws `0x6`. Those are the router's own answers, so
`P16-D`'s connection pre-flight has a genuine wrong-target failure to be
tested against instead of a mocked one.

**The clock is derived, never read** (`0134` decision 3). `time_ms` is
`cycle * cycle_time_ms`. Nothing on the request path calls a wall clock;
`free_run()` is the one place wall time enters this module at all, and there
it only decides *when* to call `advance(1)`.

**Threading.** The asyncio server runs on its own daemon thread with its own
loop, so tests stay synchronous and need no `anyio` mark (brief F7). The
symbol table's single re-entrant lock is what the connection handler and
`advance()` share; see `symbols.py` for why it is re-entrant.

**The port-registration handshake, since `P16-D`** (`0136` decision 3,
amending `0135` decision 1 row 9). A frame under reserved word `0x1000` with
length 2 is answered with the double's own Net ID and a port -- the
requested one when non-zero, else the next from `FIRST_ASSIGNED_PORT`,
allocated under the table lock -- as an 8-byte frame under the same word,
which is what a raw client does against a real TwinCAT router over loopback
before its first command. A frame under `0x0001` closes the connection; any
other non-zero word closes it too. Registration is OPTIONAL: an unregistered
client is still answered. No host, no CLI option and no second bind literal
came with it -- loopback-only is untouched.
"""

from __future__ import annotations

import asyncio
import struct
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

from backend.tools.ads_simulator.protocol import (
    ADS_ERR_INVALID_INDEX_GROUP,
    ADS_ERR_INVALID_PARAMETER_VALUES,
    ADS_ERR_NONE,
    ADS_ERR_NOT_PERMITTED,
    ADS_ERR_PARAMETER_SIZE,
    ADS_ERR_SERVICE_NOT_SUPPORTED,
    ADS_ERR_SYMBOL_NOT_FOUND,
    ADSSTATE_MAX,
    ADSSTATE_RUN,
    AMS_ERR_NONE,
    AMS_ERR_TARGET_MACHINE_NOT_FOUND,
    AMS_ERR_TARGET_PORT_NOT_FOUND,
    AMS_ERR_UNKNOWN_COMMAND_ID,
    AMS_HEADER_BYTES,
    AMS_TCP_COMMAND,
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
    DEVICE_NAME,
    DEVICE_VERSION_BUILD,
    DEVICE_VERSION_MAJOR,
    DEVICE_VERSION_MINOR,
    FIRST_ASSIGNED_PORT,
    IG_SYM_HANDLE_BY_NAME,
    IG_SYM_INFO_BY_NAME_EX,
    IG_SYM_RELEASE_HANDLE,
    IG_SYM_VALUE_BY_HANDLE,
    MAX_FRAME_BYTES,
    PORT_CONNECT_REQUEST_BYTES,
    AmsHeader,
    decode_port_connect_request,
    decode_tcp_header,
    encode_frame,
    encode_port_connect_response,
    parse_ams_net_id,
    result,
)
from backend.tools.ads_simulator.symbols import (
    STRING_ENCODING,
    UDINT,
    ReadOnlySymbolError,
    SymbolSizeError,
    SymbolTable,
    UnknownSymbolError,
)

#: The only address this package binds. There is no second one and no way to
#: ask for one.
BIND_HOST = "127.0.0.1"

#: TwinCAT's `PlcTaskSystemInfo` cycle counter and cycle time, exposed as
#: read-only symbols so a client -- `P16-G`'s executor on the bench included
#: -- reads the same names here and on a real runtime. Whether a real runtime
#: answers these exact paths is `P16-K`'s single drill to confirm; a mismatch
#: there is a finding, not a defect here.
CYCLE_COUNT_SYMBOL = "TwinCAT_SystemInfoVarList._TaskInfo[1].CycleCount"
CYCLE_TIME_SYMBOL = "TwinCAT_SystemInfoVarList._TaskInfo[1].CycleTime"
SYSTEM_SYMBOLS = (CYCLE_COUNT_SYMBOL, CYCLE_TIME_SYMBOL)

#: TwinCAT reports task times in 100 ns units.
HUNDRED_NS_PER_MS = 10_000

#: A UDINT wraps; so does the cycle counter, at the same place.
_UDINT_MODULUS = 1 << 32

#: Seconds. Each is a deadline, not a poll interval: nothing here may block a
#: CI leg, and no test-timeout plugin is pinned to catch it if it did
#: (brief F6).
STARTUP_TIMEOUT_S = 10.0
SHUTDOWN_TIMEOUT_S = 5.0
JOIN_TIMEOUT_S = 5.0

_DEVICE_INFO_RESPONSE = struct.Struct("<IBBH16s")
_INDEXED_REQUEST = struct.Struct("<III")
_READ_WRITE_REQUEST = struct.Struct("<IIII")
_READ_RESPONSE = struct.Struct("<II")
_READ_STATE_RESPONSE = struct.Struct("<IHH")
_WRITE_CONTROL_REQUEST = struct.Struct("<HHI")
_HANDLE = struct.Struct("<I")


@dataclass(frozen=True)
class Endpoint:
    """Where a running target is listening. `host` is always `BIND_HOST`."""

    host: str
    port: int


class Scan:
    """What the logic callback sees for one cycle: where the cycle counter
    stands, what the simulated clock reads, and the symbol table.

    Reads and writes go through the table's own lock, which `advance()`
    already holds -- the callback runs inside the cycle, not beside it.
    """

    def __init__(self, target: SimulatedAdsTarget) -> None:
        self._target = target

    @property
    def cycle(self) -> int:
        """Cycles completed since the target started, wrapping with UDINT."""
        return self._target.cycle

    @property
    def time_ms(self) -> int:
        """`cycle * cycle_time_ms`. Derived; never a wall clock."""
        return self._target.time_ms

    def read(self, name: str) -> Any:
        return self._target.symbols.read(name)

    def write(self, name: str, value: Any) -> None:
        """Write a symbol. The two system symbols refuse, here as over ADS."""
        self._target.symbols.write(name, value)

    def __repr__(self) -> str:
        return f"Scan(cycle={self.cycle}, time_ms={self.time_ms})"


class SimulatedAdsTarget:
    """A fake PLC at one AMS Net ID and one ADS port.

    Construct it, optionally hand it a `SymbolTable` and a `logic` callback,
    then either drive it a cycle at a time with `advance()` -- what a test
    does -- or let `free_run()` drive it from wall time, which is what the
    standalone `python -m backend.tools.ads_simulator` drill does.
    """

    def __init__(
        self,
        ams_net_id: str,
        ads_port: int,
        symbols: SymbolTable | None = None,
        logic: Callable[[Scan], None] | None = None,
        cycle_time_ms: int = 10,
    ) -> None:
        self.ams_net_id = ams_net_id
        #: The six wire bytes a frame's target Net ID must equal.
        self.net_id_bytes = parse_ams_net_id(ams_net_id)
        self.ads_port = int(ads_port)
        if not 1 <= self.ads_port <= 65535:
            raise ValueError(f"an ADS port is 1-65535; got {ads_port}")
        if int(cycle_time_ms) < 1:
            raise ValueError(f"a cycle time is at least 1 ms; got {cycle_time_ms}")
        self.cycle_time_ms = int(cycle_time_ms)
        self.symbols = SymbolTable() if symbols is None else symbols
        self._logic = logic
        self._cycle = 0
        self._ads_state = ADSSTATE_RUN

        self.symbols.add(
            CYCLE_COUNT_SYMBOL,
            UDINT,
            0,
            read_only=True,
            comment="cycles completed while RUN",
        )
        self.symbols.add(
            CYCLE_TIME_SYMBOL,
            UDINT,
            self.cycle_time_ms * HUNDRED_NS_PER_MS,
            read_only=True,
            comment="task cycle time in 100 ns units",
        )

        self._handlers: dict[int, Callable[[bytes], bytes]] = {
            CMD_READ_DEVICE_INFO: self._on_read_device_info,
            CMD_READ: self._on_read,
            CMD_WRITE: self._on_write,
            CMD_READ_STATE: self._on_read_state,
            CMD_WRITE_CONTROL: self._on_write_control,
            CMD_ADD_DEVICE_NOTIFICATION: self._on_notification,
            CMD_DELETE_DEVICE_NOTIFICATION: self._on_notification,
            CMD_DEVICE_NOTIFICATION: self._on_notification,
            CMD_READ_WRITE: self._on_read_write,
        }

        self._loop: asyncio.AbstractEventLoop | None = None
        self._server: asyncio.AbstractServer | None = None
        self._connections: set[asyncio.Task[None]] = set()
        self._bound_port: int | None = None
        #: The next port the registration handshake hands to a client that
        #: let the double choose. Read and advanced under the table lock.
        self._next_assigned_port = FIRST_ASSIGNED_PORT

    # -- state ------------------------------------------------------------

    @property
    def ads_state(self) -> int:
        """The ADS state. Set by the constructor (`RUN`) and by WriteControl,
        and by nothing else -- there is deliberately no setter, so a test that
        wants `STOP` has to go over the wire the way `P16-D` will."""
        with self.symbols.lock:
            return self._ads_state

    @property
    def cycle(self) -> int:
        with self.symbols.lock:
            return self._cycle

    @property
    def time_ms(self) -> int:
        """The simulated clock: `cycle * cycle_time_ms`."""
        with self.symbols.lock:
            return self._cycle * self.cycle_time_ms

    @property
    def endpoint(self) -> Endpoint:
        if self._bound_port is None:
            raise RuntimeError("this target is not serving")
        return Endpoint(BIND_HOST, self._bound_port)

    # -- the cycle --------------------------------------------------------

    def advance(self, cycles: int = 1) -> None:
        """Run `cycles` cycles, but only while the ADS state is `RUN`.

        In `STOP` the counter freezes and the logic does not run, which is
        what gives WriteControl an observable effect and `P16-D`'s pre-flight
        a real `RUN` check to make (`0134` decision 3).
        """
        if cycles < 0:
            raise ValueError(f"a cycle count is not negative; got {cycles}")
        for _ in range(cycles):
            with self.symbols.lock:
                if self._ads_state != ADSSTATE_RUN:
                    return
                self._cycle = (self._cycle + 1) % _UDINT_MODULUS
                self.symbols.update_system(CYCLE_COUNT_SYMBOL, self._cycle)
                if self._logic is not None:
                    self._logic(Scan(self))

    @contextmanager
    def free_run(self) -> Iterator[None]:
        """Advance one cycle per `cycle_time_ms` of wall time for as long as
        the block runs, then stop cleanly.

        The ONE place wall time enters this module, and it decides only when
        `advance(1)` is called -- never what the clock reads.
        """
        stop = threading.Event()

        def advance_until_stopped() -> None:
            period = self.cycle_time_ms / 1000.0
            while not stop.wait(period):
                self.advance(1)

        thread = threading.Thread(
            target=advance_until_stopped, name="ads-simulator-free-run", daemon=True
        )
        thread.start()
        try:
            yield
        finally:
            stop.set()
            thread.join(timeout=JOIN_TIMEOUT_S)

    # -- serving ----------------------------------------------------------

    @contextmanager
    def serve(self, tcp_port: int = 0) -> Iterator[Endpoint]:
        """Listen on `BIND_HOST` for as long as the block runs.

        There is no host parameter. `tcp_port` defaults to 0 -- an ephemeral
        port, the shape `backend/app/bootstrap.py` already proves on every CI
        leg (brief F12) -- and the standalone drill passes the router's own
        48898.
        """
        if self._loop is not None:
            raise RuntimeError("this target is already serving")
        ready = threading.Event()
        failure: list[BaseException] = []
        thread = threading.Thread(
            target=self._serve_until_stopped,
            args=(tcp_port, ready, failure),
            name="ads-simulator",
            daemon=True,
        )
        thread.start()
        if not ready.wait(STARTUP_TIMEOUT_S):
            raise TimeoutError(f"the target did not bind within {STARTUP_TIMEOUT_S}s")
        if failure:
            thread.join(timeout=JOIN_TIMEOUT_S)
            raise failure[0]
        try:
            yield self.endpoint
        finally:
            self._stop_serving(thread)

    def _serve_until_stopped(
        self, tcp_port: int, ready: threading.Event, failure: list[BaseException]
    ) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        self._loop = loop
        try:
            server = loop.run_until_complete(
                asyncio.start_server(self._on_connection, BIND_HOST, tcp_port)
            )
        except BaseException as exc:
            # Any bind failure is reported to serve()'s caller rather than
            # dying silently on a thread nobody is watching.
            failure.append(exc)
            self._loop = None
            loop.close()
            ready.set()
            return
        self._server = server
        self._bound_port = int(server.sockets[0].getsockname()[1])
        ready.set()
        try:
            loop.run_forever()
        finally:
            loop.close()

    def _stop_serving(self, thread: threading.Thread) -> None:
        loop = self._loop
        if loop is not None:
            try:
                asyncio.run_coroutine_threadsafe(self._close_everything(), loop).result(
                    timeout=SHUTDOWN_TIMEOUT_S
                )
            except (TimeoutError, RuntimeError):
                pass
            loop.call_soon_threadsafe(loop.stop)
        thread.join(timeout=JOIN_TIMEOUT_S)
        self._loop = None
        self._server = None
        self._bound_port = None

    async def _close_everything(self) -> None:
        if self._server is not None:
            self._server.close()
            await self._server.wait_closed()
        open_connections = list(self._connections)
        for task in open_connections:
            task.cancel()
        if open_connections:
            await asyncio.gather(*open_connections, return_exceptions=True)

    async def _on_connection(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        """One coroutine per connection: read 6, read `length`, answer.

        A malformed frame closes THIS connection and nothing else -- the
        server keeps listening and the next client is served normally. That
        is deliberately not pyads's own test server, which treats one `recv`
        as one frame.
        """
        task = asyncio.current_task()
        if task is not None:
            self._connections.add(task)
        try:
            while True:
                head = await reader.readexactly(AMS_TCP_HEADER_BYTES)
                reserved, length = decode_tcp_header(head)
                if reserved == AMS_TCP_PORT_CONNECT:
                    # The registration handshake (`0136` decision 3): exactly
                    # two bytes, answered with our Net ID and a port; a
                    # malformed one closes the connection like any other.
                    if length != PORT_CONNECT_REQUEST_BYTES:
                        return
                    requested = decode_port_connect_request(await reader.readexactly(length))
                    writer.write(
                        encode_port_connect_response(
                            self.net_id_bytes, self._assign_port(requested)
                        )
                    )
                    await writer.drain()
                    continue
                if reserved == AMS_TCP_PORT_CLOSE or reserved != AMS_TCP_COMMAND:
                    return
                if length < AMS_HEADER_BYTES or length > MAX_FRAME_BYTES:
                    return
                body = await reader.readexactly(length)
                writer.write(self.respond(body))
                await writer.drain()
        except (asyncio.IncompleteReadError, EOFError, OSError):
            return
        finally:
            if task is not None:
                self._connections.discard(task)
            writer.close()

    def _assign_port(self, requested: int) -> int:
        """The port a registering client is given: the one it asked for
        when non-zero, else the next from `FIRST_ASSIGNED_PORT`."""
        if requested:
            return requested
        with self.symbols.lock:
            assigned = self._next_assigned_port
            self._next_assigned_port += 1
        return assigned

    # -- dispatch ---------------------------------------------------------

    def respond(self, body: bytes) -> bytes:
        """One complete request frame body (AMS header plus payload) to one
        complete response frame. Pure with respect to the socket, so a test
        can call it without opening one."""
        header = AmsHeader.unpack(body[:AMS_HEADER_BYTES])
        data = body[AMS_HEADER_BYTES:]
        if header.target_net_id != self.net_id_bytes:
            return encode_frame(header.reply(AMS_ERR_TARGET_MACHINE_NOT_FOUND, 0), b"")
        if header.target_port != self.ads_port:
            return encode_frame(header.reply(AMS_ERR_TARGET_PORT_NOT_FOUND, 0), b"")
        handler = self._handlers.get(header.command_id)
        if handler is None:
            return encode_frame(header.reply(AMS_ERR_UNKNOWN_COMMAND_ID, 0), b"")
        payload = handler(data)
        return encode_frame(header.reply(AMS_ERR_NONE, len(payload)), payload)

    # -- the six commands, plus the three refused ones ---------------------

    def _on_read_device_info(self, data: bytes) -> bytes:
        return _DEVICE_INFO_RESPONSE.pack(
            ADS_ERR_NONE,
            DEVICE_VERSION_MAJOR,
            DEVICE_VERSION_MINOR,
            DEVICE_VERSION_BUILD,
            DEVICE_NAME.encode("ascii"),
        )

    def _on_read(self, data: bytes) -> bytes:
        if len(data) < _INDEXED_REQUEST.size:
            return result(ADS_ERR_PARAMETER_SIZE)
        group, offset, length = _INDEXED_REQUEST.unpack(data[: _INDEXED_REQUEST.size])
        if group != IG_SYM_VALUE_BY_HANDLE:
            return result(ADS_ERR_INVALID_INDEX_GROUP)
        with self.symbols.lock:
            try:
                name = self.symbols.name_for_handle(offset)
                value = self.symbols.read_bytes(name, length)
            except UnknownSymbolError:
                return result(ADS_ERR_SYMBOL_NOT_FOUND)
            except SymbolSizeError:
                return result(ADS_ERR_PARAMETER_SIZE)
        return _READ_RESPONSE.pack(ADS_ERR_NONE, len(value)) + value

    def _on_write(self, data: bytes) -> bytes:
        if len(data) < _INDEXED_REQUEST.size:
            return result(ADS_ERR_PARAMETER_SIZE)
        group, offset, length = _INDEXED_REQUEST.unpack(data[: _INDEXED_REQUEST.size])
        payload = data[_INDEXED_REQUEST.size :]
        if len(payload) != length:
            return result(ADS_ERR_PARAMETER_SIZE)
        if group == IG_SYM_VALUE_BY_HANDLE:
            with self.symbols.lock:
                try:
                    name = self.symbols.name_for_handle(offset)
                    # `write_bytes` refuses in this order: no such symbol,
                    # then not permitted, then wrong size. A system symbol
                    # written with the wrong length therefore answers 0x704,
                    # because permission is the more fundamental refusal.
                    self.symbols.write_bytes(name, payload)
                except UnknownSymbolError:
                    return result(ADS_ERR_SYMBOL_NOT_FOUND)
                except ReadOnlySymbolError:
                    return result(ADS_ERR_NOT_PERMITTED)
                except SymbolSizeError:
                    return result(ADS_ERR_PARAMETER_SIZE)
            return result(ADS_ERR_NONE)
        if group == IG_SYM_RELEASE_HANDLE:
            if length != _HANDLE.size:
                return result(ADS_ERR_PARAMETER_SIZE)
            (handle,) = _HANDLE.unpack(payload)
            try:
                self.symbols.release_handle(handle)
            except UnknownSymbolError:
                return result(ADS_ERR_SYMBOL_NOT_FOUND)
            return result(ADS_ERR_NONE)
        return result(ADS_ERR_INVALID_INDEX_GROUP)

    def _on_read_state(self, data: bytes) -> bytes:
        # Device state is always 0: this double models one PLC runtime and
        # nothing that would move it.
        return _READ_STATE_RESPONSE.pack(ADS_ERR_NONE, self.ads_state, 0)

    def _on_write_control(self, data: bytes) -> bytes:
        if len(data) < _WRITE_CONTROL_REQUEST.size:
            return result(ADS_ERR_PARAMETER_SIZE)
        ads_state, _device_state, length = _WRITE_CONTROL_REQUEST.unpack(
            data[: _WRITE_CONTROL_REQUEST.size]
        )
        payload = data[_WRITE_CONTROL_REQUEST.size :]
        if len(payload) != length:
            return result(ADS_ERR_PARAMETER_SIZE)
        if ads_state > ADSSTATE_MAX:
            return result(ADS_ERR_INVALID_PARAMETER_VALUES)
        # The device-state word is accepted and ignored; ReadState answers 0
        # for it always, which is the shape the brief pins.
        with self.symbols.lock:
            self._ads_state = ads_state
        return result(ADS_ERR_NONE)

    def _on_read_write(self, data: bytes) -> bytes:
        if len(data) < _READ_WRITE_REQUEST.size:
            return result(ADS_ERR_PARAMETER_SIZE)
        group, _offset, read_length, write_length = _READ_WRITE_REQUEST.unpack(
            data[: _READ_WRITE_REQUEST.size]
        )
        written = data[_READ_WRITE_REQUEST.size :]
        if len(written) != write_length:
            return result(ADS_ERR_PARAMETER_SIZE)
        if group == IG_SYM_HANDLE_BY_NAME:
            name = _symbol_name(written)
            with self.symbols.lock:
                if name not in self.symbols:
                    return result(ADS_ERR_SYMBOL_NOT_FOUND)
                if read_length != _HANDLE.size:
                    return result(ADS_ERR_PARAMETER_SIZE)
                handle = self.symbols.acquire_handle(name)
            return _READ_RESPONSE.pack(ADS_ERR_NONE, _HANDLE.size) + _HANDLE.pack(handle)
        if group == IG_SYM_INFO_BY_NAME_EX:
            name = _symbol_name(written)
            with self.symbols.lock:
                if name not in self.symbols:
                    return result(ADS_ERR_SYMBOL_NOT_FOUND)
                entry = self.symbols.info_entry(name)
            if read_length < len(entry):
                return result(ADS_ERR_PARAMETER_SIZE)
            return _READ_RESPONSE.pack(ADS_ERR_NONE, len(entry)) + entry
        return result(ADS_ERR_INVALID_INDEX_GROUP)

    def _on_notification(self, data: bytes) -> bytes:
        """Add, delete and the server-to-client notification itself. Refused
        with the real ADS error and never stubbed (`0134` decision 2); a
        block that needs notifications adds them under its own record."""
        return result(ADS_ERR_SERVICE_NOT_SUPPORTED)


def _symbol_name(raw: bytes) -> str:
    """A NUL-terminated symbol name off the wire."""
    return raw.split(b"\x00", 1)[0].decode(STRING_ENCODING, errors="replace")
