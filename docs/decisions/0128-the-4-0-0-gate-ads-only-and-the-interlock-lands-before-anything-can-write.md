# 0128 — The 4.0.0 gate: ADS only, and the interlock lands before anything can write

- **Status:** accepted
- **Date:** 2026-08-30
- **Block:** none — authoring session, the `0080`/`0081`/`0107` shape. Authors this
  record, adds **Phase 16** to `PROGRESS.md`, and retires `ROADMAP.md`'s *"Gate record
  owed"* on the 4.0.0 row. **Executes nothing, ticks nothing, closes nothing.** Under
  `0095` it cannot push; the session ends with a local commit.
- **Model:** Opus 5 — `0080` decision 5's default, and this session is planning, not
  safety-critical code. Decision 4 routes Phase 16's *blocks* differently, and the
  distinction is deliberate: a gate record is prose about work, not the work.
- **Decided by:** the operator, at this gate, on 2026-08-30. Four questions were put in
  plain language, each with costed options and a named recommendation. Answers:
  **ADS only**; **the interlock as its own row, landing first**; **Fable 5 across Phase
  16** (given conditionally — decision 4 records the condition and its resolution);
  **both open defects get rows**.
- **Helper agents:** none, and **the question was not put** — this session's own
  instructions forbid the Agent and Workflow tools unless the operator asks for them,
  which settles it before the streak does. **Ultracode was ON and does not override
  either**, exactly as `0107` recorded. Per `0101`/`0102`'s precedent restated at
  `0107`: **this is not a decline and the run does not advance.** It stands where
  `0097` left it, at **fifty-seven** — anchored there on `0107`'s own instruction to
  anchor on `0097` and on `0099`–`0102`'s four explicit *not put* entries rather than
  on the nearest header.
- **Supersedes / amends:** **`0081` decision 1's 4.0.0 row, in part** — OPC-UA moves to
  5.0.0 (decision 1). **Discharges** `ROADMAP.md` line 43's *"Gate record owed"* and
  fills the second row of `0081`'s *Not decided here* — *"Contents of 3.0.0–6.0.0
  beyond decision 1's table."* **Spends** `0080` decision 5's standing 4.0.0
  pre-endorsement, which that record held in reserve for exactly this gate (decision 4).
  **Extends** `0120` decision 5's owned-before-4.0.0 principle to `DEF-61` and `DEF-62`
  (decision 5). `0080` decision 5's *rule* is re-derived and left standing.
- **Related:** `0081` (the roadmap; decision 1's table is the entry this expands and
  narrows), `0080` (the operating model — gate at brief approval, autonomy tiers, model
  routing), `0107` (the 3.0.0 gate — the shape this session repeats, including its
  `Block: none` form), `0087` and `P14-A` (the envelope-record precedent this release
  repeats at `P16-A`), `0032` (the `/generate/{job_id}/result` shape decision 3 points
  at), `0095` (cloud pushes paused; why this session commits locally), `0122` decision 6
  (where `DEF-61` and `DEF-62` were registered), `0031` decision 5 (untrusted content —
  binds §9.3's telemetry and any MCP exposure, neither opened here), `0056` (installer
  publication — untouched, and this record must not be read as pre-answering it).

---

## Context — measured this session at `d290066`

Every number below was derived in this session, not carried from a handoff.

**The board is empty.** 142 rows `done`, 13 `cut`, **zero open**. Phase 15R closed at
`P15R-N` (`d290066`), which declared the full-era review finalized: 131 findings, 76
fixed, 2 registered as defects, 38 named as candidates, 15 accepted in writing.

**The SITL surface exists only as a declaration.**

| Thing | Measured state |
|---|---|
| `backend/app/routes/sitl.py` | **20 lines.** `/sitl/deploy` returns a hardcoded `{"status": "deployed", "target": "local-sim"}` with no argument inspection and no work behind it. `/sitl/run` creates a `sitl_run` job that no engine consumes |
| Router mounting | Both routes **are** mounted behind `protected_dependency` (`main.py:199`), so they are token-guarded today |
| `SitlTestCase` / `SitlResult` | Complete schemas on disk under `contracts/schemas/`, `$ref`-registered in the contract, and **producerless** — no code reads or writes either |
| ADS / OPC-UA client | **None.** `pyads` and `asyncua` appear nowhere under `backend/` or `installer/` |
| Production Safety Interlock | **Unbuilt.** No allowlist, no address parsing, no default-deny check anywhere |
| Contract size | 28 paths, 33 schemas |
| `test_envelope_freeze.py` | **Zero SITL pins.** Its one `sitl` token is an unrelated `producer` enum value at line 1123 |
| Tests exercising `/sitl/*` | **None** |

