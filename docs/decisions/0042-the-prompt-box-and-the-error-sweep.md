# 0042 — P3-C: the prompt box, and every refusal turned into a sentence (SWEEP-A)

- **Status:** Accepted
- **Date:** 2026-08-15
- **Block:** `P3-C` (`PROGRESS.md:110`), lane `L2`, `dep:P3-B,P2-F,P2-G` (all `done`).
  Brief: `docs/plans/v1-slice/P3-C.md` @ `2ac5bcd`.
- **Model:** Opus 5. `V1_SLICE_MASTER_PLAN.md:899` routes L2 UI work to Sonnet, reason
  *"Mechanical, against a frozen envelope"*. The brief recorded that reason as **half true**
  here — against a frozen envelope yes, and this block changes none of it, but mechanical
  no: thirty-two error sentences had to be *written*, each naming what the reader should
  actually do, and the scope control had to be described truthfully rather than plausibly.
  The operator chose Opus at the authoring gate and again at this execution session's
  `run-block` §1.2 gate.
- **Decided by:** the user. The four substantive questions (Q1–Q4 below) were put during the
  **authoring** session on 2026-08-15 and answered there, on the `P2-G`/`0038` and
  `P3-B2`/`0041` pattern; the brief required this session to transcribe them here and **not**
  re-ask them, and it did not. The per-session gate questions — helper agents (answered
  *"Fully solo"*, the twenty-first consecutive time) and model (answered *"stay on Opus"*) —
  were put at this session's gate. The `OBSERVED:` designation was conferred by the brief
  (`run-block` §6) with its artifacts enumerated, so it was not re-put.
- **Scope:** `docs/decisions/` (this file), `backend/app/ui/index.html`,
  `backend/app/ui/app.js`, `backend/tests/test_ui_generate.py` (new), `PROGRESS.md`
  (candidate rows only), and `docs/verification/evidence/m2-p3c-journey.txt`,
  `p3c-backend.txt`, `p3c-readback.txt`.
  **`contracts/openapi.json` and `contracts/schemas/**` untouched** — this block adds no
  HTTP path and changes no envelope; the brief made opening either one the halt signal, and
  neither was opened. Lane `L1` (`backend/app/graph/**`, `backend/app/routes/ingest.py`)
  **untouched** — the census *reads* every module under `backend/app/`, and reading is not
  writing. `backend/app/routes/generate.py` and `backend/app/llm/**` **untouched**: the
  backend half of this journey is `P2-D`/`P2-E`/`P2-F`'s and is finished. `frontend/**`
  untouched (`0018`).
- **Amends:** nothing. `refusalMessage`'s HTTP-status dispatch (`app.js`, built at `0040`)
  is **replaced** by decision 2, which is a change to this page's internals and to no
  published surface.
- **Closes:** `DEF-12` (`MILESTONE_2_MASTER_OUTLINE.md` §1.3) — the registered defect that
  the page has no general mapping from `ErrorEnvelope.code` to a human sentence.
- **Related:** `0033` decision 3 and `0040` decision 6 (the precedent for creating a row into
  this board by record), `0038` decision 1 (the apply file-list echo, which is why the diff
  went to `P3-C2` with Apply), `0035` decision 3 (the diff route recovers the project from
  the submitted request payload — decision 5 below), `0032` decisions 1–3 (the generation
  envelope and the provider variables), `0031` decision 5 (the untrusted-content declaration
  that `GenerateRequest` has no `instructions` field to displace), `0029` decisions 1, 3 and
  4 (credential resolution, the CLI resolved by name, nothing configured at import),
  `0039` (the token, the storage, the served-page pins), `0023` (what it costs when a
  session believes in a control that was never implemented — decision 3 below is the
  answer), `0019` (why nothing pushes), `run-block` §6 (the `OBSERVED:` designation).

## Context

`P3-C` is the fourth section of the local page: type a request, choose how much of the
project the model is shown, submit it, watch the job's four real progress phases, and read
the answer. It also lands **SWEEP-A**, the mapping from every `ErrorEnvelope.code` the
backend can emit to a sentence a human can act on.

