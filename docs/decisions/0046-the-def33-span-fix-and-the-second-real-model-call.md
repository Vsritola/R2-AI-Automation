# 0046 — The `DEF-33` span fix and the second real model call

- **Date:** 2026-08-17
- **Status:** accepted
- **Block:** `P4-D` (brief: `docs/plans/v1-slice/P4-D.md`, authored at `64bdf9e`;
  row created by `0045` decision 7)
- **Supersedes / amends:** nothing. Extends `0044` (whose decision 1 authorised one
  real model call *scoped to the rehearsal*) and `0045` (which created the row and
  ordered it before `P4-C`'s tag).

## Context

`DEF-33` is the register's most serious open defect: a `.TcPOU` member's node span
covered its `<Declaration>` block only, so `_node_text`'s slice — the chunk the model
sees — never carried the `<Implementation>`, and an implementation edit was refused or
written against guessed identifiers. The fix is small and squarely inside
`V1_SLICE_MASTER_PLAN.md` §6.4's in-flight bar: `_member_span` unions the member's
blocks at both `_parse_container` call sites, moves no `start_line`, adds no field,
changes no schema (`GraphNode.schema.json` describes `span` as "Original source file
coordinates" — a statement about the coordinate system, not about which range is
chosen), and is pinned by tests named below. **The span change itself is not why this
record exists.**

What forces the record is the **proof**. The operator authorised a real model call to
verify the fix, and `0044` decision 1 authorised one *"during the rehearsal"* only —
it is not a standing licence. A second call touches three `run-block` §5
safety-critical surfaces at once — auth/token, the Job Object that `_run_cli`
deliberately never breaks away from (`provider.py:356-360`), and the untrusted-content
declaration (`0031` decision 5) — and CLAUDE.md is explicit that those surfaces halt
and take a decision record however reversible the change looks (`0020` decision 6).

## Decision 1 — a second real model call is authorised, on `0044`'s terms

**Q1, put to the operator at the brief's authoring gate (2026-08-17) and transcribed
here per the `P2-G`/`0038` pattern — it was not re-put to the executing session:**

> *How should the fix be proven?*

**Answered: tests plus one real model call.** The rationale taken: `DEF-33` was found
because a real model complained, and only a real model can confirm it stopped; five
earlier blocks missed the defect precisely because a canned stand-in answers as though
it had seen the code.

`0044` decision 1's terms carry over verbatim and bound the call: **no
`AUTOMATIONAI_LLM_*` variable set** (the built-in default — `anthropic_cli`,
`claude-opus-5`); **what leaves is captured before it leaves**, via
`build_prompt_payload` read-only into a named file; **synthetic `testdata` corpus
only**; one Generate press is one to three calls (`STRUCTURED_MAX_ATTEMPTS = 3`).
This authorisation is likewise scoped — to proving this fix — and is **not** a
standing licence for later blocks.

**Amended at execution (2026-08-17), twice:** the first press spent its three
attempts without a valid answer (`ERR_GENERATE_INVALID_ANSWER`), and the executing
session put it back to the operator rather than pressing again on its own authority;
**the operator authorised one further press on the same terms.** The session's
working diagnosis at that gate — a prompt-wording conflict with the JSON contract —
**turned out to be wrong**: the second press failed identically, and the CLI's own
session transcripts then showed every attempt of both presses had answered
correctly before the repository's own Stop hook displaced the answer (`DEF-36`,
registered this session). Put to the operator a second time with the corrected
diagnosis, **the on-disk replies were accepted as the proof** and no further spend
was authorised or needed. Both gates, both presses, and the misdiagnosis are part
of this record deliberately.

## Decision 2 — the egress increase is accepted

**Q2, put with the number named and transcribed here; not re-put:** the union span
grows node-span text across the 50-container `testdata` corpus from **481 to 823
lines, a factor of 1.71**. **Accepted: it is the point of the fix** — the added lines
are exactly the implementation text the model was supposed to see all along. The
8000-token request cap (`context/budget.py:41`) stands; `DEF-33`'s own evidence
measured `graph_selected_code` at 94 tokens against a 5290 budget on this corpus.
Re-measuring against a real project is raised as a `PROGRESS.md` candidate, not owed
here.

## Decision 3 — the lane-table correction, recorded rather than silently fixed

The row and the register both located this fix at "span/store/`context/**`, lane
`L1`". **The files are `backend/app/parsers/st_parser.py`** — `_block_span` builds
every node's own span there; `graph/builder.py:237` makes `Span`s only for
`UnresolvedReference` edge evidence; `store.py` persists what it is handed — and §4.1
lanes `backend/app/parsers/**` **nowhere**: the word `parsers` does not occur in
`V1_SLICE_MASTER_PLAN.md`. The correction changes nothing operationally: the row
kept its `L1` label and its single-writer discipline, because the parser feeds `L1`
directly and the executing session ran fully solo. The master plan's lane table was
**not** edited from inside this block; §4.1's missing `parsers/**` row is raised as a
`PROGRESS.md` candidate for a session whose scope covers the master plan. (The same
authoring pass corrected the register's "implementation lives at lines 29–31" to
**29–30**; line 31 is `]]></Implementation>`.)

## Decision 4 — the span change's own pins, named per §6.4

Recorded for traceability, not because the change needed a record. The fix landed at
commit `944f203f8645ab50a5bc2bd8464af5001b5d5be1`, red-first:

- **Member-completeness pin** (`test_st_parser.py`): every `FB_Pump` member with an
  implementation block has that block's text inside its span, asserted against the
  container's own text, never a golden number. Red before the fix.
