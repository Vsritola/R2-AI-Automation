# 0141 — `P16-R1` as applied: a stale unit is left out and named, the store read landed, and every new pin was drilled

- **Status:** accepted
- **Date:** 2026-09-02 (the session's local date; the machine-written captures in the
  evidence carry UTC)
- **Block:** `P16-R1`, lane `L1`, executing `docs/plans/v2/P16-R1.md` as authored at
  `b318666` under `0140` (facts pinned at `61a5724`). This is the record `0140` names the
  executing session as owing, in `0139`'s as-applied shape: the diff **as applied**, the
  arithmetic with both sides printed, the pins as they fired, the mutation drill, the
  points decided in flight, the deviations, and the hand-offs `0140` decision 5 lists.
  The block adds a public method to `backend/app/graph/store.py`, which is lane `L1` and
  which `run-block` §5 requires the brief to name by identifier — it does, and no second
  method was added.
- **Model:** **Opus 5** (`claude-opus-5`) — checked **first** on entry, before the
  preconditions, and recorded in the evidence header. `0134` decision 5 routes execution
  for the rest of 4.0.0 to Opus 5, and `0140`'s Context records that the per-row override
  to Fable was stated as available and **not** recommended. No fix budget was exhausted;
  no gate failed; nothing halted. The *"recommend elevation to Fable 5"* sentence
  (`0134` decision 5 point 4) is therefore **not owed** and is not carried.
- **Helper agents:** **every file in this block was written by this session by hand**, and
  every command in the evidence was run by it. **No helper, subagent or workflow ran at
  all.** The question was not put as a question: this session's own system prompt carries
  *do not use the Agent tool, workflows, or deep-research unless the user, a `CLAUDE.md`
  file, or a skill asks for it*, which settles it ahead of the streak, and the session
  said so in its opening message rather than spending a gate slot on a foregone
  conclusion — the `0099`–`0102` / `P13-H` / `P14-A` / `P14-D` / `P14-F2` / `P16-A` shape.
  **This is not a decline and the run of put-and-declined answers does not advance**; it
  still stands at fifty-seven, anchored on `0097`. Stated rather than left to be inferred,
  because the brief itself **was** reviewed by read-only Fable helpers in the authoring
  session (`0140` decision 1) and the two facts are easy to conflate. The lane rule
  forbids a fan-out **writer** here in any case.
