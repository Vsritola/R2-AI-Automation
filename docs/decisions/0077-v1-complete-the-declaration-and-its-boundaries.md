# 0077 — v1.0 is complete: the declaration, its evidence, and exactly what it does and does not claim

- **Block:** `P9-I`, 2026-08-21, derived after `P9-H3`'s close (the board stood at
  **76 done / 15 cut / 1 todo**, `board.ps1 -Check` `PASS: 92 rows`, tree clean). Written
  as the declaration `0074` decision 6 authorised conditionally, the condition having been
  discharged twice over: the `P9-H` drill ran green, and both defects the final sequence
  surfaced (`DEF-57`, `DEF-58`) were put to the operator and **fixed before declaring**
  (`P9-H2`, `P9-H3`) rather than declared over.
- **Model:** Fable 5. §11.2 routes lane `L4` to Sonnet; the `P9-I` brief's own Model field
  says to record the actual model as a deviation, and this is that record. The same
  session ran `P9-H3` (lane `L2`) under the same deviation, stated in that block's
  evidence header.
- **Helper agents:** none. Put at this session's gate and declined — the operator's
  standing answer (`0076` recorded the 49th consecutive; `P9-H2`'s session and this one
  continue the run). Ultracode was ON and does not override it.
- **Supersedes / amends:** nothing. This record **dispositions** criteria 3 and 7, which
  `0074` decision 5 handed to `P9-I` by name; it records the operator's four version
  answers from the `P9-H2` close gate and the `DEF-58` answer from `P9-I`'s own gate; it
  amends no frozen surface. `0056` is untouched and still governs installer publication;
  `0050` decision 5 is untouched; `0017`'s descope register is untouched and is what the
  descoped criteria resolve to.
