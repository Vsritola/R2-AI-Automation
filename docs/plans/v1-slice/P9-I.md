# Block

**`P9-I` — declare the v1.0 slice complete, and say exactly what that does and does not
claim.** The declaration is a record, a `CHANGELOG.md` entry and an honest statement of all
eight acceptance criteria. It ships no product code.

Adopted 2026-08-20 by record `0074`. The operator answered the completion question at that
gate — *"once proved we can declare it"* — and the condition is this row's dependency on
`P9-H` (decision 6). `0074` decision 5 hands this block the two unreachable acceptance
criteria.

| Field | Value |
|---|---|
| Row | `PROGRESS.md`, Phase 9 |
| Lane | `L4` (`docs/**`, `CHANGELOG.md`, and — for Phase 3b — the new top-level `ROADMAP.md` plus pointer lines in `README.md`, `START_HERE.md` and `CLAUDE.md`) |
| Dep | `P9-H2` — **causal.** The declaration rests on `P9-H`'s drill **and** on `P9-H2`'s re-drive of the one leg that drill no longer speaks for (`0076` decision 9) |
| Proof | `ev:m2-p9i-v1-complete.txt` — row ships `proof:-`; set the pointer **by hand and last**, then hold the turn to the tick |
| Record | `0074` decisions 5 and 6. **This block authors a new record** — the declaration itself, next free number **`0077`**. This brief said `0075`, which `P9-F`'s close gate took; the row then said `0076`, which `P9-H`'s close gate took for the `DEF-57` fix (`0076` decision 8). **Re-derive the next free number before writing it a fourth time.** |
| Model | Sonnet (`L4`, §11.2). Record the actual model as a deviation in the evidence header |

Derived at `bbb3436`; **re-derive before relying on any of it.**

## The one thing this block must not do

**Do not declare over a partial drill.** `0074` decision 6 is explicit: this row existing on
the board is not permission. If `P9-H` or `P9-H2` halted, or closed with a step it could not
demonstrate, or registered a new defect, then the completion question **returns to the
operator unprejudiced** and this block halts at its own §1.1 gate having declared nothing.

**That rule has already fired once, and the answer is why `P9-H2` exists.** `P9-H` closed
green and registered `DEF-57` — the installed product stamped a folder name as the PLC
project — so the question went back to the operator, who chose to fix it before declaring.
Do not read that history as the question being spent: it is asked again of whatever
`P9-H2` found.

Confirm first-hand, not from either row's tick: read **both** evidence files and satisfy
yourself that the journey ran end to end on the installed product, that the `.TcPOU` diff
was one hunk with GUIDs intact, that `DEF-57`'s closure is recorded in the register, and
that **no further** `DEF-nn` was registered by either block. If any of those is not true,
halt.

## Answered at the `P9-H2` close gate, 2026-08-21 — **do not re-ask these**

This brief originally **posed** four questions and left them for the executing session. The
operator answered all four before this row opened. That is the `P2-G` shape rather than the
`P2-E`/`P2-F` shape — gated questions put at authoring instead of at execution — and it is
legitimate provided the deviation is **stated in the brief and in the row**, which it is,
here and in `PROGRESS.md`. Run this block's own §1.1 gate as normal (goal restatement,
helper agents, model); those never carry. Do not re-open the four below.

1. **Criteria 3 and 7 are formally DESCOPED, not unmet.** v1.0 is complete against a
   **six-criterion set**, and both are re-added at **v2**. Phase 1 states it in those words.
2. **Gaps 8 and 18 are DEFERRED to v2** and are not fixed here. The reasoning is on the
   record and is narrower than "cosmetic" — write it accurately rather than repeating the
   shorthand:
   - **Gap 18 is a convenience gap, not a blocked path.** `BuildStartInfo` starts the child
     with `UseShellExecute = false` and *adds* four `AUTOMATIONAI_*` values, so the backend
     **inherits** everything else already in the environment. An engineer who sets the five
     `AUTOMATIONAI_LLM_*` names or `AUTOMATIONAI_CONTEXT_BUDGET` in Windows first does reach
     the backend with them. What is missing is a way to do it **from inside the product**.
   - **Gap 8 is unreachable on a working install.** The bare-`"python"` fallback
     (`BackendSupervisor.ResolveBackendLaunch`) fires only when the packaged backend
     executable is absent — that is, when the install is already broken. It makes an
     already-failed install fail *confusingly*; it cannot affect a working one.
