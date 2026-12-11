# Block

**P1-E — W7-PRE: freeze the HTTP request/response envelopes for `/ingest`,
`/graph/query`, `/graph/subgraph`, `/context/preview` and `/generate`.** Lane `PLAN` ·
dep `P1-C` (done), `P1-B` (done) · board row proof field `ev:m2-p1e-envelope-freeze.txt`.

Authorized by the `PROGRESS.md` row. The row's own words: "**KEYSTONE.** W7-PRE envelope
freeze for /ingest, /graph/query, /graph/subgraph, /context/preview, /generate. Lanes 2
and 3 harden against this".

**This is the highest-blast-radius row in the slice.** `P1-F` (L1), `P1-G` (L2) and
`P2-A` (L3) all carry `dep:P1-E`; it is the only row that unblocks three lanes at once,
and each of them hardens against whatever this block freezes. A wrong envelope here is
not a local mistake — it is three lanes built on it before anyone notices.

**Scope:** adjudicate the nine questions enumerated below, record the freeze as a
**decision record** under `docs/decisions/`, tighten `contracts/**` to match what the
record decides, and pin each frozen envelope with a test *or* record explicitly that it
is unpinned and why. Nothing else.

**The deliverable is a halt surface, and that shapes the whole block.** `CLAUDE.md` halts
for "anything touching a frozen HTTP envelope"; `run-block` §4 says a frozen envelope
changes only by a record under `docs/decisions/`; and `V1_SLICE_MASTER_PLAN.md` §11.4
lists "auto-amending a decision record when the model hits an undetermined question" as
**must stay human-gated**, because "that is the model granting itself the answer it was
supposed to be given". Therefore: **this brief decides none of the nine questions.** It
states what the records do and do not say, lays out the options, and routes every one of
them to the operator at B2. An executing session that answers one of them on its own
judgement has committed the exact failure `0016` Q10 and W5-F already cost this project.

**Lane note.** The row is `PLAN`, so lane L1's single-writer rule does not bind it — but
this block still **must not write L1**. `backend/app/graph/**` and
`backend/app/routes/ingest.py` belong to `P1-F`, and wiring a route is P1-F's job, not
the freeze's. Read-only fan-out over `contracts/**` is fine; **no fan-out writes
anything** (`CLAUDE.md`, Lanes).

**Not OBSERVED-designated** (run-block §6): not hardware-gated, not UI-observed. No
hand-written `OBSERVED:` line is permitted in its evidence.

Durable rules this brief operates under — read, do not restate: `CLAUDE.md` (halt bar,
evidence integrity, platform facts, context economy), `.claude/skills/run-block/SKILL.md`
(procedure, §5 safety-critical surfaces, §7 halt form), decision `0019` (local-only
closes), decision `0010` (what is already frozen, and its Residual mandate).

# Local-only mode governs this block

Per `0019`, `close-block.ps1` runs preflight, writes evidence stating plainly that no CI
run occurred, ticks the row, and commits once. No ledger entry opens; nothing is pushed.
The session ends with a clean tree and a larger `ahead` count. Do not present that count
as a target.

# Model routing

`V1_SLICE_MASTER_PLAN.md` §11.2's table has rows for `L1`, `L2`, `L3`, `L4`, Reviewer,
Probes and Evidence — **it has no `PLAN` row.** The table does not route this block, and
this brief does not pretend it does. Run it on **Opus**: the work is contract design
under a halt rule, with three lanes hardening against the result, which is the class
§11.2 reserves Opus for everywhere else it speaks. Delegate "where is X / does Y exist"
lookups to cheap read-only probes (§11.3 rule 6). **Record the routing gap in the
evidence** so a later block does not re-derive it.

# Target files

| Path | Access |
|---|---|
| `docs/decisions/0026-*.md` | **the freeze record** — the block's primary deliverable. Confirm `0026` is still the next free number at B0 |
| `contracts/openapi.json` | tighten to match the record. Only what `0026` decides; nothing else |
| `contracts/schemas/*.json` | add or tighten **only** where `0026` decides it. A new wrapper schema file lands here if Q1 says so |
| `backend/tests/**` | the pins for the frozen envelopes. **Tests only** — not L1, not a route |
| `docs/verification/evidence/m2-p1e-envelope-freeze.txt` | machine-written transcripts + the adjudication sections + close stanza |
| `PROGRESS.md` | **`close-block.ps1` only** (tick + proof rewrite); no hand edits |

