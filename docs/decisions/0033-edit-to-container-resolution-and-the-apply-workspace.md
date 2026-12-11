# 0033 — P2-E: which container a generated edit belongs to, where the rewrapped file lands, and who owns the apply step

- **Status:** Accepted
- **Date:** 2026-08-14
- **Block:** P2-E (lane `L1`)
- **Model:** Opus 5
- **Decided by:** the user, 2026-08-14, at this block's operator gate. The three questions
  `docs/plans/v1-slice/P2-E.md` gated were put in their ready-to-ask plain-language form with
  pros, cons, a real-world consequence and a named recommendation each, per
  `V1_SLICE_MASTER_PLAN.md` §11.4 and the precedent `0027`–`0032` set. All three were answered
  with the recommended option. Every answer is recorded verbatim in
  `docs/verification/evidence/m2-p2e-editkey-bridge.txt`.
- **Why a record at all, for every question:** `run-block` §5 and `BLUEPRINT_V2_4.md:231` put
  the *apply/serialization gate* on the safety-critical list and this block sits entirely
  inside it, so `V1_SLICE_MASTER_PLAN.md` §6.4's in-flight latitude covers nothing here and
  reversibility is not an argument (`0020` Decision 6).
- **Scope:** `docs/decisions/` (this file only), `backend/app/apply.py` (new),
  `backend/tests/test_apply_bridge.py` (new), one new fixture container under `testdata/st/`,
  and `PROGRESS.md` (decision 3's new row and the dependency edit it implies).
  **No change to** `backend/app/parsers/serializer_twincat.py`, `twincat_unwrap.py`,
  `line_map.py`, `backend/app/graph/**`, `backend/app/routes/**`, `backend/app/llm/**`,
  `backend/prompts/**`, `contracts/**` or `frontend/**`. **No new HTTP path, no new public
  method on `store.py`, no change to `CodeEdit` or `GeneratedCode`.**

---

## Context

`W4` built a serializer that substitutes new content into a `.TcPOU` block and leaves every
byte outside the edit bit-for-bit unchanged. `P2-C` and `P2-D` built a model call that returns
a validated `GeneratedCode`. **They have never been introduced**, and the reason is one missing
fact: `rewrap_file(path, edits)` needs a container path, and nothing in this repository knows
which container a generated edit belongs to. `CodeEdit` carries `member_path`, `block_kind`,
`code`, `rationale` and no file (`llm/structured.py:233-245`, re-derived at `43e6945`);
`GeneratedCode` carries `schema_version`, `summary`, `edits`, `warnings` and no project and no
file (`:288-302`); `backend/prompts/generate_st.md:70` tells the model to name "the POU or
member whose block you are replacing, exactly as it appears in the project" and never asks for
a path. That gap is decision 1.

Two things the block's own brief flagged as owed are **not** owed, and this record does not
re-solve them: case-insensitive member matching is already inside the serializer
(`_fold_edits`, `serializer_twincat.py:220-231`), and text-to-bytes is already
`encode_block_text` (`:353-376`).

### Correction to `P2-E.md` fact 12, made at this block's precondition check

`P2-E.md` fact 12 states "**There is no write path in this product.**" That is **wrong**, and
the error is in the search that produced it: the brief's grep covered
`os.replace|NamedTemporaryFile|write_bytes|\.rename\(` and **omitted `write_text`**. Re-derived
here, `routes/generate.py:252-262` already writes each validated answer to
`resolve_data_dir() / "generated" / f"{job_id}.json"` — a non-atomic `Path.write_text` after
`mkdir(parents=True, exist_ok=True)`. So `P2-D` established the pattern this record's decision 2
follows, rather than inventing it.

Two smaller corrections in the same breath, both in the direction of *less* existing
machinery, not more: a `sandbox` search over `backend/` returns **zero** hits at `43e6945`
(the brief claimed the prompt template and two test files), and the only other write in
`backend/app` is `llm/credentials.py:204`. **Nothing anywhere in the product performs an
atomic write, and nothing writes into the engineer's project.** Both remain true and both
matter to decision 3.

---

## Decision 1 — an edit's container is resolved from the persisted line maps of the project's indexed files

**Q1, verbatim answer: "Work it out from the index (Recommended)".**

The bridge enumerates the project's containers with the read that already exists —
`GraphQuery(projects=(project,), kinds=(NodeKind.FILE,), limit=...)` — loads each one's
persisted `LineMap` with `store.line_map_for(node.file)`, and matches the edit against
`LineMapBlock.key`, which is `(member_path.casefold(), block_kind)`
(`line_map.py:125-128`). **Exactly one container wins. Zero refuses. Two or more refuses as
ambiguous.**

Three properties decided it:

1. **It matches on the authoritative key.** `EditKey = tuple[str, BlockKind]`
   (`serializer_twincat.py:78`) *is* `LineMapBlock.key`. `CodeEdit.member_path` and
   `CodeEdit.block_kind` are the same two components in the same types — `0031` decision 1
   froze that shape deliberately. There is no translation step to get wrong.
2. **The alternative index is lossy.** Resolving through `GraphQuery.name` would match a
   *display* name: for a member node `name` is the last dotted segment, or
   `member_path.split(".", 1)[1]` for a property accessor (`st_parser.py:730-740`), and
   `qualified_name` is an input to `derive_node_id` that is stored in no column. The persisted
   line maps carry the full member path; the node rows do not.
3. **It adds no surface.** Both reads are existing public methods (facts 6 and 7 of the brief,
   re-confirmed at `store.py:1098-1134` and `:1201-1219`).

Rejected: **the caller names the file** — nothing upstream has the file either, so it relocates
this exact gap onto `P2-F` and `P3-C` and ends with a filename chosen elsewhere reaching a
write. Rejected: **the model names the file** — a contract change to a frozen model plus
`P2-C`'s template, and it lets a path invented by a model that has just read untrusted
repository content reach the apply gate, which is precisely what `resolve_readable_source`
exists to stop (`0031` decision 5's prompt-injection hardening is the same threat).

**Consequence:** resolution costs one stored-map load per container in the project (45 in the
test corpus). It is bounded by the project size and needs no filesystem access at all.

## Decision 2 — the rewrapped container lands in a workspace under the tool's data directory, and the engineer's project is never written

**Q2, verbatim answer: "The tool's own working folder (Recommended)".**

`BLUEPRINT_V2_4.md:157` — "Generated code lands in a sandbox workspace under the data dir" —
is followed literally. The bridge writes each rewrapped container under
`resolve_data_dir() / "apply"`, the sibling of `P2-D`'s `generated/`. **No path under the
projects root is opened for writing by this block under any circumstance.**

Three sub-decisions, all gate behaviour and so recorded here rather than taken in flight:

1. **The workspace is flat, and the filename is derived, not joined.** Each container lands as
   `<stem>.<first 12 hex of the SHA-256 of its stored repository-relative path>.<suffix>` —
   for example `FB_Pump.9c1d0b7a4e21.TcPOU`. The stored path is **never** used as a path
   component. This is not fastidiousness: `store._check_repository_relative`
   (`store.py:311-325`) refuses a leading `/`, a backslash and a drive letter but **not `..`**,
   so joining a stored path under the workspace would need a second containment check, and
   decision 6 below forbids writing one. Deriving a single flat name makes traversal
   unrepresentable rather than checked. It is also deterministic, so re-running the same
   request overwrites its own previous output instead of accumulating.
2. **The write is not atomic, and that is recorded rather than fixed here.** It matches
   `P2-D`'s existing `write_text` precedent. The atomic temp-file-plus-replace belongs to the
   write into the engineer's project, which `serializer_twincat.py:44-48` assigns to "the apply
   layer (a separate §15.1 row)" and which decision 3 below creates. A torn file in the tool's
   own scratch area is recoverable by re-running; a torn file in the engineer's project is not.
3. **An output that fails the round-trip proof is deleted, not left behind.** The proof
   (decision 5) can only run against a real file, so the file must exist before it is trusted.
   The workspace must never hold a container this block did not verify.

Rejected: **memory only** — `BLUEPRINT_V2_4.md:158` requires re-running the unwrap parser on
the result to prove the round trip lossless, and `unwrap()` takes a `Path` with no bytes entry
point (`twincat_unwrap.py:212-220`), so the proof would have to be skipped, faked, or smuggled
through an unrecorded temporary file. Rejected: **writing the engineer's file** — it
contradicts `BLUEPRINT_V2_4.md:157` ("No silent codebase writes") and `:159` ("User-gated
actions"), and is named only so the record shows it was considered.

**Consequence:** the data directory grows by one container per applied answer and **no row owns
a retention policy**. Named in "Not decided here" and carried to the closure report.

## Decision 3 — the apply step is not this block's, and becomes a new board row before the UI block that needs it

**Q3, verbatim answer: "New work item, not this one (Recommended)".**

`V1_SLICE_MASTER_PLAN.md:64-69` ends the journey with Apply writing the `.TcPOU`, `:86-87` puts
the §10 apply gate **IN** v1.0, and `P3-C` (`:1060`) has an Apply *button* — while
`contracts/openapi.json` declares 16 paths (re-derived at `43e6945`) and **none applies a
change or returns a diff**, no write into a project exists anywhere in the product, and no row
owns building one. That is a genuine plan-versus-reality contradiction and it is resolved in
the plan's favour: the step is real and stays in v1.0, but it is **not** bolted onto a block
whose brief was not written for it.

`PROGRESS.md` gains one row, **`P2-G`**, lane `L1`, `dep:P2-E`, `spec:-` — the apply step:
a user-gated write of a verified workspace container into the engineer's project, with the
atomic write, the path guard and the confirmation the serializer's docstring has always
assigned to this layer. `P3-C`'s `dep:` gains `P2-G`, because an Apply button whose endpoint
does not exist is exactly the failure this block was created by.

Rejected: **building it here** — it doubles the block the plan already flags as its most
under-estimated, and adds a new frozen HTTP surface and the product's first write into a user's
codebase inside a block that budgeted for neither. Rejected: **descoping to v1.0** — a
deliberate deviation from a blueprint promise, and nothing forced it.

**Consequence:** at the end of `P2-E` the journey produces a verified, reviewable container and
stops. Nothing yet puts it in the engineer's project, and that is now visible on the board
rather than discovered at `P3-C`.

---

## Decisions 4–10 — settled by reading the records, not put to the operator

Each is gate behaviour, so each is recorded here rather than left to the §6.4 in-flight list.
None was a judgement call available to this session; each follows from a frozen record.

### Decision 4 — one unresolvable edit refuses the whole answer, and every failure is reported together

`UnknownBlockError`'s own docstring — "Never ignored: silently dropping an edit is a lost user
change" (`serializer_twincat.py:113-117`) — and `BLUEPRINT_V2_4.md:157`'s "No silent codebase
writes" settle it. Resolution failures are **collected across the whole answer** and raised as
one refusal naming every member that failed and why (unmatched, or ambiguous with the
containers that claimed it). Nothing is produced and nothing is written unless **every** edit
resolves. This is "refuse, never repair" scaled from one container to one answer, and the
collection is what stops the user fixing five faults one session at a time.

### Decision 5 — the round-trip proof is mandatory, is this block's, and a failure is a refusal

`BLUEPRINT_V2_4.md:158`: the surgical write-back "then re-runs the unwrap parser on the result
to prove the round trip is lossless". Every produced container is re-unwrapped from the file
written under decision 2 and must satisfy both clauses: the unwrap reaches
`DegradationStage.STRUCTURED`, and **every substituted block still resolves at its key** in the
new map. A failure raises; it is never a warning, and per decision 2.3 the file is removed.

### Decision 6 — `resolve_readable_source` is reused and never re-implemented

`context/sources.py:91-144`, `0030` decision 1. Every source container this block opens is
resolved through it, against `resolve_projects_root()` (`graph/project_walk.py:77`). **No second
containment check is written anywhere in this block** — the reason `store.py:311-325` does not
establish containment is that a stored path is guaranteed *relative* and not guaranteed
*contained*, and one guard at the moment of opening is the whole design. This is also why
decision 2.1 derives a workspace filename rather than joining a stored path.

### Decision 7 — no new public method on `backend/app/graph/store.py`

`run-block` §5 requires the current block's brief to name any new public store method by
identifier, and `P2-E.md` deliberately names none. The two reads resolution needs already exist
(decision 1). If one appears necessary, the session halts.

### Decision 8 — the stale-container refusal is the serializer's own, obtained by rewrapping against the *persisted* map

This is the one place where the obvious implementation defeats the requirement, so it is
recorded explicitly.

`P2-E.md`'s determined item 5 requires that "a container modified on disk since ingest must
refuse", and item 6 says "unwrap once, then `rewrap`". Taken together and read naively they
produce a bridge that unwraps the file fresh and passes that **fresh** map to `rewrap` — at
which point `rewrap`'s hash check (`serializer_twincat.py:263-269`) compares the freshly-read
bytes against a map derived from those same bytes, **always matches, and `StaleLineMapError`
becomes unreachable**. The guard would be present, tested green against a hand-built stale map,
and dead on the real path.

So: the map handed to `rewrap` is the **persisted** one — the same map resolution matched
against, whose `container_hash` pins the bytes as they were at ingest. When the file is
untouched the two maps are identical and the substitution is unaffected; when the file has
changed on disk since ingest, `rewrap` raises `StaleLineMapError` **from the serializer's own
frozen check** rather than from a second implementation of it. That is what "asserted, not
assumed" has to mean here.

### Decision 9 — one unwrap of the source, performed for the two checks `rewrap_file` would have made

Because decision 8 rewraps against the persisted map, `rewrap_file` is not the entry point and
its two guards would be silently lost. They are performed explicitly instead, in its order and
with its refusals: a source whose unwrap does not reach `DegradationStage.STRUCTURED` raises
`DegradedContainerError`, and one that yields no blocks raises `NoBlocksError`
(`serializer_twincat.py:336-348`). The source is read once and unwrapped once.

### Decision 10 — a truncated container enumeration refuses

`GraphResult.truncated` (`store.py:157-168`) reports a capped read honestly, and a capped
enumeration is indistinguishable from a project in which the container simply is not indexed —
which would turn decision 1's "zero matches" refusal into a *wrong* refusal, or worse, turn a
genuine ambiguity into a false unique match. A truncated enumeration therefore refuses and
says so. It is raised at `MAX_QUERY_LIMIT` (5000), not `DEFAULT_QUERY_LIMIT` (200).

---

## Not decided here

- **Retention or cleanup of the workspace** created by decision 2. No row owns it. `P2-D`'s
  `generated/` directory has the same gap and it is the same question.
- **Atomicity of any write.** Deferred with decision 3's `P2-G`, where it belongs.
- **The unified-diff producer.** `P2-F`. This block computes no diff outside its own tests.
- **Whether `/apply` is an HTTP path, a job type, or neither.** `P2-G`'s question, and it takes
  its own record because it is a frozen-envelope change.
- **The `/jobs/{id}` versus `/jobs/{job_id}` openapi drift.** Untouched.
- **A maintainable library of language and vendor rules** the agent can create, edit, select
  between and update as Structured Text evolves. Raised by the operator during `0031`, carried
  in `0032`'s "Not decided here", and **carried again here — this is the fourth time**. It is
  not this block's and it is still owed an answer.
- **Whether resolution should be incremental** rather than re-reading every container's map per
  request. A performance question with no behavioural consequence; §6.4 covers it if it is ever
  taken.

## Consequences

- The two halves of the product are connected: a validated `GeneratedCode` now becomes a
  verified `.TcPOU` on disk, with GUIDs and every byte outside the edit intact.
- `P2-F` gains a durable artifact to diff against its source, which it did not have.
- The board grows a row (`P2-G`) and `P3-C` grows a dependency. The journey's last step is now
  owned rather than assumed.
- The tool still writes nothing into an engineer's project. That remains true at the end of
  Phase 2 and is the honest state to hand to Phase 3.
