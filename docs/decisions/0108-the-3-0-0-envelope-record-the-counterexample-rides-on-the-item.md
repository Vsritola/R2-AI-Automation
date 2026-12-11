# 0108 — The 3.0.0 envelope record: the counterexample rides on the item, and the engine runs inside the verify job

- **Date:** 2026-08-27
- **Status:** accepted
- **Block:** `P14-A`, executing `docs/plans/v2/P14-A.md` as authored at `6ee4e0c` and
  restated in that row at `7bd58fb`. Phase 14's first block. It moves the wire and freezes
  the shape; it builds **no engine** — `P14-B`, `P14-C`, `P14-D` and `P14-F` do that.
- **Model:** Opus 5 — `0080` decision 5's default, and the frontier floor a frozen-envelope
  change requires. No escalation was triggered: no gate failed, so the two-fix budget was
  never opened.
- **Helper agents:** none. **The question was put at the gate and declined**, together with
  the model question, both answered in one exchange before any file moved. This session's
  standing instructions do forbid the Agent and Workflow tools absent an explicit ask — the
  condition `0099`–`0102` and `0107` cite for *not put* — but the question **was** put
  anyway and was answered, so on `0063`'s precedent this **is** a decline and the run
  **does** advance. **What it advances to cannot be derived cleanly, and this record does
  not pretend otherwise.** `0107` places the run at **fifty-seven**, where `0097` left it,
  and explicitly rejects `0106`'s *"fifty-fifth"*; but `0106` did put the question and was
  declined, and `0098`, `0103`, `0104` and `0105` carry **no helper-agent line at all** —
  re-derived this session by grep over all eleven records from `0097` forward. So the count
  is **fifty-eight on `0107`'s arithmetic** and fifty-nine if `0106` is counted, and neither
  number is load-bearing. What is load-bearing, and what a later record should take from
  this header, is the fact rather than the ordinal: **the question was put, in this session,
  and answered solo.** Ultracode was ON and does not override that.
- **Supersedes / amends:** nothing frozen is amended. It **opens** the 3.0.0 envelope, by
  exactly two optional properties on `VerificationReport`'s item and nothing else —
  `0081` decision 4's rule that an opening is bounded to what a block actually needs.
  `0107` decision 3's three open questions are **answered** (decisions 1, 2, 3). `0096`
  decision 7's reservation of `unverifiable` is **not** redeemed here; it is redeemed at
  `P14-F`, and this record says which. `0087` decision 4's `API_VERSION` finding is
  **re-derived and left standing** (decision 7). `0094` decision 5 / `0096` decision 7's
  declared-but-producerless shape is **followed for the third time** (decisions 3 and 6).
- **Related:** `0107` (the 3.0.0 gate; decision 3 is what this block exists to answer),
  `0087` (2.0.0's envelope record — the precedent this repeats, and the source of the
  models-mirror-the-schema discipline decision 5 extends), `0096` (the verification agent;
  decision 1's counted-summary, decision 4's refusal to reopen `POST /verify`'s body,
  decision 5's retention deferral, decision 7's reserved enum value), `0097` (the repair
  loop inside a job — decision 1's finding, arriving here unchanged, and decision 7's
  toggle shape), `0081` decision 4 (bounded openings; declared-but-producerless surface),
  `0094` decision 5, `0026` decision 5 (the schema was parked outside the freeze),
  `0070` decision 2 (the digest pin decision 4 makes legible downstream),
  `0038` decision 4 / `0032` decision 1 (retention, and refusals separated by code),
  `0060` (evidence digests), `0095` (pushes paused; why this session commits locally).

## Context — measured this session, base commit `7bd58fb`

`origin/main` stands at `287dae2` and this working tree is **ahead 55** with pushes paused
under `0095`. `v2.0.0` is tagged **locally only** — the tag exists in `git tag --list` and
`git ls-remote --tags origin` returns zero matching refs. `PENDING_CI_RECORDS.md` carries
**no** `### OPEN` heading. Every Phase 13 row is `[x]`; Phase 14's eleven rows were added
at `29773e8` by `0107`, and `P14-A` is the only one with a brief.

