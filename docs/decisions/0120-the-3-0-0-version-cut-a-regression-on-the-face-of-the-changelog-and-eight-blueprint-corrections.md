# 0120 — The 3.0.0 version cut: the release ships with its regression on the face of the changelog, the blueprint is corrected at eight sites, and one of them is a quotation that cannot be edited

- **Date:** 2026-08-28
- **Status:** accepted
- **Block:** `P14-K`, at its authoring gate. Its row is `spec:-`, so the brief is owed by
  the session that starts the row (`0080` decision 3), and the missing fact is *whether a
  release cut proceeds at all when the acceptance drill measured a regression*. This record
  is that missing fact. `docs/plans/v2/P14-K.md` is authored against it in the same session
  and **executed in a fresh context** (`0085` decision 2, whose precondition — the brief
  already on disk — this commit satisfies).
- **Model:** Opus 5 — `0080` decision 5's default. `run-block` §5's list was examined
  **against this row's own diff surface** and is **not reached**: the block edits version
  strings, prose, a changelog and a board row. The near miss is named rather than left
  implicit — this block writes *prose about* engine distribution and the path guard that
  implements it, so `backend/app/external_assets.py` is on the brief's forbidden list,
  because prose about a guard is not the guard.
- **Helper agents:** the question **was put** at this gate, per `run-block` §4, in plain
  language with pros, cons and a recommendation, and the operator answered **solo**. That
  is a genuine decline and **the run advances by one**. **No running total is restated**,
  on `0114`'s convention — *a count written into a record is stale the moment the next gate
  runs* — and because `0108` already established that what the run advances *to* **cannot
  be derived cleanly**: `0106` recorded `P13-M`'s decline as the *fifty-fifth* after `0097`
  had already placed the run at *fifty-seven*, so the serial numbers in the record set
  contradict each other and no later record can repair them by picking one. The **events**
  are unambiguous and are what this bullet records. `run-block` §4's anchor stands at **46
  consecutive declines as of `P9-F`**. This session's own standing instructions
  independently carry *do not call the Agent tool unless the user requested it*, and
  ultracode was ON and does not override it; the answer and the instruction agree, so
  nothing turns on which governs.
- **Supersedes / amends:** nothing frozen is edited. It **renews** `0070` decision 5's
  authorisation — a block corrects the blueprint's status columns in the same change that
  falsified them — for eight enumerated sites and for nothing else (decision 3). It
  **corrects a citation** in `0115` decision 2 and in the `PROGRESS.md` `P14-K` row, both
  of which name `BLUEPRINT_V2_5.md:129` where the clause is at `:130` (decision 7).
  `0017`, `0106`, `0107` and `0119` are read and not edited.
- **Related:** `0106` (the 2.0.0 cut; this record is its 3.0.0 counterpart and copies its
  shape deliberately), `0119` decisions 1, 2 and 3 and its six standing obligations,
  `0117` decision 3, `0116` decisions 3, 5, 6 and 7, `0115` decisions 1 and 2, `0114`,
  `0110` decisions 3 and 4, `0107` decisions 1, 2 and 4, `0095`, `0081` decisions 3, 4
  and 5, `0080` decisions 2, 3, 5 and 6, `0079` decisions 1 and 4, `0077` decision 6,
  `0070` decision 5, `0060`, `0049` decisions 3 and 5, `0019`, `0017`.

---

## Why this record exists

`P14-K`'s row describes the cut in one line — *changelog, the three declarations, an
annotated `v3.0.0` tag, and `API_VERSION` re-derived against the envelope rather than
assumed* — and then hands the block *"three falsified `BLUEPRINT_V2_5.md` lines"*.

Two things in that sentence are not true, and a third question the row never asks turned
out to govern everything else:

- **There are eleven falsified blueprint claims, not three**, and four of them have been
  false since `P9-A` on 2026-08-20 — eight days — with no record naming them.
- **One of the three the row does name is at a different line than every record says.**
- **The row assumes the cut happens.** `P14-J` measured the release's headline feature
  making the product *worse*. Whether 3.0.0 cuts at all is a real question, it is the
  operator's, and `0119` explicitly declined to answer it: *"`P14-K` is the version cut and
  is **not** the row that fixes this."* That says who does not fix the defect. It does not
  say whether the release waits for the fix.

## The gate — questions and answers, 2026-08-28, against `c64a8f5`

Four questions were put in plain language with costed options and a recommendation on
each. All four answers are **binding** on the executing session (`0080` decision 3), which
transcribes them rather than re-putting them.

