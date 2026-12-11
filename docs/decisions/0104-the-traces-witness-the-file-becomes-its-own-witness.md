# 0104 — The trace's witness: the file becomes its own witness, and the two refusals that unlocks

- **Status:** accepted
- **Date:** 2026-08-26
- **Block:** `P13-H3`, at its authoring gate
- **Supersedes:** nothing. **Discharges** the design question `0103` decision 4 left
  open and assigned to this row.
- **Authority for existing at all:** `P13-H3`'s row is `spec:-` deliberately, on
  `0074` decision 2's shape — *"the brief is owed by the session that starts this row,
  authored at its own gate under `0080` decision 3, and the missing fact is the
  witness's design."* This record is that missing fact. The brief
  `docs/plans/v2/P13-H3.md` is authored against it in the same session and executed in
  a fresh context.

---

## Why this record exists

`GET /generate/{job_id}/repair` can refuse two ways today: no such generation job, and
no trace stored for it. `0102` decision 2 asked for a **third** — *the row names a trace
no longer on disk* — and `0103` decision 3 found it **unreachable** and said why:

> Writing a trace changes **nothing** on the row, so *the loop never ran* and *the trace
> was lost* are one observable.

That is still true of the machine as it stands, and it is load-bearing: the trace write
site in `backend/app/routes/generate.py` catches `OSError`, logs a warning, and lets the
generation succeed — `0097` decision 6's safety property reaching the trace. So a trace
**can** be lost, silently, and nothing anywhere records that the loop ran.

The operator's gate answer at `P13-H2` was *"make the tool remember it wrote one."*
`0103` decision 4 reassigned that to this row rather than building it in the wrong
block, and named the one thing it could not settle: **where the witness may live**,
given that the job row's single reference field is spent and a new accumulating producer
is forbidden.

## Decision 1 — the gate answer, transcribed and binding

Put to the operator at this row's authoring gate, in plain language, with three designs
and their costs. **The answer was the first: a placeholder written into the file the
trace will later become.**

> Before the repair loop starts, the tool writes a short placeholder into the very file
> the trace will later occupy, then overwrites it with the real trace when the loop
> finishes. No file at all means the loop never ran; a leftover placeholder means it ran
> and the trace was lost; a full trace means all is well.

The stated cost was accepted with it and is restated here so it is not rediscovered as a
defect: **if the filesystem itself is the failure, the placeholder cannot be written
either**, and that case still reads as *the loop never ran*. It is logged. It is a
bounded untruth in exactly one circumstance, and it is smaller than the untruth it
replaces, which is unbounded.

## Decision 2 — the witness is the trace file's own presence and shape

**`repair/{job_id}.json` becomes its own witness.** Three writes become possible where
there was one, and the file's *shape* carries the state:

| On disk | Meaning | What the address answers |
|---|---|---|
| no file | the loop never ran for this job | `404` `ERR_REPAIR_TRACE_NOT_FOUND` — unchanged, still the ordinary case |
| placeholder | the loop ran; its trace was **not** completed | `404` `ERR_REPAIR_TRACE_INCOMPLETE` — **the third refusal, now reachable** |
| valid `RepairTrace` | the loop ran and its trace was stored | `200` |
| anything else | a stored file this address cannot read | `404` `ERR_REPAIR_TRACE_UNREADABLE` — `0103` decision 3's open case, settled |

**The discriminator is free, and that is why this design is cheap.** `RepairTrace`
carries `model_config = ConfigDict(extra="forbid", frozen=True)`, so a placeholder
object carrying any key `RepairTrace` does not declare is rejected by validation
without a single line written to make it so. The placeholder must still be a JSON
**object**, so that `read_trace` returns a `dict` rather than raising, and the route —
not the store — decides what the shape means.

**No new producer. `0087` decision 7 is not reached.** That record makes a new
accumulating producer halt-grade — *"it is a fourth accumulating producer, this rule
does not cover it, and the block halts and takes its own record."* This design adds
none. `backend/app/repair/store.py` remains **the fifth** producer, still one file per
job, still `repair/{job_id}.json`. The producer count in `PROGRESS.md`'s standing
obligation **does not move**, and `P13-H3` must not move it.

The only accumulation change is that a job whose trace write *fails* now leaves one file
where it previously left none. That is the feature.

## Decision 3 — the two designs declined, named so they are not re-walked

`0103` decision 4 named two rescues already ruled out — `repair_enabled()` at request
time, and a sixth producer. Two more were examined at this gate and declined. Both are
recorded with the measurement that killed them, so a later session does not re-derive
them.

**A hidden column in `jobs.db`, not surfaced on `JobModel`.** Declined on migration
cost. `JobStore._init_db` issues `CREATE TABLE IF NOT EXISTS jobs (...)` and **nothing
in the module ever alters that table**, so every `jobs.db` already on disk in the field
would lack the column and the statement would not add it. This design therefore needs a
migration path the product has never needed before, plus a new public accessor on the
job store, to carry one boolean that one page reads. Two new mechanisms where the chosen
design needs none.

**A new field on `JobModel` and `contracts/schemas/Job.schema.json`.** Declined on
contract cost. The schema declares `"additionalProperties": false` over its nine
properties, so the field cannot be added to the model without opening the frozen
contract, and anything validating a job against it breaks until it is reissued. That is
a halt-grade change to a frozen surface for a fact with a single reader. It was the most
honest of the three and it is the one this record explicitly does not take.

## Decision 4 — the "starting gun" test does not fire, and pretending otherwise is the trap

`P13-H3`'s row says of
`test_repair_trace_route.py::test_the_row_cannot_witness_a_trace_which_is_why_there_are_two_refusals`
that **"it fails the day a witness appears, and that failure is this row's starting
gun."** Read against the machine, that is **narrower than it sounds**, and the
difference matters enough to be a decision rather than a footnote.