All **eleven** of the brief's facts were re-derived first-hand before any file moved —
`scripts/tools/precheck.py` over `docs/plans/v2/P14-A.md`, **11 OK, 0 DRIFT, 0
BASELINE-UNAVAILABLE, 0 TIMEOUT**, each command run twice, once in this tree and once in a
throwaway worktree at `77f5335`. **F3 and F4 are the load-bearing pair** the brief names,
and both held; had either moved, this record's decision 2 and decision 6 would have been
built on sand and the block would have halted rather than adapted.

## Decision 1 — the engine runs **inside the existing `/verify` job**; zero paths are added

`0107` decision 3's first open question. **Answered: inside the existing job.**

One `POST /verify` runs the LLM verification agent and then the engine. One report comes
out, at the address that already exists. `GET /verify/{job_id}/result` is unchanged,
because the job is still a verification job and its `result_ref` still names a
`VerificationReport`.

**This is not merely the cheapest option, and fact F9 is the reason.** Under the rejected
option — a `POST /prove` with its own result path — the proof would be stored under a
**prove** job id, and the result route refuses a job whose type is not `verify`. Quoted
from the fact sweep at the base commit, with this block's own line numbers beside it,
because this change inserts models above the route and moves it:

```
verify.py:511   (base 7bd58fb)  ->  :601 after   if job is None or job.type != VERIFY_TASK_NAME:
generate.py:721 (unmoved)                        if job is None or job.type != GENERATE_TASK_NAME:
generate.py:994 (unmoved)                        if job is None or job.type != GENERATE_TASK_NAME:
```

So the engineer could run a proof and could not **fetch** it. Making it fetchable means a
second result path, which is a second job-type gate and a second address the page must
learn. That is exactly the finding `0097` decision 1 made about the repair loop, arriving
here unchanged and for the same structural reason.

**The cost is named rather than hidden: the prover cannot run without also paying for the
model call.** Both producers run in one job. Two things follow, and both are said out loud
so that no later block discovers either as a surprise:

- **The relief, if it is ever needed, is an environment toggle on `0097` decision 7's
  pattern** — a module constant carrying the default and a named environment variable that
  may override it. That surface adds **no public contract**: no path, no request field, no
  contract schema, nothing on the graph store's write surface. It is therefore a §6.4
  in-flight decision for whichever block needs it, **not** an envelope opening. It is
  **not built here**, because nothing reads it yet and a toggle nothing reads is precisely
  the declared-but-producerless surface `0081` decision 4 forbids.
- **`P14-J`'s prover-off arm does not need one.** Prover-off is 2.0.0's behaviour, which
  the product still has; the drill's two arms are two builds or one toggle, and `P14-J`
  chooses under its own brief.

**`0096` decision 4 stands untouched.** It declined to open `POST /verify`'s body a second
time, and this answer keeps that: the request body is still the one required field
`generation_job_id`, and `VerifyRequest` does not move. It is not in this block's diff.

## Decision 2 — one report; the engine's verdict **merges into the requirement's existing item**

`0107` decision 3's second open question. **Answered: one report.**

**Fact F3 decides this, and `0107` did not have it.** `items` is not merely *usually* one
per requirement — it is one-to-one with the approved requirement set, and the invariant is
**enforced** by four exception types at `backend/app/verification/models.py:49-67`:

```
49:class ClaimSetError(Exception):
50:    """The reply's items are not one-to-one with the approved requirements.
59:class UnknownRequirementError(ClaimSetError):
63:class MissingRequirementError(ClaimSetError):
67:class DuplicateClaimError(ClaimSetError):
```

A second producer therefore **cannot** simply append items. The merge is not a stylistic
preference; the alternative is to break a live invariant and the tests that hold it.

The item gains **two** properties and nothing else:

- **`producer`** — `"agent"` or `"engine"`, saying which producer decided this item's
  `status`. `0107` decision 3's own vocabulary — *"Today the report has exactly one
  producer; this release gives it a second."*
- **`counterexample`** — present only when the engine refuted the property, absent
  otherwise, following `snippet`'s established behaviour on this exact route.

**`summary` does not move.** It is still counted from `items` and never asked of any
producer (`0096` decision 1), and `items` is still one per requirement, so `total` still
means *"requirements checked"*. `unverifiable` stops being structurally zero at `P14-F`,
not here — see decision 6.

### The merge rule, fixed here so `P14-F` does not decide it in flight

- Where the engine reached a verdict, **the engine's verdict is the item's `status`** and
  `producer` is `"engine"`. A proof beats a reading.
- **The agent's superseded verdict is preserved in `notes`**, as a sentence. Nothing is
  silently discarded — `0097` decision 2's shape, where warnings are persisted and shown
  rather than dropped.
- Where the engine reached no verdict — the requirement is not formalizable, the POU is
  outside `P14-C`'s subset, or the engine did not run — the item is exactly what 2.0.0
  produced, with `producer` `"agent"`.
- **`unverifiable` is emitted by the engine only**, and only in `BLUEPRINT_V2_5.md` §9.2's
  sense: a construct outside the defined subset. `0096` decision 7's distinction from
  `unknown` is unchanged and is not re-litigated here.

### Why `notes` is right for the superseded verdict and wrong for the counterexample

This looks like a contradiction of `0107` decision 3 and is not, so it is stated rather
than left to be reconciled. D3 refused to flatten the counterexample into `notes` because
doing so *"would discard the structure that made finding 2 the strongest result in the
spike, and would leave the Repair agent parsing English back into states."* A superseded
verdict is **a sentence a human reads**; the counterexample is **a structure a machine
reads** — `P14-I` feeds it to the Repair agent. The rule D3 states is about machine-readable
structure, and it is honoured, not bent.

## Decision 3 — `TraceabilityMatrix.proof_results` stays **declared and empty**

`0107` decision 3's third open question. **Answered: it stays declared and empty.**

**Fact F7 is why.** `TraceabilityMatrix` has no model anywhere in the machine — not a stub,
not a dataclass, nothing; the type is named only inside two tests' dormant-schema lists.
`proof_results` has **zero producers and zero consumers** in any `.py` or `.js`; both
sweeps return nothing and exit 1, which is the passing absence result. Filling it means
building a model, a producer, a store and an address — four new things for a matrix nothing
in the product asks for, and `0107` decision 7's eleven-row table gives them to nobody.

This is the `0094` decision 5 / `0096` decision 7 shape for the third time: **the field
exists, the producer does not, and the record says which**, so no later reader mistakes an
empty array for a measurement.

**The re-add point, named rather than left open.** On today's board it is a **candidate
row**, not a Phase 14 row — `PROGRESS.md`'s *"Candidates — named, not yet owned"* section —
owed by whichever block first needs a traceability matrix, which is no Phase 14 block.
**This record does not add that row**, because `P14-A`'s brief permits `PROGRESS.md` to
move only through `close-block.ps1`'s tick and forbids a hand edit; naming it here is the
durable form available to this block, and this bullet is the standing obligation.

## Decision 4 — the counterexample's shape

Not one of `0107` decision 3's three questions, but the thing `P14-A`'s row names first.
Derived from **`P13-K`'s actual engine output** (fact F11), not invented:

```
counterexample:
  engine        string,  required   e.g. "NuSMV 2.7.1"
  property      string,  required   the formal property text AS THE ENGINE RECEIVED IT
  states        array,   required   ordered; each: { assignments: [ {symbol, value}, ... ] }
  loop_start    integer, OPTIONAL   zero-based index into states; absent when the trace is finite
```

Five determinations inside that, each with its reason:

1. **`assignments` is an ARRAY OF `{symbol, value}` PAIRS, not a map of symbol keys.**
   Fact F8, measured rather than assumed: the contract set carried **51**
   `additionalProperties: false` sites at `7bd58fb` against exactly **one** free-form
   object — `GraphNode.attrs`, which predates the freeze. A symbol-keyed map cannot carry
   `additionalProperties: false` at all, and would be the second such departure in the
   repository. **After this change the count is 54**, the three the counterexample adds.
   Pinned by `test_the_counterexample_carries_additionalproperties_false_throughout`, which
   refuses a map where the array of pairs belongs.
2. **`value` is a STRING** — the engine's own rendering (`FALSE`, `TRUE`, `12`), not a typed
   reconstruction. Reconstructing a type means deciding what an SMV enum is in JSON, which
   is a translator question and belongs to `P14-D`. A string is what the engine printed and
   is honest about being that.
3. **`engine` is required, and it is provenance, not decoration.** `0107` decision 4 makes
   nuXmv a permitted **user-supplied drop-in** while NuSMV is the digest-pinned shipped
   binary. Without this field a trace from an unpinned binary is indistinguishable from one
   from the pinned one, and `0070` decision 2's whole point is that the pin is legible
   downstream.
4. **`property` is required and is what was actually proved**, not what the requirement
   currently says. `P14-H` mandates §9.2's human review step — approve or **edit** a formal
   property before it runs — so `Requirement.formal_property` can change after a report is
   stored. A report naming only the requirement would silently misdescribe itself.
5. **`loop_start` is OPTIONAL, and this is forced by the route, not chosen.** The result
   route sets `response_model_exclude_none=True` so that an absent `snippet` is omitted
   rather than serialised as `null` — which means **on this surface a null and an absence
   are indistinguishable on the wire**. A nullable-and-required `loop_start` would be
   emitted as absent anyway and the `required` list would be a lie. Absent means a finite
   trace; present means the trace loops from that index. A CTL counterexample omits it and
   an LTL one carries it, which is exactly what F11 measured — both forms in one NuSMV
   2.7.1 transcript at exit 0, `docs/verification/evidence/v2-p13k-smv-spike.txt` lines 437
   and 460–461.

**The delta is inline in `VerificationReport.schema.json`, not a new schema file.** That
file already inlines its item, evidence, span and summary sub-objects rather than
`$ref`-ing them; following it is what keeps `components.schemas` unchanged, which is the
arithmetic decision 7 has to report.

## Decision 5 — the schema delta as applied, with the models and the pins in the same change

`0081` decision 4's rule, unchanged: the contract, the models that mirror it and the freeze
pins move in **one** commit.

**`contracts/schemas/VerificationReport.schema.json`** — the only file under `contracts/`
that moves; **54 insertions, 0 deletions**. `producer` and `counterexample` are added to the
item's `properties`; **neither is added to its `required`**. Every object the counterexample
introduces carries `additionalProperties: false`, taking that count in this file from 3 to
6 — a tightening, in the direction the house style already runs.

**`backend/app/routes/verify.py`** — three new models mirroring the schema field for field,
on the discipline `0087` decision 3 established for the four already there:
`CounterexampleAssignment`, `CounterexampleState`, `Counterexample`. `VerificationItem`
gains the two properties. **Nothing under `backend/app/verification/` moves** — the agent is
untouched; this block moves the wire, not the producer behind it, and that package is in the
brief's `forbidden` list so a drift into it fails the staged-set check rather than resting on
the session's memory.

Two notes on how it was written, both of which are traps this repository has paid for
before:

- **The Pydantic docstring is wire-visible.** These classes' docstrings copy into the
  contract when a schema is regenerated from the model, so every piece of *reasoning* went
  into a `#` comment above the class or a `#:` field comment, never into a docstring that
  describes something other than the contract.
