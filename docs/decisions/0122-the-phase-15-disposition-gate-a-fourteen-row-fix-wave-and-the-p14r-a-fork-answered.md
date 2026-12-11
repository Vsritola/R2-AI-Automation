# 0122 — the Phase 15 disposition gate: 131 findings dispositioned, a fourteen-row fix wave, and the P14R-A fork answered

- **Date:** 2026-08-29
- **Status:** accepted
- **Block:** `P15-M`, the disposition gate `0121` decision 5 created, at `33b11ce`
  (HEAD at authoring; every finding cites `56147ff`, and `backend/`, `contracts/`
  and the guard scripts are byte-identical between the two — re-verified by the
  twelve blocks and spot-re-verified this session).
- **Model:** Fable 5 (`0121` decision 3).
- **Helper agents / workflows:** forbidden phase-wide by `0121` decision 3; none
  used. The main context did its own reading and verification.
- **Operator:** present and answering. Twelve gated questions were put in three
  batches; every answer below is the operator's, transcribed the session it was
  given.
- **Amends / corrects:** nothing frozen. Executes `0121` decision 5. Closes
  `DEF-20` (decision 5). Narrows `0085`'s ping preconditions prospectively
  (decision 8). Resolves the fork `0119` decision 1 declined to decide
  (decision 3).
- **Related:** `0121` (the phase this discharges), `0119` D1/D3/D4/D7, `0116`
  D3/D4/D6/D7/D8, `0120` D5, `0110` D1/D3/D6, `0108` D2, `0107` D2, `0100` D2,
  `0097` D1, `0087` D5, `0085` D2/D3/D6, `0080` D2/D3/D5/D6, `0070` D2, `0031`
  D5, `0020` D6, `0016` Q4, `0095`.

## Context

Twelve read-only review blocks (`P15-A`..`P15-L`) banked **131 findings** in
`docs/verification/review-p15/FINDINGS.md` — every block DONE, no PARTIAL, no
silent truncation. `P15-M` merged duplicates, re-derived **every S1, S2 and
safety-critical entry by targeted read against the working tree this session —
all held; none was downgraded or struck** (the one precision note: P15E-03's
negative-label sub-claim resolves at the grammar level, `_CASE_LABEL_RE`
smv.py:970-973, exactly as its probe showed; the finding stands unchanged).
The six known-items intake entries were folded in, plus two intake additions
the review surfaced: `0116` decision 4 (absent from `0121`'s list — P15B-12 /
P15L-08) and `0119` decision 7's MSYS promotion candidate (on no list at all).

**The disposition table — one row per finding, zero blank — is in
`FINDINGS.md`'s "Dispositions" section**, written by this block. This record
carries the summary, the gate answers, and the substance of every record-only
disposition. The arithmetic: **76 fix-now · 2 DEF-nn · 38 candidate (written as
17 grouped board bullets, one of which is a rider beyond the 38) · 15
record-only = 131.**

## Decision 1 — the fix wave exists: Phase 15R, fourteen rows, plus the P14R-A brief

**Operator's answer: the full wave** (over critical-only and register-only).
Fourteen rows `P15R-A`..`P15R-N` plus the `P14R-A` brief, each brief authored
by `P15-M` at this gate, each bounded by the 200k session budget, each naming
the test that pins its fix with the mutate-the-pin discipline in its exit
criteria, L1 fixes strictly serial, safety-critical fixes taking a decision
record at execution per `0020` decision 6. Fix blocks execute in fresh contexts
(`0085` D2). The carve:

| Row | Fixes | Flags |
|---|---|---|
| P15R-A | P15A-01, P15A-02, P15A-08, P15B-04 — ingest degradation honesty | **lane L1, strictly serial** |
| P15R-B | P15C-01, P15C-05, P15C-07, `0116` D7 — job lifecycle and cancellation | |
| P15R-C | P15C-02, P15C-06 — serialization-gate line endings | **safety-critical → record** |
| P15R-D | P15D-01/02/03/11 (`0119` D3), P15D-04, P15D-05 — transport, prompt delivery, context honesty | **safety-critical (D-04) → record** |
| P15R-E | P15E-01/02/03/04, P15E-07 pins, P15J-03 — translator control flow | |
| P15R-F | P15E-05/06 — translator timers | **record** (decision 9) |
| P15R-G | P15F-02/03/11/15, P15L-01 — engine and verify observability | |
| P15R-H | P15F-01/04, P15B-05/06/07/11, `0116` D3/D8 — contracts truing + warnings channel | **record** (decision 4) |
| P15R-I | P15G-01/02/03/06, `0116` D4, F-01's render half — UI | dep: P15R-H |
| P15R-J | P15H-02/03/04/05/12/13 — eval harness honesty | |
| P15R-K | DEF-60 (P15F-14/P15J-09), P15J-01/02/04/07 — tests hygiene | |
| P15R-L | P15I-01/02/03/06/11, P15K-02+P15L-09, P15L-03/04/05/06/10, P15D-07/08/09/10, `0119` D7 — guards and docs truing | |
| P15R-M | the `0110` corpus sweep (decision 10) | dep: P15R-E, P15R-F, P14R-A |
| P15R-N | terminal close-out and the finalization declaration | dep: all other 15R rows |

The **finalization declaration** is `P15R-N`'s to derive, never to assert: every
disposition executed as answered, every 15R row done, preflight green on the
final tree — the version then stands reviewed and fixed, apart from the
operator's standing exclusions (deployment, non-local backup, deployment docs)
and what this record accepts as record-only or candidate.

## Decision 2 — declined options, recorded with their costs

Critical-only (8 rows) was declined: it left ~30 cheap honesty fixes — the
Generate button destroying the on-screen answer on a refused click, `--redact`
silently doing nothing — with no owner. Register-only was declined: the six
demonstrated false-"proved" translator defects would stay live in the product's
headline feature.

## Decision 3 — the P14R-A fork: widen the model for qualified paths

**Operator's answer: widen the model** — NOT the recommendation put (the
recommendation was resolver-taught local spellings with cross-POU honestly
unverifiable), and recorded as such per this repository's convention.

The brief `P15-M` authored takes the widening direction: `models_for_claims`
derives the model **from the property's own qualified path** — deterministic,
which also closes P15F-06's quote-driven model selection — building the model
of the POU the path's head names, with the instance path resolving inside it
(the translator already inlines in-subset FBs; `PRG_Labeller.fbEdgeLatch.bIn`
resolves when the model root is `PRG_Labeller` rather than whichever POU the
agent quoted). The resolver additionally accepts POU-local spellings against
the model's own root (P15F-05's taught-spelling miss), and the formalizer seam
batch rides along: P15F-07 (forged-tag capture), P15F-08 (fixture order),
P15F-09 (warnings carry-forward), P15F-10 (number token). P15E-08 / `0116` D6's
call-argument DEFINE is covered by the qualified-spelling resolution. Semantic
choices found at execution take the brief's conditional record.

## Decision 4 — the contracts opening is authorized, warnings channel included

**Operator's answer: full truing + warnings channel.** One block (`P15R-H`),
one decision record at execution, one authorized opening of the frozen
envelope:

1. `VerificationReport.schema.json:69`'s false "as the engine received it"
   description (`0116` D8 / P15F-04);
2. `VerifyRequest.schema.json`'s stale "not yet consumed by an engine"
   description (P15B-05);
3. `/` hidden from the served schema (`include_in_schema=False`, P15B-06) plus
   a served-vs-frozen path-set pin;
4. the eleventh generated-pair comparison and `ALL_SCHEMA_FILES` entry for
   `RequirementsFormalizeRequest` (P15B-07);
5. `response_model_exclude_none` on the repair-trace route and the two
   nullables tightened back (`0116` D3);
6. **the verification agent's `warnings` channel wired into the report** — an
   optional, additive field on `VerificationReport`, so the injection reports
   `0031` D5's declaration asks every agent to record stop being discarded
   before the engineer can see them (P15F-01, safety-critical). The render half
   is `P15R-I`'s, which is why that row depends on this one.

## Decision 5 — DEF-20 is closed

