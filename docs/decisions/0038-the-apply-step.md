# 0038 — the apply step: the confirmation gate, the backup, the rollback, and the product's first write into a user's codebase

- **Status:** Accepted
- **Date:** 2026-08-15
- **Block:** `P2-G` (`PROGRESS.md:90`), lane **L1**, `dep:P2-E` (`done`). Brief:
  `docs/plans/v1-slice/P2-G.md` @ `c7bd202`.
- **Model:** Opus 5. `V1_SLICE_MASTER_PLAN.md` §11.2 routes L1 to Opus; the lane label and the
  safety-critical surface agree, and the operator confirmed the routing at this session's gate.
- **Decided by:** the user. **The four questions were put and answered at authoring time,
  2026-08-15, in one interruption — not at this execution session's gate.** That is a stated
  deviation from the `P2-E`/`P2-F` pattern (where the execution session put the questions and
  `0033`/`0035` recorded them); the incoming handoff prescribed one interruption at authoring,
  and the brief's §"A deviation from the `P2-E`/`P2-F` pattern, stated" is the full account.
  This record transcribes the verbatim answers from the brief; the executing session did not
  re-ask them. The execution session's own gate answers (2026-08-15): **helper agents declined
  entirely** — so the `0036` decision 4 code-review runs as a self-review by this session,
  recorded in the evidence file — and **the model stays Opus**.

---

## Why this record exists at all

The block halts by construction three times over — `run-block` §5 entries, not judgment calls:
it adds a **new HTTP path** (a frozen-envelope change under `0026`), it sits inside the
**apply/serialization gate**, and it ships the write that the **path guard** exists to protect.
`V1_SLICE_MASTER_PLAN.md` §6.4's in-flight latitude reaches none of them and reversibility is
not an argument (`0020` Decision 6). Per `0026` and the `f9ccf32` / `fc44a4b` / `16f6716`
precedent, this record is committed **before** the code it governs.

`P2-E` produces a verified container in a workspace under the tool's own data directory and
deliberately stops. `P2-F` shows that container to a human as a unified diff and writes nothing
into the engineer's project. This block is the journey's last step — the only block in the v1.0
slice that modifies something the user owns.

## Context — re-derived at `c7bd202` before this record was written (`run-block` §1.4)

