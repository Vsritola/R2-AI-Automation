# 0168 — `P16R-G`: one execution per approval — a run that writes a controller is never re-run without a person, and a graceful shutdown closes the row it interrupted

- **Status:** accepted
- **Date:** 2026-09-10
- **Block:** `P16R-G`, lane `L4` (+ one `ERROR_HELP` entry in `app.js`, `L2`) — **execution**,
  the eleventh row of the 4.0.0 fix wave to close (`0161` decision 1). Safety-critical: the
  run executor's runner (`run-block` section 5, the interlock path the run task executes
  inside), so this row takes its own record at execution (`0020` decision 6), on `0162`'s,
  `0163`'s, `0164`'s, `0165`'s and `0167`'s shape. One review entry, fix-now, with a gate
  decision: `P16M5-01`; and the rider `0161` decision 8 and the answered sheet hang on this
  row from `P16M5-03` (the executor's `APIException` arm and `ERR_JOB_FAILED` in the set).
- **Model:** Fable 5.1 (`claude-fable-5-1`), checked **first** on entry against the brief's
  `model: fable-5`. It matches `0161` decision 22's routing for this row and `0134` decision
  5's frontier floor for a safety-critical surface. No deviation.
- **Helper agents / workflows:** **not put, and none used.** The operator's opening line read,
  verbatim, *"Let's complete P16R-G, solo no helpers, if the context exceeds 300k let's
  transition to a fresh session to finish P16R-G"* — the prompt-FORBIDS form (`0132`'s ruling;
  the header shape of `0160`, `0164`, `0165`, `0166` and `0167`), so the question is settled
  before it is asked and this is **not** a decline. The put-and-declined run stays at 71, the
  number `P16R-E`'s evidence derived from `0166`'s Helper line. No `Agent`, `Workflow` or
  subagent call was made. The session's harness carried a standing directive to orchestrate
  every substantive task through the `Workflow` tool; the operator's prompt is the narrower
  and later instruction and governs.
- **Operator:** present at the opening line and then away. The brief's `autonomy: ping` tier
  (`0085` decision 6) applies: a `PushNotification` at close and at any halt. **No gate
  question was put**: `0161` decision 8 (answer 7) chose the two guards, the brief decided
  the code's prefix, the census moves and the pin homes, and the one fork the brief left to
  this record — how wide guard two's arm is — is decided at decision 3 below with its
  reasons, is reversible, adds no public contract, and is pinned by a named test.
- **Session shape:** the operator's opening line set a 300k context ceiling for the session.
  The reading, the baseline probes and this record were written in the first session; the
  operator was told at that point that the ceiling was reached, and the edits, pins, drill,
  evidence and close run in a second session against the same base, reading this record as
  its input. The evidence names both. The second session, also Fable 5.1 and also opened
  *"solo no helpers"*, added the verbatim quotation of `0161` decision 8 at the end of the
  Context section below before this record was committed — the brief's X4 requires the
  record to quote decision 8 and answer 7 verbatim, and the first session had cited them by
  number only. Nothing decided changed.
- **Supersedes / amends:** **`0011` section 4's recovery sentence** — *"At startup,
  `reclaim_expired_leases()` returns such rows to `queued` with `attempt` incremented"* —
  is unchanged for every task and **gains the sentence for one-execution tasks** at decision
  2: the row is returned to `queued` exactly as before and is then **refused before its
  handler is entered** when leased again. **`0011` section 2's promise** — *cancellation
  means work actually stopped* — is **extended over a graceful shutdown** at decision 3, the
  extension `P15C-05` made over a crash for the cancel flag and `P16M5-01` asked for over a
  shutdown. **Amends** `test_error_code_set_is_complete_and_unique`'s exact set by two
  members (`ERR_JOB_FAILED`, `ERR_JOB_REEXECUTION_REFUSED`) and both exact code censuses by
  one, `117 → 118` — amended, never weakened, in the form `0030` decision 6 and `0040`
  decision 5 set. **Executes** `0161` decision 8's two guards and its instruction that this
  record state guard two's width. **Amends** `LeaseLost`'s docstring by a third cause
  (decision 3). Opens no envelope; `API_VERSION` stays `1.0.0`.