**The declared contract is internally inconsistent, and that matters to decision 3.**
Both SITL routes declare `422 "Request body failed validation"` while declaring **no
`requestBody` at all**. `/sitl/deploy`'s `200` has **no `content`** — so the hardcoded
body the implementation returns was never in the contract.

**Why the deferral is still safe today, and precisely when it stops being safe.**
`BLUEPRINT_V2_5.md` §9.3 states it: the interlock is unbuilt *because the write path it
guards is unbuilt* — the product cannot reach a controller at all, having no ADS or
OPC-UA client. *"That is a safe deferral only for exactly as long as that remains
true."* **This release ends that condition.** §9.3's next sentence is the obligation
this gate is built around: *"The block that adds the first controller write builds the
interlock in the same change, or the product ships a default-allow path to plant
equipment."*

**The operating environment** (`0081` decision 8, unchanged): a TwinCAT XAE bench
**exists**, with machine time to be kept minimal — 4.0.0 proves everything it can
against a simulated ADS target, and the bench gets **one** tightly-scripted drill.

**Push state.** `0095` holds cloud pushes paused on the Actions-minutes limit;
`docs/verification/GITHUB_PAUSED.md` carries `Mode: LOCAL-ONLY`. `origin/main` is at
`287dae2` and local `HEAD` is **197 commits ahead**; the `v2.0.0` and `v3.0.0` tags
exist only on this machine, their pushes standing obligations. Resuming is
**operator-only** (`0095` decision 7) and is not decided here.

---

## Decision 1 — 4.0.0 speaks **ADS only**; OPC-UA moves to 5.0.0

`0081` decision 1's 4.0.0 row reads *"SITL: staged deploy, ADS/OPC-UA, telemetry
replay"*. **This narrows it: ADS at 4.0.0, OPC-UA at 5.0.0.**

The reasoning the operator was given and accepted: the bench is TwinCAT, the corpus is
TwinCAT, and the whole translator and formalizer stack built at 3.0.0 is Structured
Text. OPC-UA would not merely add a client — it would **double the safety-critical
surface specifically**: a second address grammar on the interlock's allowlist, a second
connection pre-flight, a second simulated target to test against, and a second entry
shape in the settings panel. That is the most expensive kind of duplication this
repository has, and it buys reach toward hardware the operator does not have and will
not point this at before 5.0.0.

**The commitment is moved in daylight, not slid.** This is `0081` decision 2's own
precedent applied to `0081` itself: that record moved two acceptance criteria to named
releases rather than letting them lapse, and said so. OPC-UA is **owed by 5.0.0's gate
record**, which already owes one, and `ROADMAP.md`'s 5.0.0 row gains it in this
session's edit. It is not cancelled and it is not unowned.

**What "ADS only" does not license.** The interlock's allowlist entries carry a
**transport discriminator from the first commit**, and its address handling is written
so a second transport joins by adding a case, not by reshaping the store. Building the
allowlist as an ADS-shaped thing would make OPC-UA's arrival a change to a
safety-critical surface that already ships — the expensive shape, and avoidable for
free now. `P16-B`'s brief carries this as an exit criterion, not as advice.

---

## Decision 2 — the interlock is **its own row**, and it lands before any transport exists

§9.3 requires the interlock in *the same change* as the first controller write. **This
gate is stricter, and deliberately so**: the interlock is `P16-B`, the ADS client is
`P16-D`, and `P16-D` is dep-locked to `P16-B`. The consequence is the one worth having —
**no commit in this repository's history ever contains a controller-write path without
the guard in front of it**, not even transiently, and not even on a branch nobody
reviews. §9.3's wording is a floor; meeting it exactly would put the largest
safety-critical change in the release into a single reviewable unit, which is the
opposite of what a safety surface wants.

`P16-B` builds, in one change:

- the **allowlist store** — explicit registration of *simulation* targets only, entries
  carrying a transport discriminator (decision 1);
