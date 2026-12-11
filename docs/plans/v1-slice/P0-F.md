# Block

**P0-F** — `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` §14, Phase 0, row P0-F.
**Lane: L4 (infra). Stage: S3-equivalent** — fully pre-planned, zero design latitude on
layout, manifest and verification; ambiguity is a halt.

Commit a real 20–50 POU TwinCAT project as `testdata/project/`. **No file under
`backend/`, `frontend/`, `scripts/` or `.github/` is touched.** This block writes
fixture content and one evidence file, and nothing else.

Per §14: *"P0-F is not optional. Step one of the journey is 'point at a TwinCAT project'
and there is nothing to point at. A graph browser rendering five nodes does not
demonstrate a code-graph product, and this corpus is also your only honest signal on
ingest performance and graph usefulness."* The row is marked **never cut**.

**Durable rules this brief operates under — read them, do not restate them here:**
outline **§7.10 RC-1…RC-4**, **§7.11**, **§7.2** (evidence integrity), **§7.4**
(forbidden files). Nothing in this file survives the next Plan cycle; anything worth
keeping goes to `V1_SLICE_MASTER_PLAN.md`.

# The push pause governs this block

`docs/verification/GITHUB_PAUSED.md` exists. **Push ceiling: 0.** This block does not
push, and `scripts/close-block.ps1` refuses to run while that file is present (its
step 0 gate). Consequences, decided here so no Act session re-litigates them:

- Every batch **commits locally** and runs `scripts/local-backup.ps1` afterward — the
  sanctioned substitute for the push, per `GITHUB_PAUSED.md` §4.
- **The P0-F row is not ticked by this block.** `PROGRESS.md` line 29 makes
  `close-block.ps1` the only writer of a `done` tick, and it cannot run under the pause.
  The row moves `todo` → `wip` at B0 and **stays `wip`**. Closure is owed to the first
  post-resume session, which runs `close-block.ps1 -BlockId P0-F`.
- **Do not hand-tick the row. Do not delete or edit `GITHUB_PAUSED.md`.** Both are halt
  conditions. Only the operator resumes pushes.
- **If `GITHUB_PAUSED.md` is absent at B0**, pushes have been resumed: run this block
  unchanged through B4, then close normally with `close-block.ps1 -BlockId P0-F`. That
  is the only branch in this brief, and B0 step 0.2 resolves it once, in writing.

# Cline Task Boundaries

One block, five batches: B0, B1, B2, B3, B4. **B1–B3 are pure file authoring and are
individually resumable** — each ends in a local commit, so a session that runs out of
context mid-corpus loses nothing.

| Artifact written | Next task reads |
|---|---|
| `testdata/project/**` (49 files), `docs/verification/evidence/m2-p0f-corpus.txt`, `PROGRESS.md` (row status + notes) | **P1-F**, whose proof is `POST /ingest` on `testdata/project/`; and the first post-resume session, which ticks the row |

- **Context budget:** 60K per session. **Split point:** at the end of any batch, if 45K
  is crossed, commit that batch and end the session. Do not begin a new batch above 45K.
- **B4 runs only when all 49 files exist.** It is the only batch that may not be split.
- **Terminal state per session: working tree clean, `ahead N`** where N grew by the
  number of commits that session made. This is designed under the pause. Do not "fix" it.

# Target Files

| Path | State | Written by |
|---|---|---|
| `testdata/project/**` | To be created — 49 files | B1, B2, B3 |
| `docs/verification/evidence/m2-p0f-corpus.txt` | To be created | B0, B4 |
| `PROGRESS.md` | Exists, tracked — **row P0-F status field + the notes section only** | B0, B4 |

**Read-permitted / write-forbidden for this entire session:**
`BLUEPRINT_V2_4.md`, `MILESTONE_2_MASTER_OUTLINE.md`, `V1_SLICE_MASTER_PLAN.md`,
`docs/decisions/**`, `docs/verification/GITHUB_PAUSED.md`,
`docs/verification/PENDING_CI_RECORDS.md`, `scripts/**`, `.github/workflows/ci.yml`,
`.gitattributes`, `.claude/**`, everything under `docs/verification/evidence/` except
this block's own new file, everything under `backend/`, `frontend/` and
`testdata/st/` and `testdata/malformed/`. **No history rewrite, ever.**