- **Related:** `0074` (the completion sequence, decisions 5–7), `0075` decision 8 (the
  nine gaps this record must name), `0076` decisions 8 and 9 (this record's number, and
  the two-evidence split it must state), `0017`/`0018` (the descope this declaration is
  bounded by), `0056` (publication), `0044` (the clean-clone rehearsal), `0060` (digest
  discipline), `0069` (the budget ceiling, which gap 18 made partly inert in the packaged
  product), `0023` (the precedent for a control believed to exist that did not — the
  failure shape this record's explicitness guards against).

## Context

`0071` decision 7 and `0073` decision 7 held that the v1.0-complete question returns to
the operator at the first empty-board gate. It returned at `0074`'s gate and was answered
conditionally: *"once proved we can declare it."* The proof sequence then ran: `P9-F`
audited all 37 candidates and produced the gap list; `P9-G`–`P9-G4` fixed the six gaps
the operator chose as *everything that actively misleads a user*; `P9-G` closed green on
CI; `P9-H` compiled, installed and drove the product as it ships, end to end, from the
Start Menu shortcut to a one-hunk `.TcPOU` diff — and registered `DEF-57`, so the
completion question went back to the operator unprejudiced, who chose **fix first**
(`0076`). `P9-H2` fixed both halves and re-drove the ingest-and-naming leg on the rebuilt
artifact — and registered `DEF-58`, so at `P9-I`'s own gate the question went back
**again**, and the operator again chose **fix first, in the same session, without a
brief**. `P9-H3` fixed it and closed green. Nothing the final sequence surfaced remains
open, and nothing was declared over.

That is the context in one sentence: **this declaration sits on a drill that was allowed
to fail, twice did surface something, and twice was answered by fixing rather than by
declaring around it.**

## Decision 1 — what is declared, and what is not

**The v1.0 slice is complete.** Specifically: v1.0 is complete **against a six-criterion
set** — criteria 1, 2 (v1.0 language scope), 4, 5, 6 and 8 of `MILESTONE_2_MASTER_OUTLINE.md`
§5 — with criteria 3 and 7 **formally descoped and re-added at v2** (decision 2). The
phrase *"v1.0 complete"* never stands unqualified next to those two.

What this declaration does **not** claim:

- Nothing about the descoped v2 surface. `V1-DESCOPE-01`…`10` (`0017`) are outside the
  claim by construction, as is seam 5 of the fifteen migration seams, deliberately absent
  as `V1-DESCOPE-08`. Of the fifteen seams, **fourteen hold** (re-derived at `P9-F`;
  `BLUEPRINT_V2_5.md` §17.3's own "Thirteen hold; two do not" is stale in the favourable
  direction — decision 7).
- Nothing about the fifteen `cut` rows on the board. Cut is recorded, not erased; their
  re-add paths are `0017` and `0018`.
- No release artifact. **This block mints no git tag** — the pre-existing `v1.0-slice`
  tag (2026-08-17, at the slice cut, already on the remote) stands untouched, and no
  `1.0.0` tag is created — and installer publication stays out (`P5-B` is `cut`; `0056`
  governs and this record does not touch it — decision 6).
- Nothing about the tooling that builds the product (`0074` decision 7's two declined
  candidates stay declined).

## Decision 2 — the eight acceptance criteria, individually

Per `0074` decision 5, no record had ever dispositioned criteria 3 and 7 by name; this
one dispositions all eight. Evidence provenance follows `MILESTONE_2_MASTER_OUTLINE.md`
§5's rule set at `P9-F`: the block named is the one whose evidence file carries the
criterion. Citations are block id + commit SHA (RC-1).

1. **MET.** `/testdata` sample repo ingests cleanly; golden parser tests pass. Block
   `P1-F` at `acf6bc11740c05e3234fb09ca2c0366865dce3f7`, evidence
   `m2-criterion-1-ingest.txt`.
2. **MET for the v1.0 language scope.** Malformed **Structured Text** fixtures degrade
   gracefully — warning, no abort, never past `regex_chunk` (block `W3-E`, a Milestone-2
   wave block predating this board; evidence `m2-criterion-2-degradation.txt`). The
   standard-language remainder belongs to `W6-D`, which is **`cut`**; it travels to v2
   with the cross-domain parsers rather than being silently absorbed into "met".
3. **DESCOPED, re-added at v2.** Full HMI tag → QuickScript → ST → SQL path in the graph
   UI. Its parsers `W6-A`/`W6-C` and its drill `W9-A` are `cut` — re-derived from
   `PROGRESS.md` today, not taken from any brief. Cut before the slice began, by recorded
   decisions (`0017`, `0018`); calling this *unmet* would misdescribe a deliberate choice
   as a failure, and this record deliberately does not.
4. **MET.** `/context/preview` respects a configured token budget. Block `P2-B` at
   `b19fd7a8463356bf5a173bf0bc4b5cb1c60eb93d`, evidence `m2-criterion-4-preview.txt`.
5. **MET.** A finding on a `.TcPOU`-derived node jumps to the correct original XML line.
   Block `P3-B` at `a8c35a8be6bdb7830558e85bbd1e011c895499f9`, evidence
   `m2-criterion-5-linemap.txt`.
6. **MET.** The `{attribute ...}` + `%I*` fixture survives the fallback ladder without
   loss — `stage == structured`, zero fallback warnings, every pragma and direct address
   verbatim in `attrs`. Block `W3-E`, evidence `m2-criterion-6-ladder.txt`.
7. **DESCOPED, re-added at v2.** Two-project NetVar/ADS fixture with a
   `network_exchange` edge. `W5-I` is `cut` and `W5-G` behind it is `cut` — re-derived
   from `PROGRESS.md` today. Same disposition and same reasoning as criterion 3.
8. **MET, twice over.** Unwrap → edit → rewrap preserves GUIDs and yields a minimal
   diff: proven at `W4-D` (evidence `m2-criterion-8-rewrap.txt`) and re-proven on every
   CI run by the four `test_gate_*` tests; and demonstrated on the **installed product**
   by `P9-H`'s drill at `3d35b17256ea2a57018d863c6f0a5c34524bf178` — one hunk, one GUID
   and it is unchanged, no added or removed line (`m2-p9h-shipping-drill.txt` §19).

**The honest half of the descope, which this record must also carry.** A tester reading
the contract will expect the descoped surface to work, because the contract still
declares it. Re-derived from `CONTEXT.md`'s measured tables this session: **5 of 10 node
kinds and 4 of 7 edge kinds have a producer**, and **1 of 4 domains** is ever stamped
(`Domain.PLC`). The kinds with an enum member, a JSON-schema clause, a model validator
and a partial index — and **no code anywhere that constructs one** — are **eight**, not
the seven `P9-I`'s brief predicted (stated here because the brief said *re-derive*, and
the re-derivation disagrees with it): node kinds `script`, `hmi_tag`, `db_table`,
`db_column`, `db_routine`; edge kinds `sql_touches`, `tag_bind`, `network_exchange`.
All eight are **contract surface belonging to the cut cross-domain parsers** (`W6-A`,
`W6-C`, `W5-G`), not features. A descope that hides its own contract footprint is the
same failure as a declaration that omits a criterion; this one hides neither.

