# Block P2-G — the apply step: the product's first write into a user's codebase

`PROGRESS.md:90`. Lane **L1**. `dep:P2-E` (`done`). Row text, opening clause verbatim:

> **The apply step itself** — the user-gated write of a verified container into the engineer's
> project.

Brief authored 2026-08-15 against `4e7ed90`. The row was `spec:-`; this file is the brief.
**Execution is owed to a fresh session** per `run-block` §1.3 — operator-directed at the gate
that authorised this brief, the fourteenth consecutive time that fork has been put and answered
the same way.

`P2-E` produces a verified container in a workspace under the tool's own data directory and
deliberately stops. `P2-F` shows that container to a human as a unified diff and writes nothing
into the engineer's project. **This block is the last step of the journey** — the one that puts
the change into the engineer's real project files — and it is the only block in the v1.0 slice
that modifies something the user owns.

**Read §"The four questions" before writing any code.** They were put to the operator **at
authoring time** and are answered; the verbatim answers are recorded there. See §"A deviation
from the `P2-E`/`P2-F` pattern, stated" for why that differs from the last two blocks and what
the executing session must therefore *not* do.

**The whole block halts by construction.** It adds a **new HTTP path** (a frozen-envelope change
under `0026`), it sits inside the **apply/serialization gate** and it builds a **path guard** —
three separate entries on `run-block` §5's safety-critical list. §6.4's in-flight latitude
reaches none of them and reversibility is not an argument (`0020` Decision 6). Everything
substantive lands in decision `0038` **before** the code it governs.

**The good news, re-derived rather than assumed:** almost everything this block needs already
exists and is already safe. `apply_generated_code` hands you, per container, the **guarded
absolute destination path**, the **original bytes** and the **new bytes**, having already proven
the round trip. The genuinely new machinery is small: an atomic replace, a backup copy, a
rollback, and a confirmation check. The block is mostly *decisions*, and the code is modest.

---

# Local-only mode governs this block

Decision `0019`. Nothing pushes. `scripts/close-block.ps1 -BlockId P2-G` runs its `LOCAL-ONLY`
path: preflight, evidence, tick, one commit. No ledger entry, no CI watch. Run `-WhatIf` first
and read the **mode line**; halt if it prints `PUSH` or `HALT` when you expected `LOCAL-ONLY`.

# Model routing

§11.2 (`V1_SLICE_MASTER_PLAN.md:894`, table row at `:898`) routes **L1 → Opus**. The lane label
and the safety-critical surface agree; there is no tension to resolve. §11.2 now also routes
`PLAN` rows (`0036` decision 3), which is what authored this file. Raise routing at the gate
anyway — the operator has kept the session's model at every recent gate, and that is a cost
decision, not a technical one.

# Lane L1 — single writer, and it means this block

`CLAUDE.md` defines lane L1 as `backend/app/graph/**` and `backend/app/routes/ingest.py`. This
block **reads** the graph store (through `apply.py`) and writes neither. The row is labelled L1
for the reason that matters: **no skill or subagent fan-out may write here.** `/do` may not fan
out into L1. `/make-plan` fans out by design. `/pathfinder` is audit-only. One serial session,
one writer, start to finish. Reads may fan out; writes may not.

`frontend/**` is frozen (`0018`). No line of this block goes near it. The Apply *button* is
`P3-C`, whose `dep:` gained this row at `0033` decision 3; this block ships the endpoint that
button will call, and nothing that renders it.

# Target files

**Creates:**

- `docs/decisions/0038-*.md` — the record every question here requires. **Next free number is
  `0038`** (`docs/decisions/` holds 37 files, `0001`–`0037`, at `4e7ed90`; re-derive it).
  Commit it **before** the code it governs, as `0033` was at `f9ccf32`, `0035` at `fc44a4b` and
  `0037` at `16f6716`.
- **One request model and its generated schema** under `contracts/schemas/`. Generated from the
  Pydantic model, never hand-written (`0031` decision 4, pinned at
  `test_envelope_freeze.py:504-532`).