| | Question | Answer |
|---|---|---|
| Q1 | Does 3.0.0 cut now, given the drill regressed? | **Cut now, and own the fix** — the third option, not the recommended first |
| Q2 | How wide does the blueprint true-up go? | **The three named plus the five derived** — the recommendation |
| Q3 | Resume pushes before the cut, or stay local-only? | **Stay local-only** — the recommendation |
| Q4 | Helper agents, or solo? | **Solo** — the recommendation |

**Q1's answer was not the recommendation, and the difference is the whole of decision 5.**
The option put was *cut now, and in the same block promote the qualified-path defect from a
candidate to a real board row so it is owned before anyone opens 4.0.0*, with its cost
stated: adding a row after the last row of a phase needs a gate record of its own
(`0080` decision 6), so the answer is the cut plus a small record. This is that record.

## Decision 1 — the cut proceeds, and the regression goes on the face of the changelog

`P14-J` measured the prover making the product **worse** (`0119` decision 1):

| | prover-off | prover-on |
|---|---|---|
| detection, 8 planted defects | **5 TP / 0 FP / 3 FN** | **4 TP / 0 FP / 4 FN** |
| repair, twelve fixtures at cap 3 | **4/12** repaired, 30 calls | **3/12** repaired, 27 calls |

Both regressions are the same fixture, `vfd-speed-error-wrong-source`, and the same
mechanism: the formalizer emits instance-qualified paths, `models_for_claims` builds a
model of one POU whose symbols are its own locals, the property does not resolve, and
`unverifiable` supersedes a correct agent `fail` under `0108` decision 2.

**The release cuts anyway.** Three reasons, and all three belong in the entry rather than
only here:

- **`0081` decision 5 makes the direction explicitly not a gate**, and `0107` and `0119`
  both carry that clause forward unweakened. A drill is allowed to fail. The rule was
  written before the number existed, which is the only time such a rule can be trusted.
- **The regression cannot reach a user who does not opt in.** Derived, not assumed:
  `Requirement.formal_property` is null out of extraction —
  `backend/app/requirements/models.py:154` is the sole `formal_property=` keyword
  assignment anywhere under `backend/app/` — and a non-null value is written in exactly one
  module, `backend/app/requirements/formalize.py`, reached only through
  `POST /requirements/formalize`. With nothing posed, `routes/verify.py:738-743` and
  `repair/coordinator.py:525-526` both take the empty branch and the product behaves byte
  for byte as 2.0.0 did. The prover is not a switch that ships on; it is a screen someone
  has to visit.
- **The cut is bookkeeping.** Every line of 3.0.0's code is already on `main`. Holding the
  tag delays a label without improving a product, and cutting prevents no later fix.

**What the entry may not do is bury it.** Both arms' numbers stand beside each other in
the entry's own body. `0107` decision 1's rule binds word for word: **57.2% is an upper
bound on reach, never a target**, and no part of the entry or the evidence may state a
coverage target as a construct percentage. `0119` decision 2's property-authoring hazard —
a drafted property that is right about the model and wrong about the scan, spending the
whole repair budget on correct code — goes in as a **stated limitation of the release**,
which is the honest place for it: the product already warns of it in its own words and
`P14-H` built the review screen to catch it.

**The option that was declined, with what it would have cost**, recorded so it is not
re-argued: *hold the cut, fix `0119` decision 1, re-run the drill, cut on the better
number.* Its real benefit was named — *"3.0.0" would then mean the prover works* — and so
was the cost: at least two further blocks, one of them a re-run drill against `P14-J`'s own
**120-model-call** ceiling, plus a gate record to put those rows on a board whose last
active row is `P14-K`. It was not taken.

## Decision 2 — `API_VERSION` stays `1.0.0`, and the finding is re-derived, not cited

`0077` decision 6 makes moving `API_VERSION` a halt. It reads `1.0.0`, and so do
`contracts/openapi.json:5` and `backend/tests/test_envelope_freeze.py:1145`.

Measured against `v2.0.0` at this gate rather than inherited from `0106` decision 2 — **a
halt-grade question answered by citation is answered by nobody**:

```
removed paths=0 methods=0 schemas=0 props=0 added paths=2 schemas=3 now paths=28 schemas=33
```

Purely additive: `/config/verification` and `/requirements/formalize`, plus
`VerificationConfigRequest`, `VerificationConfigView` and `RequirementsFormalizeRequest`.
Nothing removed, nothing newly required. The same check against `v1.0.0` also returns zero
on every removal counter, so the contract has been additive across **both** release
boundaries.