**Operator's answer: close with rationale.** The structural remediation
shipped at `P0-B`: `scripts/close-block.ps1` owns the push and performs
open-entry → push → watch → record as one operation, so the unobserved-push
mistake DEF-20 names cannot be performed through the close path. Every push
from `P0-P` (where the clock last restarted) to the `0095` pause was watched
and its verdict recorded. Under LOCAL-ONLY there are no pushes, so the original
closing condition — a full wave close with zero unobserved pushes — cannot run,
and an entry that stays open pending an unrunnable condition misdescribes the
state. Closed in the register with this record cited. **Re-opens if an
unobserved push ever recurs.** The declined option (keep open with a
post-resume condition) is preserved in spirit: RC-2/RC-3 bind every future push
regardless of this closure.

## Decision 6 — two new register entries; the rest of the deferrals are candidates

**Operator's answer: register DEF-61 and DEF-62; 38 findings become 17 grouped
candidate bullets** (the declined third registration, P15H-01's replay
divergence, stays a candidate — measured latent: zero duplicate keys across all
121 committed transcript entries).

- **DEF-61** (P15D-06): the context read boundary has no staleness check — a
  file edited after ingest yields excerpts sliced by stale spans, shown and
  sent as "the node's own source", while the store already holds the
  `content_hash` that would detect it. Bounded by the apply gate's stale-map
  refusals; the cost is spend against text that is not the code.
- **DEF-62** (P15A-03): `subgraph` never counts seeds against `max_nodes`, so
  the cap is bypassable by seeding, and `_expand_frontier` /
  `_fetch_nodes_by_id` / `_fetch_edges_among` build unchunked IN-lists over the
  caller-sized set — tens of thousands of seeds raise `too many SQL variables`
  as a 500 where the model promises a capped result.

Grouped candidate bullets (each cites its finding ids; `FINDINGS.md` holds the
detail): graph schema-version check dormant (P15A-04); incremental indexing
dormant (P15A-07); parser robustness batch (P15A-05/09/10/11); the `409`
declaration question (P15B-01); SITL honest refusal (P15B-02); route-reader
consistency batch (P15B-08/09/10); apply-confirmation content hash (P15C-04);
repair-loop stagnation signal (P15D-12); translator robustness batch
(P15E-10/11/12/13/14/15); existential-property zero-state wire note (P15F-12);
PATH-arm gating on frozen installs (P15F-13); eval integrity batch
(P15H-01/06/07/08/09); guard-script hardening batch (P15I-04/05/07/08/10);
tests hardening batch (P15J-05/06/08); UI polish batch (P15G-04/05/07);
NuSMV-in-pytest smoke pin (a rider from P15E-07's residue); ping-precondition
drills (P15K-01, as narrowed by decision 8).

## Decision 7 — board hygiene, executed by this block at the gate's approval

**Operator's answer: fix now.** The candidates section takes the `P15-L` audit
results in this session's own diff: the four discharged bullets retired with
block-id-and-SHA proofs on their outcome lines (the 422 pydantic-`url` strip
and the dummy-job executor migration, both `P9-G3` at `e5094d4`; the
nothing-reads-`ingest_warnings` gap, `P9-G2`/`P9-G3` — findings route declared,
served and rendered; the whole-version review, promoted to Phase 15 by `0121`);
the criterion-3 deferral's outcome line written (`0077` D2 / `0081` D2 — re-add
at 5.0.0, ROADMAP row carries it); the malformed-XML bullet's "latent — no
reader exists" premise updated (a reader exists since `P9-G2`); the
BackendSupervisor bullet's "cannot configure a provider" consequence updated
(`0090` shipped `/config/llm`; the env-forwarding gap itself stays real); the
two-settings-two-storages count corrected to three.

## Decision 8 — `0085`'s ping preconditions, narrowed prospectively

**Operator's answer: narrow by record.** Practice since `P13-I` is attended or
same-day operation with the operator answering gates; sixteen ping blocks ran
without a silent-halt incident. The two never-taken measurements — the
halt-notification **arrival** confirmation and the scheduled-resume timing —
stop being debt owed against every ping brief and become a **binding
precondition for the next genuinely unattended drain**: a session that intends
to run ping blocks with the operator away for hours runs both measurements
first and cites them in its evidence. `0085` itself stays as written; this is
the successor rule, on the precedent `0118`/`0119` set for correcting frozen
records in a later one.