**Write-forbidden for this entire session:** `backend/app/**` (all of it — including
every route and all of lane L1), `frontend/**` (frozen by `0018`), `scripts/**`,
`docs/decisions/0001`–`0025` (frozen records are never back-edited; the house convention
is a **new** record), and every existing file under `docs/verification/evidence/`.

**`backend/app/routes/*.py` is write-forbidden and the temptation is real.** Freezing an
envelope while looking at a stub that does not emit it invites "just make the route
match". That is `P1-F`'s work, it is lane L1 for `ingest.py`, and doing it here is a halt
condition, not an efficiency.

# Context gathering (for the executing session)

Read in this order. Nothing whole that has an offset listed.

1. This brief, fully.
2. `docs/verification/evidence/m2-p1b-schema-gap.txt` — **fully (853 lines).** This is
   P1-E's actual input. P1-B was executed to hand this block a finished decision set;
   sections `[B2-OPERATOR]`, `[B3-ADJUDICATION]` and `[B4-GAP-LIST]` are where the nine
   questions below come from, and its closing "P1-E HANDOFF" block states which of the
   five envelopes rests on a real pin and which on a vacuous one.
3. `docs/decisions/0010-graph-and-parser-contract-freeze.md` — §2 (the two recorded
   stricter-producer asymmetries, lines 50–59) and the **Residual** section (lines
   351–363, the deferral mandate that created this block). Do not read it whole first;
   these two seams carry the authority.
4. `contracts/openapi.json` — the five journey paths at lines 110, 133, 168, 203, 226.
   1,048 lines total; read the path block you are deciding, not the file.
5. `contracts/schemas/` — `GraphNode`, `GraphEdge`, `ContextBundle`, `Job`,
   `ErrorEnvelope`. All small. The five dormant schemas are Q5's subject; do not read
   them until Q5 is answered.
6. `backend/tests/graph/test_models_contract_parity.py` — 439 lines. Seams: 52–53 (it
   loads exactly two schema files), 61–91 (cases built from the schemas themselves),
   188–232 (extras rejection), 273–305 (non-empty round-trip). **273–305 is the pattern
   to copy** for any new pin: it validates a real non-empty instance without needing a
   live route.
7. `backend/app/errors.py` around line 52 — the `exclude_none` question (Q4).
8. `docs/decisions/0025-*.md` — only to confirm the numbering convention and the house
   form of an amendment record.

Do **not** open `MILESTONE_2_MASTER_OUTLINE.md` or `BLUEPRINT_V2_4.md` whole.

# Facts this brief already resolved — do not re-derive

Established first-hand on 2026-08-13 at brief-authoring time. Re-derive at B0 only the
items B0 names; take the rest from here, and if any differs from reality, **reality
wins** and the difference goes in the evidence.

**`contracts/openapi.json` declares nine paths**, of which five are the journey's:
`/settings` (49), `/ingest` (110), `/graph/query` (133), `/graph/subgraph` (168),
`/context/preview` (203), `/generate` (226), `/jobs/dummy` (364), `/jobs/{id}` (387),
`/jobs/{id}/cancel` (426). It parses as valid JSON (P1-B S7, exit 0).

**Status codes declared anywhere in `openapi.json`:** `200` ×9, `202` ×7, `401` ×15,
`404` ×2. **There is no `400`, no `422`, and no `500`.** Five `required` arrays exist in
the whole file. This is Q8's subject.

**The `{nodes, edges}` wrapper is declared but not constrained.** `/graph/query`
(141–153) and `/graph/subgraph` (176–188) each carry an *inline* object schema with
`nodes` and `edges` arrays `$ref`-ing `GraphNode` and `GraphEdge`. Neither declares a
`required` array; neither declares `additionalProperties`; and no standalone wrapper
schema file exists under `contracts/schemas/`. P1-B's "no schema anywhere" refers to
the schemas directory — the inline declaration exists, it is simply unconstrained and
untested. This is Q1's subject.

**All five journey routes are still stubs** (P1-B B0-8): `/graph/query` and
`/graph/subgraph` return hardcoded `{"nodes": [], "edges": []}`; `/context/preview`
returns a hardcoded literal; `/ingest` and `/generate` return a real `JobModel`. All five
take `payload: dict`, so **no request body is schema-constrained anywhere** and FastAPI's
default 422 is reachable on all five while being declared on none.

**No test posts `/ingest` or `/generate`** (P1-B S2, exit 1 with no stdout — the passing
result for that search). The Job envelope's pin is real but **indirect**: it is proven at
`POST /jobs/dummy` only.

**`0010`'s Residual names four endpoints, the board row names five.** The Residual
(lines 353–354) defers `/graph/query`, `/graph/subgraph`, `/context/preview` and
`/ingest`. **`/generate` is not in it.** The board row is the only authority putting
`/generate` in this freeze. This is Q9's subject.