- **default-deny** — anything not allowlisted is read-only diagnostics at most, §9.3's
  own words;
- **no controller auto-discovery**, stated as an exit criterion because its absence is
  the requirement;
- **enforcement in the backend service layer**, per §10 — the write path checks the
  allowlist *regardless of which component requests the write*, so the UI is not the
  guard and cannot be routed around;
- **the enforcement call site, installed on the still-stubbed write path.**

**That last clause is not decoration and it is why the row's `write_set` reaches
`backend/app/routes/sitl.py`.** This repository has already recorded a module shipping
with no caller because the block that built it had the wiring point in its `forbidden`
list. A guard with no call site is a guard in appearance only — the same failure family
as `DEF-24`'s unwired hook and `0023`'s never-implemented check, both of which cost a
session believing a control existed. `P16-B` therefore ships the check **and** the line
that invokes it, against a write path that at that moment still does nothing.

**Both `P16-B` and `P16-D` are safety-critical.** Each takes its own decision record
however reversible the change looks — `CLAUDE.md`'s rule, `0020` decision 6's
re-expression of `0008` §2.2 rule 3, and blueprint §16's *"never changed in flight"*.
Neither is eligible for in-flight latitude under `V1_SLICE_MASTER_PLAN.md` §6.4.

---

## Decision 3 — the envelope opens **by addition only**, and the single removal was never in the contract

`0107` decision 3's rule for 3.0.0 is repeated here: the envelope opens, and it opens by
addition. What makes 4.0.0's case unusually clean is measured in Context and restated
here because a later reader will otherwise see a response body disappear and reach for
the word *breakage*.

**Added** (`P16-A` carries the actual schema diff):

- a `requestBody` on `POST /sitl/deploy` and on `POST /sitl/run` — **which the contract
  already promises**, since both declare `422 "Request body failed validation"` for a
  body that does not exist;
- declared response content for `/sitl/deploy`'s `200` (it has none today);
- **`GET /sitl/{job_id}/result`**, in `0032`'s `/generate/{job_id}/result` shape — the
  same shape `0081` decision 4 used when `/verify` gained its result route, so this is
  a third instance of a settled pattern and not a new one;
- the allowlist configuration surface, on the `/settings` machinery `P13-B` built.

**Removed:** only the undeclared hardcoded `{"status": "deployed", "target":
"local-sim"}`. `/sitl/deploy`'s `200` carries **no `content`** in the contract, so that
string was never part of the frozen envelope. **Replacing it is not a contract
removal**, and the freeze test will not see it. This is recorded as its own paragraph
precisely because the implementation change looks larger than the contract change.

**`API_VERSION` does not move.** It is the IPC contract version, halt-grade per `0077`
decision 6, and additive change does not touch it. It is **re-derived against the
contract** at the version cut, as `0106` decision 2 and `0120` decision 2 both did at
their boundaries — a derivation, not a citation.

**The freeze test moves in the same change as the schemas**, `0081` decision 4's rule.
It carries zero SITL pins today; `P16-A` adds them, so that every later Phase 16 row
lands against a pinned envelope rather than an unwatched one.

---

## Decision 4 — **Fable 5 across Phase 16**; `0080` decision 5's pre-endorsement is spent

`0080` decision 5 held a standing recommendation in reserve for exactly this moment:
*"the SITL/interlock release is safety-critical end to end, and the operator has
pre-endorsed Fable's use there (Q34). Its phase gate puts the question with that
endorsement attached."* This gate put it. It was required to.

**The answer was conditional and its condition is satisfied.** The operator answered:
*"If the interlock and first-write rows are part of phase 16, then let's do phase 16."*
They are — the interlock is `P16-B` and the first controller write is `P16-D`, both
inside Phase 16. **Resolution: Fable 5 for every Phase 16 block.** The conditional is
recorded verbatim above rather than silently resolved, so a later reader can check the
resolution against the condition instead of taking this record's word for it.

**This changes no routing rule.** `0080` decision 5 stands unamended: Opus 5 remains
the default for all lanes everywhere else, Fable 5 remains the escalation tier, and the
frontier floor for safety-critical surfaces is unchanged. Phase 16 is a **named
exception the rule itself anticipated** — the pre-endorsement existed so this gate
could spend it without amending anything.