- **Nothing in the product performs an atomic write, and nothing keeps a backup.**
  `os.replace|mkstemp|NamedTemporaryFile|\.rename\(|shutil\.copy|\.bak\b|backup` over
  `backend/app/**/*.py` returns **0 matches** (re-run this session as one combined pattern,
  matching the brief's two zero-counts). This block introduces the product's first atomic write
  and its first backup; there is no in-repo pattern to copy, which is why this record carries
  the shape.
- **`contracts/openapi.json` declares 17 paths** (counted this session by parsing the document),
  not the 16 the `P2-G` row text says — the row is historical narrative from `0033` and is
  deliberately not rewritten.
- **`GeneratedDiff` carries no digest, and needs none** (`diff.py:61-104`): `containers[].file`
  already publishes the list of files the caller was shown, which is what decision 1 compares.
  **Q1 therefore changes nothing in `0035`'s just-frozen schema.**
- The destination path is already computed and guarded: `PreparedContainer.source` is what
  `resolve_readable_source(file, root)` returned (`apply.py:437`, `0030` decision 1,
  `context/sources.py:91-144`). Both sides of the write are already in memory
  (`PreparedContainer.original`, `result.content`). The stale-file refusal already exists and
  fires before any write, **provided the apply re-runs the pipeline**
  (`StaleLineMapError`, `serializer_twincat.py:104-110`).

---

## Decision 1 — the confirmation is proof the preview was fetched (Q1; a forced deviation from the blueprint)

> **Verbatim answer: "Require proof the preview was fetched (Recommended)".**

**The request must carry the list of files the caller was shown, and the server refuses if its
own computed list differs.** The comparison is exact — same paths, same order, the stored-path
order `GeneratedDiff.containers` publishes — and it runs **after** the pipeline re-runs, because
the server's list is only knowable once resolution has run against the project as it is *now*.
It catches the failure that actually bites: the project re-ingested or edited between review and
apply, so the same answer resolves to a different set of files than the human approved.

Rejected: **a bare confirmation flag** — any script sets it, so it records intent and proves
nothing, and a stale preview would still apply. Rejected: **no engine-side check, UI as the only
gate** — closest to the blueprint's literal wording, but it leaves the product's riskiest
capability with its safety catch scheduled for a later block.

**This deviates from `BLUEPRINT_V2_4.md:157`/`:159`, and deliberately.** The blueprint locates
the apply gate "only through the UI diff viewer with explicit user confirmation" — an "explicit
user action in the UI". The UI diff viewer is `P3-C`; `frontend/**` is frozen (`0018`); `P3-C`
depends on this row. The gate the blueprint names cannot exist when this block ships, because
the blueprint assumed the UI would exist first and the slice ordering made that false. The
engine-side check is therefore *additional* to the blueprint's UI gate, not a replacement for
it: when `P3-C` ships its Apply button, the button supplies the file list it showed, and the
machine-checkable gate stays.

## Decision 2 — every original is copied into the tool's own data directory before the replace (Q2)

> **Verbatim answer: "Keep a copy in the tool's own folder (Recommended)".**

The engineer's project folder stays clean — nothing new appears in their version control or the
IDE's file tree, which is `BLUEPRINT_V2_4.md:158`'s "minimal VCS diff" goal — and an unwanted
change is recoverable even with no version control, which PLC projects frequently lack.

Rejected: **no copy, rely on their version control** — uncommitted work in that file would be
unrecoverable. Rejected: **a `.bak` sibling in their project** — visible and familiar, but it
lands inside the repository the product just promised to leave minimally marked.

**The shape** (in-flight items 2 and 3, fixed here so the record carries what is recoverable):

- Backups land under **`<data_dir>/backups/<job_id>/`** — `BACKUP_DIRNAME = "backups"` in
  `apply.py`, sibling of `APPLY_DIRNAME` (`apply.py:68`). The `job_id` component is the job
  row's own id, which the server generated (`JobStore` mints UUIDs); it is never taken from
  user input without first resolving to an existing row, so it cannot carry a traversal.
- Each file's backup name is **`workspace_name(file)`** (`apply.py:156-175`) — the
  digest-derived flat name, reusing `0033` decision 2.1's reasoning verbatim: a stored path is
  guaranteed *relative* and not guaranteed *contained*, so joining it would need the second
  containment check `0033` decision 6 forbids. Deriving a flat name makes traversal
  **unrepresentable rather than checked.**
- **What is therefore recoverable:** the originals from the most recent apply of each job. A
  repeat apply of the same job overwrites that job's own backup directory — and in practice a
  second *successful* apply of the same job cannot happen without re-ingesting, because the
  first apply changes the file on disk and the persisted line map then refuses it as stale.
  Backups for different jobs never collide.
- The backup is written for **all** files, before **any** replace (the method's step 4), so by
  the time anything in the engineer's project changes, every original is on disk twice: in the
  backup directory and in the call's own memory.

## Decision 3 — a multi-file apply is all-or-nothing, and the rollback's limit is stated (Q3)

> **Verbatim answer: "Put everything back, so nothing changed (Recommended)".**

If any file fails to be replaced, every file already replaced by this call is restored from the
original bytes the call is holding, and the apply reports a refusal. This extends `0033`
decision 4's collect-and-refuse discipline across the project boundary rather than inventing a
second discipline.

**The honest limitation, stated rather than implied: this is a best-effort rollback, not a
transaction.** If the process is killed between the first replace and the end of the rollback, a
mixed state is possible. What makes that acceptable is decision 2: the originals are on disk in
the tool's own folder, so a mixed state is recoverable by hand. If the rollback itself fails for
some file, the refusal names every file left changed and where the backups are — a partial
rollback that pretends to be complete would be worse than the failure it hides.

Rejected: **write what succeeds, report the rest** — for control-system code a half-applied
change can compile and run while being wrong, which is the failure that shows up on real
equipment. Rejected: **refuse anything spanning more than one file** — safest and smallest, but
it rejects legitimate answers and puts the drudgery back on the engineer.

**The mechanics of one file's replace** (the method's step 5): the new bytes are written to a
temporary file **in the destination's own directory**, then `os.replace` moves it onto the
target. Same-directory is what keeps the replace atomic — a cross-volume move is not — and
`os.replace` is atomic on both POSIX and Windows. The temporary file is removed on any failure.
**Windows file locking is the expected failure, not an edge case:** `os.replace` onto a file
another process holds open raises `PermissionError`, and TwinCAT XAE holds project files open
while a project is loaded. The refusal message names the file and says plainly that it may be
open in the IDE.

## Decision 4 — retention of the tool's data directory is deferred, explicitly, to a named candidate row (Q4)

> **Verbatim answer: "Later, as its own separate work item (Recommended)".**

Nothing is deleted; growth is small text files, a few per change. This block adds a **third**
producer (the backups) to a directory `0033` and `0035` both carried without a policy. The
deferral becomes a **named candidate bullet in `PROGRESS.md`** in this block's own commit — not
a floating note in a decision record, which is how it escaped twice already.

The reasoning: a cleanup rule is itself a deletion feature, and writing one before anyone has
seen real usage risks deleting the backups decision 2 exists to provide.

## Decision 5 — the surface is `POST /generate/{job_id}/apply`, synchronous, with every refusal a `404` distinguished by its code

The route lives on the existing generate router beside `GET /generate/{job_id}/diff`, whose
shape it copies (`0035` decision 5): it re-runs `apply_generated_code`; it recovers `project`
from the job's stored request payload via `job_store.get_request_payload_async` (`0035`
decision 3 — defaulting is an unscoped search, not a fallback); and it passes refusal messages
through **unrewritten** (`0035` decision 7, `0033` decision 4).

