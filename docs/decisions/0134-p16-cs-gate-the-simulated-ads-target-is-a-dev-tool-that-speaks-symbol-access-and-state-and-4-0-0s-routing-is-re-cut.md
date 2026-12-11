# 0134 — `P16-C`'s gate: the simulated ADS target is a dev tool that speaks symbol access and state, and 4.0.0's routing is re-cut

- **Status:** accepted
- **Date:** 2026-09-02
- **Block:** `P16-C`, lane `L2` — **authoring only.** This session authors this record
  and `docs/plans/v2/P16-C.md`, fills the row's `spec:` field, amends two board lines
  (decision 5), and edits nothing executable. **It builds no double, ticks nothing and
  closes nothing.** Execution runs in a fresh session under `0080` decision 3 — on
  **Opus 5**, by decision 5 below. `P16-C` is not on `run-block` §5's safety-critical
  list, so this is the block's **one** record: the executing session owes a second only
  if it deviates or finds a durable fact (brief, Method step 12).
- **Model:** Fable 5.1 (`claude-fable-5-1`) — checked **first** on entry. `0128`
  decision 4 routed every Phase 16 block to Fable 5 and this authoring half honoured it;
  decision 5 below records the operator's re-cut of that routing for everything after
  this gate, so the *executing* half of this row is the first Phase 16 work routed to
  Opus 5 on purpose rather than by default.
- **Decided by:** the operator, at this gate, on 2026-09-02. Four questions were put in
  plain language, each with costed options and a named recommendation, and **all four
  came back on the recommendation at the first put** — no re-put was needed, which is
  the ordinary outcome now (`0132` records the last time it was not). Answers: **a dev
  tool at `backend/tools/ads_simulator/`**; **symbol access and state, the rest refused
  with the real error**; **a scan cycle with pluggable logic on a simulated clock**;
  and, for the session shape, **author here, execute in a fresh Opus session**. A fifth
  determination was not a question: the operator's opening line re-cut the model routing
  for the rest of 4.0.0, and decision 5 records it verbatim.
