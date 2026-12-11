"""The typed symbol table behind the simulated target: the ten PLC types,
one symbol, and the table that allocates handles and packs `AdsSymbolEntry`
(block `P16-C`, record `0134` decisions 2 and 3).

The table is the double's whole state. It is guarded by ONE lock, held by
the cycle and by the request handler alike, so a `Read` arriving mid cycle
sees the values from before or after that cycle and never a half-written
mixture. The lock is an `RLock` and not a plain `Lock` for one reason, named
here so it is not mistaken for a preference: `advance()` holds it for a
whole cycle and then calls the caller's logic, which reads and writes the
table through `Scan` -- a plain `Lock` would deadlock on the first such
callback. It is still one lock object, which is what the brief fixes.
`test_scan_logic_may_read_and_write_the_table_under_the_cycle_lock` pins it.

Handles are allocated from 10000 upward and a fresh one is issued per
request, the way a real TwinCAT runtime does: two clients asking for the
same symbol get different handles, and releasing one leaves the other
valid. `test_loopback_two_clients_hold_independent_handles` pins it.
"""

from __future__ import annotations

import struct
import threading
from dataclasses import dataclass
from typing import Any

from backend.tools.ads_simulator.protocol import (
    ADST_BIT,
    ADST_INT16,
    ADST_INT32,
    ADST_INT64,
    ADST_REAL32,
    ADST_REAL64,
    ADST_STRING,
    ADST_UINT8,
    ADST_UINT16,
    ADST_UINT32,
    IG_SYM_VALUE_BY_HANDLE,
)

#: TwinCAT strings are single-byte, not UTF-8. Beckhoff's default code page
#: on a Western-European installation is windows-1252; a character outside it
#: is replaced rather than raising, because a fake PLC refusing to encode a
#: name is a worse failure than a mangled one.
STRING_ENCODING = "windows-1252"

#: The first handle. Nothing depends on the number except that it is well
#: clear of the small integers a confused client might send by accident.
FIRST_HANDLE = 10000

#: The `AdsSymbolEntry` fixed header: six `u32` then three `u16`.
_SYMBOL_ENTRY_HEADER = struct.Struct("<IIIIIIHHH")
SYMBOL_ENTRY_HEADER_BYTES = _SYMBOL_ENTRY_HEADER.size

#: The three NUL terminators after the header: name, type, comment.
_SYMBOL_ENTRY_TERMINATORS = 3

#: `AdsSymbolEntry.flags`. The brief fixes the field's position and width but
#: no value, so no flag is claimed: read-only-ness is enforced by the `0x704`
#: refusal on the write path, not advertised here. `P16-K`'s bench drill is
#: where a real runtime's flag word can be compared against this zero.
SYMBOL_ENTRY_FLAGS = 0


class SymbolError(Exception):
    """Base class for the table's refusals."""


class UnknownSymbolError(SymbolError):
    """No symbol by that name, or no such handle. Answers `0x710`."""


class ReadOnlySymbolError(SymbolError):
    """A write to a symbol the cycle maintains. Answers `0x704`."""


class SymbolSizeError(SymbolError):
    """A read or write whose length is not the symbol's size. Answers `0x705`."""


@dataclass(frozen=True)
class PlcType:
    """One PLC data type: its declared name, its wire size, how to pack it,
    and the ADST id `AdsSymbolEntry.dataType` carries.

    `STRING` is the one parameterised entry: `length` characters occupy
    `length + 1` bytes on the wire, NUL-padded, and `struct_format` is empty
    because a string is encoded by hand rather than by `struct`.
    """

    name: str
    size: int
    struct_format: str
    adst_id: int
    length: int | None = None

    @property
    def is_string(self) -> bool:
        return self.length is not None

    def encode(self, value: Any) -> bytes:
        """A Python value to exactly `size` wire bytes."""
        if self.length is not None:
            text = "" if value is None else str(value)
            raw = text.encode(STRING_ENCODING, errors="replace")[: self.length]
            return raw + b"\x00" * (self.size - len(raw))
        return struct.pack(self.struct_format, value)

    def decode(self, raw: bytes) -> Any:
        """Exactly `size` wire bytes back to a Python value."""
        if len(raw) != self.size:
            raise SymbolSizeError(f"{self.name} is {self.size} bytes; got {len(raw)}")
        if self.length is not None:
            return raw.split(b"\x00", 1)[0].decode(STRING_ENCODING, errors="replace")
        return struct.unpack(self.struct_format, raw)[0]


