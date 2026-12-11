# Block

**`P4-C` — `BLUEPRINT_V2_5.md`: the product record. Take V2.4's sixteen sections through
the `V1_SLICE_MASTER_PLAN.md` §3.7 delta, reconciled against what actually shipped rather
than against what §3.7 predicted, and add the new §17 corporate-migration path — with the
fifteen `0017` migration seams audited against the code before they are published as
fact.**

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 4, line 120 |
| Lane | `PLAN` (writes one new root document plus one pointer line in `CLAUDE.md`) |
| Dep | `P4-B`, `P4-D`, `P4R-B` — all `[x] done`, verified in the file at `be5258c` |
| Proof | `ev:m2-p4c-blueprint-v25.txt` — **strengthened at authoring** from `file:BLUEPRINT_V2_5.md`, see fact 10 |
| Plan anchor | `V1_SLICE_MASTER_PLAN.md:237` (§3.7, the V2.5 delta), `:983` (§13 item 1), `:1076` (§14, sized **M = 2–3 sessions**) |
| Brief authored | 2026-08-17 (UTC), against `be5258c`, row was `spec:-` |
| Record owed | `0048` — the split, the gate answers, and the seam disposition |

**Execution is owed to a fresh session** per `run-block` §1.3. The operator was asked and
chose author-now/build-later — the **twenty-sixth** consecutive time that fork has been put
and answered the same way. The same gate answered **fully solo** for the authoring session;
the executing session runs its own per-session gate (helpers, model) and inherits nothing
from this one.

**The row was split at authoring.** `P4-C` was measured at 2–3 sessions and the operator
chose the split. Everything below is `P4-C` only; the repository record and the tag are
`P4-C2`. See "What moved to `P4-C2`".

## What this block is

`BLUEPRINT_V2_4.md` is the product spec, and `CLAUDE.md` calls it **read-only**, with
`0017` and `0018` overriding it where they disagree. That arrangement was always meant to
end here: V2.5 is the document where the overrides stop being errata and become the text.

Three things make it more than a transcription of §3.7.

**§3.7 was written before Phase 0 ran.** It is a forecast of the delta, authored when the
slice was 28 planned sessions of unbuilt work. Thirty-one decision records have landed
since. Where §3.7 and a decision record disagree, **the record governs and the disagreement
is stated in `0048`** — not silently resolved. Fact 3 is the one that is already known to
disagree; the executing session must assume it is not the only one and check each bullet.

**§17 publishes a promise, and two-fifteenths of it was never built.** `0017` bought the
Bit9 descope by committing to fifteen migration seams — the entire v2 retrofit budget,
"binding on v1.0". Seams 3 and 4 name two functions that do not exist in the codebase, and
the one place v1.0 actually runs an external program bypasses seam 3 (fact 1). §17 is the
section that tells a future reader those seams held. It must not say so until they have
been checked, and where they did not hold it must say that instead.

**Nobody has ever audited the seams.** `0017`'s `STRICT_STATIC_VIOLATIONS` register still
reads `_(none yet)_`, and its own seam 6 says entries are appended *"at the moment each
violating feature lands — not retrospectively"*. An empty register is a valid state; an
unchecked one that looks empty is the same failure `CLAUDE.md` records against
`board.ps1 -Check` — **a session believing a control existed**. The audit is this block's
work, its result goes in the evidence file, and §17 is written from the result.

## The gate — questions and answers, 2026-08-17

Put in two interruptions against `be5258c`. Recorded here because the row is `spec:-`;
`0048` carries them too. **The executing session must not re-ask 1–6, and must still run
its own per-session gate (helpers, model), which never carries.**

1. **Proceed with `P4-C`?** — *"Yes, start P4-C"*.
2. **Brief, or operator-directed at the gate?** — *"Author brief, execute fresh"*. The
   `P2R-A`/`P1-A2`/`P0-P` PLAN-row precedent (operator-directed, no brief) was named and
   not taken; the twenty-five-block author-then-execute precedent was.
3. **Helper agents?** — *"Solo"*. Offered read-only helpers for the discovery half and
   declined, with the standing reason: a brief's value is that its facts trace to something
   read first-hand. An "ultracode" harness default was signalling for multi-agent fan-out;
   the operator's answer overrides it, and lane discipline stands regardless.
4. **The tag** — *"Tag locally in P4-C"*. Under `0019` nothing pushes, so `v1.0-slice` is a
   local tag: recoverable, re-pointable, and pushable unchanged if `0019` is lifted.
   **The split moved the tag to `P4-C2`**, which is the block that now ends the pair. The
   intent — tag it, locally, as part of this work — is unchanged.
