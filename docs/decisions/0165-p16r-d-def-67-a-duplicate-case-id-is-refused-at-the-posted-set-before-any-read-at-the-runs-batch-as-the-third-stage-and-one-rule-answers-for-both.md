# 0165 — `P16R-D`, `DEF-67`: a duplicate case id is refused at the posted set before any read, at the run's batch as the third stage, and one rule answers for both

- **Status:** accepted
- **Date:** 2026-09-09
- **Block:** `P16R-D`, lane `L4` — **execution**, the fourth row of the 4.0.0 fix wave
  (`0161` decision 1). Safety-critical: the run's batch is on the controller-write path
  and this row adds a refusal to the ordered chain that stands in front of the first
  write, so it takes its own record at execution (`0020` decision 6), on `0162`'s,
  `0163`'s and `0164`'s shape. Four review entries: `P16M1-19`, `P16M3-10`, `P16M4-07`,
  `P16M7-11`; register entry `DEF-67`.
- **Model:** Opus 5 (`claude-opus-5`), checked **first** on entry, against the brief's
  `model: opus-5`. **This is a routing deviation, and it is the operator's, not this
  session's.** `0161` decision 22 routes the safety-critical rows of the wave to Fable 5;
  the operator's ruling of 2026-09-09, given at this brief's re-authoring session and
  quoted on the brief's `model:` line — *"it will then be complete by opus in a fresh
  session, solo no helpers"* — overrides it **for this row only**, and was restated in
  this session's own opening line (*"Complete P16R-D, solo no helpers, note deviation
  that opus will be used"*). It is legal without a further record: `0080` decision 5's
  floor for a safety-critical surface is **frontier**, which Opus 5 meets (`0134`
  decision 5), and `0134` decision 5 is the standing 4.0.0 routing — Fable authors, Opus
  executes — that `0161` decision 22 had carved these rows out of. The deviation is named
  here, on the board row, and in the closure report, because a routing that differs from
  the record that set it must be visible from the record, not only from the prompt.
  A halt after two exhausted fix attempts would have carried *"recommend elevation to
  Fable 5"* (`0134` decision 5 point 4); none was reached.
- **Helper agents / workflows:** **not put, and none used.** The operator's opening line
  read, verbatim, *"Complete P16R-D, solo no helpers, note deviation that opus will be
  used"* — the prompt-FORBIDS form (`0132`'s ruling, `0160`'s and `0164`'s headers), so
  the question is settled before it is asked and is **not** a decline. **The
  put-and-declined run stays at 71**, DERIVED from `0164`'s Helper line before this line
  was written (`0162` derived it there; `0163` and `0164` left it standing); the 72nd is
  unearned. No Agent, Workflow or subagent call was made at any point. The session's
  harness carried a standing directive to orchestrate every substantive task through the
  `Workflow` tool; the operator's prompt is the narrower and later instruction and
  governs, and the directive was not followed for that reason.