**One consequence stated so no session invents an answer to it.** The two-fix
escalation trigger still applies inside Phase 16, but with Fable 5 already in use a
block that exhausts both fix attempts **has no tier left to recommend**. Its halt
statement therefore carries no *"recommend elevation"* sentence; it halts to the
operator plainly. Nothing above Fable is authorised by any record, and a session must
not treat the missing sentence as license to improvise one.

**Autonomy:** `0081` calls this release safety-critical end to end, so **no Phase 16 row
is granted `auto`.** `ping` is the maximum any brief may confer, and `P16-B`, `P16-D`
and `P16-L` (the bench drill) are **`attended`**. `P16-R2` is lane **L1**, which is
never `auto` under `0080` decision 3 independently of this clause.

---

## Decision 5 — `DEF-61` and `DEF-62` take rows in this phase

`0120` decision 5 refused to open 4.0.0 with the qualified-path defect unowned and made
`P14R-A` for it; `0121` decision 5 and `0122` decision 3 carried that through to
execution. **The principle is extended rather than reinvented: neither open defect
enters this release unowned.** Both were registered at `0122` decision 6 as deliberate
deferrals, and a deferral that survives into the release it can damage is no longer a
deferral.

- **`DEF-61`** — the context read boundary has no staleness check, so a file edited
  after ingest yields excerpts sliced by stale spans and presented as the node's own
  source. **It gains urgency from this release's own shape**: `P16-E` generates SITL
  test cases from code excerpts, so stale text would feed the component whose output
  drives writes into a simulator. It is therefore **a dependency of `P16-E`**, not a
  parallel cleanup — the single place where a general defect becomes specific to 4.0.0.
- **`DEF-62`** — `subgraph` never counts seed nodes against `max_nodes`, so the cap is
  bypassable by seeding, and a large seed set raises `too many SQL variables` where the
  model promises a capped result. It touches `backend/app/graph/store.py` and is
  therefore **lane L1, strictly serial, one writer**.

Rows `P16-R1` and `P16-R2`. Both depend only on `P15R-N` and may run early; neither
blocks the SITL spine except through `P16-E`'s dependency on `P16-R1`.

---

## Decision 6 — Phase 16, **fourteen rows**

The gate's questions were costed at thirteen. Writing the phase out produced fourteen,
and the extra row is named rather than absorbed: `0081` decision 8's Q17 wording
separates *"proves everything it can against a simulated ADS target"* from *"the bench
gets one tightly-scripted drill"*. Those are two drills against two targets. Folding
them would make the release unable to reach acceptance without first scheduling bench
time, which inverts Q17's purpose of **minimizing** bench time by planning it in
advance.

| Row | Lane | Dep | Scope |
|---|---|---|---|
| `P16-A` | PLAN | `P15R-N` | The 4.0.0 envelope record: request bodies for both SITL routes, `/sitl/deploy`'s declared response, `GET /sitl/{job_id}/result` in `0032`'s shape, the allowlist surface. Freeze test moves with it; `API_VERSION` does not |
| `P16-B` | L2 | `P16-A` | **The Production Safety Interlock.** Allowlist store, default-deny, backend service-layer enforcement, no auto-discovery, transport-discriminated entries, and the call site on the still-stubbed write path. **Safety-critical — own record, `attended`** |
| `P16-C` | L2 | `P16-A` | The simulated ADS target: an in-repo double speaking enough ADS for tests and CI, so every row but the bench drill runs without TwinCAT installed |
| `P16-D` | L2 | `P16-B`, `P16-C` | The ADS client and connection pre-flight — default `127.0.0.1.1.1:851`, **no silent `add_route_to_plc()`**. **The first controller write. Safety-critical — own record, `attended`** |
| `P16-E` | L3 | `P16-A`, `P16-R1` | `SitlTestCase` generation from approved requirements, reusing `P14-G`/`P14-H`'s draft-then-approve machinery. Gives the schema its first producer |
| `P16-F` | L2 | `P16-D` | Staged deploy with guided activation (blueprint D7, TwinCAT Automation Interface) |
| `P16-G` | L2 | `P16-D`, `P16-E` | The `/sitl/run` executor: the stimulus and expectation engine, producing `SitlResult` and its timeline. Gives the second schema its first producer |
| `P16-H` | L3 | `P16-A` | The Telemetry Replay Handler — Scope and Historian CSV ingest |
| `P16-I` | L2 | `P16-G` | The page: the SITL Protocol Selector panel (blueprint §5 panel 5, `[v1.0: deferred]`) and the results view |
| `P16-J` | L4 | `P16-F`, `P16-G`, `P16-H`, `P16-I` | The 4.0.0 acceptance drill on the **installed product**, against the simulated target — `P13-L`/`P14-J`'s shape |
| `P16-K` | L4 | `P16-J` | **The bench drill.** One tightly-scripted pass against real TwinCAT, planned in advance, evidence captured in a single pass (`0081` D8, Q17). `OBSERVED:`, `attended` |
| `P16-R1` | L2 | `P15R-N` | `DEF-61`: compare `content_hash` at the context read boundary; exclude or warn on mismatch |
| `P16-R2` | **L1** | `P15R-N` | `DEF-62`: count seeds against `max_nodes` or bound `seed_ids`, and chunk the three unchunked IN-lists. **Serial lane, one writer** |
| `P16-L` | L4 | `P16-K`, `P16-R1`, `P16-R2` | The 4.0.0 version cut: changelog, the three package declarations, an annotated `v4.0.0` tag, `API_VERSION` re-derived against the contract |