5. **Split the row?** — *"Split into P4-C + P4-C2"*. Seam picked by mechanism: V2.5
   describes the **product**; the outline split, `docs/history/`, `START_HERE.md`,
   `README.md` and `CHANGELOG.md` describe the **repository**. The order is forced —
   `START_HERE.md` §6 and `README.md` both have to point *at* `BLUEPRINT_V2_5.md`, so it
   must exist first.
6. **The unbuilt seams?** — *"Document honestly, register DEF-38"*. Building
   `resolve_external_binary()` first was offered and declined; amending `0017` to descope
   seams 3 and 4 was offered and declined. §17 states the seams and says plainly which two
   are unimplemented; `DEF-38` carries the fix.

## What moved to `P4-C2`

`P4-C2` is created by `0048` on `0033` decision 3's precedent (a row created into this
board by record). It is `dep:P4-C`, lane `PLAN`, `spec:-`, and owns:

- `MILESTONE_2_MASTER_OUTLINE.md` §4 **and** §4.1 → the three-line pointer, with the
  superseded wave tables moved into `docs/history/` (§9's disposition table,
  `V1_SLICE_MASTER_PLAN.md:805`).
- `docs/history/` created, and the four root/verification files still owing a disposition
  moved into it with a `HISTORICAL — superseded at <sha>` banner:
  `MILESTONE_2_PLAN.md` (178 lines), `CHECKLIST_M1.md` (71), `CHECKLIST_M1_T2.md` (24),
  `docs/verification/m1-remediation-status.md` (236),
  `docs/verification/m1-tier2-checklist.md` (281). Retires the root-file-disposition
  candidate (`PROGRESS.md:419`) and lets it fix the dangling pointer named at `:427`.
- `START_HERE.md` — §3 step 2 still says `git push origin main` and step 7 still says read
  a CI verdict; `0019` abolished both. §5 still says decision records run `0001`…`0018`.
  §6 still names `BLUEPRINT_V2_4.md`. §7 rule 1 is about a push/CI boundary that no longer
  exists.
- `README.md` — 16 lines, and materially false about v1.0: it advertises Bit9 compliance
  (descoped, `0017`), a C# WPF desktop application (frozen, `0018`), and QuickScript / C# /
  C++ / MySQL support (`W6-A`/`W6-C` both `cut`), plus multi-agent generation, formal
  verification and SITL, none of which shipped.
- `CHANGELOG.md` — **the largest single piece of the original row.** Its last entry is
  `M2 W5, deliverable S2-7`. Everything from `W5-F` through Phase 4R — the whole v1.0
  slice, fifty-three board rows — has no entry. §13 item 7 wants one entry per phase, not
  per block: Phase 0, 0R, 1, 2, 2R, 3, 4, 4R.
- `V1_SLICE_MASTER_PLAN.md` §4.1's lane table gains the missing `backend/app/parsers/**`
  row (candidate at `PROGRESS.md:524`, raised at `P4-D`). **Note the collision:** the row's
  phrase "outline §4.1 split" is `MILESTONE_2_MASTER_OUTLINE.md` §4.1 (the superseded
  schedule table); the missing lane row is `V1_SLICE_MASTER_PLAN.md` §4.1 (the four-lane
  table). Two different files, two different §4.1s, two separate edits.
- **The tag `v1.0-slice`**, local, annotated, as the block's terminal act.

`P4-C2` inherits no answers from this gate except 4. Its own brief is owed at its own gate.

## Facts verified at authoring (2026-08-17, at `be5258c`)

Each was derived by running something, not by reading a prior handoff.

1. **`resolve_external_binary()` and `ensure_asset()` do not exist, and seam 3 has one live
   violation.** `git grep -c` for `resolve_external_binary`, `ensure_asset` and
   `ERR_STRICT_STATIC_UNSUPPORTED` over tracked files excluding `docs/` and `*.md` returns
   **zero files for all three**. Repo-wide, the only hits are `0017:84` and
   `V1_SLICE_MASTER_PLAN.md:161`/`:249` — prose, never code. `provider.py:339` resolves the
   delegated CLI with `shutil.which(CLI_EXECUTABLE_NAME)`, and its own docstring at `:336`
   says *"Resolved by **name on PATH**"* — which is seam 3's third fallback used as its only
   step. This is a **seam miss, not a Strict-Static violation**: seam 3 is binding on v1.0
   and unimplemented, whereas the `STRICT_STATIC_VIOLATIONS` register is for features
   violating a *suspended* clause, and `V1-DESCOPE-09` covers verification-engine binaries,
   which the delegated CLI is not. Keep that distinction in §17; conflating them
   overstates the problem and understates the seam.
