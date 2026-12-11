# Block P2-E — the generated-text → `EditKey` bridge

`PROGRESS.md:88`. Lane **L1**. `dep:P2-D` (`done`). Row text, verbatim:

> **The generated-text → EditKey bridge.** rewrap() is real and tested but consumes
> Mapping[EditKey,bytes]; nothing produces them. "Apply already works from W4" is FALSE.
> Most under-estimated block in the plan

Brief authored 2026-08-14 at `6705124`. The row was `spec:-`; this file is the brief.
**Execution is owed to a fresh session** per `run-block` §1.3 — operator-directed at the gate
that authorised this brief, the eleventh consecutive time that fork has been put and answered
the same way.

This is the block that connects the two halves of the product's whole reason to exist. `P2-D`
made a model write Structured Text into a validated `GeneratedCode`. `W4` made a serializer
substitute new content into a `.TcPOU` without disturbing a single byte outside the edit. They
have never been introduced. The row's warning is accurate and this brief re-derived it: the
serializer's input is a `Mapping[EditKey, bytes]` plus a container path, and **nothing in this
repository knows which container a generated edit belongs to.**

Read §"The three questions" before writing any code. **Every question in this block halts.**
`run-block` §5 and `BLUEPRINT_V2_4.md:231` both put the *apply/serialization gate* on the
safety-critical list, and this block is entirely inside it — so the `V1_SLICE_MASTER_PLAN.md`
§6.4 in-flight latitude is narrower here than in any Phase-2 block so far, and reversibility
is not an argument for skipping the record (`0020` Decision 6).

**Two things the incoming handoff got wrong, re-derived here** (facts 2 and 3): case-insensitive
member matching is **already solved** inside the serializer, and text→bytes encoding is
**already solved** by `encode_block_text`. Neither is owed. The gap is narrower and sharper
than the handoff described, and it is entirely about *which file*.

---

# Local-only mode governs this block

Decision `0019`. Nothing pushes. `scripts/close-block.ps1 -BlockId P2-E` runs its `LOCAL-ONLY`
path: preflight, evidence, tick, one commit. No ledger entry, no CI watch. Run `-WhatIf` first
and read the **mode line**; halt if it prints `PUSH` or `HALT` when you expected `LOCAL-ONLY`.

# Model routing

`V1_SLICE_MASTER_PLAN.md:1048` marks this row size **M**. §11.2 at `:900` routes **L1 ingest →
Opus**. On a plain reading this row routes to **Opus**, and unlike `P2-D` (an L3 row that
routed to Sonnet on the same table) there is no tension to resolve: the strictest lane and the
safety-critical surface agree. §11.2 still routes **no `PLAN` row**, which is what
brief-authoring is; that gap is unfixed and remains a standing candidate. Raise routing at the
gate anyway — the operator has chosen to stay on the authoring session's model at every recent
gate, and that is a cost decision, not a technical one.

# Lane L1 — single writer, and it means this block

`CLAUDE.md` defines lane L1 as `backend/app/graph/**` and `backend/app/routes/ingest.py`. This
block **reads** the graph store and writes neither. But the row is labelled L1, and the reason
is the one that matters: **no skill or subagent fan-out may write here.** `/do` may not fan out
into L1. `/make-plan` fans out by design. `/pathfinder` is audit-only. One serial session, one
writer, start to finish. Reads may fan out; writes may not.

`frontend/**` is frozen (`0018`). No line of this block goes near it.

# Target files

**Creates:**

- `docs/decisions/0033-*.md` — the record all three questions require. **Next free number is
  `0033`** (`docs/decisions/` runs `0001`–`0032`, 32 files; re-derive). Commit it **before** the
  code it governs, as `0031` was at `b2746e2` and `0032` was at `2ce21fb`.
- `backend/app/apply.py` — the bridge. Top-level module, matching the flat house shape
  (`executor.py`, `jobs.py`, `errors.py`, `auth.py`); named for `BLUEPRINT_V2_4.md` §10's apply
  gate, which is the surface it belongs to and where `P2-F`'s diff producer will most naturally
  join it. Name and placement are decidable in flight (§6.4 item 1).
