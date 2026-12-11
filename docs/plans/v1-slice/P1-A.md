# Block

**P1-A — Amend the engine resolution contract (0016): the alias-capture read and the
builder-warning channel.** Lane `PLAN` · dep `P0-P` (done) · board row proof field
currently `file:docs/decisions/0016-engine-resolution-contract.md` (see "Close
mechanics" below — the close script will rewrite it; that is predicted, not a
deviation).

Authorized by the `PROGRESS.md` row promoted at the Phase 1 opening. The row's own
words: "**Amend 0016** — the two items it leaves undetermined. Recommended: authorise a
read-only `store.aliases_for_file()` (idx_aliases_node already indexes it) and have the
builder RETURN warnings in a BuildResult the ingest caller persists. Probe first."

**Scope:** author one new decision record (`0024`) that determines the two items 0016
left undetermined; append one scoped addendum to `docs/plans/w5/W5-F-builder-identity.md`
(P1-C's spec) so the amendment is implementable downstream; run three small probes
first. **No code changes.** This block edits no file under `backend/**`, `contracts/**`,
`scripts/**`, or `frontend/**`, and it does not edit any existing decision record —
including 0016 itself (see "Amendment vehicle").

**Not OBSERVED-designated** (run-block §6): this block is not hardware-gated and not
UI-observed. No hand-written `OBSERVED:` line is permitted in its evidence.

Durable rules this brief operates under — read, do not restate: `CLAUDE.md` (halt bar,
evidence integrity, platform facts, context economy), `.claude/skills/run-block/SKILL.md`
(procedure, §5 identifier-naming, §7 halt form), decision `0019` (local-only closes).

# Local-only mode governs this block

Per `0019`: "when the marker is present, it runs preflight, writes evidence stating
plainly that no CI run occurred, ticks the row, and commits once. No ledger entry
opens, because nothing is being pushed for the ledger to track" [0019:105-108]. Nothing
in this block pushes. The session ends with a clean tree and a larger `ahead` count;
do not present that count as a target.

# Model routing

`V1_SLICE_MASTER_PLAN.md` §11.2 has no `PLAN`-lane row. Nearest authorities: decision
records have been authored on Opus-class models (0016's own header: "Model: Opus 5
(1M)"), and §11.2 routes probes to Haiku ("a probe is 3–5% the cost of a block…
always probe before a block whose brief contains an unverified assumption",
§11.2/§11.3 rule 6). Run the session on the operator's frontier model; delegate
"where is X" lookups to cheap read-only subagents.

# Target files

| Path | Access |
|---|---|
| `docs/decisions/0024-engine-amendments-alias-read-and-warning-channel.md` | **create** (final slug may vary; `0024-` prefix fixed unless B0.5 fails) |
| `docs/plans/w5/W5-F-builder-identity.md` | **append one addendum section only** |
| `docs/verification/evidence/m2-p1a-close.txt` | machine-written probe transcripts + close stanza |
| `PROGRESS.md` | **`close-block.ps1` only** (tick + proof rewrite); no hand edits |
| `%TEMP%` probe scripts | outside the repo; deleted after capture (0015 Q11 / 0016 discipline) |

**Write-forbidden for this entire session: everything else.** Editing `backend/**`,
`contracts/**`, `scripts/**`, `frontend/**`, or any `docs/decisions/0001`–`0023` file is
a halt condition.

# Context gathering (for the executing session)

Read in this order, nothing whole that has an offset listed:

1. This brief, fully.
2. `docs/decisions/0016-engine-resolution-contract.md` — fully (517 lines). It is the
   document being amended; Q1, Q5, Q9, Q11 and "Not changed" are the seams.
3. `backend/app/graph/schema.py` lines 150–295 (aliases DDL 158-168, ingest_warnings
   DDL 183-194, `INDEX_PURPOSE` 213-250, indices 252-290).
4. `backend/app/parsers/base.py` lines 30–135 (`WARN_CODE_PATTERN` 37, "Parsers may add
   codes" 35-36, `ParserWarning` 97-114, `ParserResult.warnings` 132, and the
   `DegradationStage` definition wherever it sits in that range).
5. `backend/app/graph/store.py` — grep first, read around hits only:
   `Select-String -Path backend\app\graph\store.py -Pattern '^    def (index_file|upsert_alias|lookup_by_alias|line_map_for|delete_file_rows)|_reader_connection|_execute_warning_inserts'`
   then ±25 lines per hit.
6. `docs/plans/w5/W5-F-builder-identity.md` lines 73–84 (write-forbidden list and the
   store.py halt condition) and 186–238 (Tasks 3–4) — the addendum's anchor points.

# Facts this brief already resolved — do not re-derive

Verified 2026-08-12 by four read-only discovery agents; line numbers are cited for
navigation and must be re-checked only if quoted verbatim into 0024.

1. **The store cannot enumerate a file's aliases.** Exactly three occurrences of
   `aliases` in `store.py`: a docstring (824), the `upsert_alias` INSERT (916), and
   `lookup_by_alias`'s point SELECT `WHERE alias_normalized = ? AND domain = ?` (1205).
   No SQL joins `aliases` to `nodes`. Capture-by-file is a genuinely new read shape.
2. **The indices for it exist:** `idx_nodes_file ON nodes (file)` (schema.py:262-263)
   and `idx_aliases_node ON aliases (node_id)` (287-288), the latter's documented
   purpose being "reverse alias lookup (which aliases point at this node)" (246-249).
3. **`ingest_warnings` has exactly one writer:** `_execute_warning_inserts`
   (store.py:654-683), called only inside `index_file`'s per-file `BEGIN IMMEDIATE`
   transaction (718-761), fed only by `ParserResult.warnings`, after a
   `DELETE FROM ingest_warnings WHERE file = ?` (743). Phase-2 builder warnings
   therefore have **no write path today**, and any warnings appended for a file are
   wiped by that file's next re-index — regenerate-per-ingest lifecycle.
4. **Criteria 2/6 count warnings from that table.** schema.py:179-181: "acceptance
   criteria 2 and 6 are proven by *querying* these rows. A warning that exists only in
   a log file cannot be asserted." A builder warning that never reaches the table
   cannot be counted.
5. **No `warnings` field exists anywhere in `contracts/`** (case-insensitive grep, zero
   hits), and `Job.schema.json` is `additionalProperties:false`. Putting warnings on
   the job envelope is a **contract change** — P1-B/P1-E territory, not P1-A's.
6. **`BuildResult` does not exist** anywhere in `backend/` (grep, zero hits). Green
   field; `builder.py` itself is a P1-C deliverable, not a frozen surface.
7. **`ParserWarning`** (base.py:97-114): `code` (must match
   `WARN_CODE_PATTERN = r"^WARN_[A-Z0-9_]+$"`), `message`, `file`, `span: Span | None`,
   `stage: DegradationStage`, `extra="forbid"`. `ingest_warnings.stage` is `NOT NULL`.
   Whether `DegradationStage` has a member that honestly describes a *builder* event is
   **unknown — probe 2's question**. `DegradationStage` sits in `parsers/base.py`,
   which 0010 freezes; adding a member would be a frozen-enum change 0024 would have to
   lift explicitly.
8. **The amendment convention is "new record; never back-edit."** 0016 amends 0012 and
   0015 "in writing" [0016:495-501], yet a grep for `0016` in both files returns zero
   hits. Same shape: 0020 supersedes 0008 in part; 0017/0018 override the blueprint;
   none edits its target. 0010 itself contains **no** amendment procedure (full read +
   grep); the nearest protocol is 0016:443-446 (schema changes "must amend `0010` in
   writing" — via a record, per the convention).
9. **Close mechanics for this row.** `close-block.ps1` has no `file:` proof branch:
   `Get-EvidenceFileName` matches `proof:ev:` only (79-87) and falls through to the
   invented default `m2-p1a-close.txt`; the tick then rewrites the proof field
   unconditionally to `ev:m2-p1a-close.txt@<local sha>` (104-115, 345-346). `board.ps1
   -Check`'s `file:` branch validates existence only (474-479) and reverse-drift keys
   on `ev:` proofs only (517), so pre-close probe transcripts in `m2-p1a-close.txt`
   fire nothing. P0-F is the precedent for the rewrite being accepted.
10. **W5-F's brief (P1-C's spec) cannot legally implement this amendment today.** It
    names no `aliases_for_file`, no `BuildResult`, no warnings collection (zero grep
    hits); its store surface is the six-method grep at its lines 122-123; and its line
    82 makes editing `store.py` a **halt condition**. Without B4's addendum, P1-C halts
    at run-block §5 ("any edit adding a new public method to
    `backend/app/graph/store.py` requires the current block's brief to name that
    identifier") — correctly, and uselessly.
11. **`created_at` fidelity limitation.** `upsert_alias`'s `ON CONFLICT` clause
    preserves `created_at` (store.py:916-923), but Q5's re-point runs *after* the
    cascade already deleted the alias row, so re-point is a fresh INSERT with a fresh
    `created_at`, and the frozen `upsert_alias` signature accepts no timestamp. The
    original creation time of every re-pointed alias is lost. 0024 must record this as
    a deliberate, named limitation (or the operator must accept a heavier lift; the
    recommendation is: record it).
12. **`/ingest` today** creates a bare queued job and discards its payload
    (routes/ingest.py:10-14); no `task_name` is set, so the executor can never claim it
    (executor.py:565); "ingest is W7's" (executor.py:20). The "ingest caller" 0024
    names is **P1-F's future code** — 0024 defines the seam it must honor, and nothing
    in P1-A touches it.

# The two undetermined items, precisely

**Item 1 — Q5's capture step has no authorized mechanism.** 0016 Q5 decides: "the
builder captures that file's alias rows (`alias`, `domain`, `node_id`, `source`)"
before phase 1 deletes the file's nodes. 0016 Q1 decides: "**No new store method is
added**," and its "Not changed" section enumerates a nine-method surface. Fact 1 shows
no member of that surface can enumerate a file's alias rows — `lookup_by_alias`
requires already knowing the alias text. The decided behaviour is unimplementable
against the surface the same record froze. Undetermined: the capture mechanism.

**Item 2 — Q5/Q9's builder warnings have no channel.** 0016 registers
`WARN_ALIAS_TARGET_MISSING` (Q5) and `WARN_REFERENCE_AMBIGUOUS` (Q9) as ingest
warnings emitted by the *builder* — "the first non-parser producer of an ingest
warning" [0016:240-243]. Facts 3–4 show the only path into `ingest_warnings` is
phase 1's per-file transaction, fed by `ParserResult.warnings`; phase 2 runs strictly
after every phase-1 transaction has closed [0016 Q1]. Undetermined: how a phase-2
warning reaches anything durable — or the caller at all.

# The design

## Amendment vehicle — new record 0024; 0016 is not edited

Per fact 8, the amendment lands as
`docs/decisions/0024-engine-amendments-alias-read-and-warning-channel.md`, which
amends 0016 in writing exactly as 0016 amended 0012/0015: the amended record gets no
in-file note. The board row's "Amend 0016" is satisfied the same way 0016's own
"amends 0012" was. 0024 follows the house header (Date · Status · Wave/Block · Model)
and 0016's structural discipline: probe table up front, per-question decisions with
rejected alternatives, "Not changed" section, disposition summary, evidence pointer.

## Determination 1 — the alias-capture read: `store.aliases_for_file`

0024 must specify, at minimum:

- **The identifier: `aliases_for_file`** — named here to satisfy run-block §5, and to
  be named again in the W5-F addendum (B4) for P1-C's session.
- **Shape (recommended):** `def aliases_for_file(self, path: str) -> list[...]` on
  `GraphStore`. Canonicalize `path` via `normalize_file_path` first (copy
  `line_map_for`'s pattern, store.py:1128-1146); use `_reader_connection`
  (541-569); wrap `sqlite3.Error` in `GraphOperationalError` (copy
  `lookup_by_alias`, 1209-1210). Read-only; no lock, no transaction.
- **SQL shape:** `SELECT a.alias, a.domain, a.node_id, a.source FROM aliases a JOIN
  nodes n ON a.node_id = n.id WHERE n.file = ?` — the four fields are exactly the four
  Q5 names. Probe 1 pins the query plan against the two indices of fact 2.
- **Return container:** decided by 0024. Constraint: `models.py` is frozen and gains
  nothing; precedent for a store-local structure exists (`SchemaCheck` lives in
  `store.py`). Plain tuples are also acceptable; pick one and say why.
- **The lift, stated narrowly:** 0024 amends 0016 Q1's "no new store method" and the
  "Not changed" surface list by **one read-only method**, and correspondingly narrows
  0010's freeze of the `GraphStore` interface [0010:12-15]. Everything else in
  0010/0015/0016 stands. `GRAPH_SCHEMA_VERSION` stays 1; no DDL, no index, no
  `schema.py` edit — `idx_aliases_node` gaining a second consumer is recorded in 0024's
  text, not by editing `INDEX_PURPOSE`.
- **The `created_at` limitation** (fact 11), recorded as deliberate.

## Determination 2 — the warning channel: `BuildResult`, and the sink fork

0024 must specify, at minimum:

- **`BuildResult`:** a builder-owned type in `builder.py` (fact 6 — green field,
  P1-C's file, not frozen), formalizing what Q1 already made the builder return, with
  named fields for at minimum: the nodes, the locally derivable edges, the harvested
  unresolved references, and **`warnings`**.
- **The warning value type:** reuse `ParserWarning` if probe 2 shows `DegradationStage`
  can honestly describe a builder event; `ingest_warnings.stage` is `NOT NULL`
  (fact 7). If no honest member exists, 0024 decides the shape explicitly — the
  options, in rising order of lift: a documented reuse of an existing member with the
  builder meaning recorded; a new `DegradationStage` member (frozen-enum change; 0024
  must lift 0010 for it by name); a builder-local warning type mapped at the sink.
  Do not decide this in flight — it is what probe 2 exists for.
- **The sink — the real fork, operator-gated at B2:**
  - **Option A (recommended, contingent on probes):** 0024 authorizes **one narrow
    store write method** (suggested name `append_warnings`, taking the warning list,
    wrapping the existing `_execute_warning_inserts` row shape in its own
    transaction), called by the ingest caller (P1-F) after phase 2. Grounds: fact 4 —
    criteria 2/6 count warnings by querying `ingest_warnings`; a builder warning that
    never lands there is invisible to the acceptance drill. Lifecycle: fact 3's
    wipe-on-reindex applies to appended rows too (probe 3 pins it) — correct
    regenerate-per-ingest semantics, stated in 0024.
  - **Option B:** warnings ride `BuildResult` to the job layer only and are never
    durable in the graph. Default-rejected in this brief: fact 4 (uncountable) and
    fact 5 (the job envelope has no warnings field and adding one is a frozen-contract
    change owned by P1-B/P1-E).
  - **Why the gate is not optional:** `CLAUDE.md` places the graph store's **write**
    surface in the halt-always class. The sanctioned instrument for changing it is
    precisely a decision record — 0024 — and the B2 gate is that halt being resolved
    in-band with the operator, not skipped. The recommendation above is input to the
    gate, not a license to bypass it.

## Probes (B1) — `%TEMP%`, `.venv\Scripts\python.exe`, deleted after capture

Output captured verbatim into `docs/verification/evidence/m2-p1a-close.txt` §-numbered
sections; header hand-written, everything else machine-written; record exit codes.

1. **Query-plan probe.** Scratch store in `%TEMP%`; index two small synthetic files;
   `upsert_alias` one alias; run Determination 1's SQL under `EXPLAIN QUERY PLAN` and
   capture the plan. **Falsifiable prediction (0016 house style): the plan is
   index-served via the fact-2 indices, not a table scan.** If SQLite chooses
   otherwise, capture what it chose; 0024 cites the observed plan and the
   recommendation stands or falls on the real output — the probe is not massaged.
2. **`DegradationStage` probe.** Import and print every member (name and value).
   Decides the warning-value-type branch above.
3. **Lifecycle probe.** Insert a synthetic `WARN_ALIAS_TARGET_MISSING` row for file
   `F` by raw SQL into the scratch DB; call `index_file` for `F` again; capture that
   the row is gone. Pins the wipe-on-reindex semantics 0024 must state.
4. *(Optional)* **`created_at` probe.** Empirically confirm fact 11's cascade →
   re-insert → fresh timestamp chain if 0024's wording wants an observed value rather
   than the SQL citation.

## The W5-F addendum (B4)

Append to `docs/plans/w5/W5-F-builder-identity.md`, as a dated section titled
"Addendum — P1-A / decision 0024 (2026-08-12)", not touching any existing line:

- Names `aliases_for_file` (and `append_warnings` if Option A is chosen) as the store
  methods P1-C is authorized to add — run-block §5 satisfied for the implementing
  session.
- Narrows the brief's line-82 halt condition accordingly: adding the named method(s)
  to `store.py` is in scope for P1-C; **any other** `store.py`/`schema.py`/`models.py`
  edit remains a halt.
- Names `BuildResult` (fields per 0024) as Task 3's return contract, and the warnings
  handoff as decided at B2.
- Adds the method name(s) to the brief's line 122-123 context-gathering grep pattern.
- One governance line: Task 4's ledger/push/watch steps (4.3–4.5) are governed by
  `0019` while local-only mode holds — close via `close-block.ps1`.

# Execution steps

**B0 — preconditions, each ending in a halt-if.**
0.1 `git status --porcelain` empty. 0.2 `scripts/board.ps1 -Check` exit 0.
0.3 Row `P1-A` is `todo`, dep `P0-P` done, `spec:` names this brief.
0.4 `docs/decisions/0024*` does not exist; highest record is `0023` (else renumber and
record the fact). 0.5 Grep `aliases_for_file|BuildResult|append_warnings` across
`backend/` — still zero hits. 0.6 Re-derive facts 1–3's line anchors if 0024 will
quote them verbatim.

**B1 — probes 1–3 (4 optional).** Capture transcripts + exit codes into the evidence
file as you go. A probe contradicting a fact 0016's own probes pinned is a halt, not a
workaround.

**B2 — operator gate, one question per fork.** Q1: amendment vehicle — new record
0024 (recommended, fact 8) vs. in-place edit of 0016. Q2: warnings sink — Option A
(recommended, contingent on probes 2–3) vs. Option B vs. halt for more design. No
answer, no B3.

**B3 — author 0024.** Per "The design," carrying the probe outputs as its evidence
citations. Commit it (`git commit -F` with a BOM-free message file — Write tool or
`WriteAllText`, per `CLAUDE.md`).

**B4 — the W5-F addendum.** Append, verify by re-reading the tail, commit.

**B5 — evidence assembly.** Finish `m2-p1a-close.txt`: header, probe sections, a
`RESULT` line restating only values already present verbatim in the file.

**B6 — close.** `preflight.ps1` detached with output redirected to a file
(`Start-Process … -Wait -PassThru`, read `.ExitCode` — the 600s trap, `CLAUDE.md`);
then `close-block.ps1 -BlockId P1-A -WhatIf` and **halt unless the mode line says
LOCAL-ONLY**; then the real run. Expect fact 9's behaviour: evidence name
`m2-p1a-close.txt`, proof rewritten to `ev:m2-p1a-close.txt@<sha>` — verify, and treat
the rewrite as correct. Assert the staged set by derivation before the close commit.
End with the run-block §3 closure report.

# Failure protocol

**Max retries:** two targeted attempts per failing gate, then halt (`CLAUDE.md`).
**Halt conditions:** any need for DDL or a schema version bump (0016 Q11: halt, hand
back); any edit to a write-forbidden path; any push; probe output contradicting
0016's probe 1/2 findings; `DegradationStage` yielding no honest option **and** the
operator unavailable; B2 unanswered; `close-block.ps1 -WhatIf` reporting `PUSH` or
`HALT`. On halt: state what is undetermined, which record should have determined it,
what you did not do; set the row `blocked` with the reason; commit nothing
speculative; stop (run-block §7).

# Repo state at authoring time (2026-08-12)

`main` ahead of `origin/main` by 53, working tree clean. Highest decision record:
`0023`. `store.py` public surface: 19 methods, none reading `aliases` beyond the
point lookup. `builder.py` does not exist. Re-derive all of this at B0; trust none of
it from this paragraph.

# Exit criteria

1. `docs/decisions/0024-…` exists and determines **both** items: the named read
   method with its shape, SQL, return container, narrow 0010/0016 lift, and the
   `created_at` limitation; the `BuildResult` contract with its warning value type and
   the B2-chosen sink, including the wipe-on-reindex lifecycle statement.
2. Every identifier a later block may add to a frozen-adjacent surface is **named** in
   0024 and in the W5-F addendum (run-block §5 satisfied for P1-C).
3. Probe transcripts (1–3 at minimum) live in `m2-p1a-close.txt` with exit codes; no
   result recorded from a command that did not run.
4. The W5-F addendum is appended, existing lines untouched.
5. Row ticked by `close-block.ps1` only; proof reads `ev:m2-p1a-close.txt@<sha>`;
   `board.ps1 -Check` exits 0; nothing pushed.
6. P1-C is genuinely unblocked: its spec now names what it must build against.