2. **§3.7's `§4.3` / `§4.4` are not errors and not missing sections.** V2.4 has no `## 4.3`
   heading, and a session grepping for one will find nothing and may conclude the target is
   gone. The blueprint uses `§4.<item>` for §4's numbered Advanced Settings list — proved by
   the blueprint citing *"the §4.7 timeout"* at `:135`, which resolves to item 7 at `:63`.
   So **§4.3 = `BLUEPRINT_V2_4.md:59`** (SQLite-Vec, *"best Strict Static fit"*) and
   **§4.4 = `:60`** (the Strict Static Execution Mode toggle). Resolve by content, not by
   heading search.
3. **§3.7's renderer bullet is superseded and must not be transcribed.** It says strike
   *"so it remains Bit9-whitelistable"* and **flip the default to WebView2 + Cytoscape.js**,
   SkiaSharp as the alternative. `0018` — later, and `CLAUDE.md` names it as an override —
   ships an HTML page served by the backend on `127.0.0.1`; there is no WebView2 host in
   v1.0 at all. `0017:132` names the same flip and is also earlier than `0018`. V2.5 §4
   describes **what shipped**: a served page, with Cytoscape.js vendored into
   `backend/app/ui/vendor/` at `P3-B2`. This is the one §3.7 bullet already known to
   disagree with the record; check every other bullet the same way.
4. **§3.7's §9.2 bullet has a precise target.** The *"Static engine distribution (new in
   V2.2)"* paragraph is `BLUEPRINT_V2_4.md:136`. That is the paragraph moved verbatim into
   §17. The nuXmv licensing paragraph immediately below it (`:137`) is explicitly unchanged
   by §3.7 — leave it in §9.2.
5. **The `STRICT_STATIC_VIOLATIONS` register is `_(none yet)_`** (`0017:126`) and has never
   been audited. Seam 6 forbids retrospective appends. **If the audit finds a genuine
   violation, that is a `0017` amendment question and the block halts** (`run-block` §7) —
   do not append a row to a frozen record's table on this block's own authority.
6. **V2.4 has sixteen `##` sections; §17 is genuinely new**, and §16 is the changelog, which
   §3.7 says gains the V2.4 → V2.5 entry.
7. **Three of §13's ten items are already discharged.** Item 2 — `0017` and `0018` both
   exist. Item 9 — `THIRD-PARTY-NOTICES` was trued up at `P4-B` (`ev:m2-p4b-licence.txt`).
   Item 10's *"final push watched per RC-2"* is superseded by `0019`; the tag is local.
   Verify each rather than redoing it, and say so in the evidence.
8. **§13 item 4 names `CLAUDE.md`, and `PROGRESS.md`'s row does not.** Everything item 4
   asks for — halt-not-improvise, lane rules, read discipline, the `PROGRESS.md` pointer,
   the `docs/agents/` pointer — is present in the 282-line file. Item 4 is **already
   discharged and is not rewritten here.** The one edit `P4-C` does owe is its "Where things
   live" table row, which names `BLUEPRINT_V2_4.md` as the product spec; that re-points to
   V2.5 **in the same commit that creates V2.5**, or the contract points at a superseded
   document.
9. **`0034` is an input, not an obligation.** `0034` decision 3 makes the language-and-vendor
   rule library a `P4-C` input for §17, and says in the same breath that `P4-C` *"is not
   blocked by it and does not have to adopt it"* (`0034:114-115`). A §17-adjacent sentence
   about growing past one vendor is welcome; the record is explicit that declining is also
   correct. It is a two-way door either way.
10. **The proof field is strengthened.** The row carried `proof:file:BLUEPRINT_V2_5.md`,
    which `board.ps1 -Check` resolves by `Test-Path` alone (`board.ps1:478`) — the row would
    pass whether or not the pass ever happened, the exact weakness `P4-B` fixed on the
    `P1-E` precedent. Changed to `proof:ev:m2-p4c-blueprint-v25.txt`, which `-Check`
    enforces properly (file exists, contains its own cited SHA, SHA is an ancestor of
    `HEAD`). `close-block.ps1:83` reads that bare `proof:ev:<file>` form to choose the
    evidence filename and rewrites it to `ev:<file>@<sha>` at the tick — so this is exactly
    the shape the close tooling expects.

## The decision record — `0048`, owed and committed by the authoring session

Authored with this brief, not by the executing session, because it ratifies the split that
creates `P4-C2` and carries the six gate answers. It records: the split and its `0033`
decision 3 precedent; the six answers verbatim; the seam disposition (document, do not
build, do not descope) and the `DEF-38` registration; and the standing statement that
§3.7 is a **forecast** superseded by the records where they disagree.

`0048` is **not** a `run-block` §5 halt. It touches no interlock, auth/token, Job Object,
path guard, apply gate, MCP surface or prompt-injection declaration. `DEF-38`'s *fix* would
touch `provider.py`, which is why the fix is a defect row and not this block.

## The work, in order