- **One response schema** for what the apply returns.
- `backend/tests/test_apply_route.py` (or similar) — the block's tests, following
  `test_diff_route.py` and `test_generate_route.py`.

**Edits:**

- `backend/app/apply.py` — the new write-into-the-project function lives here, beside the
  workspace write it mirrors. This module is **not** lane L1 and **not** inside the serializer;
  it is the apply *layer*, which `serializer_twincat.py:44-48` has always named as the owner of
  "the atomic temp-file-plus-replace, the path-traversal guard and the user confirmation".
- `backend/app/routes/generate.py` — the new route, beside `/generate/{job_id}/diff` whose shape
  it copies.
- `contracts/openapi.json` — one new path and two new component schemas. **The document is
  hand-maintained and nothing regenerates it from the app** (`test_ui_skeleton.py:283-288`), so
  the edit is by hand and is pinned by a test; `test_generate_route.py:676-693` is the pattern.
- `backend/tests/test_envelope_freeze.py` — **one additive edit only**: the request-schema pair
  list at `:519-524` gains a fifth pair. Adding a pair *strengthens* that gate. **No other edit
  to this file is permitted**; see fact 9.
- `PROGRESS.md` — the close tick, written by `close-block.ps1` and by nothing else, plus one new
  candidate bullet (Q4's deferral).

**Must not touch:** `backend/app/parsers/serializer_twincat.py`, `twincat_unwrap.py`,
`line_map.py`, `backend/app/context/sources.py`, `backend/app/graph/**`,
`backend/app/routes/ingest.py`, `backend/prompts/**`, `frontend/**`,
`docs/decisions/0001`–`0037`, any committed evidence file. **No change to** `CodeEdit`,
`GeneratedCode`, `GeneratedDiff`, `ContainerDiff`, `Job`/`JobModel`, `Job.schema.json`, or any
existing schema. **No new public method on `backend/app/graph/store.py`** — `run-block` §5
requires this brief to name any such identifier and it deliberately names none.

---

# Facts this brief already resolved — do not re-derive

Derived at `4e7ed90`. **`run-block` §1.4 still applies**: confirm facts 1, 8 and 10 first-hand
before writing code, because they are counts and they move.

**1. Nothing in the product performs an atomic write, and nothing keeps a backup.**
`os.replace|mkstemp|NamedTemporaryFile|\.rename\(` over `backend/app/**/*.py` returns **0
matches**; `backup|\.bak\b|shutil\.copy` returns **0 matches**. There are exactly three write
sites in the entire backend and all three are plain, unguarded writes under the tool's own data
directory: `apply.py:450` (`write_bytes`), `llm/credentials.py:204` (`write_bytes`),
`routes/generate.py:283` (`write_text`). **This block introduces the product's first atomic
write and its first backup.** There is no in-repo pattern to copy; the record must therefore
carry the shape.

**2. The destination path is already computed, already guarded, and already in hand.**
`apply_generated_code` returns `ApplyResult.containers`, and each `PreparedContainer` carries
`source: Path` (`apply.py:128-141`) — the absolute path returned by
`resolve_readable_source(file, root)` at `apply.py:437`. That function is the **SAFETY-CRITICAL**
read boundary (`0030` decision 1, `context/sources.py:91-144`): it refuses an empty path, any
backslash, a leading `/` and a drive letter, then `resolve()`s **both sides** before
`is_relative_to(projects_root)` — which is what collapses `..` *and* follows symlinks and
directory junctions to their real target.

> **The path guard the row asks for already exists, and it is already applied to exactly the
> path this block writes to.** `0033` decision 6 and `0035` decision 9.2 both say: reuse it,
> never re-implement it, and **write no second containment check**. Writing one here is a halt,
> not a belt-and-braces improvement — a second check that disagrees with the first is how a
> guard silently stops meaning what it says.

The security review carried into this brief (`m2-p2r-a-disposition.txt` §C item 2) confirms the
same boundary from the attacker's side: ingest's `rglob` *does* follow directory junctions, and
it is this resolve-then-contain check at open time that refuses the escaped path.

**3. Both sides of the write are already in memory.** `PreparedContainer.result.content` is the
new bytes and `PreparedContainer.original` is the bytes currently on disk (`apply.py:128-141`).
Nothing needs re-reading to write, to back up, or to roll back.

**4. The stale-file refusal already exists and already fires before any write — but only if this
block re-runs the pipeline.** `rewrap` raises `StaleLineMapError` when the container's current
bytes do not hash to what the persisted line map describes (`serializer_twincat.py:263-269`,
via `line_map.matches_container`). So a project file edited since ingest is **refused, not
silently overwritten**.

> That protection is conditional on **calling `apply_generated_code` again at apply time**
> rather than writing bytes produced earlier by the diff request. This is a correctness
> constraint, not a performance choice: reusing the workspace file produced minutes ago would
> reintroduce exactly the race the persisted-map check exists to close (`0033` decision 8).

**5. The syntax gate the blueprint requires is already run, and half of it is deliberately not
available.** `BLUEPRINT_V2_4.md:157` requires the apply to pass "a syntax gate first (parser
round-trip; TwinCAT syntax check where available)". The parser round-trip is
`prove_round_trip` (`apply.py:343-381`) — it re-unwraps the produced container, requires
`DegradationStage.STRUCTURED`, and requires every substituted block to still resolve at its key.
It runs inside `apply_generated_code`, so it has already passed before this block's write
begins. The second clause, a **TwinCAT syntax check**, has no implementation anywhere in the
repository and no compiler ships with the product; "where available" is the blueprint's own
escape and it is not available. Record that as a deliberate deferral in `0038` — do not build a
syntax checker in this block.

