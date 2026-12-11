# 0103 — Two facts `0102` had wrong: the storage the page actually uses, and the refusal the machine cannot make

- **Status:** accepted
- **Date:** 2026-08-25
- **Block:** `P13-H2`, in flight
- **Supersedes:** nothing. **Amends** `0102` decision 2 and `0102` decision 3 on
  two points of fact, each named below with the command that settles it.
- **Authority for existing at all:** `P13-H2`'s brief allows this block to write
  `docs/decisions/` for *"a NEW record ONLY, and only if a halt-grade fact appears.
  `0102` is never edited."* Two appeared. `0102` is not edited.

---

## Why this record exists

`P13-H2`'s preconditions were confirmed first-hand under `run-block` §1.4 before any
line was written. Thirteen of the brief's fourteen `facts[].rederive` commands
reproduced their claim exactly. The fourteenth did not, and re-deriving *why* turned up
a second, larger problem in a different decision of the same record.

Both are the same species: **`0102` asserts something about the machine that is not
true of the machine.** Neither is a drift — nothing moved between `f4c4a78` and
`1c1943e` — so neither would have been caught by comparing commits. They were caught by
running the commands and *reading the output* rather than counting it, which is the
discipline `0101` decision 3's own first draft had to learn (`test_the_requirement_-
schema_finally_has_a_consumer`) and which **F3** of this block's brief spells out in
capitals for exactly this reason.

**Both were put to the operator as gated questions** and both answers are transcribed
in decision 1 below. `0102` decision 3's own precedent applies: an answer that goes
against a recommendation is recorded with what it decided, not smoothed over.

---

## Decision 1 — the two gate answers, transcribed and binding

Put 2026-08-25 in the executing session, in plain language with the trade named on each
side, per the standing obligation on gated questions.

| # | Question | Answer |
|---|---|---|
| 1 | The auto-check switch is to be saved through helpers `0102` calls localStorage. They are sessionStorage, so the setting would be forgotten whenever the browser closes. Which was meant? | **"Survive a browser restart"** — the recommended option |
| 2 | `0102` asks the trace address to refuse three ways, the third being *the trace file was there and is now gone*. The machine cannot tell that apart from *the loop never ran*. What should the third refusal be? | **"Make the tool remember it wrote one"** — **against** the recommendation |

Answer 2 selected an option whose stated consequence was that the work *"would have to
become its own separate block"*, because `P13-H2`'s brief forbids
`backend/app/repair/**` by name and names an edit to it as a halt condition. **That is a
reassignment, not an acceptance**, and decision 4 below writes it where the obligation
now lives rather than leaving it in a transcript.

---

## Decision 2 — the fact `0102` decision 3 had wrong: `remember`/`recall` are **sessionStorage**

**`0102` decision 3 says the setting persists *"through the `remember`/`recall`
localStorage helpers the page already uses for the session token and the window size."*
Every clause of that sentence except the word `localStorage` is right, and the word
`localStorage` is the load-bearing one.**

Settled by one command, not by reading around it:

```
grep -n -e "sessionStorage" -e "localStorage" backend/app/ui/app.js
```

- `remember` (`app.js:502`) and `recall` (`app.js:515`) call
  `window.sessionStorage`. They are **sessionStorage** helpers.
- The two consumers `0102` names — `TOKEN_STORAGE_KEY` and `WINDOW_SIZE_STORAGE_KEY`
  (`app.js:113-114`) — are sessionStorage too, and the comment above them says so
  deliberately: *"sessionStorage, never localStorage: scoped to this tab, discarded when
  the tab closes, but surviving a reload."* `0039` decision 2 records that trade.
- The page's **only** localStorage pair is `rememberView` / `recallView`
  (`app.js:530`, `app.js:542`), on `GRAPH_VIEW_STORAGE_KEY`.

So the sentence names two mechanisms that are not the same mechanism, and the rest of
the decision says which one it meant. It contrasts this setting with `0042` decision 6's
scope control *"which opens on the backend's default every time: that one is
per-request and this one is **a standing preference about spending money**."* A
preference that is forgotten every time the browser closes is not standing.

**The precedent is already in the file and is exact.** The comment over
`GRAPH_VIEW_STORAGE_KEY` reads: *"The operator was asked about this setting specifically
and chose to have it survive a browser restart, which sessionStorage cannot do."* That
is the same question, asked of the same operator, answered the same way — decision 1's
answer 1 — about the one other standing preference this page has.

### So, binding on `P13-H2`

1. The auto-check preference rides **localStorage**, through a new
   `rememberAutoCheck` / `recallAutoCheck` pair modelled on `rememberView` /
   `recallView` **exactly**, on key `automationai.auto-check`.
2. **Two literals and nothing else** — the property the `GRAPH_VIEW_STORAGE_KEY`
   comment names as what makes such a key safe: *"The value written is one of exactly
   two literals, so this key physically cannot come to hold a credential, a path, or a
   node id."* That property is inherited here rather than re-argued.
3. **`0102` decision 3's failure direction is unchanged and is the reason a new pair is
   written rather than `recallView` being generalised**: anything that is not exactly
   the stored `off` literal means **on**. `recallView` fails to `false`; this must fail
   to *checking*. Two helpers with opposite failure directions must not be one helper
   with a flag, because the flag is then the thing a later reader gets wrong.
4. Everything else in `0102` decision 3 stands untouched — the check runs by default,
   the control is on the page and not an environment variable, it adds no address and
   no request field, and the page states the cost beside it.

**What this changes about behaviour:** an operator who turns automatic checking off
finds it still off tomorrow. Under the sentence as written they would have found it
back on, and paid a model call to discover that, once per browser session, forever.

---

## Decision 3 — the fact `0102` decision 2 had wrong: the third refusal cannot be made

**`0102` decision 2 asks for *"A `404` by code, three ways, following
`GET /verify/{job_id}/result` exactly: no such generation job; the job ran with the loop
off so no trace was ever written; the row names a trace that is no longer on disk."*
The third of those describes a state this machine cannot reach, and the words
"following ... exactly" are why.**

`GET /verify/{job_id}/result` can make its third refusal because **the row is a
witness**: `job.result_ref` proves a report was produced, so `report_path(job_id)`
returning `False` afterwards proves it was produced *and then lost*. Two observables,
three states.

The trace has no such witness, **by deliberate design, recorded at the time**.
`write_trace`'s docstring (`backend/app/repair/store.py:60`) is explicit:

> **No `result_ref` is returned**, and the difference from `write_report` is deliberate
> rather than an oversight. A `ref://` string is the thing a job row advertises, and
> this trace is not what the generation job produced — that row's `result_ref` names the
> `GeneratedCode` it has always named (`0097` decision 1). Returning a ref here would
> invite a caller to store it on a row, and the row would then advertise something no
> address resolves.

And `JobModel` (`backend/app/jobs.py:45-56`) carries exactly one reference field,
`result_ref`, which `generate_task` already spends on the `GeneratedCode`. So:

- **the loop never ran** ⇒ no trace file;
- **the trace was written and later lost** ⇒ no trace file.

One observable, two states, and no third thing to look at. `0102` decision 2's third
refusal is not merely hard to produce for the evidence — it is **unreachable**, which
makes declaring it the failure `0026` decision 8 named and `0027` decision 6's
`test_declared_error_codes_are_each_deliverable` exists to prevent: *a control that
exists in a document and not in the machine.* Coining a code for it would put that
failure inside the very block whose job is to close a producerless surface.

**Two candidate rescues were considered and both fail this block's own constraints.**
Reading `repair_enabled()` at request time answers whether the loop is on **now**, not
whether it was on when that job ran — a backend restarted with the variable flipped
would report confidently and wrongly, which is `DEF-34`'s display-that-lies and `0075`
decision 4's declined panel in one. Writing a per-job marker file adds a **sixth**
accumulating producer under `AUTOMATIONAI_DATA_DIR`, which `0087` decision 7 makes
halt-grade and which this block's **F12** and `E15` forbid outright.

### So, binding on `P13-H2`

**`GET /generate/{job_id}/repair` ships two refusals, both `404`, told apart by code
(`0032` decision 1):**

| Situation | Code | New? |
|---|---|---|
| No such generation job | `ERR_GENERATE_JOB_NOT_FOUND` | **Reused** |
| No trace is stored for this job | `ERR_REPAIR_TRACE_NOT_FOUND` | New |

**The first is reused and not coined**, on `0035` decision 5's rule as
`backend/app/routes/generate.py` already applies it to the diff and apply endpoints:
*"literally the same job lookup on the same job type raised from this same module, and
a client switching on the code should see what it already sees from
`/generate/{job_id}/result`."* This operation is the fourth member of that family and
inherits it. Only the situation peculiar to the trace gets a new value.

**The second is the ordinary case**, not an error. The loop is off unless
`AUTOMATIONAI_REPAIR_ENABLED` is set (**F11**, `0097` decision 6a), so almost every
reader meets this refusal first and the page must draw it as an ordinary state.
`0102` decision 2 already said so; `E2` already pins it; nothing about that moves.

**The `ERROR_HELP` census therefore moves 52 → 53, not 52 → 54.** The number is taken
from `test_ui_generate.py` and not counted by hand, in the order `P9-G`, `P13-A`,
`P13-F` and `P13-H` each used: the sentence goes into the table, the test is run and
reports the new total, and only then does the pin move.

### The limitation this leaves, stated rather than discovered later

A trace file that exists but does not parse, or parses and does not validate as a
`RepairTrace`, reaches the reader as a `500` from `unhandled_exception_handler` rather
than as a named refusal. **`backend/app/routes/requirements.py`'s own reasoning argues
against that** — it considered `500` for its unreadable case and declined it, because
`500` is *"the code the product emits when it did not see the failure coming"* and a
stored file that fails to validate is a refusal a module makes deliberately.

That reasoning is correct and is **not** applied here, for one reason only: gate answer
2 declined a coined code for the third refusal and chose to make the *lost-trace* case
real instead. Coining an unreadable-trace code anyway would answer a question the
operator was not asked and had visibly adjacent views on. **It is reassigned with the
rest**, in decision 4, and the two belong together — both are about what the trace
address may claim to know about a file it cannot fully see.

---

## Decision 4 — the reassignment, written where the obligation lives

Gate answer 2 wants the tool to record that it wrote a trace, so the *lost-trace*
refusal becomes real. **`P13-H2` may not build it**: `backend/app/repair/**` is on that
block's `forbidden` list and its brief names an edit to it as a halt condition —
*"Both are called and neither is this block's. A finding against either is recorded,
never fixed here."*

Writing the reassignment into `P13-H2`'s own evidence and stopping there would put the
obligation in the wrong place, which is a halt condition in its own right. So it becomes
a row.

**New row `P13-H3`**, `spec:-`, `dep:P13-H2`, lane L2. What it owes:

1. A witness that a trace was written for a job, designed under its own record — the
   two rejected here (`repair_enabled()` at request time; a sixth producer) are named so
   it does not re-walk them.
2. The third refusal `0102` decision 2 asked for, once that witness makes it reachable.
3. The unreadable-trace refusal decision 3 leaves open, settled with it.

**Ordering is free, and that is why `P13-H2` is not blocked on it.** `contracts/openapi.json`
contains **zero** `ERR_` strings — verified, `grep -c -e "ERR_" contracts/openapi.json`
answers `0` at exit 1 — because `ErrorEnvelope.code` is an unconstrained string with no
enum (`0030` decision 6) and the frozen contract pins *statuses* per operation, never
codes. So `P13-H3` adds its codes to an operation that already exists, on a `404` that
is already declared, with **no envelope opening at all**: a route edit, an `ERROR_HELP`
sentence and a census move. Had codes been frozen, this record would have had to order
the two blocks the other way.

`P13-L` is **not** re-pointed at `P13-H3`. `0081` decision 5's acceptance drill needs the
report and the trace *displayed*, which `P13-H2` delivers; it does not need the tool to
be able to distinguish a deleted trace from one that was never written.

---

## Decision 5 — `E15`'s row-count pin moves 116 → 117, amended and not weakened

`P13-H2`'s `E15` reads: *"PROGRESS.md gains this row's spec: fill and NOTHING ELSE — no
new row — and `board.ps1 -Check` PASSES at 116 rows."*

Decision 4 adds one. The pin moves to **117** and the reason is recorded here rather
than the criterion being quietly restated in the evidence — the form every census and
journey pin in this repository uses when it moves. The clause's purpose is intact: it
exists so a block does not scatter unrelated rows across the board, and one row created
by a gate answer to a question this block's own preconditions raised is the opposite of
that.

Two further notes on `E15`, both checked rather than assumed:

- **The `spec:` fill it asks for is already done**, at `1c1943e` — `P13-H2`'s row has
  read `spec:docs/plans/v2/P13-H2.md` since the authoring session. `E15`'s first clause
  is satisfied by a commit that predates this block, and the evidence says so rather
  than claiming this block did it.
- **The data-directory obligation line stays byte-unchanged.** This block still adds no
  producer (**F12**); `P13-H3` adds none either, since decision 3 rejected the marker
  file that would have.

---

## Consequences

- `0102` stands as the governing record for `P13-H2` in every other respect. Its
  decisions 1, 4 and 5 are untouched, and decisions 2 and 3 are untouched except on the
  two points of fact above.
- **A reader of `0102` alone will be wrong twice.** That is the cost of the
  never-edit-a-record rule and it is paid deliberately; the mitigation is that
  `P13-H2`'s evidence file cites this record beside `0102` wherever either of the two
  points is exercised.
- The page gains a second localStorage key. That is two of them now, both two-literal,
  both standing preferences the operator was asked about by name.
- **The species of error is worth naming once**, because this is the second block in two
  sessions to hit it: `0102` decision 5 recorded that `P13-H`'s drill found a coined
  error code reaching the reader doubled through `explainCode`, a fact **no unit test
  could see**. Both of these are the same shape — a record asserting something about the
  machine that no gate in this repository checks. `facts[].rederive` is the control that
  caught both, and it only worked because the commands were **run and read**, not run
  and counted. **F3** of this block's brief says so in capitals; it was right to.

## What this record does NOT decide

- It does not design `P13-H3`'s witness. That is `P13-H3`'s own record, and decision 4
  deliberately names only the two candidates that are already ruled out.
- It does not reopen whether the check should run by default. `0102` decision 3's answer
  stands; only where the opt-out is stored moves.
- It does not touch `backend/app/repair/**` or `backend/app/verification/**`, and
  nothing in it authorises `P13-H2` to.
- It does not give `/repair` a body or a result path. `0097` decision 1 declined them and
  `0102` decision 2 declined them again by name; this record makes that a third refusal
  to reverse them quietly.
