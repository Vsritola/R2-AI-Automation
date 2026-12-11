# 0181 — `P17-D2`'s record: the QuickScript reader — the first `script` — linked to the tag list by the shipped builder, and a block split twice at execution

- **Status:** accepted
- **Date:** 2026-09-17
- **Block:** `P17-D2`, lane `L2`, `attended`. It builds one reader: the InTouch QuickScript,
  one script per text file, `.vbi` and `.vi`. Each file becomes one `script` node — the first
  the product has produced — or one `function` node for a QuickFunction, in domain `hmi`, and
  its references link to the tag list's `hmi_tag` nodes through the builder that already ships.
  **Not an envelope row:** no path, operation, schema or warning code reaches `contracts/`
  (brief F21, `git grep -n -e WARN_ -- contracts/` exit 1). **Not lane L1:** nothing under
  `backend/app/graph/` is in the block diff (brief E7).
- **Model:** Opus 5 (`claude-opus-5`) in every execution session — Q5's answer and `0175`
  decision 7's default. No frontier floor applies: the row touches no `run-block` section 5
  surface. The brief was authored on Fable 5.1 (`claude-fable-5-1`), the operator's per-row
  override under `0175` decision 7.
- **Decided by:** the operator, at the brief's authoring gate on 2026-09-17, in five
  plain-language determinations Q1 to Q5 (decisions 1 to 5), Q1 put alone and first. All five
  are binding and **none was re-put**. The brief's fifteen derived determinations drew no
  objection before execution. Six more questions were put and answered during execution: the
  split (decision 6), three corrections to what the brief said of the shipped builder
  (decisions 7 to 9, X1 to X3), precheck F5 at the continuation (decision 10), and a second
  split (decision 11).
- **Helpers:** none. Both session prompts so far forbade them in the same words — *"Solo, no
  helpers: no subagents, no Workflow, no skill fan-out, even if ultracode is on"* — and in the
  second session ultracode was flagged on and the prompt governed.
- **Executed in three sessions.** The first wrote the code half, committed as `0a927d2`, and
  the hand-off, the brief's section *"Carried in from P17-D2's first execution session"*,
  `9965521`. The second — this record's — ran the refutation read, the ten drills and the
  after digests, trued the board row and wrote this record, then split again before the
  evidence. The third assembles the evidence and closes. All run under `0176`'s LOCAL-ONLY
  pause: no push, no ledger entry, no CI watch. The block's opening commit is
  `OPEN=93037b4ace9d050cf89e09ec1e1266cec6ebdacf` in every session.
- **Supersedes / amends:** **amends `0175` decision 8** — its row count, twenty-one at `0175`
  and twenty-four after `0180`, becomes **twenty-six**: `P17-D3` and `P17-S`, added at this
  brief's authoring gate (decisions 1 and 2). The Phase 17 header was changed at authoring, in
  `93037b4`. **Amends `0178` standing obligation 1**, a second time after `0180`: no parser
  row is the first reader of its own rule page — the reader of every page is `P17-S` — and the
  `quickscript` page and its default are `P17-D3`'s, not this row's. `P17-E`, `P17-F` and
  `P17-G` keep adding their pages and defaults. **Amends `0180` decision 1**, which moved the
  `quickscript` page, its default and being its first reader from `P17-D` to `P17-D2`: the page
  and default move on to `P17-D3`, and the reading to `P17-S`.

---

## Context — measured at execution

**The first session**, 2026-09-17, opened at `OPEN` with `git status -sb` reading `ahead 16`,
`board.ps1 -Check` PASS at 242 rows and the last record `0180`. `brief_check.py validate` read
VALID and `precheck.py` 29 OK, each fact's output read against its claim's numbers.

**This session** opened at `CONT=9965521fdcd0052d4988549c08c07d8648ca85be`: `ahead 18`, HEAD's
parent `0a927d2` and its parent `OPEN`; `P17-D2` `todo` with `proof:-`; `P17-D3` and `P17-S`
`todo`, `spec:-`; the last record `0180`; `GITHUB_PAUSED.md` line 3 beginning
`**Mode: LOCAL-ONLY.**`; board PASS at 242 rows; the first session's captures folder
`C:/Users/maddv/Projects/R2-AI-p17d2-captures/` with `SHA256SUMS.txt` digesting to
`846ecbd4ed3c37818582e8259fcc13d54bc8b25117abb920376439e3372af29a` and 31 of 31 OK; the base
worktree `C:/Users/maddv/Projects/R2-AI-p17d2-base` detached at `OPEN`, clean.

`validate` read VALID. `precheck` read **20 OK, 9 DRIFT**. Eight drifts were the ones the
hand-off expected from `0a927d2`, each read against `git show 0a927d2`:

- **F1** — a third import (line 47) and a third registration line (line 82);
- **F2** — the census pin names three readers (line 117) and the collected-set pin adds
  `.vbi` and `.vi` (line 134);
- **F3** — no `QuickScriptParser` placeholder, no *"four"* sentence, 0 `NotImplementedError`,
  0 *"Implementation lands in Wave 6"*; `test_rule_library.py` line 186 unchanged;
- **F10** — one producer of `NodeKind.SCRIPT`, `quickscript_parser.py` line 739;
- **F12** — the nine equivalence projects still hold 0 `.vbi`, `.vi` or `.txt` files (exit 1);
  the repository now tracks 4 `.vbi`/`.vi`;
- **F13** — 15 matching paths, the seven new ones all `0a927d2`'s;
- **F17** — `testdata/README.md` lines 9 and 10 name `intouch/` and `quickscripts/`, and
  `testdata/quickscripts/` tracks 5 files;
- **F29** — `quickscript_parser.py` is 804 lines; *"42-line stub"* still prints 3 in the
  read-only blueprint.

**The ninth drift, F5, was not on the hand-off's list** and is decision 10. F4, F6, F7, F8 and
F11 read OK; F18 printed `0180`, so this record is `0181`; F25's script digest matched.
Precheck's limit applies to F25 and F19: they read state the tree does not decide, so OK there
means *did not change*.

---

## Decision 1 — Q1: split `P17-D2` into two rows, reader first

**Answered at the authoring gate: *"Two rows, reader first (Recommended)"*.** Put alone and
first, because it changed which row every later answer applies to, with an estimate by parts of
about 260k tokens for the row as written at `e17bbee`, against `0161` decision 18's 200k target
and 300k ceiling.

**As applied at authoring, in `93037b4`, unchanged here:** `P17-D2` is the reader, its
registration, the fixtures and the equivalence proof, about 220k by parts (the option's number,
binding); a new row `P17-D3` (`L2`, `dep:P17-D2`) takes the `quickscript` rule page, its
default in `DEFAULT_RULE_SETS` and the three pin files, about 85k; `P17-H` depends on `P17-D2`
only; the Phase 17 header reads twenty-six rows with Q2's row. **Costs stated and accepted:**
one more row, and this row still above the 200k target. **Declined:** one row at about 260k,
and the page first.

## Decision 2 — Q2: no reader yet; one later row reads every page into the prompt

**Answered: *"No reader yet; one later row for all languages (Recommended)"*.** About `P17-D3`,
and **binding on it.**

**As applied at authoring, in `93037b4`:** `P17-D3` ships the page and its default with a pin
that the page loads and the default resolves, and no reader; a new row `P17-S` (`L3`,
`dep:P17-B,P17-D3`) adds the prompt-side reader for every language at once — the reader `0178`
Q7 declined, with the costs stated there — **safety-critical: own record, `attended`, frontier
floor** (`0175` decision 7); `P17-E`, `P17-F` and `P17-G` no longer call themselves the first
reader of their page. **Costs stated and accepted:** until `P17-S` lands, changing the
selection on `/config/rules` still changes nothing an engineer can see; `0178` standing
obligation 1 is amended a second time. **Declined:** `P17-D3` appending the active page to the
prompt, and the reader stamping the page id on its nodes.

## Decision 3 — Q3: the reader collects `.vbi` and `.vi`, one script per file

**Answered: *".vbi and .vi, one script per file (Recommended)"*.**

