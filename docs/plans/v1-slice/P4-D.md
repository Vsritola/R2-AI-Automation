# Block

**`P4-D` — `DEF-33`: give the model the code it is asked to change. A `.TcPOU` member's
node span covers its `<Declaration>` block and stops, so the `<Implementation>` never
enters the context bundle; widen the span to the union of the member's blocks, pin it
red-first, and prove with a real model call that the symptom is gone.**

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 4, line 119 |
| Lane | `L1` as labelled — **but see fact 9**, the files are `backend/app/parsers/**`, which §4.1 does not lane at all |
| Dep | `P4-A` — `[x] done`, verified in the file at `64bdf9e` |
| Proof | `ev:m2-p4d-def33-span.txt` |
| Register | `MILESTONE_2_MASTER_OUTLINE.md` §1.3, `DEF-33`, line 69 |
| Row anchor | `0045` decision 7 created the row and added it to `P4-C`'s `dep:` |
| Brief authored | 2026-08-17 (UTC), against `64bdf9e`, row was `spec:-` |

**Execution is owed to a fresh session** per `run-block` §1.3. The operator was asked and
chose author-now/build-later — the **twenty-fifth** consecutive time that fork has been
put and answered the same way. The same gate answered **fully solo** for the authoring
session (twenty-eighth consecutive) and **Opus**; the executing session runs its own
per-session gate (helpers, model) and inherits nothing from this one.

## What this block is

`DEF-33` is, on the register's own assessment, the most serious open defect in the slice,
and it is the last thing standing between here and `P4-C`'s `v1.0-slice` tag. The product
parses a TwinCAT container, records what the implementation does — and then hands the
model only the declaration.

The mechanism is three lines. `_block_span` (`st_parser.py:365-377`) builds a span from
**one** `LineMapBlock`, and both call sites pick that block the same way:

```
primary_block = decl_block if decl_block is not None else impl_block   # :666, :726
span = _block_span(primary_block)                                      # :668, :742
```

So for any member that *has* a declaration, the implementation is never in the span.
`_node_text` (`context/sources.py:167-185`) slices the node's chunk straight from that
span, and the chunk *is* what the model sees.

The fix is to build the span from the **union** of the member's blocks. That is the whole
change. It moves no `start_line`, adds no field, and changes no schema (facts 3, 5).

## This block halts by construction and owes decision record `0046`

Not for the span change — for the proof. The operator authorised **a real model call** to
verify the fix (fact 10, Q1). A real call touches three `run-block` §5 safety-critical
surfaces at once — auth/token, the Job Object that `_run_cli` deliberately never breaks
away from (`provider.py:356-360`), and the untrusted-content declaration (`0031`
decision 5). `0044` decision 1 authorised exactly this, but **scoped to the rehearsal**
("*a real model call is authorised, on named terms* … *during the rehearsal*",
`0044:69-79`); it is not a standing licence for later blocks. CLAUDE.md is explicit that
these surfaces "halt and take a decision record **however reversible** the change looks".

`0046` therefore records, at minimum: the re-authorisation and its terms (fact 10); the
accepted egress increase (fact 8, Q2); and the lane-table correction (fact 9).

**The span change itself needs no record.** It is reversible, adds no public contract, and
the pinning tests are named in Phase 2 — squarely inside `V1_SLICE_MASTER_PLAN.md` §6.4's
in-flight bar. Fact 5 is why it is not an envelope change.

**Halt anyway, and put it to the operator, if any of these fires:**

