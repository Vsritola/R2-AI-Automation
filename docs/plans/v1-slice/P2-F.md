# Block P2-F — the unified-diff endpoint

`PROGRESS.md:89`. Lane **L1**. `dep:P2-E` (`done`). Row text, verbatim:

> Unified-diff endpoint. No diff producer exists and no response schema carries one

Brief authored 2026-08-14 at `b222146`. The row was `spec:-`; this file is the brief.
**Execution is owed to a fresh session** per `run-block` §1.3 — operator-directed at the gate
that authorised this brief, the twelfth consecutive time that fork has been put and answered
the same way.

`P2-E` closed one commit-run ago and left the product in a very specific state: a validated
`GeneratedCode` now becomes a **verified `.TcPOU` on disk**, GUIDs and every byte outside the
edit intact, sitting in a workspace under the tool's own data directory. Nothing shows it to
anyone. This block is the "review it in a diff" step of the journey
(`V1_SLICE_MASTER_PLAN.md:68`), and it is the last thing standing between a produced container
and a human being able to judge it.

**Read §"The three questions" before writing any code.** Two of the three halt on their face:
this block adds a **new HTTP path**, which is a frozen-envelope change under `0026`, and it
reads through the apply/serialization gate that `run-block` §5 and `BLUEPRINT_V2_4.md:231` put
on the safety-critical list. §6.4's in-flight latitude does not reach either, and reversibility
is not an argument (`0020` Decision 6).

**The good news, re-derived rather than assumed:** `apply.py` already hands you **both sides of
the diff, in memory, on every call** — `PreparedContainer.original` is the source bytes and
`PreparedContainer.result.content` is the produced bytes (`apply.py:128-141`,
`serializer_twincat.py:169-181`). Nothing new is needed to *obtain* the two sides. The work in
this block is the *decisions* about what to diff, whether asking for a diff writes a file, and
how a diff request names its project — plus a modest amount of code and one new schema.

---

# Local-only mode governs this block

Decision `0019`. Nothing pushes. `scripts/close-block.ps1 -BlockId P2-F` runs its `LOCAL-ONLY`
path: preflight, evidence, tick, one commit. No ledger entry, no CI watch. Run `-WhatIf` first
and read the **mode line**; halt if it prints `PUSH` or `HALT` when you expected `LOCAL-ONLY`.

# Model routing

`V1_SLICE_MASTER_PLAN.md:1049` marks this row size **S**. §11.2 (`:894`, table row at `:898`)
routes **L1 ingest → Opus**. The lane label and the safety-critical surface agree, as they did
for `P2-E`; there is no tension to resolve. §11.2 still routes **no `PLAN` row**, which is what
brief-authoring is — unfixed, and still a standing candidate. Raise routing at the gate anyway;
the operator has chosen to stay on the authoring session's model at every recent gate, and that
is a cost decision, not a technical one.

# Lane L1 — single writer, and it means this block

`CLAUDE.md` defines lane L1 as `backend/app/graph/**` and `backend/app/routes/ingest.py`. This
block **reads** the graph store (through `apply.py`) and writes neither. But the row is
labelled L1, and the reason is the one that matters: **no skill or subagent fan-out may write
here.** `/do` may not fan out into L1. `/make-plan` fans out by design. `/pathfinder` is
audit-only. One serial session, one writer, start to finish. Reads may fan out; writes may not.

`frontend/**` is frozen (`0018`). No line of this block goes near it. The diff *viewer* is
`P3-C`; this block ships the payload it will render, and nothing that renders it.

# Target files

**Creates:**

- `docs/decisions/0035-*.md` — the record every question here requires. **Next free number is
  `0035`** (`docs/decisions/` runs `0001`–`0034`, 34 files at `b222146`; re-derive it). Commit
  it **before** the code it governs, as `0031` was at `b2746e2`, `0032` at `2ce21fb` and `0033`
  at `f9ccf32`.
- **One diff producer module.** `backend/app/diff.py` is this brief's proposal — a flat
  top-level module beside `apply.py`, matching the house shape (`executor.py`, `jobs.py`,
  `errors.py`, `auth.py`, `apply.py`). Placement is decidable in flight; see below.