Everything it calls is already frozen — `POST /generate`, `GET /generate/{job_id}/result`
and `GET /jobs/{job_id}` are all declared in `contracts/openapi.json`, which holds **19
paths carrying 20 operations** (`/settings` declares both `get` and `post`). The brief and
`PROGRESS.md` both say "20 paths"; that figure was the operation count, and the correction
is recorded here rather than left to be re-derived. Nothing about it changes the substance:
all three calls are declared and none of them changes.

So this block does not halt by construction, and it did not. It nonetheless takes a record,
because four of the things it settles outlive it: a row is created into the board, a
defect's answer becomes the rule every later pane follows, a cross-block invariant is
established that `P3-C2` cannot recover if it is broken here, and a control is asserted to
exist — which `0023` is the standing reminder to actually implement.

## The operator's questions, verbatim

Put during the authoring session on 2026-08-15 and answered there. Transcribed, not re-asked.

### Q1 — the size split

> *"P3-C is about 3x the size of the last block that fit in one session. How should it be
> split?"*

**Answered: two rows — ask, then review-and-apply.** `P3-C` is the prompt box, the answer
and SWEEP-A; `P3-C2` is the diff view and Apply.

### Q2 — how a generation is actually run while building

> *"To build and prove this, the tool has to actually ask an AI for code. How should that
> happen during the work?"*

**Answered: local stand-in only.** No real model call, no network, no cost, nothing leaving
the machine, and an answer identical on every run so the recorded evidence is reproducible
by someone else. The Claude CLI *is* installed on this machine and a real run was offered
and declined.

### Q3 — how much of the project the model is shown

> *"When you ask for a change, how much of your project should the AI be shown?"*

**Answered: default to "what I selected plus what it connects to", and build the other
scopes into the page as a control the user can change.** The answer carried a false premise
which was corrected back to the operator before the brief was written — see decision 6.

### Q4 — telling the user their code is sent to a provider

> *"Should the prompt box tell you that generating sends your code to the AI provider?"*

**Answered: one line naming where it goes.** The larger option — wiring
`POST /context/preview` so the exact outgoing text can be inspected first — was offered and
declined as beyond this row's scope, and promoted to a candidate row instead.

## Decisions

### 1. The `P3-C` / `P3-C2` split is ratified, and `P4-A` re-points

`P3-C2` is a real row on this board, created by Q1's answer and ratified here on `0033`
decision 3's and `0040` decision 6's precedent. It owns the diff view, the Apply button, the
explicit confirmation and the applied-result rendering. `P4-A`'s `dep:` moved from `P3-C` to
`P3-C2` in the same commit as the brief, because the clean-clone rehearsal clicks the
*whole* journey and Apply is the half that moved.

The seam is **not** "put the dangerous half last for its own sake". The server-side safety
check on apply is the file-list echo (`0038` decision 1): the caller sends back
`GeneratedDiff.containers[].file` exactly as it was shown, and the server refuses on any
difference. **The display and the lock built from it are one mechanism**, so one session
owns both halves — which is why the diff went forward with Apply rather than staying behind
with the read-only journey.

`P3-C` ships **no** Apply control and **no** diff pane, not even disabled ones. A greyed-out
Apply that cannot work invites the click this block cannot honour and puts an apply
affordance on the page one block before the machine-checkable gate behind it is wired.

### 2. SWEEP-A dispatches on `ErrorEnvelope.code`; HTTP status is only the fallback

Before this block the page branched on the HTTP **status** — `401`, `422`, otherwise pass
the envelope's own `message` through — in one 15-line helper with six call sites, plus one
bespoke `400` branch on the ingest path. Status is the wrong key: `GET /generate/{job_id}/result`
answers `404` for three distinguishable situations that are separated by code and not by
status (`generate.py:390-399`, `0032` decision 1), and five `ERR_APPLY_*` codes share a
single `404` for the same reason.

The rule, which every later pane follows:

1. Read `code` from the envelope. If the table has an entry, the message is
   **the backend's own words, then the page's sentence** — what happened, then what to do
   about it. The backend's messages are phrases rather than sentences, so each half is
   passed through `sentence()` before being joined (the defect `P3-B` observed and fixed).