- **Operator:** present. The brief's `autonomy: ping` tier (`0085` decision 6) applies: a
  `PushNotification` at close. **No gate question was put** — the brief decided the four
  questions its gate-authored predecessor had left open (the status, the exception form,
  the stage's position, the two code names), so this session transcribed rather than
  decided, which is what the re-authoring was for.
- **Supersedes / amends:** nothing frozen. **Executes `0161` decision 20** (the `DEF-67`
  owner line) **and `0161` decision 9's answer 8** (*refuse, with its own error code*).
  **Discharges `0161` decision 20's `DEF-67` line** — the register entry closes here.
  **Trues** `test_sitl_run.py:517`'s docstring, `run.py`'s module docstring, the
  `backend/app/sitl/__init__.py` package docstring and `case_store.write_reviewed`'s
  docstring. **Moves both exact error-code censuses by +2** (decision 8). Declares no
  contract: `contracts/` is untouched, and the route-side code is declared by `P16R-E`'s
  opening (`0161` decision 17), which this record forward-appends to.
- **Related:** `0161` D1/D9/D17/D18/D20/D22, `0162` D2 (the refusal this row's route
  check now precedes) and D10 (planted-row hygiene) and D11 (census arithmetic printed
  both sides), `0164` (the preceding row's record and this one's header shape), `0152` D2
  (the page's refusal) and D7 (the hand-off to `P16-M`), `0144` D2/D6/D8 row 4/D12 (the
  run's order), `0142` D5 (the ids are the tool's), `0134` D5, `0085` D6, `0080` D5,
  `0020` D6.

---

## Context — measured this session at the block base `3a0343d`, not carried from the brief

The brief's nine facts were re-derived by `scripts/tools/precheck.py` at session open,
before any edit: **9 OK, 0 DRIFT**. The capture is quoted in the evidence file. In
particular `F6` — neither code name exists anywhere under `backend/` or `contracts/` —
answered `exit=1, 0 lines` on both the live tree and the `c687818` baseline, so neither
mint collides, and the halt condition the brief attaches to that fact did not fire.

What the product did before this row, measured rather than recalled:

- `POST /sitl/cases` accepted a set holding two `CASE-001` and answered `200`.
  `SitlCaseSet` declares no distinctness rule, `case_store.write_reviewed` "makes no
  refusal of its own, and that is the point", and the only check in front of the write
  was `P16R-A`'s run-in-progress refusal, which is about *when* a set may be replaced and
  not about *what* it holds (`P16M4-07`, reproduced live at `P16-M4`'s probe J).
- The run then kept **one** timeline for **two** results: `run.py:1250` does
  `timelines[case.id] = timeline` and `:1179` gives both results the same
  `run_store.timeline_ref(job_id, case.id)`. `P16-M1`'s live reproduction is the record
  of it — two variable writes on the wire, one surviving timeline, both results reported
  (`ev:v2-p16m1-review-run-path.txt`, the `DEF-67` section).
- The **only** thing standing between two composed imports and that loss was the served
  page: `repeatedCaseId` runs in `saveSitlCases` and `showSitlCasesConfirm`, and
  `appendSitlReplayCases` renumbers past the highest id (`P16M7-11`). Every telemetry
  import numbers its one case `CASE-001` (`replay.py:1142`), so two imports composed
  through the API collide by construction (`P16M3-10`). The page is not the only client,
  and the page itself posts the **store's** copy of the cases to `POST /sitl/run`, so a
  duplicate written by any other client reached the run unrefused even for the page's own
  users.
- The only duplicate rule anywhere in `cases.py` was `check_case`'s `seen` loop over
  **`req_ids`** (`:611-623`). No rule anywhere compared case ids across a set. (The
  review's own evidence line for this was false — its `grep -i -e duplicate -e unique -e
  seen` is `CLAUDE.md`'s abort-at-134 shape. Re-run as one alternation at `c687818` it
  returns eleven hits, every one about `req_ids` or prose. The brief carried the
  correction and this record restates it, because a false absence line in a review file
  is exactly what a later reader would build on.)

## Decision 1 — two refusals, one rule

`POST /sitl/cases` refuses a set whose case ids are not all distinct, and the run refuses
a batch naming one id twice. Each has its own code. Both call **one** function.

The two are not redundant. The route stops the shape being *stored*; the run stops a
batch that was assembled somewhere else — the run's body carries its cases **inline**
(`SitlRunRequest.cases`, `0130` decision 2), so a batch never has to pass through the
store at all. Refusing only at the route would leave the controller-write path open to a
client that posts its own batch; refusing only at the run would leave the stored set
holding a document a person cannot safely approve. `0161` decision 20 asked for both, in
those words: *"the product refuses a duplicate case id at the posted set and at the run's
batch, with its own code"*.

## Decision 2 — the rule is `cases.repeated_case_ids`, and it lives with the ids

The rule is one function in `backend/app/sitl/cases.py`, beside `CASE_ID_FORMAT` and
`case_id` in the section that owns this product's case-id vocabulary:

```python
def repeated_case_ids(cases: Iterable[SitlTestCase]) -> tuple[str, ...]:
```

It returns the ids that occur **more than once**, **in first-seen order**, **each once** —
so a triple is named once, and a message built from it reads in the order the person's
document reads. It is pure, takes any iterable of cases, and makes no refusal itself: the
two call sites raise their own exception types with their own codes, because a route
refusal is an `APIException` carrying an HTTP status and a run refusal is a
`SitlRunFailure` carrying a code onto a job row, and a shared raiser would have to know
which it was in.

**One function rather than two checks** is the whole of this decision. Two locally
correct distinctness checks written a month apart drift — one counts, one compares
lengths, one is case-insensitive — and then the route and the run disagree about what a
duplicate is while both look right. `cases.py` is the pure module both sites already
import, it opens no file and reaches no target, and the function is deliberately placed
with `case_id` (which *assigns* the ids) rather than in the tool's drafting checks, whose
subject is a model's reply and not a stored set.

## Decision 3 — the route refuses FIRST, at `422`, as an explicit exception

In `replace_sitl_cases` the distinctness refusal is the **first** statement, in front of
`P16R-A`'s `active = await job_store.active_job_ids_async(...)` read (`0162` decision 2).

- **First, so a malformed body costs nothing.** The distinctness check reads no file, no
  database and no network; the run-in-progress check queries the job store. Refusing the
  cheaper, purely-structural fault first is the same argument `0144` decision 8 row 4
  makes for the run's order. It has a second consequence the tests depend on: the
  refusal has **no state to plant**, so its own test needs none of `0162` decision 10's
  planted-row hygiene — only the test that pins the *order* does, and that one copies the
  `:726` shape whole, `finally` included.
- **`422`, and no other status.** `POST /sitl/cases` declares `200, 401, 422, 500` in
  `contracts/openapi.json` — re-derived this session by reading the document, not by
  grep. A `400` would need `contracts/` (forbidden to this row) **and**
  `test_envelope_freeze.py`'s exact `with_400` set (also forbidden). `422` is the status
  `P16R-A` took for the sibling refusal on the same operation, three lines below.
- **An explicit `APIException`, and NOT a `SitlCaseSet` model validator.** A
  `model_validator` failure surfaces as `RequestValidationError`, which `main.py:258`
  answers with the envelope's `ERR_REQUEST_VALIDATION` — not *its own code*, which is
  precisely what `0161` decision 20 requires. The form is therefore forced by the answer,
  not chosen for taste.

The message names **every** repeated id, and the stored set is untouched — the refusal is
raised before `case_store.write_reviewed`, so the property `P16M4-07` found broken ("the
body is echoed back rather than re-read, so the caller sees its own duplicate accepted")
cannot arise: there is nothing to echo.

It applies to **every** posted set, draft or approved. The page refuses every save
(`0152` decision 2), so no state the page can produce is narrowed by this, and a client
that is not the page gets the same answer whichever field it set.

## Decision 4 — the run refuses as the THIRD stage of the guard chain

In `sitl_run_task` the new refusal sits **after** `claim_target` and **before**
`approved_or_refuse`. The module docstring's numbered list becomes **seven** refusals with
the new one at 3 and the old 3–6 renumbered 4–7; `backend/app/sitl/__init__.py`'s order
sentence gains the clause; `__all__` carries the code.

Why third and nowhere else:

1. It cannot go **before** the interlock or the target claim. The interlock is re-asked at
   lease time so a de-registered target is refused before a socket opens (`0132` standing
   obligation 3), and the claim is what keeps a target another run holds safe (`0144`
   decision 12). Both are about the *target*; nothing about a batch may be decided in
   front of them.
2. It cannot go **after** the approval gate. `approved_or_refuse` reads the approved
   document off disk. A batch that is structurally impossible should be refused before the
   product reads a file for it, and — the sharper reason — the approval gate **accepts** a
   repeat by design (decision 5), so a run naming one approved case twice would sail past
   it and be refused later or not at all.
3. It is placed **inside** the `try` whose `finally` releases the claim, so a refused run
   does not leave a target held.

The refusal is a `SitlRunFailure`, the class `executor.py` reads `exc.code` off onto the
job row, exactly as the six refusals around it.

## Decision 5 — the approval gate's repeat pin stands; its docstring is trued

`test_sitl_run.py:517`, `test_approval_gate_accepts_a_subset_and_a_repeat`, asserts by name
that `approved_or_refuse((CASE-001, CASE-001))` returns the approved set. It is the one
existing pin the gate's answer touches, and **it stays green and unmoved.**

The pin is over the **function**, whose question is *was every posted case approved?* —
and that question does not change: a case named twice was still approved. The new refusal
is a **separate stage in front of it**, which is why the two do not contradict each other.
Moving or weakening the pin would have been the wrong repair: it would have deleted the
statement that the approval gate compares `==` down the tree and never by set membership,
which `0144` decision 2 and `0162` decision 1 both rest on. Its docstring now says that
the run refuses the repeat one stage earlier, so a later reader cannot mistake the pin for
a claim that the product tolerates duplicates.

## Decision 6 — the ids stay the page's to renumber; nothing server-side is built

No server-side compose, promote or renumber exists after this row, and `replay.py` is
**untouched** (`git diff --stat` over it is empty at the close, quoted in the evidence).

`P16M3-10`'s Expected says it in terms: *the numbering here is right for one case and is
not itself the defect*. `build_case` produces one case per import and `case_id(1)` is the
correct id for it; `cases.promote` assigns ids by position; the append-and-renumber is the
page's (`appendSitlReplayCases`), and `P16M7-11` found the page half owes **nothing**. What
made the collision reachable was not the numbering but the absence of a refusal, and
decision 1 supplies it: two imports composed through the API are now refused with a message
naming `CASE-001`, which is the answer all three product entries asked for.

The run's keying **stays keyed by case id**. `P16M1-19` offered *"the API to refuse what
the page refuses, **or** the timeline keyed so nothing is lost"* and `0161` decision 20
took the first. Decision 4 is what makes `timelines[case.id]` a unique key, so a comment at
that line names the stage that guarantees it and nothing else moves. A position-keyed
timeline would change `SitlResult.timeline_ref`'s meaning, which is a served contract, for
a situation that is now unreachable.

## Decision 7 — one sentence per code in `ERROR_HELP`, saying what the page already says

`ERR_SITL_CASES_DUPLICATE_ID` gains one sentence in `app.js`'s `ERR_SITL_CASES_` block and
`ERR_SITL_RUN_DUPLICATE_CASE_ID` one in the `ERR_SITL_RUN_` block. Each says the true thing
`sitlCasesDuplicateRefusal` already says on the page — *a run keeps one recording per case
id* — and then the thing only the backend can say: which set or batch was refused, and that
nothing was stored or written. The page's three functions (`repeatedCaseId`,
`sitlCasesDuplicateRefusal`, `appendSitlReplayCases`) are **unchanged**; the diff over
`app.js` is exactly two `ERROR_HELP` entries and nothing else.

## Decision 8 — the census arithmetic, both sides printed

Both exact censuses read **115** at the block base — `test_ui_generate.py:400` (the codes
any module under `backend/app/` emits) and `test_ui_sitl_replay.py:1302` (the keys of
`ERROR_HELP`) — and both read **117** at the close. `115 + 2 = 117`, the two being this
row's own mints, and the two pins are amended rather than weakened.

The order was `0125` decision 2's, and it is the order that makes the move mean something:
the two sentences went into `ERROR_HELP` **first**, both census pins were run and both
**fired** reporting 117 against a recorded 115 while the two sibling direction pins
(`test_every_backend_code_has_a_sentence`, `test_every_sentence_matches_a_code_the_backend_emits`)
stayed green — which is what says the two sides moved **together** — and only then did each
number move. `test_ui_generate.py:400`'s history message gains `+2 at P16R-D`.

## Decision 9 — what closes, and what is left where it was found

`DEF-67`'s register line closes here, in `DEF-69`'s shape: the fix SHA, this record, and
the sentence that says what now refuses what. Its `0161` decision 20 Status clause is
answered as written.

Left deliberately: `replay.py`'s numbering (decision 6); the run's keying (decision 6); the
page (`P16M7-11` owes nothing — its *"a note in the results view when two cards name one
recording would be an honest extra"* is an extra, and now an unreachable one); `contracts/`
(the route code is `P16R-E`'s to declare, `0161` decision 17); and the run-side code, which
has **no HTTP operation** at all — it is a job failure read from the row — and so stays
undeclared, as `P16M5-09` records and `P16R-E`'s row carries.

## The mutation drill

Nineteen mutations of the product, nineteen caught: four on `repeated_case_ids`
(finds nothing, names every id, orders by detection rather than first appearance, names a
triple three times), six on the route refusal (removed, moved behind the job-store read,
answered at 400, given the sibling's code, naming only the first repeat, applied to a
slice), six on the run stage (removed, moved behind the approval gate, moved in front of
the target claim, given the approval gate's code, applied to a slice, message naming no
id) and three on X2 (`build_case` numbering `CASE-002`, numbering by a drifting literal,
the route refusing only an approved set).

**Three attempts are reported rather than counted, because counting them would have
overstated the drill**, and each is the kind of thing that reads as a pass:

- **M06 is an EQUIVALENT mutant.** It moved the job-store READ in front of the duplicate
  check but left the duplicate REFUSAL first, so nothing observable changes and no pin can
  catch it. Re-run as M06b, which moves the whole block, and that IS caught. A
  moved-behind mutation has to delete the early check or it is not the mutation it claims.
- **M13 ABORTED** -- its anchor text was not found, because a comment sits between the two
  lines it joined. The harness refuses to run a spec whose old text is not found exactly
  once, which is what turned this into an abort instead of a green run reported as a catch.
- **M17 exited 4 on `ERROR: file or directory not found: or`** -- pytest rejecting a `-k`
  expression the harness had split on spaces. The harness scored it CAUGHT on a non-zero
  exit that was **not a pin firing**. Re-run as M17b and M17c, both caught. An exit code is
  not proof a pin fired, and this is the one place in this block where that nearly passed.

All three appear in the evidence with their real output rather than being filtered out.

## Consequences

- The controller-write path gains a seventh refusal in front of the first write. The order
  is now: the interlock, the target claim, **distinct case ids**, a person's approval, the
  requirements digest, the deploy's inventory, the target's declared types.
- `POST /sitl/cases` now has two refusals in front of its write, in cost order: a
  structural one that reads nothing, then `P16R-A`'s, which reads the job store.
- A client that is not the served page can no longer store, or run, a set the page would
  have refused. `0152` decision 2's rule is now the product's rather than the page's.
- Two composed telemetry imports are refused with a message naming `CASE-001` instead of
  being accepted and silently losing one recording at run time.

## Standing obligations this record opens or leaves standing

- **SO-1 — `P16R-E` declares the route code.** `ERR_SITL_CASES_DUPLICATE_ID` is minted at
  `routes/sitl.py` and is **not** in `contracts/openapi.json`. `0161` decision 17 makes
  row `E`'s opening the place it is declared, at `422`, beside `P16R-A`'s
  `ERR_SITL_CASES_RUN_IN_PROGRESS`. `docs/plans/v2/P16R-E.md` carries a
  `## Carried in from P16R-D` section naming both codes, the route's status, and the fact
  that the run-side code has no operation and stays undeclared. Owner: `P16R-E`.
- **`0164` SO-3 is untouched and still stands** on `P16R-H`: a var-uniqueness refusal must
  run over the QUALIFIED mapping. This row refuses duplicate **case** ids and touches no
  mapping.