- `backend/tests/test_apply_bridge.py` — the block's tests. Name follows
  `test_structured_output.py` / `test_generate_route.py`.
- **Possibly one fixture container** under `testdata/st/`, only for the ambiguity case (exit
  criterion 2): two containers carrying the same member path is a state the 45-file corpus and
  the 4-file `testdata/st/` set do not currently contain, and it is the refusal most likely to
  be believed without proof.

**Modifies:**

- Nothing else, if the questions land on their recommended options. Every other change below is
  conditional and named so that an unexpected staged path is a halt, not a shrug.
- `contracts/openapi.json` and `contracts/schemas/*.json` — **only if Q3 lands on (b)**, and
  then the record comes first. `test_envelope_freeze.py` pins the declared path set; adding a
  path is a frozen-envelope change.
- `backend/app/routes/generate.py` — **only if Q3 lands on (b)**. `P2-D`'s file, closed.

**Explicitly out of scope and unmodified:**

- `backend/app/parsers/serializer_twincat.py`, `twincat_unwrap.py`, `line_map.py` — the
  apply/serialization gate itself and the frozen symbols it consumes. **Read them, never edit
  them.** This block is a *caller*. If the bridge appears to need a change inside any of the
  three — including a bytes-taking entry point to `unwrap` (fact 14) — that is a halt, not a
  convenience.
- `backend/app/graph/**` and `backend/app/routes/ingest.py` — lane L1's write surface. This
  block needs **no new public method on `store.py`** (facts 6 and 7 establish that the two reads
  it needs already exist). Adding one requires this brief to name the identifier
  (`run-block` §5) and it does not, deliberately.
- `backend/app/llm/structured.py` and `backend/prompts/generate_st.md` — `P2-C`'s and `P2-D`'s.
  `CodeEdit` and `GeneratedCode` are frozen (fact 5). Only Q1 option (c) would touch them, and
  it is the option this brief recommends against.
- `backend/app/context/sources.py` — `resolve_readable_source` is **reused, not rewritten**
  (fact 10). Do not write a second containment check anywhere in this block.
- `backend/app/mock_llm.py` — `0029` decision 4 forbids reaching for it.
- `frontend/**` (frozen, `0018`).

---

# Facts this brief already resolved — do not re-derive

Derived at `6705124`. Re-confirm the four the decisions turn on (4, 12, 19, 20) per
`run-block` §1.4; take the rest as read.

1. **The key needs no conversion.** `EditKey = tuple[str, BlockKind]`
   (`serializer_twincat.py:78`) and `LineMapBlock.key` (`line_map.py:125-128`) is
   `(member_path.casefold(), block_kind)`. `CodeEdit` carries `member_path: str` and
   `block_kind: BlockKind` (`structured.py:242-243`) — the same two components, already the
   right types. `0031` decision 1 froze that on purpose.

2. **Case-insensitive matching is already solved — the handoff is wrong about this.**
   `_fold_edits` (`serializer_twincat.py:220-231`) case-folds every incoming key and refuses a
   post-fold collision with `AmbiguousEditError`. `rewrap`'s docstring states the caller "may
   pass either casing". `test_serializer_twincat.py:373` passes `"FB_PUMP.Run"` against a
   `fb_pump.run` block and it matches; `:429-433` pins the collision refusal. `LineMap.resolve`
   is case-insensitive too (`test_line_map.py:111`). **Do not build a case-folding layer.**

3. **Text→bytes is already solved.** `encode_block_text(text, block)`
   (`serializer_twincat.py:353-376`) normalizes CRLF/CR/LF to `block.line_ending.sequence` and
   refuses non-ASCII. `CodeEdit.code` is already ASCII-validated at `structured.py:261-285`,
   and that validator also rejects NUL and `]]>` — the same three things `_check_replacement`
   refuses. **But the bare `<` / `&` rule is deliberately not pre-checked** (`structured.py:255-260`:
   `cdata_wrapped` is not knowable at validation time, and both characters are legitimate ST).
   A non-CDATA block plus ST containing `<` is therefore the **one live `UnsafeReplacementError`
   path** in this block and it needs its own test.