3. **`1.0.0` is cut properly.** See Phase 3.
4. **A standing `ROADMAP.md` is created.** See Phase 3b.

## Answered at `P9-I`'s own §1.1 gate, 2026-08-21 — the `DEF-58` question

The precondition check above did what it exists to do: it found `DEF-58`, registered by
`P9-H2` (the ingest findings had no reader in the page), and the completion question
returned to the operator unprejudiced per `0074` decision 6. The answer: **fix it first,
in the same session, without a brief** — row `P9-H3`, `spec:-` deliberate on the
`P1-A2`/`P2R-A`/`P2R-B` precedent, its scope carried by the `DEF-58` register entry. This
row's `dep:` moved to `P9-H3` accordingly (the move `0076` made for `P9-H2`), and the
§"The one thing this block must not do" check is re-read against `P9-H3`'s close: the
question is asked again of anything *it* registers.

## Phase 1 — state all eight acceptance criteria, individually

`MILESTONE_2_MASTER_OUTLINE.md` §5 lists eight. Every one gets a verdict in the record,
with its evidence file named, and **no criterion may be left implicit**. A completion
declaration that quietly omits a criterion is the failure this whole sequence was built to
avoid.

Two are already known **unreachable in the slice**, and `0074` decision 5 gives them to
this block precisely because no record has ever dispositioned either by name:

- **Criterion 3** — *full HMI tag → QuickScript → ST → SQL path renders in the graph UI.*
  Its parsers are rows `W6-A` and `W6-C`, both **`cut`** (v1.0 is Structured Text only);
  its drill `W9-A` is **`cut`**.
- **Criterion 7** — *two-project NetVar/ADS fixture shows a `network_exchange` edge.* Its
  block `W5-I` is **`cut`**, and `W5-G` behind it is **`cut`**.

**Decided at the `P9-H2` close gate: formally DESCOPED.** Both were cut before the slice
began, by recorded decisions (`0017`, `0018`), and the blocks behind them are `cut` on the
board — that is what "descoped" means, and calling them *unmet* would misdescribe a
deliberate choice as a failure. So the record says, in these words: **v1.0 is complete
against a six-criterion set**, criteria 3 and 7 are **descoped and re-added at v2**, and
the phrase *"v1.0 complete"* never stands unqualified next to them.

**The honest half of that claim, which the record must also carry.** A tester reading the
contract will expect the descoped surface to work, because the contract still declares it.
`CONTEXT.md` has the measured numbers: **5 of 10 node kinds** and **4 of 7 edge kinds** have
a producer, and `sql_touches`, `tag_bind` and `network_exchange` have an enum member, a
JSON-schema clause, a model validator and a partial index — and **no code anywhere that
constructs one**. Name those seven kinds in the record as contract surface belonging to the
cut cross-domain parsers, not as features. A descope that hides its own contract footprint
is the same failure as a declaration that omits a criterion.

Re-derive the `cut` status of every block named above from `PROGRESS.md` rather than from
this brief; briefs go stale and this one is written before the two blocks ahead of it run.

## Phase 2 — the record

`docs/decisions/0077-*.md`, in the house shape. It must carry, at minimum:

- **What is being declared, and what is not.** The v1.0 *slice* is complete; that is not a
  claim about the descoped v2 surface (`V1-DESCOPE-01`…`10`), nor about the fifteen
  migration seams, of which fourteen hold and seam 5 is deliberately absent as
  `V1-DESCOPE-08`.