**`0010`'s hard constraint, verbatim (line 361):** "**Hard constraint: the envelope half
must land before W7**, which is earlier than the sweep's other deadline of 'before W9'.
W7 wires the routes and cannot proceed without it." On today's board, W7 is `P1-F`, and
this block is what that constraint names.

**The board proof was strengthened at this brief's authoring gate.** The row previously
read `proof:file:contracts/openapi.json`. `board.ps1` resolves a `file:` proof by
`Test-Path` **alone** (`scripts/board.ps1:474-479`) — no `@<sha>`, no ancestry check, no
content check — and `contracts/openapi.json` already exists, so the row would have passed
the board whether or not the freeze ever happened. That is the same class of gap as
`0023`'s deleted `success` requirement and `DEF-29`'s absent OPEN-ledger rule: **the harm
is a session believing a control exists.** Operator-directed at the gate on 2026-08-13,
the row now reads `proof:ev:m2-p1e-envelope-freeze.txt`, which `board.ps1:429-473`
enforces properly. **Record this in the evidence** — it is a control that was added, and
the next session should not have to rediscover why.

# The nine questions

Seven are inherited from P1-B, which was executed specifically to produce them. Two were
found by inspection while authoring this brief and are new. **This brief answers none of
them.**

## Inherited from P1-B

**Q1 — the `{nodes, edges}` wrapper.** `0010`'s Residual defers it here with the hard
constraint that it land before W7. It is declared inline in `openapi.json` with no
`required` and no `additionalProperties`, and nothing tests it. Options: promote it to a
standalone `contracts/schemas/` file and `$ref` it from both paths; constrain it in place
inline; or freeze it as-is and record that it is deliberately permissive. *(P1-B
`[B4-GAP-LIST]`, "NOT bucket-4" item 1.)*

**Q2 — `GraphEdge.network_details` extras.** The model sets `extra="forbid"`; the
subschema declares no `additionalProperties`. `0010` §2 is titled "**Two**
stricter-producer asymmetries" and its two rows are EvidenceRef-EXTRAS and
NetworkDetails-**REQUIRED**. NetworkDetails-**extras** is a third asymmetry no line of
`0010` names. Row 1's rationale would cover it, but extending a frozen record's
enumerated list by its rationale is interpretation, not citation. *(P1-B
`[B3-ADJUDICATION]` 2.)*

**Q3 — `GraphEdge.evidence[].span` extras and missing minimums.** The same physical
`Span` model maps to two subschemas that differ in two ways: `GraphNode.span` declares
`additionalProperties: false` and `start_line minimum: 1`; `GraphEdge.evidence[].span`
declares neither. The model forbids extras at both positions because `GraphNode.span`
demands it — strictness there is *forced by model reuse*, not chosen by the record.
Tightening the schema side is a contract change. *(P1-B `[B3-ADJUDICATION]` 3.)*

**Q4 — `ErrorEnvelope.detail`: absent or null?** `errors.py:52` dumps the envelope
**without** `exclude_none`, so the wire carries `"detail": null`. The schema's untyped
`detail` accepts null, so this is valid today. But `0010`'s "optional fields are absent,
never null" rule is stated **for the graph models only**. Whether absent-vs-null is
uniform across all envelopes is this block's call. *(P1-B `[SESSION JUDGEMENT]` 3.)*

**Q5 — the five dormant schemas.** `Requirement`, `VerificationReport`, `SitlTestCase`,
`SitlResult`, `TraceabilityMatrix` — 12 of the 19 declarations, no producer anywhere in
`backend/app` (P1-B S1b, exit 1), no owning board row, and **not** descoped by `0017`.
P1-B's operator answer at B2-Q2 was **"Park with reason"**: files stay, the freeze surface
explicitly *excludes* them with a recorded reason, `test_contracts.py`'s
`ALL_SCHEMA_FILES` keeps naming all 10 so its JSON-validity check stays true. **The
exclusion text itself is this block's to author** — that is the open part, not the
disposition.

**Q6 — `openapi.json`'s two `additionalProperties: false` declarations** (lines 64 and
93, both on the `/settings` GET and POST 200 responses). P1-B's operator answer at B2-Q1
was **"P1-E's surface"**. They are weakly pinned: `test_contracts.py:134-164` asserts the
two response keys but never `jsonschema`-validates against the inline schema. `/settings`
is not one of the five journey endpoints — decide whether the freeze reaches it.

