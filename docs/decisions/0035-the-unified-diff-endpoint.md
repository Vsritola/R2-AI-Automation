# 0035 — the unified-diff endpoint: what is shown, what producing it writes, and how it finds its project

- **Status:** Accepted
- **Date:** 2026-08-14
- **Block:** `P2-F` (`PROGRESS.md:89`), lane **L1**, `dep:P2-E` (`done`). Brief:
  `docs/plans/v1-slice/P2-F.md` @ `77ce170`.
- **Model:** Opus 5. `V1_SLICE_MASTER_PLAN.md` §11.2 routes L1 to Opus; the lane label and the
  safety-critical surface agree, so there was nothing to resolve.
- **Decided by:** the user, 2026-08-14, at this block's opening gate. Three questions, put in
  one interruption in the plain-language form `V1_SLICE_MASTER_PLAN.md` §11.4 requires — what
  it is, why it matters now, options with real-world pros and cons, a named recommendation, and
  deferring made safe. **Verbatim answers are quoted in decisions 1, 2 and 3.**
- **Scope:** a new HTTP path and its response schema; one new module; one new read-only method
  on the job store; `contracts/openapi.json`. **No change to** `CodeEdit`, `GeneratedCode`,
  `Job`, `JobModel`, `Job.schema.json` or any existing schema; **no edit to**
  `serializer_twincat.py`, `twincat_unwrap.py`, `line_map.py` or `backend/app/graph/**`; **no
  write into the engineer's project**.

---

## Why this record exists at all

The block halts by construction and could not have been executed without one. It adds a **new
HTTP path**, which is a frozen-envelope change under `0026`, and it reads through the
apply/serialization gate that `run-block` §5 and `BLUEPRINT_V2_4.md:231` put on the
safety-critical list. `V1_SLICE_MASTER_PLAN.md` §6.4's in-flight latitude reaches neither, and
reversibility is not an argument (`0020` Decision 6).

`0033`'s "Not decided here" handed the unified-diff producer to this block by name
(`0033:248`): *"`P2-F`. This block computes no diff outside its own tests."*

## Context — what `P2-E` left, re-derived at `77ce170`

A validated `GeneratedCode` now becomes a **verified `.TcPOU` on disk** — GUIDs and every byte
outside the edit intact — in a workspace under the tool's own data directory. Nothing shows it
to anyone. This is the "review it in a diff" step of the journey
(`V1_SLICE_MASTER_PLAN.md:68`), and it is the last thing between a produced container and a
human being able to judge it.

Five facts the questions turn on were confirmed first-hand at `77ce170` before this record was
written (`run-block` §1.4), because a brief is only as good as the commit it was written at and
a transcribed claim has outlived its truth here four times:

- **No diff producer exists anywhere in the application.** `grep -rn
  "difflib\|unified_diff\|def .*diff" backend/app/` exits **1** with **empty stdout**; the
  non-zero exit with no output *is* the finding. `grep -rni diff contracts/` likewise exits
  **1**.
- **A read endpoint has neither `400` nor `422` available.** `test_generate_route.py:693` pins
  `/generate/{job_id}/result` to `{"200","401","404","500"}`. `422` is pinned to body-taking
  POST operations and the `400` set to exactly two routes
  (`test_envelope_freeze.py:568-576`).
- **`JobModel` does not carry the submitted request** — nine fields, none of them the payload
  (`jobs.py:45-56`). `payload_json` is written at `jobs.py:206` and read by exactly one place,
  `executor.py:636`'s crash-recovery reclaim.
- **`GenerateRequest.project` is optional** — `str | None = None`
  (`routes/generate.py:132`) — while `apply_generated_code(project=...)` requires a `str`
  (`apply.py:388`), and `GraphQuery.projects = ()` means *no filter on this field*, i.e. every
  project (`store.py:131`).
- **`prepare_container` is public and writes nothing** — it returns `(bytes, RewrapResult)`
  (`apply.py:277-340`) — so a non-writing diff **is** buildable, at the cost of the round-trip
  proof, which can only run against a file because `unwrap()` takes a `Path`.

None of the five contradicted the brief.

---

## Decision 1 — the diff is the whole container, before and after

> **Verbatim answer: "The whole file, before and after (Recommended)."**