**No ledger entry is owed.** RC-3 opens an entry *before a push*. This block does not
push, so writing one would be a fabricated record. `PENDING_CI_RECORDS.md` is not
touched. The `W5-D2 push 1` entry stays OPEN and owned by W6-B.

# Why hand-authored, not generated

A generator script under `scripts/` was considered and **rejected**. It is a file §14
did not name; the corpus is committed either way so the generator carries maintenance
surface with no consumer; and templated output produces a regular, repetitive
call graph, which defeats the one thing this corpus exists to provide — an honest
signal on graph usefulness. **Author the files directly. Do not add a generator.**

Provenance is **synthesized, original, authored in this repository**. Do not copy,
adapt, or transcribe a Beckhoff sample project, a vendor tutorial project, a customer
project, or any third-party TwinCAT source. Decision `0006` sets this repository's
posture on third-party source entering the tree; a licence-encumbered corpus in
`testdata/` would re-open exactly the question `0006` closed. **Importing third-party
project source is a halt condition.**

# Context Gathering (For Execution Agent)

**CONSTRAINT:** no file over 50 lines may be read whole. Locate by grep, never by a
line number quoted from this brief.

- `testdata/st/FB_Pump.TcPOU` — read whole (2085 B). This is the **container template**:
  the XML declaration, the `TcPlcObject` element and its two version attributes, the
  `POU` element with `Name`/`Id`/`SpecialFunc`, `Declaration`/`Implementation` in CDATA,
  and the nested `Method` / `Action` / `Property` (with `Get`/`Set`) shapes.
- `testdata/st/ST_Status.TcDUT` (339 B) and `testdata/st/GVL_Constants.TcGVL` (313 B) —
  read whole. The DUT and GVL container shapes.
- `testdata/README.md` — read whole. Update it in B3 (see 3.3).
- **Do not read** `MILESTONE_2_MASTER_OUTLINE.md`, `BLUEPRINT_V2_4.md`,
  `V1_SLICE_MASTER_PLAN.md`, or `backend/app/parsers/st_parser.py` whole. Everything
  this block needs is in this brief.

**Answer in writing, from a read, before B1 begins**, into evidence §2:

1. The exact `TcPlcObject` opening tag from `FB_Pump.TcPOU`, verbatim.
2. Whether `FB_Pump.TcPOU` indents CDATA bodies with tabs or spaces.
3. That `.gitattributes` marks `testdata/**` as `-text`, quoted.

# Facts this brief already resolved — do not re-derive

Established in the P0-F planning session; recorded so no Act session spends context
rediscovering them.

| Fact | Consequence for this block |
|---|---|
| `POST /ingest` (`backend/app/routes/ingest.py`) is a 15-line stub that **ignores its payload**. No directory walker exists anywhere in `backend/app`. | The corpus **cannot** be validated through ingest this block. B4 validates by calling the parser directly. Proving `/ingest` on it is **P1-F's** job, not this one's. |
| `st_parser.py` accepts exactly `.st`, `.exp`, `.tcpou`, `.tcdut`, `.tcgvl` (casefolded). `can_parse()` does not read the file. | Only these extensions carry graph content. `.sln` / `.tsproj` / `.plcproj` are inert realism. |
| Project name derivation (`0012` §5): nearest ancestor holding `*.plcproj`, else `*.tsproj`, else the parent directory's name; walk stops at a directory containing `.git`. | The corpus **must** carry a `.plcproj`, or every POU is attributed to its own folder name (`POUs`, `DUTs`, …). The `.plcproj` directory's name becomes the project name. |
| Node ids hash the **path string** (`0013`, DEF-18). | Nothing in the corpus may contain an absolute path — not in a comment, not in a `.plcproj`, not in a pragma. B4 asserts this. |
| `.gitattributes` marks `testdata/**` `-text`; the parser records the observed line ending and hashes raw bytes. | Line endings are preserved exactly as authored. §B1.1 fixes them deliberately. |
| `board.ps1 -Check`'s reverse-drift rule matches only `^ev:` proofs. P0-F's proof field is `file:testdata/project/`. | Writing this block's evidence file while the row is `wip` does **not** trip reverse-drift. **Do not add a `partial:` entry** — there is nothing to exempt. |
| Preflight gates lint/type/test `backend/` only, and build the C# solution by explicit path (`frontend/AutomationAI.sln`). | New fixture files are reachable by no gate except pytest. B4.2 runs preflight anyway, to prove the stray `.sln` disturbs nothing. |

