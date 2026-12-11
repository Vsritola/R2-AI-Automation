"""The simulated ADS target: an in-repo double speaking enough ADS that every
Phase 16 row but `P16-K` runs without TwinCAT installed (block `P16-C`,
record `0134`).

**This is a dev tool, not a product feature** (`0134` decision 1). It lives
under `backend/tools/` beside `measure_project.py`, outside `backend/app/`,
and **nothing under `backend/app/` or `installer/` imports it** -- an absence
the block's exit criterion E7 pins, because that absence is exactly what
keeps the double out of the shipped bundle: PyInstaller collects what
`backend/app/main.py` imports, so a package nothing there imports is not
collected.

Three modules and a CLI:

* `protocol` -- the AMS/TCP and ADS wire layouts. Constants and pure
  functions; no I/O, no state, no clock.
* `symbols` -- the ten PLC types, the symbol table, handle allocation and
  `AdsSymbolEntry`.
* `server` -- `SimulatedAdsTarget`: the loopback listener, the six answered
  commands, the refusals, and the `RUN`-gated cycle on a simulated clock.
* `__main__` -- `python -m backend.tools.ads_simulator`, the standalone drill.

What it does **not** do, each refused with the real ADS error rather than
stubbed: notifications, sum-up commands, the reserved index group `0xF004`,
symbol and data-type upload streams. Each is an addition under a later
record if a block needs one.
"""

from backend.tools.ads_simulator.protocol import (
    AMS_ROUTER_TCP_PORT,
    DEFAULT_ADS_PORT,
    DEFAULT_AMS_NET_ID,
    AmsHeader,
    AmsNetIdError,
    decode_frame_header,
    encode_frame,
    format_ams_net_id,
    parse_ams_net_id,
)
from backend.tools.ads_simulator.server import (
    BIND_HOST,
    CYCLE_COUNT_SYMBOL,
    CYCLE_TIME_SYMBOL,
    SYSTEM_SYMBOLS,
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
    ReadOnlySymbolError,
    Symbol,
    SymbolError,
    SymbolSizeError,
    SymbolTable,
    UnknownSymbolError,
    string_type,
)

__all__ = [
    "AMS_ROUTER_TCP_PORT",
    "BIND_HOST",
    "BOOL",
    "BYTE",
    "CYCLE_COUNT_SYMBOL",
    "CYCLE_TIME_SYMBOL",
    "DEFAULT_ADS_PORT",
    "DEFAULT_AMS_NET_ID",
    "DINT",
    "INT",
    "LINT",
    "LREAL",
    "REAL",
    "SYSTEM_SYMBOLS",
    "UDINT",
    "UINT",
    "AmsHeader",
    "AmsNetIdError",
    "Endpoint",
    "PlcType",
    "ReadOnlySymbolError",
    "Scan",
    "SimulatedAdsTarget",
    "Symbol",
    "SymbolError",
    "SymbolSizeError",
    "SymbolTable",
    "UnknownSymbolError",
    "decode_frame_header",
    "encode_frame",
    "format_ams_net_id",
    "parse_ams_net_id",
    "string_type",
]