### Phase 0 — re-derive preconditions (do not trust this brief's assertions)

`git status -sb`, `git ls-remote origin refs/heads/main`, `scripts/board.ps1 -Check`. Confirm
`P4-B`, `P4-D`, `P4R-B` are `[x]`. Confirm `BLUEPRINT_V2_5.md` does not exist and
`git tag -l` is empty. Re-run fact 1's `git grep -c` — if `resolve_external_binary` now
exists, facts 1 and 5 and gate answer 6 are all stale and the block halts to re-gate.

### Phase 1 — the seam audit, machine-written

Walk `0017`'s fifteen seams (`0017:79-104`) against the shipped code, one line of evidence
each: the identifier or call site that satisfies it, or `NOT IMPLEMENTED` with the search
that proves the absence. **Record the exit code of every absence search** — a search that
finds nothing exits non-zero with empty stdout, and that is the passing result. Then the
`STRICT_STATIC_VIOLATIONS` question: does any v1.0 feature violate a *suspended*
`V1-DESCOPE-nn` clause? Answer per clause, not in aggregate. Fact 5's halt applies if any
answer is yes.

This audit is the block's only original research. Everything after it is writing.

### Phase 2 — map §3.7 bullet by bullet

Ten bullets at `V1_SLICE_MASTER_PLAN.md:239-260`. For each: the V2.4 target resolved by
content (facts 2 and 4), and either *"applies as written"* or *"superseded by `<record>`,
V2.5 says `<what>` instead"*. Fact 3 is one known supersession; assume it is not the only
one. The map goes in the evidence file and the supersessions go in `0048`.

### Phase 3 — write `BLUEPRINT_V2_5.md`

Sixteen sections carried through the Phase 2 map, plus §16's V2.4 → V2.5 changelog entry
and the new §17 built from Phase 1's result: the current §2 verbatim, the fifteen seams
**with their audited status**, the rendered `STRICT_STATIC_VIOLATIONS` table, and cert lead
time. `BLUEPRINT_V2_4.md` stays on disk, unmodified — it is the superseded original and
`P4-C2` decides whether it moves to `docs/history/`.

Then the single `CLAUDE.md` pointer edit from fact 8, in the same commit.

### Phase 4 — evidence assembly (`m2-p4c-blueprint-v25.txt`)

Machine-written. The seam audit verbatim with its exit codes; the §3.7 map; the three
already-discharged §13 items each verified rather than asserted; a `git diff --stat`; and
preflight 9/9. Assemble with bash appends and an OS-level redirect — a PowerShell-level
`2>&1` is what `DEF-37` killed a close with.

### Phase 5 — close

Preflight, then `close-block.ps1 -BlockId P4-C`. Run `-WhatIf` first and halt if the mode
line is not `LOCAL-ONLY`. **Invoke it from Bash with an OS-level redirect** —
`powershell.exe -ExecutionPolicy Bypass -File ./scripts/close-block.ps1 -BlockId P4-C > log 2>&1`,
`timeout: 600000` — per `DEF-37`, which is still open and still has no code fix. Hold the
turn until it completes; ending the turn between the evidence commit and the tick trips the
Stop guard's reverse-drift check and spends the once-per-session block.

## Anti-patterns — each has already cost a session somewhere

- **Transcribing §3.7 verbatim.** It is a forecast from before Phase 0. Fact 3 is a bullet
  that would put a WebView2 host into the spec of a product that has none.
- **Grepping for `## 4.3`.** Fact 2. It resolves by content, and the blueprint's own
  `§4.7` citation proves the convention.
- **Publishing the seams without the audit.** The whole point of §17 is that a future
  reader trusts it. An unchecked empty register looks identical to a checked one.
- **Appending to `0017`'s table.** Frozen record, and seam 6 forbids retrospective entries.
  If the audit finds a violation, halt.
- **Writing product code.** `DEF-38`'s fix is `provider.py`. This is a `PLAN` block.
- **Rewriting `CLAUDE.md`.** Fact 8 — one pointer row, nothing else.
- **Touching the `CHANGELOG`, `README`, `START_HERE`, the outline, or `docs/history/`.**
  All `P4-C2`. Naming them here is not permission to do them.
- **Tagging.** `P4-C2`.

## What is deliberately NOT owed here

- The tag, and every `P4-C2` deliverable listed above.
- `DEF-38`'s fix. Registered, not built (gate answer 6).
- Any `0017` amendment. Offered at the gate and declined.
- Criterion 3's orphaning (`W6-A`/`W6-C`/`W9-A` all `cut`, no record disposes it) — it has
  been explicitly not-owed since `P3-B` and stays a candidate. V2.5 may state what v1.0
  covers without adjudicating it.
- Every other carried candidate at `PROGRESS.md:266` onward.