**As applied:** the reader claims `.vbi` and `.vi`, both well-formed and unclaimed (F5); a file
holds one script, with an optional header; any other file with those endings yields one
`WARN_QUICKSCRIPT_NOT_A_SCRIPT`. **Costs stated and accepted:** `.vi` is also LabVIEW's binary
ending, so such a file in a loaded folder yields one note per load (a binary LabVIEW-like `.vi`
is one of the not-a-script test cases); nothing in the vendor's toolchain writes these files.
**Declined:** `.txt` as well, and `.txt` only.

## Decision 4 — Q4: hand-written fixtures, plus a check-later note

**Answered: *"Hand-write it, plus a check-later note (Recommended)"*.**

**As applied:** four scripts under `testdata/quickscripts/`, hand-written in the syntax of the
vendor's 2007 guide, copying no example, one script per file, stored CRLF under
`testdata/** -text`, referencing the tag list's tag names; `testdata/quickscripts/README.md`
names every source as unverified. Nothing is vendored. The check-later candidate landed at
authoring (below). **Cost stated and accepted:** the first real script may use forms the guide
does not show. **Declined:** a real script supplied by the operator.

## Decision 5 — Q5: the executing model is Opus 5

**Answered: *"Opus 5 (Recommended)"*.** `0175` decision 7's default; every execution session
ran on `claude-opus-5`. `P17-D3`'s model goes to its own gate.

## Decision 6 — the split at execution: *"Split here (Recommended)"*

**Put as asked, verbatim from the first session's transcript:**

