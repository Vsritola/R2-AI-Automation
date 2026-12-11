# 0102 — The report and the trace on the page: the trace's address, the check that runs by default, and the switch that turns it off

- **Status:** Accepted
- **Date:** 2026-08-25
- **Decided by:** the operator, 2026-08-25, at the `P13-H2` authoring gate — opened
  immediately after `P13-H` closed at `f4c4a78`, with the board at `PASS: 116 rows`,
  the tree clean, the ledger at zero `OPEN` entries and **thirty-one** LOCAL-ONLY
  commits unpushed under `0095`. Three questions put in one block. **Two answered on
  the recommended option and one answered against it, with a modification** — that
  third answer is decision 3 below and it is the reason this record exists rather
  than being a formality. **Every answer is binding** (`0080` decision 3); the
  executing session transcribes them and does not re-put them.
- **Block:** the gate itself is not a block. It authors one brief —
  `docs/plans/v2/P13-H2.md` (L2) — which executes in its own fresh context per
  `run-block` §1.3 as `0085` decision 2 amends it.
- **Model:** Opus 5, the `0080` decision 5 default, for the gate. **`P13-H2` is routed
  to Opus 5 as well**, on `0101` decision 4's examination carried forward: the surfaces
  this block touches are a *display* of two documents other blocks produce. It authors
  no prompt, does not touch the apply gate, and no part of either store's path is
  caller-supplied. `run-block` §5's list is not reached.
- **Helper agents:** none, and **the question was not put** — this session's own
  instructions forbid the Agent and Workflow tools unless the operator asks for them,
  which settles it before the streak does. On `0063`'s precedent this is **not** a
  decline and the run `0096` recorded at fifty-six **does not increment**. Every fact
  sweep in this record was run by the gate session itself.
- **Discharges:** `0101` decision 6's standing obligation — *"Who owes the brief: the
  session that closes `P13-H`"* — in that session, as required.
- **Supersedes / amends:**
  - **Answers `0101` decision 6's deferral by name.** That record left `P13-H2`
    `spec:-` deliberately, naming the missing fact: *"until `P13-H` ships, no
    verification report and no repair trace can exist on an installed product at
    all."* `P13-H` shipped at `ecbeb04` and the drill in
    `ev:v2-p13h-requirements-page.txt@ecbeb04` shows `load_approved()` returning nine
    requirements against a store the page wrote. **The missing fact has arrived**, and
    decision 5 below records what it turned out to be.
  - **Answers `0097`'s open sentence** — *"the trace has no fetch address yet … that is
    `P13-H`'s to add."* `0101` decision 6 moved that obligation to `P13-H2` when it
    split the row; decision 2 below takes the address.
  - **Opens the frozen HTTP envelope a third time at 2.0.0**, under `0081` decision 4's
    growth clause, for **one** operation. Decision 2.
  - **Does not touch `/repair`.** `0097` decision 1 declined it a body and a result
    path; decision 2 below declines it again, with the reason, rather than quietly
    reusing the name.
  - **Amends nothing frozen beyond that.** `API_VERSION` does not move; no decision
    record is reversed; `0097`'s loop and `0096`'s verifier are called and not edited.

## Context — what the gate found before it asked anything

Re-derived first-hand at `f4c4a78`, not taken from any brief's assertion:

1. **`read_trace` still has no product caller.** `backend/app/repair/store.py:77`
   defines it; a repository-wide sweep finds it in that module's own `__all__` and in
   `backend/tests/test_repair.py`, and nowhere else. `write_trace` **is** called, from
   `backend/app/routes/generate.py:577`, inside the generation job. So the trace is
   *written* by the product and *readable* by nothing in it — the mirror image of the
   gap `P13-H` just closed for requirements, one document over.
2. **The trace is keyed by the GENERATION job's id, and there is no other id it could
   be.** `RepairTrace.job_id`'s own comment says so: *"`0097` decision 1 puts the loop
   inside that job, so there is no repair job and no other id this could be."* That is
   what makes decision 2 a short question rather than a design.
3. **`GET /verify/{job_id}/result` is already declared, already served, and already
   reachable.** `P13-F` made the `200` real. The page has never called it: `app.js`
   holds no `/verify` fetch. So the report half of `P13-H2` needs **no new address at
   all** — it needs a pane and two fetches the contract already carries.
4. **The trace's shape is complete and needs nothing added.** `RepairTrace` carries
   `termination` (one of `all_pass`, `cap`, `timeout`, `aborted`), `reason`,
   `max_iterations`, `deadline_seconds`, `agent_calls`, `seconds`, and
   `iterations[]`; each `RepairIteration` carries `identical_to_previous`. The fifth
   termination reason `0097` considered and declined — *the repair returned the answer
   that just failed* — reaches a reader as that flag rather than as a terminal state.