**A non-zero removal counter at execution time is a halt**, not a note: it would mean the
contract broke between `c64a8f5` and execution, and `API_VERSION`'s disposition would be a
different question than the one answered here. The three files are on the brief's
**forbidden list** rather than annotated with a warning, because forbidding a file is a
control and *"edit it carefully"* is not one.

After this block **three declarations read `3.0.0` and the fourth reads `1.0.0`** — the
third release running that `0081` decision 4 predicted correctly, and the divergence stays
correct.

## Decision 3 — the blueprint is corrected at eight sites, one is annotated rather than edited, and two regions are forbidden

`CLAUDE.md` marks `BLUEPRINT_V2_5.md` **read-only**. That rule is **not relaxed**; it is
what makes an enumerated, recorded exception necessary. The precedent is `0070`
decision 5, which authorised `P9-A` to correct the blueprint's status columns **in the same
change** that falsified them, dated and citing its block and record. This decision renews
that authorisation for eight sites and for nothing else.

**The three the row names:**

| Line | Claim | Falsified by | Correction |
|---|---|---|---|
| `:207` | D6 status cell, *"**Not reached** — no engine ships"* | `P14-B` | Rewrite the status cell |
| `:285` | V2.4's static-engine-distribution paragraph | `P14-B`, **in letter only** | **Annotate beneath. Never edit** |
| `:130` | *"1800 attempts — thirty minutes"*; *"must exceed 3 × 300 s"* | `P14-I` | Rewrite both halves |

**`:285` cannot be edited, and this is the finding that changes how the row is executed.**
It is introduced at `:284` as V2.4 §9.2's engine-distribution paragraph **verbatim**, and
it *is* verbatim: measured at this gate, it differs from `BLUEPRINT_V2_4.md:136` by exactly
**14 characters** — the dropped parenthetical `(new in V2.2)` — with the first 28
characters identical. Rewriting the quoted requirement would falsify the word *verbatim*
one line above it and silently edit a superseded document's wording inside a section whose
entire purpose is to carry that wording across unchanged. `P14-B`'s gate said *"the wording
is what is wrong, not the folder"*, which was right about the folder and wrong about the
remedy: **a quotation is not fixed by rewriting it.** The correction is an annotation
beneath the block quote, naming `P14-B`, this record, and the folder the code actually
uses.

**Five more, named by no record at all**, all found by derivation at this gate:

- **`:77`** and **`:145`** carry `[v1.0: deferred]` markers whose *trailing prose* is
  present-tense and now false — *"no verification engine"*, and *"no engine ships, no SMV
  translation exists, and `/verify` creates a job that no engine consumes"*. The markers
  themselves are correctly scoped to v1.0 and stay; the prose beside them does not.
- **`:240`**'s Milestone 4 row still reads **Not reached** for ST→SMV translation and
  formal-verification hooks, both built by `P14-D` and `P14-F`.
- **`:254`, `:304`, `:324` and `:326`** were falsified **by `P9-A` at `387285a` on
  2026-08-20**, not by Phase 14. That block corrected §9.2's paragraph and §17.3's two seam
  rows and left every summary claim depending on them contradicting the table immediately
  above: *"both are recorded as unbuilt"*, *"Thirteen hold; two do not"*, *"Seams 3 and 4
  are binding on v1.0 and unbuilt"*, *"v1.0 therefore ships carrying a known unmet
  commitment"*. **Eight days standing.** This is the same failure shape `CLAUDE.md`'s
  line-endings section exists to prevent — a wording that reads true and is carried forward
  false — and the cheapest moment to fix it is the block already opening the file.

**Two regions inside the writable file are byte-forbidden.** §17.2's `V1-DESCOPE-09` row
and §17.4's `STRICT_STATIC_VIOLATIONS` register both still read as though no engine exists.
§17.4's own rule says a violating feature is appended *"in the same block that lands it,
never retrospectively"*, and that a violation found retrospectively **"is an amendment
question for `0017`, not a row to be added on the finder's own authority."** `0017` is
frozen. So `P14-K` **names both and edits neither**, and this is a deferral with a stated
reason rather than an omission: `P14-B`'s gate already found the clause's **substance**
met — confined to a directory the Inno Setup SHA-256 manifest hashes, never fetched at
runtime, both pinned by named tests — so no violation row is owed on the evidence
available, and only the wording question survives. The third option at the gate was to
settle it here with a `0017` amendment; it was not taken, and it costs nothing to take
later because the substance is already recorded.

