# 0140 — `P16-R1`'s gate: a stale unit is left out and named, the store gains one read, and the row moves to the serial lane

- **Status:** accepted
- **Date:** 2026-09-02
- **Block:** `P16-R1`, lane **`L1`** from this record (was `L2`, decision 3) — **authoring
  only.** This session authors this record and `docs/plans/v2/P16-R1.md`, fills the
  row's `spec:` field, restates the row, moves its lane, adds an owner line to `DEF-61`'s
  register entry, and edits nothing executable. **It stages nothing, ticks nothing and
  closes nothing.** Execution runs in a fresh session under `0080` decision 3 — on
  **Opus 5**, by `0134` decision 5, which stands for this row (Context). The block edits
  `backend/app/context/sources.py`, the module that *hosts* the safety-critical path guard
  `resolve_readable_source` (`run-block` §5: path guards; `0030` decision 1), and it does
  **not** edit the guard: the brief forbids that by name and the exit criteria prove it by
  an AST comparison against the base commit. This is the block's gate record; the
  executing session owes an as-applied record (`0141`, in `0139`'s shape) carrying the
  diff, the pins as they fired and the mutation drill.
- **Model:** Fable 5.1 (`claude-fable-5-1`) — checked **first** on entry. `0134`
  decision 5 puts brief authoring on Fable; this is that half.
- **Decided by:** the operator, at this gate, on 2026-09-02, in one round of three
  plain-language questions with costed options and a named recommendation each. **All
  three came back on the recommendation at the first put**: read-only Fable helpers
  review the drafts (decision 1); a unit whose file changed after it was indexed is
  **left out and named** — not sent with a note, not refused (decision 2); the read
  boundary learns the indexed hash through **one new read-only store method**, and the
  row moves to lane `L1` because that method lives in `store.py` (decision 3). One
  further determination was **stated in the gate message rather than put**, with its
  reason, and was not objected to: a unit whose file has **no index row at all** is
  treated as stale, because the store cannot vouch for it (decision 4).
- **Helper agents:** **one, read-only, under the standing ruling `0134` decision 5
  records — and the question was put again anyway, as decision 1.** A read-only review
  Workflow over the two drafts (this record and the brief), every agent requested with
  `model: "fable"`: four reviewers with distinct lenses (the frozen records and the
  lane rule; buildability in one Opus session and the test shapes; the safety-critical
  guard, the read path and the page; every number, fact and rederive), one merge agent,
  and two skeptics per merged finding — **19 agents requested, 19 completed, none
  failed**, 463 tool calls over just under 25 minutes. 38 raw findings merged to 12; the
  top 7 by rank went to the skeptics and **6 survived both** (one refuted by one skeptic
  of two, whose wording nit was taken); the 5 lower-ranked findings were returned
  unverified and **this session verified all five by hand against the repository — all
  five real**, one of them only in part. Every finding that changed a draft is listed in
  the brief's own *What the review changed* section and summarised in *The review*
  below, written after the run and before the commit that carries both files. As at
  `0134`, `0136` and `0138`, the model the agents ran on cannot be read back from the
  tooling, so this record says *requested as Fable*, not *ran on Fable*. It wrote nothing
  in the repository: `git status --porcelain` and a SHA-256 listing of the two drafted
  files were taken before it started and were identical after (two modified board files,
  two untracked drafts, both digests unchanged). Ultracode was **on** for the session and
  authorised nothing by itself; the run of put-and-declined helper answers does not
  advance, because the answer was *yes*.
- **Supersedes / amends:**
  - **Amends `0128` decision 6's row table by re-laning one row** (decision 5 of that
    record opened the row and gave `P16-R2` its lane; the table itself sits under
    decision 6, *"Phase 16, fourteen rows"*). The row as `0128` wrote it, quoted before it
    is amended: *"`| P16-R1 | L2 | P15R-N | DEF-61: compare content_hash at the context
    read boundary; exclude or warn on mismatch |`"*. Decision 3 moves it to **`L1`** for
    the reason `0128` decision 5's prose gave `P16-R2` the same lane: *"It touches
    `backend/app/graph/store.py` and is therefore lane L1, strictly serial, one writer."*
    Nothing else in `0128` moves; `P16-E`'s dependency on this row and `P16-L`'s stand.
  - **Answers the fork the `DEF-61` register entry and `0128` decision 6's row table both
    left open in the same words** — *"exclude or warn on mismatch"*, the register's
    fix-direction sentence (from `P15D-06`, written at `0122` decision 6, which itself
    describes the defect without those words) and the row's text — as **exclude, and say
    so** (decision 2). No earlier record is edited; this one is where the answer lives.
  - **Touches nothing frozen.** The `/context/preview` envelope (`0026` decision 8,
    `additionalProperties: false` at both levels) does not move: the fact of staleness
    rides in the channel `0125` decision 3 already uses for a capped read. No schema, no
    route, no request field, no error code.
  - **Reads through `0030` decision 1 and `0033` decision 6 unchanged**: every open still
    goes through `resolve_readable_source`, and no second containment check is added
    anywhere.
- **Cites:** `0128` decisions 5 and 6, `0122` decision 6, `0125` decision 3, `0032` decision 3,
  `0030` decision 1, `0033` decision 6, `0027` decisions 5 and 7, `0026` decision 8,
  `0015` Q12 and Q13, `0016` Q4, `0043` Q3, `0069` decision 2, `0075` decision 4, `0134`
  decision 5, `0138` decision 2, `0080` decisions 2, 3 and 5, `0085` decisions 2 and 3,
  `0020` decision 6, `0042` decision 3.

---

## Context — measured this session at `61a5724`, not carried from `0122` or `0128`

**The row.** `P16-R1 | todo | L2 | dep:P15R-N | spec:- | proof:- | DEF-61: compare
content_hash at the context read boundary; exclude or warn on mismatch. Owned here rather
than carried in unowned, on 0120 decision 5's principle`. `P15R-N` is `done`; the tree is
clean; local `HEAD` is **two** commits ahead of `origin/main` — `P16-F`'s RC-4 verdict
commit and the supersession of its push-1 ledger entry, both designed to ride out on the
next push. `P16-E` depends on this row deliberately (`0128` decision 5: stale excerpts
would feed the component whose output drives simulator writes), and `P16-L` depends on it
because a registered deferral may not survive into the release it can damage. **The
per-row override to Fable 5 that `0134` decision 5 invites was stated as available in the
gate message and not recommended** — the block does not touch the guard itself — and it
was not taken; Opus 5 stands for this row, and the brief's `model:` line says so.