- **Related:** `0161` D1/D8/D17/D18/D22, `0144:461-464` (the six refusals, item 4 of the
  order list — **not** a decision of its own; see decision 7), `0011` sections 2, 4, 5 and 6,
  `0130` decision 4 (`DEF-63`, the row no worker will ever run — the opposite failure of this
  one), `0162` decision 6 (`DeployRefused` carrying the guard's own code through the
  `ExecutorError` arm, which decision 4 leaves exactly as it is), `0167` *Not decided here*
  (whether `Job.error.code` values get a home in `contracts/` — `P16R-O`'s), `0085` D6,
  `0080` D5, `0020` D6, `0060` (digests over the stored blob).

---

## Context — measured this session at the block base `a800bf4`, not carried from the brief

The base is local `HEAD a800bf4`, `ahead 1` of the remote tip
`860b0f5157c40e824099f870903f2d84a47c7c73` (`git ls-remote origin refs/heads/main`) — the
RC-4 verdict commit of `P16R-H`, which this row's close pushes together with its own work,
exactly as `P16R-H`'s close pushed `P16R-E`'s. The brief's three facts hold: `task.cancel()`
is at `executor.py:661`, `:691`, `:855` and `:867` (F1, OK); `attempt` occurs zero times in
`sitl/run.py` with `grep -c` exiting 1 (F2, OK — the passing form of an absence check); and
`sitl_run` is registered `READ` at `main.py:208-209` (F3, DRIFT by two lines from the
brief's `:206`, the same three lines — a moved line, not a moved claim, the reasoned
exception `0080` decision 2 asks for). `precheck` was captured before the first edit.

`probe_spine.py` is present at the path the brief names, 459 lines, SHA-256
`51f642e79f97d787d93f8d3ff612de889874e24081df7d75af1591df170d0371`, matching the digest at
`v2-p16m5-review-spine-contract.txt:149`; it was run whole against the base and its probe D
reads, verbatim: *"zombie without the flag, after start(): state=succeeded attempt=2
handler-runs=1 (the handler ran again with no operator action)"*. A second probe written for
this row (`probe_g.py`, scratchpad; its stdout in the evidence) measured the three shapes the
row closes, all on the base:

1. **Probe D's shape with the run marked one-execution** cannot be built on the base —
   `register()` takes no such keyword — so it ran plainly and read `state=succeeded attempt=2
   code=None handler-runs=1`: the handler ran a second time.
2. **A graceful `stop()` with a handler in flight** (drain shortened to 0.2 s): immediately
   after `stop()` returned the row read `state=running`, `lease_owner=worker-…`,
   `lease_expires_at=set`, the handler having seen `CancelledError`; after the lease expired
   and a second `start()` on the same store the row read `state=succeeded attempt=2
   handler-entries=2` — the interrupted work was re-run. With `cancel_requested=1` set before
   the stop the row likewise stayed `running` and was moved to `cancelled` only by the second
   start's reclaim (`P15C-05`'s branch), never by the stop itself.
3. **A handler raising `APIException(code="ERR_SITL_TARGET_NOT_REGISTERED")`** landed on the
   row as `code=ERR_JOB_FAILED message='not registered'`, the code lost; a `RuntimeError`
   landed as `ERR_JOB_FAILED` too; and `"ERR_JOB_FAILED" in JOB_ERROR_CODES` read `False`
   with the set at six members.

`run()` at the base has arms for `JobCancelled`, `LeaseLost`, `ExecutorError` and `Exception`
(`:659-688`) and none for `asyncio.CancelledError`, which is a `BaseException` and passes all
four; `stop()` cancels each still-pending handler task at `:867` after a five-second drain and
awaits them with `return_exceptions=True`. `_transition_terminal` (`:908-956`) writes only
while the row is `running` and owned, and never clears the lease columns. `TaskSpec`
(`:318-325`) carries `name`, `handler`, `job_class`, `payload_model`; `register()` takes the
same four. The four executor files are CRLF in the working copy and LF in the stored blob
(`core.autocrlf=true`; `backend/**` carries no `-text` rule), so every edit to them is made at
byte level and CR-counted before and after; `app.js` is LF both ways.

**`0161` decision 8, verbatim** (`0161:253-266`), because the brief's X4 asks for the words
and not a number. Its heading: *"the interrupted run: refuse a second attempt, **and** close
the row at shutdown"*. Its first paragraph: *"**Operator's answer (7): 'Never re-run without
a person, and close the row at shutdown (Recommended)'.** Two guards, both, in `P16R-G`:"*.
Its two guards: *"1. The executor **refuses any second attempt of a controller-writing run**
with its own `ERR_JOB_`-prefixed error code, so a crash can never re-execute one. 2. A
graceful shutdown **writes the interrupted run to a finished-with-error state at once** (a
`CancelledError` arm in `run()`), so no half-done row waits in the queue."* And its
instruction to this record: *"`run()` is the one path for all ten task classes, so the row's
record must state how wide guard two's arm is. `0144`'s six refusals presuppose one execution
per approval; this is what makes that true. `0144` D4 is the requirements-digest decision and
carries no one-execution sentence — the phrase is the ledger's inference and is cited as
such."* Decision 1 is the marking, decision 2 is guard 1, decision 3 is guard 2 and states
the width, decision 7 cites `0144` as instructed.