## Decision 9 — the timer semantics direction, approved for P15R-F's record

**Operator's answer: as proposed.** Reads of an abstract timer's `Q` see the
current scan's trigger through a DEFINE mask (the way the `_clk` forms already
do); `TP_abs`'s start arm becomes nondeterministic ("may start", as its own
comment says); `TP_clk`'s rise arm is guarded by `et >= PT` so a mid-pulse
fall-and-rise no longer restarts the counter. The line-for-line pins
(`test_smv_translation.py:1848-1951` and the abs-timer presence pins) are
edited in the same commit as the module bodies. `0107` decision 5's fairness
reasoning survives all three changes. The cost accepted: emitted models change,
so any pre-fix stored `.smv` text stops matching (nothing pins those bytes).

## Decision 10 — the `0110` corpus sweep is owned: row P15R-M

**Operator's answer: own it.** Engine-only and LLM-free: translate every POU in
both public corpora plus the twelve fixture answers through `models_for_claims`,
pose `SPEC AG FALSE` against each, and check every printed name against the
symbol map — after `P15R-E`, `P15R-F` and `P14R-A`, so the sweep validates the
changed emissions. Requires NuSMV, a per-model time bound, and a stated
disposition in its evidence for the three known 60-second non-finishers
(`FB_ModbusClient`, `MAIN`, `modbus-tx-counter-rollover` — `0110` D6). This
discharges the obligation left standing by three consecutive rows.

## Decision 11 — the unreviewed surface, accepted in writing

**Operator's answer: accept all.** Knowingly uncovered, each remainder either
census-covered at the property level or deliberately excluded:

1. 68 of 79 test files censused (all five P15-J censuses ran over every file)
   but not read whole; the sampling read 11 files including the three giants.
2. Six graph test modules, six parsers test modules + `golden/`, and four route
   test files read only against specific questions.
3. `smv.py`'s MIN/MAX/LIMIT/SEL/MUX/ABS nondet abstractions read, not probed;
   `_walk_members` through aliases and the mixed signed/unsigned refusal paths
   read, not probed.
4. `test_ui_graphview.py` and `test_ui_ingest_findings.py` by test-name
   inventory only (their subjects verified from the app.js side).
5. No eval run or replay was executed — paid transcripts read as data.
6. `PENDING_CI_RECORDS.md`'s 76 historical entry bodies read structurally.
7. Deployment, non-local backup and deployment documentation — the operator's
   standing exclusion (`0121` D1), untouched by this gate.

The declined follow-up review row was declined for yield: the censuses already
swept the test files property-by-property.

## Decision 12 — record-only dispositions, each with its substance

**The card qualification (P15H-14):** every committed scorecard is one draw of
a nondeterministic process (`0119` D4). The qualification lives HERE and in
`0119`; the operator declined re-stamping byte-compared artifacts for one
sentence. A reader of any card alone should know this record exists.

The other record-onlys:

1. **P15A-06** — the FILE-node span coordinate mix is `0100` D2's recorded open
   question; it stays parked with the existing FILE-node-spans candidate, now
   cross-referenced to P15A-06's precise `_owning_node` mechanism.
2. **P15A-12** — `ProjectTooLargeError`'s escalation path pointed at "W7/M5",
   a retired schedule; the escalation (reverse-reference index, schema bump)
   is re-homed to the v2 backlog via ROADMAP's ownership, not scheduled.
3. **P15B-02 (repair half)** — `POST /repair`'s hollowness is adjudicated
   (`0097` D1) and stands; the SITL pair's honesty is the candidate.
4. **P15B-03** — `PROGRESS.md:364`'s A1 parenthetical ("the 422 cannot fire")
   is false of the machine: the 422 fires (probed). The row is history and is
   not edited; this correction is the record.
5. **P15C-03** — the milliseconds-wide TOCTOU window between the apply hash
   check and the replace is owned consciously: no compare-and-swap exists on
   Windows, and the confirm re-run already shrank the window to its floor.
6. **P15D-13** — `repair_st.md`'s "the engineer's own symbol names" claim can
   be false for unmapped assignment symbols; `P14R-A`'s widening narrows the
   set, and the prompt hedges only if execution finds a residual case.
