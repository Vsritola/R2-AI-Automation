# Phase 16 review — intake: the nineteen confirmed defects and the hand-off register

Authority: decision `0160` D4. **This file is input, not findings.** Nothing here is
dispositioned by being listed; an owning block re-derives each item against the tree and
writes the outcome into `FINDINGS.md` as a `P16Mn-nn` entry with a fresh cite (`0160` D6),
or writes that it no longer reproduces and shows the command. `P16-M`'s gate reads the
ledger, then this file, and dispositions both.

## Part 1 — the nineteen, verbatim

Copied byte for byte from `p16g-review-dispositions.md` at the path `0145` decision 8
names (`~/.claude/projects/C--Users-maddv-Projects-R2-AI/a8c44bee-66dd-4825-9032-3b288c9b00b4/`),
SHA-256 `e9fe70780178bf52fb3309c04f6935bb02b31091ab5afe6d5f658ace99ae8a34`, 377 lines,
2026-09-04. Lines 1–16 (the header and totals) and 47–377 (the CONFIRMED section and the
closing "What this does not decide") are reproduced; lines 17–46 (the RESOLVED and NOT
DEFECTS sections) are not, because they are dispositions already made against `a9fccf3`
and a block may consult the source for them. The raw candidates (`p16g-review-findings.md`,
SHA-256 `be733e71399c51dd81fdb929e6740688b8e1b5c756ffce94348c2af966480e64`) stay outside.
**Every line cite below is against `a9fccf3`, four closed rows ago; the owning block
re-derives at its own base.**

# P16-G read-only review — DISPOSITIONS

Discharges `0145` standing obligation 1. Every one of the 40 candidates in
`p16g-review-findings.md` re-derived **by hand** against the tree at
`a9fccf3` (clean, ahead 1), 2026-09-04, **solo — no helpers**, per the
operator's answer at this session's gate (the 58th put-and-declined,
advancing the run from 57, anchored on `0097`).

Nothing was fixed. Per the operator's answer, confirmed defects are recorded
and put back before a line changes.

**Totals: 15 resolved · 22 confirmed (19 distinct defects) · 3 not defects.**
15 + 22 + 3 = 40.

---


## CONFIRMED — 19 distinct defects, none fixed

Ranked by consequence. Every one re-derived against `a9fccf3`; where a claim
was behavioural it was **reproduced**, not read.

### Write-path correctness and the guards on it

**1. `[C17]` The requirements-digest refusal reads the case document a second
time — a TOCTOU on refusal #3 of six.**
`run.py:1050-1052` is three separate `run_in_threadpool` calls:
`approved_or_refuse(payload.cases)`, then `stored = case_store.read_document()`,
then `digest_or_refuse(stored.requirements_digest)`. `approved_or_refuse`
returns `tuple[SitlTestCase, ...]` — which carries no digest — while its own
docstring says *"Returns the stored approved set, so the caller can read the
digest that was stored beside it."* So the caller re-reads, and
`read_document()` returns *"The stored set, **whatever its approval state**"*.
`write_draft` *"replaces whatever was there, **including an approved set**"*
and runs **on the event loop** at `routes/sitl.py:643`, as does
`write_reviewed` at `:1027`; both `sitl_run` and `sitl_cases_generate` are
`JobClass.READ` with `DEFAULT_MAX_CONCURRENT_READ_JOBS = 2`, so they can be in
flight together, and each `run_in_threadpool` is a real await boundary.
Cases approved against old requirements pass the approval comparison; a fresh
draft lands in the window carrying the *current* digest; the digest matches;
the run writes a controller with cases drafted against requirements that have
moved. That is exactly what `0144` decision 4 refuses rather than warns about.
*Fix: have `approved_or_refuse` return the `SitlCaseSet` and take both
decisions from the one read — which its docstring already claims happens.*

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived by P16-M1 at `e8ccccb`, reproduces as written (`P16M1-01`); route half `P16M4-06`. fix-now, row P16R-A, safety-critical, record.

**2. `[C39]` An approved STRING outside windows-1252 reaches the controller
as `?`.** Reproduced against the live modules:

```
value 'abcd'          check_value=None  encoded=6162636400…  b'abcd\x00…'
value 'ab<U+65E5>d'   check_value=None  encoded=61623f6400…  b'ab?d\x00…'
four CJK chars        check_value=None  encoded=3f3f3f3f00…  b'????\x00…'
```

`check_value` measures the **encoded length** with `errors="replace"`, and
`PlcType.encode` substitutes with `errors="replace"` too, so every
non-cp1252 character becomes one `0x3f` byte, satisfies the length check and
is written. `0144` decision 2's guarantee is that what reaches the controller
is *"a document a person read and approved, byte for byte"* — false for any
such string, with no refusal, no warning and nothing on the timeline.
*Fix: attempt a strict encode and refuse on `UnicodeEncodeError` with
`ERR_SITL_RUN_VALUE_TYPE`.*

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived and driven end to end (`P16M1-02`; codec half `P16M2-01`): the controller holds `ab?d` while the timeline shows the approved text. fix-now, rows P16R-A/P16R-B, record.

**3. `[C25]` A tolerance on a BOOL or STRING expectation can never be met.**
Reproduced:

```
_met(True,  BOOL expectation with tolerance=0.0)   -> False
_met('RUN', STRING expectation with tolerance=0.0) -> False
_met(True,  same expectation, no tolerance)        -> True     (control)
check_value(BOOL, True) -> None      check_value(STRING(10), 'RUN') -> None
```

`_met` takes the tolerance arm and returns `False` unconditionally for a
non-numeric reading — the value is never compared. Nothing refuses the
combination: `tolerance` is `float | None = Field(ge=0)` so `0` is legal,
`check_case` never checks a tolerance against a variable's type, and
`check_value` runs on `expected_value` only. A model drafts these and a person
approves them by reading them; the run then reports `fail` with a timeline
entry that reads *"read True from MAIN.bDone; expected True: not met"* — a
self-contradicting audit record. *Fix: fall back to `==` for a non-numeric
reading, or refuse the combination up front.*

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived (`P16M1-03`), reproduces as written. fix-now, row P16R-A, record.

**4. `[C34]` The AST allowlist — the only guard on the PLC-writing module —
holds against exactly one syntactic form.** Re-derived against the
**current, narrowed** allowlist by feeding mutated in-memory copies of
`run.py` to the test module's own helpers (`_connection_names`,
`PERMITTED_METHODS`) and its own four assertions. No repository file was
written:

```
PERMITTED_METHODS = ['read_symbol', 'symbol_info', 'write_symbol']
  SURVIVES                              control (unmutated)
  CAUGHT (forbidden=['write_control'])  direct connection.write_control
  SURVIVES                              alias = connection
  SURVIVES                              getattr on the bound name
  SURVIVES                              tuple iteration
  SURVIVES                              list subscript
  SURVIVES                              helper, unannotated param
  SURVIVES                              helper, dotted annotation
```

The C18 fix made the *direct* form stricter and did nothing about aliasing.
`bound` is populated only by `with open_ads_connection(…) as x`, an
`AnnAssign` annotated exactly `AdsConnection`, and parameters annotated
exactly `AdsConnection`; the companion stash pin filters
`isinstance(target, ast.Attribute | ast.Subscript)` and therefore **skips a
plain `ast.Name` target** — `alias = connection`, the simplest bypass there
is. mypy accepts all of them, because they call real methods.
*Fix: add `ast.Name` targets to the stash pin, refuse `getattr(` on a bound
name, and let `_is_connection` accept a dotted annotation.*

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived by the intake's own eight-form drill (`P16M1-04`): identical table. fix-now, row P16R-B; the deploy allowlist's shape (`P16M3-15`) rides with it.

