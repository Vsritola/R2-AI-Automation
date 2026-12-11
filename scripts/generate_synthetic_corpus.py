"""Generate a synthetic TwinCAT corpus for the DEF-50 seed-cap measurement.

Authorised by decision 0071 decision 6 and block P9-D: the corpus this script
emits is generated at measure time and never committed; only this generator
is. Stdlib only, deterministic (every id is derived from the container index,
no randomness, no timestamps), pure ASCII, so two runs with the same arguments
produce byte-identical corpora and a measurement can be reproduced exactly.

Each container is a minimal but structurally real .TcPOU modeled on
testdata/st/FB_Pump.TcPOU: TcPlcObject/POU with Declaration and Implementation
CDATA blocks and two methods, so one container yields a file node plus a small
`declares` subtree rather than a degenerate single node. Line endings are CRLF,
the form TwinCAT itself writes.

Usage:
    python scripts/generate_synthetic_corpus.py --containers 250 --out DIR
"""

from __future__ import annotations

import argparse
from pathlib import Path


def _guid(container_index: int, element_ordinal: int) -> str:
    # Deterministic pseudo-GUID: valid shape, obviously synthetic, unique
    # across the corpus because (index, ordinal) is.
    return "{{{:08x}-0000-4000-8000-{:012x}}}".format(
        container_index, container_index * 16 + element_ordinal
    )


def _container(index: int) -> bytes:
    name = f"FB_Gen{index:04d}"
    lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        '<TcPlcObject Version="1.1.0.1" ProductVersion="3.1.4024.0">',
        f'  <POU Name="{name}" Id="{_guid(index, 0)}" SpecialFunc="None">',
        f"    <Declaration><![CDATA[FUNCTION_BLOCK {name}",
        "VAR_INPUT",
        "\tbEnable : BOOL;",
        "END_VAR",
        "VAR_OUTPUT",
        "\tbBusy : BOOL;",
        "END_VAR",
        "]]></Declaration>",
        "    <Implementation><![CDATA[bBusy := bEnable;",
        "]]></Implementation>",
        f'    <Method Name="Start" Id="{_guid(index, 1)}">',
        "      <Declaration><![CDATA[METHOD Start : BOOL",
        "]]></Declaration>",
        "      <Implementation><![CDATA[Start := TRUE;",
        "]]></Implementation>",
        "    </Method>",
        f'    <Method Name="Stop" Id="{_guid(index, 2)}">',
        "      <Declaration><![CDATA[METHOD Stop : BOOL",
        "]]></Declaration>",
        "      <Implementation><![CDATA[Stop := FALSE;",
        "]]></Implementation>",
        "    </Method>",
        "  </POU>",
        "</TcPlcObject>",
        "",
    ]
    return "\r\n".join(lines).encode("ascii")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--containers", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    for index in range(1, args.containers + 1):
        path = args.out / f"FB_Gen{index:04d}.TcPOU"
        path.write_bytes(_container(index))
    print(f"GENERATED {args.containers} containers under {args.out}")


if __name__ == "__main__":
    main()