4. **The real gap is the file, and it is total.** `CodeEdit` carries `member_path`,
   `block_kind`, `code`, `rationale` — **no file**. `GeneratedCode` carries `schema_version`,
   `summary`, `edits`, `warnings` (`structured.py:288-302`) — **no project and no file**.
   `backend/prompts/generate_st.md:70-71` tells the model to name "the POU or member whose
   block you are replacing, exactly as it appears in the project" and never asks for a path.
   `rewrap_file(path, edits)` requires a path. **Nothing maps a member path to a container
   file.** This is the block's core and it is Q1.

5. **Both answer models are frozen and closed.** `CodeEdit` and `GeneratedCode` are
   `extra="forbid", frozen=True`; `GeneratedCode` is one of the 17 schemas in
   `contracts/openapi.json`'s components; `0031` decision 1 froze the shape and reserved
   `alternatives` at the top level. Adding a `file` field is a contract change **and** a
   prompt-template change on `P2-C`'s surface.

6. **The store already persists line maps and exposes them read-only.**
   `store.line_map_for(path) -> LineMap | None` (`store.py:1201-1219`) reads
   `files.line_map_json` and canonicalizes `path` before the lookup. **Existing public read; no
   new store method needed.**

7. **The store can enumerate a project's containers without a new method.**
   `GraphQuery(projects=(p,), kinds=(NodeKind.FILE,), limit=...)` returns one `GraphNode` per
   indexed file, each carrying `.file` — `st_parser.py:505` mints the FILE node, and
   `store.py:1103-1119` shows the `domain` / `kind` / `project` / `file` / `name` clauses.
   `DEFAULT_QUERY_LIMIT = 200`, `MAX_QUERY_LIMIT = 5000`, and `GraphResult.truncated` reports a
   capped read honestly — **a truncated enumeration must refuse, not silently miss a file.**

8. **`GraphNode` does not carry the member path.** For a member node `name` is the *display*
   name — the last dotted segment for a method or action, and `member_path.split(".", 1)[1]`
   for a property accessor (`st_parser.py:730-740`). `qualified_name` is an **input to
   `derive_node_id`** only (`models.py:153-184`) and is stored in no column. Resolving through
   `GraphQuery.name` is therefore lossy and ambiguous; resolving through the persisted **line
   maps** matches on the authoritative key the serializer itself uses.

9. **`derive_node_id` is pure and deterministic** (`models.py:153-184`). Given kind, domain,
   project, file and member path it reproduces a node id exactly. Useful to *confirm* a
   resolution; useless to *find* a file, because the file is an input.

10. **The read boundary is built and is safety-critical.**
    `resolve_readable_source(node_file, projects_root)` (`context/sources.py:91-145`, `0030`
    decision 1) resolves a stored repository-relative path to an absolute one and refuses
    anything escaping `projects_root`; `resolve_projects_root()` is `graph/project_walk.py:77`.
    **Reuse it.**

11. **`store._check_repository_relative` does not establish containment** — `store.py:311-325`
    refuses a leading `/`, a backslash and a drive letter, but **not `..`**. That is exactly why
    fact 10's guard sits at the moment of opening, and the same reasoning binds this block.

12. **The serializer never writes, and the apply layer it names does not exist.** Its docstring
    (`serializer_twincat.py:44-48`) puts the atomic temp-file-plus-replace, the path-traversal
    guard and the user confirmation in "the apply layer (a separate §15.1 row)". A `sandbox`
    grep over `backend/` hits only `prompts/generate_st.md` and two test files;
    `os.replace|NamedTemporaryFile|write_bytes|\.rename\(` over `backend/app` hits exactly one
    line, `llm/credentials.py:204`. **There is no write path in this product.**