- **The eight criteria**, per phase 1.
- **The evidence chain**: `P9-H`'s drill for the shipped artifact, **`P9-H2`'s re-drive of
  the ingest-and-naming leg on the rebuilt artifact**, `P4-A`'s clean-clone rehearsal,
  `P6-E`'s installed-product ingest, and the CI run that closed `P9-G`. Cite a **block id
  and a commit SHA** for each — RC-1, never a document path. `0076` decision 9 fixes what
  each of the first two still proves: criterion 8 stands on `P9-H` unchanged, and the
  ingest-and-naming leg stands on `P9-H2`. Neither may be presented as covering the other.
- **The state of the defect register at declaration**, re-derived by the method `P9-E`
  recorded: the register mixes two conventions, and a count that skips the entries with no
  `Status:` field under-reports. Report the count **with its categories**.
- **What remains registered and unowned** — the Candidates section as `P9-F` left it, the
  two tooling candidates `0074` decision 7 declined, and `P5-B`'s cut installer-publication
  question.
- **Known documentation drift that was deliberately not fixed**, chiefly
  `BLUEPRINT_V2_5.md`'s three stale claims. That file is READ-ONLY; it is recorded as
  drift here for the last time rather than edited.
- **The version decisions, and that they were the operator's**, taken at the `P9-H2` close
  gate on 2026-08-21: criteria 3 and 7 descoped to v2; gaps 8 and 18 deferred to v2;
  `1.0.0` cut in the changelog; a standing `ROADMAP.md` created. The record carries the
  *reasons* as well as the answers — particularly that gap 18 is a convenience gap rather
  than a blocked path, and that gap 8 cannot fire on a working install. A later reader who
  finds only the answers will re-litigate them. `ROADMAP.md` then **points at this record**
  for all four rather than restating the reasoning.

## Phase 3 — `CHANGELOG.md`: cut `1.0.0` properly

One entry, in the file's existing voice. **Append; do not rewrite history.**
`CHANGELOG.md`'s existing entries are a frozen surface (`run-block` §4) and several
correctly describe a period when preflight had nine gates and pushes were off. Leave every
one of them exactly as it stands.

**The entry is `## [1.0.0] - <the date this block closes>`, not another `-slice` entry.**
Decided at the `P9-H2` close gate. `CHANGELOG.md:5` already declares Semantic Versioning and
the only released entry is `[1.0.0-slice] - 2026-08-17`; cutting a real `1.0.0` is what makes
the number mean something — **1.0.0 is what the product does today, 2.0.0 is what it will
do** — and gives the deferred work a version to be deferred *to*. Nothing about the existing
`[1.0.0-slice]` entry changes; it stays as the record of the development slice.

Three constraints on that entry, all of which have a way of being violated by reflex:

- **`API_VERSION` is NOT bumped.** `backend/app/version.py` holds `API_VERSION = "1.0.0"`
  and its own docstring says it is **the IPC contract version, not a release/package
  version**. It must equal `info.version` in `contracts/openapi.json` and the bootstrap
  handshake's `api_version`. Changing it is a **frozen-contract** change and is a halt.
- **No git tag, and no installer publication.** `P5-B` is `cut` and `0056` governs. Cutting
  a version in the changelog is not minting a release; say so in the record.
- **The `[Unreleased]` heading stays**, empty, above the new entry. That is the Keep a
  Changelog shape the file already uses.

## Phase 3b — `ROADMAP.md`, and the pointers into it

**A new top-level `ROADMAP.md`.** Decided at the `P9-H2` close gate, and the reason is
measured rather than preferred: what a roadmap covers is currently spread across **six**
lists that do not reference each other — `0017`'s `V1-DESCOPE-01…10` (10 items),
`PROGRESS.md`'s "Cut from v1.0" (15 rows), its "Candidates" (29 bullets) and its "Standing
obligations" (13), the `DEF-nn` register (47 entries, 6 open), and the two unreachable
criteria plus `0075` decision 8's two frozen-tree gaps.

**Its job is to INDEX those six, never to restate them.** A seventh copy of the backlog is
the failure mode this repository already documents — `CLAUDE.md` forbids duplicating
`START_HERE.md`, and `CONTEXT.md` opens by saying a third overlapping glossary is the
failure mode. Every item in `ROADMAP.md` cites its home list; the counts are re-derived at
write time and stated as derived-on-that-date, because they are stale the next time a row
closes.