**The defect, in the code's own words.** `backend/app/context/sources.py` is the read
boundary — *"the only place in `backend/app/context/**` that opens a file, and every open
goes through `resolve_readable_source`"*. `_read_lines` reads the file **as it is now**
(`path.read_text(encoding="utf-8", errors="replace")`, one match) and `_node_text` slices
it by the span recorded **at ingest** (`end = min(len(lines), node.span.end_line)`;
`lines[start - 1 : end]`), so an edit after indexing shifts every span and the slice is
the wrong text — and a file that got shorter yields a silently short chunk, because the
clamp hides the overrun. The string `content_hash` occurs **nowhere** under
`backend/app/context/` (zero matches, exit 1). The store holds the hash that would detect
it: the `files` table carries `content_hash TEXT NOT NULL` per path (`schema.py`),
written by `index_file` from `ParserResult.content_hash`, which `st_parser.parse` computes
as `content_hash_bytes(raw)` over the file's **raw bytes**. `store.py` has exactly three
`FROM files` readers — the delete, `line_map_for`, and `changed_files` — and **none
returns a file's identity to a caller**. `changed_files` has one production caller,
`incremental.py:104`, whose own entry point `files_needing_reparse` has none (the
dormant §6 wiring, candidate `P15A-07`). So the hash the index keeps has never had a
consumer on the read path.