- **The leading comment's numeral was dropped, not corrected.** `verify.py` carried
  *"The four models below mirror …"*. This change adds three more, and a count restated in
  prose beside a set that grows is exactly the line a later block carries forward false.
  The numeral is removed and the removal is explained in place.

**`backend/tests/test_envelope_freeze.py`** —
`test_verification_report_model_and_its_parked_schema_agree` **grows rather than being
replaced**, round-tripping one report that carries all three shapes at once: an item with no
counterexample, an item with a looping (LTL) trace, and an item with a finite (CTL) trace.
Two tests join it: the `additionalProperties: false` sweep named in decision 4, and
`test_neither_added_item_property_is_required`, which holds decision 6 at the schema so a
later block that tightens only the schema still fails.

`VerificationReport.schema.json` **stays in `DORMANT_SCHEMA_FILES`**: the property that list
pins is *"parked on disk and named by the validity check"*, which is still true of it —
exactly as `0087` decision 3 and `0101` decision 3 each recorded when they touched it.

## Decision 6 — `producer` defaults to `"agent"`; `counterexample` is declared here and produced at `P14-F`

Not one of the gate's questions. It was surfaced in the brief so it was visible at approval
rather than discovered in the diff, and it is recorded here field by field rather than as a
single claim about "the delta".

### The stored-report trap, and how it is closed

**Fact F4 is the finding this record has to act on.** `GET /verify/{job_id}/result`
validates a document written by an **earlier version of the product**:

```
verify.py:538 (base 7bd58fb) -> :628 after   stored = await run_in_threadpool(read_report, job_id)
verify.py:539 (base 7bd58fb) -> :629 after   return VerificationReport.model_validate(stored)
store.py:33   (unmoved)                      REPORT_DIRNAME: Final = "verification"
store.py:50   (unmoved)                      return resolve_data_dir() / REPORT_DIRNAME / f"{job_id}.json"
```

Reports accumulate **one file per job** under `AUTOMATIONAI_DATA_DIR/verification/`, and
`0096` decision 5 extended `0038` decision 4's retention deferral to cover exactly this
store — so every report a 2.0.0 build ever wrote is still on disk, and none of them carries
either property added here. **A newly required item property would therefore make every one
of them fail validation on read and answer `500`.**

**So `producer` ships with a default of `"agent"`, and the default is true rather than
convenient**: every report stored before this change *was* agent-produced. `counterexample`
is simply optional, as `snippet` already is.

**Pinned, not trusted.** `test_a_report_stored_before_3_0_0_still_reads` in
`test_verify_route.py` drives a real generate → verify → fetch chain, then removes
`producer` from the stored document — producing the 2.0.0 bytes by **removal from the live
document** rather than by hand-authoring a fixture that could drift away from what the route
really writes — asserts the token appears nowhere in it, writes it back, and fetches again.
It answers `200`, reads as agent-produced, and validates against the tracked schema. Had it
not, the default would have been wrong and the block would have halted; a stub engine was
never an available answer.

### One property has a producer here and one does not

- **`producer` is NOT producerless.** `build_report` sets `producer="agent"` on every item
  it makes, in this same change. It is set **explicitly rather than left to the model
  default**: the default exists for documents this process did not write, and stating it at
  the construction site keeps the one live producer legible in the diff instead of resting
  on a default a reader has to go and look up.
- **`counterexample` is declared here and produced at `P14-F`.** That is a
  declared-but-producerless field of the kind `0081` decision 4 warns about, and it is taken
  **deliberately**, on `0096` decision 7's precedent — the same release reserved the
  `unverifiable` **enum value** with no producer, in this same schema, and recorded which
  was which. `P14-F` is `dep:P14-A` precisely so the gap is one block wide.

**`unverifiable` is still structurally unreachable, and this record does not change that.**
Fact F5: `VerdictStatus = Literal["pass", "fail", "unknown"]` admits three values, and
`count_claims` derives every summary field from the claims alone, so nothing in the machine
can emit the fourth. `0096` decision 7 reserved it for `P14-F`, and `P14-F` is where it is
redeemed.