**Briefs are authored per block, immediately before execution — not here.** This is
`0107`'s measured precedent, not an inference: its twelve Phase 14 briefs were added
across 2026-08-27 and 2026-08-28 in twelve separate commits, while the gate record
itself landed alone at `29773e8`. `0081` decision 9 stated the reason — *"thirteen
briefs do not fit one honest session"*. `0080` decision 3's author-then-execute split is
unchanged, and `0085` decision 2's one-block-one-context rule binds with its precondition
intact: **do not reset context at a `spec:-` boundary**, because after a reset the brief
is the only surviving state.

---

## Consequences

- `ROADMAP.md`'s 4.0.0 row retires *"Gate record owed"* and cites this record. Its
  5.0.0 row **gains OPC-UA**, so decision 1's moved commitment has a visible home in the
  index and not only in this record's prose.
- `0081` decision 1's 4.0.0 entry is **narrowed in daylight**. A later session reading
  that table alone would find OPC-UA promised at 4.0.0; the table now points here.
- The four `[v1.0: deferred]` markers §9.3, §9.1's job model, §5 panel 5 and §10 carry
  for SITL become **this release's to discharge**. `BLUEPRINT_V2_5.md` is **read-only**;
  the markers are trued at the version cut, as `0120` did for 3.0.0's eight corrections.
- `SitlTestCase` and `SitlResult` stop being producerless. That is two of the
  declared-but-producerless surfaces `0077` decision 2 catalogued as a failure shape,
  retired by being **built** rather than by being deleted.
- Under `0095` this session **cannot push**. Phase 16 will accumulate its commits on top
  of the existing 197, and `scripts/local-backup.ps1` remains the offsite copy. The
  `v2.0.0` and `v3.0.0` tag pushes remain standing obligations, undisturbed.
- The bench drill is a **single planned pass**. A second pass is not authorised by this
  record; needing one is a finding that takes its own row.

## Not decided here

- **Which ADS library** — `pyads`, or a narrower hand-rolled client. It is a **new
  runtime dependency in the shipped product** and therefore not an in-flight call;
  `P16-D`'s brief names the candidates and `P16-D`'s own decision record answers it,
  with the installer's packaging consequence measured before adoption, not after.
- **Whether pushes resume.** `0095` decision 7 is operator-only and this record grants
  no session any authority over it.
- **Installer publication.** `P5-B` stays `cut`; `0056` stands verbatim, and nothing
  here may be read as pre-answering it — including for a `v4.0.0` tag.
- **5.0.0 and 6.0.0 contents** beyond `0081` decision 1's table, except that OPC-UA now
  joins 5.0.0's owed scope by decision 1.
- **MCP exposure**, which §10 forbids from ever carrying SITL writes. Nothing in Phase
  16 opens it, and the block that ever does halts for its own record (`0031` decision 5).
- **Retention of SITL timelines and telemetry**, which joins the other unanswered
  retention questions in their home lists rather than being invented here.
- **The 38 candidates and 15 record-only findings** from Phase 15. They stay exactly
  where `0122` decision 6 and `PROGRESS.md`'s candidates section hold them; this gate
  promoted **two defects and no candidates**.