The blueprint asks for two different diffs in two places and never says which:
`BLUEPRINT_V2_4.md:53` wants a side-by-side viewer for *generated code*; `:158` wants the
written container to produce a *minimal VCS diff*. The acceptance criterion measures the
container — `V1_SLICE_MASTER_PLAN.md:1073`: *"Journey runs twice, `.TcPOU` diff is one hunk
with GUIDs intact."*

**Decided: the payload is a unified diff of the container's bytes, before against after, one
per container the answer touched.** What it does *not* show is the point of it: if only the
changed code appears and nothing else moves, that is direct visual proof the tool left every
identifier, every GUID and every untouched line alone — the strongest claim this product
makes, and the one the final acceptance test measures. The changed Structured Text is legible
inside it because the code is stored as ordinary text lines within the container.

A code-only view was offered and not chosen. It is cleaner to read and it would have avoided
decision 4 entirely, but it cannot show that nothing *else* changed.

## Decision 2 — producing a diff writes into the tool's own workspace, and proves it first

> **Verbatim answer: "Yes, save and verify first (Recommended)."**

The only routine that produces the "after" bytes also writes them under the data directory and
runs the round-trip proof (`apply.py:445-461`). `prepare_container` is the non-writing
alternative and it forfeits that proof.

**Decided: the route calls `apply_generated_code`.** The container is produced, written to the
tool's own workspace, and re-opened to prove it still unwraps losslessly — *then* the diff is
computed from that proven result. The engineer is shown something that has already passed the
safety check, not a proposal that might not survive it.

Consequences, stated so they are not discovered:

1. **A read request has a side effect.** `GET /generate/{job_id}/diff` creates a file. It is in
   the tool's own data directory, never in the engineer's project, and `workspace_name`
   (`apply.py:156-175`) derives a deterministic name, so re-requesting the same diff overwrites
   its own previous output rather than accumulating.
2. **A failed round-trip proof is a refusal, not a warning**, and `apply.py` already deletes
   every file it wrote in that case (`0033` decision 2.3). The caller sees a refusal and no
   diff, which is correct: there is nothing safe to show.
3. **This adds a second caller to the `apply/` workspace without adding a retention policy for
   it.** No row owns one. Carried below.

The alternative — compute in memory, write nothing — would have shown a difference for a result
nobody had proven re-opens cleanly, and the engineer could approve it before anyone knows. That
inverts the order the safety rules set out: produce into a scratch area, check it, review it,
then confirm.

## Decision 3 — the project is read back from the job's own stored request

> **Verbatim answer: "Look it up from the original request (Recommended)."**

`apply_generated_code` requires a project; the stored answer carries none
(`routes/generate.py:252-262`); `JobModel` carries none; and `GraphQuery.projects = ()` means
*every project*, so defaulting is not a safe fallback but an unscoped search.

**Decided: the route reads the submitted `GenerateRequest` back out of the job row's
`payload_json` and takes `project` from it.** Nothing new appears on any published interface,
the caller supplies nothing and therefore cannot get it wrong, and the answer stays tied to the
job that produced it.

Two consequences:

1. **A second reader is added to `payload_json`.** Until now `executor.py:636` was the only
   one. This is a new read-only method on `JobStore`; it adds no column, changes no wire model,
   and `Job.schema.json` is untouched.
2. **A generation submitted with no project is refused, in plain words naming what is
   missing** — never guessed at, and never widened to every project. See decision 5.

Letting the diff request name its own project was offered and not chosen: the caller could name
a *different* project than the one the code was generated against, the tool has no way to tell,
and the answer would look entirely normal and be about the wrong files. That is the same hazard
`0033` decision 1 rejected when it declined to let anything outside choose the target container.
Recording the project alongside the answer at generation time was also offered; it is the
cleanest long-term shape, and it changes the format of something already written and already
read by a shipped endpoint, for the benefit of a part that did not exist yet.

## Decision 4 — the diff text is a best-effort decode, for display only, and says when it is lossy

This decision is forced by decision 1 and is the block's first real trap. It was **not** put to
the operator: the brief anticipated it as a consequence of Q1 rather than a question of its own
(`P2-F.md`, "What each answer costs the executing session"), and both honest options are
internal. It is recorded here rather than taken in flight because it governs what a user is
shown.