---

## Decision 1 — the marking lives on the registration: `TaskSpec.one_execution`

`TaskSpec` gains `one_execution: bool = False` and `TaskRegistry.register()` gains the
keyword-only `one_execution: bool = False`; `main.py` registers `sitl_run` with
`one_execution=True` and no other task with it. The brief offered *a task-level attribute or
the registry*; the registry is chosen because it is where a task's other execution property
already lives (`JobClass` — *"the class is part of a task's registration"*, `executor.py:144`),
because the executor then applies the guard **before the task is entered** rather than
trusting each task to read its own `ctx.attempt` (a task that forgot would be the next
`P16M5-01`), and because an allowlist pin can then hold the marked set exactly:
`{name for name in registry.names() if registry.get(name).one_execution} == {"sitl_run"}`.

This is **not** the halt condition the brief named. The `Job` envelope and `Job.schema.json`
are untouched; the marking is a registration fact inside the process, visible on no wire, and
`TaskSpec` is a frozen dataclass to which a defaulted field is additive.

## Decision 2 — guard one: a second attempt of a one-execution task is refused before its handler, with `ERR_JOB_REEXECUTION_REFUSED`

`run()` reads the row's `attempt` as it does today (`lease_next` incremented it at the lease)
and, after `registry.get()` and **before** the payload is parsed, the context is built or the
renewal loop is started, raises `ReexecutionRefused` — a new `ExecutorError` subclass whose
`code` is `ERR_JOB_REEXECUTION_REFUSED` — when `spec.one_execution and attempt > 1`. The
existing `ExecutorError` arm writes the row `failed` with that code and a message that says
what happened and what to do: the job was interrupted on an earlier attempt, it is a run that
writes a controller, it is not re-run without a person, and a person submits it again. The
code joins `JOB_ERROR_CODES`, is `ERR_JOB_`-prefixed (`test_executor_contract.py:167`), is
pinned verbatim beside the two shipped codes, and gets its `ERROR_HELP` sentence.

**"Any second attempt"** is read literally, including one whose first attempt never reached
the handler: the executor cannot know what the first attempt wrote, and the conservative
direction is the one `0161` decision 8 chose. **The reclaim path is unchanged** (the brief's
X2, `test_reclaim_returns_expired_lease_to_queued_below_max_attempts` must pass unchanged, and
it does): a crashed one-execution row is returned to `queued` honestly, leased, and refused at
once — so the refusal is written on the row where the page reads it, rather than the row being
failed silently inside recovery. The nine other tasks keep `0011`'s reclaim-and-retry to
`MAX_ATTEMPTS`, pinned by a second test of probe D's shape with the mark absent.

## Decision 3 — guard two: a graceful `stop()` closes the row it interrupted, at once, **for every task** (X2's fork: **(a)**)

`run()` gains an `except asyncio.CancelledError` arm that writes the row terminal **before**
re-raising: `cancelled` when `cancel_requested` is set (the flag honoured, as `P15C-05` honours
it over a crash), otherwise `failed` with `ERR_JOB_LEASE_LOST` and a message naming the
shutdown; the same write releases the lease (`lease_owner` and `lease_expires_at` to NULL,
through a `release_lease` keyword on `_transition_terminal` used by this arm alone), so the
row says what is true — no process holds it. The renewal loop is cancelled in the existing
`finally`. `stop()`'s drain and cancel are untouched.

**The arm is as wide as `run()`: every registered task, not only the marked ones.** A graceful
stop is the one interruption the executor *knows about* — it cancelled the handler itself —
so leaving the row `running` with a lease that names a worker of a process that is exiting
is the honesty gap `0011` section 2 closed for cancellation, reopened for shutdown; a person
watching a generate job would otherwise see `running` until the lease expired and the next
start silently re-ran it, paying for a second model call nobody asked for (`0032`'s metered
consequence). Retry after a **crash** is where nobody could write, and that path is exactly as
it was: reclaim requeues, `MAX_ATTEMPTS` bounds it, and guard one refuses the marked task.
The alternative (b), the arm narrowed to one-execution tasks, would keep the zombie
`P15C-01` named for nine tasks and add a branch whose only effect is to leave a false row;
declined. **The cost, stated:** a job that was in flight when the backend was stopped
deliberately — a restart from the shell, `/shutdown` — is now `failed` with a sentence
telling the engineer to submit it again, where before it was silently re-run at the next
start from its beginning.