## Decision 7 — the additive-only arithmetic, and `API_VERSION` did not move

`0107` decision 3 bounds this release to **additive only** and makes `API_VERSION` moving a
**halt**, not a decision. Both are re-derived here by machine census over the base commit
`7bd58fb` and the working tree, each number printed from the stored blob on one side and the
live file on the other — never from the working tree for both halves.

| Measure | base `7bd58fb` | after | verdict |
|---|---|---|---|
| `contracts/openapi.json` paths | 26 | 26 | SAME |
| `contracts/openapi.json` `components.schemas` | 30 | 30 | SAME |
| `contracts/openapi.json` `info.version` | `1.0.0` | `1.0.0` | SAME |
| `contracts/openapi.json` canonical bytes | 29934 | 29934 | SAME — **zero diff** |
| `VerificationReport` `items[]` properties | 4 | 6 | **+2**, both optional |
| `items[]` `required` entries | 4 | 4 | SAME |
| `status` enum values | 4 | 4 | SAME |
| values added to any **pre-existing** enum | — | 0 | SAME |
| entries added to any **pre-existing** `required` list | — | 0 | SAME |
| entries removed anywhere in the document | — | 0 | SAME |
| `additionalProperties: false` sites in this schema | 3 | 6 | +3, a tightening |

**Two of those rows deserve the fuller number, because a bare zero beside a visible diff
would read as false.** `P14-A`'s exit criterion E3 claims *"enum values added 0, required
entries added 0"*, and the reading that makes both true is *added to a pre-existing list* —
which is the reading that matters, since it is an existing enum or an existing `required`
list gaining a member that breaks a consumer. Counted across the whole document instead, the
schema's enum values go **4 → 6** and its `required` entries **18 → 24**. Every one of those
additions sits inside a property that did not exist a moment ago: the two enum values are
`agent` and `engine` on the new `producer`, and the six `required` entries are `engine`,
`property`, `states`, `assignments`, `symbol` and `value` inside the new `counterexample`.
**Nothing was added to anything that already existed**, and both counts are recorded so a
later reader can check either.

**`API_VERSION` did not move.** It is the string `1.0.0` at `backend/app/version.py:8`, and
`contracts/openapi.json`'s `info.version` is `1.0.0`;
`test_api_version_did_not_move_when_the_envelope_opened` holds the two to each other — the
pin `0087` decision 4 added because nothing anywhere had held them together before. This
block does not stage `backend/app/version.py`; the file is in `P14-A`'s `forbidden` list, so
the finding cannot quietly become an edit. **The IPC contract version moves when the IPC
contract's *shape* moves, and here it did not** — no path, no `components.schemas` entry, no
changed response shape on any existing route.

## One correction to `P14-A`'s own brief

The brief's halt-conditions section reads: *"`docs/**` and `contracts/**` are LF in index
and worktree with no `-text` rule."* **The index half is right and the worktree half is
wrong.** Measured this session before the first edit:
`contracts/schemas/VerificationReport.schema.json` was **CR=70, LF=70** — CRLF in the
working tree — and `git ls-files --eol` reports `i/lf w/crlf attr/` for it, for
`backend/app/routes/verify.py` and for `backend/tests/test_envelope_freeze.py`.
`backend/tests/test_verify_route.py` really is `w/lf`.

Nothing turns on it here: no `-text` rule applies, git normalises to LF on commit, and no
preflight gate reads these files' line endings. It is corrected because a line that reads as
true and is not is exactly what `CLAUDE.md`'s line-ending section exists to stop being
carried forward. **Every file this block edited was byte-counted before and after, in this
session**, per that section's *treat every editing tool as a flipper* rule: the schema went
CR=70/LF=70 → CR=124/LF=124, `verify.py` CR=539/LF=539 → CR=629/LF=629,
`test_envelope_freeze.py` CR=1426/LF=1426 → CR=1620/LF=1620, and `test_verify_route.py`
CR=0/LF=600 → CR=0/LF=666. No file flipped.