- **One session.** Authoring and execution were separated at the session boundary
  `run-block` §1.3 requires (`0080` decision 3): the brief and `0140` were committed at
  `b318666` (and `bc390f0`, the row's RC-1 correction) in an earlier session, and this one
  opened fresh on `bc390f0`.

---

## Context — measured at `bc390f0`, before the first edit

`git status --porcelain` was **empty** and `git status -sb` read `## main...origin/main
[ahead 4]` — the four commits this block's push carries out with its own: `9c483ae`,
`83b9810` and `61a5724` (`P16-F`'s ledger entry, its RC-4 verdict and its supersession)
and `b318666`/`bc390f0` (the brief and gate record, and the row's RC-1 correction).

`scripts/tools/precheck.py docs/plans/v2/P16-R1.md` re-ran **all 24** `facts[].rederive`
commands against a throwaway worktree of `61a5724` and reported **24 OK, 0 DRIFT, 0
BASELINE-UNAVAILABLE, 0 TIMEOUT**, exit 0. Because the pre-edit capture was not written to
a file at the moment it ran, the evidence does not assert it from memory: it **reproduces**
it, by running the same command inside a detached worktree of `bc390f0` — the session's own
opening HEAD, which is the pre-block tree exactly — and embeds that capture instead. Both
halves of the reproduction are printed: the worktree run's `24 OK, 0 DRIFT`, and
`git diff --name-only 61a5724 bc390f0`, which touches only `PROGRESS.md`,
`MILESTONE_2_MASTER_OUTLINE.md`, `docs/decisions/0140-*.md` and `docs/plans/v2/P16-R1.md`
— no file any fact reads.

**The same command re-run at the end reports `13 DRIFT`, and that is this block's
deliverable, not a failure.** Every drifted fact is one the block was commissioned to
falsify: F1 (`content_hash` now occurs under `backend/app/context`, which is the whole
defect closed), F3 (`store.py` gains a fourth reader of the `files` table), F4
(`file_index_state` now exists), F8/F23 (`build_code_chunks`'s shape and call sites),
F9 (the page no longer counts `excluded` whole), F17 (`sources.py` now imports from
`backend.app.parsers`), and F2/F6/F15/F16/F19/F22, which are **line-number** drifts caused
by insertions above the line each names. **F15 is the one to read carefully**:
`resolve_readable_source` moved from lines 107–160 to 143–196 because the module
docstring gained a paragraph, the imports gained a line, and two constants and a function
were added above it, and its **content did not change** — E7 proves that
independently by AST comparison, printing `True` with both digests equal
(`a3bb67d9dd562e67c2cc92368dec1c531b0ea33375dd65e238e29bf245d5c912`).

**Line endings, before the first edit** (F11, `DEF-65`). A byte census of every
`write_set` code and test file found exactly what the brief predicted:
`backend/app/context/budget.py` at **CR=359 LF=359** and `backend/tools/measure_project.py`
at **CR=754 LF=754** were CRLF in this checkout; the other eight were **CR=0**; and
`git ls-files --eol` reported **`i/lf`** for all eleven tracked paths. Both CRLF files were
therefore edited at byte level — read `rb`, needles carrying their own `\r\n`, written
`wb` — and byte-counted after: `budget.py` **CR=366 LF=366** and `measure_project.py`
**CR=759 LF=759**, CR equal to LF on both, which is what proves no line ending flipped.
The new module is LF. No editing tool was trusted and `git diff` was never used to check
this (`CLAUDE.md`: every editing tool is a flipper, and `git diff` is blind to the flip).

**Close mode.** `docs/verification/GITHUB_PAUSED.md` does not exist, so the closer is in
**PUSH** mode (`0138` decision 2). The ledger held **zero** `### OPEN` entries at session
open.

---

## Decision 1 — the store read as landed

`GraphStore.file_index_state(self, path: str) -> FileIndexState | None`, placed directly
after `line_map_for` and written in its image. One `SELECT path, content_hash,
parser_name, parser_version FROM files WHERE path = ?` inside `self._reader_connection()`,
the argument canonicalized through `normalize_file_path` before the lookup (`0015` Q12) so
it matches the key `index_file` wrote, `sqlite3.Error` re-raised as `GraphOperationalError`
exactly as `line_map_for` raises it, and `None` when the row is absent.

**No other line of `store.py` changed.** `git diff --cached --numstat` over the file reads
`32 0` — thirty-two lines added, **zero** removed — and a count of removed lines in the
cached diff reads `0`. `changed_files` keeps its one production caller; nothing in
`incremental.py` moved; the schema did not move.

Five pins in `backend/tests/graph/test_store.py`, all under names containing
`file_index_state`, on the module's own `store` fixture and `parser_result` helper:
the round trip against what the parse carried; `./`-prefix canonicalization returning the
same row; an unindexed path returning `None`; `None` again after `delete_file_rows`; and a
**source pin** over `inspect.getsource(GraphStore.file_index_state)` asserting exactly one
`SELECT` and zero `INSERT`, `UPDATE`, `DELETE` or `BEGIN`. That last one is what keeps the
method a read after a later edit, and it was drilled twice (M07, M10).

## Decision 2 — the boundary as landed

`_read_lines` became `_read_source(path, cache) -> tuple[list[str], str] | None`:
`path.read_bytes()` once, `content_hash_bytes(raw)` over **those same bytes**, then
`raw.decode("utf-8", errors="replace").splitlines()` from the same `raw`. The cache maps
`Path` to `(lines, digest) | None`, one entry per distinct file per call, so the hash is
computed once per file per request and no request-path cost is added beyond one SHA-256
over bytes already read.

**One read, one hash, one slice** is the property, not an implementation taste: hashing a
second read would let a file change between the check and the slice and still be sent as
the node's own source, which is `DEF-61` in a smaller costume. The hygiene group pins it
from the other side — `read_text` absent from the module, exactly one `read_bytes(`.

The hash function is **imported, never reimplemented**: `from backend.app.parsers.base
import content_hash_bytes`, the function ingest hashes with (`apply.py` is the precedent
for a product module importing from `parsers`). That is what makes the two hashes the same
algorithm **by construction** rather than by agreement, and it is why there is no `hashlib`
import in `sources.py` and the hygiene group asserts there is none.

`build_code_chunks(nodes, projects_root, *, indexed: Callable[[str], FileIndexState |
None]) -> CodeChunks`. The keyword-only lookup is `store.file_index_state` in the product
and a plain function in a unit test, which keeps the function a file adapter that knows
nothing about SQLite and lets `test_context_node_text.py` keep its `DEF-33` pin without a
store. Per node, in pool order: resolve (unchanged, first, every time), read, then a
verdict computed **once per stored path** and cached — no row means stale (`0140` D4), a
different digest means stale, equal means fresh. The lookup key is `node.file` and never
the resolved absolute path, which matches no row.

`CodeChunks` carries four lists: `chunks`, `unreadable`, `stale`, `notes`. They are kept
apart so `build_prompt_payload` folds them into `excluded` in one deterministic order
rather than re-deriving it.

**An unreadable file is not a stale file, and gains no note.** A contained path that will
not open has always been reported as `unreadable`, and a note there would misdescribe the
state: the index is not out of date, the file is gone. E2's fifth pin holds that.

## Decision 3 — the note, and where it rides

`STALE_NOTE_PREFIX = "(stale: "` (exported — it is the signal `0140` D5 hands `P16-E`),
`STALE_REMEDY = "ingest the project again"` (the page's own words, `0043` Q3), and
`stale_note(file, *, indexed)` built from both, never from a second copy of the words:

```
(stale: projects/P/FB_Pump.TcPOU changed after it was indexed; its units were left out; ingest the project again)
(stale: projects/P/Other.TcPOU is not in the index; its units were left out; ingest the project again)
```

`file` is the **stored relative path** — the same string `resolve_readable_source`'s
refusals name, never the resolved absolute target (`0027:188-190`). Pure ASCII. It opens
with `(`, which no node id can: every id is `domain:kind:digest`, and the hygiene group
proves it across every `Domain` × `NodeKind` pair.

The order in the code section's `excluded` is now, and deterministically: the budget's own
exclusions, then `unreadable` ids, then `stale` ids, then one note per stale file in
first-seen pool order, then `STORE_CAPPED_MARKER` **last**. The existing last-marker pin
(`0125` decision 3) stays as written and passes unchanged; M03 broke exactly that ordering
and the route group caught it.

**No envelope moved.** `excluded` is an array of string in a hand-frozen schema;
`ContextBundle` and `ContextSection` are in no generated-pair tuple; the served
`openapi.json` carries `ContextBundle` as a `$ref` with no `description`, so the docstring
sentence added to `ContextBundle` naming `sources.stale_note` beside `STORE_CAPPED_MARKER`
is not wire-visible and regenerates nothing. `SelectionStrategy`'s docstring, which **is**
wire-visible, was not touched.

## Decision 4 — the page as landed

Inside `contextPreviewMessage` only, plus one new three-line `isNote`:

- `isNote(entry)` returns `entry.charAt(0) === "("`. A total split, not a heuristic.
- `var notes = code.excluded.filter(isNote);` and
  `var units = code.excluded.length - notes.length;`. Every count that read `excluded`
  now reads `units`; `included` is unchanged. `excluded.length` may be read exactly once
  in the whole function and the new pin asserts that count is `1`.
- The notes are appended **verbatim**, joined by one space, after the cost. The page
  parses none of their words — the note already carries the file and the remedy — and the
  new pin asserts the string `stale` appears nowhere in the function body.
- Still `textContent`, never `innerHTML`.

**A side effect worth naming: the store-capped marker stops inflating the dropped-unit
count.** It has ridden in `excluded` since `0125` decision 3 and the page has been counting
it as a dropped unit ever since. It no longer is, and it is now shown as the sentence it
always was.

## Decision 5 — the arithmetic, both sides printed

Measured by running the real assembly path (`build_preview` → `build_prompt_payload`)
against a copy of `testdata/st/FB_Pump.TcPOU` under a throwaway root, indexed, then edited:

| | fresh | after one line inserted |
|---|---|---|
| `total_tokens` | **426** | **8** |
| code section `token_count` | **418** | **0** |
| `included` | **5** ids | **0** |
| `excluded` | **0** | **6** (five ids, then the note) |

`418` tokens of excerpt sliced by spans that no longer describe the file are not spent, and
five units are withheld. The stored hash was
`d758f29a848646ef6499453e5c980f3f1394e672c66696d8e23f92b6e19c9937`; the file's hash after
the edit was `7784dea5ea369472405708c3306d394e05f18c5f3e54afb876753ecd1d8e08a2`; they
disagree, which is the entire mechanism. The note is last in `excluded`.

`total_tokens` does not fall to zero because the engineer's own question is still priced —
which is the correct answer, and is what the `prompt_text` pin holds from the other side:
`/context/text` returns a prompt that still contains *add a start interlock* and no longer
contains `SUPER^.Init();`, a line only the stale slice would have carried.

## Decision 6 — the points decided in flight, each with the test that pins it

Three, all reversible, none adding a public contract, none touching a surface on
`run-block` §5's list. Recorded here as `V1_SLICE_MASTER_PLAN.md` §6.4 requires.

1. **The verdict is cached per `node.file`, in a second dict beside the byte cache.** The
   brief says the verdict is computed once per stored path; it does not say where the
   cache lives. Pinned by E2's seventh pin, which mixes a stale file and a fresh file in
   one pool and asserts only the stale file's ids are excluded, the note appears once, and
   pool order survives. M01 and M08 both run through this path.
2. **The stale-file helper inserts its comment line after the XML declaration, not before
   it.** A declaration must be the first thing in an XML document, and the route group
   re-indexes that same file to prove the note clears — so a mutation that made the
   container unparseable would have made that pin untestable rather than red. Pinned by
   `test_route_indexing_the_file_again_clears_the_note`, which re-parses the edited copy
   and requires it to succeed.
3. **The page's note trailer reaches three branches, not the two the brief named.** See
   *Deviations* below; pinned by `body.count("+ trailer") == 3` with the reason written
   into the assertion message.

## The mutation drill — ten mutations, ten caught

Every new pin was broken once, at byte level on the file as it sat on disk, the mutation
confirmed landed by re-reading the bytes, `backend/**/__pycache__` cleared before every
run so a same-length mutation could not be masked by a stale `.pyc`, and the file restored
and verified by SHA-256 against the digest taken before the mutation. Each mutation's own
`-k` run had to go **red**; all ten did, and the tree was byte-identical afterwards.

The eight `0140`/E11 named, plus two:

```
M01 CAUGHT   the hash comparison skipped: a file is fresh if it has any index row
M02 CAUGHT   the note dropped: a stale file is excluded but never named
M03 CAUGHT   the note placed AFTER the store-capped marker instead of before it
M04 CAUGHT   read_text restored: the bytes hashed are no longer the bytes sliced
M05 CAUGHT   the stale ids not folded into excluded
M06 CAUGHT   the page counting a note as a dropped unit
M07 CAUGHT   the store read returning the wrong column
M08 CAUGHT   the not-in-the-index branch folded into the changed branch
M09 CAUGHT   a non-ASCII byte in the new test module (DEF-65's ASCII half)
M10 CAUGHT   a second SELECT inside the one store read (the read-only source pin)
```

## The close

Preflight's ten gates, then `close-block.ps1 -BlockId P16-R1` in **PUSH** mode: the ledger
entry opened before the push (RC-3), exactly one blocking `gh run watch --exit-status`
(RC-2), and the verdict committed **locally and unpushed** (RC-4). The session's designed
terminal state is `ahead 1` with a clean tree. The evidence's own closing paragraph says
so, and the close stanza the script appends names the commit the board's `proof:` pointer
cites.

## Deviations from the brief, each with its reason

**One.** `S4` names two branches of `contextPreviewMessage` for the note trailer — the
*Nothing was left out* branch and the *were left out* branch — and states that the starved
return and the *No code was priced* return take none, because both come before the code
section is looked up. This session appended the trailer to a **third** branch as well:
*This request selected no code at all*, which sits inside the zero-units arm and **does**
have a code section to read.

The reason is a regression the brief's letter would have created. That branch is reachable
with `units == 0`, `included == 0` and a note present — a store-capped read that returned
no code nodes. Today the marker is counted there (as a dropped unit) and so is at least
implied on the page; under the brief's letter it would be neither counted nor shown, and
the page would say *This request selected no code at all* while withholding the sentence
explaining why. The brief's own stated rationale for the two exclusions is that those
branches have no code section to read, and this branch has one.

It is reversible, adds no public contract, and touches no surface on `run-block` §5's list,
so it is inside `V1_SLICE_MASTER_PLAN.md` §6.4's bar. It is pinned by
`body.count("+ trailer") == 3` in
`test_the_context_preview_message_counts_units_and_renders_notes_verbatim`, whose assertion
message carries the reason, and it is written into the `DEF-61` register entry so a reader
of the register meets it without opening this record.

Nothing else departed from the brief. Every exit criterion E1–E12 landed.

---

## What this record hands the rows that follow, as facts

`0140` decision 5's hand-offs, restated against what now exists. Written here because no
brief exists for either row (`0085` decision 3), and the evidence says so.

**To `P16-E`.** The exclusion lives in `build_prompt_payload`, so any selection path
`P16-E` builds on `P14-G`/`P14-H`'s machinery inherits it without a line of its own, and
`0032` decision 3 forbids a second path anyway. The signal is now real and exported:
`from backend.app.context.sources import STALE_NOTE_PREFIX` — the string `"(stale: "` —
and an entry in the code section's `excluded` beginning with it names one file whose units
are absent. `sources.stale_note(file, *, indexed=...)` builds the sentence; `CodeChunks`
carries `stale` and `notes` separately for a caller that reaches the boundary directly
rather than through the bundle. **Whether SITL test-case generation should refuse on that
signal rather than proceed without the file is `P16-E`'s gate's question**, not this
record's: for a component whose output drives simulator writes, *proceed with less* and
*refuse* are different answers, and this block chose the first for the general case only.

**To `P16-L`.** `DEF-61` is **closed** in the register at `P16-R1`, so the changelog's
unreleased section owes the line: stale excerpts are left out and named, on the preview,
in `/context/text` and on the page. Two page-visible behaviours changed and both belong in
that line — a stale file's units are withheld and a sentence says which file and what to
do, and the store-capped marker is no longer counted as a dropped unit. The three package
declarations did not move here and `API_VERSION` did not move.

**To the next reader of `PROGRESS.md`'s candidates.** Three bullets sit beside this defect
and are still **not** discharged. `P15A-07` (§6 incremental re-indexing is dormant) is
**closer but not closed**: the stored hash now has its first read-path consumer, and
`GraphStore.file_index_state` is the read a wiring block would use, but nothing was wired
into ingest. `P15C-04` (the Apply confirmation echoes names only) is untouched. The
`/source` window under a stale index is untouched and is the sharper one now: the preview
and the prompt refuse to show stale text, and that window still will, which makes the
inconsistency visible to a user for the first time.

## What this record does NOT decide

- **Refusing a preview or a generation on a stale file.** `0140` D2 chose *exclude, and
  say so*; `P16-E`'s gate may choose differently for its own component.
- **The `/source` window under a stale index.** Still a candidate, unchanged by this block.
- **A request field to allow stale text.** It would open `ContextPreviewRequest`, a
  generated schema, and nothing has asked for it.
- **Wiring incremental re-indexing, or an automatic re-ingest after Apply.** The second
  was offered and declined at `0043` Q3; the first is its own row.
- **What `masked` carries, or what `included` means.** Neither moved.

## Standing obligations this record opens or leaves standing

- **None opened.** `DEF-61` closes here; no new `DEF-nn` was registered.
- **Left standing:** `P16-E`'s refuse-or-proceed question (its own gate), `P16-L`'s
  changelog line, and the three candidates above.
- **`DEF-66` is untouched by this block** and remains open where `P16-F` left it.