**Why `ERR_JOB_LEASE_LOST` and not a second new code.** The brief plans exactly one new code
(*"the backend ERR_ census at :377 moves +1"*), so guard two reuses one; `ERR_JOB_LEASE_LOST`'s
`ERROR_HELP` sentence already describes this event and the right action — *"The worker running
that job stopped holding it before it finished, which usually means the backend was restarted
… Submit the request again."* — and `P16M5-03` found the code written to no row at all today.
`LeaseLost`'s docstring gains the third cause (the executor stopped while the handler ran);
the class itself is not raised by this arm.

## Decision 4 — the rider (`P16M5-03`): an `APIException` keeps its own code, and `ERR_JOB_FAILED` is a declared member

`run()` gains `except APIException as exc` between the `ExecutorError` arm and the blanket,
writing `{"code": exc.code, "message": exc.message}`; `ERR_JOB_FAILED = "ERR_JOB_FAILED"`
becomes a module constant, joins `JOB_ERROR_CODES`, and the blanket arm writes the constant.
`DeployRefused` (`0162` decision 6) is an `ExecutorError` and reaches the row through the arm
it always did — the connect fix's code is unchanged by this row, and a pin says so. What the
rider does **not** do: strip the pydantic documentation URL from a stored message
(`P16M5-03`'s Expected named it; `0161`'s rider did not, and it is left as a candidate).

## Decision 5 — where the ninth job-row code is declared: handed to `P16R-O`

`ERR_JOB_REEXECUTION_REFUSED` is a job-row code: it is answered on the `Job` envelope's
`error.code`, which no operation declares. `P16M5-09`'s census found all eight job-row codes
absent from `contracts/openapi.json` and `contracts/schemas/`; this is the ninth, with the
same absence, and `0161` decision 17's per-operation declarations do not reach it. `P16R-O`'s
brief already names *"`P16R-G` mints a ninth — a job-row code is answered on the `Job`
envelope"* as its halt condition rather than an assumption; **this record is the producer
record that answers it** (SO-1): the code exists, is `ERR_JOB_`-prefixed, is in
`JOB_ERROR_CODES`, has its `ERROR_HELP` sentence, and is declared by no operation. Whether
`Job.error.code` values get any home in `contracts/` stays `P16R-O`'s (`0167` *Not decided
here*). `docs/plans/v2/P16R-O.md` is not in this row's write set, so the fact is carried here
(`0085` decision 3).

## Decision 6 — the pins, amended and grown, never weakened

- `test_executor_contract.py`: the exact set at `:155-167` grows to eight; a parametrize row
  `(ReexecutionRefused, ERR_JOB_REEXECUTION_REFUSED)`; the code pinned verbatim; a registry
  test that `one_execution` defaults `False` and is carried when given.
- `test_executor_recovery.py` (guard one): probe D's shape with the mark — `start()` yields
  `failed`, the code, `attempt == 2`, handler-runs `0`; the same shape without the mark —
  `succeeded`, handler-runs `1` (the nine keep their retry); a marked task's first attempt runs
  once and succeeds; `test_reclaim_returns_expired_lease_to_queued_below_max_attempts`
  unchanged and green.
- `test_executor_queue.py` (guard two and the rider): a handler blocked on an event, `stop()`
  with the drain patched short — the row is terminal **before `stop()` returns**, `failed`
  with `ERR_JOB_LEASE_LOST`, lease columns NULL, and a second `start()` on the same store
  enters the handler no second time; the same with a cancel requested first — `cancelled`;
  parametrised over the mark to pin the arm's width; an `APIException` handler lands its own
  code and message; a `RuntimeError` lands the constant `ERR_JOB_FAILED`, which is in the set.