**Q7 — `P1B-GAP-PROJ-1`, the ContextBundle per-section budget.** The `sections[]`-item
subschema is frozen as `{name, token_count, included, excluded, masked}` with
`additionalProperties: false`, and it has **never been exercised** — `sections` is always
`[]`. `P2-B` promises "per-category budgets"; the item shape has a home for honest
included/excluded and **none for a per-category budget value**. At freeze time: either
reserve the field, or record that per-category budgets stay internal to the budget
manager. **P2-B has no brief yet**, so this is a genuine fork, not a lookup.

## Found while authoring this brief

**Q8 — the undeclared status codes.** `openapi.json` declares only `200`/`202`/`401`/
`404`. All five journey routes take `payload: dict`, so a non-object body yields
FastAPI's **422**, which no path declares. There is no `400` and no `500` anywhere. An
envelope freeze that covers only the happy path plus `401` hands `P1-G` and `P2-A` a
contract that does not describe what they will actually receive on a bad request.
Options: declare the error responses now as part of the freeze; declare them and mark
them provisional pending `P1-F`; or record explicitly that the freeze covers success
envelopes only and name the block that owns the error half.

**⚠ Q8 has a safety-critical edge — read before touching it.** `401` is declared 15
times, and `CLAUDE.md` plus `run-block` §5 both place **auth/token** on the halt-and-
record list *however reversible the change looks*. Enumerating a `422` alongside an
existing `401` is envelope work. **Changing anything about what `401` means, when it
fires, or how the token is checked is not** — that halts and takes its own record, even
if it looks like a one-line schema edit.

**Q9 — `/generate` is in the row but not in `0010`'s mandate.** The Residual defers four
endpoints; the board row names five. `/generate`'s envelope has no deferral record behind
it — only the row. It is almost certainly correct to include it (it shares the Job
envelope with `/ingest`, and `P2-A`/`P2-D` will harden against it), but the freeze record
should **say** that the row is its authority rather than let a later reader assume `0010`
covered it. Cheap to record now; expensive to reconstruct later.

# The method

**One record, not an edit.** The freeze lands as a **new** decision record. House
convention, stated at `P1-A` and `P1-A2` and followed by `0024` and `0025`: amended
records are never back-edited. `0010` is not touched. The new record cites `0010`'s
Residual as the mandate it discharges, and answers each of the nine questions with the
operator's decision and the reason.

**Every frozen envelope gets a pin, or an explicit statement that it has none.** This is
the block's defence against its own worst outcome. P1-B proved that three of this repo's
"pins" prove nothing — the `/graph/*` route tests iterate over empty arrays and pass
while asserting nothing, and `test_contracts.py:38-43` checks only that a file is JSON
with a title. Freezing an envelope and leaving it unpinned reproduces exactly the failure
shape `DEF-24`, `DEF-29` and `0023` all share: **a control that exists in a document and
not in the machine.**

The pin must not itself be vacuous, and while the routes are stubs a *live-route* test
cannot be anything else. **Use the schema-level pattern instead** —
`test_models_contract_parity.py:273-305` round-trips a real, non-empty instance through
`jsonschema.validate` without needing a live route. A wrapper pin built that way is real
today and stays real after `P1-F` wires the store.

**State the reach of every pin you write, in the evidence, in the same sentence as the
claim.** "Pinned" without "by what, against what payload" is the sentence P1-B had to
spend a whole block correcting.

# Execution steps

**B0 — re-derive; trust nothing above.** Confirm: `docs/decisions/` still ends at `0025`
and `0026` is free; the row still reads `spec:docs/plans/v1-slice/P1-E.md` and
`proof:ev:m2-p1e-envelope-freeze.txt`; `m2-p1e-envelope-freeze.txt` does **not** yet
exist; `board.ps1 -Check` passes; the status-code census and the two `/graph/*` inline
wrapper blocks are as described; the five routes are still stubs. Capture each command
with its **exit code** — and for the searches whose *absence* of output is the evidence,
say so explicitly (`CLAUDE.md`, evidence integrity).

**B1 — assemble, machine-written.** Emit the current state of all five envelopes into the
evidence from the files themselves: each path's declared responses, each `$ref`, each
inline schema, the `required`/`additionalProperties` state of every one. Do not compose
this table by hand (§11.3 rule 9). This is the "before" half of the freeze.

**B2 — the operator gate. Nine questions, one at a time.** Ask each with its options and
what the records do and do not say. **Stop for the answers.** Do not batch them into a
single "shall I proceed" — the whole point is that each is a separate contract decision,
and `§11.4` puts every one of them on the human-gated side of the line. Record the
answers verbatim in the evidence, in the form P1-B used at its own `[B2-OPERATOR]`.