**5. `[C35]` The `Wire` recorder cannot see a `WriteControl`, so *"nothing was
written"* passes on a run that halted the PLC.** `variable_writes` filters
`frame == (CMD_WRITE, IG_SYM_VALUE_BY_HANDLE)` = `(0x0003, 0xF005)`;
`CMD_WRITE_CONTROL` is `0x0005`, so a WriteControl frame can never match. Its
request body is `struct.Struct("<HHI")` = 8 bytes, so the recorder's
`if len(payload) >= 12` group decode never even fires and the frame lands as
`(5, -1)`. Six assertions read `wire.variable_writes == []` — at `:862`,
`:888`, `:907`, `:1213`, `:1375` and the close of the refusal-order test —
including one whose docstring says *"The refusal happens with NOTHING
written."* `grep write_control backend/tests/test_sitl_run.py` returns only
prose inside the allowlist docstring at `:1558`. **This is the same blind spot
as `[C34]`, and the two were supposed to cover each other.**
*Fix: one line beside each existing assertion —
`assert not any(cmd == CMD_WRITE_CONTROL for cmd, _g in wire.frames)`.*

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived with a real WriteControl on the double (`P16M1-05` + `P16M2-02`, merged): five assertion sites, not six; the recorder is also blind to non-0xF005 writes. fix-now, row P16R-B.

**6. `[C27]` A connection that never opens fails as `ERR_JOB_FAILED`, not
`ERR_SITL_RUN_FAILED`.** Reproduced against a closed loopback port:

```
AdsClientError MRO: ['AdsClientError', 'Exception', 'BaseException', 'object']
connect_to_router(closed port) -> ConnectionRefusedError
  isinstance AdsClientError = False        isinstance OSError = True
```

The connection-open block is guarded by `except AdsClientError` only, so an
`OSError` escapes `sitl_run_task` and lands in `executor.py`'s blanket
`except Exception`. `ERR_SITL_RUN_FAILED`'s own constant docstring names
*"the connection never opened"* **first**, and the `ERROR_HELP` sentence
written for it in `app.js` is exactly what an engineer needs after a drop —
both unreachable for the most likely way a run dies.
*Fix: add `OSError` to that catch.*

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived through `sitl_run_task` (`P16M1-06`; landing `P16M5-03`; transport `P16M2-04`). fix-now, row P16R-A; the executor's arms a rider on P16R-.

### Correctness, narrower reach

**7. `[C9 / C14 / C28]` Two of the three ways a stored run file can be broken
answer 500, not the declared `ERR_SITL_RESULT_UNREADABLE` 404.** Reproduced:

```
GAP1: read_text raises UnicodeDecodeError; is RunUnreadable=False; is ValueError=True
GAP2: parsed={'timelines': {}} isinstance dict=True -> read_run RETURNS it
      model_validate(None) raises ValidationError
```

Gap 1: `text = run_path(job_id).read_text(encoding="utf-8")` sits **above** the
`try` in `read_run`, so a non-UTF-8 file escapes the guard — even though
`UnicodeDecodeError` *is* a `ValueError` the existing `except` would have
caught. Gap 2: `routes/sitl.py:935` ends
`SitlRunResult.model_validate(document.get("result"))`, after the try/except,
so a valid JSON object with no `result` key raises a pydantic
`ValidationError`. Neither is an `APIException`, so both reach
`unhandled_exception_handler` and answer 500 with the message withheld —
undercutting the *"three distinguishable situations, separated by code"*
contract the route's own docstring declares. The only torn-file test writes
`"{not json"`, the one broken shape that does work. *Note: the same two gaps
exist in the deploy sibling, so this is an inherited precedent, not a new
invention.* *Fix: move `read_text` inside the `try`; raise `RunUnreadable`
when `result` is absent or not a mapping.*

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived at the store (`P16M1-07`), at the two sibling stores (`P16M3-11`) and at all three route addresses through TestClient (`P16M4-01`; the generate reader worse, `P16M4-02`; tests `P16M4-13`). fix-now, row P16R-F.

**8. `[C21]` `run_case`'s except clause is narrower than its own call graph.**
Its only handler is `except (AdsClientError, SitlStepError)`. Reproduced what
the write path actually raises:

```
REAL out of range -> OverflowError   isinstance AdsClientError=False
INT out of range  -> struct.error    isinstance AdsClientError=False
REAL given a str  -> struct.error    isinstance AdsClientError=False
```