`unwrap` decodes with a ladder — `utf-8-sig`, then `cp1252`, then a lossy `utf-8`
(`twincat_unwrap.py:113-152`) — and `UnwrapResult` carries **no codec** (`:84-98`).
`serializer_twincat.py:141-143` and `:360-364` say so on their face and refuse non-ASCII
replacement text for that reason. A unified diff is a **text** operation over **bytes**, so the
`.decode("utf-8")` that is correct in `test_apply_bridge.py:337-372` on an ASCII fixture would
raise on a `cp1252` container — a container this product otherwise handles correctly.

**Decided: both sides are decoded as UTF-8, strictly where that succeeds and with replacement
characters where it does not, and the payload carries a flag saying which happened.**

The reasoning that makes this safe rather than sloppy:

- **The decode cannot manufacture a false difference or hide a real one.** It is applied
  identically to both sides. Outside the serializer's substitutions the bytes are proven
  identical (`RewrapResult.unchanged_segments`), so identical input decodes to identical output
  and produces no diff lines. The "nothing else moved" proof of decision 1 survives intact.
- **Nothing decoded is ever written anywhere.** The bytes that would be applied are
  `RewrapResult.content`, produced by byte-level substitution inside the serialization gate. No
  decode touches them. The diff is a view and only a view.
- **The degradation is reported, not hidden.** That is the discipline `unwrap`'s own
  `DegradationStage` already sets: a degraded read is made visible rather than passed off as a
  clean one.

Refusing any container that does not decode cleanly was the alternative. It would leave the
product unable to *review* a container class it can correctly *rewrite*, which is the worse
failure and a confusing one to receive.

**Asking `unwrap` to start reporting the codec it decoded with is an edit inside the
serialization gate and is a halt, not an in-flight decision.** It is not done here. If a later
block wants an exact decode, that is the route, and it takes its own record.

## Decision 5 — the surface is `GET /generate/{job_id}/diff`, with the read-endpoint envelope

Decision 3 makes the request identify a **job**, so the diff hangs off the job that produced
the answer, on the existing generate router, beside `/generate/{job_id}/result` whose shape it
copies exactly.

**Declared responses are `{200, 401, 404, 500}` — no new status code, and no third `400`.**
`422` is unavailable (not a body-taking POST) and `400` is pinned to exactly two other routes
(`test_envelope_freeze.py:568-576`). Both pins have fired deliberately before — the status-code
set at `P1-F`, the `400` set at `P2-B` — and both times the answer was a record. **They are
tripwires, not obstacles, and `test_envelope_freeze.py` is not edited by this block.**

`0032` decision 1's escape is what makes that comfortable: `ErrorEnvelope.code` is an
unconstrained string with no enum (`0030` decision 6), so **every refusal is a `404`
distinguished by its error code**:

| Situation | Code |
|---|---|
| No such generation job | `ERR_GENERATE_JOB_NOT_FOUND` (reused) |
| The job has produced no answer yet | `ERR_GENERATE_RESULT_NOT_READY` (reused) |
| The stored answer is gone | `ERR_GENERATE_RESULT_MISSING` (reused) |
| The original request named no project | `ERR_DIFF_NO_PROJECT` |
| The answer's edits do not resolve, or the container refuses | `ERR_DIFF_NOT_PRODUCIBLE` |
| A stored path resolves outside the projects root | `ERR_DIFF_PATH_REJECTED` |

The first three are **reused deliberately**, unlike `routes/context.py:27-33`'s choice to coin
a distinct value. That precedent applies where a *different* concept would otherwise borrow a
misdescribing name; here the situations are literally the same job lookup on the same job type
raised from the same module, and a client switching on the code should see the same value it
already sees from `/generate/{job_id}/result`.

`ERR_DIFF_PATH_REJECTED` is a `404` where `routes/context.py` uses a `400` for the same
underlying refusal, and that is the `400` pin working as designed rather than being worked
around. **The message never reveals whether an out-of-root path exists** — `0030` decision 1's
message discipline transfers verbatim.

## Decision 6 — the response is a new generated schema with `additionalProperties: false`

The row's exit criterion is *"Diff payload returned and schema-valid"*
(`V1_SLICE_MASTER_PLAN.md:1049`), so a schema is **owed, not optional**. It is **generated from
a Pydantic model, never hand-written** (`0031` decision 4, pinned at
`test_envelope_freeze.py:504-532`), and a **live payload from the route** is validated against
the file on disk the way `test_generate_route.py:293` validates `GeneratedCode`.