7. **P15E-09** — `0116` D5 confirmed structurally: no symbol stabiliser exists;
   a generated-only symbol cannot survive regeneration by construction.
   Stability would have to come from outside the translator; nothing schedules
   that, and the review screen remains the control.
8. **P15E-16** — the two spans.py resolver edges are fenced at their one call
   site (`locate_quote`'s re-read); a seam note, not a defect.
9. **P15F-13** — the resolution order's two unpinned arms (bundled unchecked,
   PATH bare) are `0070` D2 / `0107` D4's recorded shape; the PATH-arm gating
   idea is a candidate.
10. **P15H-10** — trace `reason`/`snippet` fields are unscrubbed; measured
    latent (no committed card carries a machine-local path).
11. **P15H-11** — the prover arm sits outside the crash-isolation try; the
    timeout-replay consequence is now stated here.
12. **P15H-15** — `pass_rate` counts transport failures against the model;
    per-row stages print, no committed card is affected.
13. **P15H-16** — recall mixes units (TP counts claims, FN counts anchors),
    faithful to frozen `0096` D8; read committed numbers knowing it.
14. **P15I-09** — CI has no counterpart to preflight gate 10; gate 10 is
    local-only **by design**, stated here as the recorded statement P15I-09
    asked for.
15. **P15J-10** — a missing vendored engine is indistinguishable from a
    non-Windows platform in the skip guard; the engine is tracked and present;
    guard-shape smell, accepted.
16. **P15L-02** — `0114` D7's spawn-site count was false at its own base
    commit (two files, not one); `0114` is frozen; this is the correction, on
    `0118`'s precedent.
17. **DEF-20's closure rationale** — decision 5 above.
18. **P15K-01's narrowing** — decision 8 above.

## The known-items intake, discharged

| Item | Outcome |
|---|---|
| `P14R-A` (`0119` D1) | Brief authored this session; fork answered (decision 3); row dep already `P15-M` |
| `DEF-60` | Diagnosed (P15F-14 + P15J-09); owned by `P15R-K`; register updated |
| `0119` D3 | Owned by `P15R-D` (with the P15D-11 pin) |
| `0116` D3 | Owned by `P15R-H` |
| `0116` D4 | Intake addition; owned by `P15R-I` |
| `0116` D6 | Folded into `P14R-A` (qualified-spelling resolution) |
| `0116` D7 | Owned by `P15R-B` |
| `0116` D8 | Owned by `P15R-H` |
| `DEF-20` | Closed (decision 5) |
| `0110` sweep | Owned by `P15R-M` (decision 10) |
| `0119` D7 MSYS promotion | Intake addition; owned by `P15R-L` (CLAUDE.md platform facts) |

## Consequences

- Fourteen 15R rows and the P14R-A row are on the board; fifteen briefs exist
  on disk, validated and prechecked. Execution order within 15R is free except
  the declared deps (P15R-I after P15R-H; P15R-M after E/F/P14R-A; P15R-N
  last). The one-block-one-context rule (`0085` D2) governs; the reset
  precondition holds because every brief exists.
- Model routing for 15R: Opus 5 default resumes per `0121` D3's own sentence
  ("the Opus-default routing resumes after Phase 15"); the safety-critical rows
  satisfy `0080` D5's frontier floor at Opus 5, with Fable 5 as the recorded
  escalation.
- The register stands: DEF-20 closed, DEF-56 closed, DEF-60 open and owned,
  DEF-61/62 open and unowned-by-row (registered deferrals).
- Pushes remain paused under `0095`; nothing in this record or wave pushes.
  No ahead-count is stated; re-derive with `git status -sb`.

## Standing obligations this record opens or leaves standing

1. The two `0085` measurements are a **precondition for the next genuinely
   unattended drain** (decision 8) — not owed before then.
2. `0110` D3's sweep obligation transfers to `P15R-M` and dies there.
3. The three `P13-M`/`0120` obligations (tag pushes, stale `dist/`, 566/96
   labels) are deployment-adjacent, excluded from this phase, and untouched.
4. `TraceabilityMatrix.proof_results` still has no producer (`0108` D3) —
   unowned, unchanged, and deliberately not smuggled into this wave.
