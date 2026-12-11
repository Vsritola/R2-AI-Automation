# 0144 — `P16-G`'s gate: a run executes only approved cases, the deploy inventory bounds it, every value is checked before the first write, and Opus executes

- **Status:** accepted
- **Date:** 2026-09-03
- **Block:** `P16-G`, lane `L2` — **authoring only.** This session authors this record and
  `docs/plans/v2/P16-G.md`, fills the row's `spec:` field, restates the row, and edits
  nothing executable. **It stages no product change, ticks nothing and closes nothing.**
  Execution runs in a fresh session under `0080` decision 3.
- **Model:** Opus 5 (`claude-opus-5`) — checked **first** on entry and recorded here.
  `0134` decision 5 puts brief *authoring* on Fable 5 and *execution* on Opus 5; the
  account's Fable credit is exhausted, so this authoring half ran on Opus under the
  same per-row override the operator took at `P16-D`'s gate (`0136` decision 1) and
  again at `P16-E`'s fourth session (`0142` header). **The deviation is named rather
  than absorbed.** It moved no gate answer: every determination below that was *put* was
  put in plain language with costed options and answered, and the ones that were **not**
  put — decisions 8 to 11 — say so in their own first line.
- **Decided by:** the operator, at this gate, on 2026-09-03, in **three rounds — four,
  four, then one** — of plain-language questions with costed options and a named
  recommendation each. **All nine came back on the recommendation at the first put.**
  Seven of the nine are the numbered decisions below; the eighth was the **session
  shape** (author here, execute in a fresh session), which the *Block* line above
  records rather than a decision section; the ninth is **decision 12**, put *after* the
  read-only review of the drafts found a safety question this gate had not covered.
  Decisions 8 to 11 are **stated, not put** and are labelled as such.
- **Supersedes / amends:** nothing frozen. It **discharges** `0138` decision 5's
  hand-off (how a run is bound to a deploy), `0143` standing obligations 1 and 4 (the
  requirements digest), **`0137`'s hand-off to `P16-G` — the sentence *"`write_symbol`
  takes a typed Python value and validates nothing about JSON-typed input … so the
  executor coerces and checks a case's value against the symbol's type before calling
  it"* — and that record's review finding 7**, refuted there and handed here, and
  `0139`'s no-write hand-off. It **retires** `ERR_SITL_NO_EXECUTOR`, on the precedent
  `0136` decision 4 set when it retired `ERR_SITL_NO_TRANSPORT`.

---

## Context — measured this session at `03fc40a`, not carried from `0128`, `0138` or `0142`

