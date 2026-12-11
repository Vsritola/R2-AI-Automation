# 0048 — The `P4-C` split, and two migration seams that were promised but never built

- **Date:** 2026-08-17
- **Status:** accepted
- **Block:** `P4-C` (brief-authoring session). Creates row `P4-C2` on `0033` decision 3's
  precedent — a row created into the board by record — and narrows `P4-C`'s own scope.
- **Model:** Opus 5 (`V1_SLICE_MASTER_PLAN.md` §11.2 routes a PLAN brief to the planned
  block's lane; this one plans a PLAN row).
- **Supersedes / amends:** nothing frozen. It **annotates** `V1_SLICE_MASTER_PLAN.md` §3.7
  as a forecast rather than an instruction (decision 2), and it records — without amending —
  that two of `0017`'s fifteen migration seams are unimplemented (decision 3).

## Context

`P4-C` was the last unticked row on the board and the slice's terminal act. Its `PROGRESS.md`
row summarises a ten-item spec that actually lives at `V1_SLICE_MASTER_PLAN.md` §13, and the
same plan sizes the row at **M = 2–3 sessions** (`:1076`) — a fact the row does not carry.

The row was `spec:-`. The operator was asked the `run-block` §1.3 fork and chose
author-then-execute, so this session authored `docs/plans/v1-slice/P4-C.md`. Two findings
during that authoring needed operator decisions, and both were put as plain-language
questions with options, real-world consequences and a named recommendation, per
`V1_SLICE_MASTER_PLAN.md` §11.4. All six answers are recorded verbatim below because the row
carried no brief when the session opened, and a record is where a gate answer survives.

## The gate — questions and answers, 2026-08-17, against `be5258c`

Two interruptions. The first four were the standing session gate; the last two were raised
by the authoring discovery.

1. **Proceed with `P4-C`, as restated?** — *"Yes, start P4-C"*.
2. **Brief, or operator-directed at the gate?** — *"Author brief, execute fresh"*. The
   PLAN-row counter-precedent (`P2R-A`, `P1-A2`, `P0-P` — operator-directed, `spec:-`
   deliberate, the record carrying the scope) was named and not taken. **Twenty-sixth**
   consecutive time the fork has been put and answered the same way.
3. **Helper agents?** — *"Solo"*. Read-only helpers were offered for the discovery half and
   declined. An "ultracode" harness default was signalling for multi-agent fan-out and was
   named in the question; the operator's per-session answer overrides it. Lane discipline
   would have stood regardless — `PROGRESS.md`'s L1 lane admits no fan-out writer.
4. **The tag `v1.0-slice`** — *"Tag locally in P4-C"*. Under `0019` nothing pushes, so it is
   a local tag: recoverable, re-pointable, and pushable unchanged if `0019` is lifted. The
   two alternatives — hold the tag until pushing resumes, or defer the question to the
   executing session — were both declined.
5. **Split the oversized row?** — *"Split into P4-C + P4-C2"*. See decision 1.
6. **The unbuilt migration seams?** — *"Document honestly, register DEF-38"*. See decision 3.

## Decision 1 — `P4-C` splits; `P4-C2` is created by this record

`P4-C` keeps `BLUEPRINT_V2_5.md` — the V2.4 delta, the new §17 corporate-migration path, and
§16's changelog entry — plus the single `CLAUDE.md` pointer row that must stop naming
`BLUEPRINT_V2_4.md` as the product spec in the same commit that supersedes it.

`P4-C2` (lane `PLAN`, `dep:P4-C`, `spec:-`) takes the repository record and the tag: the
`MILESTONE_2_MASTER_OUTLINE.md` §4/§4.1 split, `docs/history/` and the five files still
owing a disposition, `START_HERE.md`, `README.md`, `CHANGELOG.md`'s eight phase entries,
`V1_SLICE_MASTER_PLAN.md` §4.1's missing `parsers/**` lane row, and `v1.0-slice`.

**The seam is by mechanism, not by size.** V2.5 describes the product to a stakeholder; the
rest describes the repository to a developer. They read different sources — V2.4 plus the
decision records, versus fifty-three board rows plus the changelog's own history — and share
no text.

**The order is forced, not chosen.** `START_HERE.md` §6 and `README.md` both have to point
*at* `BLUEPRINT_V2_5.md`, so the document exists before the block that cites it. That is why
the blueprint is `P4-C` and not `P4-C2`.

**Two facts drove the sizing, and neither is in the row.** The plan's own `M = 2–3 sessions`;
and `CHANGELOG.md`, whose last entry is `M2 W5, deliverable S2-7` — the entire v1.0 slice,
from `W5-F` through Phase 4R, has no changelog entry at all. §13 item 7 wants one per phase,
which is eight entries written from scratch. That single deliverable is comparable in size to
the blueprint.

**Consequence for gate answer 4:** the tag moves to `P4-C2`, because the tag belongs to
whichever block ends the pair. The operator's intent — tag it, locally, as part of this work —
is unchanged, and this is stated rather than smoothed.

Nothing depends on `P4-C`, so no `dep:` field elsewhere is re-pointed. `0033` decision 3 and
`0040` decision 6 are the precedent for a row created into the board by a record; `0042`
applied it most recently.

## Decision 2 — §3.7 is a forecast, and the records govern where they disagree

`V1_SLICE_MASTER_PLAN.md` §3.7 enumerates the V2.4 → V2.5 delta in ten bullets. It was
written before Phase 0 ran, when the slice was twenty-eight sessions of unbuilt work.
Thirty-one decision records have landed since.

**Where a §3.7 bullet and a decision record disagree, the record governs, and the executing
session states the disagreement in the evidence file rather than resolving it silently.**

One disagreement is already known. §3.7's renderer bullet says strike *"so it remains
Bit9-whitelistable"* and **flip the default to WebView2 + Cytoscape.js**, with SkiaSharp as
the alternative. `0018` — later, and named in `CLAUDE.md` as an override of the blueprint —
ships an HTML page served by the backend on `127.0.0.1`. There is no WebView2 host in v1.0.
V2.5 §4 describes what shipped: a served page with Cytoscape.js vendored into
`backend/app/ui/vendor/` at `P3-B2`. `0017:132` names the same flip and is likewise earlier
than `0018`.

This is not a licence to improvise. It is the same rule `CLAUDE.md` already states for the
blueprint — *"`0017` and `0018` override it where they disagree"* — extended to the plan
section that describes the blueprint's successor, and it produces a recorded delta, not a
judgement call.

**Also recorded so it is not rediscovered as a defect:** §3.7's `§4.3` and `§4.4` are not
missing sections. The blueprint addresses §4's numbered Advanced Settings list as
`§4.<item>` — it cites *"the §4.7 timeout"* at `BLUEPRINT_V2_4.md:135`, resolving to item 7
at `:63`. So §4.3 is `:59` and §4.4 is `:60`. A heading search finds nothing and proves
nothing.

## Decision 3 — the unbuilt seams are documented and registered as `DEF-38`, not built and not descoped

`0017` bought the Bit9 descope by committing to fifteen **migration seams**, described there
as *"the entire v2 retrofit budget"* and *"binding on v1.0"*. Measured this session against
`be5258c`:

```
git grep -c -e resolve_external_binary -e ensure_asset \
            -e ERR_STRICT_STATIC_UNSUPPORTED -- . ':!docs' ':!*.md'
→ zero files for all three
```

All three identifiers appear **only** in `0017:84` and `V1_SLICE_MASTER_PLAN.md:161`/`:249` —
as prose, never as code. Seam 3 (*"one function, every subprocess'd tool"*, order
bundled → data-root cache → PATH) and seam 4 (`ensure_asset`, pinned-digest downloads) were
never implemented. And v1.0's one place that runs an external program bypasses seam 3:
`backend/app/llm/provider.py:339` calls `shutil.which(CLI_EXECUTABLE_NAME)`, its own
docstring at `:336` saying *"Resolved by **name on PATH**"* — seam 3's last fallback used as
its only step.

Three options were put. **Build `resolve_external_binary()` first** — declined: it is product
code in a block that never named it, needing its own row and session, three sessions after
two defects were fixed in the same transport. **Amend `0017` to add `V1-DESCOPE-11`/`12`** —
declined: amending a frozen record to match what was not built quietly shrinks the retrofit
budget the seams exist to protect.

**Accepted: document honestly and register the defect.** `BLUEPRINT_V2_5.md` §17 states the
fifteen seams and says plainly that 3 and 4 are unimplemented in v1.0, naming
`provider.py:339` as the single live case. `DEF-38` (register §1.3) carries the fix. v1.0 is
tagged carrying a known unmet commitment — **visible, owned and written down**, which is the
whole difference between this and what would otherwise have shipped.

**A distinction §17 must keep.** This is a *seam miss*, not a Strict-Static violation. Seam 3
is binding on v1.0 and unimplemented; the `STRICT_STATIC_VIOLATIONS` register is for features
violating a *suspended* `V1-DESCOPE-nn` clause, and `V1-DESCOPE-09` covers verification-engine
binaries, which the delegated CLI is not. Conflating them overstates the problem and
understates the seam.

## Decision 4 — the seam audit is a `P4-C` deliverable, and §17 is written from its result

`0017`'s `STRICT_STATIC_VIOLATIONS` register reads `_(none yet)_` (`:126`), and seam 6 says
entries are appended *"at the moment each violating feature lands — not retrospectively"*.
No block has ever audited it. An empty register is a valid state; an **unchecked** one that
looks empty is the failure `CLAUDE.md` records against `board.ps1 -Check` — a session
believing a control existed.

`P4-C` walks all fifteen seams against the shipped code before §17 publishes any of them,
one line of machine-written evidence each: the satisfying call site, or `NOT IMPLEMENTED`
with the search that proves the absence and **its exit code**, since a search that finds
nothing exits non-zero with empty stdout and that is the passing result.

**If the audit finds a genuine violation of a suspended clause, `P4-C` halts** (`run-block`
§7). Appending a row to a frozen record's table on the executing block's own authority is
exactly what seam 6 prohibits, and the fix would be a `0017` amendment in its own session.

## Decision 5 — `P4-C`'s proof field is strengthened before it can be used

The row carried `proof:file:BLUEPRINT_V2_5.md`. `board.ps1 -Check` resolves a `file:` proof
by `Test-Path` alone (`board.ps1:478`), so the row would pass the board the moment that file
existed, whether or not the delta, the audit or §17 ever happened. That is the identical
weakness `P4-B` corrected on the `P1-E` precedent.

Changed to `proof:ev:m2-p4c-blueprint-v25.txt`, which `-Check` enforces properly: the file
must exist, must contain the SHA its own proof field cites, and that SHA must be an ancestor
of `origin/main` or of local `HEAD`. `close-block.ps1:83` reads exactly this bare
`proof:ev:<file>` form to choose the evidence filename and rewrites it to `ev:<file>@<sha>`
at the tick, so the shape is what the close tooling already expects.

`P4-C2` is created with `proof:-` and takes its evidence filename at its own gate.

## Consequences

- The board gains a row and `P4-C` loses two-thirds of its scope. `P4-C2` is the slice's new
  terminal row and owns the tag.
- `DEF-38` is open in register §1.3 as of this record. It is the only open defect other than
  `DEF-37`, whose fix is close-tooling and owned by `0022`.
- `BLUEPRINT_V2_4.md` stays on disk unmodified. `P4-C2` decides whether it moves to
  `docs/history/`; nothing in this record requires it.
- The root-file-disposition candidate (`PROGRESS.md:419`) and the `parsers/**` lane-row
  candidate (`:524`) are now pointed at `P4-C2` rather than unowned. They are not retired
  here — a candidate is retired by the block that discharges it.
- `0034` decision 3's `P4-C` input stands and is explicitly optional; `0034:114-115` already
  says the block *"is not blocked by it and does not have to adopt it"*.

## Not decided here

- **Whether `resolve_external_binary()` is ever built, and in which version.** `DEF-38`
  registers the gap; the disposition is a later operator call.
- **Whether `BLUEPRINT_V2_4.md` moves to `docs/history/`.** `P4-C2`'s question.
- **What `docs/history/` banners say verbatim.** The disposition table
  (`V1_SLICE_MASTER_PLAN.md:808`) specifies `HISTORICAL — superseded at <sha>`; the exact
  wording is `P4-C2`'s.
- **Whether V2.5 adopts `0034`'s language-and-vendor-rule paragraph.** Optional by that
  record's own terms; the executing session decides and records which way it went.
- **Criterion 3's orphaning.** Explicitly not-owed since `P3-B` and still a candidate. V2.5
  may state what v1.0 covers without adjudicating it.
