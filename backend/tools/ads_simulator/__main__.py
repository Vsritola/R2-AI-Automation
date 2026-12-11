"""Run the simulated ADS target standalone: `python -m backend.tools.ads_simulator`.

This is the `P16-J` drill's shape -- the double on the router's own TCP port
under the identity the blueprint names, `127.0.0.1.1.1:851`, free-running on
wall time until Ctrl-C. Tests do not use this module; they construct
`SimulatedAdsTarget` directly and drive it a cycle at a time.

There is **no host option**, and there is not going to be one: the target
binds loopback and only loopback (`0134` decision 4). `--tcp-port` chooses
which loopback port, not which interface.

The optional `--symbols` file declares the PLC variables to expose:

    {
      "MAIN.bRun":  {"type": "BOOL", "value": false},
      "MAIN.nCount": {"type": "UDINT", "value": 0},
      "MAIN.sName": {"type": "STRING", "length": 20, "value": ""}
    }
"""

from __future__ import annotations

import argparse
import json
import threading
from pathlib import Path
from typing import Any

from backend.tools.ads_simulator.protocol import (
    AMS_ROUTER_TCP_PORT,
    DEFAULT_ADS_PORT,
    DEFAULT_AMS_NET_ID,
)
from backend.tools.ads_simulator.server import SimulatedAdsTarget
from backend.tools.ads_simulator.symbols import DEFAULT_STRING_LENGTH, PlcType, SymbolTable

#: How often the standalone loop wakes to notice a Ctrl-C. Nothing depends on
#: the interval -- the cycle is driven by `free_run()`, not by this.
_IDLE_TICK_S = 0.5


def build_parser() -> argparse.ArgumentParser:
    """The CLI. Five options, none of them a host."""
    parser = argparse.ArgumentParser(
        prog="python -m backend.tools.ads_simulator",
        description=(
            "A loopback-only simulated ADS target: a fake TwinCAT PLC that speaks "
            "symbol access and device state and refuses everything else with the "
            "real ADS error. Never a real controller; never reachable off this machine."
        ),
    )
    parser.add_argument(
        "--net-id",
        default=DEFAULT_AMS_NET_ID,
        help=f"the AMS Net ID this target answers to (default: {DEFAULT_AMS_NET_ID})",
    )
    parser.add_argument(
        "--ads-port",
        type=int,
        default=DEFAULT_ADS_PORT,
        help=f"the ADS port this target answers to (default: {DEFAULT_ADS_PORT})",
    )
    parser.add_argument(
        "--tcp-port",
        type=int,
        default=AMS_ROUTER_TCP_PORT,
        help=f"the loopback TCP port to listen on (default: {AMS_ROUTER_TCP_PORT})",
    )
    parser.add_argument(
        "--cycle-ms",
        type=int,
        default=10,
        help="the simulated task cycle time in milliseconds (default: 10)",
    )
    parser.add_argument(
        "--symbols",
        type=Path,
        default=None,
        help="a JSON file declaring the symbols to expose (default: none)",
    )
    return parser


def load_symbols(path: Path) -> SymbolTable:
    """Build a symbol table from the JSON declaration file."""
    declaration = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(declaration, dict):
        raise ValueError(f"{path} must hold a JSON object of name to declaration")
    table = SymbolTable()
    for name, spec in declaration.items():
        if not isinstance(spec, dict) or "type" not in spec:
            raise ValueError(f"{path}: {name} needs an object with a 'type'")
        table.add(name, _declared_type(spec), spec.get("value"))
    return table


def _declared_type(spec: dict[str, Any]) -> PlcType | str | tuple[str, int]:
    type_name = str(spec["type"])
    if type_name.upper() == "STRING":
        return ("STRING", int(spec.get("length", DEFAULT_STRING_LENGTH)))
    return type_name


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    table = load_symbols(args.symbols) if args.symbols is not None else SymbolTable()
    target = SimulatedAdsTarget(
        args.net_id, args.ads_port, symbols=table, cycle_time_ms=args.cycle_ms
    )
    with target.serve(args.tcp_port) as endpoint:
        # `flush=True` on both lines: stdout is block-buffered when it is a
        # pipe, so a supervising process -- the `P16-J` drill script, or
        # anything that waits for the endpoint before connecting -- would
        # otherwise block until the buffer filled, which is never. Found by
        # driving this module from a parent process rather than a terminal.
        print(
            f"simulated ADS target {target.ams_net_id}:{target.ads_port} "
            f"listening on {endpoint.host}:{endpoint.port}",
            flush=True,
        )
        print(
            f"cycle time {target.cycle_time_ms} ms, "
            f"{len(target.symbols.names())} symbols; Ctrl-C to stop",
            flush=True,
        )
        idle = threading.Event()
        with target.free_run():
            try:
                while not idle.wait(_IDLE_TICK_S):
                    pass
            except KeyboardInterrupt:
                print("stopping", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
