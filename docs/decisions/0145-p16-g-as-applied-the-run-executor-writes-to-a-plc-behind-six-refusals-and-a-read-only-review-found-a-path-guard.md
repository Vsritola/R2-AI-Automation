# 0145 - `P16-G` as applied: the run executor writes to a PLC behind six refusals, and a read-only review found a path guard nobody had asked for

- **Status:** accepted
- **Date:** 2026-09-03 (the session's local date; the machine-written captures in the
  evidence carry their own timestamps)
- **Block:** `P16-G`, lane `L2`, executing `docs/plans/v2/P16-G.md` as authored at
  `de010a9`, corrected at `0493fd3`, with its facts pinned at `03fc40a`. This is the
  record `0144` names the executing session as owing, in `0143`'s as-applied shape: the
  diff **as applied**, the arithmetic with both sides printed, the pins as they fired,
  the mutation drill, the points decided in flight, the deviations, and the hand-offs.
- **Model:** **Opus 5** (`claude-opus-5`) - checked **first** on entry, before the
  preconditions, and recorded in the evidence header. `0134` decision 5 routes execution
  for the rest of 4.0.0 to Opus 5. No fix budget was exhausted and no gate failed twice,
  so the *"recommend elevation to Fable 5"* sentence (`0134` decision 5 point 4) is
  **not owed** and is not carried. **The session did not halt.**