`check_value` catches all three names (`except (struct.error, OverflowError,
TypeError)`) for exactly this reason; the actual write does not. A symbol
whose declared type changed between `resolve_types` and the write — a TwinCAT
online change mid-run — loses the **whole batch**, including the results file
for the cases that already wrote, and surfaces as `ERR_JOB_FAILED`.
Reachability is low because `check_batch` pre-validates the batch; the cost
when it fires is the only record of what was written.

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived (`P16M1-08`): `run_case` propagated `struct.error`. fix-now, row P16R-A (with `P16M2-04`'s wrapping option).

**9. `[C19]` Signed zero passes both gates and writes different bytes than
were approved.** Reproduced:

```
approved=0    posted=-0.0  ==:True  check_value:None  bytes 00000000 vs 00000080  differ:True
approved=0.0  posted=-0.0  ==:True  check_value:None  bytes 00000000 vs 00000080  differ:True
```

`json.loads('-0.0')` yields `-0.0` and `value: Any` preserves it, so the input
is reachable over the wire. The practical hazard is negligible (IEC 61131
compares `-0.0 = 0.0`), but `0144` decision 2 and the module docstring both
state the `==`-versus-bytes gap as **fully closed** — *"the one pair that
survives both … encodes to identical bytes"* — and that sentence is
load-bearing prose a later block will rely on. *Fix: correct the sentence, or
add sign-aware equality to the float arms.*

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived (`P16M1-09`): bytes differ, `==` holds, hazard negligible. record-only: the two sentences (`0144:174`, `run.py:331`) corrected in the disposition record.

### Test honesty and coverage

**10. `[C36]` The atomicity pin is a source-text grep its own module's prose
satisfies.** The only check is
`assert "os.replace" in RUN_STORE_MODULE.read_text(…)`, and
`grep -n "os\.replace" backend/app/sitl/run_store.py` returns **two** hits:
line 101 inside `write_run`'s docstring, and line 116, the actual call.
Deleting the call while leaving the docstring keeps the test green. This is
the *"an evidence self-check matches the file's own prose"* trap already on
the register. *Fix: assert `os.replace` appears as an `ast.Call` inside
`write_run`.*

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived and NARROWED (`P16M1-10`): deleting the call fails the sibling assertions, but a direct write with no replace keeps the whole test green. fix-now, row P16R-A.

**11. `[C32 / C37]` `0144` decision 12's lock is never exercised, and carries a
cross-loop hazard.** All four `one_run_per_target` tests call
`run.claim_target(…)` directly and **sequentially in one event loop** — there
is no `gather`, no `create_task`, nothing that ever puts two runs in flight,
which is the only situation the lock exists for. So E18's guarantee is
asserted in a form a plain dict check would satisfy identically, and the drill
cannot distinguish a working lock from no lock. Separately: `claim_target`
does a get-then-set with **no `await` between them**, so it is already atomic
under one loop, while `asyncio.Lock` binds its loop on the first *contended*
acquire — a later contention under a different loop raises `RuntimeError`
inside the guard that stops two runs driving one PLC. No live defect today
(one loop for the process's life, `0011`); the hazard is that it would surface
there.

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived (`P16M1-11`): four sequential direct calls; the cross-loop `RuntimeError` reproduced under a second loop; no live defect. candidate.

**12. `[C38]` The re-aimed deploy test leaves a leasable `sitl_run` row that
executes during a later, unrelated test.**
`test_routes_the_run_path_refuses_two_ways_and_then_writes_one_row` submits a
real run against the **session** job store, asserts `202` and — explicitly —
that the row is leasable (`assert leasable == "sitl_run", "DEF-63: a row no
worker can lease"`). Its `client = TestClient(app)` is a bare construction,
**not** entered as a context manager, so no worker leases it before the test
ends, and nothing removes it. `conftest.py` sets one
`AUTOMATIONAI_DATA_DIR` via a module-level `mkdtemp` for the whole session, so
`jobs.db` is shared across modules and never cleared. A controller-writing job
therefore runs at an unpredictable point inside an unrelated test, under
whatever monkeypatched `ROUTER_TCP_PORT` that test set, holding the target
lock while it does. Today only the absence of an approved case set stops it
going past the approval gate. *Fix: drive it to a terminal state inside the
test, or cancel it before returning.*

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived and RELOCATED (`P16M1-12` + `P16M3-14`, merged): the test is in `test_sitl_deploy.py:1231`, not `test_sitl_run_route.py`. fix-now, row P16R-M.

**13. `[C8]` The refusal-order proof omits two of the stages the order
depends on.** The test drives six: guard → approval → digest → deploy binding
→ inventory → value check. Absent are the **pre-flight** (route-level;
`drive()` calls the task directly) and **`claim_target`** — the one the module
docstring numbers *sixth* and the code takes *second*. The docstring also
groups deploy binding and inventory as one stage, which the test splits to
reach six, so the test's six and the docstring's six are different sixes.
Directly compounds `[C18]` below. Its closing
`assert wire.variable_writes == []` is the assertion `[C35]` shows is blind to
a `WriteControl`.

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived by read (`P16M1-13`); compounds item 16. fix-now, row P16R-A.

**14. `[C13]` The one permitted contract addition has no agreement pin.**
`test_sitl_run_request_model_and_its_hand_written_schema_agree` — the test
whose docstring calls the ref *"LOAD-BEARING in both directions"* — builds its
round trip as `SitlRunRequest(target_id="sim-1", cases=(_populated_case(),))`
and dumps with `exclude_none=True`. `deploy_job_id` defaults to `None`, so it
is stripped **twice over** (the model's own `model_dump` also defaults
`exclude_unset=True`) and never reaches the validator. `grep deploy_job_id
backend/tests/*.py` returns **two** lines repo-wide, both a helper in
`test_sitl_run.py` forwarding to the engine. A later change narrowing the
model or widening the file would not fail here — and given `[C34]`, a
`pattern` constraint on this field is exactly what ought to be pinned.

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived and measured (`P16M5-05`): four mutations of the schema file invisible to the pin. fix-now (test-only), row P16R-M.

**15. `[C40]` The zero-cycle short-circuit is claimed in a comment and
asserted nowhere.** The test reads
`# A wait of nothing costs nothing, and reads the counter zero times.`
above a bare `run.wait_cycles(connection, clock, 0)` with no assertion of any
kind, and the test unpacks `double, _wire = running` — **the wire is
discarded**, so nothing counts reads. Deleting the `if cycles <= 0: return`
guard at `run.py:789` leaves the module green, because with `cycles=0` the
loop returns on its first comparison; it just costs two full symbol reads per
zero-wait. A line that reads like a pin while catching nothing means the drill
records a CAUGHT for a behaviour nobody checks. *Fix: count `wire.frames`
either side of the call.*

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived (`P16M1-14`): the guard removed, two reads, the test notices nothing. fix-now, row P16R-A.

### Prose that is false in the safety-critical module

These change no behaviour. They matter because `run.py`'s docstring states
that the **order** of the refusals *is* the safety argument, and this
repository has already been bitten twice by a wording that read as true and
was carried forward false.

**16. `[C30]` The module states the position of one refusal twice, and both
statements are wrong — and disagree with each other.** The docstring numbers
*"one run per target"* as refusal **6**, last, after the value checks. The
code takes `claim_target` at `run.py:1047` — **second**, immediately after the
interlock at `:1043` and before the approval gate at `:1050`. Separately the
`_HELD_TARGETS` comment says the set is *"claimed before the first refusal
check"*, which is also false: `require_simulation_target` is the first refusal
and runs before the claim. The behaviour is fine — claiming early is strictly
safer — the description is wrong in both places.

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived by line (`P16M1-15`). fix-now, row P16R-A.

**17. `[C5]` `_refuse_unreachable_or_stopped`'s docstring names its own callee
as a caller, in the one helper renamed to stop a name outliving its
behaviour.** It closes *"Two callers: this module's run path, and
`_refuse_unreachable` above."* The census:

```
:647  def _refuse_unreachable(...)
:671  def _refuse_unreachable_or_stopped(...)
:691      unreachable = _refuse_unreachable(report)   <- CALLEE, inside it
:769      refusal = _refuse_unreachable(report)       <- deploy path
:869      refusal = _refuse_unreachable_or_stopped(…) <- the ONLY caller
```

It has exactly **one** caller. The superseded docstring said so correctly; the
rewrite inverted the relationship, and it overstates coverage on a safety
surface.

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived and RELOCATED (`P16M1-16` + `P16M4-11`, merged): the helper is `routes/sitl.py:711`. fix-now, row P16R-A.

**18. `[C31]` A `# pragma: no cover` names a guard that structurally cannot
see the case.** `run.py:856` reads
`if write.var is None:  # pragma: no cover - refused by check_names upstream`.
`check_names` iterates `case_variables`, which collects stimulus vars with
`if step.var is not None` — a step whose `var` **is** `None` contributes
nothing, so `check_names` never sees it. The real guard is `check_case` at
`cases.py:388-389` (*"is a write with no var"*), which refuses it at draft
time — so a hand-edited approved set is the way in. Behaviour is safe; the
stated reason is wrong, and points at a guard that cannot hold it.

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived and NARROWED (`P16M1-17`): the case is unreachable because the MODEL refuses `var=None`, not `check_case`. fix-now (the pragma's reason), row P16R-A.

**19. `[C29]` `write_run` can strand a `.tmp` sibling in a store with no
retention rule.** `temp_path.write_text(...)` then `os.replace(temp_path,
path)` with **no `try/finally`**. A failure in either leaves
`<job_id>.json.tmp` on disk, in what this module's own docstring declares the
**seventh accumulating producer** under `0144` decision 5's deliberate
deferral — so nothing will ever clean it up. The caller catches `OSError` and
reports honestly; only the debris is left. *Fix:
`finally: temp_path.unlink(missing_ok=True)`.*

> **Outcome (P16-M, gate answered 2026-09-06):** Re-derived (`P16M1-18`): the `.tmp` sibling left on a forced replace failure; the same shape at four more writers (`P16M3-12`) and two direct writers (`P16M4-03`). fix-now, row P16R-F.

---

## What this does not decide

- **No fixes were made.** All nineteen are open.
- **`0145` SO2 stands untouched** — the stale prose in `case_store.py`,
  `deploy.py` and `interlock.py` is still named rather than edited, per the
  operator's answer and `0143` SO5's discipline.
- **The RC-4 verdict `a9fccf3` was not pushed.** `ci.yml` was re-read at
  `a9fccf3` and still has **no `paths:` filter** on `push`, so `0060`'s ruling
  holds: a lone verdict push regresses to `ahead 1` one commit later. It rides
  out on the next block's close.
- **Where these land is unsettled** — a record, an appendix to `0145`, or
  `DEF-nn` register rows. That is the operator's call.

## Part 2 — the hand-off register

Every item a record handed `P16-M` after `0145`, plus the three open register entries,
each with the block that owns its re-derivation. "Evidence" means the record offered it as
an instance of a pattern, not as a defect to confirm.

| Id | Source | Item | Owner | Shared with | Outcome (P16-M, gate answered 2026-09-06) |
|---|---|---|---|---|---|
| C1–C40 (the nineteen above) | `0145` SO-1, discharged 2026-09-04 | Re-derive each against the block's base commit; six are safety-critical (`run-block` §5) | **P16-M1** | C39's `PlcType.encode` half → M2; C9/C14/C28's route half (`routes/sitl.py:935`) → M4; C31's `check_case` at `cases.py:388` → M3; C27's executor landing and C13's contract pin → M5; C38's session-scoped `jobs.db` → M11 | Carried: all nineteen re-derived at `e8ccccb` by P16-M1, every one reproduces (C31, C36, C38 narrowed as their outcome lines say); the shared halves landed where the register sent them (M2 `P16M2-01/-02/-04`, M3 `P16M3-11/-14/-17`, M4 `P16M4-01/-06/-11/-13`, M5 `P16M5-03/-05`, M11 by census). Dispositions as answered above. |
| DEF-67 | register §1.3, `0152` D7 | Two cases sharing an id reach a run; `run.py:1084` overwrites the first timeline; the page refuses, the API does not | **P16-M1** | `replay.py:1067` `case_id(1)` → M3; `0152` D2's page-side renumbering (a duplicated rule, offered as evidence) → M7 | Carried: reproduced live at the executor (`P16M1-19`), by read at the replay (`P16M3-10`), by observation at the route (`P16M4-07`), and the page half confirmed as the only refusal (`P16M7-11`). fix-now, row P16R-D, record; register entry updated at execution. |
| DEF-69 | register §1.3, `0157` SO-1 | A promoted replay case binds a bare identifier; the deploy inventory is scope-qualified; `check_names` refuses on the happy path | **P16-M3** | `run.check_names` → M1 | Carried and WIDENED: reproduces import-only (`P16M3-01`), is the drafter's seam too (`P16M3-02`), has a nesting axis (`P16M3-03`), the executor half is correct (`P16M1-21`), and the seam is untested in all three modules (`P16M3-16`). fix-now, row P16R-C, record; the two gate decisions are answers 5 and 6. |
| DEF-64 | register §1.3, open, unowned since `P16-A` | The schema-agreement test is one-directional (model keys → schema only) | **P16-M5** | — | Carried and measured (`P16M5-04`): blind on 18 of 18 pairs, hiding no live drift. fix-now (test-only), row P16R-M; register entry closed at execution. |
| 0149-SO1 | `0149` SO-1 | Re-examine D4 (millisecond time model; resampling pushed to the executor; change-only write rule) and D2 (five rows and min/max egress) against the code as built; a finding either way is a candidate row | **P16-M3** | — | Answered in writing: D4's time model -- the change-only rule drops a ramp only with a deadband (`P16M3-05`, fix-now) and resampling drops nothing (`P16M3-21`, record-only); the axis and parse defects beside it (`P16M3-06/-07`, fix-now); D2's egress -- five verbatim rows leave per unmatched column (`P16M3-20`, candidate). Row P16R-H. |
| 0150-SO3 | `0150` SO-3 | Declaring `GET /<thing>/{job_id}/result` **is** proposing an accumulating producer; whether the gate checklist should carry that question is a review finding | **P16-M4** (count the producers; the eighth is `P16-H`'s) | the checklist half → `P16-M`'s gate | Answered by count (`P16M4-04`): five of eight producers have a `/result` address; the true sentence is wider (any per-job path written under the data directory). The checklist half was gate question 10, answered *the wide wording*; `0161` D11 carries it as the standing question. |
| 0150-SO4 | `0150` SO-4; `0151` D5/D6; `0152` D2; `0156` Context | The four-copy census pattern: nine test modules carry a `0150` flag; `test_verification.py`'s `test_the_product_now_has_six_agent_prompts` asserts seven; is one census per module the right shape? | **P16-M11** | `test_verification.py`'s hunk → M8 | Answered (`P16M11-12`): the registry total in four modules, the prompts in two plus README prose, `ERROR_HELP` in two; the three stale count names (`P16M11-05`, `P16M8-12`, `P16M10-11`) and the README (`P16M3-18`) proposed fix-now in row P16R-; the one-census-per-fact shape a candidate. |
| 0151-D2 | `0151` D2 | `P15B-08` is closed against `DEF-66`'s register entry (the cancel now reaches a running job); confirm where the defect lives | **P16-M4** | — | Answered (`P16M4-05`): DEF-66 is closed where the register put it; two residues are candidates at most; the `P15B-08` candidate bullet was narrowed at the gate (`P16M13-11`, answer 11). |
| 0153-SO2 | `0153` SO-2, `0155` (b) | A pin sweep must search `== {` and served-page `re.findall`, not only `len(...) ==` and bare integers; four instances confirmed | **P16-M11** (census) | M7 (the page's pins) | Answered (`P16M7-10`, `P16M11` C6): two page modules search raw bodies, all 37 positive pins code-backed today; the sweep shapes are recorded; one shared scanner is a candidate. |
| 0153-SO3 | `0153` SO-3, `0155` (b) | A page-wide fact asserted inside a panel-scoped test module (journey count, cancel set, hook name, a fourth) | **P16-M7** | M6 (`test_ui_skeleton.py`'s own page-wide counts) | Answered (`P16M7-08`, `P16M6-04`): fourteen page-wide facts in the four panel modules and none in the page-named module. Candidate (a move, not a rewrite). |
| 0154-SO1 | `0154` SO-1 | The frozen C# suite (`AutomationAI.Tests`, 9 files, 2,092 lines — `0154` says 86 tests, the attribute count at `854667e` is 68) has never been swept for assertions `0138`/`0142`/`0144`/`0145`/`0149`/`0150`/`0151` retired | **P16-M11** | — | Answered (`P16M11` C# sweep): after DEF-68 nothing `0138`-`0151` retired is asserted; residues `P16M11-14` (`0090`, waits for the thaw) and `-15`. Record-only / candidate. |
| 0154-SO3 | `0154` SO-3 | *forbidden beats write_set* is written in `CLAUDE.md` nowhere; promote it into *Before any push* — a finding here, an edit only at the gate (`0160` SO-2) | **P16-M11** | `P16-M` executes | Written (`P16M11-18`) and put as gate question 9 with SO-2's sentence (`P16M13-10`) beside it; answered *both sentences*, and `P16-M` wrote them into `CLAUDE.md` (`0161` D10). |
| 0155-a | `0155` Context 9 | `appendSitlChanges` writes DOM and is not in `test_no_new_view_uses_inner_html`'s 22-name tuple (`test_ui_generate.py:1451`); should the tuple be derived rather than hand-written? | **P16-M6** | M7 (the function itself) | Answered (`P16M6-03`): the tuple has 32 names, `appendSitlChanges` is not in it, and the file-wide markup pin already covers what the tuple pins -- the question dissolves. Record-only. |
| 0155-c | `0155` D1 | The `deadband` gap is a deliberate product limitation — evidence, not a finding | **P16-M3** | — | Evidence-only, as the register says; the page draws every case value as text (`P16-M7` Coverage). No entry. |
| 0155-SO2 | `0155` SO-2 | `sitl-roots-*` and `sitl-replay-*` must stay distinct; `test_ui_sitl.py:510`'s coverage of the folder editor depends on it and the pin passes either way | **P16-M7** | — | Discharged (`P16M7-09`): the wall is `test_ui_sitl_replay.py:547`, both directions. Record-only. |
| 0156-ctx | `0156` hand-off | The token-versus-import trap — a check whose clean exit code answers a different question — as evidence for 0150-SO4 | **P16-M11** | — | Evidence, applied (`P16M11-09`): one test reads another's list by substring. Candidate. |
| 0145-SO2 | `0145` SO-2 | Stale prose: `case_store.py:33` and `:246` (*"no caller until `P16-G`"*), `deploy.py:17` (*"the first controller write is `P16-G`'s"*), `interlock.py:39` (*"no executor (`P16-G`)"*) — still there at `854667e` | **P16-M1** (case_store, interlock) | M3 (deploy) | Carried (`P16M1-20`, `P16M3-17`): all four sites still name `P16-G` as future work at HEAD. fix-now (prose), row P16R-A. |
| 0158-oos | `0158` *Not decided* | Whether `sources.py:293`'s node path needs the seed-cap treatment `P16-R2` gave the walk | **P16-M9** | — | Answered (`P16M9-12`): the node path needs no pairwise treatment; the cut is by id where SELECTED promises caller order. Record-only (candidate if the promise must hold above the cap). |
| P15-dispositions | `review-p15/FINDINGS.md` lines 61–205, `0122` D1 | 76 fix-now dispositions were executed by Phase 15R; each record's *as-applied* claim is re-derived by the records lens, and the code lens meets the fix where it lives | **P16-M12** (`0122`–`0127` claims) | M8, M9, M10 (the fixes in code) | Answered (`P16-M12` checklist; `P16-M8/M9/M10` met-in-code lists): every as-applied claim in `0123`-`0127` lands, all 76 fix-nows sit on done rows, none contradicted. One seam `0125` D2 scoped out is `P16M10-01` (fix-now, row P16R-L). |
| DEF-60 / DEF-65 / DEF-66 / DEF-68 | register §1.3 | Closed entries whose closure a block can falsify in passing: DEF-60 at `P15R-K`, DEF-65 twice, DEF-66 at `P16-I2`, DEF-68 at `P16-I3` | **P16-M11** (DEF-65's line-ending pins, DEF-68) | M4 (DEF-66), M8 (DEF-60) | Answered: DEF-60 fixed as the register says (`P16-M8`); DEF-65 no third pin instance (`P16M11` C8) though `0145` D8 records a pre-push third occurrence (`P16M13-17`, record-only); DEF-66 closed (`P16M4-05`); DEF-68 present (`P16M11` sweep). |
| P16-J-drill | `v2-p16j-acceptance-drill.txt` line 1140 | *"Known defects met during the drill: none"* — informational; the drill did not reach any of the nineteen | — | — | Informational, as the register says; the drill reached none of the nineteen. No entry. |