13. **The blueprint specifies both the landing place and the round-trip proof.**
    `BLUEPRINT_V2_4.md:157`: "Generated code lands in a sandbox workspace under the data dir",
    applied to the user's repository only through the diff viewer with explicit confirmation,
    "and passes a syntax gate first (parser round-trip...)". `:158`: the surgical write-back
    "then re-runs the unwrap parser on the result to prove the round trip is lossless".
    `V1_SLICE_MASTER_PLAN.md:86-87` puts the §10 apply gate **IN** v1.0.

14. **`unwrap` takes a `Path`, not bytes** (`twincat_unwrap.py:212-220`), and there is no bytes
    entry point. The blueprint's round-trip proof therefore needs the rewrapped bytes to exist
    as a file. That is an argument *inside* Q2 — **not** a reason to add an entry point to a
    safety-critical parser.

15. **The Production Safety Interlock does not bind this block.** `BLUEPRINT_V2_4.md:147`
    scopes it to *simulation endpoints* — ADS/OPC-UA writes to allowlisted SITL targets,
    Milestone 4. It is on `run-block` §5's list, but it governs controller writes, not file
    writes. **Do not build an allowlist here.**

16. **The apply/serialization gate *is* on the list, and this whole block is inside it**
    (`run-block` §5; `BLUEPRINT_V2_4.md:231`). Every question below halts and takes a record
    however reversible it looks (`0020` Decision 6).

17. **`rewrap` is all-or-nothing per container and never drops an edit.** Unmatched keys raise
    `UnknownBlockError` after the forward pass — "Never ignored: silently dropping an edit is a
    lost user change" (`:113-117`). A map that does not describe the bytes raises
    `StaleLineMapError` (`:104-110`), so **a container edited on disk since ingest refuses
    rather than overwrites**. That is a safety property this block inherits for free and must
    assert rather than assume.

18. **`rewrap_file` re-unwraps and re-checks, but takes already-encoded bytes.** It reads the
    path, unwraps, refuses a non-`STRUCTURED` stage (`DegradedContainerError`) and a block-less
    container (`NoBlocksError`), then delegates (`:318-350`). Encoding needs
    `block.line_ending`, which comes from the line map — so a caller using `encode_block_text`
    must obtain the blocks first, and calling `rewrap_file` afterwards unwraps a **second**
    time. `unwrap()` once, then `rewrap(original=..., line_map=..., edits=...)`, is one read
    and one parse — but then **those two `rewrap_file` checks must be performed explicitly by
    this block** rather than quietly lost. Losing them is the most likely silent defect here.

19. **No `/apply` path and no diff path exist.** `contracts/openapi.json` declares 16 paths:
    `/health`, `/settings`, `/ingest`, `/graph/query`, `/graph/subgraph`, `/context/preview`,
    `/generate`, `/generate/{job_id}/result`, `/verify`, `/repair`, `/sitl/deploy`, `/sitl/run`,
    `/shutdown`, `/jobs/dummy`, `/jobs/{id}`, `/jobs/{id}/cancel`. **None applies a change or
    returns a diff.** `P3-C` (`:1060`) is scoped as an "Apply button" with nothing to call. This
    is Q3.

20. **The generation's scope is not recoverable from the frozen `Job` envelope.** The `jobs`
    table has a `payload_json` column written at creation (`jobs.py:206-209`), but `JobModel`
    (`:45-56`) exposes `id`, `type`, `state`, `progress`, `phase_text`, `created_at`,
    `updated_at`, `result_ref`, `error` — **no payload**. So `GenerateRequest.project` sits on
    disk and is reachable through no public surface. **Whatever calls this bridge must be told
    the project.** Reading `payload_json` is a new read on a durable surface and is a halt, not
    a shortcut.