**A third measurement in `CLAUDE.md`'s open disagreement about the Edit tool.** That section
records `P6-B` (2026-08-18) measuring no flip and `P13-F` (2026-08-25) measuring CR→0 twice,
leaves the two standing against each other, and tells a session to byte-count the file it
actually edited. Almost every edit in this block went through a byte-level Python rewrite
that preserves the file's own form by construction, so those prove nothing about the tool.
**One did not**: the `Any` annotation mypy required on `test_envelope_freeze.py` was applied
with the **Edit tool**, on a CRLF file, with no other writer touching it, and the count was
**CR=1620/LF=1620 before and CR=1620/LF=1620 after**. That is `P6-B`'s result, not
`P13-F`'s. It does **not** settle the question and is not offered as settling it — one
observation two days after a contrary one settles nothing, which is the reason that section
tells each session to measure rather than to look the answer up. It is recorded so the
series has a third entry with a date against it.

## A trap this block found and closed: schema prose can corrupt a token census

Fact F8's re-derive command is:

```
grep -rn -e additionalProperties contracts/ | grep -c -e false
```

It counts **lines** that contain both tokens. The first draft of the `assignments`
description read *"…so that every object here can carry additionalProperties false."* —
prose that contains both tokens on one line, and which the pipeline therefore counted as a
site. The census came back **55** where the structural count of real
`additionalProperties: false` keys said **54**, and the two disagreed by exactly that
sentence.

**The description was reworded, not the census** — it now reads *"…can be closed to unknown
properties"* — because the census is what several records rely on and a schema that breaks
the sweep used to measure it is a trap laid for every later block. With the prose changed,
the line count and the structural count agree at **54**, and the delta over base is **+3**,
which is the number of objects the counterexample introduces.

This belongs to the family `CLAUDE.md`'s platform-facts section already collects — a
clean-looking check that is blind to the question. The new member is: **a token census over
a document is corrupted by that document's own prose about the token.** Two defences, both
cheap: count structurally (parse the JSON and walk it) as well as by grep, and cross-check
the two before believing either.

## What this record does NOT decide

Named so that no later block reads an omission into it:

- **The engine itself.** No `.smv` file, no translator, no NuSMV invocation, no
  `PINNED_ASSETS` entry. `P14-B`, `P14-C`, `P14-D`, `P14-F`.
- **`Requirement.formal_property`'s producer.** `P14-G`, and it is **safety-critical** — a
  fourth agent system prompt, frontier floor, mandatory halt per `run-block` §5 and `0031`
  decision 5.
- **Rendering the trace.** `P14-H`. Fact F10 was re-derived: the served page renders
  `summary.unverifiable` at `backend/app/ui/app.js:2855` and iterates `report.items` reading
  **named properties only** at `:2859`, so an added item property is ignored rather than
  breaking the page. `app.js` is not in this block's diff.
- **The prover toggle.** Decision 1 names the shape it would take, and why it is not built.
- **A `TraceabilityMatrix` model.** Decision 3.
- **Anything about the installer, the `v2.0.0` tag push, or `0056`.** `0095`'s pause
  governs the first two.

## Standing obligations this record opens or leaves standing

1. **`proof_results`' re-add point** — decision 3. A candidate row, unowned, and this record
   is where it is written down. Not added to `PROGRESS.md` by this block, which may not hand
   edit that file.
2. **`counterexample` has no producer until `P14-F`** — decision 6. Deliberate and
   time-boxed by `P14-F`'s `dep:P14-A`.
3. **`unverifiable` is still emitted by nothing** — decision 6. `0096` decision 7's
   reservation stands open, redeemed at `P14-F`.
4. **The three obligations `P13-M` opened remain untouched and still owed** — the `v2.0.0`
   tag push, the stale `dist/` tree, and the unmeasured 2.0.0 installed-file counts.
   `0095`'s pause governs the first.