2. If the envelope carries no code, or a code the table does not know, fall back to the
   old status dispatch and finally to the envelope's `message`. An unknown code is a
   *newer backend than this page*, and the page must still say something useful.

The page's own sentence is **added to** the backend's, never substituted for it. That is
what discharges the brief's requirement that every message the page produced before this
block survives at least as informative. The two named explicitly — the ingest `400`
configuration wording and the token wording — are entries in the table and were checked by
hand against their predecessors as well as by the pins in decision 3.

### 3. The table is pinned complete in **both** directions, by a census written in Python

`backend/tests/test_ui_generate.py` derives the set of `ERR_` codes from the text of every
module under `backend/app/`, extracts the table's keys from the text of `app.js`, and
asserts the two sets are **equal**. Two directions, because each catches a different
failure: a code with no sentence is a refusal that reaches the user raw, and a sentence with
no code is a message that can never appear — dead text that reads like coverage.

The census count at this block is **32**, re-derived at execution and equal to the brief's
figure.

The census runs **in Python, inside the test, never through a shell**. PowerShell 5.1
mangles an embedded double quote in a native command's argument, which returns a silent
zero-count for exactly this pattern and already cost `P1-B` a deleted evidence file
(`CLAUDE.md`, Platform facts).

`0023` is why this decision exists in this form. That record deleted a requirement the
master plan had specified and the script never implemented, because the harm was a session
believing a control existed. A table asserted complete with nothing checking it would be the
same failure; the census is the control, and it is written before the table it checks.

### 4. The sweep is reachable from a **job row**, not only from an HTTP response

A generation fails asynchronously, and `GenerateFailure` (`generate.py:191-202`) exists
precisely so `executor.py` writes the real code into `JobModel.error` rather than a blanket
`ERR_JOB_FAILED` — its own docstring names the case: *an endpoint that is down versus a
model that answers badly* must not arrive as the same opaque code. `JobModel.error` carries
the envelope shape or `null` (`jobs.py:56`).

So the terminal-state message reads `job.error.code` through the **same** table as an HTTP
refusal. This is the one asymmetry in the sweep and it is pinned separately: without it, the
three most likely first-run failures — nothing configured, endpoint unreachable, model
answered badly — would all reach the user as "the generation ended as failed".

### 5. Every generation carries `project`, and this is a cross-block invariant

`GenerateRequest.project` is optional and is *ignored for context selection whenever
`node_ids` is given* (`generate.py:172-174`), so it reads as discardable. It is not.
`read_generated_diff` recovers the project from **the submitted request payload** and
nowhere else — neither the job row nor the stored answer carries it (`generate.py:452-468`,
`0035` decision 3), and an unscoped fallback is not available because `GraphQuery.projects =
()` means *every* project.

A generation submitted without `project` therefore succeeds, returns a perfectly good
answer, and can **never** be diffed or applied: `404 ERR_DIFF_NO_PROJECT`, permanently, with
no repair but running the generation again. Nothing `P3-C` itself can see is broken by
omitting it, which is what makes it the single easiest thing in the block to get wrong.

The page sends `project` on every generation, taken from the same `#project-path` field
section 2 uses, and a test asserts it. **`P3-C2` depends on this and cannot recover it.**

### 6. The scope control offers exactly the three scopes the backend can honour

Q3's answer as put carried a false premise: it implied a scope meaning *only the thing I
selected, nothing else*. That does not exist. `SelectionStrategy` **orders the candidate
pool; it does not restrict it**. With `node_ids` non-empty the pool is always the seeds
*plus their depth-1 neighbours* — `store.subgraph(seed_ids=node_ids, depth=NEIGHBOUR_DEPTH)`
with `NEIGHBOUR_DEPTH = 1` (`context/sources.py:218-222`, `:41`). The strategy decides only
the order in which the budget is spent, and the budget then excludes the tail.

The correction was put back to the operator at authoring rather than the nearest buildable
thing being built quietly. The three scopes that are real, and the words the page uses:

| Page choice | Request sent | What it honestly means |
|---|---|---|
| **Around my selection** (default) | `node_ids=[selected]`, `strategy=connected` | the selected unit and what it connects to, most-connected first |
| **My selection first** | `node_ids=[selected]`, `strategy=selected` | the same code is eligible, but what you clicked is guaranteed into the budget and the neighbours fill what is left |
| **The whole project** | `node_ids=[]`, `project=<path>`, `strategy=connected` | every unit in the project, most-connected first, trimmed to the budget |

**"Only what I selected" must not appear as a label on this page or any later one.** A label
that promises a narrower scope than the request delivers is a privacy claim the product
cannot keep.

The first two require a selection in section 3. When none has been made the page **refuses
before sending** and says which control to use, rather than degrading silently to the whole
project — the same request under a label that no longer describes it.

The choice does not persist across loads. A remembered "whole project" would silently spend
a much larger budget on the next request, and the page's two storages are already awaiting
reconciliation under an open candidate; a fourth key makes that harder.

### 7. The provider notice names the **default** and the variable, never a live value

`AUTOMATIONAI_LLM_PROVIDER` is server-side and the page cannot read it; `GET /settings` is a
17-line stub that persists nothing. A line claiming to know which provider is live would
therefore be a guess presented as a fact, on the one surface where the user is deciding
whether to send their employer's code to a third party.

The notice names the default (`anthropic_cli`, the separately installed Claude CLI —
`generate.py:147`), states plainly that the selected code is sent to it, and names the
variable that changes it. The wording was decidable in flight; the honesty of it was not.

## Consequences

- **`DEF-12` closes here**, whole. All 32 sentences land in this block even though the five
  `ERR_APPLY_*` entries cannot be provoked from the page until `P3-C2` wires the button.
  One defect, one place: splitting a lookup table across two blocks would leave the register
  half-satisfied and the second half easy to forget.
- **`P3-C2` inherits three things from here** and should not re-derive them: the table
  (already carrying all five apply sentences), the invariant in decision 5, and the local
  stand-in, whose canned answer names a `member_path` inside `testdata/project` for exactly
  that reason. The stand-in is a **scratchpad file and is not committed**; its complete
  source is in `docs/verification/evidence/m2-p3c-journey.txt`, which is what makes the run
  reproducible.
- **No real model was called while building this block**, per Q2. The evidence says so in
  the same breath as its `OBSERVED:` lines. What follows is a real limitation and is stated
  rather than left to be inferred: the *model's own wording* — how a real provider phrases a
  summary, a rationale, or a refusal — has never been rendered by this page. Only the
  stand-in's canned answer has. The answer view is proven against the *shape* the contract
  guarantees, not against the prose a live model produces.
- **The page still cannot show what actually leaves the machine.** Q4's larger option was
  declined; `POST /context/preview` is declared, `0032` decision 3 gave it the ability to
  report the actual outgoing text, and nothing calls it. That is an open candidate row and
  it carries a warning for whoever builds it (`0030` decision 1, `0033` decision 6).
- **A new backend code with no sentence now fails a test rather than reaching a user raw.**
  Any block adding an `ERR_` code adds its sentence in the same commit. That is a real
  standing cost on every later block and it is the point.
- **The poller is now shared.** `pollJob` was hardwired to the ingest pane; it is
  parameterised rather than copied, because a second 55-line poller is two places for one
  bug to live. The ingest pins in `test_ui_workspace.py` pass unchanged.

## Alternatives considered

- **Keep dispatching on HTTP status and add codes only where status is ambiguous.** Smaller
  diff, and it would have looked complete. Rejected: it leaves no control that can tell
  whether a code has a sentence, which is precisely the shape `0023` records the cost of.
- **Replace the backend's message with the page's sentence.** Cleaner text on screen.
  Rejected: the backend's message is the only carrier of the *specific* fact — which path,
  which file, which variable — and the page's table cannot hold 32 specifics.
- **Ship SWEEP-A's five `ERR_APPLY_*` entries with `P3-C2`, where they can be provoked.**
  Rejected: `DEF-12` is one defect and closes in one place.
- **Offer a fourth scope labelled "only what I selected", implemented as `strategy=selected`
  with a narrow budget.** Rejected as dishonest: the neighbours are still eligible and would
  still be sent. See decision 6.
- **Persist the scope choice alongside the graph-view setting.** Rejected: see decision 6's
  last paragraph.