## Decision 3 — the evidence chain (RC-1: block id and commit SHA, never a path)

- **`P9-H`** at `3d35b17256ea2a57018d863c6f0a5c34524bf178` — the shipping drill: CI-lock
  build, install, Start-Menu launch, the whole journey on the installed product, and
  acceptance criterion 8 on the shipped artifact. Run `32487672218`, success.
- **`P9-H2`** at `9961f9a24833035a16efaf6e75a35630d0747323` — the `DEF-57` fix and the
  bounded re-drive of the **ingest-and-naming leg** on the rebuilt artifact: 47 copied /
  0 skipped, `stamped_projects` exactly `("PlantLine_PLC",)`, a generation resolving
  with nothing selected. Run `32497550115`, success.
- **The `0076` decision 9 split, restated as binding:** criterion 8 and the journey
  stand on `P9-H`'s drill **unchanged**; the ingest-and-naming leg stands on `P9-H2`'s
  re-drive. Neither is presented as covering the other, and neither is quietly dropped.
- **`P9-H3`** at `f14df07887c2e6d2461aa497108d6d0bfa8142b6` — `DEF-58` fixed: the
  findings the ingest records are rendered in the page, red-first, closed green in this
  same session. Run `32502203089`, success.
- **`P4-A`** at `1248e4ebe5b0640731783666be0f5695640f2de3` — the clean-clone rehearsal
  of the whole journey, twice, including the product's first real model call (`0044`).
- **`P6-E`** at `99f7e50ac4b94a67f9c0a53110ae8a803dee9183` — the installed product's
  first end-to-end ingest, the block that closed `DEF-44`/`DEF-45`/`DEF-46`'s family.
- **`P9-G`** at `5af88d3e84736c4b30c8a4a2dbf9068fe9bfa17d` — the name-collision refusal,
  and the CI run that closed it: run `32450622777`, success — the run this sequence's
  briefs call "the CI run that closed `P9-G`".

## Decision 4 — the defect register at declaration, with its categories

Re-derived this session by `P9-E`'s method — the register mixes two conventions, the
LAST `Status:` on a line is the live one, and a count that skips the entries with no
`Status:` field under-reports. **46 distinct `DEF-nn` entries** as of this record — 46
entry bullets under outline §1.3, lines 49–94, which sort as follows.

**This record first published 47 / 9 / 1 for the three numbers below, and the cause is
worth keeping.** The census script's entry pattern `^- \*\*DEF-\d+` was **not scoped to
§1.3**. It also matched **line 304**, a §4.2 scheduling bullet — *"DEF-20 closes at
W6-E, not at W5-D"* — which is not a register entry and carries no `Status:` field, so
`DEF-20` was counted a second time and landed in the no-field group. Meanwhile `DEF-20`'s
canonical entry at line 56 **does** carry a `Status:` field, whose value opens
*"remediated in W5-D by conduct"* — starting with neither "closed" nor "open", so the
script filed it as a non-standard *closure* wording. The two errors concealed each other
and the mismatch was reconciled by describing a combined `DEF-20`/`DEF-21` bullet that
does not exist. **Scope a register census to the register's own line range.** Corrected
at `P9-J`; the headline 46 was right throughout, and no open defect was ever hidden —
the paragraph below this list named `DEF-20` as still registered from the first version.

- **32** read closed in a LAST `Status:` field — `DEF-57` (closed at `P9-H2`) and
  `DEF-58` (closed by `P9-H3`) among them.
- **4** close under pre-convention wordings rather than the word "closed": `DEF-39`,
  `DEF-40`, `DEF-41` (*fix landed at the `P5-A` follow-ons*) and `DEF-42` (*unblock
  landed*). Closed in substance.
- **8** carry **no `Status:` field at all** and resolve only in prose: `DEF-12`,
  `DEF-14`, `DEF-16`, `DEF-17`, `DEF-17b`, `DEF-18`, `DEF-25`, `DEF-44`.