# The corpus

## Layout

The `.plcproj` anchors project attribution, so its directory name is the project name
every node id inherits. It is `PlantLine_PLC`.

```
testdata/project/
  README.md                          <- provenance; not parsed
  PlantLine.sln                      <- realism; not parsed
  PlantLine/
    PlantLine.tsproj                 <- realism; not parsed
    PlantLine_PLC/
      PlantLine_PLC.plcproj          <- project-name anchor; not parsed
      DUTs/                          <- 8 .TcDUT
      GVLs/                          <- 5 .TcGVL
      POUs/
        MAIN.TcPOU
        Comms/                       <- 3 .TcPOU
        Control/                     <- 9 .TcPOU
        Devices/                     <- 8 .TcPOU
        Functions/                   <- 5 .TcPOU
        Stations/                    <- 6 .TcPOU
```

**Census: 32 POUs, 8 DUTs, 5 GVLs — 45 parseable files**, plus 4 inert files = **49**.
32 sits inside §14's 20–50 band with headroom, and satisfies P1-F's "20+ POU project".

## Domain

A **bottling and packaging line** with clean-in-place. Chosen because it yields a
naturally layered call graph — line → station → device → utility — rather than a flat
one, and because every construct in it is recognisable to the automation engineer this
product is for.

## Manifest

`SpecialFunc="None"` on every `POU` element. Every file's POU/DUT/GVL `Name` attribute
equals its filename stem.

### DUTs — `PlantLine_PLC/DUTs/`

| File | Kind | Contents |
|---|---|---|
| `E_StationState.TcDUT` | ENUM | `Idle`, `Starting`, `Running`, `Holding`, `Stopping`, `Faulted` |
| `E_AlarmSeverity.TcDUT` | ENUM | `Info`, `Warning`, `Alarm`, `Critical` |
| `E_ValveState.TcDUT` | ENUM | `Closed`, `Opening`, `Open`, `Closing`, `Fault` |
| `ST_MotorCmd.TcDUT` | STRUCT | run/jog/reverse BOOLs, speed setpoint REAL |
| `ST_MotorStatus.TcDUT` | STRUCT | running/fault BOOLs, actual speed REAL, current REAL, runtime hours UDINT |
| `ST_PidParams.TcDUT` | STRUCT | `rKp`, `rTn`, `rTv`, `rOutMin`, `rOutMax` |
| `ST_AlarmRecord.TcDUT` | STRUCT | id UDINT, severity `E_AlarmSeverity`, text STRING(80), timestamp DT, acknowledged BOOL |
| `ST_Recipe.TcDUT` | STRUCT | name STRING(40), fill volume REAL, cap torque REAL, line speed REAL, temperature setpoint REAL |

### GVLs — `PlantLine_PLC/GVLs/`

| File | Contents |
|---|---|
| `GVL_Io.TcGVL` | `VAR_GLOBAL` with `AT %I*` / `AT %Q*` direct-address declarations — discrete inputs, analog inputs, outputs |
| `GVL_Plant.TcGVL` | line-wide state: `eLineState : E_StationState`, running/estop BOOLs, throughput counters |
| `GVL_Alarms.TcGVL` | `ARRAY[1..64] OF ST_AlarmRecord`, active count, global ack |
| `GVL_Recipe.TcGVL` | active `ST_Recipe`, an `ARRAY[1..16] OF ST_Recipe` store, selected index |
| `GVL_Cip.TcGVL` | `VAR_GLOBAL CONSTANT` CIP timings and temperatures |