- **One response schema** under `contracts/schemas/`. The row's exit criterion is "Diff payload
  returned and **schema-valid**" (`V1_SLICE_MASTER_PLAN.md:1049`), so a schema is **owed, not
  optional**. Generate it from the Pydantic model — schemas in this repository are generated
  from models and never hand-written (`0031` decision 4, pinned at
  `test_envelope_freeze.py:504-532`).
- `backend/tests/test_diff_route.py` (or similar) — the block's tests, following
  `test_generate_route.py`.

**Edits:**

- `contracts/openapi.json` — one new path and one new component schema. **The document is
  hand-maintained and nothing regenerates it from the app** (`test_ui_skeleton.py:283-288`), so
  the edit is by hand and is pinned by a test; `test_generate_route.py:676-693` is the exact
  `P2-D` precedent and is the pattern to copy.
- One route module. Whether that is `backend/app/routes/generate.py` (if Q3 puts the diff on
  the generation job) or a new `routes/diff.py` follows from Q3's answer.
- `PROGRESS.md` — the close tick, written by `close-block.ps1` and by nothing else.

**Must not touch:** `backend/app/parsers/serializer_twincat.py`, `twincat_unwrap.py`,
`line_map.py`, `backend/app/graph/**`, `backend/app/routes/ingest.py`, `backend/prompts/**`,
`frontend/**`, `docs/decisions/0001`–`0034`, any committed evidence file. **No change to**
`CodeEdit`, `GeneratedCode`, `Job`/`JobModel`, `Job.schema.json`, or any existing schema. **No
new public method on `backend/app/graph/store.py`** — `run-block` §5 requires this brief to
name any such identifier and it deliberately names none.

---

# Facts this brief already resolved — do not re-derive

Derived at `80a286c`/`b222146`. **`run-block` §1.4 still applies**: confirm facts 11, 12, 14 and
16 first-hand before writing `0035`, because the questions turn on them and this brief is only
as good as the commit it was written at. The `P2-E` session found a brief fact wrong at exactly
that check (`P2-E.md` fact 12), which is the fourth time a transcribed claim has outlived its
truth here.

1. **No diff producer exists anywhere in `backend/app`.** `grep -rn
   "difflib\|unified_diff\|def .*diff" backend/app/` exits **1** with **empty stdout**. The
   non-zero exit with no output *is* the finding; say so that way in evidence.
2. **`contracts/` carries no diff of any kind.** `grep -rn "diff" contracts/` exits **1**;
   a case-insensitive count over `openapi.json` is **0**. No path, no component, no schema file.
3. **`contracts/openapi.json` declares 16 paths** — `/health`, `/settings`, `/ingest`,
   `/graph/query`, `/graph/subgraph`, `/context/preview`, `/generate`,
   `/generate/{job_id}/result`, `/verify`, `/repair`, `/sitl/deploy`, `/sitl/run`, `/shutdown`,
   `/jobs/dummy`, `/jobs/{id}`, `/jobs/{id}/cancel` — and **none returns a diff or applies a
   change**. This is the same count `0033` decision 3 re-derived at `43e6945`.
4. **The OpenAPI document is hand-maintained.** `test_ui_skeleton.py:283-288` states it
   outright: *"`contracts/openapi.json` is a committed document and nothing regenerates it from
   the app"*. So a new path is a hand edit **plus** a test that pins it.
   `test_generate_route.py:676-693` is that test for `P2-D`'s two additions and is the template.
5. **`apply.py` already produces both sides of a container diff.** `PreparedContainer` carries
   `file`, `source: Path`, `original: bytes`, `result: RewrapResult` and `written_to: Path`
   (`apply.py:128-141`); `RewrapResult` carries `content: bytes`, `content_hash`,
   `original_hash` and `substitutions` (`serializer_twincat.py:169-181`). `ApplyResult.containers`
   is a tuple of them in stored-path order.