21. **The fixtures already prove the property this block must reproduce.**
    `test_serializer_twincat.py:51-75` establishes `testdata/st/FB_Pump.TcPOU`,
    `GVL_Constants.TcGVL`, `Pragmas_DirectAddress.TcPOU`, `ST_Status.TcDUT` and
    `testdata/malformed/Truncated.TcPOU`; a `GUID_RE` of `Id="{...}"`; a one-line edit anchor
    (`SUPER^.Init();`) asserted unique; and the five block keys including a property accessor
    (`fb_pump.speed.get`). The real corpus is `testdata/project/PlantLine/PlantLine_PLC/` —
    **45 containers** (32 `.TcPOU`, 8 `.TcDUT`, 5 `.TcGVL`). Use `testdata/st/` for the unit
    proofs and an indexed subset for the resolution proofs; do not re-invent either.

22. **Repo state at authoring.** HEAD `6705124`, tree clean, `ahead 101`, `origin/main`
    `6481bf6`, `board.ps1 -Check` PASS at 45 rows, `pytest --collect-only -q` = **635**,
    decisions `0001`–`0032`, evidence directory 53 tracked files, known-partial allowlist empty.
    Stale the moment the next commit lands — re-derive.

---

# The three questions

Put all three in one interruption. Record every answer **verbatim** in the evidence file before
acting on it, including an answer that asks for something no option offered — `0030` set that
precedent and `0031` and `0032` followed it. Plain language, real-world consequences, no file
paths or symbol names in the option text.

## Q1 — which file does a generated edit belong to? (SAFETY-CRITICAL; the block's core)

The assistant names the block it is changing — "the `Run` method of `FB_Pump`" — and never
names a file (fact 4). Something must work that out before a byte is written, and getting it
wrong means editing the wrong file.

**(a) Work it out from what was already indexed.** List the project's containers from the
graph store, load each one's stored line map, and match the assistant's member name and block
kind against the same key the serializer uses. Exactly one match wins; zero refuses; two or
more refuses as ambiguous. Uses only reads that already exist (facts 6, 7), matches on the
authoritative key rather than a display name (fact 8), and the definitive re-check still
happens when the file is opened. Costs one stored-map load per container in the project (45
today). *Recommended.*

**(b) The caller names the file.** The bridge is told which file each edit targets. Simplest
and fastest — but nothing upstream has the file either (facts 4, 20), so this relocates the gap
to `P2-F` and `P3-C` and eventually invites a value chosen elsewhere into a write, which is a
path-guard surface.

**(c) The assistant names the file.** Add a file field to the answer shape and ask for it in
the prompt. Contract change to a frozen model plus `P2-C`'s template (fact 5), and it lets a
path the model invented reach the apply gate — precisely the failure `resolve_readable_source`
exists to stop, now with a value influenced by untrusted repository content.

## Q2 — where does the changed file go, and does this block write anything at all? (real-world consequences)

Nothing proposed here touches the engineer's actual project files. The question is whether the
proposed result is kept anywhere, and it decides whether the blueprint's own round-trip proof
can even run (fact 14).

**(a) Nothing is written; the new content is returned in memory.** Smallest block, and the
plan's exit proof is still met by test. But `BLUEPRINT_V2_4.md:158` requires re-running the
unwrap parser on the result to prove the round trip is lossless, and that parser reads a file
(fact 14) — so the proof would be skipped, faked, or smuggled through a temporary file with no
record. `P2-F` also gets nothing durable to diff.

**(b) Write into a working folder under the tool's own data directory, never the engineer's
project.** Matches `BLUEPRINT_V2_4.md:157` literally, makes the round-trip proof a real parse
of a real file, and hands `P2-F` a durable artifact to diff. Costs disk under the data
directory and needs a cleanup story that no row currently owns. *Recommended.*

**(c) Write the engineer's file directly.** Contradicts `BLUEPRINT_V2_4.md:157` ("No silent
codebase writes") and `:159` ("User-gated actions"). Named only so the record can show it was
considered and rejected.

## Q3 — the journey's last step has no owner (plan-versus-reality contradiction)

The journey ends with Apply writing the `.TcPOU` (`V1_SLICE_MASTER_PLAN.md:64-69`), §2.2 puts
the apply gate in v1.0 (`:86-87`), and `P3-C` has an Apply *button* (`:1060`) — but the frozen
contract has **no endpoint that applies anything** (fact 19), no write path exists anywhere in
the product (fact 12), and no row owns building one. Which of these is true changes this
block's size.