**B3 — write `0026`.** Each of the nine questions, the decision, the reason, and the
citation. Name `0010`'s Residual as the mandate discharged. Name what the freeze
**excludes** (Q5's five dormant schemas) and why. State plainly which envelopes are
pinned by what, and which are frozen unpinned — the record's honesty about its own gaps
is what makes it usable by `P1-F`, `P1-G` and `P2-A`.

**B4 — make `contracts/**` match the record.** Only what `0026` decides. Every edit
traces to a numbered decision in the record; an edit that does not is out of scope and is
a halt. Re-verify `openapi.json` still parses as JSON after every edit.

**B5 — the pins.** Write the tests the record's pin claims depend on, using the
schema-level pattern. Run them narrow (`-q --tb=short` on the one module), output to a
file, tail into context (§11.3 rules 4 and 5). Where the record admits an envelope is
unpinned, no test is written and the evidence says so in as many words.

**B6 — close.** Preflight, assert the staged set by derivation, then
`close-block.ps1 -BlockId P1-E`. Run `-WhatIf` first and halt if it reports `PUSH` or
`HALT` instead of `LOCAL-ONLY`. Run it **detached with output redirected** — it outruns a
600s foreground timeout — and watch `git rev-parse HEAD` against the pre-close SHA rather
than grepping its stdout, because that stdout replays the repo's `git log` and several
historical subjects contain `HALT`. If the background task then hangs, `dotnet
build-server shutdown` releases the pipe.

# Failure protocol

**Max retries:** two targeted attempts per failing gate, then halt (`CLAUDE.md`).

**Halt conditions:** answering any of the nine questions without the operator; any edit
to a write-forbidden path, and especially to `backend/app/routes/**` or lane L1; touching
what `401` means, when it fires, or how the token is checked (run-block §5); back-editing
`0010` or any record `0001`–`0025`; a `contracts/**` edit that does not trace to a
numbered decision in `0026`; fanning out any writer; `close-block.ps1 -WhatIf` reporting
`PUSH` or `HALT`.

**The specific trap for this block:** finding a schema that is obviously wrong and fixing
it because the fix is small. Every one of the nine questions looks like a one-line edit.
That is what makes them dangerous — three lanes harden against the result, and `§11.4`
names self-granted answers as the failure mode. The urge to fix is the halt, not the
exception to it.

On halt: state what is undetermined, which record should have determined it, and what you
did not do; set the row `blocked` with the reason; commit nothing speculative; stop
(run-block §7).

# Repo state at authoring time (2026-08-13)

`main` ahead of `origin/main` by 71, working tree clean, `board.ps1 -Check` PASS at 45
rows. Highest decision record `0025`. `docs/verification/evidence/m2-p1e-envelope-freeze.txt`
does not exist. `contracts/` holds `openapi.json` (14,048 bytes, 1,048 lines) plus 10
schema files. `backend/app/graph/pagerank.py` is still the W5-H.b stub and `W5-H.b` is
still `cut` — not this block's business, recorded only so it is not mistaken for drift.
Re-derive all of this at B0; trust none of it from this paragraph.

# Exit criteria

1. `docs/decisions/0026-*.md` exists, answers **all nine** questions with a decision, a
   reason and a citation each, and names `0010`'s Residual as the mandate it discharges.
2. Every operator answer from B2 is in the evidence verbatim, attributed, one per fork.
3. `contracts/**` matches `0026`, every edit traces to a numbered decision in it, and
   `openapi.json` still parses as valid JSON — with the parse command and its exit code
   captured.
4. Every frozen envelope is either **pinned by a named test that validates a non-empty
   payload**, or **explicitly recorded as unpinned with the reason**. No envelope is
   silently unpinned.
5. Q5's exclusion text is written into `0026`: the five dormant schemas stay on disk,
   are outside the freeze, and `test_contracts.py`'s `ALL_SCHEMA_FILES` still names all
   10.
6. The §11.2 PLAN-routing gap and the `file:`-proof weakness are both recorded in the
   evidence, so neither is rediscovered a third time.
7. No file outside the six target paths is modified. `git status --porcelain` at close
   shows only what `close-block.ps1` wrote.
8. Row ticked by `close-block.ps1` only; proof reads
   `ev:m2-p1e-envelope-freeze.txt@<sha>`; `board.ps1 -Check` exits 0; nothing pushed.
9. `P1-F`, `P1-G` and `P2-A` can each start from `0026` alone: it tells them what the
   envelope is, what is pinned, what is deliberately permissive, and what is still owed.