5. **The page conventions `P13-H` established**, which `0101` decision 6 said this
   brief was waiting for: a pane lives **inside** an existing numbered section and
   renumbers nothing; a job-backed control reuses `pollJob` through a journey
   descriptor rather than writing a second loop (there are now **three**:
   `INGEST_JOB`, `GENERATE_JOB`, `REQUIREMENTS_JOB`); every backend code owes an
   `ERROR_HELP` sentence and the census pin moves in the same change that coins them;
   and a destructive or expensive action is a **separate control** from the edit
   beside it.
6. **The envelope stands at 25 paths, 28 operations, 29 schemas** after `P13-H`. The
   `ERROR_HELP` census stands at **52**. `main.py` registers **five** tasks and mounts
   **fifteen** routers, **fourteen** behind `protected_dependency`.
7. **`P13-H` found a defect that only driving the page could find** — the
   approved-set refusal reached the reader as the same instruction twice, because
   `app.js` composes every code's displayed text as backend message plus `ERROR_HELP`
   sentence. That is recorded here because `P13-H2` coins codes too, and because it is
   the strongest available argument for the operator's standing answer that a block
   like this drives the real page.

## Decision 1 — the gate's three answers, transcribed and binding

| Question | Answer |
|---|---|
| Where should the page fetch the repair-attempt history from? | **Off the generation job** (the recommended option) |
| Should the page check every generated answer automatically, or only when asked? | **Automatically — and add a setting for opting out** (the second option, *modified*) |
| How much live model spend should `P13-H2` be allowed? | **Roughly double `P13-H`'s** — a ceiling of **24** |

The executing session does **not** re-put these. Its own gate covers what never
carries — helper agents and model — and nothing else.

## Decision 2 — the trace's address: `GET /generate/{job_id}/repair`