## Decision 4 — an annotated `v3.0.0` tag, placed on the close commit, minted **local**, its push owed

Put at the gate as a real question, because the operator alone may resume pushes and the
branch stands **101 commits ahead**. Answered **stay local-only**.

- **Annotated**, not lightweight, matching the three existing tags. Message names this
  record and the block, written **BOM-free**.
- **Placed on the commit `close-block.ps1` has ticked and committed.** `0106` decision 5's
  LOCAL-ONLY analysis carries over unchanged: that path makes **one** commit, so the tag
  points at a tree reading `done` and breaks no push rule, because there is no push. Both
  of `0079` decision 4's requirements are satisfiable at once.
- **NOT pushed.** `0095` returned the repository to local-only on 2026-08-24 — the account
  is out of Actions minutes, refilled only by the billing cycle — and `GITHUB_PAUSED.md`
  reserves resuming to the operator. `0079` decision 4's push clause is **suspended for the
  duration of `0095`, not superseded**, exactly as `0106` decision 4 put it.
- **If the `Mode: LOCAL-ONLY` marker is gone at execution time**, the operator resumed
  pushes between authoring and execution. That re-opens `0106` decision 5's PUSH-mode
  branch, where **placement wins and immediacy yields**. **Halt and re-put it**; do not
  push on your own reading.
- **This is the third un-pushed release tag**, and `scripts/local-backup.ps1` matters more
  than usual — a local-only tag is one disk failure from gone. The standing obligation
  restates it and carries `0106` decision 5's do-not-re-point warning verbatim.

## Decision 5 — a Phase 14R heading and **one** row; three findings are named and left unowned

Q1's answer was *cut now **and** own the fix*. `P14-K` is the board's last active row, so a
finding left unowned here has no future owner — the `P4-C2` situation, and the reason that
block absorbed two candidates by record.

**One row.** `0119` decision 1's qualified-path defect becomes **`P14R-A`** under a new
**Phase 14R** heading, in the shape of Phases 0R, 2R, 4R, 7R and 8R — *the findings Phase N
measured*. It does **not** go under a 4.0.0 heading: `0081` reserves each release's
contents to its own gate record, and a version cut does not open one. `dep:P14-K`, so it
becomes available the moment the cut closes.

**The row does not decide the fix, and says so.** `0119` decision 1 leaves a genuine fork —
teach `models_for_claims` to build a model wide enough for a qualified path, or constrain
the formalizer to the POU its property will be checked against — and that fork takes
`P14R-A`'s own gate.

**Three findings are named as still unowned and given no row**, because the gate authorised
one and not four:

1. **`0119` decision 3's provider diagnostic** — `AnthropicCliProvider.complete` discards
   stdout on a non-zero exit, so a failure reports itself as *no stderr*. Needs
   `backend/app/llm/**`.
2. **`0116` decisions 3, 6 and 7.** Decision 7 — the loop's absent cancellation point — is
   **worse** after `P14-J`: `0115` decision 1's window is `7200 + 4NT` seconds once a
   property is posed, and the prover-on repair runs are the longest uninterruptible
   stretches this product has had.
3. **`DEF-60`**, open and unowned, and the one that can bite `P14-K` itself.

Adding rows the gate did not authorise is scope creep in the direction that looks
responsible, which is the hardest kind to refuse.

## Decision 6 — the sweep's danger is history, not the contract, and three directories are forbidden

At `P13-M` the sweep target was `1.0.0` and the risk was that the frozen contract is
written in that string. **This time the risk is different and larger.** Measured at this
gate: **47** occurrences of `2.0.0` sit under `backend/` and `contracts/` across 19 files,
and only **two** are declarations — `backend/app/__init__.py:3` and
`backend/pyproject.toml:7`. The other **forty-five, across 17 files**, are the product's own
prose about what the 2.0.0 release *did*: *"exactly what it returned at 2.0.0"*, *"byte for
byte 2.0.0's"*, *"the 2.0.0 report, from the 3.0.0 code path"*. Every one stays true
forever.

A sweep that touched them would rewrite the product's account of its own history, and
**nothing in preflight would notice** — the tests would still pass, because the sentences
are comments and docstrings. So `backend/app/`, `backend/tests/` and `contracts/` are
**forbidden directories** in the brief, and the two real declarations are reached by
targeted line edits named in the `write_set` instead. `backend/tests/graph/test_incremental.py:216`
carries `_StubParser(version="2.0.0")` — `0079` decision 1's trap, now wearing this
release's predecessor — and is protected twice over.