`P16-G` is the row `PROGRESS.md` describes as *"the `/sitl/run` executor: the stimulus
and expectation engine producing `SitlResult` and its timeline"*. It is the **first
controller write in this product**, a sentence four records have now written forward
(`0137`, `0138` decision 4, `0139`, and `PROGRESS.md`'s `P16-F` row).

What exists at `03fc40a`, derived rather than recalled:

- **`POST /sitl/run` refuses, always.** It validates a typed `SitlRunRequest`, calls
  `require_simulation_target`, pre-flights, and then raises through
  `_refuse_after_preflight` — three refusals in `0136` decision 4's order, the third
  being `ERR_SITL_NO_EXECUTOR`. **No job row is created**; that is `DEF-63`'s fix
  (`0131`). `SITL_RUN_TASK_NAME = "sitl_run"` is defined at `routes/sitl.py:125` and
  registered under **no** task.
- **`GET /sitl/{job_id}/result` always answers `404`.** Its own docstring says why:
  nothing writes a `result_ref` onto a `sitl_run` row, so *"no results yet"* is true of
  every SITL run job there can be.
- **Eight task registrations** in `main.py`; the eighth is `P16-E`'s case drafter.
  `test_sitl_deploy.py:1316` reads `assert len(names) == 8`.
- **The client is complete.** `open_ads_connection(target)` yields an `AdsConnection`
  with `read_symbol` / `write_symbol` over ten PLC types, `symbol_info`, `read_state`,
  `write_control`, the four handle operations, and `request` for anything else.
- **The case store is complete and has no consumer.** `case_store.load_approved()`
  refuses a set that is not approved and **has no caller** (`0143`).
- **The deploy record is complete.** `SitlDeployResult` carries `inventory`, `resolved`
  and `missing`, stored at `<data dir>/sitl-staging/<job_id>/MANIFEST.json`.
- **The envelope is 34 paths and 43 schemas**, `API_VERSION` `1.0.0`, the `ERROR_HELP`
  census **84**.

### The contradiction this gate found, and it is the reason decision 2 exists

`SitlRunRequest` carries its cases **inline**, and the comment above the model at
`routes/sitl.py` says why, in terms:

> `cases` are carried inline rather than named by id: nothing stores a `SitlTestCase`,
> so a `case_ids` field would be one the machine cannot act on.

That was written at `P16-A` on 2026-09-01 and it was true then. **`P16-E` shipped the
store on 2026-09-03** — `sitl-cases.json`, the fifth fixed-key file, with a
draft-then-approve gate whose whole purpose `0143` states outright: `load_approved()`'s
refusal *"is what stands between a model's reply and a controller write."*

So at `03fc40a` the two halves do not meet. The approval gate exists, is the strictest
place the human review step could sit, and **nothing is obliged to pass through it**:
the frozen body admits any well-formed case. That is not a defect in either block — each
was right when written — it is the seam between them, and it falls to the first block
that can close it. This one.

`P1-F`'s shape exactly, and the argument for budgeting a brief-authoring session's
discovery generously: the authoring session is the first that has to act on every
clause at once.

---

## Decision 1 — read-only helpers were put and granted; what ran

**Answer: "Read-only helpers".** Put in the first slot of the first round even though
`0134` decision 5's standing 4.0.0 ruling already permits them while a brief is written,
because the 2026-09-01 ruling says to ask every session whatever the prompt or the
setting says. Two uses were named in the option text: a review of the drafted brief, and
a read-only sweep for count pins and no-write pins this block would break.

**They ran on Opus 5, not Fable, and the option text said so before the answer was
given** — the account's Fable credit is exhausted. `model: 'opus'` was passed explicitly
on every call, because an agent type brings its own model otherwise
(`0133`'s lesson).

**Why the sweep was one of the two named uses.** `P16-E` was bitten **twice in one
block** by a count pin over a global singleton, in a module its brief never listed
(`0142` decisions 8 and 10), and `0143`'s own hand-off says to re-derive *every* pin that
globs a shared surface rather than only the ones that count the thing you are adding.
This block moves five such singletons at once — the task registry, the `ERROR_HELP`
table, the error-code constant set, the data directory's producer list, and the
no-write AST allowlist — so a sweep is cheap against the cost of a mid-block halt.

**What ran:** one read-only Workflow — five lenses, then two adversarial verifiers per
candidate, **45 agents, 40 candidates, 24 stood, 16 refuted**. Its findings and their
disposition are the section below decision 11. The brief review is the second named use
and runs before the commit that carries both files.

Guarded the way `0138` decision 1's were: `git status --porcelain` was empty before the
sweep and, after it, showed only this record — no helper wrote anything. Nothing a helper
reported was written into this record or the brief without being **re-derived by hand
against the tree first**, and two claims did not survive that (below).

---

## Decision 2 — a run executes only cases a person approved, and it checks by comparison

**Answer: "Refuse unapproved cases"** — the recommendation, put with the Context
contradiction above stated in the question itself.

**The rule.** Before anything reaches the controller, the run reads the stored approved
set through `case_store.load_approved()` and requires **every case on the request body to
be present in it**. A body carrying a case that is not in the approved set refuses the
**whole run**; a body sent when no approved set is stored refuses too, with a different
code, because the two need different remedies.

**Why comparison rather than lookup, and why the frozen body does not move.** The
alternatives were both worse:

- *Removing `cases` from the body and taking the stored set implicitly* is a contract
  **removal**, which `0128` decision 3 forbids for this release — the envelope opens by
  addition only — and it would break a caller that already sends what the schema
  requires.
- *Adding a `case_ids` field and keeping the inline path* leaves **two** entry paths to
  guard, and the one that is wrong is the one nothing exercises until it matters —
  `case_store.load_approved_at`'s own docstring makes that argument about a duplicated
  approval check, one function over, and it applies here unchanged.

Comparison keeps one path, changes no contract, and makes the guarantee exact: **what
reaches the controller is a document a person read and approved**, byte for byte.

**The comparison is by equality over a sequence, never by set membership.**
`SitlTestCase` is `frozen=True`, so pydantic gives it `__hash__` — but `SitlSetupWrite.
value` and `SitlExpectation.expected_value` are typed `Any`, and the frozen
`SitlTestCase.schema.json` types them `{}`: a JSON array or object is a legal value as
far as the schema is concerned, and hashing one raises `TypeError`. A set-membership
check would therefore crash on input the schema admits, inside the guard that exists to
refuse bad input. The brief fixes `posted in approved_tuple` — `==` down the tree — and
pins it with a case whose value is a list.

**`==` is not byte-identity, and the gap is closed by decision 6 rather than left.** Run
against the real models this session, not reasoned about:

```
SitlSetupWrite(var="P.x", value=True) == SitlSetupWrite(var="P.x", value=1)   -> True
SitlExpectation(expected_value=1)     == SitlExpectation(expected_value=1.0)  -> True
hash(<a case whose value is [1, 2]>)  -> TypeError: unhashable type: 'list'
```

Python's own numeric tower makes `True == 1` and `1 == 1.0`, and the value fields are
typed `Any`, so a posted case can satisfy the approval comparison while differing from
the approved document in the *type* of a value. That is not a hole, because **decision
6's check runs against the posted value, not the stored one**: a `1` offered for a `BOOL`
is refused for not being a `bool`, and a `True` offered for an `INT` is refused by the
explicit `bool` exclusion. The one pair that survives both — `1` where `1.0` was
approved for a `REAL` — encodes to identical bytes on the wire, so there is nothing to
refuse.

The block **pins this rather than relying on it**: the approval group asserts the
conflation exists, and the value group asserts each conflated form is refused. Two guards
covering one gap, named, which is what `0142` decision 11 did for the forgeable code
section one block ago.

**What this does not claim.** It does not claim the approved cases are *good* cases.
`0143` already said the human review step is what judges that, and nothing here changes
it.

---

## Decision 3 — a run is bound to a deploy by an optional id, else by the newest verified one

**Answer: "Optional id, else newest"** — the recommendation.

`0138` decision 5 handed this row a binding sentence, from the option text the operator
chose at that gate: *"The run block then refuses a test step that names a variable
outside that inventory."* `0138` deliberately did **not** pre-answer how a run finds the
deploy whose inventory bounds it, and said so. This is that answer.

**The shape.**

1. `SitlRunRequest` gains **one optional field**, `deploy_job_id: str | None = None`.
   An addition to a request body, which `0128` decision 3 permits; the field is optional,
   so every body valid today stays valid.
2. Given, it must name a `sitl_deploy` job whose stored record has
   `status == "verified"` and whose `target_id` equals the run's. Anything else refuses
   with `ERR_SITL_RUN_DEPLOY_NOT_FOUND` — one code covering *no such deploy*, *not
   verified* and *a different target*, because the remedy is the same sentence in all
   three and the message names which it was.
3. Omitted, the run scans `<data dir>/sitl-staging/*/MANIFEST.json`, keeps the records
   whose `target_id` matches and whose `status` is `verified`, and takes the one whose
   manifest file has the **latest modification time**, breaking a tie by job id so the
   choice is deterministic. None found refuses with `ERR_SITL_RUN_NO_DEPLOY`.
4. Every `var` named by a case's `setup`, `stimulus` and `expectations` must be in that
   record's **`resolved`** tuple. Not `inventory` — `resolved` is the subset the runtime
   actually answered for, and a name in `missing` is precisely the case `0138` decision 5
   wanted refused. A name outside it refuses with `ERR_SITL_RUN_VAR_NOT_DEPLOYED`,
   naming the case, the variable and whether it was `missing` or absent from the
   inventory altogether.

**Why mtime and not a timestamp on the record.** `SitlDeployResult` carries
`verified_after_s`, a *duration*, and no timestamp; `JobStore` exposes `get_job` and
`get_job_async` and **no list operation**, so "the newest deploy job for this target"
cannot be asked of the job store without adding a method to it. Adding one to serve an
ordering is a public surface for a convenience, and the file the record already writes
carries its own time. The brief says this out loud so a later block that adds a listing
API knows this is the caller to re-point.

**Why not ask the controller instead** — the third option, declined. It is the truth at
that instant, and it is less machinery. But it drops `0138` decision 5's ruling, and it
loses the message that matters: *the project you staged never declares this name* is a
different problem from *this PLC does not know it*, and only the deploy record can tell
them apart.

---

## Decision 4 — the requirements digest is narrowed, then compared, and a mismatch refuses

**Answer: "Fix it, then refuse"** — the recommendation. This discharges `0143` standing
obligations **1** and **4** together, which is why they were put as one question.

**The flaw, stated as measured.** `cases.requirements_digest()` hashes
`[item.model_dump(mode="json") for item in requirements]` over `Requirement`, whose
fields are `id`, `text`, `kind`, `source`, `formalizable` and `formal_property`.
`source` is a **job locator** — it names the extraction run the text came from, not the
text. So re-extracting word-identical requirements under a new job id moves the digest,
and a comparison written against today's derivation would refuse every run after any
re-extraction, for nothing. `0143` standing obligation 4 says exactly this and says
`P16-G` is what makes it matter.

**The narrowing.** The digest is taken over the same tuple, in the same order, with
`source` **excluded** and every other field kept. `id` stays in: it is
`REQ-{index:03d}`, assigned positionally by the package and never by a model, so it is
stable across a re-extraction of the same text in the same order — and if the *order*
changed, the digest should move, because a positional review was written against that
order. The function's own docstring already says it is order-sensitive on purpose; that
property is unchanged.

**The comparison.** When a run starts, it recomputes the digest over the requirements
`load_approved()` returns *now* and compares it against the `requirements_digest` stored
on the approved case set. A mismatch refuses the whole run with
`ERR_SITL_RUN_REQUIREMENTS_CHANGED`, before any connection is opened. A stored digest of
`None` — the field is nullable and a set drafted with no digest is legal — is **not** a
mismatch and does not refuse; it is an absence, and refusing on it would invent a rule
this record did not make.

**Why refuse rather than warn**, the second option. It is the same answer `P16-E`'s gate
gave one block ago for the same shape: a generation whose selected code went stale is
refused, not annotated (`0142` decision 2). A warning on a result an engineer reads
*after* the controller has been written is a warning that arrives too late to be a
guard, and this is the last gate before a PLC write.

**A consequence the brief must carry.** Narrowing the derivation invalidates digests
already stored. Nothing compares them today, so nothing breaks — but a case set drafted
before this block and run after it will refuse. The brief says so and the executing
session records it; the remedy is re-drafting, which is one click on the page `P16-I`
builds and one `POST` until then.

---

## Decision 5 — one file per run, the seventh accumulating producer

**Answer: "One file per run"** — the recommendation, put as a gate question because
`0087` decision 7 makes a new accumulating producer under the data directory
**halt-grade**: a block proposing one halts and takes its own record. This is that
record, taken at the gate so the executing session does not halt mid-block — `0096`
decision 5's precedent, and `0097` decision 5's and `0138` decision 8's after it.

**The shape.** `<data dir>/sitl-runs/<job_id>.json`, written once when the batch
finishes, through a sibling temp file and `os.replace` (`P15R-G`'s shape, which
`staging.write_manifest` and `verification.store.write_report` both already use). The
document holds the served `SitlRunResult` **and** each case's full timeline, which the
served model has no field for:

```
{"result": {<SitlRunResult>}, "timelines": {"CASE-001": [<entries>], ...}}
```

`GET /sitl/{job_id}/result` reads the file and serves `result` alone, so the served body
is exactly the frozen schema and no wider.

**The `result_ref`** is `ref://sitl-run/<job_id>`, following `ref://generated-code/`,
`ref://sitl-deploy/` and the one shape this repository uses.

**`SitlResult.timeline_ref`** is `ref://sitl-run/<job_id>/<case_id>` — the run's own
`result_ref` extended by the case id, naming that case's entry inside the stored
document. The frozen schema types the field `string` with no pattern and describes it as
*"Reference path or ID to the full simulation log timeline"*, so the form is this
record's to fix.

**One thing the sweep found and it changes what the brief must do.**
`test_envelope_freeze.py:2601` and `:2607` populate the round trip with
`timeline_ref="sitl/job-1234abcd/CASE-001.jsonl"` — a **per-case `.jsonl` file** under a
`sitl/` folder. That is an *illustrative value in a round-trip*, not an assertion: the
test passes for any string, verified by reading it. But it was written at `P16-A` as the
shape a reader would infer, and the operator has since chosen one file per run, so
leaving it would leave the freeze test describing a storage layout this product does not
have. **The block updates both values to the real form in the same change**, and the
brief says the edit is illustrative-only and moves no assertion.

**No read address is added for a timeline**, and none is owed: `SitlResult.observed`
already carries what a page renders, and the timeline is the deeper artifact an engineer
opens when a result surprises them. The record states that limitation rather than leaving
it to be discovered — a reference whose resolver does not exist is worth naming.

**Why one file rather than a folder** — the second option. The folder shape is
`sitl-staging/`'s, and it earns its keep there because a person opens the folder while
the job is still running. Nothing opens a run's folder mid-run; the file is written once
at the end, and one file is one thing to hand someone.

**The count moves 6 → 7** in the block's own diff, in `PROGRESS.md`'s retention-deferral
paragraph, this record cited beside `0096`, `0097` and `0138`. The deferral is
**extended, not resolved**: nothing here invents a retention rule, and the reasoning that
paragraph already carries applies to a run's results identically.

---

## Decision 6 — every value is checked against the target's own type before the first write

**Answer: "Check everything first"** — the recommendation. This discharges `0137`'s
hand-off to this row and its review finding 7, refuted there and handed here in terms:
*"the executor coerces and checks a case's value against the symbol's type before
calling it."*

**The measured problem.** `AdsConnection.write_symbol` reads the symbol's entry, picks a
codec through `plc_type_for`, and packs. It validates nothing about what it was handed:
`struct.pack("<?", "no")` is `True`, so a non-empty string written to a `BOOL` writes
**true**; `struct.pack("<h", 40000)` raises `struct.error`, which is not an
`AdsClientError` and so escapes the client's own error type. Neither is a defect in the
client — `0137` fixed its codecs as the double's mirror deliberately — and both are this
block's to close, because this block is the first caller that hands it a value a model
wrote.

**The rule.** Before the first write of a batch, the run opens the connection, calls
`symbol_info` for **every** distinct variable named by every case, resolves each to its
`PlcType` through the product's own `plc_type_for`, and checks every `setup` value,
every `write` step's value and every `expected_value` against it:

| Type | Accepted |
|---|---|
| `BOOL` | a JSON boolean, and nothing else |
| `BYTE` `INT` `UINT` `DINT` `UDINT` `LINT` | an integer that is **not** a `bool` (`isinstance(True, int)` is `True` in Python and this is the trap), within the range its `struct` format admits |
| `REAL` `LREAL` | an integer or float that is not a `bool`, **finite** (`NaN` and `Infinity` refused — `P16-E`'s own lesson one module over) **and inside the format's range** |
| `STRING(n)` | a string whose **windows-1252** encoded length is at most `n` |

**Two corrections the read-only review made to this table, both measured rather than
argued, and both of the shape this repository keeps meeting — the obvious check is the
one blind to the question:**

- **`STRING` is not UTF-8.** `ams.STRING_ENCODING` is `"windows-1252"`, and the codec
  encodes with `errors="replace"` and then **truncates**: `raw = text.encode(
  STRING_ENCODING, errors="replace")[: self.length]`. So an over-long string is not an
  error the client raises — it is silently shortened, and a character outside cp1252
  silently becomes `?`. The check is against the cp1252 length, and the executor
  refuses rather than letting the codec truncate.
- **An out-of-range `REAL` raises `OverflowError`, not `struct.error`.** Measured:
  `struct.pack("<h", 40000)` → `struct.error`, but `struct.pack("<f", 1e39)` →
  `OverflowError`, and `issubclass(OverflowError, struct.error)` is **False**. A
  `try/except struct.error` therefore lets the float case escape as a bare exception,
  which `executor.py`'s blanket arm writes as `ERR_JOB_FAILED` — a controller-write
  refusal reported as an unexplained crash. The catch is
  `except (struct.error, OverflowError, TypeError)`.

With those two fixed, `struct.pack` against the codec's own format is the range
authority for the **nine fixed types**, not a hand-written table, so the two cannot
drift; `STRING(n)` is checked against `PlcType.length` in the codec's own encoding,
because `struct` does not carry it.

Any failure refuses the **whole run** with `ERR_SITL_RUN_VALUE_TYPE`, naming the case,
the variable, the declared PLC type and what was offered — **and nothing has been
written**, because the check runs before the first `write_symbol`. That is the answer to
the second option, declined: checking case by case means case five is refused after
cases one to four have already driven the controller.

**`error` still exists per case, and means something else now.** `SitlResult.status`'s
`error` is for a failure that only appears at run time — a dropped connection, an ADS
error, a symbol that vanished between the check and the write. It is not the channel for
a malformed case, because a malformed case never gets that far.

---

## Decision 7 — the controller is left as the run left it

**Answer: "Leave it as the run left it"** — the recommendation, and the record says so
plainly rather than leaving it to be inferred from an absence.

A run writes values into a running PLC and does not put them back. Two things make that
the right answer rather than a shortcut:

- **Only a registered simulation target can ever be written.** The Production Safety
  Interlock (`0132`, `0133`) is default-deny and the engineer's own registration act is
  the guard; nothing here can reach a machine nobody put on the list.
- **A restore is never exact.** The PLC program keeps running and keeps changing those
  variables itself, so reading a value before the batch and writing it back after can
  restore a value the program has already moved past — a *worse* lie than leaving the
  last case's values in place, because it looks like the run left no trace.

The third option — stopping the runtime afterwards — was declined: a tool that halts a
PLC as a matter of course is a tool the next run cannot start from, and `write_control`
is a bigger act than this block's own scope.

**What the record therefore owes**: the `ERROR_HELP` sentence for a run's completion path
and `P16-I`'s eventual results view say, in the engineer's own words, that the values a
run wrote are still there. That is a sentence, not a mechanism.

---

## Decision 8 — the design, as facts the brief fixes so nothing is decided in flight

Stated, not put. Each of these follows from a decision above, from a record already
frozen, or from a measurement in Context.

1. **The route.** `POST /sitl/run` keeps the guard and the pre-flight in `0136` decision
   4's order, then **submits** instead of refusing. `_refuse_after_preflight`'s third arm
   and `ERR_SITL_NO_EXECUTOR` are deleted; the helper keeps its first two arms, is
   renamed to say what it does now, and `_refuse_unreachable` stays the shared first arm
   the deploy also calls (`0139`'s *reuse it*).
2. **The task.** `SITL_RUN_TASK_NAME` is registered as the **ninth** task, `JobClass.
   READ`. READ for the reason the seventh and eighth give: it reads the graph store not
   at all, reads two fixed-key files and one manifest, and writes one file that is not
   the graph store — nothing it touches is the single writer connection `WRITE`
   serialises, and a run that waits on a controller must not hold a write slot against
   every ingest. **The reason transfers; its recorded consequence does not, and decision
   12 is what answers that** — `DEFAULT_MAX_CONCURRENT_READ_JOBS` is 2, so *"two deploys
   can run at once"* becomes *"two runs can drive the same PLC at once"*, which is a
   different sentence. **The ninth registration breaks the registry count in THREE places
   across TWO modules**, which decision 11 draws out: `test_sitl_deploy.py:1316` and
   `test_sitl_cases_route.py:261` each hold `len(names) == 8`, and
   `test_sitl_cases_route.py:262` holds `names[-1] == "sitl_cases_generate"` — a
   **positional** pin that the natural placement of a ninth `register(` call falsifies on
   its own, independently of the count.
3. **The executor re-checks the guard, and the re-check must not lose the guard's own
   code.** `require_simulation_target(payload.target_id)` is called **again at lease
   time**, inside the task, before the connection is opened — `0132` standing obligation
   3, which named this block in terms. **The re-check is wrapped in `deploy.
   DeployRefused`'s shape and not in this block's own failure class**, and the review is
   what caught that: the guard raises `APIException`, which lives in `errors.py` and is
   **not** an `ExecutorError`, so `executor.py`'s `except ExecutorError` arm misses it
   and the blanket arm writes `ERR_JOB_FAILED` — the interlock refusing a de-registered
   target would reach the engineer as an unexplained crash. `deploy.DeployRefused`
   already exists for exactly this and carries the guard's own code onto the row, and
   `sitl_deploy_task` already does it; this block reuses that rather than minting a
   second answer.
4. **The order inside the task**, and it is the whole safety argument, so it is fixed
   here: guard → approved-case comparison → requirements digest → deploy binding and
   inventory → open the connection → `symbol_info` and value checks for every case →
   **the first write**. Six refusals, all before any write, in that order.
5. **The clock.** Observation timestamps come from the target's own cycle counter,
   `TwinCAT_SystemInfoVarList._TaskInfo[1].CycleCount`, read over ADS and multiplied by
   `...CycleTime`, never from wall time on the request path — `0134` decision 3 and
   `0135`'s hand-off, which named this executor as the reader. A `wait` step's `cycles`
   is counted on that counter; its `ms` is converted through the same cycle time.
6. **Every case yields a result, in order.** `SitlRunResult.schema.json` says *"One
   result per case in the request body, in the order the cases were given"*, so the batch
   **does not stop early**: a case whose expectations fail is `fail` and the next case
   runs; a case that errors at run time is `error` and the next case runs. Derived from
   the frozen schema, not chosen.
7. **The connection.** One `open_ads_connection` for the whole batch, inside one `with`.
   `0136` decision 6 left pooling to this block to ask for and it does not ask: one
   connection for one job is the smallest thing that works, and `0137` records that a
   router notification arriving mid-request is skipped, so it survives a state change.
8. **The no-write claim needs a new pin.** `0139` states that
   `test_sitl_deploy.py`'s AST allowlist is scoped to `staging.py` and `deploy.py` and
   **will not see a third module**. The new module writes on purpose, so its pin is the
   inverse: an allowlist naming exactly the client methods it may call, by AST node, with
   every other write path refused — and the deploy's own pin is left untouched and
   re-asserted, so the claim *those two files write nothing* still means what it says.
9. **The envelope arithmetic, both sides printed.** Paths **34 → 34**; schemas
   **43 → 43**. No new path and no new schema file: `deploy_job_id` is a property added
   to the hand-written `SitlRunRequest.schema.json` and to its model, and
   `GET /sitl/{job_id}/result` starts *serving* a body it has declared since `P16-A`.
   `API_VERSION` stays `1.0.0`. `test_contracts.py`'s list stays at thirty entries;
   `with_400` is unchanged (it already holds `("/sitl/run", "post")`); the sitl-path pin
   stays at seven.
10. **The census arithmetic, both sides printed.** **84 − 1 + 10 = 93.** Retired:
    `ERR_SITL_NO_EXECUTOR`. Added, all ten on the run surface and named
    `ERR_SITL_RUN_*` so they sit beside `ERR_SITL_DEPLOY_*` rather than inside `P16-E`'s
    `ERR_SITL_CASES_*` family:

    | Code | Refuses |
    |---|---|
    | `ERR_SITL_RUN_NO_APPROVED_CASES` | nothing approved is stored to check the body against |
    | `ERR_SITL_RUN_CASE_NOT_APPROVED` | a posted case is not in the approved set |
    | `ERR_SITL_RUN_REQUIREMENTS_CHANGED` | the approved requirements moved since the cases were drafted |
    | `ERR_SITL_RUN_NO_DEPLOY` | no verified deploy for this target, and none named |
    | `ERR_SITL_RUN_DEPLOY_NOT_FOUND` | the named deploy is not a verified deploy for this target |
    | `ERR_SITL_RUN_VAR_NOT_DEPLOYED` | a case names a variable outside the deploy's `resolved` set |
    | `ERR_SITL_RUN_VALUE_TYPE` | a value does not fit the variable's declared PLC type |
    | `ERR_SITL_RUN_FAILED` | the run could not be completed at all — the connection never opened, or the results file could not be written |
    | `ERR_SITL_RESULT_UNREADABLE` | the stored results file is torn (the deploy's counterpart already exists) |
    | `ERR_SITL_RUN_ALREADY_RUNNING` | another run already holds this target (decision 12) |

    Ten sentences are added to `ERROR_HELP`, one is removed, and **one existing sentence
    is rewritten**: `ERR_SITL_RESULT_NOT_READY`'s says *"Nothing can run a simulation in
    this version of the tool"*, which this block falsifies. A census that only counts
    would not have caught that, which is why the brief names it as prose to re-read
    rather than a number to move.

---

## Decision 9 — this row is treated as safety-critical, `attended`, with its own record

Stated, not put. `0128`'s Phase 16 header names `P16-B`, `P16-D` and `P16-K` as
`attended` and `P16-B` and `P16-D` as safety-critical. `P16-G` is on neither list.

**That omission makes no claim.** The list was written on 2026-08-30, when the phase was
cut and before `0136` decision 4 put the pre-flight on the write path, before `0138`
decision 4 and `0139` each wrote *"the first controller write stays `P16-G`'s"*, and
before `P16-E` gave the approval gate something to guard. `CLAUDE.md` and `run-block` §5
make the apply/serialization gate and the interlock safety-critical; a path that drives a
PLC is that surface in every sense the rule was written for.

So: **`autonomy: attended`** in the brief; **this record and the as-applied record
`0145`**, which is what every Phase 16 row has taken anyway (`0131`, `0133`, `0135`,
`0137`, `0139`, `0141`, `0143`); and the frontier-model floor, satisfied by Opus 5. A
halt after two exhausted fix attempts carries *"recommend elevation to Fable 5"*
(`0134` decision 5 point 4) — there is a tier above here, unlike `P16-B` and `P16-D`.

Nothing in the phase header is amended: it granted a maximum, and this row takes less
than the maximum.

---

## Decision 10 — what this record hands the rows that follow, as facts

Stated, not put. No `P16-I`, `P16-J` or `P16-K` brief exists, so these live here until
each is authored (`0085` decision 3), and the evidence says so.

- **To `P16-I`** (the page, already widened twice): the results view renders
  `SitlRunResult` from `GET /sitl/{job_id}/result` — `job_id`, `target_id`, and per case
  `case_id`, `status` (`pass`/`fail`/`error`), `observed` as `var`/`value`/
  `timestamp_ms`, and `timeline_ref` as **a path to show, never a URL to fetch**. All
  ten new `ERROR_HELP` sentences are in place before the pane exists, so the panel needs
  no new prose. The run control must send the **approved** cases — a body of anything
  else is refused by decision 2 — and `deploy_job_id` is optional and ordinarily omitted.
- **To `P16-J`** (the acceptance drill): a full pass is *register a target → deploy and
  activate → draft cases → approve them → run them → read the results*, and every step
  has an address. The double's `--symbols <json>` fixes which names resolve, so a drill
  can make `ERR_SITL_RUN_VAR_NOT_DEPLOYED` fire on purpose. `sitl-runs/` accumulates and
  nothing cleans it up, by design.
- **To `P16-K`** (the bench): the value-check table is what a real controller's
  `symbol_info` will be measured against — a real TwinCAT symbol whose `type_name` is a
  structure, an array or an enum has **no codec** (`plc_type_for` raises), so a real
  project's first run may refuse on a type this release does not speak. That is a finding
  for that drill and an addition under a later record, not a defect here.
- **To `P16-L`** (the release): the census is **93**, the prompt count is **six**, the
  envelope is 34 paths and 43 schemas, and `API_VERSION` is unmoved.

---

## Decision 11 — the `forbidden` list is drawn from a sweep, not inherited, and four of `P16-E`'s `forbidden` modules are `write_set` here

Stated, not put. This is how `0143` standing obligation 5 is **discharged rather than
spent**.

That obligation says a **third** forbidden module needing an edit is a halt with no
in-flight answer — *"twice is a pattern; a third means the `forbidden` list is being
drawn from the wrong evidence, and that is a gate's question."* This is the gate, and the
answer is not to widen the list mid-block a third time. It is to **stop inheriting the
previous block's list**, and to draw this one from a sweep of what the block's own
changes actually move.

The sweep below found **six** test modules this block must edit. Four of them are
`forbidden` in `P16-E`'s brief. Copying that list forward would have produced four
separate mid-block halts, three of them at *collection* time rather than at an assertion.
Each moves to `write_set` here, with the reason and the scope named:

| Module | Why, and how narrowly |
|---|---|
| `test_sitl_deploy.py` | the registry count at `:1316`, `8 → 9`. Its AST no-write allowlist at `:1396` is scoped to `staging.py` and `deploy.py` by a hand-written tuple and is **left untouched**, so the claim *those two files write nothing* still means what it says |
| `test_sitl_cases_route.py` | the registry count at `:261` **and the positional pin at `:262`** |
| `test_sitl_ads_client.py` | imports `ERR_SITL_NO_EXECUTOR` at `:72` — retiring the constant is a **collection-time `ImportError`** that reds the whole module, not one test; plus the ordered triple at `:1420`, the live refusal at `:1461`–`:1462` whose message asserts `"(P16-G)"` is in it, the no-row pin at `:1495`/`:1502`, and `product_calls == 5` at `:1621`, which counts every product call to `open_ads_connection` / `run_preflight` / `connect_to_router` by AST across all of `backend/app` and rises because the run task opens a connection |
| `test_sitl_interlock.py` | the same import at `:60`, the ordered five-literal tuple at `:922` (*"Five literals now, in the order the write path refuses"* becomes four), and the data-dir absence pin at `:1027`, which gains `assert not (data_dir / "sitl-runs").exists()` beside `sitl-staging` — `P16-F`'s own form for a new producer |
| `test_envelope_freeze.py` | the `/sitl/run` `400` description tuple and its *"refuses five ways"* comment at `:2331`–`:2343`, and the two illustrative `timeline_ref` values at `:2601`/`:2607` |
| `test_ui_generate.py` | the census at `:321`, `84 → 92`, and its amendment-ledger message |

**Two pins the sweep confirmed do NOT move**, recorded because a brief that widened them
unnecessarily would be weakening something for nothing:

- `test_sitl_interlock.py:672` counts `require_simulation_target(` **in `routes/sitl.py`
  only** and asserts one call each in `preflight_sitl`, `deploy_sitl` and `run_sitl`. The
  executor's lease-time re-check (decision 8 row 3) lives in a different module and is
  invisible to it, so the count stays at three and `run_sitl` keeps exactly one call.
  The re-check needs **its own** pin, which the brief names.
- `test_sitl_cases.py:782`'s `len(fixed_keys) == 5` censuses **fixed-key filenames**.
  `sitl-runs/<job_id>.json` is per-job, not a fixed key, so the census is correct
  unchanged. It is named here so a later reader does not "fix" it.

**The halt rule stays intact and is not spent.** `0143` standing obligation 5 binds any
module *this record does not name*. A seventh module discovered mid-block is still a
halt.

---

## Decision 12 — one run per target: the second is refused, not queued

**Answer: "Refuse the second run"** — the recommendation. **Put after the read-only
review of the drafts**, because the review found a safety question this gate had not
covered and the halt rule does not let a session decide that one in flight.

**The measurement.** `executor.py`'s `DEFAULT_MAX_CONCURRENT_READ_JOBS` is **2**, and
decision 8 row 2 registers the run task as `READ`. So two runs can be in flight at once
— and with the interlock satisfied for both, both can be driving the **same PLC**,
interleaving writes into the same variables. Every result either produces is then
meaningless, and the controller is left in a state neither case intended.

**Why the deploy's answer does not carry.** `0138` decision 6 met this shape and recorded
it rather than preventing it: *"two deploys can run at once. That is recorded rather than
prevented."* That was right there and is wrong here, for one reason — **a deploy reads
the controller and a run writes it.** `0139` says so in its own words. Importing a
consequence along with a reason is exactly the mistake the review caught.

**The rule.** At lease time, after the guard's re-check and before anything else, the
run asks whether another `sitl_run` job holding the same `target_id` is in a non-terminal
state. If one is, it refuses with **`ERR_SITL_RUN_ALREADY_RUNNING`**, naming the job that
holds the target so the engineer can watch or cancel it. Runs against **different**
targets are unaffected and still go in parallel.

**Why not the other two.** Recording it (option 2) is the deploy's answer and is the one
the measurement rules out. Making the run a `WRITE` job (option 3) would serialise it
against **ingest**, because `MAX_CONCURRENT_WRITE_JOBS` is 1 and `WRITE` exists to
protect the graph store's single writer connection — a cost paid by every project load to
solve a problem only same-target runs have, and a misuse of a class that is about a
database, not a PLC.

**The cost, stated before the answer was given:** one more error code — the census reads
**93**, not 92 — and one more check on the write path.

---

## What the read-only sweep found, and what was done with it

Five read-only lenses, then two adversarial verifiers per candidate: **40 candidates, 24
stood, 16 refuted**. Everything above that came from it was **re-derived by hand against
the tree before it was written down** — the rule `0143`'s own review section set, and it
earned its keep twice here:

- A verifier claimed `ERR_SITL_NO_EXECUTOR` has two literal sites that the census regex
  counts, `routes/sitl.py:163` and `:649`. Only `:163` is a quoted literal; `:649` is
  `code=ERR_SITL_NO_EXECUTOR`, a bare identifier the regex cannot see. The arithmetic is
  unaffected (`−1` either way), but the claim was wrong and is not repeated.
- A lens rated the `timeline_ref` value in the freeze test as *the pinned shape*, which
  would have made decision 5 a contract change. Reading the test shows it is a populated
  example and the schema carries no pattern; it is illustrative, and decision 5 treats it
  as such.

**The single most valuable find** is `test_sitl_cases_route.py:261`–`:262`: a **second**
registry count pin, in a module whose name contains neither *deploy* nor *run*, plus a
positional assertion beside it. `P16-E` met this shape twice and both times mid-block.
Finding it at the gate is the whole argument for decision 11.

---

## What the read-only review of the drafts found, and what was done with each

The second named use of decision 1's grant: five lenses over the drafted brief and this
record, two skeptics per finding, **87 agents, 41 findings, 15 survived**. **Every
survivor was re-derived by hand against the tree before anything was changed** — and
unlike the sweep, none of the fifteen collapsed on that second look. What they were:

| Found | Disposition |
|---|---|
| **`test_sitl_deploy.py:1210` is a *live* test asserting `ERR_SITL_NO_EXECUTOR`, `"(P16-G)" in message` and `rows == 0` for `sitl_run` — all three falsified by this block**, and it sat outside the brief's own `read_set` range | **Blocker, fixed.** Decision 11's table row and the brief's `F4`, `S7`, `read_set` and `E14` now name **two** edited tests in that module, and note the second test's *name* is falsified too |
| `F10`'s rederive (`grep -A6` over `requirements_digest`) printed **nothing and exited 1** — the window stopped inside the docstring | **Fixed**, widened to `-A20`. The claim was true and the command proved none of it: a false-empty is what a *passing* absence check looks like here, so the brief was teaching a check that never ran |
| `E13`'s proof greps an **ASCII `->`** while `PROGRESS.md`'s retention paragraph uses **U+2192** throughout (`grep "moved 5 -> 6"` → 0 matches, exit 1) | **Fixed**, made arrow-agnostic. Same false-empty family |
| `STRING(n)` was written as **UTF-8**; `ams.STRING_ENCODING` is **windows-1252**, and the codec **silently truncates** rather than raising | **Fixed** in decision 6 |
| An out-of-range `REAL` raises **`OverflowError`, not `struct.error`** (`issubclass(OverflowError, struct.error)` is `False`) | **Fixed** in decision 6 — the catch is a three-tuple, and `1e39` joins the drill |
| The lease-time guard re-check would have lost the interlock's code: `require_simulation_target` raises `APIException`, which is **not** an `ExecutorError` | **Fixed** in decision 8 row 3 — `deploy.DeployRefused`'s shape, which already exists for this |
| `JobClass.READ`'s reason transfers but its recorded consequence does not: **two runs, one PLC** | **Escalated, not fixed in flight** — decision 12, put to the operator |
| `S3` put the *seventh producer* docstring on `run.py`, which the same paragraph says does no I/O, while `E6` put it on `run_store.py` | **Fixed** in the brief — it belongs on the store, matching `test_verification.py:817`'s pin over `report_store.__doc__` |
| Three **package-wide** guards over `backend/app/sitl/**` bind the new modules automatically — the `AllowlistedTarget` node pin, the no-auto-discovery alternation, and the untrusted-content marker absence | **Named in the brief** as constraints the new modules must satisfy. They need no edit, which is exactly why they were worth writing down |
| `E12` and `E15` echo an exit code without saying which value passes | **Fixed** — both now say *zero matches, exit 1, which is the passing result* |
| This record claimed **eight** operator answers and carried **seven** `Answer:` lines | **Fixed** in the header — the eighth was the session shape, which the *Block* line records; decisions 8–11 are stated, not put; and the count is now nine |
| *"`0137` decision 8 row 7"* was the wrong citation in four places | **Fixed** — it is `0137`'s hand-off to this row plus its review finding 7 |

**The pattern across the fifteen is worth naming**, because it is the same one three
`CLAUDE.md` sections already carry: **four of them are commands that produce empty output
and exit non-zero** — `F10`'s truncated window, `E13`'s wrong arrow, `E12`'s and `E15`'s
unlabelled exit codes. In a repository where *"zero matches, exit 1"* is the shape half
the evidence uses to prove an absence, a command that accidentally proves nothing is
indistinguishable from one that proves something. The defence is the one the evidence
rules already state and this gate now applies to a **brief**: read every command's actual
output against its own claim, and say which exit code is the pass.

---

## Consequences

- The `SitlResult` schema, parked since `0026`, gains its first producer. With
  `P16-E`'s, `0077` decision 2's producerless catalogue is empty for the SITL surface.
- Every `/sitl` route now does something: `preflight` reports, `deploy` stages and
  watches, `cases/generate` drafts, `cases` stores and approves, `run` runs, and both
  result addresses serve. `0081` decision 4's *serve an address rather than declare a
  producerless one* is discharged for this release.
- The approval gate becomes load-bearing for the first time. Until this block it was a
  refusal with no caller.
- A seventh thing writes under the data directory with no cleanup rule. The deferral is
  extended for the fourth time.

## Not decided here

- **A retention rule for `sitl-runs/`, or for any of the other six.** Deferred with them.
- **A read address for a timeline.** Decision 5; `SitlResult.observed` is what a page
  renders, and adding one is an addition under a later record.
- **Type-checking case values at DRAFT time.** `0142` decision 7's candidate row, and
  `0143` said it is best taken after this block shows what the engine actually refuses.
  This record is that showing; the row stays a candidate and is not widened here.
- **`DEF-66`** — the cancel route never reaches a running handler. A run that takes
  minutes meets it exactly as `P16-F`'s watch would have. `routes/jobs.py` is
  `forbidden` here; the defect stays open and unowned, and the brief says a run's
  cancellation is driven through the executor's own API in tests, as `P16-F` did.
- **`DEF-62`, `DEF-64`.** Untouched; `P16-R2` owns the first.
- **Connection pooling, notifications, sum-up commands.** `0136` decision 6 left the
  first to this block to ask for; it does not ask.
- **Whether the drafted cases are any good.** `0143`'s sentence, unchanged.
- **`0085` decision 2's context-reset precondition after this block:** no `P16-I` brief
  exists, so the boundary after the executing session is a fresh process, not a reset.

## Standing obligations this record opens or leaves standing

1. **The executing session runs on Opus 5**, checks and records its model first, re-runs
   every brief fact with `precheck.py` before the first edit, drills every new pin, and
   closes through `close-block.ps1` in `PUSH` mode (`0138` decision 2, which settled the
   push question and stands). A halt after two exhausted fix attempts carries
   *"recommend elevation to Fable 5"*.
2. **The executing session owes record `0145`** in `0143`'s as-applied shape: the diff,
   the envelope and census arithmetic with both sides, the pins as they fired, the
   mutation drill, and the hand-offs to `P16-I`, `P16-J`, `P16-K` and `P16-L` restated
   against what then exists.
3. **The producer count moves 6 → 7** in `PROGRESS.md`'s retention paragraph, in the
   block's own diff, this record cited beside `0096`, `0097` and `0138`.
4. **`0143` standing obligation 3 stands** — `code_shown` still reads the rendered prompt
   behind `formalize_requirements`, whose module is `forbidden` here. Whoever opens
   `backend/app/context/` next owes it a look. This block does not touch it and must not
   claim to.
5. **`0143` standing obligation 5 stands**, narrowed by decision 8 row 2: a **third**
   forbidden module needing an edit is a halt with no in-flight answer. `test_sitl_deploy.
   py`'s registration pin is decided **here, at the gate**, and does not spend that rule.
6. **No ahead-count is stated here.** Re-derive it with `git status -sb`; this record is
   written before its own commit and any number would be stale by it.