### POUs

`FB` = FUNCTION_BLOCK, `PRG` = PROGRAM, `FUN` = FUNCTION. **"Calls / uses" is binding** —
each named target must genuinely appear in that POU's declaration or implementation.
Additions beyond the listed targets are permitted; omissions are not.

#### `POUs/Devices/` — 8 FB

| File | Kind | Calls / uses |
|---|---|---|
| `FB_Motor.TcPOU` | FB | `ST_MotorCmd`, `ST_MotorStatus`, `GVL_Io`, `F_Clamp` |
| `FB_Vfd.TcPOU` | FB | `FB_Motor`, `FB_Ramp`, `ST_MotorCmd`, `F_Scale` |
| `FB_Valve.TcPOU` | FB | `E_ValveState`, `GVL_Io`, `FB_Debounce` |
| `FB_Pump.TcPOU` | FB | `FB_Vfd`, `FB_Pid`, `ST_PidParams`, `FB_Totalizer` |
| `FB_Cylinder.TcPOU` | FB | `GVL_Io`, `FB_Debounce`, `FB_EdgeLatch` |
| `FB_Conveyor.TcPOU` | FB | `FB_Vfd`, `FB_Sensor_Discrete`, `FB_Interlock` |
| `FB_Sensor_Analog.TcPOU` | FB | `GVL_Io`, `F_Scale`, `F_EngUnits`, `F_LinInterp` |
| `FB_Sensor_Discrete.TcPOU` | FB | `GVL_Io`, `FB_Debounce` |

#### `POUs/Control/` — 9 FB

| File | Kind | Calls / uses |
|---|---|---|
| `FB_Pid.TcPOU` | FB | `ST_PidParams`, `F_Clamp` |
| `FB_Ramp.TcPOU` | FB | `F_Clamp` |
| `FB_Interlock.TcPOU` | FB | `GVL_Plant`, `FB_AlarmManager`, `E_AlarmSeverity` |
| `FB_Sequencer.TcPOU` | FB | `E_StationState`, `GVL_Plant` |
| `FB_AlarmManager.TcPOU` | FB | `GVL_Alarms`, `ST_AlarmRecord`, `E_AlarmSeverity` |
| `FB_RecipeManager.TcPOU` | FB | `GVL_Recipe`, `ST_Recipe` |
| `FB_Totalizer.TcPOU` | FB | `F_Scale` |
| `FB_Debounce.TcPOU` | FB | *(leaf — `TON` only)* |
| `FB_EdgeLatch.TcPOU` | FB | *(leaf — `R_TRIG`/`F_TRIG` only)* |

#### `POUs/Functions/` — 5 FUN

| File | Kind | Signature intent |
|---|---|---|
| `F_Scale.TcPOU` | FUN : REAL | raw→engineering linear scale; calls `F_Clamp` |
| `F_Clamp.TcPOU` | FUN : REAL | clamp to min/max; leaf |
| `F_LinInterp.TcPOU` | FUN : REAL | two-point interpolation; leaf |
| `F_EngUnits.TcPOU` | FUN : STRING(16) | unit suffix lookup; leaf |
| `F_Crc16.TcPOU` | FUN : WORD | CRC-16 over a byte array; leaf |

#### `POUs/Comms/` — 3 FB

| File | Kind | Calls / uses |
|---|---|---|
| `FB_ModbusClient.TcPOU` | FB | `F_Crc16`, `GVL_Plant`, `FB_EdgeLatch` |
| `FB_OpcUaPublisher.TcPOU` | FB | `GVL_Plant`, `GVL_Recipe`, `ST_Recipe` |
| `FB_IoDiagnostics.TcPOU` | FB | `GVL_Io`, `FB_AlarmManager`, `E_AlarmSeverity` |

#### `POUs/Stations/` — 6 PRG