6. **`RewrapResult.substitutions` names exactly which byte ranges the serializer claimed
   authority over** — its own docstring says so, and says why: *"what makes the exit gate
   provable"* (`serializer_twincat.py:170-175`). `unchanged_segments` is public and is what
   `test_apply_bridge.py` uses to prove nothing outside them moved. A diff producer does not
   have to *infer* the changed region; it is handed it.
7. **The exit-criterion-4 diff already exists, as test code, and it is a specification.**
   `test_apply_bridge.py:337-372` runs `difflib.unified_diff` over
   `.decode("utf-8").splitlines(keepends=True)` with `n=0` and asserts **one hunk, one removed
   line, one added line**. Its docstring names `P2-F` as the producer's owner in as many words.
   Copy its shape; do not invent a different one.
8. **The container's decode codec is not recoverable, and this is the block's first real trap.**
   `unwrap` decodes with a ladder — `utf-8-sig`, then `cp1252`, then a lossy `utf-8`
   (`twincat_unwrap.py:113-152`) — and `UnwrapResult` carries `extracted_text`, `line_map`,
   `content_hash`, `tracker` and **no codec** (`:84-98`). `serializer_twincat.py:141-143` and
   `:360-364` say so on their face and refuse non-ASCII replacement text *for that reason*. A
   unified diff is a **text** operation over **bytes**, so `.decode("utf-8")` — which is what
   the test does, correctly, on an ASCII fixture — silently mangles a `cp1252` container.
   **Q1's answer determines whether this problem exists at all**; see the question.
9. **`resolve_readable_source` is the only sanctioned way to open a source container**
   (`context/sources.py`, `0030` decision 1, `0033` decision 6). It raises
   `ProjectPathRejectedError`, and `apply.py:437` already routes every source read through it.
   **No second containment check is written in this block either.**
10. **The declared status-code set is pinned exactly** to `{200, 202, 400, 401, 404, 422, 500}`
    (`test_envelope_freeze.py:480-501`). **`422` is pinned to body-taking POST operations**
    (`:568-573`). **The `400` set is pinned to exactly two routes** — `("/ingest","post")` and
    `("/context/preview","post")` (`:575-576`). Each of these has fired on purpose already:
    the status-code pin at `P1-F`, the `400` pin at `P2-B`. **They are tripwires, not
    obstacles.** A block that needs to change one goes back to a record; it never edits the
    test to fit.
11. **A read endpoint has neither `400` nor `422` available, and `0032` decision 1 settled
    that.** `/generate/{job_id}/result` is built on it: `set(responses) == {"200","401","404",
    "500"}` (`test_generate_route.py:692-693`), with **three distinguishable 404s separated by
    error *code*, not status** — `ERR_JOB_NOT_FOUND`, `ERR_RESULT_NOT_READY`,
    `ERR_RESULT_MISSING` (`routes/generate.py:351-390`). `ErrorEnvelope.code` is an
    unconstrained string with no enum, so a distinct value breaks no frozen contract (`0030`
    decision 6).