**(a) This block stops at producing the reviewed result; the missing step becomes a new board
row before the UI block.** Keeps the block the size the plan says (M), and keeps a
safety-critical write inside a block whose brief was written for it rather than bolted onto
one that was not. *Recommended.*

**(b) This block owns the apply step too** — a new public endpoint, a frozen-envelope change, a
confirmation mechanism, an atomic write. Doubles the most under-estimated block in the plan and
puts a new HTTP surface inside it.

**(c) The last step is descoped for v1.0** — the tool shows the finished file and the engineer
copies it into place themselves. A deliberate blueprint deviation; it takes its own record
either way.

---

# Determined by the records — carry into `0033`, do not re-litigate and do not put to the operator

These were settled by reading the records rather than asked, which is the outcome the halt rule
is meant to produce (the `P2-D` precedent: three questions rather than five). Each is
nonetheless **gate behaviour**, so each belongs in `0033` as a recorded decision — not in the
§6.4 in-flight list.

1. **One unresolvable edit refuses the whole answer.** `UnknownBlockError`'s own docstring —
   "silently dropping an edit is a lost user change" (fact 17) — plus `BLUEPRINT_V2_4.md:157`'s
   "No silent codebase writes" settle it. Resolution failures are **collected and reported
   together**, naming every member that failed and why, and nothing is produced unless every
   edit resolves. "Refuse, never repair", scaled from one container to one answer.
2. **The round-trip proof is mandatory and is this block's** (`BLUEPRINT_V2_4.md:158`, fact 13).
   The produced container must re-unwrap at `DegradationStage.STRUCTURED` and every substituted
   block must still resolve at its key. A failed round trip is a refusal, not a warning.
3. **`resolve_readable_source` is reused, never re-implemented** (facts 10, 11).
4. **No new public method on `store.py`** (facts 6, 7). If one appears necessary, halt —
   `run-block` §5 requires this brief to name the identifier and it deliberately does not.
5. **The stale-map refusal is asserted, not assumed** (fact 17). A container modified on disk
   since ingest must refuse.
6. **Unwrap once, then `rewrap`** — and re-implement the two checks `rewrap_file` would have
   performed (degraded stage, no blocks) explicitly (fact 18).
7. **A truncated container enumeration refuses** rather than silently missing a file (fact 7).

# Decidable in flight (§6.4), with the pin named

Reversible, adds no public contract, and — the narrow test that matters in this block — **does
not change what the gate refuses or accepts.** Decide it, name the test, record it in evidence.

1. **Module name and placement.** `backend/app/apply.py` is this brief's proposal. Pinned by
   the import in the test file.
2. **The names of the bridge's own result and error types** (for example a per-container result
   carrying the file, the original bytes, the new bytes and the substitutions; and refusal
   classes for "no container owns this member" and "more than one does"). These are Python
   types, not HTTP contract. Follow the serializer's `SerializerError` subclass shape so a
   caller can catch one base class. Pinned by the refusal tests.
3. **The test file's name and fixture layout**, following `test_serializer_twincat.py`'s
   repository-relative `monkeypatch.chdir` pattern (fact 21).
4. **Whether the project's container list is cached within a single call.** A pure performance
   choice with no behavioural consequence; pinned by the existing tests staying green.
5. **The wording of every refusal message**, subject to one rule: it must name the member path
   and the block kind, because that is the only vocabulary the user's answer used.

**Not decidable in flight, for the avoidance of doubt:** anything in Q1, Q2 or Q3; anything in
the "Determined by the records" list above; any edit to `serializer_twincat.py`,
`twincat_unwrap.py` or `line_map.py`; any new public method on `backend/app/graph/store.py`; any
change to `CodeEdit`, `GeneratedCode` or `backend/prompts/generate_st.md`; any new HTTP path.

---

# The method