The test makes exactly two assertions:

```python
assert after.result_ref == before.result_ref
assert [name for name in JobModel.model_fields if name.endswith("_ref")] == ["result_ref"]
```

**It fires only for a witness that is a second `*_ref` field on the job row.** Under
decision 2's design — and equally under both designs declined in decision 3, including
the `JobModel` boolean — writing a trace still leaves `result_ref` untouched and still
leaves exactly one `_ref`-suffixed field. **The test stays green while its own docstring
becomes false.**

**So `P13-H3` rewrites that test deliberately. It may not rely on it to announce
anything, and it may not leave it passing unchanged.** A test whose docstring asserts a
reason that no longer holds is worse than no test: it reads as a live control and is
one, for a proposition nobody is any longer relying on. This is `0026` decision 8's
failure in its mirror image — not a control in a document and not in the machine, but a
control in the machine whose stated purpose has quietly expired.

The replacement asserts the new truth: that the witness lives in the trace file, that
the three on-disk states are distinguishable, and that the job row is still not the
witness — which remains true and remains worth holding.

## Decision 5 — every site whose prose the witness falsifies, enumerated now

Derived this session, not recalled. `P13-H3` updates each, and the brief carries them as
exit criteria so none is left to be found later:

- `backend/app/routes/generate.py`, the comment block above `ERR_REPAIR_TRACE_NOT_FOUND`
  — *"there is exactly **one** of those"*, and the paragraph explaining why the third is
  unreachable.
- `backend/app/routes/generate.py`, `read_repair_trace`'s docstring — *"Two refusals,
  both `404`"* and *"The comment over `ERR_REPAIR_TRACE_NOT_FOUND` carries why there is
  no third."*
- `backend/tests/test_repair_trace_route.py` — the section banner at line 445, *"why
  there are two refusals and not three"*, and the test named in decision 4.
- `backend/tests/test_ui_generate.py` — the census docstring's *"one observable"*
  paragraph, which carries the same reasoning as prose around the pin.

**`docs/decisions/0102` and `0103` are NOT edited.** They were true when written and a
record is not revised because a later block changed the machine; this record amends them
forward, which is the house rule.

## Decision 6 — the census moves 53 → 55, in the order the table has always moved

Two codes are coined: `ERR_REPAIR_TRACE_INCOMPLETE` and `ERR_REPAIR_TRACE_UNREADABLE`.
`test_ui_generate.py`'s pin reads `assert len(codes) == 53` and becomes `55`, amended
and never weakened.

**Same order as every move before it**, quoted from the pin's own docstring: the
sentence goes into `app.js`'s `ERROR_HELP` table **first**, the census test then fires
reporting 55 while both sibling directions stay green, and **only then** does the number
move. The two sibling tests — every backend code has a sentence, every sentence matches
a code — are what make that order safe, and they are not touched.

**No envelope opening.** `0103` decision 4 settled this and it is re-derived rather than
assumed: `contracts/openapi.json` holds **zero** `ERR_` strings, because
`ErrorEnvelope.code` is an unconstrained string with no enum (`0030` decision 6) and the
contract pins statuses per operation, never codes. Both new codes land on an operation
that already exists, on a `404` already declared. `contracts/` is **forbidden** to this
block.

## Decision 7 — the placeholder write obeys `0097` decision 6's safety property

The new write is wrapped exactly as the existing trace write is: `except OSError`, log a
warning, continue. **A generation that would have succeeded with the loop off must not
fail because an optional witness could not be stored.** The placeholder is diagnostic,
never load-bearing, and the loop's own behaviour does not depend on it.

The identifier is named here so the brief can name it and the executing session cannot
invent a different one: **`backend/app/repair/store.py` gains one public function,
`mark_loop_started(job_id) -> Path`**, and `backend/app/routes/generate.py` calls it
immediately before `run_repair_loop`. `write_trace` is unchanged and keeps returning no
ref — `0097` decision 1's reasoning for that is untouched by this record and is still
correct.

## Consequences

- `P13-H3` becomes buildable. Its three owed items — the witness, the third refusal, and
  the unreadable-trace refusal — are all settled in design here.
- `backend/app/repair/**` opens for the first time since `0097` built it, for one new
  function and nothing else. The coordinator and the loop are not touched.
- The `/generate/{job_id}/repair` address can, for the first time, tell a reader that
  the tool *did* try and the record is gone — which is the difference between a tool
  that is silent and a tool that is honest about its own gaps.
- `P13-L` is **not** re-pointed at this row. `0103` decision 4 settled that and nothing
  here changes it: the acceptance drill needs the report and the trace *displayed*,
  which `P13-H2` delivers.

## What this record does NOT decide

- **A retention rule for the five producers.** `0038` decision 4's deferral stands,
  extended by `0096` decision 5 and `0097` decision 5. This record adds no producer and
  so owes nothing here.
- **What the page draws for the two new states.** The row's scope is *"a route edit, two
  `ERROR_HELP` sentences, and a census move"*; the sentences are owed, a redesign of the
  trace pane is not. `0102` decision 4's rendering stands.
- **Whether a placeholder should ever be cleaned up.** It is overwritten by the real
  trace on the ordinary path and left in place on the failure path, which is the whole
  point. No deletion feature is written — `0038` decision 4's reasoning against one is
  unchanged.
- **`POST /repair`.** Still the hollow address `0097` decision 1 left standing. No block
  needs it yet.
- **Anything about `repair_enabled()` at request time, or a sixth producer.** Both were
  ruled out at `0103` decision 4 and are not re-opened here.
