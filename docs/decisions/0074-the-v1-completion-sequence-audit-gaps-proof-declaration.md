# 0074 — The v1.0 completion sequence: rows `P9-F`/`P9-G`/`P9-H`/`P9-I` adopted; the candidate register is audited before anything is declared, and `P9-G` ships `spec:-` on purpose

- **Block:** brief-authoring session, 2026-08-20, derived at `bbb3436` (the board stood at
  **68 done / 15 cut / 0 todo**, `board.ps1 -Check` `PASS: 83 rows`, tree clean and
  `ahead 1` — `bbb3436` being `P9-E`'s own RC-4 verdict commit). Creates rows `P9-F`,
  `P9-G`, `P9-H` and `P9-I` on `0033` decision 3's precedent, rows created into the board
  by record. **The operator chose the fresh-session split** at this gate: this session
  authors the record, three briefs and four rows, and **stops**. That is `run-block`
  §1.3's mandate and this repository's dominant practice; the counter-precedent is
  same-session execution, taken at `P5-A` and three times running at `P9-B`/`P9-C`/`P9-D`
  under `0071`, and again at `P9-E` where the brief already existed. Derive this
  precedent with `git log --oneline -S 'Brief authored' -- PROGRESS.md` rather than from
  the previous handoff, which is how `0073` got it inverted and needed `8263c1d` to
  correct it.
- **Model:** Opus 5. §11.2 routes `P9-F` and `P9-I` (lane `L4`) to Sonnet, and routes PLAN
  work to the model of the lane being planned. Opus exceeds that minimum, the safe
  direction. Noted here and owed in each executing block's evidence header, not hidden
  (the `0070`/`0071`/`0073` shape).
- **Helper agents:** none. Put at this session's gate and declined, the **45th**
  consecutive time. Ultracode was ON and does not override it.
- **Supersedes / amends:** nothing. It **schedules** work that `0073`'s *"Not decided
  here"* left unscheduled only in part — see decision 7, which deliberately declines the
  two tooling candidates `0073` named.
- **Related:** `0071` decision 7 and `0073` decision 7, both of which say the
  **v1.0-complete question returns to the operator** at the next empty-board gate — this
  is that gate, and decision 6 below records the answer given; `0017`/`0018` (the
  descope that made two acceptance criteria unreachable, decision 5); `0060` (evidence
  digests); `run-block` §6 (the `OBSERVED:` designation, decision 4).

## Context

`P9-E` closed green — run `32437376536`, all five jobs success — and with it the last
row on the board and the last two open, actionable defects (`DEF-37`, `DEF-55`). The
register was re-derived entry by entry at that block: **43** entries, and after `P9-E`
**no open, actionable defect of any kind** remains.

The operator's directive at this gate, verbatim: *"Let's tidy up loose ends then prove
it, once proved we can declare it."* Asked separately what *"loose ends"* should cover,
the operator chose **record hygiene and the cheap documentation fixes, plus the
product-facing gaps** — and explicitly not the two tooling candidates.

**The reason this is a sequence and not a declaration.** `PROGRESS.md`'s
*"Candidates — named, not yet owned"* section carries **37** top-level bullets, and it has
not been audited as a whole since it began accumulating. Three spot checks at this gate
found three of them already discharged and never retired:

| Candidate | State, derived at `bbb3436` |
|---|---|
| *"`PROGRESS.md`'s `P6-B` row contains a literal `U+0008` backspace"* | **Discharged.** A byte census of `PROGRESS.md` returns **0** `U+0008` bytes; `P7R-A` removed it |
| *"`close-block.ps1`'s `git add`/`git commit` sites lack the `b679cac` stderr guard"* | **Discharged.** This is `DEF-37`, fixed at `P9-E` — 27 of 27 call sites now inside `Invoke-NativeGuarded` |
| *"`DEF-23`'s register entry still reads `open, due W5-F`"* | **Discharged.** Its last `Status:` reads `closed at 3d8a379`, corrected at `P8-E` per `0068` decision 7 |

Four more are discharged by the `P9-B`/`P9-C`/`P9-D`/`P8R-A`/`P8R-C`/`P8R-D` closes —
every defect behind them (`DEF-47`, `DEF-49`, `DEF-50`, `DEF-51`, `DEF-52`) now reads
`closed`, and `backend/tests/test_auth_surface.py` exists, which is the pin one of them
asks for.

So **seven of thirty-seven are stale on a three-minute look.** Declaring v1.0 complete
over a list in that condition would be declaring it over an unread document. That is the
same failure this repository has recorded five times in the defect register under a
different name — `DEF-43`, `DEF-44`, `DEF-45`, `DEF-46`, `P6-E` — *a check that does not
execute the artifact proves nothing about it.* Here the unexecuted artifact is the
candidate list itself.

## Decision 1 — four rows, in sequence, not one block

`P9-F` audit and record hygiene → `P9-G` the product gaps → `P9-H` prove it end to end →
`P9-I` declare v1.0 complete. Each depends on the one before it, and the `dep:` chain is
**causal**, not a priority dressed as one:

- `P9-G` cannot be scoped until `P9-F` has said which product gaps are still real. Seven
  candidates are already known stale; scoping the fix list before the audit means fixing
  things that are already fixed and missing things nobody re-read.
- `P9-H` proves the product as it will ship, so it must run **after** the gaps close, or
  it proves a build nobody is going to declare.
- `P9-I` declares on `P9-H`'s evidence. Declaring first and proving afterwards is not a
  sequence, it is a hope.

One block was considered and rejected: it would bundle a documentation audit, backend
code changes across three lanes, a hardware-ish UI drill and a release declaration into a
single close, where one halt anywhere strands the rest.

## Decision 2 — `P9-G` ships `spec:-`, deliberately, and that is not an oversight

Every other row this record creates ships a brief authored in this session. `P9-G` does
not, and the reason is recorded here so a later session does not read it as an unfinished
job:

**`P9-G`'s scope is a measurement `P9-F` takes, not a judgement this record can make.**
This session found seven stale candidates by inspecting three of them plus five defect
statuses. It did not read all thirty-seven against the code, and a brief naming a fix
list built on that partial read would freeze the wrong scope — exactly the failure the
audit exists to prevent. Naming gaps that turn out already fixed is the cheap half; the
expensive half is a brief that omits a real gap because nobody looked.

So `P9-G`'s brief is **owed to the session that closes `P9-F`**, authored from the audit's
own output, and the fresh-session fork is put to the operator at that point as usual
(`run-block` §1.3). `P9-F`'s exit criteria include producing the classified list in a form
a brief can be written from directly.

## Decision 3 — the audit's verdict vocabulary, and what retiring a candidate costs

Every one of the 37 gets exactly one of three verdicts, and each verdict has a proof
standard that is not negotiable:

- **`DISCHARGED`** — retired from the list, and the retirement **cites the block, the
  commit SHA and the test or evidence file that discharged it** (RC-1: a block id and a
  SHA, never a document path). A candidate may not be retired because it *looks* done.
  The three in the table above are the model: a byte census, a call-site containment
  check, a `Status:` field read.
- **`LIVE`** — kept, and **restated accurately against the code as it stands now**. Several
  bullets cite line numbers from blocks that have since moved the code; a candidate whose
  own citation no longer resolves is a candidate nobody can act on.
- **`DEFERRED-BY-RECORD`** — kept, with the record and decision that defers it named
  inline (`0034` for the rules library, `0038` decision 4 for data retention, `0022`/`0073`
  for the tooling pair, and so on). This verdict exists so that "still on the list" stops
  being ambiguous between *nobody has looked* and *someone decided*.

The retired bullets are **deleted from the Candidates section and summarised in one
retirement paragraph** carrying their proofs — the shape `P4-C2`'s retirement paragraph
already set in that section. They are not silently dropped: a reader must be able to see
what left the list and why.

## Decision 4 — `P9-H` does **not** confer the `OBSERVED:` designation

`run-block` §6 lets a brief mark a block hardware-gated or UI-observed, which permits
hand-written `OBSERVED:` lines — and requires the brief to enumerate every exportable
artifact by filename and SHA-256.

`P9-H` drives the installed product through a browser, and **the browser tooling in this
environment cannot export a screenshot**. A designation whose central artifact cannot be
produced yields `OBSERVED:` lines with nothing behind them, which is the non-conforming
shape §6 is written to prevent.

So `P9-H` takes the **`P6-B` route instead, which is strictly stronger**: no `OBSERVED:`
lines at all, and every claim about what the product did is backed by an artifact the
tooling *can* export — the backend log, a job-store readback, the browser's own network
log, and the resulting `.TcPOU` diff. `P6-E` proved this route works end to end on a
compiled installer driven from its Start Menu shortcut, and its evidence is the template.

## Decision 5 — two acceptance criteria are unreachable in the slice, and `P9-I` owns saying so

`MILESTONE_2_MASTER_OUTLINE.md` §5 lists eight acceptance criteria. Two cannot be met by
the v1.0 slice, because the descope removed what they depend on:

- **Criterion 3** — *full HMI tag → QuickScript → ST → SQL path renders in the graph UI*.
  Its parsers are rows `W6-A` and `W6-C`, both **`cut`** (v1.0 is Structured Text only),
  and its drill `W9-A` is **`cut`**.
- **Criterion 7** — *two-project NetVar/ADS fixture shows a `network_exchange` edge*. Its
  block `W5-I` is **`cut`**, and `W5-G` behind it is **`cut`**.

Both were made unreachable by `0017`/`0018`, and **no record has ever dispositioned either
by name** — which is candidate #6 on the list, raised 2026-08-15 and unowned since.

This record does **not** disposition them, on purpose. The status of the acceptance
criteria is the substance of a completion declaration, not a footnote to it, so `P9-I`
owns stating all eight — which hold, which were descoped, and by which record — and that
statement is one of its exit criteria. `P9-F`'s audit marks candidate #6
`DEFERRED-BY-RECORD`, owner `P9-I`, rather than retiring or fixing it.

The §5 **Block column** is a separate and purely clerical problem — a fossil of the
original wave plan in which not one named owning block is `done` — and that one `P9-F`
fixes.

## Decision 6 — the completion question is answered **conditionally**, and the condition is `dep:P9-H`

`0071` decision 7 and `0073` decision 7 both hold that the v1.0-complete question returns
to the operator at the first empty-board gate. It returned at this one and the operator
answered: *"once proved we can declare it."*

That is a real answer and `P9-I` exists because of it. It is a **conditional** answer, and
the condition is expressed as `P9-I`'s dependency on `P9-H`: the declaration is
authorised **on the evidence of a successful end-to-end drill**, not in advance of it.

**The question returns to the operator, unprejudiced, if `P9-H` surfaces anything
material** — a journey step that does not complete, a criterion that cannot be
demonstrated, or a new defect. `P9-H` halting is not a failure of this record; it is the
condition doing its job. A session must not read `P9-I`'s existence on the board as
permission to declare v1.0 complete over a red or partial drill.

## Decision 7 — the two tooling candidates stay registered and out of scope

`P9-E` raised two: automated coverage for `board.ps1`, `write-evidence.ps1` and
`stop-check.ps1`; and having `preflight.ps1` publish its own gate count instead of three
machine-written strings hand-copying it.

Both were put to the operator at this gate as an explicit option and **not chosen**. They
stay in the Candidates section with the `DEFERRED-BY-RECORD` verdict citing this decision.

The reasoning, recorded so it is not re-litigated: neither changes anything a user of the
product can observe. v1.0 is the product, not the tooling that builds it. `board.ps1` in
particular is a validator with its own documented rule set and its own history of spec
divergence (`0023`), so covering it properly is a multi-session project — `0073` decision 4
bounded it out for that reason and nothing here moves that line.

## Not decided here

- **`P9-G`'s scope.** Decision 2. It is `P9-F`'s output, and its brief is owed to the
  session that closes `P9-F`.
- **Whether criteria 3 and 7 are formally descoped or formally unmet.** Decision 5;
  `P9-I` owns it, and the distinction matters to what "v1.0 complete" means.
- **Any version number or tag.** `P9-I` may declare the slice complete without minting a
  release tag; whether one is cut, and whether `installer/**` publication returns with it,
  is row `P5-B`'s cut question and `0056`'s, untouched here.
- **The tooling pair.** Decision 7.
- **`DEF-14`, `DEF-17b`, `DEF-20`, `DEF-48`'s residual gap.** All four remain registered by
  prior decisions; the audit records their verdicts and changes none of them.
