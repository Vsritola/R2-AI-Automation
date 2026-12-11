# multiplc — the two-controller network-exchange fixture

Synthesized, original TwinCAT 3 content, authored directly in this repository as the
fixture for acceptance criterion 7. No Beckhoff sample project, vendor tutorial project,
customer project, or other third-party TwinCAT source was copied, adapted, or
transcribed into it — see decision `0006`. It is a **sibling** of `testdata/project` and
`testdata/public`, never a modification of either (`0094` decision 11, `0099` decision 5).

Authored at block `P13-J`.

## Why it exists

> **Criterion 7:** *"Two-project NetVar/ADS fixture shows a `network_exchange` edge;
> symbol-rename impact query names the remote reader."*

`0094` decision 7 measured both existing corpora and found **zero** `ADSREAD`,
`ADSWRITE`, `ADSRDWRT` and `NETVAR` matches anywhere under `testdata/`, and no
`.tsproj`/`.xti` at all in the vendored tree. There is nothing real to scan, so this
fixture is the **only end-to-end proof blueprint §6's multi-PLC clause will ever have**
before the acceptance drill. The drill that consumes it is
`backend/tests/graph/test_criterion_7.py`.

## Domain

A bottling line and the packaging cell downstream of it, as two separate controller
projects that exchange data three ways — the shape a real plant has when one PLC cannot
reach every I/O drop. The cell needs the line's speed to match its own infeed, which is
what makes "rename `rLineSpeed` and find out who breaks" a question worth asking.

## Layout

```
multiplc/
  README.md                                   inert: never parsed
  LineController_PLC/
    LineController_PLC.plcproj                inert: the project-name anchor
    GVLs/NVL_LineData.TcGVL                   TcNetworkVariable := 'Publisher'
    POUs/MAIN_Line.TcPOU                      declares rLineSpeed, the read symbol
    POUs/IO_Bridge.TcPOU                      TcLinkTo, one end of the bridge
  CellController_PLC/
    CellController_PLC.plcproj                inert: the project-name anchor
    GVLs/NVL_LineData.TcGVL                   TcNetworkVariable := 'Subscriber'
    POUs/MAIN_Cell.TcPOU                      the literal ADSREAD, and the non-literal one
    POUs/IO_Bridge.TcPOU                      TcLinkTo, the same link path
```

Each `.plcproj` is the project-name anchor (decision `0012` §5): `_derive_project`
returns the name of the directory holding the nearest ancestor `*.plcproj`, so the two
sibling directories stamp two distinct `GraphNode.project` values. That is what makes
them **two projects** to all three extractors, every one of which skips a pair inside one
project. The `.plcproj` files and this README are never parsed —
`walk_source_files` collects only `.TcPOU`, `.TcDUT` and `.TcGVL`.

## Census

9 files, of which **6 are parseable**:

- 4 `.TcPOU` (two `MAIN_*` programs, two `IO_Bridge` programs)
- 2 `.TcGVL` (the publisher and subscriber halves of one network variable list)
- 3 inert: this `README.md` and the two `.plcproj` anchors

Every parseable file parses at stage `structured` with zero warnings, asserted by
`test_every_fixture_file_parses_at_the_structured_stage`. Every file is **LF-only and
pure ASCII**; `.gitattributes` carries `testdata/** -text`, so these bytes are stored and
checked out exactly as written on every runner, and the byte census is recorded in this
block's evidence rather than assumed.

## The four constructs, and why each is here

| Construct | Where | Why |
|---|---|---|
| `{attribute 'TcNetworkVariable' := 'Publisher'}` / `'Subscriber'` | the two `NVL_LineData.TcGVL` files | The declaration-level path, and both `NetworkDirection` values |
| `ADSREAD` with **literal** `NETID`, `PORT` and `SYMBOL` | `MAIN_Cell.TcPOU` | The call-level path with literal extraction — the half no `attrs` entry can carry |
| `{attribute 'TcLinkTo' := '…'}` on one shared link path | both `IO_Bridge.TcPOU` files | The EtherCAT bridge path, `BIDIRECTIONAL` by construction |
| A second `ADSREAD` whose `NETID` is a **variable** | `MAIN_Cell.TcPOU` | Proves the refusal. A fixture where every call resolves cannot show that the scanner declines to guess |

## Four things that would silently produce nothing

Each of these yields **zero edges, in silence, by design** — the recognized declaration
contract is the section of that name in `backend/app/graph/network_exchange.py`'s module
docstring, and a fixture written against any other syntax simply extracts nothing. They
are recorded here because the failure has no error message to search for.

1. **The NetVar list name is the declaring file's stem**, not a name inside the pragma.
   Both projects therefore declare a GVL with the *same file name*, `NVL_LineData.TcGVL`.
   A pragma naming no role yields nothing: a list with no role has no direction.
2. **The ADS symbol's leading segment must name a POU.** `AdsReference.container` takes
   everything before the first dot, and a `.TcGVL` yields only a `FILE` node whose name
   carries the `.TcGVL` extension. `'MAIN_Line.rLineSpeed'` resolves;
   `'NVL_LineData.rLineSpeedNv'` never could.
3. **Ambiguity yields nothing, in silence** (`0016` Q9 — no fall-through past an ambiguous
   rung, no warning-free guess). Exactly one node in the line controller may fold to
   `MAIN_Line`, which the drill asserts rather than assumes.
4. **Three distinct node pairs.** `edges` is keyed `(src, dst, kind)` and `to_edges`
   merges anything sharing a pair, collapsing directions and resolving protocols by
   precedence. The two GVL file nodes, the two `MAIN_*` nodes and the two `IO_Bridge`
   nodes are three separate pairs; putting two transports on one pair would shrink the
   coverage claim without failing anything.

## Deliberate departures from a real TwinCAT checkout

- **Both `TcLinkTo` pragmas name the identical link path.** Two mappings in different
  projects naming the same path are what the scanner recognises as the two ends of one
  bridge. A real EL6692 pair is described from two different `TIID` trees, and the
  authoritative topology lives in `.tsproj`/`.xti`, which v1 does not parse. This is the
  recognized contract, not a claim about how TwinCAT stores it.
- **No `.sln` or `.tsproj`.** `testdata/project` carries them for filesystem realism;
  here they would add nothing, since `_derive_project` stops at the first `.plcproj`.
- **Repository-relative paths only** (DEF-18, `0013`). Node ids hash the path string, so
  an absolute path anywhere in this tree would make every id depend on the checkout
  location — invisible locally, broken everywhere else. Swept on every test run by
  `test_no_fixture_file_carries_an_absolute_path`.