- **Helper agents:** the operator was asked at the gate and answered **"alone, plus
  read-only checks along the way"** - the same answer `P16-E` got, and again the
  broader of the options rather than the recommended one. Every file in this block was
  written by this session by hand. One **read-only** review Workflow ran over the
  finished, green tree: five lenses, two adversarial skeptics per candidate, requested
  on **Opus 5** because the account's Fable credit is exhausted. **No agent wrote,
  staged or committed anything in the repository** - proven by `git status --porcelain`
  captured before the agents started and again after, byte-identical (the agents wrote
  only into the session scratchpad, which is `0119`'s expected behaviour). What they
  found is decision 8, and **it is the most valuable thing in this block**.
- **Safety-critical:** **yes**, and more so than `0144` decision 9 anticipated. This is
  the first controller write in the product, so the interlock and the apply-gate
  reasoning both apply; and the review found that the block had also, without noticing,
  put a **caller-supplied value into a filesystem path** - `run-block` section 5's
  fourth named surface. See decision 7.
- **Cites:** `0144` (all twelve decisions), `0143` SO1/SO4/SO5, `0142` D2/D5/D7,
  `0139`, `0138` D2/D4/D5/D6/D8, `0137` D8, `0136` D3/D4/D6, `0135`, `0134` D2/D3/D5,
  `0132` D4/SO3, `0131`, `0130` D2/D3/D5, `0128` D2/D3/D4, `0119` D7, `0101` D3/D4,
  `0097` D5, `0096` D5, `0087` D3/D7, `0080` D2/D3/D5, `0060`, `0042` D2/D3, `0038` D4,
  `0032` D1, `0030` D6, `0027` D3, `0026` D8, `0020` D6, `0011`, `0007`.

---

## Context - measured at `0493fd3`, before the first edit

`scripts/tools/precheck.py` was run against the brief before anything was touched and
answered **25 facts, 25 OK, 0 DRIFT, 0 BASELINE-UNAVAILABLE, 0 TIMEOUT**. The evidence
reproduces that answer from a throwaway worktree at the base commit rather than
re-running it in the working tree, because a re-run now reports DRIFT on precisely the
facts this block exists to change - and that drift is the deliverable, not a
precondition.

The tree was clean and **ahead 3**: `03fc40a` (`P16-E`'s RC-4 verdict), `de010a9` and
`0493fd3` (this block's brief and `0144`).

---

## Decision 1 - what landed

Two new product modules, two new test modules, and edits to six existing test modules
whose pins the ninth registration and the retired refusal moved.

**`backend/app/sitl/run.py`** - the engine. The three run-result wire models moved here
verbatim from the route (`S1`) and are re-exported from `routes/sitl.py` under their own
names, so every importer resolves unchanged; `SitlRunRequest` stayed in the route,
matching `SitlDeployResult`/`SitlDeployRequest` one module over. Ten error-code
constants as quoted literals, so the census sees them. The approval comparison, the
digest comparison, the deploy binding, the name check, the value check, the clock, the
case runner and the task.

**`backend/app/sitl/run_store.py`** - the **seventh** accumulating producer, which its
own module docstring says out loud (`0096` decision 5's form). One file per run,
`sitl-runs/{job_id}.json`, written through a sibling temp file and `os.replace`. The
document holds `{result, timelines}`; the route serves `result` alone, so the served
body is exactly the frozen schema and no wider.

**`routes/sitl.py`** - `POST /sitl/run` submits instead of refusing;
`GET /sitl/{job_id}/result` resolves the stored file; `_refuse_after_preflight` lost its
third arm and was **renamed** to `_refuse_unreachable_or_stopped`, so the name cannot
outlive the behaviour.

**`main.py`** - the ninth registration, `JobClass.READ`.

**`cases.py`** - `requirements_digest` narrowed to exclude `source` (`0144` decision 4).

**`app.js`** - ten sentences added, one removed, one re-trued.

---

## Decision 2 - the order of the refusals, as applied

`0144` decision 8 row 4 fixed the order and this is it, unchanged, inside the task:

```
require_simulation_target        (again, at lease time -- 0132 SO3)
  -> no other sitl_run job holds this target      (0144 D12)
  -> the approved-case comparison                 (0144 D2)
  -> the requirements digest                      (0144 D4)
  -> the deploy binding and its resolved inventory (0144 D3)
  -> open_ads_connection
  -> symbol_info and check_value for EVERY case   (0144 D6)
  -> the first write
```

`E8` drives each stage with **every later stage set up to fail as well** and asserts the
earlier code wins - six assertions - because a test that drove each refusal in isolation
would pass just as well if the order were reversed. All six happen with **zero `Write`
frames for a case variable**, read off the wire from a recording double rather than
inferred from a status code.

**The guard's refusal travels in `deploy.DeployRefused`**, not in this block's own
failure class. `require_simulation_target` raises `APIException`, which is not an
`ExecutorError`, so a `SitlRunFailure` wrapper would still have lost the guard's code to
the executor's blanket `ERR_JOB_FAILED`. `0144` decision 8 row 3 called this and the
route test asserts the code **on the row**.

---

## Decision 3 - the arithmetic, both sides printed

- **Envelope: unmoved.** 34 paths, 43 schemas, `API_VERSION` `1.0.0`, the seven `sitl`
  paths. `deploy_job_id` is an added OPTIONAL property on the hand-written
  `SitlRunRequest.schema.json` and on its model; `required` stays `["target_id",
  "cases"]`.
- **Census: 84 - 1 + 10 = 93**, both directions green. Ten coined, one retired, and
  **one existing sentence re-trued** - `ERR_SITL_RESULT_NOT_READY`'s said nothing could
  run a simulation in this version, which this block falsifies. A census that only
  counts would not have caught that, which is why `0144` named it as prose to re-read.
- **Producers: 6 -> 7** in `PROGRESS.md`'s retention paragraph, `0144` cited beside
  `0096`, `0097` and `0138`. The deferral is **extended, not resolved**.
- **Registry: 8 -> 9.** Three assertions across two modules moved, exactly as `0144`
  decision 11's sweep predicted, including the positional `names[-1]` pin - which is now
  asserted by INDEX so a tenth registration cannot silently take the eighth's place.
- **Suite: 2178 -> 2233.** ruff 0, mypy 0.

---

## Decision 4 - the mutation drill: thirty-two mutations, thirty-two caught

Every new pin broken once, run against the narrowest `-k` its exit criterion names,
restored by SHA-256, with `__pycache__` cleared before every run because a same-length
mutation is otherwise masked by a cached `.pyc`. The harness asserts that each needle
matched exactly once and that the file actually changed, so a stale needle is a loud
`HARNESS-FAILURE` rather than a silent pass.

**Two things the drill found that the tests had not.**

- **M25 SURVIVED on the first run.** The conditional in `release_target` - which stops a
  refused run from freeing the holder's claim - is **unreachable through the task**: a
  failed claim raises before the `try` whose `finally` releases. The test looked like it
  covered the conditional and did not. It is now pinned directly, and the test says why.
- **M29 and M30 SURVIVED, and the finding is about the design.** The path guard added in
  decision 7 has two halves, and for every input a request body can carry **either alone
  refuses all of them** - so dropping one leaves the other holding and the mutation
  survives correctly. They are collapsed into one mutation that drops both, which is
  what the pin can honestly claim to catch. The redundancy is recorded rather than
  dressed up as coverage; the reach the containment half adds alone is a link inside the
  staging folder, which needs privileges CI may not have and is therefore **stated as a
  limitation rather than pinned**.

---

## Decision 5 - the points decided in flight, each with the test that pins it

`V1_SLICE_MASTER_PLAN.md` section 6.4's bar: reversible, no public contract added, the
test named. Decision 7 is the one that did **not** qualify and is written separately.

1. **The clock is a module-level dataclass and free functions taking the connection**,
   not an object holding it. `test_hygiene_the_connection_is_never_stashed_where_the_pin
   _cannot_see_it` is why: the AST allowlist recognises a connection by the NAME it is
   bound to, so a connection on `self._connection` would put every call it makes out of
   the pin's sight. The pin would have been a pin over nothing.
2. **The AST allowlist collects names three ways** - bound by the `with`, annotated in
   an assignment, or a parameter annotated `AdsConnection` - because the writes happen
   in helpers, and a pin that saw only the `with`-bound name would have seen none of
   them.
3. **A wait's safety stop is wall-clock seconds, not a read count.** See decision 8.
4. **`ERR_SITL_RESULT_UNREADABLE` is defined in `run.py`**, beside the writer that can
   produce the situation, and imported by the route - so `E12`'s claim that all ten new
   codes are quoted literals in the new modules is true as written.
5. **The retired code is not spelled anywhere under `backend/app/`**, its own
   retirement comment included. `E7` greps this tree for the token and a confession
   quote would have re-planted the literal it proves gone.

---

## Decision 6 - the deviations from the brief, each with its reason

1. **`backend/tests/test_sitl_cases.py` was in `write_set` and was not edited.** `F11`
   expected a new digest test there; it landed in `test_sitl_run.py`'s `digest` group
   instead, which is where `E2`'s own proof command looks for it. `write_set` is a
   permission, not an obligation. The two pre-existing digest tests are unchanged and
   green, which `E2` also requires.
2. **`E14` says the permitted edits are two test functions in `test_sitl_deploy.py` and
   two assertions in one function in `test_sitl_cases_route.py`.** The second is
   **three** assertions, not two: the count pin, the positional pin, and one added
   asserting the ninth by name. Neither module gained an import.
3. **`E11`'s clause that the `openapi.json` diff "removes only the retired code's
   description text" is false as landed**, in two ways, both additive: the `/sitl/run`
   `400` description gained a sentence saying where the run's own refusals are decided,
   and the `/sitl/{job_id}/result` `404` description gained the third code. The second
   is not optional - see decision 8.
4. **`E16` lists eighteen mutations; thirty-two ran.** Fourteen were added as the review
   fixes landed and as the forbidden-method drill was expanded to one mutation per
   method.

---

## Decision 7 - a path guard the block introduced without noticing, and the record it owes

**`run-block` section 5 lists path guards as safety-critical.** This block created one
and did not see it.

Every store in this product is path-safe by construction, and each says so:
*"the path is derived from the job id and never caller-supplied, so there is no
path-containment policy here to get wrong."* **`0144` decision 3 ended that guarantee**
by putting `deploy_job_id` on the request body, and the first implementation joined it
straight in:

```python
resolve_data_dir() / STAGING_DIRNAME / deploy_job_id / MANIFEST_FILENAME
```

Measured on this machine before anything was changed:

```
base / "../../../etc"    -> ...\sitl-staging\..\..\..\etc\MANIFEST.json
base / "C:/Windows/Temp" -> C:\Windows\Temp\MANIFEST.json          # base GONE
```

**The traversal is not the dangerous case; the absolute one is.**
`Path.__truediv__` with an absolute right-hand side **discards the left side entirely**,
so a request body could point the deploy-record read at any directory on the machine.
The exposure is bounded - the file must still validate as a `SitlDeployResult`, be
`verified`, and name this target - but it is a caller-chosen file read on the
controller-write path, and the refusal that the deploy's inventory bounds a run is
exactly what it lets a caller aim.

**The guard is `deploy_manifest_path`, two halves:** a whole-string `[A-Za-z0-9._-]+`
match, which makes a separator, a colon and therefore an absolute or UNC path
*unspellable* rather than merely checked for; and a containment check that the resolved
path sits exactly one directory under the staging root. It refuses through the
**existing** `ERR_SITL_RUN_DEPLOY_NOT_FOUND` - no new code, because the remedy is the
same sentence and a separate code would only tell a caller which of the two it was.

**The pin is not that a refusal happens** - a refusal can happen for the wrong reason.
It is that a record which *would* have been accepted, planted where the traversal
points, is **not reached**.

**Why this is a decision section and not a line in decision 5.** It touches a
safety-critical surface, so `0020` decision 6 says it takes a record however reversible
it looks. It is recorded here rather than halted on because the design question was
already settled - `0144` decision 3 says the id names a `sitl_deploy` job - and
constraining the value to what that sentence already means adds no public contract. **A
later block that widens what `deploy_job_id` may name reopens this.**

---

## Decision 8 - what the read-only review found, and what was done with each

Five lenses over the finished, green tree - safety, correctness, contract, brief
conformance, test honesty - then two adversarial skeptics per candidate. The lenses
returned **40 candidates**. **The verify phase did not finish**: the session reached its
limit with 39 verdicts recorded and the workflow was stopped, so **the candidates were
never filtered by the harness**. Everything below was instead **re-derived by hand
against the tree**, which is the rule that matters and the reason the ones that landed
are real.

**Seven were re-derived, confirmed and fixed.** Each is pinned by its own drill
mutation.

| Found | Disposition |
|---|---|
| **`deploy_job_id` is joined into a path with no containment; an absolute value discards the base entirely** | **Fixed.** Decision 7 above. Two lenses found it independently. |
| **The `@model_serializer` added to fix the queue round trip collapses `SitlStimulusStep`/`SitlExpectation`'s SERIALIZATION schema to a bare `{"type": "object"}`** | **Fixed by reverting it.** Pydantic derives the serialization schema from the serializer's return annotation, so every property and `additionalProperties: false` were lost from the schema FastAPI derives for `GET /sitl/cases`. `contracts/openapi.json` is hand-written, so **no test could have caught it**. The round trip is fixed on `SitlRunRequest.model_dump` instead - one model, in the route module this block owns. |
| **`_expect` abandoned a `within_ms` deadline after 200 reads and reported the case `fail`** | **Fixed.** A silent false FAIL: an expectation the PLC would have satisfied came back as a failed test, byte-identical to a genuine failure, with nothing in the timeline saying the tool gave up. It is now an `error` with a timeline entry that says so - matching `wait_cycles`, whose asymmetry with it is what the lens noticed. |
| **The bound was a READ COUNT, so an ordinary wait errored** | **Fixed.** 200 reads is not a duration: a `wait` of 1000 ms against a 10 ms cycle needs about 1000 ms of real time and thousands of round trips. The bound is now a wall-clock **safety stop** with a sleep between polls. Wall time still never tells the clock what time it is - the target's counter does, and every deadline is still computed in simulation milliseconds. |
| **The connection allowlist permitted `write_by_handle`** | **Fixed.** `run.py` calls exactly three methods; the pin permitted seven, and `get_handle` + `read_by_handle` + `write_by_handle` are a complete alternative write path that takes RAW BYTES and that `check_value` would never see. The pin existed to catch that regression and would have blessed it. Narrowed to the three. |
| **`GET /sitl/{job_id}/result` draws a third code the document does not declare** | **Fixed.** `0026` decision 8's *"the error half is owed"*: `ERR_SITL_RESULT_UNREADABLE` is now in the `404` description beside the other two. |
| **`DEF-65`, third occurrence: a new hygiene test asserted a checkout's line endings** | **Fixed.** `assert b"\r" not in raw` over bytes read from disk passes locally and reds `windows-latest` under `core.autocrlf=true`. The encoding half is checkout-invariant and stays; the line-ending claim moved to the evidence, where `git ls-files --eol`'s INDEX column answers the same on every machine. **This one would have cost a red push**, which is what DEF-65 cost twice before. |

**One more was found by this session, before the review, and belongs beside them:** a
non-finite reading could be stored and then not served. `check_value` refuses `NaN`
going IN, and nothing stopped one coming OUT - a real `REAL` can hold `NaN`, `json.dumps`
allows it by default and `json.loads` reads it back, so the run **succeeds**, and then
starlette's `JSONResponse.render` passes `allow_nan=False` and the result address answers
500 for a run that worked. Reproduced outside the product before a line was changed.
`json_safe` converts at the one entry point.

**The remaining candidates are NOT dispositioned, and this record says so rather than
implying they were.** They are preserved verbatim outside the repository at
`~/.claude/projects/C--Users-maddv-Projects-R2-AI/a8c44bee-66dd-4825-9032-3b288c9b00b4/p16g-review-findings.md`,
with the raw journal beside them. They are unfiltered lens output: in this block alone,
several claims that looked solid dissolved on a second look. **Standing obligation 1
below carries them.** The ones worth reading first, none of them yet verified: a
`tolerance` on a `BOOL` or `STRING` variable can never be met; the `Wire` recorder cannot
see a `WriteControl`, so *"nothing was written"* would pass on a run that halted the PLC;
the atomic-write claim is a source-text grep its own docstring satisfies; the re-aimed
deploy test may leave a leasable `sitl_run` row for a later test; an approved `STRING`
carrying a character outside windows-1252 reaches the controller as `?`; and the digest
refusal reads the case document a second time.

**The pattern worth naming.** `P16-E`'s review earned its keep on a green tree and this
one did the same, twice over: **two of the seven confirmed findings could not have been
caught by any test in this repository** - the serialization-schema collapse, because
`contracts/openapi.json` is hand-written and nothing generates it; and `DEF-65`, because
it passes on every developer machine and only reds in CI. A passing suite is not
evidence that a review would find nothing.

---

## What this record hands the rows that follow, as facts

No `P16-I`, `P16-J`, `P16-K` or `P16-L` brief exists, so these live here until each is
authored (`0085` decision 3).

- **To `P16-I`** (the page): `0144` decision 10's hand-off stands unchanged, plus two
  things this block settled. `SitlObservation.value` can be the **string** `"NaN"`,
  `"Infinity"` or `"-Infinity"` where the reading was non-finite - render it as text,
  not as a number. And a case whose status is `error` may mean *the tool gave up on a
  timing deadline*, not *the expectation failed*: the distinction is in the timeline,
  which has no read address, so the panel should show the message rather than only the
  status.
- **To `P16-J`** (the acceptance drill): a full pass is register -> deploy and activate
  -> draft -> approve -> run -> read the results, and every step has an address.
  `sitl-runs/` accumulates and nothing cleans it up, by design.
- **To `P16-K`** (the bench): the value-check table is what a real controller's
  `symbol_info` will be measured against, and a real symbol declared as a structure, an
  array or an enum has **no codec** and refuses. Two more for that drill from this
  block: confirm a real runtime serves
  `TwinCAT_SystemInfoVarList._TaskInfo[1].CycleCount` and `.CycleTime` under those exact
  names - **the whole clock depends on it and only the double has been asked** - and
  confirm that `MAX_WAIT_S` is generous enough for a real cycle time.
- **To `P16-L`** (the release): the census is **93**, the prompt count is six, the
  envelope is 34 paths and 43 schemas, and `API_VERSION` is unmoved.

---

## What this record does NOT decide

- **No retention rule** for `sitl-runs/` or any other producer. `0038` decision 4's
  deferral is extended, not resolved.
- **No read address for a timeline.** `SitlResult.observed` is what a page renders; the
  timeline is named by a reference nothing resolves, and that limitation is stated in
  `run_store.py` rather than left to be discovered.
- **No draft-time type check.** `0142` decision 7's candidate row is unmoved - though
  this block now says exactly what a run refuses, which is what that row was waiting for.
- **No `DEF-66` fix.** A run that takes minutes is exactly what a page cancel cannot
  stop, and `routes/jobs.py` was forbidden here.
- **No cross-process lock and no new `JobStore` method.** `0144` decision 12's hold is
  one process wide, which is the whole product (`0011`).

---

## Standing obligations this record opens or leaves standing

1. **The read-only review's remaining candidates are unfiltered and undispositioned.**
   The verify phase did not finish. They are preserved at the path in decision 8. **A
   later session must re-derive each by hand** - not act on the lens text - and either
   fix, refute or record it. This is the one obligation this block leaves open that a
   reader could otherwise mistake for finished work.
2. **`case_store.py`, `deploy.py` and `interlock.py` carry prose this block falsified.**
   All three are `forbidden` here, so the stale sentences stand: `case_store.py:33` and
   `:246` say `load_approved` has *"no caller until `P16-G`"* (it now has one),
   `deploy.py:17` says *"the first controller write is `P16-G`'s"*, and
   `interlock.py:39` lists *"no executor (`P16-G`)"* among the package's absences. Named
   rather than edited, which is `0143` standing obligation 5's discipline; a later block
   that unfreezes any of them should true them in passing.
3. **A run leaves values on the controller and nothing records which.** `0144`
   decision 7 is deliberate and the `ERROR_HELP` sentence says so in the engineer's own
   words, but a cancelled run stores no results at all, so the values it wrote are
   knowable only from the job's step text. Worth a row if `P16-J` finds it awkward.
4. **`0143` standing obligation 5 is intact and was not spent.** `0144` decision 11's
   sweep named six test modules and all six were edited; **no seventh was needed**, so
   the halt rule was never reached. That is the first block in this phase where the
   `forbidden` list was drawn from a sweep rather than inherited, and it is why.