**6. The Production Safety Interlock is NOT owed here — this was checked precisely because it
reads as though it is.** `BLUEPRINT_V2_4.md:156` says the interlock "is enforced in the backend
service layer — **the write path** checks the allowlist regardless of which component requests
the write", which is alarming prose to meet while building the product's first write path.
`:147` scopes it: it governs **SITL deploy targets** — "writes only to endpoints explicitly
registered as *simulation* targets on an allowlist; default-deny; no controller
auto-discovery" — i.e. ADS/OPC-UA controller endpoints, not files. `:251` schedules it in
**Milestone 4**. `interlock|allowlist|allow_list` over `backend/app/**/*.py` returns **0
matches**, consistent with that schedule. **Do not build one.** State this reading in `0038` so
the next reader does not raise it again as an alarm.

**7. The surface precedent is one block old and exact.** `GET /generate/{job_id}/diff`
(`routes/generate.py:415-480`, `0035` decision 5) already does four of the five things this
block's route must do: it re-runs `apply_generated_code`; it recovers `project` by reading the
submitted request back out of the job row's `payload_json` via
`job_store.get_request_payload_async` (`0035` decision 3 — `GenerateRequest.project` is
optional, the stored answer carries no project, and `GraphQuery.projects=()` means *every*
project, so defaulting is an unscoped search, not a fallback); it maps `ProjectPathRejectedError`
and `ApplyError|SerializerError` to distinct `404` codes; and it passes refusal messages through
**unrewritten**, because they already name the member path and block kind — the only vocabulary
the caller has seen (`0035` decision 7, `0033` decision 4). **This block's route is that route
with a write on the end.** Copy it; do not invent a second way to find a project.

**8. `contracts/openapi.json` now declares 17 paths, not the 16 the row text says.** Re-derived
at `4e7ed90`: `P2-F` added `/generate/{job_id}/diff`. The row's "16 paths" was true when `0033`
wrote it and is now stale. Stated rather than smoothed; do not correct the row text in this
block (it is historical narrative), but do not cite 16 either.

**9. The envelope pins, mapped exactly, so the executing session knows which are tripwires.**
`backend/tests/test_envelope_freeze.py`:

| Pin | Assertion | Does this block fire it? |
|---|---|---|
| Declared status-code set (`:501`) | `== {"200","202","400","401","404","422","500"}` | **No**, if the block stays inside that set. A `409 Conflict` — semantically the natural code for a confirmation mismatch — **would** fire it. |
| `400` route set (`:575-576`) | `== {("/ingest","post"), ("/context/preview","post")}` | **No**, if refusals are `404`s with distinct codes. Declaring a `400` **would** fire it. |
| `422` implied by body (`:568-573`) | `with_body <= with_422` | **No** — this block declares a body, so it declares `422`, which satisfies a subset assertion. |
| Request-schema pairs (`:519-524`) | four `(model, name)` pairs regenerated and compared | **Yes, additively** — the block's new request model becomes a fifth pair. |

`0032` decision 1 established the escape that makes staying inside the set comfortable:
`ErrorEnvelope.code` is an unconstrained string with no enum (`0030` decision 6), so **every
refusal can be a `404` distinguished by its error code**, which is exactly what `0035` did.
**Recommendation, for `0038` to confirm or overturn:** stay on that pattern. Both pins have
fired deliberately before (the status set at `P1-F`, the `400` set at `P2-B`) and each time the
answer was a record, not an edit — they are tripwires, not obstacles, and **`test_envelope_freeze.py`
is not weakened by this block under any circumstance**.

**10. `GeneratedDiff` carries no digest — and it does not need one.** `diff.py:61-104`:
`GeneratedDiff` is `job_id`, `project`, `containers[]`, and each `ContainerDiff` is `file`,
`diff`, `lines_added`, `lines_removed`, `text_is_lossy`. There is no hash anywhere in it. This
matters because Q1's answer requires the caller to prove it fetched the preview — and the thing
it can echo back is **the list of files** (`containers[].file`), which the response already
carries. **So Q1 needs no change to `0035`'s just-frozen schema.** See §"The method".

**11. Windows file locking is the expected failure, not an edge case.** `os.replace` onto a file
another process holds open raises `PermissionError` on Windows, and TwinCAT XAE holds project
files open while a project is loaded — which is the normal state of an engineer's machine while
they work. The refusal message must name the file and say plainly that it may be open in the
IDE. This is the single most likely thing a real user will hit.

**12. Nothing cleans the data directory, and this block makes that worse.** `0033`'s and
`0035`'s "Not decided here" sections both carry it; `0035` decision 2.3 notes it added a second
caller to the `apply/` workspace without adding a policy. Q4 defers it again, explicitly, and
this block adds a **third** producer (the backups). The deferral is now a named candidate row,
not a floating note.

**13. Carried security-review context, adjacent but not this block's.**
`m2-p2r-a-disposition.txt` §C item 4: the `anthropic_cli` transport concatenates system and user
text into one stdin blob (`provider.py:450`), weakening the system/user separation the HTTP
transport preserves — "a hardening gap in prompt-injection resistance, not a concrete
vulnerability". It bears on this block only in the sense that it affects how much one should
trust a generated answer, and this block is what writes that answer into a real project. It is
**not** this block's to fix: prompt-injection hardening is safety-critical by `0031` decision 5
and no row owns it. Name it in `0038`'s "Not decided here" and leave it.

---

# The four questions

**Put to the operator at authoring time, 2026-08-15, in one interruption. All four answered;
all four took the recommended option.** Verbatim answers below — `0038` records these, and the
executing session does **not** re-ask them.

## Q1 — what counts as the user having confirmed? (the block's core; a forced deviation)

`BLUEPRINT_V2_4.md:157` states that applying to the user's repository "happens **only through
the UI diff viewer with explicit user confirmation**", and `:159` requires "an explicit user
action **in the UI**". The UI diff viewer is `P3-C`; `frontend/**` is frozen (`0018`); `P3-C`
depends on this row. **The gate the blueprint names cannot exist when this block ships**, and
for the whole of the v1.0 slice the endpoint would otherwise be reachable with no gate at all.