Every station PRG uses `FB_Sequencer`, `E_StationState` and `GVL_Plant`, plus:

| File | Also calls / uses |
|---|---|
| `PRG_Infeed.TcPOU` | `FB_Conveyor`, `FB_Sensor_Discrete`, `FB_Interlock` |
| `PRG_Filler.TcPOU` | `FB_Pump`, `FB_Valve`, `FB_Sensor_Analog`, `FB_RecipeManager` |
| `PRG_Capper.TcPOU` | `FB_Vfd`, `FB_Cylinder`, `FB_RecipeManager` |
| `PRG_Labeller.TcPOU` | `FB_Conveyor`, `FB_Sensor_Analog`, `FB_EdgeLatch` |
| `PRG_Palletizer.TcPOU` | `FB_Cylinder`, `FB_Conveyor`, `FB_Interlock` |
| `PRG_Cip.TcPOU` | `FB_Pump`, `FB_Valve`, `GVL_Cip`, `FB_Totalizer` |

#### `POUs/MAIN.TcPOU` — 1 PRG

Calls all six station PRGs, plus `FB_AlarmManager`, `FB_IoDiagnostics`,
`FB_ModbusClient`, `FB_OpcUaPublisher`, and reads `GVL_Plant`.

## Authoring rules — binding

**B1.1 Line endings.** **CRLF throughout**, matching real TwinCAT XAE output and the
existing `.TcPOU`/`.TcDUT` fixtures — **except** `GVLs/GVL_Cip.TcGVL` and
`POUs/Functions/F_Crc16.TcPOU`, which are **LF**, deliberately exercising the mixed
line-ending path the way `testdata/st/GVL_Constants.TcGVL` already does. `.gitattributes`
preserves both exactly. Author freely, then normalise each file at the end of its batch
with an explicit byte write, and **assert the result** — B4.1 re-checks every file.

**B1.2 Indentation.** Tabs inside `Declaration` and `Implementation` bodies (matching
`FB_Pump.TcPOU`); two spaces for XML element nesting.

**B1.3 CDATA.** Every `Declaration` and `Implementation` body is wrapped in `CDATA`,
**except** `GVLs/GVL_Plant.TcGVL`, whose `Declaration` is plain escaped text — mirroring
the non-CDATA path `testdata/st/GVL_Constants.TcGVL` exercises.

**B1.4 GUIDs.** Every `Id` is a fixed literal, lowercase, standard `{8-4-4-4-12}` form,
written once and never regenerated. **Every GUID in the corpus must be unique** —
including those on nested `Method` / `Action` / `Property` / `Get` / `Set` elements.
B4.1 asserts uniqueness across the whole corpus.

**B1.5 Construct envelope.** Stay within constructs already demonstrated by
`testdata/st/*`: `VAR`/`VAR_INPUT`/`VAR_OUTPUT`/`VAR_IN_OUT`/`VAR_GLOBAL`/`CONSTANT`
blocks, `AT %I*`/`%Q*` direct addresses, `TYPE…STRUCT`/`END_STRUCT`, `TYPE…(…)` enums,
`IF`/`CASE`/`FOR`/`WHILE`, FB instance declaration and call, method/action/property
members, standard IEC library blocks (`TON`, `TOF`, `R_TRIG`, `F_TRIG`, `CTU`), and
`(* … *)` / `//` comments. **No `EXTENDS`, `IMPLEMENTS`, `INTERFACE`, or `__NEW`.** The
B4.1 parse asserts this empirically — anything outside the envelope surfaces as a
`WARN_*` and is a halt.

**B1.6 Richness.** At least four POUs carry a `Method`, at least two carry an `Action`,
and at least two carry a `Property` with both `Get` and `Set`. `FB_Motor`, `FB_Pid`,
`FB_Sequencer` and `FB_AlarmManager` are the four that must carry methods. This exists
so the accessor path (`0012` §2, §3) has real data behind it.