- **Cross-path agreement pin** (`test_st_parser.py`): a POU parsed from a container
  includes its body just as a POU parsed from a plain `.st` file always has. Red
  before the fix.
- **End-bound pin** (`test_st_parser.py`): `end_line <= len(lines)` for every node —
  the assertion the suite was missing in both directions (every prior span pin checks
  `start_line` only). Green on both sides by design; it is the regression pin.
- **Bundle-level pin** (`test_context_node_text.py`, new): the chunk
  `build_code_chunks` produces for `FB_AlarmManager.AcknowledgeAll` contains
  `GVL_Alarms.bGlobalAck` — the defect's recorded symptom expressed as a test. Red
  before the fix.
- **`StructuredTextParser.version` `"1.0.0"` → `"1.1.0"` in the same commit**, with
  the pin at `test_st_parser.py` moved with it: no fixture byte changes, so without
  the bump an existing index would keep stale declaration-only spans and every test
  would still pass (`incremental.py:1-4`, `base.py:144`).
- **Goldens regenerated deliberately**: `end_line` widens for four `FB_Pump` members
  and the `Pragmas_DirectAddress` POU (node span and its `declares`-edge evidence
  alike), `parser_version` moves in all six files, and the diff contains nothing
  else. The five golden `start_line` pins and the criterion-5 tests passed
  unmodified, as the brief's fact 4 predicted.

## The call, as run

Recorded by the executing session, 2026-08-17. Every value below is restated from
`ev:m2-p4d-def33-span.txt`, where the machine output lives.

- **Environment:** backend started from the repository root, `AUTOMATIONAI_PROJECTS_DIR=testdata`,
  data directory in the session scratchpad, a throwaway IPC token, and **no
  `AUTOMATIONAI_LLM_*` variable** (asserted before each capture); provider therefore
  defaulted to `anthropic_cli` + `claude-opus-5`. `testdata/project` ingested (45 files).
- **Captured before it left:** press 1 payload `p4d-sent.txt`, SHA-256
  `d189947718875dc204ad8809bc4204fcc258b7b99b823e3e2eaf91417e966d4a`; press 2 payload
  `p4d-sent-2.txt`, SHA-256
  `2d771c94207458d3e47bf46f391fd11e98cf00e01eec46d9434773ba7887e1ae`. **Both carry
  `GVL_Alarms.bGlobalAck` in `graph_selected_code`** — the payload-level proof that the
  span fix reaches what leaves the machine; before the fix that section stopped at the
  declaration.
- **The presses:** `job-b80b9770` (12:29–12:35Z) and `job-a22a1061` (14:08–14:13Z),
  both `failed` with `ERR_GENERATE_INVALID_ANSWER` after three attempts each.
- **The cause is not the span fix and not the model:** all six CLI session transcripts
  show the model answering correctly — the JSON object editing
  `FB_AlarmManager.AcknowledgeAll`'s implementation with the real identifier
  `GVL_Alarms.bGlobalAck`, no refusal, no guessed `bAcknowledgeAll` — before the
  repository's blocking Stop hook, inherited through the delegated CLI's working
  directory, forced a continuation whose prose displaced the JSON from the CLI
  envelope's `result` field. Registered as **`DEF-36`** with the full mechanism;
  candidate raised; not fixed here (lane L3, `run-block` §5).
- **The behavioural pass condition is met:** canonical reply extracted from press 2
  attempt 3's transcript (`cf2d8020-…jsonl`, SHA-256
  `513aade70cb40736518557d829190931d0ed90eb060119a644655a7bc71f9d8d`) to
  `p4d-reply-extracted.json`, SHA-256
  `5b98ddd228440b5335e268d2bf71ca5cd81c2adc29a18dfcc0c838639d67163e`:
  `member_path FB_AlarmManager.AcknowledgeAll`, `block_kind implementation`, real
  identifier present, guessed identifier absent — machine-checked, and the same check
  holds on all six replies. The recorded `DEF-33` failure — refusal, then a guess —
  did not recur.
- **Spend:** two presses, six calls total; the second press operator-authorised at a
  mid-block gate, the first press's three-call budget per decision 1.

## Consequences

- The model is now shown the code it is asked to change: for every member with both
  blocks, the chunk carries declaration and implementation; `<Action>` members and
  `.TcDUT`/`.TcGVL` declarations are unchanged. `context/sources.py` is untouched —
  with a whole span, `_node_text` was already correct.
- Anyone with a previously ingested project re-indexes on next ingest via the parser
  version bump; nothing silently keeps declaration-only spans.
- `DEF-33` closes in the register citing block and commit per RC-1. `P4-C` (the
  v1.0-slice tag) is unblocked once this block's row ticks.
- Three candidates raised in `PROGRESS.md`: §4.1's missing `parsers/**` lane row,
  re-measuring `graph_selected_code` against a real project at the new span sizes, and
  the `DEF-36` transport fix (neutral working directory for the delegated CLI, and
  `stop-check.ps1`'s absent-verdict path).
- `DEF-36` registered open in `MILESTONE_2_MASTER_OUTLINE.md` §1.3: on a developer
  checkout carrying a blocking Stop hook, `/generate` cannot return an answer until it
  is fixed; a packaged install without `.claude/` in its working directory is
  unaffected.

## Not decided here

- Whether §4.1 gains a `parsers/**` lane row, and under which lane id — the candidate
  names the question; a session scoped to the master plan answers it.
- The default context budget's value at real-project span sizes — measure first.