> **Verbatim answer: "Require proof the preview was fetched (Recommended)".**

**The request must carry the list of files the caller was shown, and the server refuses if its
own computed list differs.** This is machine-checkable using only what `GeneratedDiff` already
publishes (fact 10), and it catches the failure that actually bites: the project being
re-ingested or edited between review and apply, so that the same answer now resolves to a
different set of files than the human approved.

Rejected: **a bare confirmation flag** — any script sets it, so it records intent and proves
nothing, and a stale preview would still apply. Rejected: **no engine-side check, UI as the only
gate** — closest to the blueprint's literal wording, but it leaves the product's riskiest
capability with its safety catch scheduled for a later block.

`0038` must state plainly that this **deviates from `BLUEPRINT_V2_4.md:157`/`:159`** by adding a
gate the blueprint located in the UI, and why: the blueprint assumed the UI would exist first,
and the slice ordering made that false.

## Q2 — does the tool keep a copy of what it overwrites? (real-world consequences)

Nothing in the product backs anything up (fact 1). PLC projects are frequently not under version
control.

> **Verbatim answer: "Keep a copy in the tool's own folder (Recommended)".**

**The original bytes are copied into the tool's own data directory before the replace.** The
engineer's project folder stays clean — nothing new appears in their version control or in the
IDE's file tree, which is what `BLUEPRINT_V2_4.md:158`'s "minimal VCS diff" goal asks for — and
an unwanted change is recoverable even with no version control.

Rejected: **no copy, rely on their version control** — uncommitted work in that file would be
unrecoverable. Rejected: **a `.bak` sibling in their project** — visible and familiar, but it
lands inside the repository the product just promised to leave minimally marked.

## Q3 — what happens when one change spans several files and one write fails? (safety-critical)

`GeneratedCode` may carry edits across several containers, and `apply_generated_code` is
already all-or-nothing **into the workspace** (`0033` decisions 2.3 and 4). Into the engineer's
project there is no such guarantee for free: per-file atomicity is not set atomicity.

> **Verbatim answer: "Put everything back, so nothing changed (Recommended)".**

**All-or-nothing across the whole answer.** If any file fails to be replaced, every file already
replaced by this call is restored from the original bytes the call is holding (fact 3), and the
apply reports a refusal. This extends `0033` decision 4's collect-and-refuse discipline across
the project boundary rather than inventing a second one.

**The honest limitation, which `0038` must state rather than imply:** this is a best-effort
rollback, not a transaction. If the process is killed between the first replace and the end of
the rollback, a mixed state is still possible. What makes that acceptable is Q2's answer — the
originals are on disk in the tool's folder, so the mixed state is recoverable by hand.

Rejected: **write what succeeds, report the rest** — for control-system code a half-applied
change can compile and run while being wrong, which is the failure that shows up on real
equipment. Rejected: **refuse anything spanning more than one file** — safest and smallest, but
it rejects legitimate answers and puts the drudgery back on the engineer.

## Q4 — retention of the tool's own working folder (real-world consequences; explicitly deferred)

The row requires "a retention policy for the workspace `P2-E` writes and `P2-D`'s `generated/`"
to be answered **or explicitly deferred**. This block adds a third producer (fact 12).

> **Verbatim answer: "Later, as its own separate work item (Recommended)".**

**Deferred, explicitly.** Nothing is deleted; growth is small text files, a few per change. The
deferral becomes a **named candidate bullet in `PROGRESS.md`** in this block's own commit — not
a floating note in a decision record, which is how it has escaped twice already (`0033` and
`0035` both carried it in "Not decided here" and no row resulted).

`0038` records the reasoning: a cleanup rule is itself a deletion feature, and writing one
before anyone has seen real usage risks deleting the backups Q2 exists to provide.

---

# A deviation from the `P2-E`/`P2-F` pattern, stated

At `P2-E` and `P2-F` the brief **posed** its questions and the **execution** session put them to
the operator and recorded the verbatim answers (`0033`, `0035`). This brief's questions were put
and answered **at authoring time**.