**B1.7 No absolute paths.** Nothing anywhere in the corpus — comment, pragma, `.plcproj`,
`.sln`, `README.md` — may contain an absolute filesystem path, a drive letter, or a
`/home/runner` style path. DEF-18 and decision `0013`. B4.1 asserts this.

**B1.8 No secrets, no real endpoints.** Comms POUs use RFC-5737 documentation addresses
(`192.0.2.0/24`) and placeholder credentials that are obviously placeholders.

# Execution Steps

## B0 — Preconditions

No corpus file is written in B0. Every command's output is machine-captured into
evidence §1 by redirection, never retyped.

**0.1 Tooling.** `git --version`, `$PSVersionTable.PSVersion`, and the `.venv` Python
version. Capture verbatim.

**0.2 Pause state — resolve the one branch.** `Test-Path docs/verification/GITHUB_PAUSED.md`.
Record the boolean in evidence §1 and state in one sentence which branch this block
takes: **present** → push ceiling 0, row stays `wip`, no `close-block.ps1`; **absent** →
close normally at B4.4. Everything between B0 and B4.3 is identical either way.

**0.3 Tree state.** `git status --porcelain` (expect empty) and `git status -sb`.
**Halt** on any pre-existing modification — an unexplained path is resolved before
authoring, never at the commit.

**0.4 Collision check.** `Test-Path testdata/project`. **Halt if it exists** — a
partial corpus from an earlier session is resumed, not overwritten, and resuming is
B1's job with the manifest as the checklist. Record which files already exist.

**0.5 Row state.** Grep `PROGRESS.md` for the `P0-F` row. Confirm status is `todo` (or
`wip`, if resuming), `dep:P0-A` is `done`, and `spec:` already points at this brief.
**Halt** if the dep is not satisfied. Set the row's status field to `wip` — that is the
**only** field this block changes. **Do not touch its checkbox, spec, proof, or scope
fields.**

## B1 — Scaffold, DUTs, GVLs, Functions (22 files: 4 inert + 8 + 5 + 5)

**1.1** Create the directory tree from §Layout.

**1.2** Write the four inert files: `README.md` (provenance — synthesized for this
repository, no third-party source, per `0006`; states the census and that `.sln`/
`.tsproj`/`.plcproj` are realism only), `PlantLine.sln`, `PlantLine/PlantLine.tsproj`,
`PlantLine/PlantLine_PLC/PlantLine_PLC.plcproj`. Keep them minimal and plausible; they
are never parsed. **No absolute paths** (B1.7).

**1.3** Write the 8 DUTs, 5 GVLs and 5 Functions per §Manifest, under all §Authoring
rules.

**1.4** Normalise line endings per B1.1 and assert the result before committing.

**1.5 Commit locally.** `P0-F: TwinCAT corpus scaffold, DUTs, GVLs, functions`. Then
run `scripts/local-backup.ps1`. **Do not push.**

## B2 — Devices and Control (17 files)

**2.1** Write the 8 `Devices/` and 9 `Control/` FBs per §Manifest, under all §Authoring
rules. Honour the "Calls / uses" column exactly.

**2.2** Normalise and assert line endings.

**2.3 Commit locally.** `P0-F: TwinCAT corpus device and control function blocks`. Then
run `scripts/local-backup.ps1`. **Do not push.**

## B3 — Comms, Stations, MAIN (10 files)

**3.1** Write the 3 `Comms/` FBs, 6 `Stations/` PRGs and `MAIN.TcPOU` per §Manifest.

**3.2** Normalise and assert line endings.

**3.3** Update `testdata/README.md`'s structure list to name `project/` — one line,
describing it as the TwinCAT project corpus. Do not restructure that file.

**3.4 Commit locally.** `P0-F: TwinCAT corpus comms, stations, MAIN`. Then run
`scripts/local-backup.ps1`. **Do not push.**

## B4 — Verify, record, hand off

**B4 runs only when all 49 files exist.** Assert that first; if any are missing, this
is not B4 — return to the owning batch.

**4.1 Verify the corpus.** Write a scratch script **outside the repository** (the
session scratchpad) that, from the repository root, does all of the following and
writes one report file. Capture that report verbatim into evidence §3. Every assertion
below is a **halt** on failure.