**Who reads through the boundary.** `build_prompt_payload` is, in its own docstring's
words, *"the single place that decides what a model is shown"* (`sources.py:398`, the
docstring citing `0032` decision 3, whose own words are that the preview and the request
share one code path *by construction*); it is called from `routes/context.py`
(the preview and `/context/text`), `routes/generate.py` and `routes/requirements.py` — every
path that puts project code in front of a model or an engineer's eyes, including the
requirements extraction and formalization that `P16-E` will reuse. `build_code_chunks` has
three callers: `sources.py` itself, `backend/tools/measure_project.py`, and
`backend/tests/test_context_node_text.py` (the `DEF-33` pin). `apply.py`, `routes/verify.py`,
`routes/source.py` and `sitl/staging.py` import only `resolve_readable_source` and read
**whole files as they are now**, not span slices — they are not `DEF-61`'s shape and are
untouched.

**The channel that exists.** `ContextSection.excluded` is `array of string` in the
hand-frozen `ContextBundle.schema.json`; `ContextBundle` and `ContextSection` are
`extra="forbid"` and appear in **no** generated-pair tuple (zero matches in
`test_envelope_freeze.py`, exit 1), so a docstring change moves no schema. `0125`
decision 3 already carries prose in that channel: `STORE_CAPPED_MARKER` — in the record's
words *"parenthesized prose, which cannot collide with a real node id"*, and in the
comment beside the constant (`sources.py:52-53`) *"which no real node id can collide with:
ids are `plc:<kind>:<hash>`"* — appended **last**, pinned by
`assert code["excluded"][-1] == STORE_CAPPED_MARKER`. Unreadable ids
are folded in before it (`section.excluded.extend(unreadable)`). Every node id begins with
its domain value (`models.py:184`: `f"{domain.value}:{kind.value}:…"`), never with `(`.

**The page.** `contextPreviewMessage` in `backend/app/ui/app.js` (`0069` decision 2)
reports counts, never ids: `var excluded = code.excluded.length;` and *"N of M selected
units fit. K were left out, and the model will not see them."* It treats **every** entry
as a unit, so today the capped marker already counts as one dropped unit — a wart `0125`
accepted. It writes through `textContent` only. After an Apply the page already says
*"The tool's picture of this project is now out of date"* and *"Ingest the project again
in section 2"* (`0043` Q3, three matches for the phrase), so the remedy for a stale file
has a name the page already uses.

**The reader swap is byte-neutral.** Hashing the bytes that are sliced means reading them
with `read_bytes()` and decoding in code rather than `read_text()`. Measured over ten byte
shapes — LF, CRLF, CR, mixed, BOM, form feed, an invalid byte, empty, no trailing newline,
trailing CR — `raw.decode("utf-8", errors="replace").splitlines()` equals
`read_text(encoding="utf-8", errors="replace").splitlines()` in every case (`True 10`).
`splitlines()` breaks on the same set either way; universal-newline translation changes
nothing it can see.

**The tests that would notice.** The preview, text and generate route fixtures each index
one real container (`testdata/st/FB_Pump.TcPOU`) under root `testdata` with the process
`chdir`'d to the repository (`0027` decision 7); `big_store` writes a plain-ST file under
`tmp_path` with `AUTOMATIONAI_PROJECTS_DIR=projects` — the movable-root form a stale-file
test must copy, because a tracked corpus file is never edited in place. The eval replay's
transcript key walks the same assembly path over `testdata/project` indexed into a scratch
store in the same run, so the corpus it reads is the corpus it hashed and no replay key
moves. The store's own test module holds `test_changed_files_reasons` (`0015` Q13) and a
`store` fixture over a `tmp_path` database — the form the new read's pins copy.