One new operation on the **existing** `/generate/{job_id}` family, which already
carries `result`, `diff` and `apply`. The envelope moves **25 → 26 paths, 28 → 29
operations, 29 → 30 schemas** (the one new schema being the trace's own); the exact
counts are the executing session's to derive and assert, not to copy from here.

**Why here and not under `/repair`.** The id in this address is the **generation**
job's, because that is the only id the trace has (context fact 2). Hanging it off
`/repair/{job_id}` would put a generation job's id under a name that says repair job,
which is precisely the untruth `0101` decision 3 refused when it declined
`GET /requirements/{id}` — *a different concept must not borrow a misdescribing name*,
`0035` decision 5's rule applied to addresses. `/repair` also remains the hollow route
`0097` decision 1 deliberately left it as; filling it now would reverse that record
quietly, and `0081` decision 4's clause still stands unused for it.

**A `404` by code, three ways, following `GET /verify/{job_id}/result` exactly**: no
such generation job; the job ran with the loop off so no trace was ever written; the
row names a trace that is no longer on disk. Three situations, three codes, one
status (`0032` decision 1, `0035` decision 5). The second is the ordinary case and the
page must not report it as a failure — the loop is off by default.

**The trace is fetched, not pushed.** No streaming, no polling of the trace itself:
the loop runs inside the generation job, so the trace is complete exactly when that
job reaches `succeeded`, which the page already knows because it already polls it.

## Decision 3 — the check runs by default, and there is a switch that turns it off

**This is the one answer that went against the recommendation, and it is recorded
with what changed the operator's mind rather than only with its result.** The question
offered *only when asked* (recommended, on cost) and *automatically after every
generation* (on completeness). The answer was the second **with a modification the
question itself had named as its missing piece**: the con recorded against it was
*"you cannot opt out without a new setting"*, and the answer was to add the setting.

So, binding on `P13-H2`:

- **After a generation succeeds, the page submits a verification for it.** No second
  click. The engineer sees the answer and the check on it together.
- **A control turns that off**, and it is on the page beside the answer, not hidden in
  an environment variable. `0097` decision 6a's switch is an environment variable
  because it governs a loop *inside a job on the server*; this one governs *what the
  page does next*, so the page owns it and no contract moves for it.
- **The control adds no address and no request field.** It gates a fetch the page
  already knows how to make. `0081` decision 4's growth clause is not reached for it —
  the same reasoning `0101` decision 7 used when it declined a read address whose only
  content is a boolean.
- **The setting persists for the operator**, through the `remember`/`recall`
  localStorage helpers the page already uses for the session token and the window
  size. Deliberately unlike `0042` decision 6's scope control, which opens on the
  backend's default every time: that one is per-request and this one is a standing
  preference about spending money. **A stored value that cannot be read back as
  exactly the "off" literal means on**, so a corrupt or absent storage fails to the
  checked state, which is the direction that costs money rather than the direction
  that silently stops checking.
- **The cost is stated on the page, beside the control**, in the same voice the
  generate notice uses: checking asks the model a second time.

**The cost of this answer, stated rather than hidden.** Every generation now costs at
least two model calls instead of one, including the generations an engineer would have
thrown away after reading the first line. That is a real and recurring price, and it
buys the thing the product exists for: a check that is *there* rather than a check
that was *available*. `0077` decision 2's worst-kind-of-green is the failure on the
other side — a verification feature that ships, passes every test, and is never once
pressed in the field.

## Decision 4 — live calls: **24 model calls, ceiling, not a target**

`0044` decision 1's terms are **re-adopted verbatim** and bind the executing session —
set no `AUTOMATIONAI_LLM_*` variable at all; capture what leaves before it leaves; send
nothing but the block's own synthetic text; record every reply.

**Why double `P13-H`'s and not the same.** The arithmetic is not the same arithmetic.
`P13-H`'s unit was one extraction: one agent call, worst case three model calls.
`P13-H2` has to watch a **repair loop** run, and a loop is several agent calls by
construction — `RepairTrace.agent_calls` counts verification and repair together across
every iteration. A ceiling that fits one extraction does not fit one loop, and a block
that runs out of ceiling mid-drill ships a display for something nobody watched happen.

**24 is a ceiling on the authorisation and not a target.** `P13-F` was authorised 72 and
spent 25; `P13-H` was authorised 12 and spent one. A re-run of a failed attempt is a new
call and counts. If the ceiling is reached the block **halts** and records what it
bought; it does not ask for more mid-session.

**These calls are not a measurement.** Whether the loop *helps* is `P13-L`'s question,
mandatory and a finding either way (`0081` decision 5). No number about repair quality
is a gate here and none is taken.

## Decision 5 — what `P13-H`'s execution actually supplied, recorded because `0101` promised it would

`0101` decision 6 named two things only `P13-H`'s execution could supply. Both arrived,
and one of them is not what that record expected:

1. **The page conventions.** Context fact 5. `P13-H2` inherits them rather than
   inventing a second style, which is what `0101` decision 7 said it should be able to
   do.
2. **Whether the trace's address hangs off the generation job id.** `0101` guessed it
   would — *"there is no other id it could be"* — and that guess was right, so decision
   2 is a confirmation rather than a discovery. **The genuinely new fact is a different
   one**: `P13-H`'s drill found a defect in how a coined error code reads on screen
   (context fact 7), which is a fact about the *page's composition rule* and applies
   directly to every code `P13-H2` coins. It is written into that brief's facts rather
   than left in this record, because a fact a block needs belongs where the block will
   read it.

## Consequences

- The frozen envelope opens a **third** time at 2.0.0, for one operation, and for the
  first time on a path family that already existed.
- Every generation costs at least two model calls by default. Decision 3.
- `PROGRESS.md` gains one `spec:` fill (`P13-H2`) and no new row. The board stays at
  **116** rows.
- `read_trace` gains its first product caller, closing the second of the two
  producerless surfaces `0101` decision 6 named — `P13-H` closed the first.
- After `P13-H2`, `P13-L`'s `dep:` is `P13-H,P13-H2,P13-J,P13-K,P13-P`, of which
  `P13-H`, `P13-J` and `P13-P` are `done` and `P13-K` is unblocked but waiting on a
  NuSMV binary the operator supplies (`0094` decision 8).
- The close runs **LOCAL-ONLY** under `0095`; `-WhatIf` reporting `PUSH` is a halt.

## What this record does NOT decide

- **Whether the loop helps.** `P13-L`. Decision 4 says the live calls here are not for
  measuring it.
- **A `/repair` body or result path.** `0097` decision 1 declined them, decision 2
  above declines them again with the reason, and `0081` decision 4's clause stands
  unused for that route.
- **Traceability retrieval.** `TraceabilityMatrix.schema.json` remains a declared shape
  with no path and no producer. Still later than 2.0.0.
- **A retention rule for the data directory.** `0038` decision 4's deferral is
  untouched. `P13-H2` adds no producer at all — it reads two documents other blocks
  already write — so the count stays at five and there is nothing new for a retention
  rule to cover.
- **The installed-product drill.** `P13-L`, under `0081` decision 5. `P13-H2` drives
  the served page, as `P13-H` did, and its evidence must say so as plainly.