1. **Confirm the preconditions first-hand** (`run-block` §1.4). Facts 4, 12, 19 and 20 are the
   ones the decisions turn on — re-derive those four before writing `0033`. Reality moves
   between sessions and this brief is only as good as the commit it was written at.
2. **Put the three questions** in one interruption, in their ready-to-ask form above. Record
   answers verbatim before acting on them.
3. **Write `docs/decisions/0033-*.md` and commit it before any code it governs** — the
   `b2746e2` / `2ce21fb` precedent, and what makes the record a decision rather than a
   description. It must carry the three answers, the seven determined-by-the-records items, and
   a "Not decided here" list.
4. **Then build, narrowest first**, and test-first is a genuinely good fit here (`tdd`, subject
   to `run-block` §4 and the L1 single-writer rule): resolution is a pure transformation with a
   real producer on one side and a tested consumer on the other.
   1. Resolution alone, against an indexed store: one member → one file; unknown → refuse;
      ambiguous → refuse; truncated enumeration → refuse.
   2. Encoding and key assembly: a validated `GeneratedCode` → `Mapping[EditKey, bytes]`.
   3. `rewrap` through to bytes, with the two `rewrap_file` checks restored (fact 18).
   4. The round-trip proof.
   5. Whatever Q2 chose for the landing place.
   6. The refusal paths: stale map, non-CDATA `<`, degraded container, block-less container.
5. **Do not build a diff producer.** Exit criterion 4 needs a *one-hunk* assertion, and
   `difflib.unified_diff` **inside the test** satisfies it. The diff endpoint is `P2-F`. If you
   find yourself adding a diff function to `backend/app/`, that is the scope rule firing.

# Execution steps

1. Open the session on `run-block`; restate the goal; take the operator's yes.
2. Re-derive facts 4, 12, 19, 20 and the repo state in fact 22.
3. Ask the three questions. Record answers verbatim.
4. Author and commit `0033`.
5. Implement, narrowest first, per The method.
6. Scoped test run to a file, tail into context. Never let a 635-test run's stdout into the
   transcript.
7. `powershell.exe -ExecutionPolicy Bypass -File .\scripts\preflight.ps1` — nine gates, exit 0.
   `ruff` and `mypy` cover `backend/` **including tests**: run `mypy backend/`, never
   `mypy backend/app`. Two targeted fix attempts maximum, then halt. Never weaken a gate.
8. Run the gate-weakening sweep over **untracked files by name as well as the diff** —
   `git diff HEAD` does not show untracked files, and the block's brand-new test file is exactly
   where a `# type: ignore` or an `xfail` lives. `git add -A` then `git diff --cached` is the
   reliable form.
9. Assemble the evidence file in Python; parts read as `utf-8-sig`, output UTF-8 LF no BOM,
   assert 0 non-ASCII and 0 CR, read back and compare. **Never author a `## CLOSE STANZA`
   header** — `close-block.ps1` writes its own (`DEF-25`).
10. Commit the evidence file **before** `close-block.ps1`, which halts on a dirty tree. Take the
    extra commit; never amend.
11. `close-block.ps1 -BlockId P2-E -WhatIf` first, read the mode line, then run it detached with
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
  `line_map.py` — **including adding a bytes entry point to `unwrap`**; a need to change
  `CodeEdit`, `GeneratedCode` or the prompt template; a need to read `jobs.payload_json`; a Q3
  answer that requires a new HTTP path without a record written first; or any discovery that
  contradicts facts 4, 6, 7 or 17, since Q1 and the determined items rest on them.
- **`P2-F`'s work is not this block's.** A diff producer in `backend/app/` is out of scope even
  if everything needed is already in hand.
- **The engineer's project files are never written by this block** under any answer to Q2 short
  of an explicit operator instruction recorded verbatim — and even then, `0033` is written
  first.
- A captured failure is acceptable evidence; a fabricated pass is not. If something cannot run,
  write `BLOCKED: <reason>`.