- Phase 0's re-derivation shows a member whose **declaration block does not start first**
  in container-byte order. The whole "no `start_line` moves" claim rests on it, and this
  brief verified it in detail on two fixtures only (fact 4's honesty note).
- A union span **overlaps a sibling's** anywhere in the corpus. Measured zero today
  (fact 6); if it becomes non-zero, the same text is charged to the budget twice and
  `select_pool`'s reason for dropping `file` nodes now applies to POU nodes too.
- The real call **cannot be made without setting an `AUTOMATIONAI_LLM_*` variable**. That
  is a finding about the default configuration, not a step to work around — name the
  variable and why, per `0044` decision 1's terms.
- Fixing the span turns out to require an edit inside `backend/app/graph/**` or
  `routes/ingest.py` after all. That is lane `L1`'s write surface; stop and take it to the
  operator rather than deciding it in flight.

## Facts verified at authoring (2026-08-17, at `64bdf9e`)

Every number below came from running the code, not from reading it. The two probes are
reproduced in the appendix and were run against the committed tree.

1. **The register's numbers are right, with one trivial correction.** For
   `FB_AlarmManager.AcknowledgeAll` the register says the implementation "lives at lines
   **29–31**"; it is lines **29–30** (line 31 is `]]></Implementation>`). Everything else
   in the entry reproduces exactly: span `25..27`, the withheld body setting
   `GVL_Alarms.bGlobalAck`.

2. **The defect's true scope is "members that have a declaration block".** An `<Action>`
   has none, so `primary_block` already falls back to the implementation and actions are
   unaffected. Measured on `testdata/st/FB_Pump.TcPOU`:

   | Node | Kind | Span today | What the model gets | Union span |
   |---|---|---|---|---|
   | `FB_Pump` | pou | `4..28` | declaration only | `4..60` — **31 lines of body withheld** |
   | `Run` | method | `63..65` | declaration only | `63..67` |
   | `Reset` | method (action) | `71..71` | its implementation | `71..71` — **no change** |
   | `Speed.Get` | method | `76..76` | `<Declaration><![CDATA[]]></Declaration>` | `76..77` |
   | `Speed.Set` | method | `81..81` | `<Declaration><![CDATA[]]></Declaration>` | `81..82` |

   `FB_Pump`'s withheld 31 lines are the entire executable body — every `IF`, `CASE`,
   `FOR`, `WHILE`, `REPEAT`, plus `SUPER^.Init()` and `THIS^.bDone`.

3. **The property accessors are the worst case, and they are the case a test docstring
   protects.** `Speed.Get` and `Speed.Set` are handed one line of XML and **zero
   characters of code**. `test_st_parser.py:227-245`'s docstring says, of these two, *"Do
   not 'fix' this by moving the span"* — and it is right. The union fix **does not move
   them**: `start_line` stays 76 and 81, only `end_line` grows. Read that docstring as
   the constraint it is, not as a prohibition on this block.

4. **No `start_line` changes anywhere.** Every current span start is the declaration
   block's `container_start_line`, and the declaration precedes the implementation in
   container-byte order (`twincat_unwrap.py:33`), so the union's minimum is the same line.
   **Honesty note:** probe 2 *selected* each block group by matching that equality, so its
   corpus-wide run cannot be cited as independent proof of it. Verified by eye on
   `FB_Pump` and `FB_AlarmManager` only. **Phase 0 re-derives it with a direct
   assertion** — this is the first halt condition above.

5. **This is not a frozen-envelope change.** `contracts/schemas/GraphNode.schema.json`
   describes `span` as, in full, `"Original source file coordinates"` — a statement about
   the coordinate *system*, not about which range is chosen. The four fields, their types
   and their bounds are untouched; `Span` (`graph/models.py:187-201`) is unchanged; the
   parity pin at `test_models_contract_parity.py:63` compares model to sub-schema and is
   unaffected. Widening `end_line` writes a different *value* through an unchanged
   contract.

6. **Corpus-wide, the union is safe.** Probe 2 over **50 containers** (`.TcPOU`,
   `.TcDUT`, `.TcGVL` under `testdata/`), all 50 parsing cleanly:
   - union spans running **past end-of-container: 0**
   - union spans **overlapping a sibling's: 0** — so no text is charged to the budget
     twice, and `select_pool`'s reason for dropping `file` nodes
     (`context/sources.py:214-216`) does not start applying to POU nodes.

7. **Nothing existing would catch the regression.** Every span assertion in the suite
   pins `start_line` only — `test_st_parser.py:152,156,161,166,171`, the criterion-5
   test at `:227-277`, and the route half at `test_source_route.py:226,248`. The
   catch-all at `:280-297` asserts `1 <= start_line <= len(lines)` and
   `start_line <= end_line`, but **never `end_line <= len(lines)`**. A wrong end is
   currently invisible in both directions. Phase 2 closes that gap; it is this block's
   own regression pin, not scope creep.

8. **The cost of the fix, measured.** Node-span text across the 50-container corpus grows
   **481 → 823 lines, a factor of 1.71**. Put to the operator with that number and
   accepted (Q2). It stays far inside the ceiling: `DEF-33` itself recorded
   `graph_selected_code` using **94 tokens against a 5290 budget**, and
   `context/budget.py:41` caps a request at 8000 tokens regardless.

9. **The row's lane label and the register's reason for it are both factually wrong, and
   this brief corrects them.** §4.1 defines `L1` as `backend/app/graph/**` +
   `backend/app/routes/ingest.py` (`V1_SLICE_MASTER_PLAN.md:270`). `_block_span` is in
   **`backend/app/parsers/st_parser.py`**, which appears in **no lane** in §4.1 — the
   word `parsers` does not occur in the master plan. `graph/builder.py:237` does build
   `Span`s, but only for `UnresolvedReference` edge evidence, never a node's own span;
   `graph/store.py:354,630-633` only persists what it is handed.
   **This changes nothing operationally** — keep the `L1` label and its single-writer
   discipline, because the parser feeds `L1` directly and every session is solo anyway.
   Record the correction in `0046` and raise §4.1's missing `parsers/**` row as a
   candidate. Do **not** silently edit the master plan's lane table from inside this block.

10. **Operator answers, taken at authoring 2026-08-17. Transcribe them into `0046`; do
    not re-put them** (the `P2-G`/`0038` pattern).
    - **Q1 — how to prove the fix.** *Tests plus one real model call.* Rationale taken:
      `DEF-33` was found because a real model complained, and only a real model can
      confirm it stopped; five earlier blocks missed this precisely because a canned
      stand-in answers as though it had seen the code. `0044` decision 1's terms carry
      over verbatim and bind this block: **set no `AUTOMATIONAI_LLM_*` variable at all**;
      **capture what leaves before it leaves**; synthetic `testdata` corpus only; one
      Generate press is one to three calls (`STRUCTURED_MAX_ATTEMPTS = 3`).
    - **Q2 — the egress increase.** *Accept; it is the point of the fix.* The option was
      put with the 1.71× figure and the budget ceiling named. No before/after measurement
      against a real project was required.

11. **`OBSERVED:` is NOT conferred, deliberately.** Every artifact this block produces is
    exportable to a file — the captured payload, the model's reply, the job row, the
    backend log — so hand-written observation lines have no place here. Quote the model's
    reply *from a named file with its SHA-256*, never from memory. No UI drive is required
    (the real call goes through `POST /generate`), so there is nothing a screenshot would
    have carried. `run-block` §6 is satisfied by declining the designation, not by
    conferring it without artifacts.

12. **The apply/serialization gate cannot be reached from here.** A repo-wide search for
    span reads returns exactly four consumers: `context/sources.py:181-182`,
    `ui/app.js:966-968,1054`, `routes/source.py:96,234`, and the store's own round-trip.
    `apply.py` and the TwinCAT serializer work from the line map's **byte ranges**
    (`line_map.py:105-109`), not from node spans. Widening a span cannot change what
    `POST /generate/{job_id}/apply` writes.

## The trap that would make this fix land and do nothing

`incremental.py`'s opening line: *"a parser-version bump invalidates that parser's rows
even when the underlying file content is unchanged"* (`incremental.py:1-4`), with
`parser_version` carried in `FileIndexState` (`base.py:144`) and set from
`parser.version` (`:78`).

This fix changes **no fixture byte**. So for anyone with a project already ingested, the
content hash is unchanged, the row is considered current, and the stale
declaration-only spans survive the fix forever.

**`StructuredTextParser.version` must be bumped in the same commit as the span change**
— `st_parser.py:790-791`, currently `"1.0.0"`, and its own docstring at `:778-782` says
it "changes only when this module's extraction behaviour changes in a way callers must
not silently keep stale results for". That is this, exactly.

`test_st_parser.py:88` pins `parser.version == "1.0.0"` and must move in the same commit.
`test_incremental.py`'s `_StubParser` carries its own version and is unaffected.

**Every test in the suite builds a fresh store, so nothing would fail if this were
missed.** That is what makes it worth its own section.

## The work, in order

### Phase 0 — re-derive preconditions (do not trust this brief's assertions)

1. `git status -sb`, `scripts/board.ps1 -Check`. Confirm `P4-A` is `[x] done` and the
   `P4-D` row now reads `spec:docs/plans/v1-slice/P4-D.md`.
2. **Assert, do not assume, that the declaration block starts first.** For every member
   in every `testdata` container that has both blocks, assert
   `decl.container_start_line < impl.container_start_line`. This is fact 4's gap and the
   first halt condition. Record the count and the exit code.
3. Re-run the two appendix probes at the executing session's own HEAD and confirm facts
   2, 6 and 8 still hold. Record any drift rather than smoothing it.

### Phase 1 — red first

Write the tests **before** the fix and watch them fail. `MILESTONE_2_MASTER_OUTLINE.md`
§7's RC discipline and `P3-C2`'s precedent both require the red run to be in evidence.

1. **The member-completeness pin**, in `backend/tests/parsers/test_st_parser.py`: for
   `FB_Pump`, every member that has an implementation block has that block's text inside
   its span. Assert against the container's own text — `"Run := TRUE;" in span_text` for
   `Run`, `"Speed := rSetpoint;"` for `Speed.Get` — never against a golden number.
2. **The cross-path agreement pin**, and this is the sharpest one available: the plain
   `.st` path **already includes bodies** and the container path does not, so the two
   disagree today. Measured at authoring on `testdata/st/Sample.st`: `MAIN` spans `1..7`
   and `Add` spans `8..13`, both including their `:=` statements. Assert that a POU
   parsed from a container includes its body *just as* a POU parsed from a plain file
   does.
3. **The end-bound pin** that fact 7 shows is missing: extend
   `test_every_fb_pump_span_lands_inside_the_container` with
   `assert node.span.end_line <= len(lines)`.
4. **The bundle-level pin**, in the context tests: `_node_text` for
   `FB_AlarmManager.AcknowledgeAll` contains `GVL_Alarms.bGlobalAck`. This is the
   defect's actual symptom expressed as a test, and it is the one that matters.

### Phase 2 — the fix

1. Replace `_block_span(primary_block)` at `st_parser.py:668` and `:742` with a span built
   from the union of `decl_block` and `impl_block`. Keep `start_col` from the block that
   starts first, and keep `_block_span`'s existing empty-block handling —
   `extracted_line_count == 0` must still resolve to `container_start_line` rather than
   raising, which is the whole reason `container_start_line` is used directly
   (`:365-373`). All four block combinations must be handled: both, declaration only
   (`.TcDUT`/`.TcGVL`), implementation only (actions), neither (callers already skip).
2. **Bump `StructuredTextParser.version`** to `"1.1.0"` and update
   `test_st_parser.py:88`, in the same commit. See the trap section.
3. Green the Phase 1 tests. Confirm the five golden `start_line` pins at
   `test_st_parser.py:152-171` and the criterion-5 tests at `:227-277` still pass
   **unmodified** — if either needs editing, fact 4 is wrong and the first halt condition
   has fired.

### Phase 3 — the real model call

Under `0044` decision 1's terms, carried by fact 10.

1. Capture what will leave **before** it leaves, via `build_prompt_payload` read-only, to
   a named file. An account of what left assembled from what came back is worth nothing.
2. Ingest `testdata/project`, then `POST /generate` asking for a rewrite of
   `FB_AlarmManager.AcknowledgeAll` — the exact node the register's evidence used.
3. **The pass condition is behavioural**: the model edits the real identifier
   `GVL_Alarms.bGlobalAck`. The recorded failure was a refusal (*"the implementation block
   was not included in what I was given"*) followed, on retry, by a guess at
   `GVL_Alarms.bAcknowledgeAll`. Either recurring means the fix did not reach the bundle.
4. Capture the reply to a file and record its SHA-256. Quote from the file only (fact 11).
5. A validation-retry (`ERR_INVALID_ANSWER`) is a live possibility, not a failure — record
   the rejected replies, which `0044:110-114` calls the most informative bytes available.

### Phase 4 — the record and the register

1. Write `docs/decisions/0046-*.md` — **next free is `0046`**, confirmed against
   `docs/decisions/` at authoring. Contents per the halt section above.
2. Close `DEF-33` in `MILESTONE_2_MASTER_OUTLINE.md` §1.3 line 69: status `open` →
   closed, citing block id and commit SHA per **RC-1**, never a document path.
3. Raise as candidates in `PROGRESS.md`, do not fix here: §4.1's missing `parsers/**`
   lane row (fact 9); and the `graph_selected_code` budget figure, now that node text is
   1.71× larger, being worth a re-measurement against a real project.

### Phase 5 — evidence and close

1. `docs/verification/evidence/m2-p4d-def33-span.txt`, machine-written. Both probes'
   output, the red run, the green run, the assertion counts with exit codes, the captured
   payload and reply SHA-256s.
2. **Do not create that file until the block is genuinely closing** — an evidence file on
   disk for a row that is not `done` trips `board.ps1 -Check`'s reverse-drift rule.
3. Preflight, then `close-block.ps1 -BlockId P4-D`. Run `-WhatIf` first and confirm the
   mode line reads `LOCAL-ONLY`; halt if it reports `PUSH` or `HALT`.

## Anti-patterns — each has already cost a session somewhere

- **Do not "fix" `Speed.Get` by moving its span to the `<Get>` line.** Fact 3. The
  docstring forbidding it is correct and the union fix does not do it.
- **Do not weaken the five golden `start_line` pins** to make something pass. If they
  fail, the fix is wrong, not the test. `test_envelope_freeze.py:559-560` records a
  previous brief getting exactly this backwards.
- **Do not edit `context/sources.py`.** With a whole span, `_node_text` is already
  correct — its docstring's premise ("*the node's own source*") simply becomes true. An
  edit there is a second mechanism doing the first one's job.
- **Do not let a full-suite run's stdout into the transcript.** Narrow the scope during
  the block; the full suite runs inside preflight. Output to a file, tail it.
- **Do not run `git grep` with an embedded-quote pattern.** PS 5.1 mangles the argument
  and returns a silent false-empty; it cost `P1-B` a deleted evidence file. Quote-free
  patterns for natives, `Select-String` for the precise match, cross-check both counts.
- **`git diff HEAD` misses this block's new test files.** Use `--untracked` for any
  before/after claim.

## What is deliberately NOT owed here

- **`P4-C`** — the tag, the blueprint V2.5, the history. This row only unblocks it.
- **`DEF-31`** is already closed at `P4R-A`; **`W6-B`/`DEF-17b`** packaging is untouched.
- **Criterion 3** stays orphaned. `P3-B` established it is not owed by a Phase 3/4 row.
- **`/context/preview` still uncalled by the page**, the `/settings` stub, the two browser
  storages, the missing lossy fixture — all remain candidates.
- **No edit to `frontend/**`** (frozen), to `backend/app/graph/**` or `routes/ingest.py`
  (lane `L1` write surface — if the fix needs one, halt), or to `BLUEPRINT_V2_4.md`
  (read-only).

## Appendix — the two probes, verbatim

Both were run at `64bdf9e` with `.venv\Scripts\python.exe`, read-only, offline. They live
in the session scratchpad, not in the repository; reproduce them from here.

Probe 1 — per-node span, the exact text `_node_text` yields today, and the union that
would replace it, for `testdata/st/FB_Pump.TcPOU` and
`testdata/project/PlantLine/PlantLine_PLC/POUs/Control/FB_AlarmManager.TcPOU`. Imports
`StructuredTextParser`, `twincat_unwrap.unwrap` and `context.sources._node_text`; groups
`unwrap(path).line_map.blocks` by case-folded `member_path`; and for each group reports
`min(container_start_line)` and `max(resolve(extracted_end_line))`, falling back to
`container_start_line` when `extracted_line_count == 0`.

Probe 2 — the same union arithmetic over every `.TcPOU`/`.TcDUT`/`.TcGVL` under
`testdata/`, reporting: containers scanned, union spans past end-of-container, union
spans overlapping a sibling, and total node-span lines today versus union. Output at
authoring: `50 / 50 / 0 / 0 / 481 → 823 (1.71x)`.

**Both probes must be re-run by the executing session** (Phase 0.3) and their output piped
into the evidence file. Do not cite this appendix's numbers as the block's evidence — it
is a brief, and `CLAUDE.md`'s evidence rule is that a recorded result comes from a command
the recording session actually ran.