| # | Assertion |
|---|---|
| a | File census: exactly 32 `.TcPOU`, 8 `.TcDUT`, 5 `.TcGVL` under `testdata/project/`, and 49 files total |
| b | Every parseable file parses via `StructuredTextParser.parse()` given a **repository-relative** path — zero exceptions |
| c | Zero `WARN_*` codes across the whole corpus. Any warning is a halt: it means B1.5's envelope was exceeded |
| d | Every derived project name is `PlantLine_PLC` — proving the `.plcproj` anchor works |
| e | GUID uniqueness across every `Id` attribute in the corpus |
| f | No absolute path, drive letter, or `/home/` string in any corpus file (B1.7) |
| g | Line endings match B1.1 exactly — CRLF everywhere but the two named LF files |
| h | Node/edge totals, and the per-POU call-edge count, reported as **numbers** — this is the ingest-usefulness signal §14 asks for |

Record the **exit code** of the report script. Per §7.2, a search that finds nothing
exits non-zero with empty stdout — if any assertion is implemented that way, say so
explicitly so the record cannot be misread.

**4.2 Preflight.** `powershell.exe -ExecutionPolicy Bypass -File .\scripts\preflight.ps1`,
redirected to a scratch file outside the repository; capture the tail into evidence §4.
This block changes no Python and no C#, so a failure is pre-existing or environmental,
and `preflight.ps1` and `ci.yml` are write-forbidden. Classify mechanically:

| Tail contains | Record as | Then |
|---|---|---|
| `dotnet` and (`not found` or `not recognized` or `PATH`) | `FAILED (environment — local twin of DEF-19)` | Halt |
| exit code 0 | `PASS` | Continue |
| anything else, non-zero exit | `FAILED (pre-existing)` | Halt |

If it exits non-zero having printed **no** `Gate Failed:` line, it was Gate 0 — that
gate has no try/catch and dies silently. Record it as such.

**4.3 Assert the commit set by derivation.** `git status --porcelain` must show only
paths under `testdata/project/`, `testdata/README.md`, `PROGRESS.md`, and this block's
evidence file. **Halt** on any extra path, any `*.db` / `-wal` / `-shm`, or any expected
file missing. Do not commit from a remembered file count.

**4.4 Close.**

- **Pause present (the 0.2 branch):** leave the row `wip`. Add one line to
  `PROGRESS.md`'s notes section stating that P0-F's corpus is complete and committed
  locally, that the `done` tick is owed to the first post-resume session running
  `close-block.ps1 -BlockId P0-F`, and citing this block's final commit SHA (RC-1 —
  a block id and a SHA, never a document path). Commit locally, run
  `scripts/local-backup.ps1`, **do not push**.
- **Pause absent:** run `close-block.ps1 -BlockId P0-F` and let it carry preflight →
  ledger → commit → push → one blocking `gh run watch --exit-status` → evidence → tick.
  RC-2 and RC-4 apply and the script enforces them.

**4.5 Final state assertion.** `git status --porcelain` → empty. `git status -sb` →
`## main...origin/main [ahead N]`. Record both verbatim in `HANDOFF_TO_PLAN.md`
alongside the §4.1 numbers. Any other terminal state is a reportable deviation.

# Model Execution & Switching Directive

| Batch | Lane | Model | Rules |
|---|---|---|---|
| B0–B4 | L4 (infra) | **Sonnet 5** | `Cline_Rules_Act_Mode_Architect.md` |

Uniform across all batches, so this is correctly one task. S3-equivalent by envelope —
the layout, manifest, census, and every verification assertion are fixed here, and
ambiguity is a halt. The residual latitude is the **prose of each ST body**, which is
reversible, adds no public contract, and is pinned by the B4.1 assertions — squarely
inside `CLAUDE.md` §6.4's in-flight allowance.

**Per outline §2.2 rule 4, a session in this envelope that meets an open decision halts
and hands off — it never resolves the ambiguity itself.**