**The guard.** `resolve_readable_source` occupies lines 107–160 of `sources.py`. Its AST
digest differs between the interpreter on `PATH` (3.13) and the venv (3.11), so a pin that
records a digest value is interpreter-bound; the exit criterion instead compares the
function's AST in the working file against `git show <base>:…` under the venv, and
`test_context_read_boundary.py` — forbidden to the block — keeps its behavioural pins.
**The blob must be decoded as UTF-8 explicitly.** The guard's docstring carries three em
dashes (bytes `E2 80 94` at lines 114, 123 and 135), this machine's locale is `cp1252`
(`locale.getpreferredencoding(False)`, the venv's `utf8_mode` is 0), and a
`subprocess.run(..., text=True)` read of `git show` decodes with the locale — so the
docstring `Constant` differs between the two dumps and the comparison prints `False` on a
tree where the guard is byte-identical. Found by this gate's review, reproduced by both
skeptics and by hand; the proof command passes `encoding="utf-8"` and the same command
then prints `True` on the clean tree.

**CI and endings.** The suite runs whole on `ubuntu-latest` and `windows-latest`, Python
3.11; the last green run collected **2069** tests. Every tracked file this block edits is
stored `i/lf` (eleven of eleven); in the authoring checkout `budget.py`,
`measure_project.py` and `ContextBundle.schema.json` are `w/crlf` — the checkout's doing,
`DEF-65`'s shape. `preflight.ps1` runs `mypy backend/`, which covers `backend/tools/` and
`backend/tests/`. The `ERROR_HELP` census pin reads **74** and does not move here.

---

## Decision 1 — read-only Fable helpers review the drafts

Put as the first question, on the rule of 2026-09-01 (`0132`'s header amendment) that the
question is put every session whatever a setting says, and although `0134` decision 5
already authorises exactly this use. **Answer: "Read-only review (Recommended)"** — one
use was named and one ran: a read-only review Workflow over this record and the brief,
every agent requested as Fable, nothing written. The run of put-and-declined helper answers
does **not** advance and stands where `0097` left it.

## Decision 2 — a stale unit is left out, and the bundle and the page say so

**Answer: "Leave it out, say so (Recommended)."** The three options as put, in plain words:
leave the unit out and name the file; send it anyway with a note; refuse the request.

**What ships.** At the read boundary the file's current bytes are hashed with the same
function ingest used (`content_hash_bytes`) and compared with the hash the index stored
for that path. On a mismatch, **every unit of that file is left out**: its node ids go into
the code section's `excluded` after the unreadable ids and before the capped marker, and
**one note per stale file** follows them — parenthesized prose beginning `(stale: ` that
names the stored path and the remedy in the page's own words (*ingest the project again*).
The text never reaches the prompt, the token accounting never counts it, and
`/context/text` — which returns the strings the same path produces — does not carry it.
The page splits `excluded` into units and notes: counts are computed over units only, and
the notes are rendered verbatim after the counts, through `textContent` as everything on
that page is. The capped marker, being a note, stops counting as a dropped unit — the
`0125` wart closes as a side effect.

**Why not the other two.** *Send with a note* is cheapest but keeps spending the model's
budget on text that is not the code — the exact cost `DEF-61` names — and fails the reason
`P16-E` depends on this row. *Refuse* is strongest but the preview is informational and
cannot usefully refuse, it needs a new error code and help sentence (the census would
move), and every generate after an Apply would fail until the engineer re-ingests.

**The consequence the operator accepted in the option's own text:** after an Apply, the
applied file stays out of the model's context until the project is ingested again. The
page already tells the engineer to do that (`0043` Q3), and the note repeats it. This is
the honest state — the alternative was sending the wrong lines of that very file.

**What does not change.** No refusal, no new code, no new field, no schema. `included` and
`excluded` still account for every unit in the pool. The budget is spent only on fresh
units, exactly as it is only spent on readable ones today.

## Decision 3 — one new read-only store method; the row moves to lane `L1`

**Answer: "New store read, lane L1 (Recommended)."** The alternative — calling the store's
existing `changed_files` with a placeholder parser identity and reading *content changed*
as stale and *parser changed* as fresh — needs no store edit and keeps the row in `L2`, but
it reads a mismatch verdict as a match, and a reader only understands why from a comment.

**What ships.** `GraphStore.file_index_state(path: str) -> FileIndexState | None` — the
identity of one indexed file as the index holds it, or `None` when it holds none. It
mirrors `line_map_for` line for line: the path is canonicalized (`0015` Q12) before the
lookup, the read runs on the reader connection, a `sqlite3.Error` becomes
`GraphOperationalError`, and the four columns come back in the model that already exists
for them (`FileIndexState`: `path`, `content_hash`, `parser_name`, `parser_version`). It is
a **read**; the store's write surface is untouched, and a hygiene pin holds the method's
source to one `SELECT` and no write keyword.

**This is the W5-F question answered by a record rather than in flight.** *"May I add a
read-only store method"* is the one `run-block` §5 names as the obvious failure of the
in-flight bar, and the rule is that the block's brief must name the identifier. This
record and the brief name it.

**The lane.** `store.py` is lane `L1` — *"strictly serial, one writer"* — and `0128`
decision 5 put `P16-R2` there for exactly that file. The row moves from `L2` to `L1` in
this gate's own diff, on the board and in the brief. In a solo repository the move costs
nothing: no block in Phase 16 is `auto`, and this block runs `attended`. `P16-R1` and
`P16-R2` are now the two `L1` rows of the phase and run one after the other, never side by
side — which `CLAUDE.md`'s single-writer rule (no fan-out writes `L1`) and one-block-
one-context (`0085` decision 2) already enforce.

## Decision 4 — a unit whose file has no index row is stale (stated, not put)

Stated in the gate message with its reason and not objected to. In production every node
reaches the store through `index_file`, which writes the `files` row in the same
transaction, and `delete_file_rows` removes the nodes and the row together — so a node
whose file has no row is a store nobody built through the product. The boundary treats it
as stale, with its own note wording (*is not in the index*), because **the store cannot
vouch for the text** and the safe direction for a read boundary is to leave out what it
cannot vouch for. Every context, text and generate test fixture indexes through
`index_file`, so no existing test meets this branch; the new module reaches it on purpose.

## Decision 5 — what this record hands the rows that follow, as facts

Written here because no brief exists for either row (`0085` decision 3), and restated by
the executing session in `0141` against what then exists.

**To `P16-E`.** The exclusion is inside `build_prompt_payload`, so any selection path
`P16-E` builds on `P14-G`/`P14-H`'s machinery inherits it without a line of its own — and
`0032` decision 3 forbids a second path anyway. The signal that a bundle carries a stale
file is an entry in the code section's `excluded` beginning `(stale: `; the constant that
holds that prefix is exported from `sources.py`. **Whether SITL test-case generation should
refuse on that signal rather than proceed without the file is `P16-E`'s gate's question**,
not this record's: for a component whose output drives simulator writes, *proceed with
less* and *refuse* are different answers, and this block chose the first for the general
case only.

**To `P16-L`.** `DEF-61` closes in the register at this block's close, and the changelog's
unreleased section owes the line: stale excerpts are left out and named, on the preview
and on the page. The three package declarations do not move here.

**To the next reader of `PROGRESS.md`'s candidates.** Three bullets sit beside this defect
and are **not** discharged by it: `P15A-07` (§6 incremental re-indexing is dormant — this
block gives the stored hash its first read-path consumer but wires nothing into ingest),
`P15C-04` (the Apply confirmation echoes names only), and the `/source` window under a
stale index, which the page drives from node spans and which this block does not touch —
**that third bullet did not exist before this gate; this gate's own diff adds it** to the
candidates section, beside the other two (Not decided here).

---

## Consequences

- `PROGRESS.md`: the `P16-R1` row carries its `spec:` pointer, this record's
  determinations, and lane **`L1`**; one candidate bullet is added (the `/source` window
  under a stale index); the Phase 16 heading is unchanged.
- `MILESTONE_2_MASTER_OUTLINE.md` §1.3: `DEF-61`'s entry gains an owner line naming this
  row and this record; its status stays **open** until the executing session closes it.
- The frozen envelope does **not** open at this row. `0125` decision 3's channel carries
  a second kind of note, and `ContextBundle`'s docstring says so.
- `GraphStore` gains its first read that returns a file's index identity. `changed_files`
  keeps its one caller; nothing in `incremental.py` moves.
- `build_code_chunks` changes shape (a keyword-only lookup in, a small result out), and
  its three callers move with it in the same diff: `sources.py`, `measure_project.py`,
  `test_context_node_text.py`.
- The page renders notes as sentences and counts only units. The capped marker stops
  inflating the dropped-unit count.
- `docs/verification/GITHUB_PAUSED.md` stays absent (`0138` decision 2); the next close
  pushes, and carries `P16-F`'s two unpushed commits and this record out.

## Not decided here

- **Refusing on a stale signal.** `P16-E`'s gate (decision 5).
- **The `/source` window under a stale index.** The code view reads by path and line
  range and the page derives the range from node spans, so a stale span lands the window
  on the wrong lines of the *current* file. A human sees real text there, not a model; it
  is a candidate, named in `PROGRESS.md` by this gate's own diff, not this block's diff.
- **A request field to allow stale text.** It would open `ContextPreviewRequest`, a
  generated schema, and nothing has asked for it.
- **Wiring incremental re-indexing** (`P15A-07`) or **an automatic re-ingest after
  Apply.** The second was offered and declined at `0043` Q3 (*a second place that starts
  an ingest into the largest safety-critical block left*); the first is its own row.
- **Echoing a content hash in the Apply confirmation** (`P15C-04`). A contract opening.
- **`masked`.** Still always empty, still honest (`0030` decision 5).
- **`0085` decision 2's context-reset precondition after `P16-R1`:** no `P16-E` or
  `P16-R2` brief exists, so the boundary after the executing session is a fresh process,
  not a reset.

## Standing obligations this record opens or leaves standing

1. **The executing session runs on Opus 5** (`0134` decision 5), checks and records its
   model first, re-runs every brief fact with `precheck.py` before the first edit, takes a
   CR/LF byte census of every write-set file before the first edit, drills every new pin,
   and closes through `close-block.ps1` in `PUSH` mode — the push that carries `61a5724`'s
   two unpushed commits and this record out. A halt after two exhausted fix attempts
   carries *"recommend elevation to Fable 5"* (`0134` decision 5 point 4).
2. **The executing session owes record `0141`** in `0139`'s as-applied shape: the diff,
   the store method as landed, the pins as they fired, the drill table, and the hand-offs
   of decision 5 restated against what then exists.
3. **`DEF-61` closes in the register in the block's own diff**, in the register's shape:
   the fix as landed, the pins, the commit, and `Status: closed at P16-R1`.
4. **The guard is proved untouched, not asserted untouched**: the AST comparison of
   `resolve_readable_source` against the base commit — the blob decoded as UTF-8, both
   sides under the venv — is printed into the evidence, and
   `test_context_read_boundary.py` is not edited.
5. **`P16-E`'s brief, when authored, cites decision 5** and puts the refuse-or-proceed
   question at its own gate; `P16-L`'s carries the changelog line.
6. **The helper disclosure in this header is true of what ran**, and the review's findings
   that changed the brief are listed in the brief's own *What the review changed* section
   before the commit that carries both.

## The review

19 agents requested as Fable, 19 completed, 0 failed; 38 raw findings, 12 merged, the top
7 by rank verified by two skeptics each, 6 surviving both; 5 unverified and checked by hand.
What reached this record's substance: **the guard-untouched proof would have printed
`False` on a correct tree** (a `cp1252` decode of the blob against a UTF-8 docstring —
Context, *The guard*; obligation 4), which is the one finding that would have made the
executing session halt on a tree that was right; and **two mis-citations that a frozen
record must not carry** — the row table is `0128` decision 6, not 5, and the words
*"exclude or warn"* are the register's and the row's, not `0122` decision 6's. Two quoted
sentences were code comments presented as record text and are now attributed to the code;
one clause leaned on `0080` decision 3 for a guarantee it does not give and now leans on
`CLAUDE.md`'s lane rule and `0085` decision 2; the per-row model override the brief says
this Context records now is recorded here; and the `/source` candidate the record said was
on the board is put on the board by this gate. The brief's own list carries the rest: a
`-k` keyword the module name would have swallowed, a proof expression that never ran the
pins it vouched for, a weakener sweep that matched its own prose, a hygiene pin that reads
the index and so needs the new file staged, a drill-table proof in the wrong form, and a
page instruction that could not be built for the starved branch as written. One half of
one finding did not hold: the `0043` Q3 clause this record italicises is a verbatim
substring of that record's line 118, and it stands.