- **Helper agents:** **one, read-only, authorised by the operator's opening line** —
  *"Use Fable and fable helpers read only for the spec"* — which is the explicit
  permitting form `0133` records as settling the question (`0132`'s amendment: a setting
  never does; an operator's line does). It was a single `general-purpose` agent with
  **`model: "fable"` passed explicitly**, because `0133` found that an agent type brings
  its own model and the operator's words do not reach a helper unless passed. **The model
  it actually ran on could not be read back:** the Agent tool's task-output file for it is
  **0 bytes**, so unlike `0133`'s Workflow run there is no per-agent `model` field to
  quote, and this record says *requested as Fable*, not *ran on Fable*. Its task: read the
  pyads 3.6.0 source (downloaded into the session scratchpad, never installed) and
  Beckhoff InfoSys pages, and write a cited fact sheet of the AMS/ADS wire protocol —
  894 lines, pure ASCII, every fact carrying a file:line or URL citation, nine items it
  could not confirm listed as such rather than guessed. **It wrote nothing in the
  repository**: `git status --porcelain` was empty when it started (at `4209ee6`, clean),
  and every path that changed afterwards was written by this session by hand and is named
  in this record's commits. Its output was cross-checked by this session against two
  InfoSys pages fetched directly (the ADS return-code table and `PlcTaskSystemInfo`),
  which agreed with it. No ultracode system-reminder was present this session; the
  Workflow tool was not used.
- **Supersedes / amends:**
  - **Narrows `0128` decision 4** (*"Fable 5 for every Phase 16 block"*) for every row
    from this gate onward, on the operator's ruling — decision 5. `0080` decision 5 is
    **not** amended: its Opus-5 default and its frontier floor are what make the ruling
    legal. The Phase 16 header in `PROGRESS.md` and the `P16-D` row's *"Fable 5"* clause
    are amended to cite this record in the same commit.
  - **Fills `P16-C`'s `spec:`** and restates the row with its four determinations.
  - **Leaves `0133` standing obligation 3** (`P16-D` retires `ERR_SITL_NO_TRANSPORT`)
    and `0132` standing obligation 3 (a transport takes an `AllowlistedTarget`, never an
    address) exactly as written; this block touches neither surface.
- **Related:** `0128` (the phase gate: decisions 1, 2, 4 and 6's row table), `0130`
  decision 3 and `0131` (both write routes refuse; the double gives them something to
  eventually write to), `0132` decisions 2 and 4 and `0133` (the entry shape the double's
  identity mirrors; the no-discovery pin whose pattern the brief reuses), `0081`
  decision 8 (Q17: prove everything against a simulated target, one bench drill), `0080`
  decisions 2, 3 and 5, `0085` decisions 2 and 3, `0020` decision 6, `run-block` §1, §4,
  §5 and §8, `CLAUDE.md`'s scope rule, blueprint §5 panel 5, §9.3 and §10.

---

## Context — measured this session at `3bf3296`, not carried from `0128`

**Push state first.** The session opened `ahead 1` with a clean tree at `4209ee6` —
`P16-B`'s RC-4 verdict commit. The operator's opening line asked for that push, and it
was done by hand under all four record rules on the `438c620` precedent: preflight green
on the clean tree (all ten gates, 1892 pytest, 86 xUnit, 26 close-tooling), a ledger entry
opened at `9673eda` **before** the push, one push, one blocking `gh run watch 33614124759
--exit-status` (`WATCH_EXITCODE=0`; success, 5 of 5 jobs), and the verdict committed
**local and unpushed** at `3bf3296`. The tree is therefore `ahead 1` again, one commit
later, exactly as the ledger's own *"Why this push"* line predicted; this record's commits
sit on top of it and ride out on `P16-C`'s close.

**What exists.** `backend/app/sitl/` holds the interlock and nothing else; both write
routes validate a typed body, call `require_simulation_target`, and refuse a registered
target with `ERR_SITL_NO_TRANSPORT` (three occurrences of `_no_transport(` in
`routes/sitl.py`). **No TCP server exists anywhere under `backend/`** — `start_server`,
`socketserver` and `open_connection` each appear zero times; the four `import socket`
sites are `bootstrap.py`'s loopback bind, two tests and `tools/measure_project.py`.
`backend/tools/` holds exactly one file and no `__init__.py`; nothing under `backend/app`
or `installer/` imports `backend.tools` by code (one docstring mention,
`graph/project_walk.py:265`). `installer/build_backend.py` names `backend/app/main.py`
as the PyInstaller entrypoint and lists ten uvicorn hidden imports — the bundle is
import-driven, so a package nothing imports is not collected. No ADS library is pinned
in any of the three dependency declarations. CI runs `pytest backend/tests` on
`ubuntu-latest` **and** `windows-latest`, Python 3.11, neither with TwinCAT. No
test-timeout plugin is pinned. The board passes at 171 rows.

**What the protocol is**, from the helper's fact sheet and this session's own two
fetches, stated here because the brief's byte layouts rest on it: AMS/TCP is a 6-byte
header (`u16` reserved, `u32` length) followed by a 32-byte AMS header (target Net ID and
port, source Net ID and port, command id, state flags, data length, error code, invoke
id) and the ADS payload, all little-endian; a response swaps addresses, echoes command
and invoke id, and sets state flags `0x0005`; every ADS response payload begins with a
`u32 Result`. Nine command ids (1–9); the symbol groups `0xF003` (handle by name),
`0xF005` (value by handle), `0xF006` (release), `0xF009` (info by name); `0xF004` is
*Reserved* on Beckhoff's own index-group page. The router port is TCP `48898`; TC3's first
PLC runtime is ADS port `851`. Router errors (`0x6` target port not found, `0x7` target
machine not found, `0x8` unknown command id) travel in the AMS header; device errors
(`0x701` service not supported, `0x702` invalid index group, `0x704` not permitted,
`0x705` size not correct, `0x710` symbol not found) travel in `Result`. TwinCAT's
`PlcTaskSystemInfo` structure — `CycleCount` (UDINT, +1 per cycle) and `CycleTime` (UDINT,
100 ns units) — is reachable as `TwinCAT_SystemInfoVarList._TaskInfo[n]`, fetched from
InfoSys by this session.

**Two facts that shape `P16-D` and are recorded here because this is the session that
measured them.** First, **pyads on Windows executes `ctypes.WinDLL("TcAdsDll.dll")` at
import time** (`pyads_ex.py`, 3.6.0), a library only a TwinCAT installation provides, and
raises `RuntimeError` for every route-management call on Win32; on Linux and macOS it
compiles Beckhoff's `adslib` at install time and routes in-process. Even `pyads.testserver`
imports the native module. So a pyads-based client **cannot be imported on
`windows-latest`**, nor on a customer machine without TwinCAT — which is half of `0128`'s
*"which ADS library"* question, measured before `P16-D` opens it. Second, pyads's own test
server — the nearest prior art, MIT — treats one `recv` as one frame, validates no target
address, raises `KeyError` on a missing symbol instead of answering `0x710`, and packs
symbol strings with a space rather than NUL; the brief names each of those as a thing
**not** to copy.

---

## Decision 1 — a dev tool at `backend/tools/ads_simulator/`, never bundled, outside `backend/app/`

**Put as:** *"Where should the simulated ADS target live? It is a fake PLC for tests, CI
and the `P16-J` drill, not a product feature (the blueprint's 'localhost' target is a real
local TwinCAT runtime)."* Options: `backend/tools/ads_simulator` (recommended) —
importable by tests, runnable standalone, covered by the existing ruff/mypy/pytest gates,
never bundled; or `backend/app/sitl/simulator.py` — one SITL package, but a fake
controller in the shipped code tree, and a reader cannot tell from the layout that
PyInstaller would leave it out. **Answer: the recommendation.**

**Why.** The row says *for tests and CI*; `P16-J` drills the installed product **against**
the simulated target, which the drill session runs from its checkout — so nothing needs
the double inside the product, and blueprint §5 panel 5's *"localhost"* target is a real
TwinCAT runtime on the engineer's machine, not a fake one. `backend/tools/` already holds
`measure_project.py` on exactly this footing: read by tests, run by hand, never shipped.
The package is importable as `backend.tools.ads_simulator` under the existing
`namespace_packages` and pytest `pythonpath` settings with no configuration change, and
the two whole-tree gates lint and type-check it for free.

**What keeps it out of the bundle is an absence, so the absence is pinned.** The brief's
E7 runs `^(from|import) backend\.tools` over `backend/app` and `installer/` and requires
exit 1, in the executing session and in every later preflight — because the day a
product module imports the double is the day it ships.

## Decision 2 — symbol access and device state; everything else refused with the real ADS error

**Put as:** *"How much of the ADS protocol should the double speak? 'Enough for tests and
CI' needs a line drawn."* Options: symbol access plus state, the rest refused with the
real *service not supported* error (recommended) — covers `P16-D`'s pre-flight and
`P16-G`'s stimulus/expectation reads and writes with polling; or also device
notifications — closer to TwinCAT, roughly doubles the double, and nothing planned needs
push delivery. **Answer: the recommendation.**

**The line, exactly.** Answered: `ReadDeviceInfo` (1), `Read` (2), `Write` (3),
`ReadState` (4), `WriteControl` (5), `ReadWrite` (9), over `0xF003` handle by name,
`0xF005` value by handle, `0xF006` release, `0xF009` symbol info by name. Refused:
`AddDeviceNotification`, `DeleteDeviceNotification` and a client-sent `DeviceNotification`
with `Result 0x701`; every sum-up group and every other index group — the reserved
`0xF004` included — with `0x702`; an unknown command id with AMS-header error `0x8`.

**Why `0xF004` is refused although the gate's wording said "value by name".** Beckhoff's
index-group page lists `0xF004` as *Reserved*; pyads and TwinCAT's own clients read a value
by name as info (`0xF009`) then handle (`0xF003`) then value (`0xF005`). The double serves
that recipe, which is what a real runtime serves, rather than a shortcut a real runtime
documents as reserved. `0xF009` is in scope for the same reason it is in every client: it
is how a caller learns a symbol's type and size before encoding a value, and `P16-G` has
to encode values.

**Why refusals are real error codes and not stubs.** A client that sends a notification
request to this double gets exactly what a TwinCAT runtime that refuses the service would
send, so the refusal is testable and a later block adding notifications changes an error
into an answer rather than replacing a stub — `0130` decision 3's shape, applied to a
fixture.

## Decision 3 — a `RUN`-gated scan cycle, pluggable logic, a simulated clock

**Put as:** *"Should the double run a PLC-like scan cycle with pluggable logic, or just
store values?"* Options: scan cycle plus a test-supplied Python callback plus a
deterministic clock (recommended) — *"wait N cycles / within N ms"* testable without real
sleeps, `P16-G` provable against changing values; or a passive symbol table — smallest,
but `P16-G` could not test an expectation that a value changes after a stimulus and would
add the hook itself. **Answer: the recommendation.**

**The shape.** `advance(n)` runs `n` cycles; each increments the cycle counter, updates
the two system symbols, and calls `logic(scan)` with a `Scan` carrying `cycle`, `time_ms
= cycle × cycle_time_ms`, and read/write access to the table — **only while the ADS
state is `RUN`**. `WriteControl` to `STOP` freezes the counter and silences the logic;
`WriteControl` back to `RUN` resumes them. Free-run mode calls `advance(1)` once per
`cycle_time_ms` of wall time, for the standalone drill; it is the only place wall time
enters. Time is derived, never read: nothing on the request path calls a clock.

**Why the clock is a cycle count, and why the two system symbols carry TwinCAT's names.**
The frozen `SitlStimulusStep` waits in *cycles* or *ms* and `SitlExpectation` has a
deadline in *ms* (brief F13); a derived clock makes both exact in a test. The counter is
exposed as `TwinCAT_SystemInfoVarList._TaskInfo[1].CycleCount` and the cycle time as
`..._TaskInfo[1].CycleTime` in 100 ns units — the documented `PlcTaskSystemInfo` fields —
so that `P16-G`'s executor, which will timestamp observations by reading the counter, reads
the same symbol names on the bench as against the double. Whether a real runtime answers
those exact paths is `P16-K`'s single drill to confirm; a mismatch there is a finding, not
a defect in this block. Both symbols refuse a write with `0x704`.

## Decision 4 — loopback only; identified by `(ams_net_id, ads_port)`; AMS routing modelled

Not a gate question; fixed here so the executing session decides nothing about the
double's reach. **The double binds `127.0.0.1` and nothing else** — `serve()` takes a TCP
port and no host, the CLI has no host option, and the brief's E6 pins the absence of any
other bind literal. A fake controller reachable from the network is the one thing this
fixture must never become, and a knob that could make it so is a knob someone will turn.

**Its identity is the allowlist entry's identity.** An `AdsTarget` carries an AMS Net ID
and an ADS port (`0132` decision 2) and nothing else about the address; the double is
started with the same two values and answers only frames addressed to them — a wrong Net
ID draws AMS-header error `0x7`, a wrong port `0x6`, the router's own answers. So the
`P16-J` drill registers exactly the identity the double was started with, and `P16-D`'s
pre-flight has a genuine wrong-target failure to test rather than a mocked one. pyads's
test server validates nothing here; the double does, on purpose.

**Framing is defensive.** Read 6 bytes, then exactly `length` more; a frame shorter than
the 32-byte AMS header, or a length above 1 MiB, closes that connection and nothing else —
the server keeps answering the next client. The tests prove both (brief E4).

**The TCP endpoint is not decided here.** In tests the double binds port 0; standalone it
binds `48898`. How `P16-D`'s client maps an entry's Net ID to a host and TCP port, and how
it can be pointed at a test port without that becoming a way to redirect a registered
target, is a safety-critical design point for `P16-D`'s record — named in decision 6 and
in the brief, decided nowhere.

## Decision 5 — 4.0.0's routing is re-cut: Fable authors, Opus 5 executes, Fable reviews

**The operator's opening line, verbatim, because it is the decision:**

> *"Use Fable and fable helpers read only for the spec and implementation will be with
> Opus. Review once 4.0.0 is completed will be done with Fable as well. Please note
> carrying forward throughout 4.0.0."*

**The frozen clause it narrows**, quoted before it is amended (`0128` decision 4):
*"Resolution: Fable 5 for every Phase 16 block."* And the rule that makes the narrowing
legal without touching it (`0080` decision 5): *"Opus 5 is the default for all lanes, all
tiers of work"*; *"safety-critical code takes a frontier model — never a cheaper tier"*,
where the operator's Q34 answer *"generalizes the rule from 'Fable specifically' to the
frontier floor."*

**Resolution, binding from this gate for every remaining Phase 16 row (`P16-C` onward):**

1. **Brief authoring runs on Fable 5**, and the authoring session may use **read-only**
   Fable helpers for that half without putting the question again — the operator's line
   is the standing answer `0132`'s amendment asks for, and it authorises exactly that:
   read-only, requested as Fable, disclosed in the record with the model they were
   requested on and, where the tooling exposes it, the model they ran on. A helper that
   would **write** is not authorised by this ruling and never was.
2. **Execution runs in a fresh session on Opus 5.** The fresh-session boundary `0080`
   decision 3 freezes is satisfied by the model split rather than in tension with it.
   Each remaining brief's `model:` line reads `opus-5` with a comment naming this
   decision. A Fable session that finds itself executing a brief is not in breach — the
   ruling narrows where Fable is *required* — and records the fact.
3. **The 4.0.0-completion review** — Phase 15's shape for 3.0.0 — runs on Fable.
4. **`0080` decision 5's escalation sentence returns.** Under `0128` decision 4 a Phase
   16 halt carried no *"recommend elevation"* line because nothing sat above Fable. With
   execution on Opus 5 the ordinary rule applies again: a halt after two exhausted fix
   attempts carries *"recommend elevation to Fable 5"*, and the Fable review of 4.0.0 is
   where such a recommendation naturally lands.

**The safety-critical rows are flagged, not exempted.** `P16-D` (the first controller
write) and `P16-K` (the bench drill) carry *"Fable 5"* in their row text under `0128`
decision 4. The ruling's words are *"throughout 4.0.0"* with no carve-out, and `0080`
decision 5's floor is *frontier*, which Opus 5 meets — so the `P16-D` row is amended to
read Opus 5 per this decision. **The operator may override per row**; this record says so
in the row so the next session sees the choice rather than an assumption.

**Board edits in this commit:** the Phase 16 header gains one clause citing this decision
after *"Fable 5 on every row"*; the `P16-D` row's *"Fable 5"* becomes *"Opus 5 per `0134`
D5"* with the override note; the `P16-C` row is restated. Nothing else on the board moves.

## Decision 6 — what this record hands `P16-D` and `P16-K`, as facts

- **To `P16-D`'s record:** the pyads Windows import fact (Context), measured and cited;
  the endpoint-mapping question (decision 4) with its safety flag; the four real failures
  the double offers a pre-flight (`0x7`, `0x6`, a `STOP` read through `ReadState`, a
  refused write); and `0133`'s strict-port question, untouched. A hand-rolled AMS/TCP
  client is what this double is built for, and that is evidence for `P16-D`'s record, not
  a decision it may skip.
- **To `P16-K`:** the two system-symbol paths whose bench fidelity is the drill's to
  confirm.
- **To `P16-G`:** the cycle counter as the executor's clock source over ADS, so
  `SitlObservation.timestamp_ms` can be derived the same way against the double and
  the bench.

None of these is forward-appended to a brief, because none of those briefs exists
(`0085` decision 3); this record is where they live until each is authored, and each
authoring session reads this section.

---

## Consequences

- `P16-C` is no longer `spec:-`. Its brief carries the four determinations, the wire
  layouts as bytes to pin, the pins to drill, and the halts; the executing session
  decides nothing in flight and owes no second record unless it deviates.
- The board's Phase 16 header no longer reads as *Fable on every row* without
  qualification, and the `P16-D` row no longer names a tier the operator has re-cut.
- `0128`'s *"which ADS library"* question is **half answered by measurement** before
  `P16-D` opens it: the pyads Windows dependency is a fact on record. The other half —
  the installer cost of whatever is chosen — is still `P16-D`'s to measure.
- The verdict commit for the `9673eda` push is local and unpushed (`3bf3296`); this
  record's two commits sit on it, and all of it rides out on `P16-C`'s close. Re-derive
  the count with `git status -sb`.

## Not decided here

- **Which ADS library `P16-D` ships**, and how its client maps an entry to a TCP endpoint.
  `P16-D`'s record, with the installer cost measured first (`0128`).
- **Notifications, sum-up commands, symbol and data-type upload streams.** Each an
  addition under a later record; each refused with the real error until then.
- **The OPC-UA double.** 5.0.0 (`0128` decision 1).
- **What `P16-F` deploys against.** Staged deploy uses the TwinCAT Automation Interface,
  which is not ADS; this double cannot stand in for it, and `P16-F`'s brief must say what
  does. Named here so it is not discovered at `P16-F`'s gate.
- **Whether the operator overrides decision 5 for `P16-D` or `P16-K`.** Flagged in the
  rows; theirs to answer at each gate.
- **`0085` decision 2's context-reset precondition after `P16-C`:** no `P16-D` brief
  exists, so the boundary after the executing session is a fresh process, not a reset.

## Standing obligations this record opens or leaves standing

1. **The executing session runs on Opus 5** (decision 5), checks and records its model
   first, re-runs every fact, drills every new pin, and closes through
   `close-block.ps1` — the push that carries `3bf3296` out.
2. **`P16-D`'s brief, when authored, cites decision 6 and Context** for the pyads fact
   and the endpoint question, and still carries the `AllowlistedTarget` signature fact
   `0132` standing obligation 3 requires.
3. **Every remaining Phase 16 brief carries `model: opus-5` with a comment naming
   decision 5**, and every remaining gate message states the ruling instead of re-putting
   the model or helper questions.
4. **`0133` standing obligations 3 and 4 stand as written.**
5. **No ahead-count is stated here.** Re-derive it with `git status -sb`; this record is
   written before its own two commits and any number would be stale by the first.