- **2** remain **open** — `DEF-56` by the word, `DEF-20` by its field's own prose.
  **`DEF-56`** (tooling/close, unowned) — the close
  script conflates *"the run is still executing"* with *"the verdict is unavailable"*;
  when it fires the recovery costs a second push and a second CI run, and no product
  path is affected. It fired twice in this final sequence — behind `P9-G2`'s and
  `P9-G3`'s closes (`CLEARED (superseded)` at both `push 1` entries) — and both runs
  were in fact green. And **`DEF-20`** (process, unowned) — its field reads
  *"remediated in W5-D by conduct; the register entry stays open until one subsequent
  wave closes with no unobserved push"* and ends *"`DEF-20`'s closing condition is
  unchanged and now measures from this point"*. `close-block.ps1` is the structural
  remediation that entry names, and no session has appended its closure.

`DEF-14`, `DEF-17b` and `DEF-20` — plus `DEF-48`'s residual gap, whose entry reads
closed — **remain registered by prior decisions**: `0074`'s "Not decided here" names all
four and changes none of them.

No defect registered by the final drill sequence (`P9-H`, `P9-H2`, `P9-H3`) remains
open. `P9-H3` itself registered nothing.

## Decision 5 — what remains registered and unowned

Named by pointer, never restated — each lives in exactly one home list:

- **The Candidates section**: 29 bullets under `PROGRESS.md` "Candidates — named, not
  yet owned", re-counted today — the set `P9-F` audited, each of those carrying its
  audit verdict, plus what later gates added (`P9-G3`'s `/settings` deferral and
  `P9-H`'s launcher-shutdown-logging observation among them).
- **The two tooling candidates `0074` decision 7 declined** (board coverage for the
  close tooling; preflight publishing its own gate count). Still declined; still
  registered.
- **`P5-B`'s cut installer-publication question**, which returns *exactly* as that row
  stated it if publication is ever wanted (`0056` decision 2, untouched here).
- **`DEF-56`** and **`DEF-20`**, the two entries that remain open, per decision 4.
- **`0075` decision 8's nine gaps**, named here as that record requires:
  - Gaps **12, 13, 33** — three cosmetic page gaps (two settings in different browser
    storages, the diagram hiding the tree, node kinds sharing an undocumented colour).
  - Gaps **8, 18** — the two inside `frontend/**`: the bare-`"python"` launch fallback,
    and no in-product way to configure a provider. **Both formally DEFERRED to v2 by the
    operator at the `P9-H2` close gate** (decision 6 carries the reasons).
  - Gap **21** — the interlock paragraph of `generate_st.md` has never been proven
    *honoured* by a real model. `P9-H` advanced it measurably — the paragraph is proven
    to **reach** the model in the payload actually sent — and the candidate stays live,
    because reaching is not honouring.
  - Gap **34** — `total_cost_usd` is reported to the provider layer on every request and
    discarded; surfacing it adds a public surface for a convenience.
  - Gaps **36, 37** — the tooling pair, above.
- **`DEF-58`'s residue is nothing**: it was fixed at `P9-H3`, not deferred.

## Decision 6 — the version decisions, and that they were the operator's

Taken at the `P9-H2` close gate on 2026-08-21, recorded with their reasons so a later
reader does not re-litigate the answers:

1. **Criteria 3 and 7: formally DESCOPED, not unmet; re-added at v2.** Both were cut
   before the slice began by recorded decisions, and the blocks behind them are `cut` on
   the board — that is what "descoped" means. Decision 2 states it per criterion.
2. **Gaps 8 and 18: DEFERRED to v2**, and the reasoning is narrower than "cosmetic":
   - **Gap 18 is a convenience gap, not a blocked path.** `BuildStartInfo` starts the
     backend with `UseShellExecute = false` and *adds* four `AUTOMATIONAI_*` values, so
     the child **inherits** everything else already in the environment. An engineer who
     sets the five `AUTOMATIONAI_LLM_*` names or `AUTOMATIONAI_CONTEXT_BUDGET` in
     Windows first *does* reach the backend with them. What is missing is a way to do it
     **from inside the product**.
   - **Gap 8 is unreachable on a working install.** The bare-`"python"` fallback fires
     only when the packaged backend executable is absent — that is, when the install is
     already broken. It makes an already-failed install fail *confusingly*; it cannot
     affect a working one.
3. **`1.0.0` is cut in `CHANGELOG.md`** — a real version, not another `-slice` entry.
   `CHANGELOG.md:5` already declares Semantic Versioning; cutting `1.0.0` is what makes
   the number mean something: **1.0.0 is what the product does today, 2.0.0 is what it
   will do.** The existing `[1.0.0-slice]` entry stands unchanged as the record of the
   development slice, and `[Unreleased]` stays, empty, above the new entry.
4. **A standing `ROADMAP.md` is created** (decision 8), because what a roadmap covers
   was spread across six lists that never referenced each other.

And the two hard boundaries on answer 3, stated as halt-grade:

- **`API_VERSION` is not bumped.** `backend/app/version.py` is the **IPC contract
  version** — its own docstring says so — pinned to `info.version` in
  `contracts/openapi.json` and the bootstrap handshake. That it happens to read `1.0.0`
  on the day product 1.0.0 is cut is a coincidence of numbers, not a coupling; it moves
  only when the HTTP contract breaks.
- **Cutting `[1.0.0]` in the changelog is not minting a release.** No new git tag is
  created — the `v1.0-slice` tag from the slice cut is pre-existing and untouched — and
  no installer is published; `P5-B` is `cut` and `0056` governs, untouched by this
  record.

## Decision 7 — known documentation drift, deliberately not fixed, recorded for the last time

`BLUEPRINT_V2_5.md` is **read-only**. Its three stale claims, first recorded at `P9-F`,
are recorded here for the last time rather than edited:

- **Line 176** — "a local **nine-gate** preflight … nothing is pushed". Falsified twice
  over: `0050` resumed pushes 2026-08-17, and `0073` added the tenth gate at `P9-E`.
- **Line 258** — "§11 records that CI is suspended as a gate (`0019`): a local
  nine-gate preflight is the enforcing gate". Same double falsification.
- **Line 304 (§17.3)** — "Thirteen hold; two do not." Stale in the *favourable*
  direction: re-derived at `P9-F`, **fourteen** of the fifteen migration seams hold, and
  the one that does not is deliberately absent as `V1-DESCOPE-08` (seam 5).

Anything else a reader finds in that file that disagrees with a decision record: the
later record governs, which is the file's own header rule.

## Decision 8 — `ROADMAP.md` indexes six lists; three files point at it

A new top-level `ROADMAP.md` exists as of this block. **Its job is to INDEX, never to
restate**: every item cites its home list, and its counts carry their derivation date,
because they are stale the next time a row closes. The six lists: `0017`'s
`V1-DESCOPE-01…10`; `PROGRESS.md`'s "Cut from v1.0"; its "Candidates"; its "Standing
obligations"; the `DEF-nn` register; and the two descoped criteria plus the two deferred
frontend gaps (this record, decisions 2 and 6).

Three pointers are added, one of which is a **repair**: `README.md`'s "Where to go next"
answered *"What is being built next?"* with `PROGRESS.md` — and this block empties that
board, so the pointer is re-aimed at `ROADMAP.md` with `PROGRESS.md` left named as the
task-state file it remains. `START_HERE.md` §6's authority table and `CLAUDE.md`'s
"Where things live" table each gain a `ROADMAP.md` row.

## Consequences

- **The board is empty.** 0 `todo` rows after `P9-I` ticks. That is the intended end
  state of the v1.0 slice, not a prompt to invent work; the next feature version is
  **`2.0.0`**, and `ROADMAP.md` indexes what it holds.
- The completion question that `0071`/`0073`/`0074` kept returning to the operator is
  **answered and closed** for v1.0. It does not return again for this slice.
- `P9-I`'s brief predicted seven producer-less kinds; the record carries eight
  (decision 2). The brief is a plan document and is not corrected retroactively; this
  sentence is the correction.

## Not decided here

- **Anything about v2's schedule, order, or content beyond indexing.** `ROADMAP.md`
  states what is deliberately not scheduled; nothing in it is a commitment.
- **The tag / publication question.** `0056` decision 2's wording stands verbatim: if
  installer publication is ever wanted, the question returns exactly as `P5-B` stated
  it, and it still takes a record.
- **Whether `frontend/**` unfreezes for gaps 8 and 18.** Deferred to v2 with the gaps
  themselves; still the operator's.
- **`DEF-56`'s fix.** Close-tooling is `0022`/`0073`'s surface; the defect is open,
  unowned, and documented.
- **The three page-setting storages** (candidate 12) and **any retention rule for
  `AUTOMATIONAI_DATA_DIR`** (`0038` decision 4). Both stay exactly where their records
  left them.
