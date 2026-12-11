# Block

**`P9-F` — audit the candidate register against the code, retire what is already done with
proof, and fix the documentation drift that can be fixed.** Nothing in this block touches
product code. Its output is a candidate list a later brief can be written from, which is
why `P9-G` cannot start before it.

Adopted 2026-08-20 by record `0074`, which settles the forks this block would otherwise
have to put: four rows in a causal sequence (decision 1), the three-verdict vocabulary and
the proof standard for retiring a candidate (decision 3), that criteria 3 and 7 belong to
`P9-I` and not here (decision 5), and that the two tooling candidates stay out (decision 7).
**Nothing in this brief is an invitation to redesign those.**

| Field | Value |
|---|---|
| Row | `PROGRESS.md`, Phase 9 |
| Lane | `L4`. Write set is **records and documents only**: `PROGRESS.md`, `MILESTONE_2_MASTER_OUTLINE.md`, `CLAUDE.md`, `docs/**`, `.claude/**` |
| Dep | — |
| Proof | `ev:m2-p9f-candidate-audit.txt` — row ships `proof:-`; set the pointer **by hand and last**, then hold the turn to the tick |
| Record | **`0074` governs.** |
| Model | Sonnet (`L4`, §11.2). Record the actual model as a deviation in the evidence header if it differs |

Derived at `bbb3436`; **re-derive every count and line number before relying on it.**

## The boundary that keeps this block small

**If the fix is inside a file that runs, it is not this block's.** A docstring in
`installer/verify_bundle.py`, a one-line dev-extra in `backend/pyproject.toml`, a colour in
`app.js` — all correct things to fix, all **out of scope here** and all destined for
`P9-G`. This block edits documents and records. The boundary is not aesthetic: it keeps
the block in one lane, keeps preflight's meaning unchanged, and means a halt in the audit
cannot strand a half-finished code change.

## Preconditions — confirm first-hand, do not inherit

1. `board.ps1 -Check` PASS; `P9-F` is the first row that is not `[x]` with all deps met.
2. The tree is clean and `ahead 1` or more — `bbb3436` is `P9-E`'s RC-4 verdict commit and
   **rides out with this block's close. Do not push it alone.**
3. `PROGRESS.md`'s "Candidates" section still carries **37** top-level `- **` bullets.
   Re-count. If it does not, something changed and the numbering below is stale.
4. The register holds **43** `DEF-nn` entries and none is open and actionable.

## Phase 1 — audit all 37, one verdict each

Read the Candidates section in full. For **every** bullet, derive its state **against the
code and the records as they stand now** and assign exactly one verdict from `0074`
decision 3:

- **`DISCHARGED`** — cite the block id, the commit SHA, and the test or evidence file that
  discharged it. RC-1: a SHA, never a document path. *"It looks done"* is not a verdict.
- **`LIVE`** — restate it accurately against today's code. Many bullets cite line numbers
  from blocks that have since moved the code; **a candidate whose own citation no longer
  resolves is a candidate nobody can act on**, so re-derive every file:line it names and
  correct it.
- **`DEFERRED-BY-RECORD`** — name the record and decision that defers it, inline.

**Seven are already known stale and must be re-proved, not trusted.** `0074`'s Context
table has three with their proofs; four more follow from `DEF-47`, `DEF-49`, `DEF-50`,
`DEF-51` and `DEF-52` all reading `closed` and from `backend/tests/test_auth_surface.py`
existing. Re-derive each rather than copying the record — the record is this session's
work and is exactly as fallible as any other prior claim.

**Two verdicts are pre-assigned by `0074` and are not the auditor's to change:**
the acceptance-criterion-3 bullet is `DEFERRED-BY-RECORD`, owner **`P9-I`** (decision 5);
the two tooling bullets are `DEFERRED-BY-RECORD`, citing **decision 7**.

**Expected shape of the answer, not a target:** a large minority discharged, most `LIVE`
or `DEFERRED-BY-RECORD`. If the audit finds nearly everything discharged, suspect the
audit rather than celebrating — a verdict that costs nothing to assign is a verdict worth
nothing.

## Phase 2 — rewrite the section

`DISCHARGED` bullets are **deleted from the list and summarised in one retirement
paragraph** carrying their proofs, in the shape the `P4-C2` retirement paragraph already
in that section set. They are not silently dropped: a reader must be able to see what left
and why.

`LIVE` and `DEFERRED-BY-RECORD` bullets stay, corrected. The section gains a short header
line stating **the count and the date it was audited**, so the next reader knows whether
they are looking at a maintained list or an accumulating one.

**Do not introduce a `- [ ]` checkbox line anywhere in this section.** `board.ps1` parses
any checkbox line as a board row and will demand seven fields. The section's own preamble
already says this; it is repeated here because this block rewrites more of that section
than any block before it.

## Phase 3 — the documentation drift that is fixable

Each of these is named because it is in a document, in lane `L4`, and wrong:

1. **`MILESTONE_2_MASTER_OUTLINE.md` §5's Block column is a fossil** — of the eight
   acceptance criteria, three name a `cut` block and three name a block that does not exist
   on the board at all. The column records the original wave plan the v1.0 re-slice
   replaced. **Fix the column, not the criteria** — the criteria themselves are sound and
   are `P9-I`'s business.
2. **`CLAUDE.md`'s platform-facts section does not carry the aborting-grep trap** — GNU grep
   3.0 in this Git-Bash aborts on `-i` with two or more `-e` patterns, exit **134**, printing
   nothing, so an aborted search is byte-identical to a passing absence check. `0069`
   decision 8 records it and deliberately does not write it, not owning that file. One
   paragraph, in the same shape as the three traps already there.
3. **`run-block` §4 does not record that `/make-plan` mandates subagent fan-out** — the
   skill labels its Documentation Discovery delegation MANDATORY, and every session has
   answered the helper gate solo, so the skill has been followed in substance and
   disobeyed in mechanism every time. §4 is where adopted-subject-to-constraint belongs.
4. **`V1_SLICE_MASTER_PLAN.md` §3.7 names an addendum to `0003-python-packaging.md` that
   was never written.** `P4-C` discharged the other two items in that bullet. Decide, in
   this block, **either** write the addendum **or** strike the reference — and record which
   and why. Leaving it is not a third option; it has survived as a dangling citation since
   `P4-C`.

**`BLUEPRINT_V2_5.md` is READ-ONLY and is not touched.** It now carries **three** stale
claims — two nine-gate lines at 176 and 258, falsified by `P9-E`, and §17.3's *"Thirteen
hold; two do not"* at line 304, which is stale in the **favourable** direction: fourteen of
the fifteen seams now hold, and the one that does not is seam 5, which is
`V1-DESCOPE-08` and deliberately absent from v1.0. Re-derive that count and **record all
three as drift in the evidence.** Editing that file is a halt line.

## Phase 4 — produce `P9-G`'s input

This is the block's real product and its exit criterion, not a by-product.

Write, into the evidence file, a section titled **"The live product-facing gaps"** listing
every `LIVE` candidate that a user of the product could encounter, and for each: the file
and line it lives in **re-derived**, the lane that owns that path, and whether fixing it
touches a **frozen HTTP envelope** or `contracts/openapi.json` — because that decides
whether it can be fixed in flight at all or needs its own record (`CLAUDE.md`'s
safety-critical list; §6.4's bar).

**That lane and frozen-surface labelling is the point.** Without it, `P9-G`'s brief cannot
be written without redoing this work, and a fix list that mixes an `L1` graph change, an
`L2` colour and a frozen-contract question is a list that cannot be scheduled.

## Phase 5 — verify, then close

1. `powershell.exe -File .\scripts\preflight.ps1` — **ten** gates, exit 0. Gate 10 now runs
   `scripts/tests/close-block.tests.ps1`; this block changes no script, so a red gate 10
   means something else moved and is a halt, not a fix-up.
2. `board.ps1 -Check` PASS before and after. Run it **after** rewriting the Candidates
   section specifically — that rewrite is the one edit in this block that can break the
   board.
3. Staged set **by derivation**: `PROGRESS.md`, `MILESTONE_2_MASTER_OUTLINE.md`,
   `CLAUDE.md`, `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md`,
   `.claude/skills/run-block/SKILL.md`, possibly a new `docs/decisions/0003` addendum, and
   the evidence file. Halt on any path under `backend/`, `frontend/` or `installer/`, any
   `*.db` / `-wal` / `-shm`, or any expected file missing.
4. Evidence `m2-p9f-candidate-audit.txt`, machine-written. It must carry the **full
   verdict table — all 37 rows, id, verdict, proof** — because a summary count without its
   residue is exactly where a live candidate hides. Verify it **structurally** (section
   count, first and last line, every `RESULT` read against the output above it) and
   regenerate rather than patch on any disagreement.
5. Then the standing close procedure: `-WhatIf` first, Bash OS-level redirect,
   `EXITCODE=` marker, bounded wait loop, hold the turn to the tick.

## Halt lines

- Any edit under `backend/**`, `frontend/**` or `installer/**`. This block is documents.
- Any edit to `BLUEPRINT_V2_5.md`. It is read-only; its drift is recorded, never fixed.
- Retiring a candidate without a block id and a commit SHA behind it.
- Any change to `preflight.ps1`, `close-block.ps1`, `close-block.lib.ps1`,
  `scripts/tests/**` or `board.ps1`. `P9-E` just restructured that surface and this block
  has no business in it.
- Dispositioning acceptance criterion 3 or 7. `0074` decision 5 gives both to `P9-I`.
- Taking either tooling candidate. `0074` decision 7; the operator declined them at the
  gate.
- Writing `P9-G`'s brief. `0074` decision 2 owes it to **this block's close gate**, from the
  audit's output, with the fresh-session fork put to the operator there — not to this
  brief and not to this block's body.