> **Question** (header `Split`): This session has passed the 300k size line (about 308k) and the record isn't written yet, so the brief says stop and ask you how to split. Where things stand: the reader, its 28 tests, the 4 hand-written scripts and their README, the registration with its 3 moved pins (each watched failing first), the ingest test (2 cases, links to the tag list proven, no network edges), and the testdata README edit are all written and passing. Nothing is committed. Still to do: the existing suites, ruff and mypy, the prose check, the 10 mutation drills, the after-digests over the 9 projects, the board row, record 0181, the evidence, preflight and the close. How should I split?
>
> Options put:
> 1. *"Split here (Recommended)"* — As P17-C did: run the existing suites, ruff and mypy now; commit the finished code, tests, fixtures and both README edits locally (checked against the brief's write list); copy this session's captures to an out-of-tree folder with their SHA-256s; write the hand-off (your three answers today, the choices made, what remains) into the brief. P17-D2 stays todo. A fresh Opus 5 session does the drills, digests, record, evidence and close. Pro: the rest runs with a clean context. Con: the watched-failing captures can't be re-run, so the evidence cites them from the captures folder (the drills are the repeatable equivalent).
> 2. *"Finish in this session"* — Carry on past the line to the close. Pro: one session, no hand-off. Con: goes against the size rule, and the remaining work (drills, record, evidence) is roughly 100-150k more, so the session could approach 450k with a real risk of losing earlier detail.
> 3. *"Stop, commit nothing"* — Leave everything uncommitted in the working tree and stop; the next session picks it up. Pro: nothing lands before it is fully proven. Con: uncommitted work is fragile, and the next session starts from a dirty tree with no recorded hand-off.
>
> **Answered, verbatim:** *"Split here (Recommended)"*

**As applied.** The first session committed the code half locally as `0a927d2` — exactly eleven
paths, `staged-check` PASS on 11, after E6's suites (607 passed, 1 skipped), `ruff check
backend/` and `mypy` — and wrote the hand-off into the brief as `9965521`. `P17-D2` stayed
`todo` and `PROGRESS.md` was untouched. Its captures are untracked and machine-local:
`C:/Users/maddv/Projects/R2-AI-p17d2-captures/`, 31 files with `SHA256SUMS.txt`
(`846ecbd4ed3c37818582e8259fcc13d54bc8b25117abb920376439e3372af29a`).

**What the split costs the evidence, stated so no reader mistakes it:**

- **The watched-failing-first captures cannot be re-run.** They are intermediate states that no
  longer exist: the four arms removed (not-a-script, dotfield, `CALL`-only and unbalanced cases
  failing 4 of 4, `cap/07c`), `OPEN`'s placeholder list against the rewritten reader (1 failed,
  23 passed, `cap/08a`), and the two moved pins against the two-line table (2 failed, 21 passed,
  `cap/08a`). The evidence embeds them from the captures folder with their SHA-256, labelled
  untracked. **The ten drills (below) are the repeatable equivalent.**
- **Every staged-set proof the brief writes against `git diff --cached "$OPEN"`** covers
  `0a927d2` only because `OPEN` is the block's opening commit and not a later session's HEAD.
  No session sets `OPEN` from its own HEAD.
- **Known imperfections in the first captures, stated rather than patched:** `cap/07b` is raw
  pytest output without its command line; `cap/04` holds git's CR-separated worktree progress;
  `cap/06`'s non-ASCII `grep -P` exited 2 on the C locale and proves nothing; `cap/10`'s
  `cat -A` view shows no `^M` because MSYS `sed` strips CR on output, and its byte counts are
  the gate.

## Decision 7 — X1: a script's link to a tag is made at rung 1, 1.0

**Put as asked, verbatim from the first session's transcript:**

> **Question** (header `Link level`): The brief expects a script's link to a tag to be stored at 0.8 confidence (the 'near match' step). I tested the linker that already ships: when a script names a tag the way the tag list spells it (any capitalisation), the link is made at the first step, at 1.0 confidence. Only a spelling that differs by an underscore gets 0.8. The reader is the same either way; only the number the ingest test checks and the record states changes. What should the test check?
>
> Options put:
> 1. *"Check 1.0, record it (Recommended)"* — The test pins what the shipped linker actually does (1.0), and the record names the brief's 0.8 as a correction. Pro: no extra work, the proof matches reality. Con: exit criterion E4 is met with a corrected number, a stated deviation.
> 2. *"Check 1.0 and one 0.8 link"* — As above, plus one script reference deliberately spelled with an extra underscore (e.g. Tank_1_Temp) so a 0.8 link is proven too. Pro: both link levels proven. Con: a deliberately 'misspelled' tag in otherwise clean hand-written fixtures, and a little more work.
> 3. *"Stop the block"* — Halt now, before any code, so E4 and determination 7 are re-authored first. Pro: brief and proof agree exactly. Con: a fresh authoring pass for a one-number correction; nothing is built this session.
>
> **Answered, verbatim:** *"1.  Ensure that the stated deviation is later reviewed to ensure the feature meets expectations"*

**As applied.** The brief's E4 and determination 7 said a script's `reads` entry resolves to the
tag list's `hmi_tag` at rung 2, `CONFIDENCE_NORMALIZED`. A probe of the shipped builder showed
otherwise: rung 1 re-derives each candidate's id with the reference text as its qualified name,
an `hmi_tag`'s qualified name is its own name, and `hmi` folds case, so `TankLevel` in any case
resolves at rung 1, `CONFIDENCE_EXACT`, and only `Tank_Level` reaches rung 2. The ingest test
checks `CONFIDENCE_EXACT`. Determination 6's dotfield rule is unaffected: a whole `Tag.Field`
would still meet rung 2's trailing-segment match (F8). **The answer's second clause is owed:** the
candidate *Review `P17-D2`'s three execution-time corrections* carries it.

## Decision 8 — X2: a header whose `@ScriptType` is unknown is ignored whole

**Put as asked, verbatim from the first session's transcript** (asked in the same call as X1):

> **Question** (header `Bad header`): The brief says two slightly different things about a script header whose @ScriptType is not a known type. Determination 4 says only the type becomes 'unknown'; exit criterion E3 says the header is ignored with a warning (the warning is named HEADER_IGNORED). The difference is whether the header's @Name is still used as the script's name. Which reading?
>
> Options put:
> 1. *"Ignore the whole header (Recommended)"* — An unknown @ScriptType makes the reader treat the file as having no header: name from the file name, type 'unknown', one warning. Pro: matches E3 and the warning's own name. Con: a script with a good @Name but a mistyped type loses its name.
> 2. *"Keep the name, drop the type"* — The @Name and other fields are kept; only the type becomes 'unknown', with the warning. Pro: matches determination 4's narrower wording and keeps a usable name. Con: the warning called HEADER_IGNORED then ignores only one field.
>
> **Answered, verbatim:** *"1. but let's also review this later to ensure this feature doesn't cause issues with good files ."*

**As applied.** An unknown `@ScriptType` makes the header ignored whole: the name comes from the
file's stem, the type is `unknown`, `header` is empty, and one `WARN_QUICKSCRIPT_HEADER_IGNORED`
is noted. Pinned by `test_a_header_naming_an_unknown_type_is_ignored_whole_with_a_warning`. The
answer's review clause is carried by the same candidate.

## Decision 9 — X3: the scripts loaded alone yield one `calls` link

**Put as asked, verbatim from the first session's transcript:**

> **Question** (header `Alone links`): One more slip of the same kind. The brief says that when the four scripts load on their own (no tag list), they link to nothing. But the window script CALLs the QuickFunction, and both sit in the same folder, so the shipped linker will join those two even without the tag list: one 'calls' link, and still no links to tags. The reader is unchanged either way. What should the scripts-alone test check?
>
> Options put:
> 1. *"One call link, record it (Recommended)"* — The test checks the scripts alone produce the file-to-script links plus exactly one call link (window script to QuickFunction) and no tag links. The record names the brief's 'link to nothing' as a correction, added to the same later review. Pro: matches the shipped linker; fixtures stay as the brief fixed them. Con: another stated deviation from E4.
> 2. *"Stop the block"* — Halt so E4 is re-authored first. Pro: brief and proof agree. Con: a fresh authoring pass; nothing is built this session.
>
> **Answered, verbatim:** *"One call link, record it (Recommended)"*

**As applied.** `testdata/quickscripts` loaded alone yields four `declares` edges and one `calls`
edge, from the window script to the QuickFunction beside it, and no `reads` or `writes` edge. The
brief's E4 and *"What this block is"* item 3 said the scripts alone link to nothing; the
candidate set is the whole project (F7), so the `CALL` resolves. Carried by the same candidate.

## Decision 10 — precheck F5 at the continuation: *"Carry on, record it (Recommended)"*

The session prompt listed the drift expected from `0a927d2` (F1, F2, F3, F10, F12, F13, F17 and
F29) and said drift in F4, F5, F6, F7, F8 or F11 is a halt. **F5 drifted.** Measured before the
question was put: all seven of F5's matched lines are byte-identical at `OPEN` and in the working
tree once their line numbers are cut (`cmp` exit 0, 7 lines each), moved down by 1 from line 56
and by 2 from line 155 — by the import `0a927d2` added at line 47 and the registration line at
line 82. The only lines `registry.py` changed between `OPEN` and the working tree are those two
and the docstring's *"four"* to *"three"*. The hand-off missed F5 because its `rederive` greps a
file the code commit changed, with `-n`.

**Put as asked, verbatim from this session's transcript:**

> **Question** (header `F5 drift`): Precheck flagged F5, the registry's refusal checks, as changed. Your prompt says that is a stop. What changed is only where the checks sit in the file: all seven check lines are character-for-character the same, and they moved down by one or two lines because the code commit 0a927d2 added two lines above them (the import and the new registration line). The list of expected changes in the hand-off missed F5 because F5 reads registry.py with line numbers. Nothing about how the registry refuses a bad reader has changed. Carry on, or stop?
>
> Options put:
> 1. *"Carry on, record it (Recommended)"* — Proceed with the block. The record and evidence state F5 as a reasoned exception: line numbers only, explained by 0a927d2's two added lines, text proven identical by a byte compare. Con: your stated rule is not followed to the letter, and the hand-off's list was incomplete.
> 2. *"Stop the block"* — Halt now as the prompt says. P17-D2 stays todo, nothing is committed, and the next session starts with a corrected expected-drift list. Con: a whole session spent to re-run the same checks, with no change in what they show.
>
> **Answered, verbatim:** *"Carry on, record it (Recommended)"*

**As applied:** the block carried on; F5 is recorded here and in the evidence as a reasoned
exception, precheck's own second route (*"Halt under run-block SKILL.md section 7, or record a
reasoned exception in this block's evidence"*). How the registry refuses a reader is unchanged.

## Decision 11 — the second split: *"Write the record, then split (Recommended)"*

**Put as asked, verbatim from this session's transcript:**

> **Question** (header `Split`): This session is at about 278k tokens and will pass the 300k line before the evidence is assembled, which is where your prompt says to stop and ask. Done so far, all clean: state checked, the prose check (one test docstring fixed), the 10 drills (10 caught, all restored), the after-digests over the 9 projects (110 lines compared, 0 differing), and the board row plus the review candidate (edited, not committed). Still to do: record 0181 (the biggest piece, and the one that needs today's answers, drill results and digests in view), the E1-E12 proofs, the evidence file, preflight and the close, about 100k more. How should I split?
>
> Options put:
> 1. *"Write the record, then split (Recommended)"* — This session writes record 0181 and checks it against its sources, commits the docstring fix, the board edits and the record locally, copies its captures to an out-of-tree folder with SHA-256s, and appends a hand-off to the brief. A fresh Opus 5 session runs E1-E12, assembles the evidence, runs preflight and closes. Pro: the record is written while everything it records is in view; the evidence is mechanical from saved captures. Con: this session goes to about 320k, past the line by about 20k, and there is a third session.
> 2. *"Split here"* — Commit only the docstring fix now, save the board edits and captures out of tree, and append a hand-off. A fresh session writes the record, the evidence and closes. Pro: stops at the line. Con: the next session must rebuild the record's content from captures and the brief, which costs more in total, and the record is the part that most needs this session's context.
> 3. *"Finish in this session"* — Carry on to the close without splitting. Pro: one close, no hand-off, no third session. Con: goes against the size rule, ending around 380k, with a real risk of losing earlier detail.
>
> **Answered, verbatim:** *"Write the record, then split (Recommended)"*

**As applied.** This session wrote this record, trued the board row and added the review
candidate, and committed them with the refutation read's docstring fix, locally; copied its
captures out of tree with their SHA-256; and appended a second hand-off to the brief. The third
session runs E1 to E12 against `OPEN`, assembles the evidence, runs preflight and closes. **What
this split costs the evidence:** this session's drill, E5 and refutation captures are cited from
the out-of-tree folder, labelled untracked; the drills and E5 remain re-runnable, and the kept
base worktree stays until the close.

**The sizing finding.** The brief's ~220k estimate by parts left out this harness's own preamble,
about 83k tokens before the first tool call. The first session reached about 308k with the code
half done; this session, handed a remaining estimate of about 150k on top of that preamble,
reached about 278k with the record not yet written. Rows sized against `0161` decision 18 should
count the preamble.

---

## The shape, as applied

```
backend/app/parsers/quickscript_parser.py        (the stub rewritten in place, 804 lines at 0a927d2)

WARN_QUICKSCRIPT_NOT_A_SCRIPT, WARN_QUICKSCRIPT_UNBALANCED_BLOCK, WARN_QUICKSCRIPT_UNTERMINATED,
WARN_QUICKSCRIPT_HEADER_IGNORED, WARN_QUICKSCRIPT_INTERNAL_ERROR

class QuickScriptParser
  __init__(self, project_root: Path | None = None)
  name      -> "quickscript"
  version   -> "1.0.0"
  suffixes  -> (".vbi", ".vi")
  can_parse(path) -> path.suffix.casefold() in self.suffixes       reads nothing
  parse(path) -> ParserResult                                      only OSError from reading the bytes propagates

backend/app/parsers/registry.py
  REGISTRATIONS = (
      ParserRegistration(StructuredTextParser, (".tcpou", ".tcdut", ".tcgvl")),
      ParserRegistration(InTouchTagListParser, (".csv",)),
      ParserRegistration(QuickScriptParser, (".vbi", ".vi")),
  )
```

## The five `WARN_QUICKSCRIPT_` codes

Recorded here, as `base.py` requires of an added code. Each matches `WARN_CODE_PATTERN`
(`^WARN_[A-Z0-9_]+$`). None is on the wire, and none is in `contracts/` (F21).

| Code | When | Stage and effect |
|---|---|---|
| `WARN_QUICKSCRIPT_NOT_A_SCRIPT` | the decoded text holds a NUL, or the text outside comments and strings holds no `;`, or its first non-blank character does not open a name | span `None`, stage `chunk_index`; no node; a lossy-decode note already held is kept beside it |
| `WARN_QUICKSCRIPT_UNBALANCED_BLOCK` | an `ENDIF` or `NEXT` whose innermost open block is not its kind, or an `IF` or `FOR` left open at the end | one note per imbalance, then `fall_back_to_regex`: stage `regex_chunk`; references still read |
| `WARN_QUICKSCRIPT_UNTERMINATED` | a `{` comment or `"` string that never closes | span its opening line; `fall_back_to_regex`; nothing after the opening character is read |
| `WARN_QUICKSCRIPT_HEADER_IGNORED` | the header's `@ScriptType` is not a known type (the whole header ignored), or a field other than `@Param` repeats (first value kept) | non-degrading note, span the field |
| `WARN_QUICKSCRIPT_INTERNAL_ERROR` | any exception after the byte read | the only warning; one line naming the exception type and text; zero nodes; stage `chunk_index` |

## The fifteen determinations, as applied

1. **A `Parser`, registered like any other**, the stub rewritten under its own name; removed
   from `_PLACEHOLDERS`, which is three, and the three sentences say three. As written.
2. **Decoding** `utf-8-sig`, `cp1252`, lossy `utf-8`, the lossy rung noting
   `WARN_ENCODING_REPLACED` and calling `fall_back_to_regex`; mirrored, not imported. Parity
   with the ST reader pinned by `test_the_decode_ladder_matches_the_st_readers`. As written.
3. **Recognition** on the masked text: no NUL, at least one `;`, a first non-blank character
   opening an identifier `[A-Za-z_$][A-Za-z0-9_$]*`. The note has span `None` and stage
   `chunk_index`, with no tracker fall-back row. An empty file and a UTF-16 file are not
   scripts. As written. The wider tagname alphabet is stated, not solved.
4. **The header**, the first comment when it opens `{>`, `@Field value` lines matched
   case-insensitively, `@Param` as a list. **Amended by X2** (decision 8): an unknown
   `@ScriptType` ignores the whole header, not only the type. The eight types, and the
   community spellings `KeyScript`, `DataChange` and `Application-Script`, per in-flight choice 4.
5. **Statements**, split at `;`, whole-word `THEN` and `ELSE`, and after a `FOR` line.
   `CALL` is the only source of `calls`; `name(` and a statement `name <one token>` are
   `builtin_calls`, per in-flight choice 1.
6. **References** in `0016` Q2's entry shape; a dotted token emitted as the text before its
   first dot, the whole into `dotfields`; `Name:Item` into `remote_references` only; `$`
   system tags kept; `string_literals`, `dims`, `params`, `builtin_calls`, `dotfields` and
   `remote_references` are not harvest keys. Spans 1-based lines, 0-based columns, over lines
   ending at a line feed. As written.
7. **What a script becomes**: one `file` node, one `script` node (`function` for
   `quickfunction`), one `declares` edge at `CONFIDENCE_EXACT`. **Amended by X1** (decision 7):
   the builder's link to a tag spelled as the tag list spells it is rung 1, `CONFIDENCE_EXACT`.
   **Amended by X3** (decision 9): the scripts alone yield one `calls` edge.
8. **Balance**: each imbalance one note and one fall-back, per in-flight choice 6; a balanced
   file is `structured`. The later-version single-`ENDIF` `ELSE IF` warns. As written.
9. **The project** is `project_root.name` when supplied, else `path.parent.name` (`0180` Q4).
   As written.
10. **Unterminated comment or string**: masked to the end of the file, noted at the opening
    line, `fall_back_to_regex`, nothing read after it; recognition runs on what was masked. As
    written.
11. **Never raises**: the body after the byte read inside `except Exception`; no suppression
    comment (ruff's default rule set has no broad-except rule, F16). Exercised by an injected
    fault, per in-flight choice 7.
12. **Registration and the pins**: one import and one line in `registry.py`, the docstring's
    *"four"* to *"three"*; the census pin `test_the_registry_census_names_exactly_three_readers`;
    the collected-set pin `test_ingest_collects_exactly_the_container_csv_and_script_endings`
    (the three containers casefolded plus `.csv`, `.vbi`, `.vi`; `.st`, `.exp`, `.txt` absent);
    `_PLACEHOLDERS` three. Each watched failing first, per in-flight choice 9.
13. **The fixtures**: `Overview_OnShow.vbi`, `ScaleFlow.vi`, `BatchCount_DataChange.vbi`,
    `Startup.vi`, CRLF, byte-counted (CR 22, 11, 14 and 3, each equal to its LF count), per
    in-flight choice 8. Clean: every failure case is built in `tmp_path`.
14. **Tests are new files**: `test_quickscript_parser.py` (28 cases) and
    `test_ingest_quickscript.py` (2 cases). As written.
15. **`testdata/README.md`** line 9 replaced by two lines, `intouch/` and `quickscripts/`,
    stored CRLF (CR 23, LF 23). As written.

## The nine choices applied in flight by the first session, with what pins each

Each is reversible and adds no contract. Verbatim from the hand-off, `9965521`:

> 1. `CALL` before a name anywhere, statement or expression, is a `calls` entry; any other
>    `name(` anywhere is `builtin_calls` (determination 5 names statement forms only) --
>    `test_only_a_call_statement_or_expression_yields_calls`.
> 2. A `@Param` name is the first identifier-shaped word of its value that is not one of the
>    four type names -- `test_a_quickfunction_parameter_name_is_the_first_word_not_a_type`.
> 3. A header with no `@ScriptType` keeps its `@Name`, type `unknown`, no warning --
>    `test_a_header_without_a_script_type_keeps_its_name`. A header line not starting `@` is
>    ignored silently; a trailing `{<` is cut from a value.
> 4. The shape's comment says *"not one of the nine"*, determination 4 lists eight: applied
>    as the eight plus the three community spellings, `unknown` being the ninth
>    `script_type` value and never accepted from a header --
>    `test_the_community_spellings_fold_to_the_script_types`.
> 5. A `string_literals` entry's text is the content without its quotes, its span the literal
>    with them; `dims` entries are `{text, span}` --
>    `test_the_window_scripts_references_land_in_their_keys`.
> 6. Each imbalance is its own note and its own `fall_back_to_regex`; a closer whose innermost
>    open block is the other kind pops nothing; a block left open warns at span
>    `(line, 0, line, 0)` -- `test_an_unbalanced_block_warns_lowers_the_stage_and_still_reads`.
> 7. The never-raise arm is exercised by an injected fault (`_mask` monkeypatched to raise)
>    over garbage bytes, because no input found makes the reader's own code raise; drill 10
>    removes the arm and runs that test --
>    `test_an_internal_error_on_garbage_takes_the_never_raise_arm`.
> 8. The fixtures: `@Name BatchCounted`, not `BatchCount` (a script named as a tag would make
>    every read of that tag ambiguous at rung 1); the local `Pass`, not `Step` (a keyword);
>    `SQLInsert(ConnectionID, "BatchLog", "BatchBindList")` as the call with two literals.
> 9. Watched failing first, in this order: the reader was written whole (SHA-256 `85e7f976...`),
>    the four arms were removed by four recorded edits, the not-a-script, dotfield, CALL-only
>    and unbalanced cases failed 4 of 4, and the arms were restored byte-identical (the same
>    digest). The placeholder list was watched failing by running `$OPEN`'s
>    `test_parser_registry.py` against the rewritten reader (1 failed, 23 passed:
>    `QuickScriptParser` no longer a placeholder); the census and collected-set pins failed
>    2 of 23 against the two-line table, then 23 passed with the line.

## The choices applied in flight by this session

Each is reversible and adds no contract.

1. **The refutation read changed one docstring.** `test_quickscript_parser.py`'s unbalanced
   case said *"the later versions' `ELSE IF` with one `ENDIF`"* as fact; the brief's
   check-later candidate and `testdata/quickscripts/README.md` hold it as what later versions
   *reportedly* accept, from one secondary page. It now reads *"the `ELSE IF` with one `ENDIF`
   that later versions reportedly accept"*. No assertion moved; the module re-ran 28 passed and
   stayed LF (CR 0, LF 620). Pinned by nothing, because it is prose.
2. **The drills' mutations**, each a byte-level substitution asserted unique: drill 2 disables
   all three recognition checks (NUL, `;`, first token); drill 6 moves both `builtin_calls`
   sites into `calls`; drill 10 replaces the `try`/`except` with an unconditional call. Pinned
   by the drills themselves.
3. **`PROGRESS.md` was edited at byte level** by a script asserting each target unique, not by
   an editing tool, and byte-counted before and after (CR 0 both; LF 2253 to 2255).
4. **X1 to X3 are recorded from the first session's transcript**, not the hand-off's
   paraphrase: the question text and option descriptions were extracted from the
   machine-local transcript file by a script, and the evidence carries that extraction.
5. **This record's verbatim blocks were filled from their sources by a script**: the questions
   from the transcripts, the first session's in-flight list from the brief at `9965521`, the
   two rows and the candidate from `PROGRESS.md` at `OPEN`, the web findings from the brief at
   `OPEN`, and the E5 lines from this session's after run.

## Mutation drills, as run by this session

Each drill substituted bytes in its file, ran its named test and saw it fail, wrote the original
bytes back, and compared `git hash-object` with the index blob (`git rev-parse :<path>`). Both
drilled files equalled their index blobs before the first drill and after the last:
`quickscript_parser.py` `e1c347feb03818ae1f4323833fb0f551ee4b9caf`, `registry.py`
`3c11c1e01d9501ee165cb7369de322324934879d`. The ten named tests passed before the drills (10
passed), and the two modules whole after them (51 passed).

| Drill | Test | Failed with |
|---|---|---|
| 1 registration line removed | the census pin and the collected-set pin | both FAILED; `assert 2 == 3` |
| 2 recognition removed | the not-a-script case | `prose.vbi` yielded nodes |
| 3 not-a-script note dropped, a silent skip | the not-a-script case | the note count, on `prose.vbi` |
| 4 dotfield rule removed | the dotfield case | `['Tank.Alarm', 'Level'] == ['Tank', 'Level']` |
| 5 locals not excluded | the `DIM` case | `reads` held the locals |
| 6 standard-function calls merged into `calls` | the `CALL`-only case | `calls` held `StringLen` |
| 7 balance check disabled | the unbalanced case | the codes, on `no_endif.vbi` |
| 8 header parse disabled | the name-from-header case | `header` came back empty against the fixture's fields |
| 9 project from the parent folder even with a root | the project case | `{'scripts'} == {'LineOne'}` |
| 10 `except Exception` arm removed | the never-raises case | `RuntimeError: injected` escaped |

**10 run, 10 caught, 10 restored byte-identical to the index.**

## The equivalence proof — E5, as run by this session

The digest script is `0179`'s `e5_digests.py`
(`365902719e224d70272bb23111aaed32d0db7eb0bec3c55cc4997018c0488548`) with one entry,
`("testdata", "intouch")`, appended to `PROJECTS` by the first session: `e5_digests_nine.py`,
**`34b2873e39cc0683688dad751a56e7c872f14035cbccb333ba615b999386910e`**, copied from the captures
folder and checked against that digest, with `diff` showing the one added line. It was compiled
with `.venv`'s interpreter (Python 3.11.15) and run twice at this session's moment:

- **base:** from the kept worktree at `OPEN`, cwd and `PYTHONPATH` both the worktree;
- **after:** from the working tree, whose reader and registry equal their committed blobs.

**Every line but `CWD` and `TREE` is equal: 110 compared, 0 differing** — 81 `DIGEST` pairs
(9 projects × 9 tables), 9 `SRCBYTES`, 9 `SUMMARY`, 9 `PARSER`, `PYTHON` and `E5-DONE`. The after
run also equals the first session's baseline, `cap/05_e5_base.txt`, line for line (110 compared,
0 differing), and so does this session's baseline. With `CWD` and `TREE` removed, all three
outputs digest to `fcf7370741d76b61e0099bc803e32fc7950d63488c4262497bb924b71d50efe6`. Every
TwinCAT project's `PARSER` line reads `st 1.2.0`, and the tag list's `intouch_tags 1.0.0`. Tables
that hold 0 rows in every project prove only that they are still empty. The after run's lines,
verbatim:

```
PYTHON 3.11.15
SRCBYTES testdata/project/PlantLine files=47 sha256=a65f7adf007b7aec7d52d490fb92704864773a2e79e372c5c42d8187dd0b101f
SUMMARY testdata/project/PlantLine collected=45 indexed=45 warnings=0 project=PlantLine
DIGEST testdata/project/PlantLine aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/project/PlantLine edges rows=112 excluded=- sha256=f97411f1420502ae6d638678b9bb8cff20b2293ca3b10097f9ea047ba463bdad
DIGEST testdata/project/PlantLine files rows=45 excluded=indexed_at sha256=f3a1a4ceaefe024d0557bc37663c9ae36d2af1a61adca7b6f061c9d473a2ed03
DIGEST testdata/project/PlantLine ingest_warnings rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/project/PlantLine node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/project/PlantLine node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/project/PlantLine nodes rows=95 excluded=- sha256=6cf4c0bf93db91372223fae14f29c2cd977323a1a3a09c8a6da7af81eafcd8cc
DIGEST testdata/project/PlantLine schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/project/PlantLine sqlite_sequence rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
PARSER testdata/project/PlantLine name=st version=1.2.0 files=45
SRCBYTES testdata/multiplc files=9 sha256=6877ec7db9a180b8a964843971a2ac52b86dcad22edc9ab611a155bd9afb303f
SUMMARY testdata/multiplc collected=6 indexed=6 warnings=0 project=multiplc
DIGEST testdata/multiplc aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/multiplc edges rows=9 excluded=- sha256=c6b64b388887514d56eef5643d9e3a43f7ed98773ec11bc1c9903e6adf93304a
DIGEST testdata/multiplc files rows=6 excluded=indexed_at sha256=c6e451a6541061c1ce8ae67da0356d776b70a22aff08d377df9d046316f68cf1
DIGEST testdata/multiplc ingest_warnings rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/multiplc node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/multiplc node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/multiplc nodes rows=10 excluded=- sha256=c8bf02811a4aca9bb277e5cb44e6804a305b2c942f8b30f30e6ed48c2fdeaba9
DIGEST testdata/multiplc schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/multiplc sqlite_sequence rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
PARSER testdata/multiplc name=st version=1.2.0 files=6
SRCBYTES testdata/public/atlanta-office-demos files=115 sha256=67cd90874c47a9fcd9a90fd3e75b3b7f014e69217b91f19a176429603a4e22b1
SUMMARY testdata/public/atlanta-office-demos collected=114 indexed=114 warnings=450 project=atlanta-office-demos
DIGEST testdata/public/atlanta-office-demos aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/public/atlanta-office-demos edges rows=771 excluded=- sha256=5e9681df13ab7f99d16d50b61c11e80db5649c66b8ca28d052797d6d3534d624
DIGEST testdata/public/atlanta-office-demos files rows=114 excluded=indexed_at sha256=89c5d21eccad33b326a5568279d8ff299b95e57b36b997a23696ddc698dd69da
DIGEST testdata/public/atlanta-office-demos ingest_warnings rows=564 excluded=created_at sha256=baebcd88893d519dbe45cf8f88a3940ac262d17d61e4069024db3e5c15b78c57
DIGEST testdata/public/atlanta-office-demos node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/public/atlanta-office-demos node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/public/atlanta-office-demos nodes rows=642 excluded=- sha256=fc00e465bb7c5123a403e9ed884c953213517e464e5fa8bfbd19a43d33ee12f1
DIGEST testdata/public/atlanta-office-demos schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/public/atlanta-office-demos sqlite_sequence rows=1 excluded=- sha256=4e231d515a3d2b4b610d95adb46b83aefed864b8149b7e95b6c64d77c116aa16
PARSER testdata/public/atlanta-office-demos name=st version=1.2.0 files=114
SRCBYTES testdata/public/packml-plc-example files=22 sha256=33eae4c04fd24e01f56f601f6ef5c94d4f7819bf3e1cbd2ad73cd5671a192ca8
SUMMARY testdata/public/packml-plc-example collected=21 indexed=21 warnings=113 project=packml-plc-example
DIGEST testdata/public/packml-plc-example aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/public/packml-plc-example edges rows=261 excluded=- sha256=957ff505486215c3e0d08944e76c7563840ddcd8a4b828ac31e3856939be8c7e
DIGEST testdata/public/packml-plc-example files rows=21 excluded=indexed_at sha256=7d139e5c163baa806ccd24836961d2cedf2a39e9f66e57949c3358dc2c4468a0
DIGEST testdata/public/packml-plc-example ingest_warnings rows=134 excluded=created_at sha256=25fd0035d78ad175bc3d2f1d4316112b604bf67a9e7208571caad9697e8d4462
DIGEST testdata/public/packml-plc-example node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/public/packml-plc-example node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/public/packml-plc-example nodes rows=169 excluded=- sha256=1bf6266d5dd4857e83c6d8a497bcb0d00861311b671316a16a2cc17729409098
DIGEST testdata/public/packml-plc-example schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/public/packml-plc-example sqlite_sequence rows=1 excluded=- sha256=a29d4d9367235781ac5b02f7693b6e8ffd88f29d56811d6bd58dd58304380a29
PARSER testdata/public/packml-plc-example name=st version=1.2.0 files=21
SRCBYTES testdata/st files=5 sha256=ae3683c0443a30c49a698ee6c3791c5f69b56e84a8f23acadc10a381d6f4d552
SUMMARY testdata/st collected=4 indexed=4 warnings=0 project=st
DIGEST testdata/st aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/st edges rows=7 excluded=- sha256=7f79a3f4810d7155403a9bd3388773907a7a8243212c30ac63246a2f762ca48b
DIGEST testdata/st files rows=4 excluded=indexed_at sha256=53a9795fac33044ca6a813299c0a504a3445501634ac96a99582840fff1fbdde
DIGEST testdata/st ingest_warnings rows=4 excluded=created_at sha256=b739c4e075de1835ae25f4b419937ad4af07af6eabf39b8884e1cd57fd6707e9
DIGEST testdata/st node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/st node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/st nodes rows=11 excluded=- sha256=275e5b5a0498d80e6fd55070d18357a896649c561ac43c94ff1ffaab47ecfc54
DIGEST testdata/st schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/st sqlite_sequence rows=1 excluded=- sha256=393a3c2a8546a2d174959284a4d38159f6b3b03447193ea130222e59f34e8c2d
PARSER testdata/st name=st version=1.2.0 files=4
SRCBYTES testdata/malformed files=2 sha256=d201d6cc0b2e232c014c78525ce8939d1a2fcf9ebbfd8a5457571cd14797b8c5
SUMMARY testdata/malformed collected=1 indexed=1 warnings=0 project=malformed
DIGEST testdata/malformed aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/malformed edges rows=1 excluded=- sha256=e8a728c30ca6c31bbb0dfb00e9b4a40661428b54a672bc3c3bcb9fe538c80d85
DIGEST testdata/malformed files rows=1 excluded=indexed_at sha256=d0770884de20866536450616e27e0c57743f5a9578b1edfa4ca49b820ae29486
DIGEST testdata/malformed ingest_warnings rows=3 excluded=created_at sha256=1f4b73f4cdc52bae62d1f153f0e22727040908d7601a9e71beea028df92d18bc
DIGEST testdata/malformed node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/malformed node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/malformed nodes rows=2 excluded=- sha256=616516c59ca150a203858cae190810db2302ceec8420ec5baf0902dcba03756c
DIGEST testdata/malformed schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/malformed sqlite_sequence rows=1 excluded=- sha256=4ff21ba131c7e2ce748e519904a236d029463549b2a3c4831230ecb29df5594b
PARSER testdata/malformed name=st version=1.2.0 files=1
SRCBYTES testdata/ambiguous files=2 sha256=69dfd73e6942bc51e64f54273502551c55fc99f80920de538f18e73b63d8e5a5
SUMMARY testdata/ambiguous collected=2 indexed=2 warnings=1 project=ambiguous
DIGEST testdata/ambiguous aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/ambiguous edges rows=4 excluded=- sha256=d186213fb28ed61eabfa500e04c2de324d57d406d42ab7706d7940c5d02ac1d3
DIGEST testdata/ambiguous files rows=2 excluded=indexed_at sha256=a635cc2105564adc7cf0ed1bd0a727e7ca81dbdbd13bcc462dfc6c557ed70085
DIGEST testdata/ambiguous ingest_warnings rows=3 excluded=created_at sha256=c78883687a8e0f046955094662276d528be534861d334b8472ebdcf7a15e48b5
DIGEST testdata/ambiguous node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/ambiguous node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/ambiguous nodes rows=6 excluded=- sha256=6ea29bad4467656605aa0ffe88f03869b82f264587eb582a21e7d498628e2186
DIGEST testdata/ambiguous schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/ambiguous sqlite_sequence rows=1 excluded=- sha256=4ff21ba131c7e2ce748e519904a236d029463549b2a3c4831230ecb29df5594b
PARSER testdata/ambiguous name=st version=1.2.0 files=2
SRCBYTES testdata/lossy files=1 sha256=b81efdde8b282a4623c67ed190b6675fdfd8f281a46148cbc29a9da69c29e682
SUMMARY testdata/lossy collected=1 indexed=1 warnings=0 project=lossy
DIGEST testdata/lossy aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/lossy edges rows=1 excluded=- sha256=9d834498d83a6a6ea89c6aa664db3e5022277a63b9f84e27c8385b773cc2b103
DIGEST testdata/lossy files rows=1 excluded=indexed_at sha256=9302376b21d98450155a4b7d8659ef58a4616ef203a15d0e58b2b93c66b361e6
DIGEST testdata/lossy ingest_warnings rows=1 excluded=created_at sha256=85dc8fdcb59cab6aae50cdfcc29245c2cd23759bd66fa7633f2215cdaef6b2d5
DIGEST testdata/lossy node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/lossy node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/lossy nodes rows=2 excluded=- sha256=1453cedf7459b288e205b3a53b18d31bc242e1e1a08b231fc7e3c86669de5721
DIGEST testdata/lossy schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/lossy sqlite_sequence rows=1 excluded=- sha256=57404d0de0b985da97a386c2a7506776bc0fe43836f99b93999d242342158139
PARSER testdata/lossy name=st version=1.2.0 files=1
SRCBYTES testdata/intouch files=2 sha256=b4c79f36672754240ee34de30427a031a85cb5eefa856020f60f99af9ecbb1bd
SUMMARY testdata/intouch collected=1 indexed=1 warnings=0 project=intouch
DIGEST testdata/intouch aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/intouch edges rows=9 excluded=- sha256=1c93b31e3fdbe6b91e8ab8db2d19fae6ad58d71d444c58f78b5456814c6a78f2
DIGEST testdata/intouch files rows=1 excluded=indexed_at sha256=11bd9e81839edc1e374a69c0213ccca1673b8693e095004508fadc85427cc730
DIGEST testdata/intouch ingest_warnings rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/intouch node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/intouch node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/intouch nodes rows=10 excluded=- sha256=046f341ea04bc1b273be1249e063d7cbd68e8855ee8cbae34b378168eaee8172
DIGEST testdata/intouch schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/intouch sqlite_sequence rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
PARSER testdata/intouch name=intouch_tags version=1.0.0 files=1
E5-DONE
```

## What was read on the web — unverified

Nothing here can be re-derived from the repository, and **nothing has been checked against a
running InTouch**. Verbatim from the brief at `OPEN`, where the authoring session recorded what
it read on 2026-09-17:

> - **The syntax -- the vendor's own guide.** *InTouch HMI Scripting and Logic Guide*,
>   Invensys Systems, Revision A, last revision 2007-07-25, 202 pages, read as a PDF mirrored
>   by a distributor:
>   <https://cdn.logic-control.com/media/ITScriptsAndLogic.pdf>. Pages read: 21 (Printing
>   Scripts), 43-67 (Chapter 4, The Script Language) and 69-74 (Chapter 5, Custom Script
>   Functions). What it states, in its own order:
>   - A statement is a value assignment, a function call or a control structure; **each
>     statement ends with a semicolon**; several may share a line; one may span lines.
>     Indentation has no meaning. **A comment is enclosed in braces `{ }` and may span
>     lines**; the engine ignores everything from `{` to the next `}` (so braces do not
>     nest). There are no subroutines inside a script: a subroutine is a QuickFunction.
>   - **Tag references:** a bare tagname; a dotfield as `Tagname.Dotfield`; a remote
>     reference as `AccessName:Item`; and local variables, declared with
>     `DIM LocVarName [AS DataType];`, one per statement, `DataType` one of `Discrete`,
>     `Integer`, `Real`, `Message`, default `Integer`. A local may share a tag's name and
>     then takes precedence. Locals have no dotfields.
>   - **Literals:** integers in decimal or hex (`255`, `0xFF`); reals in decimal or
>     scientific (`0.001`, `1E-3`); booleans as `0` and `1`; strings in double quotes.
>   - **Functions:** a standard function is `FunctionName(Parameters);`, or used in an
>     expression; a QuickFunction is called with the keyword `CALL` before its name, as a
>     statement or in an expression, and QuickFunction calls do not nest. **Some legacy
>     single-parameter functions take their parameter after a space, not in parentheses**
>     (the guide's example is `Ack`; its own scripts show `Show "Success";`).
>   - **Assignment** is `Tagname = ValueExpression;`. **Operators:** `+ - * / ** MOD ~ SHL
>     SHR & | ^ AND OR NOT < > <= >= == <>`, with `=` the lowest precedence and `-`, `NOT`,
>     `~` the highest. String comparison is case-insensitive.
>   - **Branching:** `IF Condition THEN ... [ELSE ...] ENDIF;` -- nested, one `ENDIF` per
>     `IF` at the same nesting level, the `ELSE` section optional. **The guide states that
>     `IF-ELSEIF-ELSE` is not possible**: each further condition opens a new `IF` inside the
>     `ELSE`, with its own `ENDIF`, and shows `ELSE IF ... ENDIF;` with one `ENDIF` as an
>     invalid example. One secondary page says the opposite for a later version (below).
>   - **Loops:** `FOR LoopTag = StartExpression TO EndExpression [STEP ChangeExpression]
>     ... NEXT;` is the only loop; `EXIT FOR;` leaves it. The header carries no semicolon
>     and the examples start the body on the next line.
>   - **QuickFunctions:** a name, up to sixteen typed arguments, a body, and `RETURN value;`.
>     The examples write `CALL` and `Call`, and `AS Integer` and `as Integer`, so **keywords
>     are case-insensitive**.
>   - **Printing:** *File > Print* opens the *WindowMaker Printout* dialog; check boxes select
>     the script types, or *All Scripts*; *Next* opens *Select Output Destination*; *Send
>     output to Text File*; *Browse*; *Print*. **Nothing is said about the file's layout or
>     ending.**
> - **Script types.** The guide's chapter 3 names application, window, key, condition, data
>   change, action and ActiveX event scripts, plus QuickFunctions. The InSource note
>   *TN IT243 InTouch Script Types* was seen only as a search-result title.
> - **What an application folder holds -- the vendor's file list.** *Tech Note 145,
>   FactorySuite and ArchestrA InTouch Application File List*, created May 1999, updated
>   July 2009, read as a PDF mirrored by the same distributor:
>   <https://cdn.logic-control.com/docs/aveva/Tech%20Notes/Tech%20Note%20145%20-%20Factorysuite%20and%20Archestra%20Intouch%20Application%20File%20List%20File%20Extensions.pdf>.
>   Every script file is binary: `APPLOGIC.LGC` (the application script), `########.CSC`
>   (condition), `########.DCH` (data change), `########.KSC` (key), `########.NMD`
>   (QuickFunction), `########.OES` (ActiveX event); windows are `WIN#####.WIN`, binary;
>   the tag dictionary `TAGNAME.X`, binary. The Awz Tech page on InTouch data files
>   (<https://www.awztech.org/intouch-data-files-wonderware-intouch.html>) lists the same
>   six with the same one-line descriptions. **So no text form of a script exists inside an
>   application, and nothing the reader collects is ever written by InTouch itself.**
> - **The text route -- the printout.** Two InSource tech notes describe the same steps as
>   the guide and add nothing about the output: *TN 1185, How To Print All Scripts from an
>   InTouch Application*
>   (<https://knowledge.insourcess.com/en_US/aveva-intouch-tech-notes/tn-1185-how-to-print-all-scripts-from-an-intouch-application>)
>   and *TN IT216, How to print windows and scripts to a text file*
>   (<https://knowledge.insourcess.com/aveva-intouch-tech-notes/tn-it216-wonderware-intouch-how-to-print-windows-and-scripts-to-a-text-file>),
>   the latter scoped to *"InTouch version 10 through v2020 R2 SP1"* and meant for keyword
>   search in a text editor. An AVEVA community thread
>   (<https://community.aveva.com/heroes-hq/f/aveva-intouch-hmi/83867/hi-i-m-courious-if-it-is-possible-to-export-scripts-from-ide-manged-intouch-application>)
>   names the same print route as text-only with no import back, and *Import > Windows &
>   Scripts* between applications as the binary route. **No source describes the printout's
>   layout, and none names its ending.**
> - **The one on-disk convention -- a community editor extension.** `intouch-language`, a
>   Visual Studio Code extension by Vitaly Ruhl, version 1.6.1
>   (<https://github.com/vitalyruhl/intouch-language>; its `package.json` registers language
>   id `intouch` with extensions `.vbi` and `.vi`). Its README says *"Save your code as
>   `.vbi` or `.vi` for automatic language recognition"* and lists a language server with
>   *"comment-based document metadata for QuickFunctions, Windows, Application-Script,
>   DataChanges, Conditions, and KeyScripts"* and *"workspace QuickFunction discovery with
>   cross-file definition and references"*. Its `docs/language/document-metadata.md` gives
>   the header: a brace comment opening with `{>` and closing with `{<}`, holding
>   `@Field value` lines -- `@ScriptType`, `@Name`, `@Description` for every type; `@Param`
>   and `@Returns` for a QuickFunction; `@Event` for window, application and condition
>   scripts; `@Trigger` for data-change and condition scripts; `@Shortcut` for a key script
>   -- with `@ScriptType` values `QuickFunction`, `Window`, `KeyScript` shown in its
>   examples and field names matched case-insensitively. Its workspace indexing treats each
>   document as one script; the document does not say in so many words that a file holds
>   exactly one.
>   **This is a community convention, not a vendor one**, and the extension's changelog
>   mentions `{region}`/`{endregion}` folding markers and multi-line `IF` continuation that
>   the 2007 guide does not.
> - **The disagreement.** The Awz Tech QuickScript page
>   (<https://www.awztech.org/quickscripts-wonderware-intouch.html>) states *"Each condition
>   must be connected with ELSE IF"* and lists eight script categories including *Touch
>   Action*; the vendor's 2007 guide says `ELSE IF` with a single `ENDIF` is invalid. The
>   reader follows the guide (determination 8) and the check-later note carries the point.
> - **Two vendor pages returned nothing.** The AVEVA documentation pages for application,
>   condition and data-change scripts (`docs.aveva.com/bundle/intouch-hmi/page/313302.html`
>   and siblings) rendered only navigation to the fetch tool -- the site is script-rendered
>   -- so nothing from the current documentation was read. A finding, not a failure.

## The rows and the candidates, as written

**`P17-D3`, as written at authoring (`93037b4`), unchanged at execution:**

> - [ ] P17-D3 | todo | L2 | dep:P17-D2 | spec:- | proof:- | **The `quickscript` rule page and its default** -- split from `P17-D2` at its authoring gate, 2026-09-17 (*"Two rows, reader first (Recommended)"*). Adds `backend/prompts/rules/quickscript_wonderware.md` on `0178`'s shape (five-field header, four body sections), every statement sourced from the shipped QuickScript reader (`P17-D2`) or the row's own measured findings -- the shape `0178` determination 7 refuses otherwise -- the way `st_twincat.md` was sourced from the ST reader; a default for `quickscript` in `DEFAULT_RULE_SETS`; and the pins that name the one page and the one default move -- `test_rule_library.py`, `test_rules_config_route.py`, `test_envelope_freeze.py` -- each watched failing first, plus the `rules/` section of `backend/prompts/README.md`. **No reader** (*"No reader yet; one later row for all languages (Recommended)"*, the same gate, binding on this row): the page ships with a pin that it loads and its default resolves; `P17-S` is the reader of every page, and this row's record does not re-open that. A new default changes `/config/rules`' response values (`effective.quickscript`, `sources.quickscript`, the library listing), not the schema (the freeze test pops descriptions before comparing); the frozen contract prose naming *(st: st_twincat)* stays as a forward -- `contracts/` is not edited. About 85k tokens by parts; its own gate re-checks the size and names its model

**`P17-S`, as written at authoring (`93037b4`), unchanged at execution:**

> - [ ] P17-S | todo | L3 | dep:P17-B,P17-D3 | spec:- | proof:- | **The rule-page reader: the active page per language reaches the generation prompt.** Named at `P17-D2`'s authoring gate, 2026-09-17 (*"No reader yet; one later row for all languages (Recommended)"*), so that one row, one record and one prompt change carry the reader for every language instead of four parser rows each touching the prompt. It is the reader `0178` Q7 declined for `P17-B`, with the costs stated there: a default-prompt change under `0031` D6's unmet evaluation-harness gate (a version bump on the template), the prompt's pin rewritten, the prefix-cached system prompt changed, and the untrusted-content declaration's surface (`0031` D5) touched. **Safety-critical: own record, `attended`, frontier floor** (`0175` D7). Its own gate decides which pages enter which prompt (the loaded project's languages, or every selected page), how the page text is fenced, and whether the seven templates' loader seam or the context builder carries it. Until it lands, changing the selection on `/config/rules` changes nothing an engineer can see (`0178` Q7), and `P17-D3`, `P17-E`, `P17-F` and `P17-G` add their pages without a reader. Amends `0178` SO-1 through `P17-D2`'s record

**The check-later candidate, as written at authoring (`93037b4`):**

> - **Check the QuickScript reader against a real script and a real printout** -- `P17-D2`'s authoring gate, 2026-09-17: the reader's four fixtures are hand-written in the syntax of the vendor's Scripting and Logic Guide (2007, Revision A, read as a mirrored PDF), and the endings it collects, `.vbi` and `.vi`, are a community editor extension's convention, because the repository holds no QuickScript and every script file inside an InTouch application is binary (the vendor's file list, Tech Note 145). Operator's answer: *"Hand-write it, plus a check-later note (Recommended)"*. Two inputs, each from an application the operator owns and holding nothing confidential: one script saved from the Script Editor, and one WindowMaker printout (File > Print > Send output to Text File), whose layout and ending no source describes. What they check: the `{> ... {<}` comment header the community extension writes, the `ELSE IF` with one `ENDIF` and the `WHILE` that later versions reportedly accept and the 2007 guide does not, tag names using the vendor's wider alphabet (`!`, `@`, `-`, `?`, `#`, `%`, a backslash, `&`), and -- for the printout -- whether an arm that splits it into scripts is worth a row. [LIVE -- raised 2026-09-17 at `P17-D2`'s authoring gate; no owner; recorded by `P17-D2`'s record.]

**The review candidate, added by this session** after the check-later candidate, the one
`PROGRESS.md` line beyond `P17-D2`'s own row; the brief's E10 (*"nothing else moved"*) is read
with it:

> - **Review `P17-D2`'s three execution-time corrections** -- the operator's answers at `P17-D2`'s execution, 2026-09-17, each correcting what the brief said of the shipped builder, two of them given with a request for a later review in the operator's own words. **X1, links at 1.0 -- does the feature meet expectations:** a script naming a tag as the tag list spells it, in any case, links at rung 1, `CONFIDENCE_EXACT`, not the brief's rung 2 at `CONFIDENCE_NORMALIZED`; only a different spelling (`Tank_Level` for `TankLevel`) reaches rung 2. Answered *"1.  Ensure that the stated deviation is later reviewed to ensure the feature meets expectations"*. **X2, a header ignored whole -- does it cause issues with good files:** a header whose `@ScriptType` is not a known type is ignored whole, so its `@Name` is not used either: the name comes from the file's stem, the type is `unknown`, `header` is empty, and one `WARN_QUICKSCRIPT_HEADER_IGNORED` is noted. Answered *"1. but let's also review this later to ensure this feature doesn't cause issues with good files ."*. **X3, a scripts-alone `calls` link:** `testdata/quickscripts` loaded alone yields four `declares` edges and one `calls` edge, from the window script to the QuickFunction beside it, and no `reads` or `writes`. Answered *"One call link, record it (Recommended)"*. [LIVE -- raised 2026-09-17 at P17-D2's execution by the operator; no owner; recorded by 0181.]

## Forwards — true now, false later, named so they are not rediscovered

- **`BLUEPRINT_V2_5.md` line 27's *"42-line stub"*** is false from `0a927d2`: the reader is 804
  lines. The blueprint is read-only; the phrase prints 3 (F29). `0180`'s other half of this
  forward, the stub's own docstring, is discharged.
- **The frozen contract prose of `RulesConfigView`**, *(st: st_twincat)*, one hit each in
  `contracts/openapi.json` and `contracts/schemas/RulesConfigView.schema.json` (F24), is
  `P17-D3`'s when its `quickscript` default lands. The freeze test pops `title` and
  `description` before comparing, so the default changes response values, not the schema.
- **`ROADMAP.md`'s Phase 17 row** still reads *"twenty-one rows"*; the board reads twenty-six.
  The roadmap is derivation-dated (`0077`), so this is named, not edited.
- **`backend/app/parsers/st_parser.py` line 870** still says `project_walk.py` is the only place
  in application code that passes the root; stale since `0179`, and `st_parser.py` was forbidden
  here, carried from `0180`.
- **`testdata/README.md` lines 11 to 13** name `csharp/`, `cpp/` and `mysql/`, and none of the
  three exists (`git ls-files` counts 0). Determination 15 moved nothing else in the file; they
  are `P17-E`'s, `P17-F`'s and `P17-G`'s to create or remove. `0180`'s forward about
  `intouch/` is discharged.
- **A brief's expected-drift list for a continuation must include every fact whose `rederive`
  prints line numbers from a file the code commit changed** (decision 10). The P17-D2 hand-off
  missed F5 that way.
- **Nothing installed can bring a script in yet**: the frozen launcher copies only the three
  TwinCAT types. `P17-P` owns it.

## Not decided here

- **The printout arm, and `.txt`** — the check-later candidate owns them.
- **The wider tagname alphabet** (`!`, `@`, `-`, `?`, `#`, `%`, `\`, `&`), **`ELSE IF` with one
  `ENDIF`**, and **`WHILE`** — the 2007 guide is followed; the check-later candidate carries
  every later form.
- **How `P17-H` reads `string_literals`, `dotfields` and `remote_references`.**
- **Whether a QuickFunction's `function` node should carry its parameter types.** Today `params`
  holds names only; `header` keeps each `@Param` value as written.
- **Counting by reader in the measuring tool** (carried from `0179` and `0180`).
- **Whether X1, X2 and X3 meet expectations** — the review candidate owns that, by the
  operator's words.

## Consequences

- `script` now has a producer, and `function` a second, in domain `hmi`.
- A folder holding scripts and an InTouch tag list links them through `ingest_project` on the
  shipped table, at rung 1 for a tag spelled as the list spells it. **The installed product
  cannot bring either in yet** (`P17-P`).
- `P17-D3` is next on the reader's side; its brief does not exist, so `0085` decision 2's
  context-reset precondition is **not** met after this block: a fresh process authors it.