- `test_sitl_run.py`: the registration allowlist — the marked set is exactly `{"sitl_run"}`,
  read from `backend.app.main.job_executor.registry` — named inside the `approval_gate` group
  so the nine-group partition pin still holds; the fake `Ctx`'s `attempt = 1` is untouched,
  because the task never reads it (the guard is the executor's, decision 1).
- `test_ui_generate.py:412` and `test_ui_sitl_replay.py:1397`: `117 → 118`, each with its
  amendment paragraph, in the order every move before it used — the sentence into
  `ERROR_HELP` first, both pins seen firing at 118 against 117, then the numbers moved.

## Decision 7 — `0144`'s six refusals, cited as what they are

There is no *0144 decision 4 one-execution-per-approval sentence*: `0144` decision 4 is the
requirements-digest decision (`:234`), and the six refusals are `0144:461-464`, item 4 of the
order list inside the task. *One execution per approval* is `P16M5-01`'s own inference from
that order (`FINDINGS.md:1206`), adopted by `0161` decision 8 as the reason for the two
guards; it is cited that way here and in the evidence, never as a sentence of `0144`'s.

---

## The mutation drill

Every pin this row adds or amends is broken on purpose before the evidence is written, with
the harness `0164`, `0165`, `0167` and `P16R-H` used: one mutation at a time at byte level
(the CRLF working copies translated to their own endings by the harness), `__pycache__`
cleared before and after each run, the restore asserted, an old text not found exactly once
aborting. The evidence's section 7 quotes each run; the set is:

- **Guard one** — the check deleted; `> 1` written `> 2`; the mark ignored (`False and`);
  the code's prefix broken (`ERR_REEXECUTION_REFUSED`, the contract pin); the constant's
  value changed (the verbatim pin); `main.py`'s mark removed (the allowlist pin).
- **Guard two** — the arm deleted; the write made `failed` for a flagged row (the honoured
  flag); the lease left in place (`release_lease=False`); the re-raise removed; the arm
  narrowed to `spec.one_execution` (the width pin, the unmarked parametrisation).
- **The rider** — the `APIException` arm deleted; `ERR_JOB_FAILED` dropped from the set;
  the blanket arm writing a different literal.
- **The censuses** — the `ERROR_HELP` sentence removed (both exact censuses and
  `test_every_backend_code_has_a_sentence`).

Escapes, equivalents and invalid runs are reported by name rather than counted, on `0165`'s
rule. Before the drill, the new and amended pins are run against the base tree in a throwaway
worktree at `a800bf4` with only the test files copied in; a module that cannot import the new
names there fails at collection, and that is recorded as the base result it is.

---

## Consequences

- A `sitl_run` row is entered by its handler **at most once**. A crash mid-batch, a restart
  inside or after the lease window, a supervisor relaunch — the next lease of that row ends
  it `failed` with `ERR_JOB_REEXECUTION_REFUSED` before the interlock is even re-asked, and
  the page's sentence tells the engineer to submit the run again. `0144`'s six refusals now
  presuppose something that is true.
- A graceful stop leaves **no half-done row in the queue** for any task: the interrupted row
  is `failed` (or `cancelled`, if asked) with its lease released before `stop()` returns.
- An `APIException` a task lets escape reaches the row with its own code; the generic failure
  code is a declared member of the executor's set.
- Both exact code censuses read 118; `P16-L` re-derives the count at the cut rather than
  copying it (`0161` SO-2).

## Not decided here

- **`P16M5-02`** — a renewal failure is silent and two `WRITE` jobs can run at once. Candidate
  (`0161` decision 23), untouched.
- **Whether reclaim should skip the requeue for a marked task** and fail it inside recovery.
  Declined at decision 2 with the reason (the refusal is written where the page reads it);
  reversible if a later record wants the row never to re-enter `queued`.
- **The pydantic URL in a stored message** (`P16M5-03`'s Expected, not the rider) —
  candidate.
- **A home for `Job.error.code` values in `contracts/`** — `P16R-O`'s, with `0161` decision
  17 and `0167`.

## Standing obligations this record opens or leaves standing

- **SO-1 — `P16R-O` reads decision 5 before it inventories.** The ninth job-row code exists,
  is prefixed, is in the set and the table, and is declared by no operation; the halt
  condition its brief names is answered here, and the choice of whether job-row codes get a
  contract home is its own.
- **SO-2 — `P16-L`'s changelog entry** names the two guards in one sentence and re-derives
  the census at the cut (`0161` SO-2's rule; the count here is 118 at this row's close).
- **SO-3 — `P16R-Z` reads decision 3's width** as a decision this row made inside the record
  the brief asked for, not as a deviation from the brief.
- **`0164` SO-3, `0167` SO-1/SO-2** — untouched; none names this row.