`contracts/openapi.json` is **hand-maintained and nothing regenerates it from the app**
(`test_ui_skeleton.py:283-288`), so the document edit is by hand *and* takes its own pinning
test; `test_generate_route.py:676-693` is the pattern.

## Decision 7 — refusals speak the vocabulary the answer used

`0033` decision 4's collect-and-report-all discipline transfers unchanged. A refusal names the
**member path and block kind**, because that is the only vocabulary the user has seen —
`apply.py`'s `EditResolutionError` already produces exactly that, and this block passes its
message through rather than composing a second one.

## Decision 8 — `0026` decision 9's "five journey endpoints" is now stale prose

`test_all_five_journey_endpoints_declare_their_frozen_envelope`
(`test_envelope_freeze.py:586-600`) keys on `["post"]` and iterates its own expected dict, so a
sixth journey surface — a `GET`, at that — neither joins that dict nor breaks the test. The
number in `0026` decision 9's prose is corrected **here, in the record**, and the test is left
alone. Editing a passing test so a number looks right is the failure shape this repository
keeps catching.

## Decision 9 — what this block does not touch, restated as a decision

Carried from the records rather than decided afresh, and binding on the executing session:

1. A new HTTP path takes a record, and **the record is committed before the code** (`0026`; the
   `b2746e2` / `2ce21fb` / `f9ccf32` precedent).
2. `resolve_readable_source` is **reused and never re-implemented**, and **no second containment
   check is written** (`0033` decision 6). This block opens no container itself; `apply.py`
   does.
3. **No new public method on `backend/app/graph/store.py`**, and no edit to
   `serializer_twincat.py`, `twincat_unwrap.py` or `line_map.py` (`0033` decision 7,
   `run-block` §5). If one appears necessary, halt.
4. **The engineer's project is never written by this block.** That is `P2-G`. A diff is a read.
5. **No change to** `CodeEdit`, `GeneratedCode`, `Job`, `JobModel` or `Job.schema.json`.
6. **The diff viewer is `P3-C`.** `frontend/**` is frozen (`0018`); no line of this block goes
   near it.

---

## Decided in flight (§6.4), with the pin named

Reversible, adding no public contract, and — the test that matters in this block — changing
neither what is shown, what is refused, nor what is written:

1. **`backend/app/diff.py`**, a flat top-level module beside `apply.py`, matching the house
   shape. Pinned by the import in `backend/tests/test_diff_route.py`.
2. **Type names** `ContainerDiff` and `GeneratedDiff`. Pinned by the tests and by the generated
   schema's filename.
3. **Three lines of context** in the unified diff (`difflib`'s `n=`). `n=0` is what
   `test_apply_bridge.py:337-372` used for its one-hunk assertion; a payload for human review
   wants surrounding lines, and under decision 1 those lines are the container's own markup,
   which is exactly what the engineer should see the code sitting inside. The one-hunk test
   keeps asserting **one hunk** at the chosen `n`.
4. **The payload carries derived counts** — lines added and lines removed per container —
   additive to a schema this block is authoring anyway.
5. **The diff's file labels** are the stored repository-relative path under `a/` and `b/`
   prefixes, the shape a version-control tool prints.

## Not decided here

- **The apply step.** `P2-G`, still `spec:-`, still the product's first write into a user's
  codebase and still every-question-safety-critical.
- **Retention or cleanup of the data directory** — the `apply/` workspace and `P2-D`'s
  `generated/`. No row owns either. Named in `0033`'s "Not decided here" and in `P2-G`'s row
  text, and **decision 2 above makes this marginally worse by adding a second caller to
  `apply/` without adding a policy for it.**
- **Recovering the codec a container was decoded with.** Decision 4 handles the consequence and
  deliberately does not fix the cause, because the fix is inside the serialization gate.
- **The diff *viewer*.** `P3-C`.
- **The `/jobs/{id}` versus `/jobs/{job_id}` OpenAPI drift.** Untouched again — third carry,
  and this is the first block since it was raised that edits that document.
- **§11.2 routes no `PLAN` row**, which is what brief-authoring is. Unfixed, carried since
  `P2-E`.
- **An evidence-transcript auditor.** Standing obligation, no mechanism.
- **The language and vendor rule library** is **answered** at `0034` and is deliberately not
  re-listed.