- The Stop hook will block **once**, correctly, between committing the evidence file and
  `close-block.ps1` ticking the row — the board is in reverse-drift in that window. It is the
  system working, not a defect.

# Repo state at authoring time (2026-08-14, `6705124`)

Tree clean, `ahead 101`, `origin/main` `6481bf6`. `board.ps1 -Check` PASS at 45 rows.
`pytest --collect-only -q` = 635. Evidence directory 53 tracked files. Decisions `0001`–`0032`;
next free `0033`. Known-partial allowlist empty. Re-derive all of it; these are stale the moment
the next commit lands.

**Brief authored without `/make-plan`.** That skill is `run-block` §4's sanctioned route for a
`spec:-` row, but it fans out subagents and the operator declined helper agents at this
session's gate — the seventh consecutive refusal, and here it is also the **L1 single-writer
rule**, which forbids a fan-out writer in this lane regardless of the answer. Its Phase 0
documentation discovery was performed by hand instead, as it was for `P2-A` through `P2-D`. The
binding constraint — that the output is a **file** here plus the `PROGRESS.md` row — is
satisfied.

# Exit criteria

1. Every edit in a validated `GeneratedCode` resolves to exactly one container, **or the whole
   answer is refused** with a message naming every member that failed and why. Both pinned.
2. Two containers carrying the same member path refuse as **ambiguous**, pinned by a fixture
   that actually contains that state (fact 21 — the current fixtures do not).
3. A one-edit answer against `testdata/st/FB_Pump.TcPOU` produces bytes whose
   `unchanged_segments()` are **positionally identical** to the original's, and whose `Id="{...}"`
   GUID text is present unchanged — the byte-faithfulness proof asserted **as bytes**, not as a
   line count.
4. **The plan's own exit proof, which is the Phase-2 gate** (`V1_SLICE_MASTER_PLAN.md:1051-1052`):
   a scripted test with no UI drives a schema-valid `GeneratedCode` through the bridge and
   asserts a **one-hunk** unified diff against the original — the diff computed in-test with
   `difflib`, because the diff *producer* is `P2-F`.
5. The blueprint's round-trip proof (`BLUEPRINT_V2_4.md:158`): the produced container
   re-unwraps at `DegradationStage.STRUCTURED` and every substituted block still resolves at its
   key. Pinned.
6. A container changed on disk since ingest **refuses** rather than overwriting (fact 17).
   Asserted, not assumed.
7. A non-CDATA block plus ST containing `<` refuses with `UnsafeReplacementError` (fact 3) — the
   one live refusal path the `CodeEdit` validator does not pre-empt.
8. A degraded container and a block-less container each refuse (fact 18) — the two checks
   `rewrap_file` would have made and this block must make itself.
9. Path containment holds: an edit resolving to a stored path that escapes the projects root is
   refused **through `resolve_readable_source`**, pinned, with no second containment check
   written anywhere in this block.
10. Whatever Q2 chose is pinned. If a working folder was chosen, a test asserts the file lands
    under the data directory and **not** under the projects root.
11. The staged set at close contains **no** change to `backend/app/graph/**`,
    `serializer_twincat.py`, `twincat_unwrap.py`, `line_map.py`, `structured.py` or
    `backend/prompts/**`, asserted by derivation and not from memory.
12. `docs/decisions/0033-*.md` is committed **before** the code it governs, and records the three
    answers verbatim plus the seven determined-by-the-records items.
13. Preflight nine gates exit 0; `board.ps1 -Check` PASS before and after; no gate weakened.

# What this block explicitly does not close

Named here so the closure report does not have to rediscover them:

- The **apply step itself** — writing a reviewed change into the engineer's project — unless Q3
  lands on (b). Under (a) it is owed a new row.
- The **unified-diff producer** (`P2-F`).
- **Cleanup of anything this block writes** under Q2 option (b). No row owns a retention policy
  for the data directory.
- The **`/jobs/{id}` versus `/jobs/{job_id}` openapi drift**, unless Q3 lands on (b) and touches
  those paths.
- The standing candidate list in the closure handoff, none of which this block adopts.