Why: the incoming handoff for this session prescribed exactly that ("the brief's questions in
one interruption"), and it makes the brief determinate — the executing session inherits four
settled answers instead of a gate it must run before it can start.

**What the executing session must therefore do differently:**

- **Do not re-ask Q1–Q4.** They are answered; `0038` records them verbatim from this file.
- **Do still run its own session-open gate** — helper agents and model routing are per-session
  and nothing here carries. The helper-agent answer at *this* gate was **declined**; it does not
  transfer.
- **Do still confirm this brief's facts first-hand** (`run-block` §1.4). Facts 1, 8 and 10 are
  counts and they move.

---

# Determined by the records — carry into `0038`, do not re-litigate and do not put to the operator

1. **A new HTTP path takes a record, and the record is committed before the code** (`0026`; the
   `f9ccf32` / `fc44a4b` / `16f6716` precedent).
2. **`resolve_readable_source` is reused and never re-implemented, and no second containment
   check is written** (`0033` decision 6, `0035` decision 9.2). Fact 2.
3. **No new public method on `backend/app/graph/store.py`**, and no edit to
   `serializer_twincat.py`, `twincat_unwrap.py`, `line_map.py` or `context/sources.py` (`0033`
   decision 7, `run-block` §5). If one appears necessary, **halt**.
4. **The project is recovered from the job's stored request payload**, never defaulted (`0035`
   decision 3). Fact 7.
5. **Refusals speak the vocabulary the answer used** — member path and block kind, passed
   through unrewritten (`0035` decision 7, `0033` decision 4).
6. **A path refusal never reveals whether an out-of-root path exists** (`0030` decision 1's
   message discipline, transferred verbatim as `0035` did).
7. **The round-trip proof is mandatory and a failure is a refusal**, not a warning (`0033`
   decision 5). It has already run before this block's write begins (fact 5).
8. **The apply re-runs the pipeline; it does not write bytes produced by an earlier request**
   (fact 4, from `0033` decision 8).
9. **The Apply button is `P3-C`.** `frontend/**` is frozen (`0018`); no line of this block goes
   near it.
10. **No Production Safety Interlock** (fact 6).
11. **No TwinCAT syntax checker** (fact 5).

# Decidable in flight (§6.4), with the pin named

Reversible, adding no public contract, and — the test that matters in a block like this —
changing neither what is written, what is refused, nor what is kept:

1. **Function name and placement**: a new public function in `backend/app/apply.py` beside
   `apply_generated_code`. Pinned by the import in the block's test module.
2. **Backup directory name** under the data directory, sibling to `apply/` (`APPLY_DIRNAME`,
   `apply.py:68`). Pinned by a test asserting a backup exists after a successful apply.
3. **Backup filename derivation** — reuse `workspace_name`'s digest-derived flat-name discipline
   (`apply.py:156-175`, `0033` decision 2.1) rather than joining a stored path. A stored path is
   guaranteed *relative* and not guaranteed *contained*, so joining it would need the second
   containment check item 2 above forbids. **Deriving a flat name makes traversal
   unrepresentable rather than checked** — copy that reasoning, do not re-argue it.
   ⚠ Unlike the workspace, a backup that overwrites its own previous copy on every apply keeps
   only the most recent original. Whether the name carries something distinguishing is in
   flight; whichever is chosen, **say in `0038` which one it is and what is therefore
   recoverable**.
4. **Type names** for the request and response models. Pinned by the tests and by the generated
   schemas' filenames.
5. **Whether the response echoes the files written**, and in what order. Additive to a schema
   this block authors anyway; stored-path order matches `apply_generated_code`'s own.

# The method

The route is `POST /generate/{job_id}/apply`, on the existing generate router beside
`/generate/{job_id}/diff` whose shape it copies (fact 7). `200` on success — the work is
synchronous and short, because the expensive part (resolution, rewrap, round-trip proof) is the
same work the diff request already does, and a job envelope would add an async surface for no
gain. Refusals are `404`s with distinct error codes, staying inside both pinned sets (fact 9).