The document sweep is correspondingly small and enumerated: **seven files, 35
occurrences**, of which the ROADMAP's roadmap-table row, release-era sentences and
2.0.0-was-cut paragraph are **history and stay**. `installer/build_deployment_package.py`'s
`--installer-ref v1.0.0` examples were found by `P13-M`'s sweep and deliberately left; they
are deliberately left again, and the evidence says so — **a sweep that silently skips a hit
is indistinguishable from one that missed it.**

## Decision 7 — two citation errors are corrected here rather than propagated

- **`BLUEPRINT_V2_5.md:129` is the wrong line.** The polling-ceiling clause `P14-I`
  falsified is at **`:130`**; `:129` is the Streaming bullet, untouched by anything Phase 14
  did. `0115` decision 2 cites `:129` three times and the `PROGRESS.md` `P14-K` row repeats
  it. Neither is edited — `0115` is frozen and the row's clause is history — but the brief
  carries the correction as a fact with its own command, and **editing `:129` is a named
  halt condition**. An off-by-one citation is exactly how a still-true clause gets corrupted
  on the authority of a record.
- **`P9-A`'s blueprint edit was incomplete** (decision 3). Recorded here because nothing
  else records it, and because the failure mode — a summary sentence left contradicting the
  table it summarises — is invisible to every gate this repository has.

## Decision 8 — one row, one brief, `attended`, Opus 5, solo

No new row beyond decision 5's. The brief is `docs/plans/v2/P14-K.md`, `autonomy: attended`,
`model: opus-5`, 14 facts and 11 exit criteria, `lane: L4`.

**Every fact was re-derived and every rederive command was run and read against its claim
before this record was committed** — `precheck.py` reports 14 OK / 0 DRIFT. Two hand-typed
numbers were caught that way and corrected: the `backend/app/` occurrence count (24 → **26**)
and the defect-register no-Status count, which was inherited from `P13-M` rather than
measured and is now derived by the fact's own command (**8**). `validate` never runs a
rederive, so a working-but-wrong one passes it silently; reading output against claim is
the only thing that catches it.

## Consequences

- **3.0.0 ships with a measured regression in its headline feature, declared on the face of
  its changelog.** That is the outcome `0081` decision 5 made permissible before the number
  existed, and the honesty is the point rather than a consolation.
- **The blueprint stops contradicting itself in §17**, for the first time since
  2026-08-20.
- **The board does not end at `P14-K`.** Phase 14R opens with one row, so the qualified-path
  defect has an owner before anyone opens 4.0.0.
- **`API_VERSION` has now not moved across two release boundaries**, each time on a
  re-derived measurement rather than an inherited one.
- **A third release tag will exist only on this machine.** The push obligation is now three
  deep and discharges in one command whenever the operator resumes.

## Standing obligations this record opens or leaves standing

1. **The `v3.0.0` tag's push is owed**, joining `v2.0.0`'s. One command discharges both:
   `git push origin main --follow-tags`, operator-only.
2. **`dist/AutomationAI-v1.0-deployment/` is now stale from two cuts**, and `git status`
   can never say so. `0110` decision 4's bullet is restated with the second cut named.
3. **The `566`/`96` installed-file counts are still 1.0.0's**, now two releases behind.
   Labelled, never re-asserted, and no number is invented.
4. **`0110` decision 3's corpus sweep is still standing.** `P14-K` adds no rendering rule,
   so it neither owes nor discharges it.
5. **`0119` decision 3, `0116` decisions 3, 6 and 7, and `DEF-60` remain unowned** —
   decision 5's list, carried forward verbatim so the next reader does not have to
   reconstruct it.

## Not decided here

- **How `0119` decision 1's defect is fixed.** `P14R-A`'s gate decides between widening the
  model and narrowing the formalizer. This record only gives it a row.
- **Whether `V1-DESCOPE-09`'s wording and §17.4's register are amended.** Reserved to
  `0017` by §17.4's own rule (decision 3).
- **When pushes resume.** Operator-only under `0095`; no block may resume them, and this is
  the block most tempted to.
- **Whether an installer is ever published.** `P5-B` is `cut` and `0056` governs; minting a
  tag is not publication, at 1.0.0, 2.0.0 or 3.0.0.