12. **`JobModel` does not carry the submitted request.** Nine fields — `id`, `type`, `state`,
    `progress`, `phase_text`, `created_at`, `updated_at`, `result_ref`, `error`
    (`jobs.py:45-56`) — and `get_job` selects `*` but constructs from those nine named columns
    (`:216-233`). `payload_json` is written at `jobs.py:206` and read by **exactly one place**,
    `executor.py:636`'s crash-recovery reclaim. `Job.schema.json` is `additionalProperties:
    false`, so adding a payload field to the wire model is a **contract change**.
13. **The stored answer is `GeneratedCode.model_dump_json()` and nothing else**, at
    `resolve_data_dir()/"generated"/f"{job_id}.json"` (`routes/generate.py:252-262`). It carries
    no project and no file — `0033`'s Context re-derived exactly that.
14. **`GenerateRequest.project` is optional** — `str | None = None`
    (`routes/generate.py:132`) — while `apply_generated_code(project=...)` requires a `str`
    (`apply.py:384-391`), and `GraphQuery.projects = ()` means *no filter on this field*, i.e.
    every project (`store.py:119-135`). **So a generation submitted without a project has no
    scope its edits can be resolved against.** That is Q3.
15. **`apply_generated_code` writes and proves.** It writes each rewrapped container to
    `resolve_data_dir()/"apply"`, runs the round-trip proof, and **deletes every file it
    wrote** if the proof fails (`apply.py:445-461`; `0033` decisions 2 and 5). Filenames are
    derived and deterministic (`workspace_name`, `apply.py:156-175`), so re-running the same
    request overwrites its own previous output rather than accumulating.
16. **`prepare_container` is public and writes nothing.** It returns `(original_bytes,
    RewrapResult)` (`apply.py:277-340`). So an in-memory, non-writing diff **is** buildable —
    at the cost of the round-trip proof, which can only run against a file because `unwrap()`
    takes a `Path` and has no bytes entry point (`twincat_unwrap.py:212-220`). That is Q2.
17. **The row's "(§5.2)" is the master plan's own §5.2, not the blueprint's.**
    `BLUEPRINT_V2_4.md` has **no §5.2** — its §5 is "Data Model & API Contracts" with no
    numbered subsections, and a `5.2` search over it returns nothing.
    `V1_SLICE_MASTER_PLAN.md:358` §5.2 is "Two journey steps nobody has budgeted", and `:363-364`
    is this row's real source text: *"**The unified-diff producer.** No diff endpoint exists and
    no response schema carries one. 'Show it in a diff viewer' has no backend."* **Do not go
    hunting for a blueprint §5.2.**
18. **The blueprint asks for two different diffs, in two places.** `:53` — *"a side-by-side diff
    viewer for **generated code** with explicit Apply/Discard controls (§10)"*. `:158` — the
    surgically written container *"produces a minimal VCS diff"*. The first is about the code;
    the second is about the file. That is Q1, and it is not a contradiction so much as an
    unstated choice.
19. **The acceptance criterion measures the container.** `V1_SLICE_MASTER_PLAN.md:1073` (`P4-A`):
    *"Journey runs twice, `.TcPOU` diff is one hunk with GUIDs intact."* `:1060` (`P3-C`) has a
    `<pre>` diff view. `:1049` (this row): *"Diff payload returned and schema-valid."*
20. **`routes/context.py` is the structural precedent for a synchronous route that reads
    files**: `run_in_threadpool` because the store's reads are blocking SQLite and source files
    are opened (`:78-109`), `Depends(get_graph_store)`, and an error-code constant chosen
    **deliberately distinct** rather than reused from a neighbouring route, with the reasoning
    written down (`:27-33`).
21. **Route registration is `main.py:91-104`**, every journey router behind
    `protected_dependency`. A new route added to an existing router needs no registration
    change; a new router module does.
22. **`test_all_five_journey_endpoints_declare_their_frozen_envelope`
    (`test_envelope_freeze.py:586-600`) keys on `["post"]` and iterates its own expected dict.**
    A sixth journey surface — especially a GET-shaped one — neither joins that dict nor breaks
    the test. It does make `0026` decision 9's *"five"* stale prose. Say so in `0035`; do not
    edit the test to make a number look right.
23. **`0033`'s "Not decided here" names this block by name** for the unified-diff producer
    (`0033:248`): *"`P2-F`. This block computes no diff outside its own tests."* That is the
    handoff, and it is the whole of it.
24. **Repo state at authoring** — see the section near the end. Re-derive all of it.

---

# The three questions

Put all three in **one** interruption, in the plain-language form below, per
`V1_SLICE_MASTER_PLAN.md` §11.4 and the precedent `0027`–`0034` set: no file paths, no symbol
names, no record clauses in the option text; pros and cons in real-world terms; a named
recommendation; and deferring made safe. **Record every answer verbatim in the evidence file
before acting on it.**

## Q1 — what exactly is the engineer looking at? (the block's core; determined nowhere)

The tool can now produce a corrected version of an engineer's file. Before anyone approves
putting it back, they have to be shown what changed. There are two honest things to show and
the project's own documents ask for both in different places, without ever saying which.

- **Option A — the whole file, before and after (recommended).** The engineer sees a standard
  before/after listing of the actual project file, the same shape a version-control tool shows.
  Its great virtue is what it *doesn't* show: if only the changed code appears and nothing else
  moves, that is direct visual proof that the tool left every identifier, every setting and
  every untouched line alone — which is the single strongest claim this product makes.
  It is also exactly what the project's final acceptance test measures. Cost: the file is
  wrapped in vendor markup, so the engineer is reading their code inside a little XML scaffolding,
  and the tool must decode that file to show it — which is the trap in fact 8.
- **Option B — only the changed code.** Show just the Structured Text that changed, before and
  after, with none of the surrounding markup. Cleanest to read. But it cannot show that
  nothing *else* changed, which is the assurance the engineer most needs before letting a tool
  write to their project — and it does not satisfy the project's own acceptance test.
- **Option C — both, in one response.** The engineer gets the readable code view and the
  whole-file view. Everything above, and roughly one extra function's worth of work. The cost
  is a bigger payload and a second thing for the eventual screen to lay out.

**Recommendation: A.** It answers the question the engineer is actually asking — *what is this
about to do to my file?* — and the code change is legible inside it because the code is stored
as ordinary text lines within the file. B alone would fail the project's own final check.

**What each answer costs the executing session.** A and C drag in fact 8: the file must be
turned from bytes into text to be compared, and the tool does not record which character
encoding it originally read that file with. `0035` must say how that is handled — the honest
options are to refuse a file that does not decode cleanly, or to record explicitly that the
displayed text is a best-effort decode for viewing only and is never written back anywhere.
**Asking the unwrap parser to start reporting its codec is an edit inside the serialization
gate and is a halt, not an in-flight decision.** B avoids the problem entirely, because the
changed code is already text on both sides.

## Q2 — does asking to *see* a change cause the tool to write a file? (real-world consequences)

The only routine that produces the corrected version today also saves it into the tool's own
working folder and then re-reads it to prove it is still a valid file. So "show me the
difference" would, as things stand, quietly create a file — in the tool's own storage area,
never in the engineer's project.

- **Option A — yes, and that is the point (recommended).** Producing the corrected file, saving
  it in the tool's own working folder, and proving it re-opens cleanly all happen first; the
  difference is then shown *from that proven file*. The engineer is looking at something that
  has already passed the safety check, not at a proposal that might not survive it. The file
  goes in the tool's own storage under a fixed name that overwrites itself, so nothing piles
  up, and the engineer's project is never touched. Cost: a read request has a side effect, and
  that has to be said plainly in the documentation rather than discovered.
- **Option B — no, compute it in memory and write nothing.** Nothing is created; a request to
  view is purely a view. Cost: the safety check can only be run against a real saved file, so
  under this option the engineer would be shown a difference for a result that has **not** been
  proven to re-open cleanly — and could approve it before anyone knows. That inverts the order
  the project's safety rules set out: produce into a scratch area, check it, *then* review it,
  then confirm.

**Recommendation: A.** Showing an unverified difference is the worse failure, and the write is
into the tool's own folder with a name that reuses itself. If you would rather no file were
ever created without an explicit instruction, choose B and the record will state that the
safety check moves to the moment of approval instead.

## Q3 — how does a request for a difference know which project it belongs to? (a real gap, determined nowhere)

To work out which file a generated change belongs to, the tool needs the name of the project it
was generated against. That name is not reliably available anywhere after the fact: the
original request treats it as optional, and the record of a finished job deliberately does not
carry the request that produced it.

- **Option A — read it back from the job's own stored request (recommended).** The tool already
  keeps a copy of every submitted request in its job database; this would read that copy
  internally. Nothing new appears in any published interface. The engineer supplies nothing and
  cannot get it wrong. Cost: the copy is currently read by exactly one piece of recovery
  machinery, so this puts a second reader on it — and when the original request named no
  project at all, the tool must refuse and say why, rather than guessing.
- **Option B — the request for a difference names the project itself.** Simple and explicit,
  nothing internal to change. Cost: whoever asks could name a *different* project than the one
  the code was generated against, and the tool has no way to tell — the answer would look
  entirely normal and be about the wrong files. That is the same class of hazard the project
  already rejected once, when it declined to let anything outside choose the target file.
- **Option C — save the project name alongside the generated answer when a job finishes.** The
  cleanest long-term shape. Cost: it changes the format of something already written and read
  by an existing published endpoint, so it is a change to a finished, working part of the
  product for the benefit of a part that does not exist yet.

**Recommendation: A**, with an explicit refusal — naming the missing information in plain words
— when the original request named no project. It keeps the answer tied to the job that produced
it, and it adds nothing to any published interface.

---

# Determined by the records — carry into `0035`, do not re-litigate and do not put to the operator

Settled by reading the records rather than asked, which is the outcome the halt rule is meant
to produce. Each is nonetheless **gate behaviour or frozen-surface behaviour**, so each belongs
in `0035` as a recorded decision, not in the §6.4 in-flight list.

1. **A new HTTP path takes a record, and the record is committed before the code.** `0026`, and
   the `b2746e2` / `2ce21fb` / `f9ccf32` precedent. This is what makes the record a decision
   rather than a description of what was built.
2. **The response is a new schema under `contracts/schemas/`, generated from a Pydantic model,
   with `additionalProperties: false`.** Fact 19's "schema-valid"; `0031` decision 4's
   generated-not-hand-written rule; `test_envelope_freeze.py:504-532`'s parity pin. Pin the
   **live payload** against the schema on disk the way `test_generate_route.py:293` pins
   `GeneratedCode`.
3. **No new status code, and no third `400`.** Fact 10. If the block finds itself wanting
   either, that is the tripwire firing and it halts back to `0035` — it does **not** edit
   `test_envelope_freeze.py`. Fact 11 is the escape that already exists: distinguishable `404`s
   separated by error code.
4. **Refusals reuse the vocabulary the answer used** — member path and block kind — because
   that is the only vocabulary the user has seen (`0033` decision 4's collect-and-report-all
   discipline transfers unchanged; `apply.py`'s `EditResolutionError` already produces it).
5. **The diff never reveals whether an out-of-root path exists.** `0030` decision 1's message
   discipline transfers verbatim to any refusal this block produces.
6. **`resolve_readable_source` is reused and never re-implemented**, and no second containment
   check is written (`0033` decision 6). This block opens no container itself; `apply.py` does.
7. **No new public method on `backend/app/graph/store.py`, and no edit to
   `serializer_twincat.py`, `twincat_unwrap.py` or `line_map.py`** (`0033` decision 7,
   `run-block` §5). If one appears necessary, halt.
8. **The engineer's project is never written by this block.** That is `P2-G`, created by `0033`
   decision 3 and still `spec:-`. A diff is a read.
9. **`0026` decision 9's "five journey endpoints" becomes stale prose** and is corrected in
   `0035` rather than by editing the test that iterates its own dict (fact 22).

# Decidable in flight (§6.4), with the pin named

Reversible, adds no public contract, and — the narrow test that matters in this block — **does
not change what is shown, what is refused, or what is written.** Decide it, name the test that
pins it, record it in evidence.

1. **Module name and placement** of the diff producer. `backend/app/diff.py` is this brief's
   proposal. Pinned by the import in the test file.
2. **The Python type names** of the producer's result. Pinned by the tests.
3. **The number of context lines** in the unified diff (`difflib`'s `n=`). Fact 7 uses `n=0`
   for the one-hunk assertion; a payload for human review will want context. Pinned by the
   one-hunk test, which must keep asserting **one hunk** whatever `n` is chosen for display.
4. **Whether the payload carries derived counts** (lines added, lines removed, containers
   touched) alongside the diff text. Additive to a schema this block is authoring anyway.
5. **The error-code *constant value*** for any refusal this route raises. `ErrorEnvelope.code`
   is an unconstrained string with no enum (`0030` decision 6). Choose a distinct value rather
   than reusing a neighbour's, and write down why, exactly as `routes/context.py:27-33` does.
6. **Whether the route lives in `routes/generate.py` or a new `routes/diff.py`** — follows
   mechanically from Q3 and needs no separate decision; if a new module, remember fact 21.

**Not decidable in flight, for the avoidance of doubt:** anything in Q1, Q2 or Q3; anything in
the "Determined by the records" list; any new status code or a third `400` route; any edit to
`serializer_twincat.py`, `twincat_unwrap.py`, `line_map.py` or `backend/app/graph/**`; any
change to `CodeEdit`, `GeneratedCode`, `Job`, `JobModel` or `Job.schema.json`; any write into
the engineer's project; any change to what `apply.py` refuses or accepts.

---

# The method

1. **Confirm the preconditions first-hand** (`run-block` §1.4). Facts **11, 12, 14 and 16** are
   the ones the questions turn on — re-derive those four, plus fact 1's empty-stdout exit-1,
   before writing `0035`.
2. **Put the three questions** in one interruption, in their ready-to-ask form above. Record the
   answers verbatim.
3. **Write `docs/decisions/0035-*.md` and commit it before any code it governs.** It must carry
   the three answers, the nine determined-by-the-records items, and a "Not decided here" list.
4. **Then build, narrowest first.** `tdd` fits this block better than it fitted `P2-E`, and this
   brief recommends it — subject to `run-block` §4 and the L1 single-writer rule. A diff
   producer is a pure transformation with a tested producer on one side and a committed fixture
   on the other.
   1. **The producer alone**, against bytes in memory: two identical inputs produce an empty
      diff; the real fixture's before/after produces **one hunk, one removed line, one added
      line** (fact 7's assertions, moved from the test's local `difflib` to the producer's
      output); GUIDs appear in neither the added nor the removed lines.
   2. **Whatever Q1 chose** for the second view, if it chose one.
   3. **Whatever Q1's answer requires for decoding** (fact 8), including its refusal path.
   4. **The response model and its generated schema**, validated against a live payload.
   5. **The route**: the happy path, then every refusal — unknown job, no answer produced yet,
      the stored answer gone, edits that do not resolve, and whatever Q3 chose for "the request
      named no project".
   6. **The OpenAPI document edit**, pinned by its own test (fact 4).
5. **Do not build the apply step.** If you find yourself writing an atomic replace, a path guard
   for the engineer's project, or a confirmation flow, that is `P2-G` and the scope rule is
   firing.
6. **Do not build the viewer.** `frontend/**` is frozen and the diff *view* is `P3-C`.

# Execution steps

1. Open the session on `run-block`; restate the goal; take the operator's yes.
2. Re-derive facts 11, 12, 14, 16 and the repo state below.
3. Ask the three questions. Record answers verbatim.
4. Author and commit `0035`.
5. Implement, narrowest first, per The method.
6. Scoped test run to a file, tail into context. **Never let a 655-test run's stdout into the
   transcript.**
7. `powershell.exe -ExecutionPolicy Bypass -File .\scripts\preflight.ps1` — nine gates, exit 0.
   `ruff` and `mypy` cover `backend/` **including tests**: run `mypy backend/`, never
   `mypy backend/app`. `ruff format --check` is **not** one of the nine, so a new file can
   arrive unformatted and still pass — run `ruff format` on the new files anyway; it is free.
   Two targeted fix attempts maximum, then halt. Never weaken a gate.
8. Run the gate-weakening sweep over **untracked files by name as well as the diff** —
   `git diff HEAD` does not show untracked files, and this block's brand-new test file is
   exactly where a `# type: ignore` or an `xfail` would live. `git add -A` then
   `git diff --cached` is the reliable form.
9. Assemble the evidence file in Python; parts read as `utf-8-sig`, output UTF-8 LF no BOM,
   assert 0 non-ASCII and 0 CR, read the bytes back and compare. **Never author a
   `## CLOSE STANZA` header** — `close-block.ps1` writes its own (`DEF-25`).
10. Commit the evidence file **before** `close-block.ps1`, which halts on a dirty tree. Take the
    extra commit; never amend.
11. `close-block.ps1 -BlockId P2-F -WhatIf` first, read the mode line, then run it detached with
    output redirected to a file. Watch `git rev-parse HEAD` to detect completion — its stdout
    replays the whole `git log`, so grepping it for HALT/FAIL hits old commit subjects. If the
    background task hangs after it finishes, `dotnet build-server shutdown` from a **separate
    foreground call** releases it.
12. Closure report per `run-block` §3: working tree, unpushed commits, what did not close,
    deviations.

# Failure protocol

- **Two targeted fix attempts** on a preflight gate, then halt and record the conflict.
- **Halt, do not improvise**, if any of these appears: a need to add a public method to
  `backend/app/graph/store.py`; a need to edit `serializer_twincat.py`, `twincat_unwrap.py` or
  `line_map.py` — **including asking `unwrap` to report the codec it decoded with**; a need to
  add a field to `Job.schema.json` or `JobModel`; a need for a status code outside the pinned
  set or a third `400` route; a need to change `CodeEdit` or `GeneratedCode`; or any discovery
  that contradicts facts 5, 8, 12 or 14, since the three questions rest on them.
- **`P2-G`'s work is not this block's.** No atomic write, no project-directory path guard, no
  confirmation flow — even if everything needed is already in hand.
- **`P3-C`'s work is not this block's.** No page, no rendering, no `frontend/**`.
- **Editing `test_envelope_freeze.py` to make a new endpoint fit is a hard failure**, not a fix.
  Both pins it carries have fired deliberately before and both times the answer was a record.
- A captured failure is acceptable evidence; a fabricated pass is not. If something cannot run,
  write `BLOCKED: <reason>`.
- The Stop hook will block **once**, correctly, between committing the evidence file and
  `close-block.ps1` ticking the row — the board is in reverse-drift in that window. It is the
  system working, not a defect.

# Repo state at authoring time (2026-08-14, `b222146`)

Tree clean, `ahead 107`, `origin/main` `6481bf6`. `board.ps1 -Check` **PASS at 46 rows**.
`pytest --collect-only -q` = **655**. Evidence directory **54** tracked files. Decisions
`0001`–`0034`; **next free `0035`**. Known-partial allowlist **empty**. `### OPEN — W5-D2 push
1` is the only OPEN ledger entry and belongs to a different block, which the block-scoped rule
passes legitimately. **Re-derive all of it**; these are stale the moment the next commit lands.

# Exit criteria

1. A diff endpoint exists **in the application and in `contracts/openapi.json`**, with a
   response schema under `contracts/schemas/`, and a test pins the document additions the way
   `test_generate_route.py:676-693` pins `P2-D`'s.
2. A **live call through the route** returns a payload that validates against the schema on
   disk. (`V1_SLICE_MASTER_PLAN.md:1049`: "Diff payload returned and schema-valid.")
3. The one-hunk assertion is produced by **the producer**, not by `difflib` inside a test: over
   the committed fixture, the block's own output is **one hunk, one removed line containing the
   old body, one added line containing the new** — and **no GUID appears in either**.
4. Every refusal path has a test: unknown job; the job has produced no answer yet; the stored
   answer is gone; the answer's edits do not resolve to exactly one container each; and
   whatever Q3 chose for "the request named no project".
5. **`test_envelope_freeze.py` passes unedited.** No new status code; no third `400`.
6. `0035` is committed **before** the code it governs and carries the three verbatim answers.
7. Preflight nine gates exit 0. Suppression sweep over the diff **and untracked files by name**:
   0 matches.

# What this block explicitly does not close

- **The apply step.** `P2-G`, `spec:-`, still the product's first write into a user's codebase
  and still every-question-safety-critical.
- **Retention or cleanup of the data directory** — the `apply/` workspace `P2-E` writes and
  `P2-D`'s `generated/`. No row owns either; named in `0033`'s "Not decided here" and in
  `P2-G`'s row text, and this block adds callers to `apply/` without adding a policy for it.
- **The diff *viewer*.** `P3-C`.
- **The `/jobs/{id}` versus `/jobs/{job_id}` OpenAPI drift.** Untouched again — third carry.
- **§11.2 routes no `PLAN` row**, which is what brief-authoring is. Unfixed, carried since
  `P2-E`.
- **An evidence-transcript auditor.** Standing obligation, no mechanism.
- **The language and vendor rule library** — **answered** at `0034` and no longer carried.
  Later records should not re-list it.