**`200` on success, synchronous.** The expensive work — resolution, rewrap, round-trip proof —
is the same work the diff request already does synchronously; a job envelope would add an async
surface for no gain.

**Declared responses are `{200, 401, 404, 422, 500}` — no new status code, no third `400`.**
The `422` exists because this is a body-taking POST, which is exactly what
`test_envelope_freeze.py:568-573`'s subset assertion requires. A `409 Conflict` — semantically
the natural code for a confirmation mismatch — would fire the declared-status-set pin
(`test_envelope_freeze.py:501`), and a `400` would fire the two-route `400` pin (`:575-576`).
Both pins have fired deliberately before (`P1-F`, `P2-B`) and each time the answer was a record,
not an edit; this block confirms the brief's recommendation and **stays inside both sets**.
`ErrorEnvelope.code` is an unconstrained string with no enum (`0030` decision 6, `0032`
decision 1), so refusals separate by code:

| Situation | Code | Status |
|---|---|---|
| No such generation job | `ERR_GENERATE_JOB_NOT_FOUND` (reused) | 404 |
| The job has produced no answer yet | `ERR_GENERATE_RESULT_NOT_READY` (reused) | 404 |
| The stored answer is gone | `ERR_GENERATE_RESULT_MISSING` (reused) | 404 |
| The original request named no project | `ERR_APPLY_NO_PROJECT` | 404 |
| The answer's edits do not resolve, the container refuses, or the file changed since ingest | `ERR_APPLY_NOT_PRODUCIBLE` | 404 |
| A stored path resolves outside the projects root | `ERR_APPLY_PATH_REJECTED` | 404 |
| The submitted file list differs from the computed one | `ERR_APPLY_CONFIRMATION_MISMATCH` | 404 |
| A file could not be replaced (typically locked by the IDE) | `ERR_APPLY_WRITE_FAILED` | 404 |

The first three are reused for `0035` decision 5's reason: literally the same job lookup on the
same job type raised from the same module. The confirmation-mismatch message names both lists —
both are stored project-relative paths the caller has already seen, so nothing is revealed. The
path-rejection message keeps `0030` decision 1's discipline: it **never reveals whether an
out-of-root path exists.**