It must carry:

- **The version scheme**, in one short paragraph: Semantic Versioning, already declared at
  `CHANGELOG.md:5`; `1.0.0` cut by this block; the next feature version is **`2.0.0`**, and
  "v2" is already this repository's word for it — `0017`'s register has carried a
  **"Re-added by"** column reading *"v2 packaging"*, *"v2 release tooling"*, *"v2
  acceptance"* since the descope.
- **Two name collisions, stated so nobody has to rediscover them.** `API_VERSION` is the
  IPC contract version and moves only when the HTTP contract breaks. And
  **`BLUEPRINT_V2_5.md` is a document revision, not product v2** — once "V2" means a
  release, "V2.5 the blueprint" and "V2 the product" are two things wearing one name,
  which is `CONTEXT.md`'s *project* entry happening a second time.
- **What v2 holds**, by pointer: criteria 3 and 7 (descoped here), gaps 8 and 18 (deferred
  here), and `V1-DESCOPE-01…10`.
- **What is deliberately NOT scheduled**, so the list is not read as a commitment.

**Then the pointers, because a file nobody is sent to is a file nobody reads.** Add a link
to `ROADMAP.md` in: `README.md`'s "Where to go next", `START_HERE.md` §6 ("Which file is
the authority"), and `CLAUDE.md`'s "Where things live" table. **One of those is a repair,
not an addition** — `README.md`'s "Where to go next" currently answers *"What is being
built next?"* with *"`PROGRESS.md` is the only task-state file"*, and this block empties
that board. The pointer breaks the moment this row ticks; re-point it at `ROADMAP.md` and
leave `PROGRESS.md` named as the task-state file it remains.

## Phase 4 — verify, then close

1. Preflight, ten gates, exit 0.
2. `board.ps1 -Check` PASS before and after. **The board will be empty after this row
   ticks** — 0 `todo`, and that is the intended end state, not a prompt to invent work.
3. Staged set by derivation: `docs/decisions/0077-*.md`, `CHANGELOG.md`, **`ROADMAP.md`
   (new)**, `README.md`, `START_HERE.md`, `CLAUDE.md`, `PROGRESS.md`, and the evidence
   file. Halt on anything under `backend/`, `frontend/`, `installer/` or `scripts/` —
   **`backend/app/version.py` in particular**, which is the reflex edit Phase 3 forbids.
4. Evidence `m2-p9i-v1-complete.txt`, machine-written, verified structurally.
5. Standing close procedure: `-WhatIf` first, Bash OS-level redirect, `EXITCODE=` marker,
   bounded wait loop, hold the turn to the tick.

## Halt lines

- **`P9-H` or `P9-H2` did not close green, or closed with a step undemonstrated.** Halt;
  the question returns to the operator (`0074` decision 6).
- **`DEF-57` is not recorded as closed.** `P9-H2` owns it; a declaration over a defect the
  sequence was paused to fix is exactly what that pause was for.
- Any product-code edit, in any lane.
- Editing `BLUEPRINT_V2_5.md` or rewriting any existing `CHANGELOG.md` entry.
- Leaving any of the eight acceptance criteria without an explicit verdict.
- Minting a release tag, or restoring installer publication. Neither is authorised here;
  `P5-B` is `cut` and `0056` governs, untouched by `0074`. Cutting `[1.0.0]` in the
  changelog is **not** minting a release, and the record must not blur the two.
- **Bumping `API_VERSION`.** It is the IPC contract version, pinned to
  `contracts/openapi.json` and the bootstrap handshake. A product version and a contract
  version are two different numbers that happen to read `1.0.0` today.
- **Restating any of the six lists inside `ROADMAP.md`.** It indexes and cites; it does not
  copy. A backlog that exists in two places diverges, and this repository has paid for that
  shape more than once.
- Re-opening the four questions answered at the `P9-H2` close gate.
- Declaring v1.0 complete **and** the descoped v2 surface complete in the same breath.
  Ten `V1-DESCOPE-nn` items and seam 5 are outside this claim by construction.
