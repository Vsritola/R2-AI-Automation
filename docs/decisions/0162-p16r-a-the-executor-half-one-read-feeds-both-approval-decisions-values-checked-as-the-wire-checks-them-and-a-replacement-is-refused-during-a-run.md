# 0162 — `P16R-A`, the controller-write path's executor half: one read feeds both approval decisions, every value is checked the way the wire checks it, and the cases route refuses a replacement while a run is queued or running

- **Status:** accepted
- **Date:** 2026-09-08
- **Block:** `P16R-A`, lane `L4` — **execution**, the first row of the 4.0.0 fix wave
  (`0161` decision 1). Safety-critical (the run executor and the interlock are `run-block`
  section 5 surfaces), so the row takes its own record at execution (`0020` decision 6),
  on `0144`'s shape. Eighteen review entries: `P16M1-01/-02/-03/-06/-08/-10/-13/-14/-15/
  -16/-17/-20/-22/-23`, `P16M3-17`, `P16M4-06`, `P16M4-11`, `P16M5-03` (the executor
  landing of C27, whose `run.py` half lands here and whose executor arms stay a candidate).
- **Model:** Fable 5.1 (`claude-fable-5-1`), checked **first** on entry. The brief's
  `model: fable-5` and `0161` decision 22 route this row to Fable 5; a point release is
  the tier (`0131`'s reading), so the routing is honoured and nothing is owed.
- **Helper agents / workflows:** **not put.** The operator's opening line read, verbatim,
  *"Let's complete P16R-A, solo no helpers"* — the prompt-FORBIDS form (`0099`–`0102`'s
  shape), so nothing was asked and nothing was declined. No Agent, Workflow or subagent
  call was made at any point; the reading, the patching, the thirteen-mutation drill, the
  evidence assembly and the close were done by hand. **The put-and-declined run stays at
  71** (`P16R-I`'s execution session, 2026-09-07, was the 71st; `P16R-M`'s and `P16R-N`'s
  prompts forbade helpers and earned no number). The 72nd is unearned and must be
  DERIVED before it is written.
- **Operator:** away. The brief's `autonomy: ping` tier (`0085` decision 6) applies:
  a `PushNotification` at close. No gate question was put in this session; the one
  in-flight choice (decision 10) was taken under `V1_SLICE_MASTER_PLAN.md` section 6.4
  and is recorded here for reversal rather than put, because the operator was not
  present and the change is a one-line test-fixture retirement with no product effect.
- **Supersedes / amends:** nothing frozen. **Executes `0161` decision 9** (the cases
  route's refusal) and `0161` decision 1's carve for this row. **Discharges `0145`
  standing obligation 2** for the three files it names (`case_store.py`, `deploy.py`,
  `interlock.py` stop naming `P16-G` as future work). Restates, in `run.py`'s own
  docstring, the C19 correction `0161` decision 23 item 1 records (decision 9 below).
  Corrects `0144` decision 8 row 4's stated order to what `0144` decision 12 itself
  requires and the code has always done (decision 7). Amends the brief
  `docs/plans/v2/P16R-A.md` in flight by one write_set line (decision 10).
- **Related:** `0161` D1/D9/D17/D18/D22/D23, `0160` D3, `0145` SO-2, `0144` D2/D4/D6/D8/
  D12, `0142` D2/D5, `0138` D5, `0136` D4, `0132` SO-3, `0134` D5, `0131`, `0125` D2,
  `0087` D7, `0085` D2/D6, `0080` D2/D3/D5, `0042` D2/D3, `0038` D4, `0032` D1, `0030`
  D6, `0020` D6, `0011`, `DEF-63`.

---

## Context — measured this session at `14aebfe`, not carried from the brief

The brief pinned five facts at `64e5148`; `precheck.py` re-derived all five against a
throwaway worktree at that commit and the live tree. Four held byte for byte. **F4
drifted by line number only**: `case_store.write_reviewed(request)` sits at
`routes/sitl.py:1107` where the brief measured `:1051`, because `P16R-F` (`7bee832`, the
only commit touching that file since the brief base) added 79 lines and removed 4 above
it. The claim — the route writes the reviewed set with no read of the job store — held
unchanged, so the drift is recorded as a reasoned exception rather than a halt.

**Both code censuses read 114, not the 113 the brief measured**, because `P16R-F` minted
`ERR_GENERATE_RESULT_UNREADABLE` after the brief was written. The brief's arithmetic is
"+1 by amendment from whatever the pin reads", never a hard-coded pair, so this row moves
**114 → 115** in `test_ui_generate.py` and `test_ui_sitl_replay.py` alike.

What the review measured and this row met in code, at `e8ccccb` and unchanged at
`14aebfe`:

- `sitl_run_task` read the case document **twice** — `approved_or_refuse` compared the
  posted batch against `load_approved()`'s cases, then `case_store.read_document()` was
  read again for the digest — with real `run_in_threadpool` boundaries between them and
  two on-loop writers of the same file (`POST /sitl/cases`, the drafting task). The
  review forced the interleaving: an approved set with a stale digest passed approval, a
  draft with the current digest landed, and the digest check passed against it.
- `check_value` measured a `STRING` with a lenient encode, so a character outside
  windows-1252 passed the length check and the codec wrote `?` to the controller with
  the timeline showing the approved text.
- `_met` took the tolerance arm for a `BOOL` or `STRING` reading and answered `False`
  without comparing, so an approved expectation carrying `tolerance: 0.0` on a boolean
  could never pass.
- `run_case` caught `(AdsClientError, SitlStepError)`; the codec's `struct.error` and
  `OverflowError` escaped it and then the task, losing the batch to `ERR_JOB_FAILED`.
- The connect sat under `except AdsClientError` alone; `connect_to_router` raises the
  socket's own `OSError` by design, so a refused connection — the likeliest way a run
  dies — fell through to the executor's blanket arm and `ERR_SITL_RUN_FAILED` was
  unreachable for the situation its docstring names first.
- `POST /sitl/cases` replaced the stored set, approved or not, with no read of the job
  store, while `JobStore` exposed no state query at all — `db_path, create_job,
  create_job_async, get_job, get_job_async, get_request_payload,
  get_request_payload_async, update_job, update_job_async`, and two `FROM jobs` reads,
  both `WHERE id = ?`.
- The refusal-order test drove six stages that were not the docstring's six; the
  zero-cycle short-circuit was claimed in a comment and asserted nowhere; the atomicity
  pin was a substring search the store's own docstring satisfied; a no-cover pragma named
  a guard that cannot see its line; and six sentences in five modules described the
  wrong order, the wrong caller count, the wrong producer count or a future that had
  arrived.

---

## Decision 1 — one read feeds both approval decisions (C17, executor half; `P16M1-01`)

`case_store` gains `load_approved_document()` and `load_approved_document_at(path)`,
which return the approved **`SitlCaseSet`** — cases and `requirements_digest` together —
and now hold the approval refusal in one body; `load_approved_at` becomes that read
narrowed to `.cases`, so the gate is still written once. `run.approved_or_refuse`
returns the approved document instead of a tuple of cases, and `sitl_run_task` reads
`approved.requirements_digest` from **that object**; the second `read_document` is gone
(`grep -c case_store.read_document run.py` → 0). A draft landing between the two former
reads can no longer carry a fresh digest past a set approved against requirements that
moved, and the `SitlCasesError` the second read could raise past every handler
(`P16M1-01`'s second consequence) has no site left to be raised from.

**The batch the run drives stays `payload.cases`.** The brief's words "the run uses that
object for the digest and the batch" are read as: the same object serves both approval
decisions — the batch comparison and the digest — which is what the finding asked for
and what the function's own docstring had claimed. Driving the approved twins instead of
the posted cases was considered and **not** done: `0144` decision 2 closes the `True ==
1` conflation by running `check_value` against the POSTED value, and
`test_value_check_refuses_every_conflated_form_the_earlier_gate_admits` pins that end to
end; changing what is driven would have required amending a safety pin the brief never
named, which is the halt rule's shape, not this row's latitude.

Pinned by `test_digest_is_read_from_the_document_the_approval_was_checked_against`,
which forces the review's interleaving (the one read is wrapped so a draft carrying the
current digest lands the instant the approved document is returned) and asserts
`ERR_SITL_RUN_REQUIREMENTS_CHANGED`; mutation M01 (the second read restored) is caught.
Three existing approval-gate asserts read `.cases` on the returned document and assert
exactly what they asserted before.

## Decision 2 — `POST /sitl/cases` refuses a replacement while a run is queued or running (`0161` decision 9; C17's route half, `P16M4-06`)

`0161` decision 9, verbatim:

> **Operator's answer (8): *"Yes, refuse with its own error code (Recommended)"*.**
> `POST /sitl/cases` refuses a replacement while a `sitl_run` row is queued or running.
> The refusal answers **422** — the only status that operation declares, and a `400` would
> need `P16R-E`'s opening and the `with_400` exact-set pin. It is reached through **one new
> read-only query on `JobStore`**, so `backend/app/jobs.py` joins `P16R-A`'s write set and
> the row's record carries the method it adds; the row also names both exact code censuses,
> because a new `ERR_` literal moves the count in `test_ui_generate.py` **and** in
> `test_ui_sitl_replay.py`. The code itself is **declared by `P16R-E`'s opening** (D17).

**The method this record carries:** `JobStore.active_job_ids(job_type) -> tuple[str,
...]` — the ids of every row whose `type` is `job_type` and whose `state` is `queued` or
`running`, oldest first — and `active_job_ids_async`, on `get_job_async`'s exact shape
(take `read_semaphore`, delegate to the synchronous one). It reads the base `type` and
`state` columns `_init_db` creates and none of the executor's additive ones, so a store
used without the executor answers the same; no wire model gains a field and
`Job.schema.json` is untouched. **It is the one public method this row adds to the
store.** The row's rows carry `type == SITL_RUN_TASK_NAME == "sitl_run"` because
`JobExecutor.submit` passes the task name as the job type (`executor.py:544-548`), which
`routes/sitl.py`'s result address already relies on.

**The code:** `ERR_SITL_CASES_RUN_IN_PROGRESS`, minted in `routes/sitl.py` beside the
other `ERR_SITL_CASES_*` codes, answered at `status.HTTP_422_UNPROCESSABLE_ENTITY`, and
raised **before** `write_reviewed`, so the stored set is untouched. The message names
every active run by id and the remedy (wait, or `POST /jobs/{job_id}/cancel`). The
collision census over `backend/` (`grep -rn --include=*.py ERR_SITL_CASES`) showed the
ten existing codes and no prior use of the new name. Its `ERROR_HELP` sentence is in
`app.js`, in ES5, and both censuses move 114 → 115 by amendment (decision 11).

**`_HELD_TARGETS` stays in-process.** The new query answers "is any run queued or
running" by job TYPE; it cannot say which target a row holds, because the target sits
inside the stored request body. The per-target hold `0144` decision 12 chose therefore
stays where it is, and its comment now says so instead of saying the store has no state
query.

Pinned three ways: `test_jobs.py` over one row per state and a row of another type
(mutation M11, the state filter dropped, is caught); `test_sitl_cases_route.py` posts an
approved set with an unleaseable `sitl_run` row present in `queued`, then `running`,
asserts 422 and the code and the id in the message, drives the row terminal and asserts
the same body is then accepted (mutation M02, the check dropped, is caught); and the
`ERROR_HELP` sentence's deletion fires both censuses (mutation M03).

## Decision 3 — a `STRING` outside windows-1252 is refused at `check_value` (C39, run half; `P16M1-02`)

The encode is strict. `str.encode(STRING_ENCODING)` raising `UnicodeEncodeError` is
returned as a complaint naming the encoding and the position, and `check_batch` turns it
into `ERR_SITL_RUN_VALUE_TYPE` before the first write. A value windows-1252 **can**
spell (`café`) still passes. **The codec's own half — `PlcType.encode` substituting `?`
— is `P16R-B`'s** (`ams.py` is forbidden here) and is not touched. Pinned by two tests,
one over `check_value` and one end to end reading zero writes off the wire; mutation M04
(the lenient encode restored) is caught by both.

## Decision 4 — a tolerance on a `BOOL` or `STRING` expectation is refused in `check_batch` (C25; `P16M1-03`)

Of the two shapes the brief allowed — refuse the combination, or make the tolerance-free
`==` arm the only arm for a non-numeric reading — this row **refuses**. A tolerance is a
numeric band; a reading that is not a number can never fall inside one, so the case could
never pass, and silently ignoring a tolerance a person approved would hide the mistake
rather than surface it. The refusal is `check_batch`'s and not the approval gate's,
because `SitlExpectation` carries no type (`cases.py:124-137`: `var`, `expected_value`,
`tolerance`, `within_ms`) and the first place the declared type is known is
`resolve_types`, one line before `check_batch`; it therefore runs after the types resolve
and before the first write, so nothing is written. `_met`'s non-numeric arm is left as
the defensive arm it always was. Pinned end to end for `MAIN.bStart` and `MAIN.sLabel`
with a `REAL` tolerance as the control; mutation M05 is caught.

## Decision 5 — the codec's exceptions are caught per case (C21; `P16M1-08`)

`run_case` catches `(AdsClientError, SitlStepError, struct.error, OverflowError)`. A
write that still fails to pack after `check_batch` is a declared type that changed
between `resolve_types` and the write — a TwinCAT online change mid-run — and one such
write now fails ONE case, not the batch and not the results file of the cases that
already ran. Pinned against `run_case` with a connection stub raising each exception;
mutation M06 is caught.

## Decision 6 — `OSError` is caught beside `AdsClientError` at the connect (C27; `P16M1-06`, `P16M5-03`'s `run.py` half)

The task's connect arm reads `except (AdsClientError, OSError)`, so a refused or
unreachable router answers `ERR_SITL_RUN_FAILED` with the socket's own message, and the
hold is released on that path as on every other. **`P16M5-03`'s executor arms — an
`APIException` arm that keeps `exc.code`, `ERR_JOB_FAILED` in the declared set, the
pydantic URL stripped from a stored message — are `executor.py`'s and stay the candidate
`0161` dispositioned them as**; `executor.py` is forbidden to this row. Pinned end to end
with the router port pointed at a port nothing listens on; mutation M07 is caught.

## Decision 7 — the four test fixes, and the order the module now states (C8, C30, C40, C36, C31)

- **The refusal-order test drives a stage per refusal the docstring numbers**
  (`P16M1-13`, C8): the one-run-per-target hold is driven as stage 2, where `0144`
  decision 12 put it ("after the guard's re-check and before anything else") and where
  the code has always claimed it. **The module docstring is renumbered to the order the
  code takes** (`P16M1-15`, C30): interlock, target claim, approval, digest, deploy
  binding with the inventory inside it, declared types. `0144` decision 8 row 4 listed
  the order without the claim because decision 12 was put after it; the two are
  reconciled here rather than left to disagree. Mutation M08 (the claim moved behind the
  approval gate) is caught.
- **`wait_cycles(0)` is pinned by the wire** (`P16M1-14`, C40): the frame count either
  side of the call is equal. Mutation M09 (the short-circuit removed) is caught by the
  two reads that then go out.
- **The atomicity pin is an AST assertion** (`P16M1-10`, C36): exactly one `ast.Call` to
  `os.replace` inside `write_run`. Mutation M10 (a direct write with no sibling and no
  replace, the shape the old substring pin blessed) is caught.
- **The pragma comes off, and the arm is tested** (`P16M1-17`, C31). The review narrowed
  the intake to "the MODEL refuses it"; measured here, that holds only for an **explicit**
  null — `SitlStimulusStep(type="write", value=True)` with `var` omitted validates with
  `var=None`, `check_names` and `check_batch` both iterate the steps that name a
  variable, and a hand-composed set reaches `_write`'s `var is None` arm. The line is
  reachable, so no pragma can honestly claim otherwise; it is removed, the case is
  `error` and never a crash, and `test_engine_a_write_step_naming_no_variable_is_an_error_and_not_a_crash`
  covers it. Mutation M12 is caught.

## Decision 8 — the prose says what the code does (`0145` SO-2, `P16M1-16`/`P16M4-11`, `P16M1-20/-22/-23`, `P16M3-17`)

Six single-line fragments, each measured to hit exactly once before and to exit 1 after:
`case_store.py` `no caller in this` and `caller until`; `interlock.py` `no executor (` and
`the two call sites are in`; `deploy.py` `controller write is`; `run_store.py` `says
**seven**`. What replaces them: the consuming read's caller is `run.approved_or_refuse`;
the run executor sits behind the guard like the client and the pre-flight; the three
route call sites are `preflight_sitl`, `deploy_sitl`, `run_sitl` (the deploy and run tasks
ask again at lease time); the controller writes are `run.py`'s and the deploy makes none;
`PROGRESS.md` says **eight** producers since `P16-H` (`0150` decision 1).
`_refuse_unreachable_or_stopped` has **one** caller, `run_sitl`; `_refuse_unreachable` is
its callee (C5). `interlock.py:313` still names `P16-G` in the present tense and is true,
so it stays. **This discharges `0145` standing obligation 2** for the three files it
names.

## Decision 9 — the C19 correction, stated (`0161` decision 23 item 1)

Signed zero survives both gates: `approved_or_refuse` compares with `==` and `0.0 ==
-0.0`, `check_value`'s float arm accepts any finite number, and `json.loads('-0.0')`
preserves the sign, so `-0.0` posted for an approved `0.0` writes different bytes than
were approved. `0144`'s *"encodes to identical bytes on the wire, so there is nothing to
refuse"* and `run.py`'s *"the gap is closed rather than ignored"* both overstated the
closure. The practical hazard is negligible — IEC 61131 compares `-0.0 = 0.0` — and
`0161` decision 23 item 1 made the correction record-only. **No code changes.**
`approved_or_refuse`'s docstring, rewritten anyway for decision 1, now reads "narrowed
rather than ignored" and names the surviving pair and the record, so the prose the review
found load-bearing is true.

## Decision 10 — the one in-flight scope amendment: a planted fixture row is driven terminal in `test_sitl_deploy.py`

Decision 2's refusal reads the job store every test module shares (`conftest.py` sets one
`AUTOMATIONAI_DATA_DIR` per session). `test_sitl_deploy.py:1431` plants a `sitl_run` row
through `job_store.create_job` — `task_name` NULL, never leased (`DEF-63`'s shape) — as a
fixture for the deploy result address and never retires it, so it sits `queued` for the
rest of the session. Two modules later, `test_sitl_replay_route.py::
test_ordinary_cases_are_accepted_by_POST_sitl_cases_unchanged` posts an approved set
through `POST /sitl/cases` expecting `200`. **Measured, not reasoned:** with decision 2 in
place and both modules run together, that post answered `422` with
`ERR_SITL_CASES_RUN_IN_PROGRESS` naming the planted row. Neither module is in the brief's
write_set; no product code creates a row through `create_job` (zero callers under
`backend/app/`), so in production every `sitl_run` row carries a task name and the
refusal's semantics are unaffected — the collision is test-fixture hygiene alone.

**What was done:** one line in `test_sitl_deploy.py`, `job_store.update_job(foreign.id,
state="cancelled")` after that row's assertions, with a comment saying why — the shape
`P16R-M` gave the same module's other planted row (C38) and the shape this row's own
`test_sitl_run_route.py` now applies to its five planted rows through a `retire` helper.
The brief's write_set names `backend/tests/test_sitl_deploy.py` for that one line and an
appended section explains the amendment, so the staged set matches the brief as amended
and the amendment is visible in the same diff.

**Why in flight rather than a halt.** `V1_SLICE_MASTER_PLAN.md` section 6.4 permits an
in-flight choice that is reversible and adds no public contract, provided the pinning
test is named and the choice recorded: this touches no product behaviour, is reverted by
deleting one line, and is pinned by the test that measured the collision plus decision
2's own route test. `run-block` section 5's safety-critical list is not engaged by a test
fixture's terminal state. The stricter reading — the staged-set rule's *halt on any
unexpected path* — would have parked the whole row over one hygiene line while the
operator was away; that reading is named here so the operator can take it instead: revert
the line, re-open the row, and the D9 mechanism is unchanged. **`test_sitl_route.py:350`
plants a second such row** that nothing after it posts against today; it is left alone
and named as a candidate in `PROGRESS.md` rather than widened into this row.

**What was NOT done, and why:** narrowing the store's query to rows a worker can lease
(`task_name IS NOT NULL`) would have hidden the fixture rows without touching another
module, but it changes the mechanism `0161` decision 9 and the brief name, couples the
store to the executor's additive column, and hides any `DEF-63`-shaped zombie from the
engineer as well as from the tests. Moving the route half to another row would have split
X1, which the brief says is never split.

## Decision 11 — the census arithmetic, both sides printed

`ERR_` literals under `backend/app/**/*.py`: **114 → 115**; `ERROR_HELP` keys in `app.js`:
**114 → 115**; `keys == backend_codes` holds; the `ERR_REPLAY_` sub-census stays at 20.
The order `0125` decision 2 fixes was followed: the sentence into `ERROR_HELP` first, each
pin fired at 115 with the two sibling directions green, then each number moved by
amendment naming this row. `contracts/openapi.json` is untouched — `P16R-E` declares the
code (`0161` decision 17), and `P16R-O` owns the per-operation inventory.

---

## Consequences

- Six of the nineteen confirmed defects on the controller-write path close in code:
  C17 (both halves), C39 (run half), C25, C27 (run half), C21, C36. C8, C30, C40, C31
  and C5 close as tests and prose. `0145` standing obligation 2 is discharged.
- `JobStore` has a state query for the first time. `run.py`'s hold comment no longer
  claims it has none; a later block wanting "the newest deploy for this target" still
  needs its own record, because this query answers by type and not by target.
- Any test that plants a `sitl_run` row in the shared session store and leaves it
  non-terminal now refuses every later module's `POST /sitl/cases`. Two modules retire
  theirs; `test_sitl_route.py:350` does not and is a candidate.
- `P16R-B` inherits `run.py` with `approved_or_refuse` returning a `SitlCaseSet`, the
  connect arm catching `OSError`, and the strict `STRING` check at `check_value`; its
  codec half (`PlcType.encode`) meets a `check_value` that already refuses the same
  character, so its end-to-end pin must reach the codec directly.
- `P16R-E` declares `ERR_SITL_CASES_RUN_IN_PROGRESS` at 422 on `POST /sitl/cases`.

## Not decided here

- **`P16M5-03`'s executor arms.** A candidate, as `0161` dispositioned it; `executor.py`
  is forbidden here.
- **The codec's `?` substitution** (`PlcType.encode`). `P16R-B`'s.
- **Whether the store's state query should ignore rows no worker can lease.** Left as
  `0161` decision 9 and the brief define it; named in decision 10 as the road not taken.
- **The remaining planted row** at `test_sitl_route.py:350`. A candidate bullet.
- **`_met`'s non-numeric tolerance arm.** Now unreachable for a declared type and kept as
  a defensive arm; removing it is a later block's tidy-up, not a fix.

## Standing obligations this record opens or leaves standing

1. **`P16R-E` declares the new code** in `contracts/openapi.json`'s `POST /sitl/cases`
   description at 422 (`0161` D17), reading the name from this record.
2. **`P16R-B` reads decision 3** before pinning the codec half: `check_value` refuses the
   unspellable character first, so a task-level test cannot reach `PlcType.encode` with
   one.
3. **The candidate at `test_sitl_route.py:350`** is a `PROGRESS.md` bullet, written by
   this block.
4. **No ahead-count is stated here.** Re-derive it with `git status -sb`; this record is
   written before its own commit and any number would be stale by it.