BOOL = PlcType("BOOL", 1, "<?", ADST_BIT)
BYTE = PlcType("BYTE", 1, "<B", ADST_UINT8)
INT = PlcType("INT", 2, "<h", ADST_INT16)
UINT = PlcType("UINT", 2, "<H", ADST_UINT16)
DINT = PlcType("DINT", 4, "<i", ADST_INT32)
UDINT = PlcType("UDINT", 4, "<I", ADST_UINT32)
LINT = PlcType("LINT", 8, "<q", ADST_INT64)
REAL = PlcType("REAL", 4, "<f", ADST_REAL32)
LREAL = PlcType("LREAL", 8, "<d", ADST_REAL64)

#: The nine fixed-width types by name. `STRING` is the tenth and is built by
#: `string_type(length)` because its size depends on its declaration.
SCALAR_TYPES: dict[str, PlcType] = {
    plc_type.name: plc_type
    for plc_type in (BOOL, BYTE, INT, UINT, DINT, UDINT, LINT, REAL, LREAL)
}

#: The default `STRING` length in TwinCAT when a declaration omits one.
DEFAULT_STRING_LENGTH = 80


def string_type(length: int = DEFAULT_STRING_LENGTH) -> PlcType:
    """`STRING(length)`: `length` characters plus the NUL terminator."""
    if length < 1:
        raise ValueError(f"a STRING length is at least 1; got {length}")
    return PlcType(f"STRING({length})", length + 1, "", ADST_STRING, length=length)


def resolve_type(spec: PlcType | str | tuple[str, int]) -> PlcType:
    """A `PlcType`, a scalar type name, or `("STRING", n)` to a `PlcType`."""
    if isinstance(spec, PlcType):
        return spec
    if isinstance(spec, tuple):
        name, length = spec
        if name.upper() != "STRING":
            raise ValueError(f"only STRING takes a length; got {spec!r}")
        return string_type(int(length))
    if spec.upper() == "STRING":
        return string_type()
    try:
        return SCALAR_TYPES[spec.upper()]
    except KeyError:
        raise ValueError(
            f"unknown PLC type {spec!r}; known: {', '.join(sorted(SCALAR_TYPES))}, STRING"
        ) from None


def zero_value(plc_type: PlcType) -> Any:
    """The type's zero: the empty string, `False`, `0.0` or `0`."""
    if plc_type.is_string:
        return ""
    if plc_type.adst_id == ADST_BIT:
        return False
    if plc_type.adst_id in (ADST_REAL32, ADST_REAL64):
        return 0.0
    return 0


@dataclass
class Symbol:
    """One named, typed value in the table."""

    name: str
    plc_type: PlcType
    value: Any
    read_only: bool = False
    comment: str = ""

    @property
    def size(self) -> int:
        return self.plc_type.size