The sequence, and the reason for each step's position:

1. **Read the answer and recover the project** — `read_generated_code`, then the stored request
   payload. Identical to the diff route.
2. **Re-run `apply_generated_code`.** This re-resolves every edit, re-reads the current source
   bytes, re-checks the persisted line map against them (`StaleLineMapError` fires here if the
   file moved on), rewraps, writes the workspace copy and proves the round trip. **A file edited
   since ingest is refused at this step, before anything is touched.**
3. **Check the confirmation** — compare the file list the caller sent against the list step 2
   produced. Refuse on any difference. This is after step 2 because the server's list is only
   knowable once resolution has run, and the whole point is to compare against the *current*
   answer rather than a remembered one.
4. **Back up every original** into the tool's data directory, all of them, before any replace.
5. **Replace each file atomically** — write to a temporary file in the destination's own
   directory, then `os.replace` onto the target. Same-directory is what keeps the replace atomic
   (a cross-volume move is not), and `os.replace` is atomic on both POSIX and Windows.
6. **On any failure in step 5, restore every file already replaced** from the in-memory
   originals, then raise. All-or-nothing (Q3).
7. **Return** what was written.

Steps 4–6 are the only genuinely new machinery in the block.

# Execution steps

1. **Session open** — `run-block` §1. Confirm the row, restate the goal, take the operator's
   yes, and run the per-session gate (helper agents, model). Confirm facts 1, 8 and 10
   first-hand.
2. **Author and commit `docs/decisions/0038-*.md`** — before any code (`0026`). It carries: the
   four verbatim answers above, the surface and status-code choice, the deviation from
   `BLUEPRINT_V2_4.md:157`/`:159` that Q1 forces, the interlock reading (fact 6), the deferred
   TwinCAT syntax check (fact 5), the best-effort-not-transactional limit of the rollback (Q3),
   the retention deferral and its new candidate row (Q4), the "Determined by the records" list,
   the in-flight items with their pins, and a "Not decided here" naming the carried
   system/user-separation gap (fact 13).
3. **Write the tests first** — `mattpocock-skills:tdd` is sanctioned for this session subject to
   `run-block` §4 and lane L1's single writer. The refusals are the interesting cases: a
   confirmation list that does not match, a file locked against replacement, a file edited since
   ingest, and a mid-sequence failure that must leave nothing changed.
4. **Implement** — the apply function in `apply.py`, then the route, then the schemas.
5. **Update `contracts/openapi.json` by hand** and pin it (fact 9, `test_generate_route.py:676-693`).
6. **Add the fifth request-schema pair** to `test_envelope_freeze.py:519-524`. Nothing else in
   that file changes.
7. **Add the retention candidate bullet** to `PROGRESS.md`'s candidates section.
8. **`code-review`** — scheduled into this session by `0036` decision 4, read-only, between
   preflight and close. Needs this session's own helper-agent answer. Findings against frozen
   surfaces are **reported, never applied**. Whether findings gate the close: they do **not**
   gate it automatically; a finding is dispositioned in the evidence file the way `P2R-A`
   dispositioned its security-review items, and only a finding the executing session judges to
   be a real defect in this block's own diff becomes a fix in this block.
9. **Preflight**, nine gates, exit 0. Two targeted fix attempts maximum. Never weaken a gate.
10. **Evidence**, then `scripts/close-block.ps1 -BlockId P2-G` (`-WhatIf` first; read the mode
    line). Run it **detached with output redirected to a file** — it outruns a 600s foreground
    timeout — and **hold the turn until its completion notification**, because ending the turn
    between the evidence commit and the tick trips the Stop guard's reverse-drift check.

# Failure protocol

**Halt** — set the row to `blocked` with the reason, commit nothing speculative, and stop
without offering a best guess — if any of these appear:

- A new public method on `backend/app/graph/store.py` looks necessary.
- Any edit inside the serialization gate (`serializer_twincat.py`, `twincat_unwrap.py`,
  `line_map.py`) or to `context/sources.py` looks necessary.
- A second containment check looks necessary.
- A `400` or a status code outside the declared set looks necessary — that is a pin firing, and
  it takes a record, not an edit.
- Anything about the four answered questions turns out not to be buildable as answered. **Report
  the contradiction; do not silently pick the next option down.**

# Repo state at authoring time (2026-08-15, `4e7ed90`)

- `git status -sb`: `main...origin/main [ahead 120]`, tree clean. `origin/main` is `6481bf6` via
  `git ls-remote`; nothing pushes under `0019`.
- `scripts/board.ps1 -Check`: **PASS, 48 rows.**
- `docs/decisions/`: **37 files**, `0001`–`0037`. Next free is **`0038`**.
- `contracts/openapi.json`: **17 paths** (fact 8).
- `docs/verification/evidence/`: 57 tracked files. `m2-p2g-apply.txt` **does not exist and must
  not be created before the close** — an evidence file on disk for a row that is not `done` is
  reverse-drift and `board.ps1 -Check` fires on it.
- Known-partial allowlist: empty. `### OPEN — W5-D2 push 1` remains the only OPEN ledger entry
  and is deliberate (`0036`); it names a different block, so it does not fire this row's
  block-scoped OPEN check.
- **`P2-G` appears zero times in `V1_SLICE_MASTER_PLAN.md`** (`P2-F` appears twice). The row was
  created into `PROGRESS.md` by `0033` decision 3 and the master plan's Phase 2 table was never
  amended, so **there is no plan-side size or exit criterion for this row** and the exit criteria
  below are this brief's own. Stated, not smoothed.

# Exit criteria

1. `POST /generate/{job_id}/apply` exists, is declared in `contracts/openapi.json`, and is
   pinned by a test that compares the document against the running app.
2. Request and response schemas exist under `contracts/schemas/`, generated from their models,
   and the request model is the fifth pair in `test_envelope_freeze.py`.
3. A successful apply replaces the engineer's container file **atomically** and the file
   re-unwraps at `STRUCTURED` afterwards.
4. A backup of every original exists in the tool's data directory after a successful apply.
5. An apply whose confirmation list does not match the server's computed list is **refused**,
   and nothing in the engineer's project is touched.
6. An apply where one file cannot be replaced leaves **no** file in the engineer's project
   changed.
7. An apply against a container edited since ingest is refused by `StaleLineMapError`'s path,
   with nothing written.
8. `docs/decisions/0038-*.md` is committed **before** the code it governs.
9. Preflight: nine gates, exit 0.
10. `PROGRESS.md` gains the retention candidate bullet.

# What this block explicitly does not close

- **The Apply button and the diff viewer** — `P3-C`.
- **Retention or cleanup of the data directory** — deferred by Q4 to a named candidate row. This
  block makes it marginally worse by adding a third producer.
- **The `AUTOMATIONAI_DATA_DIR` standing obligation** (`PROGRESS.md:239-240`, from `0017`): "a
  pytest asserting the backend writes nothing outside `AUTOMATIONAI_DATA_DIR`". **This block
  makes that statement false by design** — writing outside the data directory is its entire
  purpose. `0038` must **re-scope** the obligation rather than leave it standing as written: the
  test that is actually owed asserts the backend writes nothing outside the data directory
  **except** through this one confirmed apply path, and that this path writes only to a
  destination `resolve_readable_source` returned. Re-scoping it is `0038`'s job; **writing that
  test is not this block's** unless the executing session finds it cheap, and it stays a standing
  obligation either way.
- **The TwinCAT syntax check** — no implementation, no compiler, deliberately deferred (fact 5).
- **The Production Safety Interlock** — Milestone 4, and not about files (fact 6).
- **The system/user separation gap in the CLI transport** — carried, adjacent, not this block's
  (fact 13).
- **An evidence-transcript auditor** — standing obligation, no mechanism.