# Failure Protocol

- **Max retries:** 0 for preflight. Step 4.2 forbids fixing anything this block, so any
  failure is pre-existing or environmental and routes to Plan.
- **Halt conditions:**
  - Any push, for any reason, while `GITHUB_PAUSED.md` exists (0.2).
  - Any edit to `GITHUB_PAUSED.md`, `PENDING_CI_RECORDS.md`, `scripts/**`,
    `.gitattributes`, or any write-forbidden path.
  - Hand-ticking the P0-F checkbox to `[x]` (PROGRESS.md line 29).
  - `dep:P0-A` not `done` (0.5).
  - `testdata/project/` exists with content not accounted for by the manifest (0.4).
  - Third-party TwinCAT project source imported, in whole or in part.
  - Any `WARN_*` from the corpus parse, or any parse exception (4.1b, 4.1c).
  - A derived project name other than `PlantLine_PLC` (4.1d).
  - A duplicate GUID (4.1e), or any absolute path in the corpus (4.1f).
  - Commit set at 4.3 ≠ the asserted target set.
  - Adding a corpus generator script, a new test file, or any file under `backend/`,
    `frontend/`, `scripts/` or `.github/`.
- **Split Protocol** (45K crossed at a batch boundary):
  - **S1.** Commit the completed batch locally per its own step; run `local-backup.ps1`.
  - **S2.** No evidence §3/§4 is written — B4 has not run. Do not pre-write them.
  - **S3.** Note in `HANDOFF_TO_PLAN.md` which batches are complete and which is next,
    citing the batch commit SHA. The manifest in this brief is the resume checklist.
  - **S4.** Terminal assertion per 4.5.
- **An empty Act turn on a batch** is checked as a possible safeguard refusal before
  being debugged as a tool fault.
- **Never weaken a gate.** No step may skip, xfail, delete or loosen any test,
  assertion or lint rule. **Never loosen a B4.1 assertion to make the corpus pass** — a
  corpus that cannot satisfy them is a corpus that is wrong.

# Repo State at Plan Time

Run in THIS planning session, 2026-08-12:

- `git status --porcelain` → **empty** (clean tree)
- `git status -sb` → `## main...origin/main [ahead 6]`
- `git ls-remote origin refs/heads/main` → `6481bf6fa1dca4b313ac4d1a8ff5b6683ccced8b`
- `git log origin/main..HEAD --oneline` → six unpushed commits, `bc29a79` … `6a65ffb`

`ahead 6` is the push pause accumulating local commits, not drift. **Do not "catch up"
by pushing.**

- `docs/verification/GITHUB_PAUSED.md` → **present**. Pushes paused.
- `testdata/` → `README.md`, `st/` (5 fixtures), `malformed/` (2). **No `project/`.**
- `PROGRESS.md` P0-F row → `- [ ] P0-F | todo | L4 | dep:P0-A | spec:docs/plans/v1-slice/P0-F.md | proof:file:testdata/project/ | …`
- P0-A → `done`. P0-C → `wip` (Stop guard warn-only; flip to blocking still owed).

**Act-session precondition:** P0-C being `wip` does **not** block P0-F — the dep is
P0-A, which is `done`. The Stop hook is warn-only and cannot block this session.

**The P0-F row previously read `spec:-`.** The planning session that wrote this brief
set that field to `docs/plans/v1-slice/P0-F.md` in the same commit, so the pointer and
its target land together. B0 step 0.5 only confirms it.

# Exit criteria — what P0-F does and does not close

**Closes:** the missing TwinCAT corpus. `testdata/project/` holds a 32-POU synthesized
bottling-line project that parses clean, attributes to one project name, and carries a
layered call graph with counted nodes and edges.

**Does not close:** `POST /ingest` against it (**P1-F** — the ingest route is still a
stub that ignores its payload); the `done` tick, while pushes are paused (owed to the
first post-resume session); P0-C's flip to blocking; DEF-19 (**P0-G**); the `0016`
amendment that unblocks W5-F (**P1-A**).