class SymbolTable:
    """Name to symbol, plus the handle allocation the `0xF003`/`0xF006` pair
    hands out and takes back.

    Every accessor takes `lock`. A caller that needs a whole cycle to be
    atomic -- `SimulatedAdsTarget.advance` is the only one -- takes it itself
    and calls the same methods underneath; the lock is re-entrant for exactly
    that, and for nothing else.
    """

    def __init__(self) -> None:
        self.lock = threading.RLock()
        self._symbols: dict[str, Symbol] = {}
        self._handles: dict[int, str] = {}
        self._next_handle = FIRST_HANDLE

    # -- declaration ------------------------------------------------------

    def add(
        self,
        name: str,
        plc_type: PlcType | str | tuple[str, int],
        initial: Any = None,
        *,
        read_only: bool = False,
        comment: str = "",
    ) -> Symbol:
        """Declare a symbol. `initial` defaults to the type's zero."""
        resolved = resolve_type(plc_type)
        raw = zero_value(resolved) if initial is None else initial
        # Round-trip the initial through the wire form so a bad initial fails
        # at declaration rather than on the first read.
        value = resolved.decode(resolved.encode(raw))
        symbol = Symbol(
            name=name, plc_type=resolved, value=value, read_only=read_only, comment=comment
        )
        with self.lock:
            self._symbols[name] = symbol
        return symbol

    def names(self) -> list[str]:
        with self.lock:
            return sorted(self._symbols)

    def __contains__(self, name: object) -> bool:
        with self.lock:
            return name in self._symbols

    # -- values -----------------------------------------------------------

    def _symbol(self, name: str) -> Symbol:
        try:
            return self._symbols[name]
        except KeyError:
            raise UnknownSymbolError(name) from None

    def type_of(self, name: str) -> PlcType:
        with self.lock:
            return self._symbol(name).plc_type

    def size_of(self, name: str) -> int:
        with self.lock:
            return self._symbol(name).size

    def read(self, name: str) -> Any:
        with self.lock:
            return self._symbol(name).value

    def write(self, name: str, value: Any) -> None:
        """Write a symbol. A symbol the cycle maintains refuses."""
        with self.lock:
            symbol = self._symbol(name)
            if symbol.read_only:
                raise ReadOnlySymbolError(name)
            symbol.value = symbol.plc_type.decode(symbol.plc_type.encode(value))

    def update_system(self, name: str, value: Any) -> None:
        """Write a symbol the cycle maintains. The ONE path past `read_only`,
        used by `SimulatedAdsTarget.advance` for the two `PlcTaskSystemInfo`
        symbols and reachable from nothing that arrives over ADS."""
        with self.lock:
            symbol = self._symbol(name)
            symbol.value = symbol.plc_type.decode(symbol.plc_type.encode(value))

    def read_bytes(self, name: str, length: int | None = None) -> bytes:
        """The symbol's wire bytes. `length`, when given, must be the size."""
        with self.lock:
            symbol = self._symbol(name)
            if length is not None and length != symbol.size:
                raise SymbolSizeError(f"{name} is {symbol.size} bytes; asked for {length}")
            return symbol.plc_type.encode(symbol.value)

    def write_bytes(self, name: str, raw: bytes) -> None:
        """Wire bytes into a symbol. Length must be the size exactly."""
        with self.lock:
            symbol = self._symbol(name)
            if symbol.read_only:
                raise ReadOnlySymbolError(name)
            if len(raw) != symbol.size:
                raise SymbolSizeError(f"{name} is {symbol.size} bytes; got {len(raw)}")
            symbol.value = symbol.plc_type.decode(raw)

    # -- handles ----------------------------------------------------------

    def acquire_handle(self, name: str) -> int:
        """A fresh handle for a symbol, as TwinCAT issues one per request."""
        with self.lock:
            self._symbol(name)
            handle = self._next_handle
            self._next_handle += 1
            self._handles[handle] = name
            return handle

    def name_for_handle(self, handle: int) -> str:
        with self.lock:
            try:
                return self._handles[handle]
            except KeyError:
                raise UnknownSymbolError(f"handle {handle}") from None

    def release_handle(self, handle: int) -> None:
        with self.lock:
            if self._handles.pop(handle, None) is None:
                raise UnknownSymbolError(f"handle {handle}")

    def open_handles(self) -> int:
        with self.lock:
            return len(self._handles)

    # -- symbol info ------------------------------------------------------

    def info_entry(self, name: str) -> bytes:
        """The `AdsSymbolEntry` for a symbol.

        Thirty fixed bytes -- entryLength, iGroup, iOffs, size, dataType,
        flags, then the three `u16` lengths -- followed by name, type and
        comment, each NUL-terminated. `entryLength` counts the header, the
        three strings and their three terminators.
        """
        with self.lock:
            symbol = self._symbol(name)
            name_bytes = symbol.name.encode(STRING_ENCODING, errors="replace")
            type_bytes = symbol.plc_type.name.encode(STRING_ENCODING, errors="replace")
            comment_bytes = symbol.comment.encode(STRING_ENCODING, errors="replace")
            entry_length = (
                SYMBOL_ENTRY_HEADER_BYTES
                + len(name_bytes)
                + len(type_bytes)
                + len(comment_bytes)
                + _SYMBOL_ENTRY_TERMINATORS
            )
            return (
                _SYMBOL_ENTRY_HEADER.pack(
                    entry_length,
                    IG_SYM_VALUE_BY_HANDLE,
                    0,
                    symbol.size,
                    symbol.plc_type.adst_id,
                    SYMBOL_ENTRY_FLAGS,
                    len(name_bytes),
                    len(type_bytes),
                    len(comment_bytes),
                )
                + name_bytes
                + b"\x00"
                + type_bytes
                + b"\x00"
                + comment_bytes
                + b"\x00"
            )
