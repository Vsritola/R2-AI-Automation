# 0012 — ST core parse model (Milestone 2, W3: S2-2, S2-3, S2-4)

**Status:** Accepted
**Date:** 2026-08-04
**Scope:** `backend/app/parsers/{degradation,twincat_unwrap,st_parser}.py`, `backend/tests/parsers/{test_degradation,test_twincat_unwrap,test_st_parser}.py`, `backend/tests/parsers/golden/*.json`, `testdata/{st,malformed}/*`, `.gitattributes`
**Related:** blueprint `BLUEPRINT_V2_4.md` §5, §6; decision `0010-graph-and-parser-contract-freeze.md` (frozen `base.py`/`line_map.py`/`graph/models.py` contracts consumed, never redefined, here); `MILESTONE_2_MASTER_OUTLINE.md` §3.2 (S2-2/S2-3/S2-4), §4 (W3), §5 (criteria 2, 6)

## Context

W1-C froze the parser protocol (`base.py`), the line-map structure
(`line_map.py`) and the graph models (`graph/models.py`) without a concrete
implementation. W3 is the first wave to populate them for a real language:
IEC 61131-3 Structured Text as authored inside TwinCAT's `.TcPOU`/`.TcDUT`/
`.TcGVL` XML containers, plus plain `.st`/`.exp` text. This record states the
design choices made while doing that, so W5 (global reference resolution),
W6 (the remaining languages, sharing `degradation.py`) and W4 (the O3
round-trip serializer, consuming `twincat_unwrap.py`'s byte ranges directly)
inherit the argument rather than re-deriving it.

Clean-room (decision 0006, restated per this wave's binding directive): the
only authorized design input is blueprint §6; no RepoWise source was read.

## Decisions

### 1. New `WARN_*` codes (`base.py` lines 32–37 require every one be recorded)

`base.py` freezes `WARN_CODE_PATTERN` and the two ladder-transition codes
(`WARN_FALLBACK_REGEX` = `WARN_PARSE_FALLBACK_REGEX`, `WARN_FALLBACK_CHUNK` =
`WARN_PARSE_FALLBACK_CHUNK`). W3 adds five, all matching that pattern:

| Code | Module | Meaning |
|---|---|---|
| `WARN_ENCODING_REPLACED` | `degradation.py` | The container/file could not be decoded as `utf-8-sig` or `cp1252`; a lossy `utf-8` decode with `errors="replace"` was used instead. A lossy decode cannot be called a structured parse, so this always accompanies a fall-back to `regex_chunk`. |
| `WARN_XML_MALFORMED` | `twincat_unwrap.py` | `xml.etree.ElementTree` raised `ParseError` on the container's pass-1 well-formedness check. Pass 2 (byte-anchored block scan) still runs over the raw text, but the tracker drops to `regex_chunk`. |
| `WARN_XML_NO_BLOCKS` | `twincat_unwrap.py` | Zero `<Declaration>`/`<Implementation>` blocks were found in an otherwise-processed container. `LineMap.blocks` is `min_length=1`, so an empty map is unconstructable by design — this code always accompanies `line_map is None`, never an empty `LineMap`. |
| `WARN_ST_UNBALANCED_BLOCK` | `st_parser.py` | One member's control-construct nesting (`IF/CASE/FOR/WHILE/REPEAT` and their `END_*`/`UNTIL`) did not close. Scoped to the member that failed; the file's reported stage is the lowest rung any member needed (`lowest_stage`). Always paired with `WARN_FALLBACK_REGEX`. |
| `WARN_PARSE_INTERNAL_ERROR` | `st_parser.py` | Catch-all: an unexpected exception during structured parsing was caught, and the file was returned as a `chunk_index` result instead of propagating. Per `base.py` lines 10–14, a parser that raises is a defect in that parser — this code is the seam that keeps that contract true even when a defect exists. |

### 2. `NodeKind` mapping table, and why the frozen enum was not extended

`NodeKind` (`graph/models.py`) is a W1-C frozen contract with no `action`,
`property`, `struct` or `enum` member. Extending it was rejected: every
consumer of the frozen enum (the DDL, the store's queries, W5's identity
resolution, W8's UI) would need to know about ST-specific sub-kinds that do
not generalize to C++/C#/SQL, and the enum's stated purpose is a small,
domain-spanning vocabulary, not a per-language taxonomy. Instead, the closest
matching frozen kind is used, and the ST-specific detail is recorded in
`attrs["st_kind"]`, which any consumer may safely ignore:

| ST construct | `NodeKind` | `attrs["st_kind"]` |
|---|---|---|
| `PROGRAM`, `FUNCTION_BLOCK` | `pou` | *(absent)* |
| `FUNCTION` | `function` | *(absent)* |
| `METHOD` | `method` | *(absent)* |
| `ACTION` | `method` | `"action"` |
| `Property` `<Get>` accessor | `method` | `"property_get"` |
| `Property` `<Set>` accessor | `method` | `"property_set"` |
| `TYPE ... STRUCT` | `class` | `"struct"` |
| `TYPE ... : (...)` enum | `class` | `"enum"` |
| `TYPE ... :` alias | `class` | `"alias"` |
| Container/plain file | `file` | *(absent)* |

### 3. Decision W3-D1 (approved by the user, 2026-08-04) — `declares`-only edges

`GraphEdge.src`/`dst` are node ids, not names. A call to `FB_Pump.Run` or a
read of `GVL.bRun` cannot be given a `dst` id at single-file parse time — the
callee usually lives in another file, and choosing among same-name
candidates across files is exactly the exact→normalized→alias ladder that
S2-8 owns at W5. `NodeKind` also has no `variable` member, so a read/write
target cannot be fabricated as a node to point an edge at.

W3 therefore emits **`declares` edges only** (parent→child: `FILE`→top-level
unit, POU→method/action/property accessor), both endpoints locally
derivable via `derive_node_id`. Every reference that cannot be resolved
locally — `calls`, `reads`, `writes`, `direct_addresses`, `pragmas`,
`std_fb_instances` — is recorded as a structured list on the *declaring*
node's `attrs`, each entry a `{"text": ..., "span": ...}` object whose span
is already resolved through `LineMap.resolve_span` into original
source-file coordinates. W5's graph builder (S2-8) reads these lists and
converts them into real `calls`/`reads`/`writes`/`tag_bind` edges once every
file in a project has been parsed and cross-file candidates exist. This is
the intended two-pass architecture — single-file parse, then global
resolution — not a deferred feature.

### 4. Decision W3-D2 (approved by the user, 2026-08-04) — tolerated constructs are warning-free

Blueprint §6 says pragmas and direct addresses are "tolerated and
preserved", and acceptance criterion 6 says the pragma/direct-address
fixture "survives the fallback ladder without loss". The assertable reading
adopted here: for a file whose only unusual content is a tolerated
construct, `stage == structured`, **zero** warnings whose code starts with
`WARN_PARSE_FALLBACK`, and every pragma, direct address and pointer
dereference is present verbatim in the declaring node's `attrs`. Emitting a
warning for every pragma would make criterion 6 unfalsifiable — a parser
that warned on every tolerated construct would trivially "survive the
ladder" while still generating noise indistinguishable from real
degradation. Warnings are reserved for actual fidelity loss.

### 5. Project derivation rule (needed because `parse(path)` receives no project argument)

`derive_node_id` requires a project name. `StructuredTextParser.parse`
derives one by walking upward from the file: the nearest ancestor directory
containing a `*.plcproj` file; else the nearest ancestor containing a
`*.tsproj` file; else the file's immediate parent directory's name. The
walk stops at whichever comes first: a directory containing `.git`, the
filesystem root, or 20 levels of ancestry. This keeps derivation a pure
directory-name read — no file content is inspected to make this decision —
which is why no frontier/O-tier review was required for this rule (§5 of
the governing `HANDOFF_TO_ACT.md`).

### 6. Encoding ladder

Every container/file is read as bytes and decoded in this order: `utf-8-sig`
(strips a BOM if present) → on `UnicodeDecodeError`, `cp1252` (the common
legacy encoding for TwinCAT XAE exports) → on a second failure, `utf-8` with
`errors="replace"`, which always succeeds but is lossy, so it emits
`WARN_ENCODING_REPLACED` and drops the tracker to `regex_chunk`. `content_hash`
is always `content_hash_bytes` over the raw, pre-decode bytes (`base.py`
lines 82–89), so the hash is stable regardless of which rung of this ladder
was used.

### 7. Parser identity: `name`/`version`, and the index-invalidation consequence

`StructuredTextParser.name = "st"`, `version = "1.0.0"`. Per `base.py` lines
120–124, a parser's `(name, version)` pair is part of the index's identity
contract: bumping `version` for this parser invalidates every previously
indexed row this parser produced, forcing a re-parse on the next ingest.
`1.0.0` is the correct value for the first real implementation landing in
this wave; there is no prior indexed data to invalidate.

### 8. `.gitattributes` byte-fidelity rule

`LineMapBlock` anchors every block by **byte** range in the container, and
`content_hash` is computed over **raw bytes**. Backend CI runs both
`ubuntu-latest` and `windows-latest`. Without an explicit git attribute, git's
`core.autocrlf` line-ending translation would make a `.TcPOU` fixture's
worktree bytes differ between a Windows checkout and a Linux checkout of the
identical commit — `container_start_byte`, `container_end_byte`,
`LineEnding` and `content_hash` would each differ per runner, and any
assertion pinned to one runner's numbers would fail on the other. `.gitattributes`
marks `testdata/**`, `*.TcPOU`, `*.TcDUT`, `*.TcGVL` and `*.exp` as `-text`
(no translation, ever), scoped to exactly those paths so it cannot
renormalize unrelated files (e.g. `.cs` sources checked by
`dotnet format --verify-no-changes` in the pre-flight gate).

## Findings recorded, not fixed

None. No defect was found during this wave's implementation, verification
or gate runs; `DEF-nn` numbering is unchanged from decision 0010's (still
ending at `DEF-17b`, tracked in `docs/decisions/0009-toolchain-and-supply-chain-hardening.md`
and its W2-A addendum).

## Consequences

- W5's graph builder (S2-8) reads `calls`/`reads`/`writes`/`direct_addresses`/
  `pragmas`/`std_fb_instances` off `attrs` on the nodes this parser emits and
  resolves them into real edges; it does not need to re-parse ST text to
  recover this information.
- W4's round-trip serializer (O3, frontier lane) consumes
  `twincat_unwrap.py`'s `LineMapBlock` byte ranges directly to substitute
  edited text back into the original container without disturbing any other
  byte. A wrong offset here becomes a corrupted `.TcPOU` there — this is
  why W3-C carried this wave's only conditional-escalation clause.
- W6 imports `LadderTracker`, `chunk_text`, `CHUNK_MAX_LINES` and
  `WARN_ENCODING_REPLACED` from `degradation.py` unchanged for the
  QuickScript/C++/C#/SQL parsers, rather than re-implementing a ladder.
- Bumping `StructuredTextParser.version` in any future wave invalidates this
  parser's previously indexed rows (§7 above); this is now a documented,
  not implicit, consequence for whoever makes that change.

## Evidence

`docs/verification/evidence/m2-w3-st-core.txt` — per-block commit SHAs, the
mypy 57→58→59→60 progression, pytest counts, the A5 ground-truth table, the
`extracted→original` line-map proof and push #1's CI record.
`docs/verification/evidence/m2-criterion-6-ladder.txt` — the pragma/direct-
address fixture's zero-fallback-warning proof.
`docs/verification/evidence/m2-criterion-2-degradation.txt` (W3 portion) —
the malformed-fixture never-raises proof.