**The sequence** (the brief's §"The method", confirmed):

1. Read the answer, recover the project — identical to the diff route.
2. **Re-run `apply_generated_code`.** A file edited since ingest is refused here by
   `StaleLineMapError`, before anything is touched. Re-running is a correctness constraint, not
   a performance choice: writing bytes produced by the earlier diff request would reintroduce
   exactly the race the persisted-map check closes (`0033` decision 8).
3. Check the confirmation (decision 1). After step 2, because the server's list is only knowable
   once resolution has run.
4. Back up every original (decision 2), all of them, before any replace.
5. Replace each file atomically (decision 3).
6. On any failure in step 5, restore every file already replaced, then refuse.
7. Return what was written.

Steps 4–6 are the only genuinely new machinery in the block.

## Decision 6 — the contract artifacts, and which envelope pins this block touches

- **One request model and one response model**, their schemas **generated from the models,
  never hand-written** (`0031` decision 4), landing as `contracts/schemas/ApplyRequest.schema.json`
  and `contracts/schemas/AppliedCode.schema.json`. Both are `additionalProperties: false`, the
  house rule.
- **`contracts/openapi.json` is edited by hand** — the document is hand-maintained and nothing
  regenerates it from the app (`test_ui_skeleton.py:283-288`) — and the addition is pinned by a
  test comparing the document against the expected `$ref`s and status set, on
  `test_generate_route.py:676-693`'s pattern.
- **`backend/tests/test_envelope_freeze.py` gains exactly one additive edit**: the
  request-schema pair list at `:519-524` gains `(ApplyRequest, "ApplyRequest")` as its fifth
  pair, plus the import that pair needs. Adding a pair *strengthens* that gate. **No other edit
  to that file** — the docstring's "Four pairs since `P2-B`" becomes historical prose the way
  the `P2-G` row's "16 paths" did, stated here rather than smoothed there.
- The response model's docstrings are wire-visible (copied into the generated schema), so they
  describe the contract; reasoning lives in `#` comments above the classes, the
  `routes/generate.py:138-147` pattern.

## Decision 7 — two scary-sounding blueprint clauses are confirmed not owed here

- **The Production Safety Interlock is not this block's** despite `BLUEPRINT_V2_4.md:156`
  putting it on "the write path". `:147` scopes it to SITL simulation-target endpoints —
  ADS/OPC-UA controller endpoints, not files — and `:251` schedules it in Milestone 4.
  `interlock|allowlist|allow_list` over `backend/app/**/*.py` returns 0 matches, consistent
  with that schedule. **Recorded so it is not raised as an alarm a third time.**
- **The TwinCAT syntax check is deliberately deferred.** `BLUEPRINT_V2_4.md:157`'s syntax gate
  is "parser round-trip; TwinCAT syntax check where available". The round trip is
  `prove_round_trip` (`apply.py:343-381`) and has already passed before this block's write
  begins. The second clause has no implementation anywhere in the repository, no compiler ships
  with the product, and "where available" is the blueprint's own escape: it is not available.

## Decision 8 — the `AUTOMATIONAI_DATA_DIR` standing obligation is re-scoped, not discharged

`PROGRESS.md:239-240` (from `0017`) owes "a pytest asserting the backend writes nothing outside
`AUTOMATIONAI_DATA_DIR`". **This block makes that statement false by design** — writing outside
the data directory is its entire purpose. The obligation is re-scoped rather than left standing
as written: the test actually owed asserts the backend writes nothing outside the data
directory **except** through this one confirmed apply path, and that this path writes only to
destinations `resolve_readable_source` returned. Writing that test is **not** this block's work
unless the executing session finds it cheap; it stays a standing obligation either way.

---

## Determined by the records — carried, not re-litigated

1. A new HTTP path takes a record, committed before the code (`0026`).
2. `resolve_readable_source` is reused, never re-implemented; **no second containment check is
   written anywhere in this block** (`0033` decision 6, `0035` decision 9.2). A second check
   that disagrees with the first is how a guard silently stops meaning what it says.
3. No new public method on `backend/app/graph/store.py`; no edit to `serializer_twincat.py`,
   `twincat_unwrap.py`, `line_map.py` or `context/sources.py` (`0033` decision 7, `run-block`
   §5). If one appears necessary, halt.
4. The project is recovered from the job's stored request payload, never defaulted (`0035`
   decision 3).
5. Refusals speak the vocabulary the answer used — member path and block kind, passed through
   unrewritten (`0035` decision 7, `0033` decision 4).
6. A path refusal never reveals whether an out-of-root path exists (`0030` decision 1).
7. The round-trip proof is mandatory and a failure is a refusal (`0033` decision 5); it has
   already run before this block's write begins.
8. The apply re-runs the pipeline; it does not write bytes produced by an earlier request
   (`0033` decision 8).
9. The Apply button is `P3-C`; `frontend/**` is frozen (`0018`).
10. No Production Safety Interlock (decision 7).
11. No TwinCAT syntax checker (decision 7).

## Decided in flight (§6.4), with the pin named

Reversible, adding no public contract beyond what this record already fixes, and changing
neither what is written, what is refused, nor what is kept:

1. **`write_into_project(result, *, backup_dir)`**, a new public function in
   `backend/app/apply.py` beside `apply_generated_code`. Pinned by the import in
   `backend/tests/test_apply_route.py`.
2. **`BACKUP_DIRNAME = "backups"`**, sibling of `APPLY_DIRNAME` under the data directory,
   job-scoped as decision 2 records. Pinned by the test asserting a backup exists after a
   successful apply.
3. **Backup filename = `workspace_name(file)`** (decision 2). Pinned by the same test.
4. **Type names `ApplyRequest` and `AppliedCode`.** Pinned by the tests and the generated
   schemas' filenames.
5. **The response echoes the files written** — `job_id`, `project`, `files` in stored-path
   order, matching `apply_generated_code`'s own ordering. Additive to a schema this block
   authors anyway.

## Not decided here

- **The Apply button and the diff viewer** — `P3-C`.
- **Retention or cleanup of the data directory** — deferred by decision 4 to a named candidate
  row; this block adds the third producer.
- **The re-scoped data-directory test** (decision 8) — a standing obligation, not this block's
  diff.
- **The system/user separation gap in the CLI transport** (`m2-p2r-a-disposition.txt` §C
  item 4: `provider.py:450` concatenates system and user text into one stdin blob). It bears on
  how much to trust a generated answer, and this block is what writes that answer into a real
  project — but prompt-injection hardening is safety-critical by `0031` decision 5, no row owns
  it, and it is not this block's to fix.
- **An evidence-transcript auditor** — standing obligation, no mechanism.
