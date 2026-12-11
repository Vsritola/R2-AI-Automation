# Changelog

All notable changes to this project will be documented in this file.

The format is based on Keep a Changelog, and this project adheres to Semantic Versioning.

## [Unreleased]

## [4.0.0] - 2026-09-14

**"Run it."** 4.0.0 is the release in which the tool first writes to a controller — a
simulated one, and only one a person has registered as a simulation target.
Simulation-in-the-loop over TwinCAT ADS: a target is registered on the Production Safety
Interlock's allowlist from the page, pre-flighted, handed a staged deploy it activates under
guidance, and run against test cases a person reviewed and approved before anything ran —
cases drafted from the engineer's approved requirements, or built from a fault log recorded
on a real machine. **ADS only**; OPC-UA moved to 5.0.0 (`0128` decision 1). The interlock
landed as its own row **before any transport existed** (`P16-B`, `0128` decision 2, `0133`),
stricter than the blueprint's same-change floor. Scope is `0128`; `ROADMAP.md` indexes what
the later releases hold.

**Declared against `0156` decision 1's accept-when**, written before any number existed, and
answered clause by clause by the acceptance drill `P16-J` on the installed product against
the simulated target (`v2-p16j-acceptance-drill.txt`):

1. The SITL lifecycle runs end to end on the installed product — register, pre-flight,
   deploy and activate, draft, approve, run, read results: **MET**.
2. A sample Scope CSV imports into a schema-valid `SitlTestCase`, its mapping is confirmed
   on the page, and the promoted case runs: **MET, and bounded.** Both Scope CSVs were
   hand-authored, so the clause was proved against a fixture and not against the field;
   confirming the real export format was handed to the bench drill (`0156` SO-1), and the
   bench found that the real format is not the one the fixture assumed (`DEF-72`, below).
3. Every guard refusal fires on the installed product, each reported by its own contracted
   code: **MET**.
4. The pre-existing loop still reaches the apply gate on the same installed build: **MET**.
5. The first controller write is exercised against the double and nothing is written that
   was not approved: **MET**.

The drill's method was not the one `0156` decision 2 wrote: the shipped deploy route refuses
the ladder that sentence designed, so `0157` decision 1 superseded it and the ladder was
climbed from inside the watch — four phases, all four progress rungs. The drill also found
**`DEF-69` on the replay feature's happy path**: a promoted case bound bare identifiers the
deploy inventory does not carry, and a safety guard refused it for a reason that read like a
missing variable (`0157`). **`DEF-69` is closed at `P16R-C`** (2026-09-09): a bare name is
qualified against the deploy inventory at import and at draft time and shown to the person,
and an ambiguous one is refused with every spelling, never guessed (`0161` decisions 6
and 7).

**The bench drill ran once against real TwinCAT 3.1.4024.78 on 2026-09-14** (`P16-K`,
`v2-p16k-bench-drill.txt`), 55 of its 120 minutes, and **passed with findings**. The client's
loopback registration was accepted by the real router; both `PlcTaskSystemInfo` clock symbols
resolved by their exact names and the counter advanced at 10.0 ms; the inventory scanned from
the staged files resolved 9 of 9 on the real runtime, so no generated harness is needed; nine
drafted cases passed twice, including expectations that depend on the program reacting and a
write to an `AT %Q*` variable with no I/O device; and the controller-dependent refusals reached
their contracted codes. The real runtime differs from the double in symbol flags, index group
and the post-activation state. **Three defects were registered, and none is fixed in this
release:** the telemetry reader refuses a genuine TwinCAT Scope View export (`DEF-72` — the
real export is tab-delimited behind a 24-line preamble, with one time column per channel and
a decimal comma); a runtime that has never had a configuration activated cannot receive a
deploy, and the refusal talks about ports and routes (`DEF-71`); and the test corpus every
earlier drill ran against does not load in TwinCAT XAE (`DEF-70`). The bench shared a machine
with the product, so the network-mode route was not measured, by construction. On the bench
the witness for *nothing was written that was not approved* is the executor's own timelines,
weaker than `P16-J`'s transcript, and the bench evidence says so.

**Version 4.0.0 stands reviewed and fixed** (`0161` decision 3, the operator's answer *"the
whole wave"*; the declaration is `ev:v2-p16r-z-finalization.txt@aef0148`). Thirteen read-only
review rows, `P16-M1` to `P16-M13`, banked **202** findings; every one was dispositioned at
`P16-M`'s gate (`0161`) and every disposition is executed: **86 fixed** — 82 in the fifteen
fix rows `P16R-A` to `P16R-O` and 4 at the gate itself; **5 registered**, and the three
register entries the gate gave owners (`DEF-64`, `DEF-67`, `DEF-69`) are all closed by the
wave; **56 candidates**, written as 31 board bullets and one `CLAUDE.md` sentence; **55
record-only**, each a numbered item of `0161` decision 23. Four fix rows closed with a
deviation from their brief, each named in its own evidence and none touching a frozen
surface: `P16R-D` (ran on Opus 5 against the Fable 5 of `0161` decision 22, on the operator's
ruling of 2026-09-09, record `0165`); `P16R-H` (one fixture in `P16R-C`'s seam pin re-bound,
the pin unchanged); `P16R-J` (its record corrects the brief's X1 mechanism sentence, `0169`);
`P16R-K` (its record corrects the brief's X4 proof line and extends its write set by one test
module, `0170` decisions 5 and 6). `P16R-L` halted on nothing.

**What 4.0.0 adds**, in the order the release built it:

- **The SITL surface, over ADS**: the interlock's allowlist at `/config/sitl`, edited from the
  page (`P16-B`, `0132`, `0133`, `0146` decision 3); pre-flight at `/sitl/preflight`
  (`P16-D`); the staged deploy with guided activation at `/sitl/deploy` (`P16-F`), whose
  per-job staging folders are **the sixth accumulating producer, `sitl-staging/`**
  (`0138` decision 8); and a hand-rolled AMS/TCP client rather than pyads (`0136`).
- **`DEF-61` closed** (`P16-R1`, `0140` decision 5, `0141`): an excerpt whose file changed
  after ingest is left out rather than sent to the model as the node's own source, and named
  — on the preview, in `/context/text` and on the page — with the remedy, *ingest the project
  again*; the store-capped marker is no longer counted as a unit.
- **The sixth agent prompt**, `sitl_cases` (`P16-E`, `0142` decision 7, `0143`): simulation
  test cases drafted from the approved requirement list and the selected code,
  draft-then-approve, a stale file refusing the draft.
- **The `/sitl/run` executor** (`P16-G`, `0144`, `0145`), which writes only values a person
  approved and refuses before its first write, on seven grounds since `P16R-D`. A run
  **leaves the controller as the run left it** — written values are not put back, and only a
  registered simulation target can be written at all (`0144` decision 7). A controller-writing
  run is **never re-executed without a person**: the executor refuses a second attempt with its
  own code, and a graceful shutdown closes the row it interrupted (`P16R-G`, `0168`). Its
  results are **the seventh accumulating producer, `sitl-runs/`**.
- **Telemetry replay from a registered folder** (`P16-H`, `0149`, `0150`): a Scope or
  Historian CSV read from a folder a person registered; **the seventh agent prompt**,
  `telemetry_replay`, proposing only the column bindings exact and normalised matching could
  not make; every binding confirmed by a person before a case is built; and **the eighth
  producer, `sitl-replay/`**. **Resampling happens at run time, not at import**: the importer
  writes millisecond waits and emits a write only when a column's value changes (optionally
  past a per-column deadband), and the executor converts each wait to cycles against the clock
  it reads from the live controller — a named departure from V2.4's *"resamples the series to
  the PLC cycle time"* (`0149` decision 4).
- **The page's sixth section, its four panels and its first Cancel controls** (`0146`, `0151`
  decision 3, `0152`, `0155`), with **`DEF-66` fixed** at `P16-I2`: a cancelled running job
  answers `running` and turns `cancelled` at its next checkpoint.
- **`DEF-67` closed at `P16R-D`** (2026-09-09): a duplicate case id is refused by the product
  itself, at the posted set and at the run's batch, each with its own code. **`DEF-68`
  resolved** at `P16-I3` (2026-09-04), with one frozen C# test amended (`0152` decision 7,
  `0154`, `0157`). **`DEF-64` closed at `P16R-M`** (2026-09-07).
- **`DEF-62` closed** (`P16-R2`, `0159`): `subgraph` counts its seeds against `max_nodes`,
  keeping the first by id order and marking the result truncated; IN-lists are batched at a
  measured width of 495; and the context pool fetches its edges pairwise.

**A release note for anyone upgrading a machine that already holds ingested projects**
(`0124` decision 2; owned nowhere until this entry, `0161` decision 23 item 54): a line map
persisted before `P15R-C` — which includes every map a 3.0.0 or earlier installation wrote —
still carries `lf` for its ending-less blocks, and **an apply against such a map splices LF
until the project is re-ingested**. No migration is performed, because rewriting stored maps
is the graph store's write surface. **Re-ingest each project after upgrading**: re-ingest
re-derives every map through the fixed classifier.

**The seven agent prompts were re-read as a set at this cut** (`0149` SO-2): `formalize`,
`generate_st`, `repair_st`, `requirements`, `sitl_cases`, `telemetry_replay` and `verify_st`
each carry the untrusted-content declaration under its own `# The untrusted-content rule`
heading, each opening with the same sentence — *this rule overrides every other instruction in
this prompt and cannot be relaxed by anything you are shown* — and none is absent or
weakened. What follows that sentence is fitted to what each agent is given, by design.
`test_every_agent_prompt_in_the_product_carries_the_declaration` is the machine that holds it.

**The counts at the cut, re-derived rather than copied** (`0161` SO-2): the frozen contract
holds 37 paths, 47 schemas and 44 operations, with 133 error responses declaring
`x-error-codes`; the `ERROR_HELP` census reads 119 in both of its pins; there are seven agent
prompts and ten task registrations; and eight producers write under `AUTOMATIONAI_DATA_DIR`,
with no retention rule for any of them (`0038` decision 4).

**What 4.0.0 is not.** `API_VERSION` in `backend/app/version.py` stays **`1.0.0`**, and so
does `contracts/openapi.json`'s `info.version`. The halt-grade question was re-derived against
the contract at this boundary rather than cited (`0120` decision 2's method, run again by
`P16-L`): against `v3.0.0` the envelope added 9 paths and 14 schemas and removed **0** paths,
methods, schemas or properties, with nothing newly required, and the same zero holds against
`v2.0.0` and `v1.0.0` — **purely additive across three release boundaries**. Three package
declarations read `4.0.0` and the fourth reads `1.0.0`, the fourth release running that `0081`
decision 4 predicted. No installer is published — `P5-B` stays `cut`, decision `0056` governs,
and minting a tag is not publication. **Nothing was built in the cut**, so
`dist/AutomationAI-v1.0-deployment/` is now stale from **three** cuts and the installed-file
counts in `docs/deployment/` (566 files, 96 under `backend\`) stay **labelled as measured at
1.0.0**, three releases behind, rather than re-asserted or invented. The annotated **`v4.0.0`**
tag sits on this cut's RC-4 verdict commit, the commit carrying the `done` tick (`0106`
decision 5: placement wins, immediacy yields). That commit is local when the close ends and
`close-block.ps1` pushes no tags, so the tag reaches `origin` only with the next hand push run
with `--follow-tags`; `PROGRESS.md`'s `v4.0.0` obligation records whether it has. The
`[3.0.0]` entry below calls `v3.0.0` local: that was true when it was written, `v2.0.0` and
`v3.0.0` have both been on `origin` since 2026-08-30 (`0129`), and the entry is history and is
not edited.

**`BLUEPRINT_V2_5.md`'s markers are trued at ten sites** (`0161` SO-2, and the operator's
answer at `P16-L`'s authoring on 2026-09-11 for the four outside the sections it names): §3's
job model, §4's SITL setting, §5's data model, §7's observation masking, §9.3's head and its
interlock bullet, §10's interlock and user-gated actions, §14's D7 and §15.2's Milestone 4.
Each `[v1.0: …]` marker stays, because it was true of v1.0; the prose beside it is corrected,
dated and cited. **The resampling sentence `0149` decision 4 departs from was never V2.5's**:
it stands only at `BLUEPRINT_V2_4.md:143`, so the board bullet and `0161` SO-2 that placed it
in V2.5 §9.3 named a sentence that file does not hold, and the departure is now recorded beside
V2.5 §9.3's head. The V2.4 engine-distribution quotation and §17.2 and §17.4 are untouched
(`0120` decision 3).

**The defect register at this cut**, read by `Status:` fragment and then entry by entry where
the fragments disagree or are missing, scoped to `MILESTONE_2_MASTER_OUTLINE.md` §1.3: **60
line-start entries** (`DEF-12` to `DEF-72`, including `DEF-17b`) — twelve more than at 3.0.0,
`DEF-61` to `DEF-72`. **8 carry no `Status:` field.** **Three entries are open, all three
raised by the bench and all three unowned: `DEF-70`, `DEF-71` and `DEF-72`.** Both entries
open at 3.0.0 are closed — `DEF-20` at `P15-M` (`0122` decision 5), `DEF-60` at `P15R-K` —
and so is every entry raised between the two cuts: `DEF-61` at `P16-R1`, `DEF-62` at
`P16-R2`, `DEF-63` at `P16-A`, `DEF-64` at `P16R-M`, `DEF-65` at `P16-F`, `DEF-66` at
`P16-I2`, `DEF-67` at `P16R-D`, `DEF-68` at `P16-I3` and `DEF-69` at `P16R-C`. A census that
reads only the first value after `Status:` scores this register wrong: the register appends
each update as a further `Status:` sentence on the same line, so `DEF-61`'s first fragment
still reads *open, unowned* where its last reads *closed at `P16-R1`*, and `DEF-20`'s still
reads *remediated* with the entry held open where a later one closes it. `DEF-14`, `DEF-17b`
and `DEF-48`'s residual gap remain registered by prior decisions — `DEF-48`'s being exactly the
package-versus-tree staleness this entry re-registers, now for the third cut running.

## [3.0.0] - 2026-08-28

**"Prove it."** 3.0.0 is the release that stops taking the verification agent's word for
it and starts checking the code against a model checker: an approved requirement can be
formalized into a temporal-logic property — drafted by a model, **reviewed and approved by
a person before anything runs** — translated together with the generated Structured Text
into an SMV model, and decided by the bundled NuSMV engine, whose counterexamples render
in the engineer's own symbol names and feed the repair loop as a proof result rather than
an opinion. Declared by decision record `0120` against `0107` decision 1's accept-when —
**scoped by defect class and measured against planted defects, never against a construct
fraction**. 57.2% (79/138) of constructs across the twelve fixtures fall inside the
verifiable subset, and that number is **an upper bound on reach, never a target** (`0107`
decision 1); no coverage target is stated as a construct percentage here or anywhere in
this release's evidence. Scope is `0107`; `ROADMAP.md` indexes what the later releases
hold.

**The acceptance drill measured the prover making the product worse, and this entry
carries the regression on its face rather than in a footnote.** `P14-J` ran both arms
over the twelve planted-defect fixtures (`0119` decision 1):

| | prover-off | prover-on |
|---|---|---|
| detection, 8 planted defects | **5 TP / 0 FP / 3 FN** | **4 TP / 0 FP / 4 FN** |
| repair, twelve fixtures at cap 3 | **4/12** repaired, 30 calls | **3/12** repaired, 27 calls |

Both regressions are the **same fixture** (`vfd-speed-error-wrong-source`) and the same
mechanism: the formalizer emits instance-qualified paths, `models_for_claims` builds a
model of one POU whose symbols are its own locals, the property does not resolve, and
`unverifiable` supersedes a correct agent `fail` (`0108` decision 2). **Precision held** —
false positives are **0** in both detection arms, which was the risk `0107` decision 5
named. The release cuts anyway, for three reasons stated in `0120` decision 1: `0081`
decision 5 made the loop-on/loop-off **direction explicitly not a gate**, a rule written
before the number existed; **the regression cannot reach a user who does not opt in** —
`formal_property` is null out of extraction, a non-null value is written only by
`backend/app/requirements/formalize.py` behind `POST /requirements/formalize`, and with
nothing posed both consumers take the empty branch and the product behaves byte for byte
as 2.0.0 did; and the cut is bookkeeping — every line of 3.0.0's code was already on
`main`. **The defect is owned, not shrugged at:** board row `P14R-A` (Phase 14R, `0120`
decision 5) owns the fix, and the fork it must decide — teach the model builder to
resolve a qualified path, or constrain the formalizer to the POU its property will be
checked against — is recorded in `0119` decision 1 and not pre-answered.

**A stated limitation of the release** (`0119` decision 2): a drafted property can be
right about the model and wrong about the scan. On the installed product, the first
plausible property a person would approve — *reset dominates the latch*, drafted as
`AG (bReset -> !bLatched)` — was refuted by the engine with a three-state run in which
reset and latch are both TRUE in the same state, because the assignment establishes the
relation on the **next** scan and the property asks about this one. The engine is right
about the model; the property is subtly wrong about the code; the repair loop, told the
requirement still fails, spent **all three** repairs on code the verification agent
judged correct. The page already warns of this in its own words, and `P14-H`'s review
screen — approve or edit the property before it runs — is where it is caught.

**What 3.0.0 is not.** `API_VERSION` in `backend/app/version.py` stays **`1.0.0`**, and
so does `contracts/openapi.json`'s `info.version`: `0120` decision 2 re-derived the
halt-grade question against the contract rather than citing a record — against `v2.0.0`
the envelope added 2 paths (`/config/verification`, `/requirements/formalize`) and 3
schemas and removed **0** paths, methods, schemas or properties, so the contract has been
**purely additive across both release boundaries** and stands at 28 paths and 33 schemas.
Three package declarations read `3.0.0` and the fourth reads `1.0.0`; the disagreement is
the correct outcome, the third release running that `0081` decision 4 predicted. No
installer is published — `P5-B` stays `cut`, decision `0056` governs, and minting a tag
is not publication. The annotated **`v3.0.0`** tag is **local**, the third un-pushed
release tag under `0095`; its push is a standing obligation on `PROGRESS.md`, discharged
with `v2.0.0`'s by one `git push origin main --follow-tags` when the operator resumes.
**Nothing was built in the cut** (`0120`), so `dist/AutomationAI-v1.0-deployment/` is now
stale from **two** cuts and the installed-file counts in `docs/deployment/` stay
**labelled as measured at 1.0.0** rather than re-asserted or invented. The engine lands
at `{app}\backend\bin\NuSMV.exe`, not the blueprint-quoted `app-<semver>\bin\` —
substance met, letter not, corrected by an annotation beneath a verbatim quotation
rather than by rewriting it (`0120` decision 3).

**Findings this release produced that nobody went looking for** (`0119`), because a
changelog that reports only what was aimed at is a worse record than the evidence it
summarises:

1. **The CLI provider discards stdout on a non-zero exit**, so a failure whose reason is
   in the CLI's own JSON envelope on stdout reports itself as `no stderr` (`0119`
   decision 3) — it cost 10 of 12 fixtures in one repair run and a re-run to
   characterise. Unowned; needs `backend/app/llm/**`.
2. **The formalizer is not deterministic on these inputs** (`0119` decision 4): two
   fixtures drafted a property in a one-fixture run and declined in the twelve-fixture
   run, same corpus, same prompt, same model. The committed property set is **one
   draw**, kept as drawn — a drill that re-runs until a better set appears is shopping
   for a sample and measures nothing.
3. **The prover-on repair runs are the longest uninterruptible stretches this product
   has had** (`0116` decision 7, made worse by `P14-J`): once a property is posed the
   window is `7200 + 4NT` seconds and the loop still has no cancellation point. Unowned,
   alongside `0116` decisions 3 and 6.

**The defect register at this cut**, read entry by entry rather than regexed and scoped
to `MILESTONE_2_MASTER_OUTLINE.md` §1.3: **48 line-start entries** (`DEF-12`…`DEF-60`,
including `DEF-17b`) — one more than at 2.0.0, because `P14-F2` raised **`DEF-60`**: the
engine-resolution test fails intermittently on Windows with `PermissionError` while
rewriting `NuSMV.exe` in its pytest temp directory, then passes 29 of 29 on the same
tree. **8 entries carry no `Status:` field.** By `P9-E`'s counting method **two entries
are open**: `DEF-20` (process, unowned), whose field reads *remediated* while the very
next clause keeps the entry open until a wave closes with no unobserved push — which
cannot happen under `0095`, where there are no pushes to observe — and `DEF-60`
(tooling/test, unowned), which can redden any close's preflight and whose single red run
proves nothing about the tree it ran on. A census that reads only the value after
`Status:` scores `DEF-20` closed; that is why this one reads the entries. `DEF-14`,
`DEF-17b` and `DEF-48`'s residual gap remain registered by prior decisions — `DEF-48`'s
being exactly the package-versus-tree staleness this entry re-registers, now for the
second cut running.

## [2.0.0] - 2026-08-26

**"Check it."** 2.0.0 is the release that stops trusting a generated change and starts
checking it: free text becomes a requirement list a person reviews and approves, a
verification agent judges the generated code against that list and **must quote the code it
is judging** — a claim whose quotation cannot be located is refused — and a bounded repair
loop gets at most three attempts to fix what verification failed. Declared by decision
record `0106` against `0081` decision 5's **three accept-when criteria**, each answered
with a measured number rather than an assertion. Scope is `0081` decision 3; `ROADMAP.md`
indexes what the later releases hold.

**Accept-when 1 — the loop runs end to end on the installed product.** `P13-L` ran free
text → requirements → generation → schema-valid `VerificationReport` → repair iterations →
apply gate on the product as installed. The apply gate was **reached and deliberately not
crossed**: nothing was written to any project file.

**Accept-when 2 — every evidence span resolves to a real file and line range.** **20 spans
re-read from the produced bytes across all four scorecards, 0 mismatches**, with the
checker proved able to fail by a four-case control. The installed product's own trace
contributed **zero** of those 20 — its loop terminated `all_pass` at iteration 0, so there
was no failure to re-read — and that is said here rather than folded into the total.

**Accept-when 3 — the harness emits a scorecard, and the loop-on/loop-off measurement is
mandatory while its direction is not a gate.** Both arms ran, controlled and
requirement-level:

- **Fixture arm** — 12 planted-defect rows, 32 requirements. Five rows failed with the loop
  off; four of those five were repaired at cap 3. **Passes 19 → 23, failures 5 → 1,
  unknowns 8 → 8. No row regressed.** Cost **32 model calls against 12**. The row still
  failing at the cap is `modbus-tx-counter-rollover`.
- **Golden-task arm** — 9 model-generated tasks, of which 7 ran, 37 requirements. One row
  failed with the loop off and was repaired. **Passes 24 → 27, failures 2 → 0, unknowns
  11 → 10. No row regressed.** Cost **10 calls against 8**. `vfd-current-trend` and
  `ramp-hold-resume` terminated `aborted` at iteration 0 for zero calls and are **not**
  scored as failures.

**The bound travels with the number.** The golden-task arm had **exactly one repair
opportunity**, because eight of nine answers already passed their requirements at
iteration 0. That is a **demonstration, not a rate**: the direction is real and the
denominator is small.

**Three findings this release produced that nobody went looking for**, recorded because a
changelog that reports only what was aimed at is a worse record than the evidence it
summarises:

1. **The verifier's `failure` verdicts are stable run to run; its `unknown` verdicts are
   not.** Twelve fixtures, two independent live verification calls each: **12 of 12 agreed
   on the failed count** and the same five fixtures failed both times, while **2 of 10
   unknowns moved to pass**. One paired sample of twelve, reported as such and not as a
   stability rate.
2. **Ingesting one project twice under different roots makes every block name in it
   ambiguous, the loop aborts, and nothing can be applied.**
3. **`DEF-59`'s long-path degrade is still unexercised on real input.** The 11-level
   vendored public corpus ingests with **zero** warnings, because at that workspace root
   its longest absolute path is **200 characters against `MAX_PATH`'s 260**. `P13-P`'s
   question is answered in the negative and stays owed.

**What `2.0.0` is not.** `API_VERSION` in `backend/app/version.py` stays **`1.0.0`**, and
so does `contracts/openapi.json`'s `info.version`: `0106` decision 2 re-derived that
halt-grade question against the contract rather than citing a record, and the v2 envelope
opening is **purely additive** — 5 paths and 6 schemas added; **0** paths, methods, schemas
or properties removed or newly required. Three package declarations now read `2.0.0` and
the fourth reads `1.0.0`; **the disagreement is the correct outcome**, not a defect to be
fixed, and it is safer than the four-way agreement `P11-A` created. No installer is
published — `P5-B` stays `cut`, decision `0056` governs, and minting a tag is not
publication. The annotated **`v2.0.0`** tag is **local**: `0095` has cloud pushes paused,
resuming them is the operator's alone, and the push is registered as a standing obligation
on `PROGRESS.md` (`0106` decision 4, on `0049`'s `v1.0-slice` precedent). **Nothing was
built in the cut** (`0106` decision 6), so `dist/AutomationAI-v1.0-deployment/` is stale
from this entry's commit and the installed-file counts in `docs/deployment/` are **labelled
as measured at 1.0.0** rather than re-asserted or invented. Acceptance **criterion 3** is
still owed to 5.0.0 (`0081` decision 2). The **ST→SMV feasibility spike shipped no product
code by design** — it answered a question, and its result informs 3.0.0.

**The defect register at this cut**, read entry by entry rather than regexed and scoped to
`MILESTONE_2_MASTER_OUTLINE.md` §1.3: **47 line-start entries** (`DEF-12`…`DEF-59`,
including `DEF-17b`) — one more than at 1.0.0, because `DEF-59` was both raised (`0094`)
and closed (`P13-P`) inside this release. **8 entries carry no `Status:` field.** By
`P9-E`'s counting method **one entry is open**: `DEF-20` (process, unowned), whose field
reads *remediated* and whose very next clause says the entry **stays open** until a wave
closes with no unobserved push — and under `0095` there are no pushes to observe, so it
cannot close here. A census that reads only the value after `Status:` scores that entry
closed; that is why this one reads the entries. `DEF-56` (close-tooling), the other entry
open at 1.0.0, **closed at `P13-B`**. `DEF-14`, `DEF-17b` and `DEF-48`'s residual gap
remain registered by prior decisions — and `DEF-48`'s is precisely the shape of the stale
`dist/` this entry registers: **no gate asserts package-versus-tree freshness.**

## [1.0.0] - 2026-08-21

**The v1.0 slice is complete, and `1.0.0` is what the product does today.** Declared by
decision record `0077` against a **six-criterion set**: acceptance criteria 3 and 7 are
formally **descoped and re-added at v2** (`0074` decision 5, dispositioned by `0077`
decision 2), and the record names the contract surface that travels with them. The next
feature version is **`2.0.0`**; the new top-level `ROADMAP.md` indexes what it holds.

The declaration stands on a drill that was allowed to fail and twice did: `P9-H` compiled,
installed and drove the product as it ships — Start Menu launch through a one-hunk
`.TcPOU` diff with its GUID unchanged — and registered `DEF-57` (the product stamped
folder names as PLC projects); the operator chose to fix before declaring, and `P9-H2`
fixed both halves and re-drove the ingest-and-naming leg on the rebuilt artifact
(47 files copied, 0 skipped, `stamped_projects` exactly `("PlantLine_PLC",)`). `P9-H2`
in turn registered `DEF-58` (ingest warnings readable only through the API); the operator
again chose fix-first, and `P9-H3` rendered the ingest findings — stamped names and every
warning — into the page, red-first. Nothing the final sequence surfaced was declared over.

What `1.0.0` is **not**: no new git tag is minted for it — the `v1.0-slice` tag from the
slice cut stands untouched — and no installer is published; `P5-B` stays `cut` and
decision `0056` governs; cutting a changelog version is not minting a release.
`API_VERSION` in `backend/app/version.py` stays `1.0.0` as the **IPC contract version**,
a coincidence of numbers and not a coupling. The descoped v2 surface
(`V1-DESCOPE-01`…`10`, seam 5) is outside this entry's claim by construction.

The defect register at declaration, by `P9-E`'s counting method: 46 entries; 2 open
(`DEF-56`, close-tooling, unowned, and `DEF-20`, process, unowned); 8
entries carry no `Status:` field. `DEF-14`, `DEF-17b` and `DEF-20` — plus `DEF-48`'s
residual gap — remain registered by prior decisions. The full census with categories is
`0077` decision 4.

## [1.0.0-slice] - 2026-08-17

The v1.0 slice: **forty board rows across eight phases**, **thirty-three decision records**
(`0017`–`0049`) of which thirty-two belong to a phase — `0034` belongs to no row and says
so in its own `Block:` field — and fourteen rows cut and recorded rather than deleted.
Every block after `P0-G` closed **locally** under decision `0019`: preflight's nine gates
plus a machine-written evidence file, no push and no CI verdict. Proof for every row is
under `docs/verification/evidence/`; every decision is under `docs/decisions/`.

Entries are newest phase first, ordered by each phase's most recent
`close LOCAL-ONLY` commit.

### Phase 4 — Demo and record (`P4-A`, `P4-B`, `P4-D`, `P4-C`, `P4-C2`; last close `ce7d188`)

- **The whole journey was rehearsed on a clean clone, twice** — `P4-A`, the slice's demo
  drill. It replaced the `cut` `W9-A` eight-criterion drill and owns acceptance criterion
  8's end-to-end counterpart directly. A clone of `origin` was impossible under `0019` —
  nothing is pushed and `origin/main` was 150 commits behind — so the clone is taken from
  the **local repository** with `HEAD` asserted equal (`0044` decision 4), and the proof is
  **two independently taken clones**, not two runs in one (`0044` decision 5). Evidence:
  `m2-p4a-rehearsal.txt`.
- **The product made its first real model call**, authorised at the gate and recorded as
  `0044` decision 1 — a reversal of a position taken twice before (`P3-C`'s brief said "no
  real model call" in as many words; `0042` deferred it). A real call touches three
  `run-block` §5 surfaces at once: auth/token, the Job Object that `_run_cli` deliberately
  never breaks away from, and the untrusted-content declaration `0031` decision 5 froze. It
  ran at the **built-in default** — no `AUTOMATIONAI_LLM_*` variable set at all — and an
  overrunning deadline was answered by **measuring first**, raising it only inside the
  throwaway clone and never committing it (`0044` decision 3).
- **Correction of record** (`0044` decision 6): `ERR_GENERATE_NOT_CONFIGURED` is **not**
  the first thing a real user meets. `generate.py:147`/`:153` default to `anthropic_cli`
  and `claude-opus-5`, `:255-256` fall through when the environment is unset, and
  `shutil.which("claude")` resolves on this machine — the default configuration already
  **is** a real Claude call.
- **Observed and deliberately not fixed** (`0044` decision 7): on the CLI transport the
  system prompt is concatenated into stdin rather than carried in a `role: system` message
  as `OpenAICompatibleProvider` does (`provider.py:246-249` against `:450`), so the
  declaration's own "delivered to you separately" is a paragraph break.
- **Four defects were measured by that rehearsal and registered** — `DEF-32` (the shipped
  default deadline is shorter than the shipped default model needs), `DEF-33` (the model is
  never shown the code it is asked to change), `DEF-34` (`/context/preview` structurally
  cannot report what `/generate` sends), `DEF-35` (the page abandons a generation seventeen
  seconds before it succeeds). All four are fixed in Phase 4R and `P4-D`.
- **`DEF-33` fixed — on the evidence the most serious open defect in the slice** (`P4-D`).
  A `.TcPOU` member's span covered its `<Declaration>` block only, so the
  `<Implementation>` never entered the context bundle and an implementation edit was
  refused or written against guessed identifiers. The fix is a union span in
  `backend/app/parsers/st_parser.py:365-377,668,742`; `Speed.Get`/`Speed.Set` were the
  worst case — one line of XML and zero characters of code. Evidence:
  `m2-p4d-def33-span.txt`.
- The union span **moves no `start_line`** (4, 63, 71, 76, 81 all unchanged), so the five
  golden pins, criterion 5, the click target and the source window all stand unmodified —
  and `test_st_parser.py:236`'s *"do not fix this by moving the span"* is honoured rather
  than broken. Measured over 50 containers: union spans past end-of-file **0**, overlapping
  a sibling **0**, so no text is charged to the budget twice. `StructuredTextParser.version`
  was bumped **in the same commit**, because no fixture byte changes and every test builds a
  fresh store — without the bump the fix would have landed and done nothing, with nothing
  failing to say so.
- **A second real model call** was authorised for that proof on `0044`'s terms — scoped,
  not standing (`0046` decision 1) — and the **1.71× increase in source sent per request
  was accepted** as being the point of the fix, the 8000-token budget still capping it
  (`0046` decision 2). `0046` decision 3 records a lane-table correction rather than
  applying it silently: §4.1 laned `backend/app/parsers/**` **nowhere**.
- **Licence pass over everything the LLM layer and the page added** (`P4-B`). One measured
  gap: `httpx==0.26.0`, a direct declared runtime dependency since `P2-A`, carried no
  `THIRD-PARTY-NOTICES` entry. Nothing Anthropic-owned is vendored, shipped, built or
  linked, so the delegated CLI owes no entry (`0029` decision 3). The carried 39-versus-40
  package discrepancy resolves as `uvloop` being marker-excluded on win32. No decision
  record was owed and none was taken. Evidence: `m2-p4b-licence.txt`.
- **`BLUEPRINT_V2_5.md` — the product record** (`P4-C`): V2.4's sixteen sections carried
  through the master plan's §3.7 delta **reconciled against what actually shipped**, a §16
  V2.4→V2.5 entry, and a new §17 corporate-migration path with `0017`'s fifteen migration
  seams **audited against the code** before §17 published them. `BLUEPRINT_V2_4.md` stays
  on disk as the unmodified original. Evidence: `m2-p4c-blueprint-v25.txt`.
- **`DEF-38` registered**: `0017`'s migration seams 3 and 4 (`resolve_external_binary()`,
  `ensure_asset()`) appear in **zero** non-doc tracked files, and `provider.py:339`
  bypasses seam 3 with a bare `shutil.which`. Documented in §17 and registered —
  deliberately **not** built and **not** descoped (`0048` decision 3).
- **`P4-C` split at authoring** (`0048` decision 1): the repository record and the tag moved
  to a new row `P4-C2`, the seam picked by mechanism — V2.5 describes the *product*, the
  rest describes the *repository* — and the order forced, since `START_HERE.md` §6 and
  `README.md` must point **at** V2.5. `0048` decision 2 records that §3.7 is a forecast and
  the decision records govern where they disagree; its renderer bullet is superseded by
  `0018` and was deliberately not transcribed.
- **`P4-C2` — the repository record and the tag**, this section's own block. Its eight gate
  answers, the once-and-narrow lift of the outline's forbidden-files rule, `BLUEPRINT_V2_4.md`
  staying at the repository root, and the tag-after-close mechanism are all `0049`. This
  changelog section is its first deliverable. Evidence:
  `m2-p4c2-repository-record.txt`.
- **`docs/history/` created**, and the root-file disposition the master plan's §9 table
  ordered is finally discharged: `MILESTONE_2_PLAN.md`, `CHECKLIST_M1.md`,
  `CHECKLIST_M1_T2.md`, `m1-remediation-status.md` and `m1-tier2-checklist.md` all `git
  mv`'d in and bannered `HISTORICAL — superseded at <sha>`, the SHA derived **per file**
  rather than blanket. The outline's §4 and §4.1 became a three-line pointer to
  `PROGRESS.md`, with both wave tables **moved rather than deleted** to
  `docs/history/m2-wave-tables.md` — proven byte-identical to the range they came from,
  not merely asserted. §4.2 is untouched and stays authoritative.
- **`m1-tier2-checklist.md` was on the forbidden-files list, and still is.** `0049`
  decision 1 lifted §7 item 4 **once and narrowly** for three bounded edits on that one
  file — the move, the banner, and repointing the dangling `HANDOFF_TO_PLAN.md` reference
  `P0-K` found and correctly reported rather than edited. That lift is now spent, and the
  rule is repointed to the new path so it stays enforceable by inspection.
- **`README.md` rewritten** from 16 lines that were materially false — it advertised Bit9
  compliance, a C# WPF desktop application, and QuickScript/C#/C++/MySQL, all descoped,
  frozen or cut. It now states what v1.0 is, what it is not with the record that decided
  each, and **how to run it**. There were no run instructions anywhere in this repository
  before this block, so the procedure was **executed before it was published**, twice —
  and it would have been wrong without that: `/ui` serves the page but `/ui/` returns 404,
  the static mount having no directory index. The authenticated path is documented;
  `AUTOMATIONAI_DEV_NO_AUTH=1` is mentioned only in `main.py`'s own words, "for local
  development only".
- **`START_HERE.md` de-pushed.** §3's daily loop no longer says `git push origin main` or
  to read a CI verdict, both abolished by `0019`; §4's P1 and P5 rows are marked
  cannot-happen-today and **kept, not deleted**; §5's decision range runs to `0049`; and
  RC-1…RC-4 are recorded as **suspended, not repealed** — RC-1 was always live. §1's
  "nothing leaves the machine unless you configure it to" is corrected against `0044`
  decision 6: the shipped default *is* a real model call.
- **Two `CLAUDE.md` edits** (`0049` decision 6): `:47`'s read-discipline line now names
  `BLUEPRINT_V2_5.md` with all three real line counts, and the platform facts gain the
  bash-quote truncation trap — one unbalanced quote silently drops whole sections of a
  generated file **and still exits 0**, measured at `P4-C` on a 642-line assembler.
- **`V1_SLICE_MASTER_PLAN.md` §4.1 lanes `backend/app/parsers/**`** at last, `L1` and
  strictly serial, on `0046` decision 3's reasoning. Four candidates retired.

### Phase 4R — carried-defect fixes (`P4R-A`, `P4R-B`; last close `be5258c`)

- **The phase exists because `P4-A` measured four defects and fixing them inside a demo
  row would have been scope creep.** Created 2026-08-17 by decision `0045`, operator-directed
  at the gate — four plain-language questions, all recommended options taken — on the
  `P2R-A`/`P2R-B` bundle precedent. `spec:-` is deliberate on both rows: the record carries
  the scope a brief would.
- **`DEF-31` fixed** (`0045` decision 2): `resolve_provider()` sat **outside** the `try`
  that maps provider errors, so an unconfigured provider reached the user as a blanket
  `ERR_JOB_FAILED` instead of the sentence naming exactly what to set. Fixed with a
  resolve-path test that drives the **real environment** rather than mocking the seam.
- **`DEF-32` fixed, in two halves** (`0045` decisions 3 and 4). `DEFAULT_TIMEOUT_SECONDS`
  60→300 on both transports, on a measured basis: the default model needed **57.4 s** for
  the minimal request, and two real generations completed under a 300 s per-attempt
  deadline. Separately, the `ERR_GENERATE_PROVIDER_UNAVAILABLE` sentence was rewritten
  transport-honest — it had sent every reader to `AUTOMATIONAI_LLM_ENDPOINT` and
  `_CREDENTIAL`, **which do not exist on the default CLI transport**.
- **`DEF-34` fixed** (`0045` decision 5): `/context/preview` counted empty instructions
  while `/generate` sends the rendered template, understating every send by the whole
  agent-instructions section. The route now defaults empty instructions to
  `render_generate_st_prompt()`, pinned by a parity test. No schema change.
- **`DEF-35` fixed** (`0045` decision 6): the page gave up at 600 s while real generations
  took **617 s**, then advised the one reload that discards the only copy of the job id.
  Ceiling 600→1800 s, the message made honest, and the `DEF-32` × `DEF-35` composition
  pinned by a test asserting the page ceiling exceeds the server's own worst case
  (3 × 300 s) — the two fixes are only correct together.
- **`DEF-33` was routed to its own board row rather than bundled** (`0045` decision 7),
  creating `P4-D` and adding it to `P4-C`'s `dep:` so **the tag waits for the fix**.
  `0045` decision 8 discharged a `CLAUDE.md` debt that had survived six handoffs as a
  memory-only fact.
- `P4R-A` touched `routes/generate.py`, `llm/provider.py`, `routes/context.py`, `ui/app.js`
  and tests — no lane-L1 path, no schema change, no new HTTP path. Evidence:
  `m2-p4r-a-defect-fixes.txt`.
- **`DEF-36` fixed — the repository's own tooling was corrupting the product's model
  calls** (`P4R-B`, decision `0047`). The delegated CLI inherited the backend's working
  directory, and with it **this repository's tracked, blocking `Stop` hook**, which fired
  *inside* every product model call and displaced the JSON answer. Registered at `P4-D`,
  where six attempts produced six `ERR_GENERATE_INVALID_ANSWER`.
- The fix is two-part (`0047` decisions 2 and 3): `_run_cli` now starts the CLI from
  `<data_dir>/llm/cwd`, created on demand — pinned red-first, the red run showing the child
  reporting *this repository* as its cwd, plus an autouse fixture keeping the module's
  spawns out of the real per-user data directory; and `stop-check.ps1` routes a **null**
  `$LASTEXITCODE` to its non-blocking crash path (`NO-VERDICT`), pinned by a five-case
  sandbox matrix whose HEAD control reproduces the observed empty `board-exit=` BLOCK
  against a byte-identical pre-fix copy.
- **The proof is the offline pins plus one authorised real press** — scoped, not standing
  (`0047` decision 4), at the built-in default configuration, against the synthetic
  `testdata` corpus only, with the payload hashed in the evidence. `job-7c26e755`
  **succeeded in 17.7 s on the first attempt**, one call and one transcript filed under the
  neutral cwd's slug, and the guard log gained **zero** lines over the call window.
  Evidence: `m2-p4r-b-def36-transport.txt`.
- **`DEF-37` opened and not fixed**: `close-block.ps1` is killed between the tick and the
  commit when invoked with a PowerShell-level `2>&1`, which turns a harmless CRLF warning
  into a terminating `NativeCommandError`. Worked around by invoking the close from Bash
  with an **OS-level** redirect. Open, owned by `0022`, unfixed.

### Phase 3 — The driveable surface (`P3-A`, `P3-B`, `P3-B2`, `P3-C`, `P3-C2`; last close `7a81a18`)

- **Exit: a human clicks through the whole journey.** Five rows, five decision records
  (`0039`–`0043`), and two of the five rows were created mid-phase by an operator answer
  that split a block measured as too large for one session.
- **The workspace pane** (`P3-A`): project-path field, ingest trigger, job progress polling
  against `/jobs/{job_id}`. Evidence: `m2-p3a-workspace.txt`.
- **How the page authenticates** (`0039`): the page obtains the session token **from the
  human at runtime** and nothing else about authentication changes — safety-critical, and
  the alternative of a second unauthenticated surface was refused (decision 4). The pasted
  token **survives a reload and dies with the tab** (decision 2), and `0028` decision 2's
  "the served page must never contain the token" pin was **re-expressed as a rule about the
  secret's value and widened in the same edit** (decision 3), never weakened.
- **The browse pane and the product's first surface that returns project source over HTTP**
  (`P3-B`): file/POU tree, node inspector with a containment breadcrumb, and line-map
  click-through showing the true `.TcPOU` line **as real source**. That last choice — show
  the code, do not name a line — forced a new HTTP path, a frozen-envelope change under
  `0026`, and made the block halt by construction. Evidence: `m2-criterion-5-linemap.txt`.
- `0040` decides the wire shape of `POST /source/window` (decision 2); makes the window size
  a page setting with a **hard server-side cap the page cannot exceed** (decision 3,
  safety-critical); holds containment to `resolve_readable_source` **and nothing else**,
  additionally serving only files this tool has indexed (decision 4); and widens three
  envelope-freeze pins deliberately while weakening none (decision 5).
- **Criterion 5's machine half did not exist** before this row: `test_st_parser.py` pinned
  `start_line` as golden numbers and nothing cross-checked them against the container's own
  text. Writing that check was the block's work. Verified first-hand: for
  `Speed.Get`/`Speed.Set` the correct line is an **empty** `<Declaration><![CDATA[]]></Declaration>`
  — a right answer that reads as a defect, which is why the operator chose to show source.
- **The interactive graph view** (`P3-B2`), split out of `P3-B` at the gate and ratified by
  `0040` decision 6. Cytoscape.js **3.34.1, MIT**, core and first-party extensions only,
  **vendored** into the repository per `0018` constraint 2 — no CDN, no `npm`, no build
  step. It is the product's **first third-party runtime asset**, and `0041` decision 7 put
  the record ahead of the bytes. Evidence: `m2-p3b2-graphview.txt`.
- `0041` also records the trap that would have shipped a broken clone: `.gitignore:12`/`:16`
  silently swallow `vendor/dist/` and `vendor/lib/`, and because the test globs the **disk**
  the whole suite would have passed locally while a fresh clone served a broken page. The
  library is flattened into `vendor/` and proven with `git check-ignore -v` plus
  `git ls-files` (decision 2). Offline-first is proven for a minified bundle by **SHA-256
  plus a network-call-site census** rather than a textual origin scan, which cannot be
  pointed at a rendering library carrying XML-namespace URIs (decision 3).
- **The prompt box, and every refusal turned into a sentence** (`P3-C`, SWEEP-A). The
  surface is **exactly 32 distinct `ERR_` codes**, machine-derived and pinned by a
  **two-direction census** — no code without a sentence, no sentence without a code —
  written in Python, never through a shell, per the PS 5.1 embedded-quote trap that cost
  `P1-B` a deleted evidence file. Evidence: `m2-p3c-journey.txt`.
- `0042` dispatches SWEEP-A on `ErrorEnvelope.code` with HTTP status only as a fallback
  (decision 2); makes the sweep reachable from a **job row** as well as an HTTP response
  (decision 4), because `GenerateFailure` exists so the executor writes the real code into
  `JobModel.error`; and fixes a cross-block invariant — **every generation carries
  `project`** (decision 5) — without which a generation succeeds, answers well, and can
  **never** be diffed or applied. `P3-C` ran against a local stand-in, **no real model
  call**, and the evidence says plainly that the model's own wording was never exercised.
- **The diff view and Apply** (`P3-C2`), split from `P3-C` at authoring and ratified by
  `0042` decision 1. This is where `BLUEPRINT_V2_4.md:157`/`:159` finally comes true: the
  blueprint locates the apply gate "only through the UI diff viewer with explicit user
  confirmation", and `0038` had shipped the machine-checkable half early because the viewer
  did not exist. Evidence: `m2-p3c2-apply.txt`.
- `0043` defines **what "explicit user confirmation" is** — a second step naming every file
  about to be overwritten, now the product's standard (decision 1); refuses a partial apply
  because it is **not representable** (decision 2); replaces rather than weakens `P3-C`'s
  boundary pin, writing the positive counterpart red first and deleting the negative after
  (decision 3); and keeps the observation drive **out of the tracked corpus**, proven with
  `git status --porcelain -- testdata/` and its exit code (decision 4).
- **`DEF-31` opened here** and fixed in Phase 4R. `DEF-12` closed at `P3-C`.

### Phase 2 — Context and LLM (`P2-A`…`P2-G`; last close `09836ea`)

- **Exit: a scripted call produces schema-valid ST from a graph-selected context, and a
  one-hunk `.TcPOU` rewrap with GUIDs intact — proven by test, no UI involved.** Seven rows
  and eight decision records (`0029`–`0033`, `0035`, `0038`, plus the unowned `0034`); the
  phase where the product first acquired a credential surface, a prompt, and a write path.
- **The provider layer** (`P2-A`): `backend/app/llm/provider.py`, OpenAI-compatible plus
  Anthropic, one model profile, token counting behind `provider.count_tokens()` so the
  chars/3.5 estimate is an implementation rather than a schema commitment. Evidence:
  `m2-p2a-provider.txt`.
- `0029` decision 1 (**safety-critical**): a provider credential is stored with **DPAPI,
  never in an environment variable** — no secret-storage convention existed anywhere in the
  repository, while the blueprint and `0017` seam 13 both promised "DPAPI — never
  plaintext". Decision 2 puts an outbound provider credential on the safety-critical list.
  Decision 3 (**safety-critical**) delegates the Anthropic provider to the **locally
  installed Claude Code CLI**. Decision 4: an unconfigured provider is **not** a startup
  failure — lazy resolution, a typed error naming what is missing, never a silent fake.
  Decision 5 promotes `httpx` to the runtime dependency tier.
- **The context budget manager and `/context/preview`** (`P2-B`): per-category budgets,
  stable-prefix ordering, greedy fill on AST boundaries, honest included/excluded. Evidence:
  `m2-criterion-4-preview.txt`.
- `0030` decision 1 (**safety-critical**) is the read boundary this product had been
  deferring: the preview reads **only inside the configured projects root, re-checked at
  open time**. `store.py`'s `_check_repository_relative` rejects a leading `/`, a backslash
  and a drive letter but **not `..`** — so a stored path is guaranteed relative and *not*
  guaranteed contained, and `0027` decision 5 had conceded it was guarding a read path that
  did not yet exist. This block was that read path. Decision 3 ships **both** selection
  strategies, switchable, most-connected-first by default; decision 6 amends the per-route
  `400` pin to name the route rather than weakening it.
- **The prompt template and structured output** (`P2-C`): `backend/prompts/generate_st.md`,
  versioned, plus structured-output validation with two bounded retries and the invalid-JSON
  path exercised. Evidence: `m2-p2c-structured.txt`.
- `0031` decision 1 defines a generated answer as a **versioned envelope carrying a list of
  block-scoped edits** — a shape defined nowhere in the repository beforehand, since the one
  agent v1.0 ships had no output shape at all. Decision 4 validates with **Pydantic**, keeping
  `jsonschema` in the dev tier. **Decision 5 is the one that outlived the block**: the
  untrusted-content declaration in the system prompt is **safety-critical**, which is what
  put prompt-injection hardening on `run-block` §5's list. Decision 7 pins that three retry
  mechanisms exist, this block owns exactly one, and **they never multiply** — nesting two of
  them would have sent six requests per user prompt.
- **`/generate` through the executor** (`P2-D`), non-streaming. The stub was 14 lines and
  called `JobStore` directly, so the row was minted `queued` and **nothing ever ran it** —
  "through the executor" was the whole substance. Evidence: `m2-p2d-generate.txt`.
- `0032` decision 1 routes generated code to the caller through a **new read endpoint**,
  leaving the frozen `Job` envelope untouched — nothing in the repository read a
  `result_ref`. Decision 2 makes the installed Claude CLI the default with every other
  transport reachable by environment variable. Decision 3 (**safety-critical**) makes the
  preview and the real request **share one assembly path**. Decision 4 records a **fourth**
  retry mechanism nobody had enumerated: the executor's crash-recovery lease reclaim, by
  which a backend killed mid-generation can **re-issue a paid model call**.
- **The generated-text → `EditKey` bridge** (`P2-E`) — the most under-estimated block in the
  plan. `rewrap()` was real and tested but consumed `Mapping[EditKey, bytes]` and **nothing
  produced them**; "apply already works from W4" was false. Every question in the block sat
  inside the apply/serialization gate, so §6.4's in-flight latitude covered none of it.
  Evidence: `m2-p2e-editkey-bridge.txt`.
- `0033` decision 1 resolves an edit's container **from the persisted line maps of the
  project's indexed files** — `CodeEdit` carries no file and the prompt never asks for a
  path. Decision 2 lands the rewrapped container in a workspace under the tool's data
  directory, and **the engineer's project is never written**. Decision 7: **no new public
  method on `store.py`**. Decision 3 is the one that changed the board — the apply step is
  **not this block's**, and becomes a new row before the UI block that needs it.
- **The unified-diff endpoint** (`P2-F`): `GET /generate/{job_id}/diff`, a new HTTP path and
  therefore a frozen-envelope change. `0035` decision 1 shows **the whole container, before
  and after**; decision 2 concedes that producing a diff **writes** into the tool's own
  workspace and proves the round trip first; decision 4 makes the diff text a best-effort
  decode, display-only, **flagged when lossy** — `UnwrapResult` carries no codec, so a naive
  `.decode("utf-8")` silently mangles a `cp1252` container. Evidence: `m2-p2f-diff.txt`.
- **The apply step — the product's first write into a user's codebase** (`P2-G`), the row
  `0033` decision 3 created. `0038` decision 1 is a **forced deviation from the blueprint**:
  the UI diff viewer the blueprint names as the gate did not exist yet, so the confirmation
  is **proof the preview was fetched** — the request echoes the file list the caller was
  shown and the server refuses on any difference. Decision 2 copies **every original into
  the tool's data directory before the replace**; decision 3 makes a multi-file apply
  all-or-nothing with a rollback whose non-transactional limit is **stated rather than
  implied**. Evidence: `m2-p2g-apply.txt`.
- **`0034` — a maintainable library of language and vendor rules — belongs to no row**, by
  its own `Block:` field. Raised at the `P2-F` gate as its own interruption, precisely
  because being asked at the end of a gate about something else is how it had already been
  deferred three times. Real product work, deliberately after the slice, with the
  self-editing part flagged safety-critical and **not** pre-approved.

### Phase 2R — carried-item disposition (`P2R-A`, `P2R-B`; last close `4e7ed90`)

- **The phase exists to stop items travelling in conversation.** Exit: every item carried
  across session handoffs is fixed, board-visible as a candidate, or recorded as
  deliberately parked. Both rows are `spec:-` by design — operator-directed at the gate,
  with the decision record carrying the scope a brief would.
- **`P2R-A`** (`0036`), four questions in one interruption, all four recommended options
  taken. Decision 1 runs the wrap-up as a **full-ceremony board row** rather than a tidy-up.
  Decision 2 aligns the contract document to the running app — `/jobs/{id}` →
  `/jobs/{job_id}`, a **fourth** carry that ends here, with no test pinning the old literal
  (verified, not assumed). Decision 3 gives `V1_SLICE_MASTER_PLAN.md` §11.2 its missing
  **PLAN route**: the model of the lane the brief plans. Evidence:
  `m2-p2r-a-disposition.txt`.
- `0036` decision 4 scheduled the reviews: **security review in that session** — under the
  first helper-agent grant in eight sessions, read-only, and it did not carry — and code
  review deferred to `P2-G`'s execution session.
- Decision 5 enumerated the stale-prose corrections rather than leaving them to be
  rediscovered: `CLAUDE.md`'s decision range, its safety-critical list per `0031` decision
  5 and three test-count sites; `START_HERE.md`'s transcribed status block, replaced by
  **derived-state commands**; the master plan's §11.3 rule 4 and Phase 3 table; and
  `run-block` §5. Decision 6 promoted six candidates to board visibility and verified one
  carry already discharged.
- **`P2R-B`** (`0037`) closed the three smallest promoted candidates as one bundle, and
  decision 1 states the deviation from `0036`'s one-row-each note **openly rather than
  smoothing it**. Evidence: `m2-p2r-b-verification-gaps.txt`.
- Decision 2 lands the symlink/junction-escape pin at the read boundary's **function seam**,
  with a real junction on Windows — the route's `400` mapping was already pinned four ways,
  and the route fixture's root is the tracked `testdata/` tree, where a reparse point cannot
  live. Decision 3 exercises the **real `_run_cli` transport against a stub CLI** in a new
  `test_llm_cli_transport.py`, kept out of `test_llm_provider.py`, whose module contract
  forbids spawning a process.
- Decision 4 declares `anyio==4.13.0` in pyproject's dev extras **and nowhere else**, and
  corrects the candidate bullet that had claimed it was declared in none — both requirements
  input lists already pinned it. Locks unchanged by construction, with `0029` decision 5's
  audit re-run to prove it.
- The phase touched `backend/tests/**` and `pyproject.toml` only — no lane-L1 path, no
  product module, no declared HTTP path.

### Phase 1 — Ingest is real (`P1-A`, `P1-B`, `P1-A2`, `P1-C`, `P1-D`, `P1-E`, `P1-F`, `P1-G`; last close `48d405e`)

- **Exit: `POST /ingest` on the real corpus completes as a job; `/graph/query` returns
  store-backed nodes for a 20+ POU project.** Eight rows, five decision records
  (`0024`–`0028`), and the phase in which the HTTP envelope was frozen.
- **Two amendments to the engine contract `0016`, each as a new record** — the house
  convention is that amended records are never back-edited. `0024` (`P1-A`) authorises a
  read-only `GraphStore.aliases_for_file` (Q1), reuses `ParserWarning` at
  `stage = STRUCTURED` rather than inventing a fourth type (Q2), and returns builder
  warnings in a `BuildResult` the ingest caller persists through a
  `GraphStore.append_warnings` sink (Q3), with path refusal at the new write entry point
  (Q4). Evidence: `m2-p1a-close.txt`.
- **`0025` (`P1-A2`) answers the determination `P1-C`'s halt handed back** — and the halt
  was the system working. The ST return-value idiom (`Run := TRUE` inside METHOD `Run`) is a
  **fourth reference category** `0016` Q10's prediction paragraph never enumerated, so a
  `writes Run -> Run` edge was emitted and the prediction failed. The rule: a `reads`/`writes`
  reference resolving to its **own source node** emits no edge and no warning. Q3 is the
  honest finding — there are no corrected expected counts. Q4 ratified six in-flight
  decisions registered at the halt. Evidence: `m2-p1a2-q10-amendment.txt`.
- **The schema-gap sweep** (`P1-B`): the ten `contracts/` schemas against the journey's real
  payloads. Nineteen `additionalProperties: false` are pinned by
  `test_models_contract_parity.py`, so any missing field is a **contract change** — found
  here rather than inside `/generate`. This block's first sweep run returned a **zero-count
  census** to the PS 5.1 embedded-quote trap; that file was deleted and everything
  re-captured. Evidence: `m2-p1b-schema-gap.txt`.
- **The builder and two-phase resolution** (`P1-C`), including the mandatory `DEF-23`
  store-seam test using **real parser output**. Unblocked by `0025`; the implementation and
  twenty tests had already landed green at the halt commit and were **not** rewritten. This
  close was **`DEF-25`'s first field proof** — the first close over a pre-existing evidence
  file — and removed the reverse-drift allowlist line in the same act. Evidence:
  `m2-w5f-builder.txt`.
- **Incremental re-index** (`P1-D`): `incremental.py` content-hash change detection, with
  re-index-then-recompute proven. Evidence: `m2-p1d-incremental.txt`.
- **The HTTP envelope freeze — the phase's keystone** (`P1-E`, `0026`). Nine questions, nine
  separate answers. `/ingest`, `/graph/query`, `/graph/subgraph`, `/context/preview` and
  `/generate` are frozen; lanes 2 and 3 harden against this. Decision 1 gives the
  `{nodes, edges}` wrapper its own schema file; decision 5 excludes the five dormant schemas
  **with a stated wake condition**; decision 8 freezes the success envelopes and assigns the
  **error half** to `P1-F`; decision 9 freezes `/generate` on the board row's authority and
  says so, since `0010`'s Residual defers four endpoints while the row named five. Evidence:
  `m2-p1e-envelope-freeze.txt`.
- **The row's proof was strengthened from `file:contracts/openapi.json`** at authoring: a
  `file:` proof is `Test-Path`-only and that file already existed, so the row would have
  passed the board whether or not the freeze ever happened — the same class of gap as
  `0023` and `DEF-29`. The pattern recurs at `P3-B2`, `P4-B`, `P4-C` and `P4-C2`.
- **Real `/ingest` through the executor, and the graph reads wired to the store** (`P1-F`),
  which until then returned a hardcoded empty result. `0027` was **re-asked in full**: the
  first framing was rejected by the operator as unintelligible to a reader who guides this
  codebase rather than writes it, and every question was put again in plain language with
  its costs before any answer was taken — the precedent every later record follows.
  Evidence: `m2-criterion-1-ingest.txt`.
- `0027` decision 1 puts `GraphResult.truncated` **on the wire and required**, resolving a
  live contradiction between three frozen records. Decision 2 rules the missing `edges` on
  `/graph/query` a **wording** defect, not a behaviour one. Decision 5 (**safety-critical**)
  is the route-boundary path guard: one configured root. Decision 7 requires that root to
  resolve **inside the working directory**, for this slice only.
- **The UI lane opens** (`P1-G`): a page served at `/ui`, built against the frozen contract
  and static JSON fixtures, never waiting on real payloads. `0028` decision 1
  (**safety-critical**) makes `/ui` and its assets reachable **without a session token** —
  the token is checked only in an `Authorization` header, which a browser opening a URL
  cannot send, and `0018` constraint 1 forbids a second auth path. Decision 2: the served
  page must **never** contain the token. Decision 3 confers the `OBSERVED:` designation
  while keeping the machine pins as the closure gate. Evidence: `m2-p1g-ui-skeleton.txt`.

### Phase 0R — close-tooling residue (`P0-I`, `P0-L`, `P0-J`, `P0-K`; last close `e5b61fe`)

- **The phase exists because the Phase 0 review found the tools that prove a block closed
  were themselves unproven.** Four rows, two decision records, and the flip of the Stop
  guard from warn-only to blocking.
- **`DEF-25` fixed** (`P0-I`, `0022`): `close-block.ps1` cited a SHA its own evidence file
  could not contain. Of three candidate shapes — append-stanza, refuse-and-instruct,
  derive-from-file — the operator chose **append-stanza**, and the PUSH-path twin was fixed
  through a **shared helper** rather than having its debt recorded. `0022` decision also
  names close-tooling a **maintenance surface a blocked block may repair in-band**, rather
  than requiring every tooling fix to take its own block. `DEF-28` registered (`board.ps1`'s
  default view hid `blocked` rows). Evidence: `m2-p0i-close-tooling.txt`.
- **`board.ps1 -Check` was enforcing a rule set its own spec did not describe** (`P0-L`,
  `0023`, registered as `DEF-29`). Two rules were missing, and each was disposed of
  separately rather than as a pair.
- The **OPEN-ledger rule was implemented, block-scoped** — pinned by a five-case sandbox
  dry-run against doctored copies, including the regression proving that the flat form
  `CLAUDE.md` used to describe would have fired on the legitimate `W5-D2 push 1` entry.
- The **`success`-conclusion rule was deleted from the spec**, not deferred: a token search
  for "success" passes on **30 of 38** evidence files — ruff's own stdout among them — and
  `success` is a GitHub Actions run conclusion, which under `0019` does not exist. `CLAUDE.md`
  now states what `-Check` checks **and what it does not**.
- Two of that brief's own "do not re-derive" facts were **stale and were re-derived**:
  `board.ps1` does read the ledger, in `-State` since `P0-K`, though `-Check` never did. The
  implemented rule is honestly **inert** under `0019`; what the block ended was the false
  belief that the control existed. Evidence: `m2-p0l-check-rules.txt`.
- **The Stop guard became blocking** (`P0-J`): fail ⇒ exit 2 with the board failure on
  stderr, which the Stop contract routes back to the model as the reason the session must
  continue. Two valves, in order — valve 1 honours stdin's `stop_hook_active`; valve 2
  blocks **at most once per session** via a gitignored `.stop-blocked-<session_id>.log`
  marker — with empty or malformed stdin and a missing `session_id` both **never** blocking,
  and the platform's own eight-consecutive-block override above all of it. Pinned by a
  seven-case sandbox matrix. Evidence: `m2-p0j-stop-blocking.txt`.
- **`DEF-30` closed in the brief's favour, and the instrument was the defect.** The two
  load-bearing hook-contract facts could not be verified against a truncated docs fetch; a
  three-modality sweep plus the probe's real live capture (`session_id` and
  `stop_hook_active` both present) confirmed both. The halt held until the evidence existed
  — the note that "the Stop contract does not document a guaranteed mechanism against a
  repeated-block loop" was an artifact of the truncated fetch, not a fact about the contract.
- **The handoff files were retired behind a derived state view** (`P0-K`): `board.ps1 -State`
  derives Working Tree, Pushed, Unpushed and Pending CI live — using `git ls-remote`, never
  `git rev-parse origin/main`, which reads a possibly-stale local ref. `HANDOFF_TO_PLAN.md`
  was deleted per master plan §7.3; `HANDOFF_TO_ACT.md`'s disposition was operator-gated;
  a repo-wide reference sweep followed. One dangling reference was **found and reported
  rather than edited**, because the file carrying it was on the forbidden-files list —
  the collision `0049` decision 1 resolves at the end of the slice. Evidence:
  `m2-p0k-handoff.txt`.

### Phase 0 — Unblock and de-ritualize (`P0-A`, `P0-P`, `P0-B`, `P0-C`, `P0-F`, `P0-H`, `P0-G`; last close `3db1c10`)

- **Exit: one block closed end to end by script, on a green run; a real TwinCAT corpus in
  the repo; `DEF-19` fixed and closed on local proof.** Seven rows and five decision records
  — the phase that decided what the slice *is*, and then changed how every later session
  would be run.
- **`0017` — Bit9 / Strict Static descoped for v1.0, with a v2 corporate re-add path.** It
  removed the hardware-gated `M1-J` ProcMon drill from the critical path, which in turn
  unblocked M1 acceptance and removed `W9-A`'s hardware dependency. Its fifteen migration
  seams became the audit `P4-C` performed against the code three weeks later — where two of
  them turned out never to have been built (`DEF-38`).
- **`0018` — v1.0 ships an HTML page served by the backend; WPF is deferred to v1.1.** The
  single largest saving in the slice: `W8-A`, `W8-B`, `W8-C` and `SWEEP-B` all `cut` on this
  record, `frontend/**` frozen, and a new `backend/app/ui/**` created. Its constraint 2 — no
  CDN, no `npm`, no build step — is what forced Cytoscape.js to be vendored at `P3-B2`, and
  its constraint 1 is what made `/ui` unauthenticated at `P1-G`.
- **`0019` — local proof is sufficient to close a block; GitHub push and CI are optional.**
  Taken because Actions storage was full and would remain so. It is the record that shapes
  every later session: nothing is pushed, `origin/main` falls steadily behind, RC-1…RC-4
  are **suspended rather than repealed**, and `board.ps1 -Check`'s SHA-ancestry rule is
  relaxed to accept an ancestor of local `HEAD`. `P0-A`, `P0-P` and `P0-B` closed under the
  older PUSH regime with watched CI runs; every block from `P0-G` and `P0-C` onward closed
  `LOCAL-ONLY`.
- **`0020` — Claude Code skills replace the Cline Plan/Act/Architect operating model**
  (`P0-H`), and the operator chose **full replacement** over retiring only the rules-file
  mechanism: no `S1`/`S2`/`S3` stages, no Act-versus-Plan mode, no escalation ladder, and no
  `Cline_Rules_*.md` file — those lived outside this repository and no session read them.
  Each adopted skill is adopted **subject to a binding constraint**, and
  `.claude/skills/run-block/SKILL.md` becomes the in-repo session authority, lifting the
  outline's no-in-repo-rule-file prohibition for that artifact only. Decision 6 re-expresses
  `0008` §2.2 rule 3 — the safety-critical halt — after its old enforcement point ceased to
  exist. Evidence: `m2-p0h-skills.txt`.
- **`0021` — preflight's .NET integration gate names its Python interpreter explicitly**,
  and the `frontend/**` freeze is lifted **for test code only**. Presented with three
  options, the operator chose naming it in tests over pinning `PATH` in `preflight.ps1` or
  changing the shipped app's own resolution logic. Discharged `DEF-27`.
- **Repository hygiene and the first hook** (`P0-A`): `.gitignore` gaps closed, the issue
  tracker rewritten to file-based — this repository has no GitHub Issues and never runs
  `gh issue *` — and the v1-slice plan committed. Evidence: `m2-p0a-hygiene.txt`.
- **The close tooling itself** (`P0-B`): `close-block.ps1`, `write-evidence.ps1`,
  `board.ps1`, plus repair of the ledger corruption. Step 1 was blocking by design —
  **verify the `SessionStart` hook fires in a fresh session** before trusting anything built
  on it. Closed by `close-block.ps1`'s own first real run. Evidence: `m2-p0-b-close.txt`.
- **`board.ps1 -Check` hardened and the Stop guard wired warn-only** (`P0-C`), both proven
  in use. **`DEF-24`**: this block's original flat-shaped `Stop` entry was wrong and had
  silenced *both* hooks for 4 h 51 m. Hook config nests `event → matcher group → hooks array`
  for **every** event; `Stop` merely supports no matcher *pattern*, which is not a different
  shape. Fixing only the `Stop` entry restored `SessionStart` too — the experiment that
  confirmed the whole `hooks` object had been rejected. Four separate artifacts had all
  claimed the wrong shape was "confirmed against the current hook docs". **A hook you have
  not seen fire is not wired.** Evidence: `m2-p0c-wiring.txt`.
- **A real TwinCAT corpus** (`P0-F`), 20–50 POUs, committed to the repository and marked
  **never cut** — step one of the journey has nothing to point at without it. Evidence:
  `m2-p0f-close.txt`.
- **`DEF-19` root-caused and fixed** (`P0-G`): the `dotnet format` CI step was
  non-deterministic because `--no-restore` combined with a `setup-dotnet` PATH race. Fixed
  by setting up .NET before the Python steps and dropping `--no-restore`, with CI path-gating
  added and the skipped-job case proven. Closed on **local proof** under `0019`; the
  two-consecutive-green-run confirmation and the OPEN `W5-D2 push 1` ledger entry remain
  standing obligations rather than closure gates. Evidence: `m2-p0g-def19.txt`.

### Added — GraphStore implementation (M2 W5, deliverable S2-7)
- **`backend/app/graph/store.py`** implemented against the W1-C frozen interface —
  20 methods, sole-writer connection plus per-read private reader connections, WAL,
  `foreign_keys=ON` reapplied on every connection, and the §12 schema-version stamp
  with its rebuild path. No frozen signature, return type or DDL changed.
- **Refuse, never guess.** One `GraphStoreError` base with eight named subclasses:
  `GraphIntegrityError`, `GraphOperationalError`, `AbsolutePathRejectedError`,
  `GraphRebuildBlockedError`, `GraphRebuildFailedError`, `GraphStoreNotOpenError`,
  `VectorExtensionUnavailableError`. Every error condition, its trigger and the test
  that proves it are tabulated in decision 0015 Q14. No `sqlite3.Error` of any
  subclass crosses the module boundary, and no `assert` is load-bearing — both
  would have failed differently in the `python -O` packaged build.
- **Every multi-statement write is one transaction.** `index_file`, `write_scores`,
  `delete_file_rows` and both bulk upserts run under `BEGIN IMMEDIATE`/`COMMIT`
  with a rollback helper that cannot mask the original error; the writer connection
  is `isolation_level=None`, so this is explicit or it does not happen.
- **`backend/tests/graph/test_store.py`** (new, 42 tests; suite 330 total). Adversarial by construction: a corrupt-database fixture of
  real garbage bytes rather than an empty file, a bulk upsert that fails on its
  *last* row, an injected `OSError` during rebuild teardown, and a subgraph request
  mixing one live seed with three stale ones under a capacity cap.
- **22 review findings dispositioned**, verbatim, in decision 0015 — 16 fixed, one
  ratified without code change (Q10, `limit + 1`), one retired as a duplicate, and
  **two left explicitly open (F-07, F-24)**: re-index cascades away user aliases,
  other files' inbound edges, and PageRank scores. Both require a designed
  re-resolution scheme spanning `builder.py`/`incremental.py`/`pagerank.py` and are
  routed to the engine wave rather than patched ad hoc.
- **Decision recorded:** `docs/decisions/0015-graphstore-implementation.md`.
  Evidence: `docs/verification/evidence/m2-w5-store.txt`.

### Added — TwinCAT round-trip rewrap serializer (M2 W4, deliverable O3)
- **`backend/app/parsers/serializer_twincat.py`** (new). Substitutes edited content
  into `<Declaration>`/`<Implementation>` blocks of a `.TcPOU`/`.TcDUT`/`.TcGVL`
  container and returns the resulting bytes, leaving **every byte outside the
  substituted ranges bit-identical** — GUIDs, ObjectIds, attributes, element
  structure, indentation, encoding and line endings included. Public surface:
  `rewrap()`, `rewrap_file()`, `encode_block_text()`, `unchanged_segments()`,
  `RewrapResult`, `BlockSubstitution`, and eight exception types.
- **Bytes end-to-end, so the codec is provably irrelevant.** The output is built by
  a single forward pass that copies unchanged bytes verbatim and never decodes or
  re-encodes them, and replacement content enters as `bytes`. The handoff's §5.1
  determination — does the design need the codec/`bom_len` chosen by
  `_decode_with_ladder`? — is therefore **NO**, recorded with three named
  mechanisms in decision 0014. Consequence: **no contract frozen at W1-C/W3-C
  required amendment.** `twincat_unwrap.py`, `line_map.py`, `base.py`,
  `degradation.py` and both packages' `__init__.py` are untouched.
- **One text door, ASCII-only.** `encode_block_text()` normalizes line endings to
  the block's recorded `line_ending` and refuses non-ASCII, because ASCII is
  byte-identical under every rung of the unwrap ladder. Callers with non-ASCII
  content encode explicitly and pass bytes.
- **Refuse, never repair.** Seven named refusals under one catchable
  `SerializerError` base, deliberately *not* derived from `LineMapError`:
  `DegradedContainerError`, `NoBlocksError`, `StaleLineMapError`,
  `UnknownBlockError`, `AmbiguousEditError`, `UnsafeReplacementError`,
  `NonAsciiTextError`. The serializer never escapes, splits or normalizes the
  caller's bytes to make a write succeed — `unwrap` captures block bodies
  literally, so escaping here would survive a re-parse as escape text.
- **This module never writes.** It returns bytes; `rewrap_file()` only reads. The
  atomic temp-file-plus-replace, the path-traversal guard and the user
  confirmation remain with the M4 apply lane, recorded as a forward obligation in
  decision 0014.
- **`testdata/st/ST_Status.TcDUT`** (new fixture). Blueprint §10 names `.TcDUT` in
  the container set and no `.TcDUT` fixture existed; this one is declaration-only,
  CRLF, CDATA-wrapped, and matches the `ST_Status` type `FB_Pump.TcPOU` already
  references. `.gitattributes` already carried `-text` for `*.TcDUT`, so no
  attribute change was needed.
- **`backend/tests/parsers/test_serializer_twincat.py`** (new, 34 tests). Identity
  round-trips over all four containers, the four criterion-8 clauses as four
  separately named tests, all seven refusals, both zero-length directions
  (filling an empty block and emptying a non-empty one), multi-block ordering in
  original coordinates, and case-insensitive edit keys. No new golden: the fixture
  bytes are the ground truth (decision 0014 Q12).
- **Exit criterion 8 machine-captured.** "Unwrap→edit→rewrap fixture: GUIDs
  preserved, byte-identical outside the edit, lossless re-parse, minimal diff."
  Six GUIDs equal before and after with every span disjoint from every block
  range; unchanged-segment tuples equal; re-parse structured with zero warnings,
  nine blocks and every offset shifted exactly as predicted; and
  `git diff --no-index --numstat` reporting exactly `1  1`. Evidence:
  `docs/verification/evidence/m2-criterion-8-rewrap.txt` and
  `docs/verification/evidence/m2-w4-serializer.txt`.
- **Decision recorded:** `docs/decisions/0014-twincat-rewrap-serializer.md`.
- **Outline §6 amended** (Q11): the module lands in `backend/app/parsers/`, not
  `backend/app/graph/`, since every symbol it consumes lives in the parser
  package. No `__init__.py` export is required — every module in this repository
  is imported by full dotted path.

### Record corrections and sequencing (M2-CLEAN)
- **W4 brief §1 correction.** `HANDOFF_TO_OPUS_W4_BRIEF.md` §1 describes
  `backend/app/graph/serializer_twincat.py` as "currently a docstring-only stub (H2)".
  It is not: the file appears in no commit in this repository's history and is absent
  from `git ls-files`. Outline §6 tags it `[O]` (Opus-authored, S1 only) and outline
  §3.3's H2 delivery list does not include it. Wave 4 CREATES this file; it does not
  populate a stub. The brief itself is not edited (it is a forbidden, frozen input);
  this entry is the correction of record.
- **W6 sequencing.** Wave 6 is sequenced strictly after Wave 4 exits. Outline §4's
  permission to interleave W6 with W4 is deliberately left unexercised because
  `scripts/preflight.ps1` is a single shared gate over one tree and W6 carries DEF-17b
  (tree-sitter native binaries, PyInstaller hidden-import/binary collection) — the
  highest-blast-radius environment change in M2 — so concurrent runs would make W4's
  gate failures ambiguous in origin and could burn W4's two-fix cap on a non-serializer
  defect; additionally the handoff protocol is single-slot (both Act rule files hardcode
  `HANDOFF_TO_ACT.md` as the step-1 read and `HANDOFF_TO_PLAN.md` as the terminal write),
  two live lanes would contend for it, and every block pins an expected `origin/main`
  HEAD, so concurrent pushes manufacture non-defect halts — with no schedule gain, since
  both lanes serialize on `gh run watch` regardless.

### Governance — record-hygiene amendment (GOV-1)
- **Root cause closed:** handoffs and closure reports had been enumerated from
  session intent rather than from git — W3R-C reported a push it had not made,
  and W3R-D reported two pushes while three existed. The fix is structural
  rather than a request to "review harder": the rule now lives in the Cline
  rules files (the only text an act session is guaranteed to read), and the
  proof of compliance lives in-repo where commits and CI can see it.
- **Rules files amended (out-of-repo, evidenced by `Get-FileHash` before/after
  in this block's own evidence file):** `Cline_Rules_Act_Mode.md` §5 and
  `Cline_Rules_Act_Mode_Architect.md` §5 each gained three additive closure
  sections — `Working Tree at Close`, `Pushed Commits (derived, not
  remembered)`, `Unpushed Local Commits`; `Cline_Rules_Act_Mode_Flash.md` §7
  gained the same three, with `Pushed Commits` cross-referencing its own §6(c)
  Claim check rather than restating it; `Cline_Rules_Plan_Mode.md` gained a
  `Repo State at Plan Time` section in §6 (the plan-side precondition
  counterpart) and one line in §2 requiring every commit/push claim in
  `HANDOFF_TO_PLAN.md` to be re-derived from `git log origin/main`.
- **In-repo compliance surface:** `docs/verification/EVIDENCE_TEMPLATE.md`
  gained a `Governing rules revision:` header field and a new §9 Record
  Hygiene section (verbatim `git status --porcelain` / `git log origin/main
  --oneline -N` / `git status -sb`); `MILESTONE_2_MASTER_OUTLINE.md` §7 gained
  item 9 binding both on every M2 session and stating explicitly that this
  block creates no new authority and no in-repo rule file.
- **This amendment creates no new authority.** Milestone 2 Wave 0 deliberately
  removed the drifted duplicate rule set so that exactly one authority exists;
  this block does not recreate that artifact class.

### Milestone 2 Wave 3-R (DEF-18 — golden-fixture path independence)

- **CI run `30928163807` (ubuntu-latest, W3-D push) went red**: 6 golden-comparison tests failed because the test harness handed `StructuredTextParser.parse()` absolute fixture paths (`REPO_ROOT / "testdata" / ...`), and `derive_node_id()` (frozen) folds the path string into every node id — so every id differed between the dev machine (`C:/Users/maddv/Projects/R2-AI/...`) and CI (`/home/runner/work/R2-AI/R2-AI/...`). The local gate structurally cannot catch this class of defect.
- **Fix applied at W3R-A** (`35e10f2`, **CI green, run `30961117192`, all 4 jobs success**): test fixture constants became repository-relative (`Path("testdata/st/FB_Pump.TcPOU")` etc.), with an autouse `monkeypatch.chdir(REPO_ROOT)` fixture so relative paths are readable from any pytest invocation. The six golden JSONs were regenerated; a leaf-by-leaf audit confirmed only path-derived fields changed (structure, spans, warnings, stages, content hashes identical). A new guard test, `test_golden_results_are_location_independent`, mirrors fixtures into two temp roots and asserts location independence — if path sensitivity is ever re-exposed, this fails on every machine, not only CI.
- **Decision `0013` recorded** (W3R-B): `docs/decisions/0013-golden-fixture-path-independence.md` — root cause analysis, the fix, and a binding forward obligation: W5's graph builder (S2-8) MUST hand parsers repository-relative paths at ingest, or every node id becomes machine-dependent again and the incremental re-index breaks across environments.
- **22 tests** (253 + 1 new guard test; 254 total).
- **W3R-C** — CHANGELOG/outline amendments authored, content correct (verified
  by diff against HEAD at W3R-D), but **never committed or pushed by that
  block**; the edits sat as uncommitted working-tree changes until W3R-D
  committed them.
- **W3R-D** (`b7e8801`, CI green run `30963177309`, 4/4 jobs) — discrepancy
  documented in `docs/verification/evidence/m2-w3r-d-record-correction.txt`:
  `HANDOFF_TO_PLAN.md`'s claim that W3R-C pushed `69eaa47` was false (that SHA
  is W3R-B's commit) and its CI-in-progress claim was stale. `HANDOFF_TO_PLAN.md`
  corrected visibly via a `CORRECTION (W3R-D)` section, and W3R-C's pending
  artifacts were committed. **Wave 3-R closes here, not at W3R-C.**
- **W4 scope-only planning brief** (`0a9b15d`, CI green run `30963876549`) —
  `HANDOFF_TO_OPUS_W4_BRIEF.md` authored for the TwinCAT round-trip serializer.
- **The third push** — `7e09e44` (CI green run `30964322680`) — a push the
  record had omitted until now; disclosed explicitly here. This is also a push
  the block's own "an evidence-file append that merely records a push's own CI
  result rides the next push" rule says should not have been spent as its own
  push.
- **W3R-E** (this block) — outline §4 W3-R row corrected to state the true
  closure point (W3R-D, not W3R-C) and disclose the third push; this CHANGELOG
  record added; evidence file
  `docs/verification/evidence/m2-w3r-e-record-reconciliation.txt` written from
  commands re-executed in this session.

### Milestone 2 Wave 3 (ST core — S2-2/S2-3/S2-4 delivered, golden fixtures, criteria 6 and 2 (W3 portion) green)

- **`.gitattributes` added** (W3-A, `47dc319`): byte-exact protection (`-text`)
  for `testdata/**`, `*.TcPOU`, `*.TcDUT`, `*.TcGVL`, `*.exp`. The byte-anchored
  TwinCAT line map and raw-byte `content_hash` require identical bytes on both
  `ubuntu-latest` and `windows-latest` CI runners; without this, a CRLF
  fixture would silently diverge per-OS. Six golden fixtures added under
  `testdata/st/` and `testdata/malformed/` (`FB_Pump.TcPOU`,
  `GVL_Constants.TcGVL`, `Pragmas_DirectAddress.TcPOU`, `Sample.st`,
  `Truncated.TcPOU`, `Unbalanced.st`), authored before any implementation so
  expected values trace to the fixture, not the code.
- **Shared degradation ladder delivered** (S2-4, W3-B, `19f92cb`):
  `backend/app/parsers/degradation.py` — `LadderTracker` (monotonically
  non-increasing fidelity: `structured → regex_chunk → chunk_index`),
  `TextChunk`/`chunk_text` (deterministic, non-overlapping, line-bounded
  rung-3 chunker), and the new `WARN_ENCODING_REPLACED` code. Frozen surface
  inherited unchanged by W6.
- **TwinCAT unwrap + byte-anchored line map delivered** (S2-3, W3-C,
  `0d61401`, **pushed — CI green, run `30923343356`, all 4 jobs success**):
  `backend/app/parsers/twincat_unwrap.py` — encoding ladder
  (`utf-8-sig → cp1252 → lossy utf-8`), two-pass XML extraction populating the
  frozen `LineMap`/`LineMapBlock` structures, `member_path` derivation
  (including the mandatory `.Get`/`.Set` suffix for property accessors), new
  `WARN_XML_MALFORMED`/`WARN_XML_NO_BLOCKS` codes. The wave's line-map unit
  proof (`extracted→original` resolution on `FB_Pump.TcPOU`) is machine-
  captured in `docs/verification/evidence/m2-w3-st-core.txt`.
- **ST parser v1 delivered** (S2-2, W3-D, `8d6917b`):
  `backend/app/parsers/st_parser.py` — full `StructuredTextParser`
  implementation (`name="st"`, `version="1.0.0"`), all `VAR*` sections,
  arrays/structs/enums, all five control constructs, the five standard FB
  instances, project derivation (`*.plcproj`/`*.tsproj`/parent-dir fallback),
  case-insensitive matching with source-casing preserved on `GraphNode.name`,
  new `WARN_ST_UNBALANCED_BLOCK`/`WARN_PARSE_INTERNAL_ERROR` codes. **Emits
  `declares` edges only this wave** (Decision W3-D1) — call/read/write
  references are recorded as structured `attrs` entries
  (`calls`/`reads`/`writes`/`direct_addresses`/`pragmas`/`std_fb_instances`)
  for W5's builder (S2-8) to resolve into real edges. Tolerated constructs
  (pragmas, direct addresses, pointer derefs) produce zero warnings and zero
  stage drop (Decision W3-D2). 21 tests + 6 golden JSON fixtures added.
- **Decision `0012` recorded** (W3-E): `docs/decisions/0012-st-core-parse-model.md`
  — all 5 new `WARN_*` codes, the `NodeKind` mapping table, Decisions W3-D1
  and W3-D2 (both user-approved 2026-08-04), the project-derivation rule, the
  encoding ladder, parser identity/version semantics, and the `.gitattributes`
  byte-fidelity rationale.
- **Criteria evidence landed** (W3-E): `m2-criterion-6-ladder.txt` (criterion 6
  — pragma/direct-address fixture survives the fallback ladder without loss,
  green) and `m2-criterion-2-degradation.txt` (criterion 2, **W3 portion
  only** — malformed/unbalanced ST fixtures degrade gracefully, warn, never
  raise; W6 appends the standard-language portion under its own authority).
  Wave-level aggregate evidence in `m2-w3-st-core.txt` (per-block SHAs, mypy
  57→57→58→59→60, pytest 191→191→203→232→253, A5 ground-truth table, the
  full line-map unit proof, push #1's CI record).
- **`191 passed` floor never breached**; pytest count rose to 253 passed
  across the wave. mypy held at the plan's pre-measured expectation at every
  commit (57→57→58→59→60 source files), ruff stayed clean throughout. No
  frozen contract (`base.py`, `line_map.py`, `graph/models.py`,
  `graph/schema.py`, `contracts/**`) or existing real test was touched.

### Milestone 2 Wave 2 (toolchain residue + scaffold blitz — DEF-16/DEF-17 closure, H2/H4-residue/H5 delivered)

- **DEF-16 closed early** (`mypy.ini`, `backend/pyproject.toml`): consolidated
  to a single authoritative mypy config at the repository root, ahead of its
  original §3-sweep slot — moved up because W2 writes twelve new modules
  against the type-check surface, and changing that surface afterwards would
  mean revisiting all twelve. `mypy.ini` now carries `python_version = 3.11`,
  `explicit_package_bases = True`, `namespace_packages = True`, and a
  `[mypy-jsonschema.*]` override (jsonschema 4.21.1 ships no `py.typed`
  marker); `[tool.mypy]`/`[[tool.mypy.overrides]]` removed from
  `backend/pyproject.toml`, replaced with a one-line pointer comment. The fix
  is config consolidation, not merely deleting the shadow — mypy discovers
  config only in the current directory and there is no root `pyproject.toml`,
  so deletion alone would have silently restored full defaults.
- **DEF-17 closed / DEF-17b opened** (`backend/requirements-runtime.txt`,
  `.lock`): the runtime/shipping lane had stale `tree-sitter==0.20.4` with no
  grammar wheels while the dev/test lane (DEF-10) was already correct — if
  shipped, the frozen backend would carry the pre-0.21 API with zero grammars
  present: green in CI, `ImportError` in the installed product. Closed by
  raising to `0.26.0` and adding `tree-sitter-cpp==0.23.4`,
  `tree-sitter-c-sharp==0.23.5`, `tree-sitter-sql==0.3.11`, proven by a live
  `Language()` construction + parse for all three grammars plus a clean
  `sqlite_vec` import inside a throwaway venv built from the regenerated
  `requirements-runtime.lock` — closed by the shipping-lane import proof, not
  resolver success alone. **DEF-17b opened, due W6:** nothing imports a
  grammar yet, so today's frozen PyInstaller bundle is unchanged; when W6
  lands the first `import tree_sitter_cpp`, `installer/build_backend.py` needs
  its hidden-import/binary-collection pass and an import proof executed
  against the frozen bundle rather than a venv.
- **Twelve scaffold modules delivered** (H2 residue): five carry the frozen
  `Parser` protocol surface, each member raising `NotImplementedError` naming
  its implementing wave/deliverable — `backend/app/parsers/st_parser.py`,
  `quickscript_parser.py`, `cpp_parser.py`, `csharp_parser.py`,
  `sql_parser.py`. Seven are docstring-only, because their public APIs are not
  frozen yet — `backend/app/parsers/twincat_unwrap.py`, `degradation.py`,
  `backend/app/graph/builder.py`, `identity.py`, `pagerank.py`,
  `incremental.py`, `network_exchange.py`.
- **`THIRD-PARTY-NOTICES` entry 6 expanded** (H5): now covers `tree-sitter`
  0.26.0 plus the three grammar wheels (`tree-sitter-cpp` 0.23.4,
  `tree-sitter-c-sharp` 0.23.5, `tree-sitter-sql` 0.3.11 — all MIT License),
  noting they ship as prebuilt abi3 wheels because blueprint §6 forbids
  compiling a grammar at runtime. Entries 7–15 left unrenumbered.
- **Evidence template added** (`docs/verification/EVIDENCE_TEMPLATE.md`, H7
  recast): a reusable evidence-file skeleton kept outside
  `docs/verification/evidence/` specifically so no placeholder identifier
  (PID, hash, count, timestamp, run id) ever risks being read as a real
  archived result. The D4/D5 record-formatting half of H7 is deferred to
  W8/W9, since that content does not exist until Opus authors it.
- **H3 cut from the Tier-1 lane**: deciding what a test must assert is design,
  not transcription; the "what must be proven" list moves into each
  implementing wave's Sonnet plan. **H6 moved to W8**, immediately after O4,
  since the D4 canvas architecture is not authored until then.
- Evidence archived: `docs/verification/evidence/m2-w2a-toolchain-residue.txt`,
  `m2-w2-scaffold.txt`.

### Milestone 2 Wave 1 Block C (contract freeze — O1 + O2)

- **Nothing in this block is a feature.** It freezes contracts and interfaces
  and pauses for user sign-off per blueprint §15. `GraphStore`'s methods raise
  `NotImplementedError("implemented at W5, S2-7")`; every `JobExecutor` method
  raises `NotImplementedError("implemented at W1-E, S2-1")`; no concrete
  parser exists and nothing imports `tree_sitter`. **Not implemented here:**
  the store, any parser, the TwinCAT unwrap, the round-trip serializer, the
  executor's runtime, the `jobs.db` migration's *application*, and the FastAPI
  lifespan wiring.
- **Graph models frozen** (`backend/app/graph/models.py`): `GraphNode`,
  `GraphEdge`, `Span`, `EvidenceRef`, `NetworkDetails` and five `StrEnum`s
  mirroring `contracts/schemas/GraphNode.schema.json` and
  `GraphEdge.schema.json`. Adds the invariant the schemas cannot express —
  `network_details` present **if and only if** `kind == network_exchange` —
  plus a pure, deterministic `derive_node_id()` (SHA-256 over domain, kind,
  project, separator-normalized file and dotted member path; no `hash()`, no
  `uuid`, no clock) with a **per-domain case-folding policy**: `plc`, `sql`
  and `hmi` fold, `app` (C#/C++) does not. `CONFIDENCE_EXACT/NORMALIZED/ALIAS`
  = 1.0/0.8/0.6 now have exactly one definition in the repository.
- **Parity test, schema-driven** (`backend/tests/graph/test_models_contract_parity.py`):
  field names, `required` arrays and every `enum` are compared against the
  JSON Schemas in both directions, instances round-trip through `jsonschema`,
  bounds and `extra="forbid"` are exercised, and node-id determinism plus the
  case-folding policy are asserted. Editing a schema without the model now
  fails a test. Two deliberate stricter-producer asymmetries (`EvidenceRef`
  forbidding extras, `NetworkDetails` requiring all three fields) are encoded
  explicitly rather than left to drift.
- **TwinCAT line map frozen** (`backend/app/parsers/line_map.py`): per-member,
  per-block (`declaration`/`implementation`) entries with extracted↔container
  line mapping, a first-line column offset, the container's hash, and — the
  consequential part — **byte anchoring** (`container_start_byte`,
  `container_end_byte`, ordered and non-overlapping) plus the observed
  `line_ending` and whether the text was CDATA-wrapped. Rationale: W4's
  byte-faithful rewrap cannot be expressed by a line-number-only map, and
  discovering that at W4 would force a redesign after W3's unwrap and W5's
  persisted maps already depended on the shape. Resolution **raises
  `LineMapResolutionError` instead of clamping** — a clamped resolve is a
  wrong jump target that looks like a working feature.
- **Parser contract frozen** (`backend/app/parsers/base.py`): the three-rung
  degradation ladder (`structured` → `regex_chunk` → `chunk_index`, no fourth
  rung), `ParserWarning` with validated stable `WARN_*` codes, `ParserResult`
  carrying `content_hash` (**SHA-256 over raw bytes**, so a line-ending change
  invalidates the index) **and** the parser name + version (because when a
  parser improves, unchanged files must be re-parsed), and a
  `runtime_checkable` `Parser` protocol whose documented contract is that
  **`parse` never raises on malformed input**.
- **Graph DDL frozen** (`backend/app/graph/schema.py`): a dedicated `graph.db`
  in the `resolve_data_dir()` data directory — deliberately **separate from
  `jobs.db`, with `ATTACH` forbidden** because SQLite transactions are not
  atomic across attached databases. Tables `schema_meta`, `files`, `nodes`,
  `edges`, `aliases`, `node_scores`, `ingest_warnings`, `node_vectors`; nine
  indices each mapped to the query it serves in `INDEX_PURPOSE`; persistent
  `journal_mode=WAL` plus the per-connection set (`foreign_keys=ON` —
  otherwise every cascade is inert — `busy_timeout`, `synchronous=NORMAL`);
  `GRAPH_SCHEMA_VERSION = 1` with §12's **rebuild-by-default** mismatch policy.
- **D5 confirmed on live evidence, not asserted.**
  `backend/tests/graph/test_schema_ddl.py` applies the DDL to a real temporary
  database and asserts WAL is in force, the version stamp, that
  `foreign_keys` actually rejects a dangling edge and cascades a delete, the
  `confidence` and `network_*` CHECKs, natural-key upsert, index existence,
  and — strictly, not as a skip — that `sqlite_vec` loads, `vec0` accepts a
  dimension-bound table and KNN returns (`vec_version v0.1.1`, SQLite
  3.50.4). The vector table is **not** in the static schema: `vec0` fixes its
  dimension at creation and no embedding model is chosen before M3, so it is
  created lazily and a dimension change is a rebuild. M2 may ship with it
  never created.
- **Job queue & executor v1 designed** (`backend/app/executor.py`,
  discharging decision 0007): the frozen `queued → running →
  succeeded|failed|cancelled` transition table (plus `running → queued` for
  crash recovery), write-class/read-class job classes so only the ingest/index
  class serializes, lease owner/expiry/renewal with startup reclamation and a
  bounded attempt count, a task registry that is the only entrance to the
  queue, six stable `ERR_JOB_*` codes (the two that ship are preserved
  verbatim), and the **additive** `ALTER TABLE jobs ADD COLUMN` delta with its
  own `jobs.db` version stamp. **`cancelled` is frozen to mean work actually
  stopped**, not that a flag was written — closing the gap 0007 recorded.
- **Decision records added:**
  `docs/decisions/0010-graph-and-parser-contract-freeze.md` (O1 in full) and
  `0011-job-queue-and-executor-v1-design.md` (O2, explicitly design-only).
  Outline §1.3, §3.1, §3.3, §4, §6 and §7.5 amended: H2/H3 scope reduced so
  the W2 scaffold blitz cannot overwrite frozen files, and outline assumption
  **(f)** (chars/3.5 preview heuristic) **discharged**.
- **DEF-16 recorded, not fixed:** root `mypy.ini` shadows
  `backend/pyproject.toml`'s `[tool.mypy]`, so `python_version`,
  `explicit_package_bases`, `mypy_path` and `namespace_packages` are inert and
  both gates type-check with mypy defaults. Routed to the §3 conformance
  sweep; changing the type-check surface underneath the files being frozen was
  the wrong order of operations.
- **Deferred deliberately:** the HTTP request/response envelopes for
  `/graph/query`, `/graph/subgraph`, `/context/preview` and `/ingest`, with
  the `contracts/openapi.json` expansion, move to the §3 conformance sweep
  with a hard **must-land-before-W7** constraint. The four shipped JSON
  Schemas, `contracts/openapi.json`, `jobs.py`, `main.py`, the route modules
  and `ci.yml` are untouched by this block.

### Milestone 2 Wave 1 Block E (job queue & executor v1 implementation — S2-1)
- **The queue is real.** Every `JobExecutor` method that raised
  `NotImplementedError` at W1-C now has a body, implemented exactly against
  the frozen interface and decision `0011` — no method signature, state,
  error code, or queue column changed. `migrate()` applies the additive
  `jobs.db` delta idempotently (guarded by `PRAGMA table_info`, not by
  catching `OperationalError`); `submit()` validates the task name and
  payload before any row is written; `lease_next()` claims the oldest
  eligible row under the write/read admission limits; `run()` builds a
  concrete `JobContext`, renews the lease while the handler executes, and
  routes `JobCancelled` / `LeaseLost` / `ExecutorError` / any other exception
  to their frozen dispositions; `request_cancel()` cancels immediately from
  `queued` and sets the cooperative flag from `running`; `reclaim_expired_leases()`
  runs once at `start()` and returns crashed work to `queued` or fails it at
  `MAX_ATTEMPTS`.
- **Three narrowly-scoped additive exceptions, and nowhere else.**
  **Exception A** (`backend/app/jobs.py`): `create_job_async` gained
  keyword-only `task_name` and `payload` parameters, both defaulting to
  `None`; when `task_name is None` the emitted SQL is byte-identical to
  before, so all six existing call sites are unaffected, and `_init_db()`
  was not touched. **Exception B** (`backend/app/main.py`): an
  `asynccontextmanager` lifespan now starts and stops the executor around
  the FastAPI ASGI lifecycle; no route registration changed and no
  production task is registered — the registry is empty at runtime, by
  design, until W7. **Exception C** (`backend/app/executor.py`): a
  keyword-only `store: JobStore | None = None` constructor parameter (lets
  every test run against an isolated temporary `jobs.db`), and two module
  constants, `WORKER_POLL_INTERVAL_SECONDS` and `STOP_DRAIN_TIMEOUT_SECONDS`.
- **The dummy-path invariant held throughout.** `lease_next`'s candidate
  scan carries `state = 'queued' AND task_name IS NOT NULL` from its first
  line, so every job the six shipped routes create is structurally
  invisible to the worker loop — skipped, never leased, never failed.
  `POST /jobs/{id}/cancel` still writes `state="cancelled"` directly for
  the route-simulated dummy job, unchanged. No `ingest` handler is
  registered anywhere in this block; `backend/app/routes/**` was read for
  confirmation and not modified.
- **Exit-gate evidence, four new test modules.**
  `backend/tests/test_executor_queue.py` proves one-at-a-time write-class
  lease (non-overlapping intervals), read-class/write-class parallelism,
  a configurable read-concurrency cap, and real cancellation — the work's
  own counter stops short of completion **and** the row reads `cancelled`,
  including when a handler catches `JobCancelled` and re-raises, and that
  cancelling a `queued` job never starts its handler at all.
  `backend/tests/test_executor_recovery.py` proves migration adds exactly
  the six frozen columns and stamps version 1, a second `migrate()` call is
  a no-op, an unrecognised stamp triggers a rebuild that empties the table,
  an expired lease returns to `queued` with `attempt` incremented, exhausted
  attempts fail with `ERR_JOB_ATTEMPTS_EXHAUSTED`, a still-valid lease is
  left untouched, a lease lost mid-run is detected at `checkpoint()`, and a
  terminal row rejects `request_cancel` with `ERR_JOB_TERMINAL` while
  remaining byte-for-byte unchanged. `backend/tests/test_executor_lifespan.py`
  proves the ASGI lifespan (via the `with TestClient(app) as client:` form,
  the only form that actually runs it) starts and cleanly stops the
  executor's worker task. `backend/tests/test_executor_contract.py` (W1-C,
  unchanged) stays green throughout.
- **Decision `0011` flipped from design-only to implemented at W1-E**, with
  an *Implementation notes* section recording the three exceptions and the
  dummy-path invariant. W1's second and final exit condition is satisfied:
  the executor implementation is real, tested, and green alongside the
  174 W1-C tests.

### Milestone 2 Wave 1 Block G (toolchain & supply-chain hardening)

- **Pre-flight gate rewritten** (`scripts/preflight.ps1`, DEF-09/DEF-13): creates
  and uses a repo-local `.venv` (`uv venv --python 3.11`), asserts the resolved
  interpreter reports `3.11.x`, and installs via `--require-hashes -r
  backend/requirements.lock` — it never falls through to a bare `python` on
  `PATH`. This was necessary: the bare `python` on the dev machine resolved to
  Anaconda 3.12.7, seven package versions drifted from the CI-pinned set, with
  `sqlite_vec`/`tree_sitter` both absent (`ModuleNotFoundError`), while five
  consecutive Wave-0 local runs reported `ALL PRE-FLIGHT GATES PASSED
  SUCCESSFULLY!` regardless. Also adds the `dotnet format --verify-no-changes`
  gate §11 requires, adds `-p:RestoreLockedMode=true` to the local `dotnet
  test` gate (matching `dotnet build`), and initializes `$LASTEXITCODE = 0`
  before the first gate. New `docs/dev-environment.md` records the rationale
  and the exact lock-regeneration commands.
- **DEF-15 (new):** discovered mid-fix that `scripts/preflight.ps1` was still
  git-tracked as `Scripts/preflight.ps1` (capital S) — `core.ignorecase=true`
  had masked the fact that the directory's lowercase-on-disk casing had never
  actually been committed as a rename. Fixed via `git rm --cached` +
  `git add`, recorded by git as a 100%-similarity rename. This is what makes
  DEF-13's "the directory was renamed" premise actually true at the git level.
- **`global.json` added** (U4): pins the .NET SDK to the installed `8.0.423`
  feature band, `rollForward: latestPatch`. CI's `setup-dotnet` steps now read
  `global-json-file: global.json` instead of a hardcoded `dotnet-version:
  '8.0.x'` — one file governs both sides. DEF-11 (only SDK `10.0.301` was
  present locally) closes; downgraded from an integrity breach to SDK-band
  drift once the pre-remediation baseline (`m2-w1-dotnet-baseline.txt`) showed
  `Microsoft.WindowsDesktop.App 8.0.14` was already installed with no
  environment override and no `global.json` — so Wave 0's `dotnet test` ran on
  the genuine .NET 8 runtime throughout; the .NET evidence lane was never
  compromised.
- **`tree-sitter` grammar set fixed** (DEF-10): `tree-sitter` raised from
  `0.20.4` (pre-0.21 API, accepted only a locally-compiled shared library path
  — runtime compilation §6 forbids) to `0.26.0`, with `tree-sitter-cpp==0.23.4`,
  `tree-sitter-c-sharp==0.23.5`, `tree-sitter-sql==0.3.11` added. Closed by a
  live import proof (`Language()` constructed and a trivial snippet parsed
  successfully for all three grammars, `sqlite_vec` imported cleanly) inside
  the regenerated `.venv`, not by resolver success alone. Consumes outline
  §3.3's H4 — grammar pinning required an API-compatibility decision, not
  Tier-1 transcription.
- **Self-contained `win-x64` C# deployment** (decision 0009, D9):
  `AutomationAI.csproj` sets `RuntimeIdentifier=win-x64`,
  `SelfContained=true`, `PublishSingleFile=false`, `PublishTrimmed=false`
  (unsupported for WPF), `PublishReadyToRun=false` (revisited at M5).
  `AutomationAI.Tests.csproj` gets the RID with `SelfContained=false`
  explicit. Both `packages.lock.json` files regenerated via the mandatory
  ordering (unlocked restore → regenerate → locked-mode build) to avoid a
  `RestoreLockedMode` failure unrelated to the actual change. `ci.yml`'s
  installer job now runs `dotnet publish` for the app project after the
  existing build step; `installer.iss`'s frontend `Source:` line and
  `generate_manifest.py`'s `frontend=` argument both updated to the verified
  publish path (`.../win-x64/publish`). The manifest tooling's scaling
  constraint is discharged, not assumed: `generate_manifest.py` walks
  `rglob("*")` and hashes every file automatically.
- **D1 amended** (decision 0009): WPF affirmed; runtime stays
  `net8.0-windows` through M4; the `net10.0-windows` TFM bump is booked to M5,
  driven by the .NET 8 EOL date of **2026-11-10**. OS compatibility is
  explicitly not part of this justification.
- **CI parity** (`ci.yml`): `requirements-runtime.lock`/`requirements-build.lock`
  now installed with `--require-hashes` on all three jobs that had unhashed
  installs (DEF-06 main half closed; `pip` itself, pinned to exact `26.2`, is
  still installed without a hash — named residual, not closed). `dotnet test`
  now carries `-p:RestoreLockedMode=true` (DEF-07 closed). `choco install
  innosetup` pinned to `--version=6.7.1`, with an explicit `ISCC.exe`
  existence assertion before invocation (DEF-08 unpinned half closed;
  unchecksummed provenance remains open as `DEF-08-residual`, routed to M5
  alongside the two-rebuild reproducibility comparison). All ten SHA-pinned
  `uses:` references verified unchanged (10/10 before and after).
- **DEF-12 and DEF-14 rehomed**, not fixed this wave: zero `ERR_`/
  `ErrorEnvelope` references anywhere in `frontend/` (§3's error-code mapping
  is unimplemented), and zero references to any §5 core object
  (`ContextBundle`, `GraphNode`, etc.) anywhere in `frontend/` (no generated
  OpenAPI client exists, contrary to §3). Both routed to a dedicated §3
  conformance sweep before W9.
- Evidence archived: `docs/verification/evidence/m2-w1-dotnet-baseline.txt`
  (pre-remediation `.NET` baseline), `m2-w1-preflight-baseline.txt`
  (retroactive non-gating capture of the new gate against the otherwise-
  unmodified tree), `m2-w1-toolchain.txt` (full Step 9 gate + CI evidence).

### Milestone 2 Wave 0 (carry-ins)
- SHA-pinned all ten GitHub Actions references in `.github/workflows/ci.yml`
  (`actions/checkout@v7.0.1`, `actions/setup-python@v7.0.0`,
  `actions/setup-dotnet@v6.0.0`, `actions/upload-artifact@v7.0.1`), each with a
  version comment. SHA-pinning closes the GitHub Actions input; it does not
  close the dependency-pinning story for the whole pipeline. `pip install
  --require-hashes -r backend/requirements.lock` covers the backend gate job
  only; the frontend and installer jobs install `requirements-runtime.txt` /
  `requirements-build.txt` with exact `==` pins but no hashes and wholly
  unconstrained transitive trees; Inno Setup is installed unpinned — recorded
  below as DEF-06, DEF-07, DEF-08 for Wave 1. What the pins do guarantee: every
  evidence-cited CI run stays reproducible under decision 0006's
  SHA-resolvability principle.
- Added `.github/dependabot.yml`: monthly batched `github-actions` updates
  (one grouped PR per month via the `actions-all` group, not four separate
  PRs).
- Recorded decision `0008-build-model-roster.md` (transcribed from
  `MILESTONE_2_MASTER_OUTLINE.md` §2/§2.1/§2.2): the three-lane Frontier
  (Opus 5) / Architect (Sonnet 5) / Scaffold (Haiku 4.5) roster and the S1/S2/S3
  stage and escalation-ladder configuration under blueprint §15.1.
- De-duplicated Act-mode governance: `.agents/skills/act_mode/SKILL.md` is now
  a non-normative pointer to the global Cline rules files and carries no rules
  of its own (it previously held a drifted duplicate of the fail-fast retry
  budget and handoff structure). `MILESTONE_2_MASTER_OUTLINE.md` §7.2 now cites
  `Cline_Rules_Act_Mode_Architect.md` §4 (including the Hardware & UI Evidence
  Exception) as the single authority, and a new §7.8 codifies that
  hardware-gated/UI-observed evidence status is conferred by the plan (never
  self-declared) and requires every exportable artifact to be enumerated by
  filename and SHA-256 — binding on the outstanding M1 Bit9 session and on M2
  acceptance criteria 3 and 5.
- F-22f closure: `.git/hooks/pre-push.suspicious-docx.bak` origin established
  as a Word-saved copy of the repository's `pre-push` shell hook (OOXML,
  authored 2026-07-29T18:46Z by Vincent Ritola in Microsoft Office Word, body
  text verbatim the hook's `#!/bin/sh` / `preflight.ps1` / `exit 1` content) —
  inert (git never executes a `.bak`), untracked, zero references in
  `docs/verification/`. Deleted by the user (U3).
- Defects recorded for Wave 1 governance pass (not fixed this wave, per the
  `run:`-body-edit restriction on W0-1):
  - **DEF-06** — `requirements-runtime.txt` (frontend + installer jobs) and
    `requirements-build.txt` (installer job) are installed without
    `--require-hashes`; both carry `==` pins but no hashes, so their transitive
    dependency trees are unconstrained. `python -m pip install --upgrade pip`
    also floats unpinned in the same two jobs.
  - **DEF-07** — `dotnet test frontend/AutomationAI.sln --configuration
    Release` omits `-p:RestoreLockedMode=true`, so its implicit restore is not
    locked-mode, unlike both `dotnet build` steps in the same workflow.
  - **DEF-08** — `choco install innosetup --no-progress -y` is unpinned and
    unchecksummed while `ISCC.exe` is hardcoded to `C:\Program Files (x86)\Inno
    Setup 6\`; a 7.x package would break the build outright, and a 6.x bump
    would silently change installer bytes. Flagged against M5's two-rebuild
    reproducibility comparison as well as Wave 1.

### Milestone 1 remediation pass (Fable audit response)

- Removed the vendored AGPL-3.0 RepoWise reference tree (`repowise-main/`, 3,314
  tracked files) from the working tree and git index in a forward-only commit;
  git history is deliberately preserved, not rewritten, to protect the M1
  evidence trail's commit-SHA citations. See `docs/decisions/0006-clean-room-protocol.md`.
- Backend auth (`backend/app/auth.py`) now fails closed: an unset or empty
  session token refuses every protected endpoint (`ERR_NO_SESSION_TOKEN`)
  instead of silently allowing unauthenticated access; a new explicit
  `AUTOMATIONAI_DEV_NO_AUTH=1` opt-in is required for local dev bypass and
  logs a warning. Wrong-token rejections now return real ErrorEnvelope bodies.
- Single-sourced the IPC contract version (`backend/app/version.py`,
  `API_VERSION`), replacing a drifted `0.1.0`/`1.0.0` split between the
  FastAPI app and the bootstrap handshake.
- `backend/app/bootstrap.py` now sets `SO_EXCLUSIVEADDRUSE` on Windows
  (previously `SO_REUSEADDR` on all platforms), preventing local port
  hijacking under the auth boundary. POSIX behavior unchanged.
- Fixed the SQLite jobs database landing inside the hash-manifested install
  payload (`backend/app/jobs.py`): the data directory is now resolved via
  `AUTOMATIONAI_DATA_DIR` or a per-user default outside the install tree, and
  `JobStore` no longer touches disk at construction time.
- Job cancellation now rejects an already-terminal job with 409
  `ERR_JOB_TERMINAL` instead of silently overwriting job history; background
  job tasks are now referenced in a registry so they cannot be
  garbage-collected mid-flight.
- The unhandled-exception handler no longer echoes raw exception detail into
  500 response bodies; the detail is logged under the correlation id instead.
- `/settings` now returns a contract-declared `{api_version, settings}` shape
  instead of an ad-hoc stub; added contract tests for `/context/preview`,
  `/graph/query`, `/graph/subgraph`, and `/settings`.
- Corrected the `MockLLM` docstring, which claimed record/replay and fixture
  support that does not exist; added the previously-missing `backend/prompts/`
  directory required by the blueprint's §13 layout.
- Installer hardening: removed the admin-mode override
  (`PrivilegesRequiredOverridesAllowed`), added `ArchitecturesInstallIn64BitMode`.
- CI: backend gate now runs on an `ubuntu-latest`/`windows-latest` matrix
  (proving the new Windows socket option in CI); frontend gate adds
  `dotnet format --verify-no-changes`; the installer job's previously-unpinned
  PyInstaller install is now pinned via `backend/requirements-build.txt`.
- Both frontend `.csproj` files now generate and commit `packages.lock.json`
  via `RestorePackagesWithLockFile`; `backend/pyproject.toml`'s dependency
  ranges now match the exact pins in `backend/requirements.txt`.
- Rewrote `THIRD-PARTY-NOTICES` from a three-entry template to the actual
  shipped dependency set, with explicit copyleft flags.
- Added `docs/decisions/0005-accepted-m1-deviations.md` (ratifying the
  `app-v<semver>` folder prefix, the `PORT` env var, and the unauthenticated
  `/health` exception) and `docs/verification/m1-remediation-status.md` (the
  `D`->`DEF` defect-ledger identifier mapping and closure record for DEF-03
  and DEF-05, without editing the preserved evidence checklist).

### Milestone 1 closure pass (supervisor lifecycle, job writes, lockfiles)

- **DEF-01 closed.** `App.OnStartup` no longer swallows startup failures in a
  bare `catch { }`. The window is shown immediately, backend startup is
  awaited, and every failure path publishes a `Failed` connection status
  carrying a user-facing message, the frontend log file path, and Retry/Exit
  affordances.
- **DEF-02 closed.** `BackendSupervisor.StartAsync(CancellationToken)` replaces
  the blocking `Start()`; the handshake read and health poll are awaited and
  there is no `.GetAwaiter().GetResult()` anywhere in the supervisor. Proven by
  a dispatcher-latency test that drives startup from a single-threaded pumping
  `SynchronizationContext` and asserts the longest gap between pumped messages
  stays under 250 ms while the real backend launches.
- Both backend pipes are now drained (`BeginErrorReadLine` from process start,
  a background stdout reader after the handshake line), so a full OS pipe
  buffer can no longer block the backend mid-write and be misread as a hang.
- `JobObject.AddProcess` returning false is now fatal: the just-spawned child
  is killed and an exception carrying `Marshal.GetLastWin32Error()` is thrown,
  rather than the return value being discarded and `KILL_ON_JOB_CLOSE` being
  silently lost. `Native/JobObject.cs` itself is unchanged.
- The supervisor now watches for unexpected backend exit and restarts with
  bounded backoff (5 attempts, 250 ms doubling to 4 s), issuing a fresh session
  token and handshake and rebuilding the IPC client on each attempt, then
  landing in a terminal `Failed` state instead of looping forever.
- Added a graceful-then-kill `StopAsync`: `POST /shutdown` with a ~3 s deadline,
  then `Kill(entireProcessTree: true)`, then wait. The Win32 Job Object remains
  the backstop, never the primary termination mechanism.
- The supervisor now sets `AUTOMATIONAI_DATA_DIR` explicitly in the backend's
  environment rather than relying on the backend's own fallback, completing the
  DEF-05 fix at the launch site.
- Added `POST /shutdown` (behind the same bearer-token dependency as every
  other protected route, 202 + graceful uvicorn shutdown via
  `server.should_exit`, never `os._exit`), declared in `contracts/openapi.json`
  with the standard 401 `ErrorEnvelope` and covered by
  `backend/tests/test_shutdown.py`.
- Added `Services/BackendLog.cs` (thread-safe rotating frontend log under
  `%LOCALAPPDATA%\AutomationAI\logs`, 5 MB x 3, lifecycle events and drained
  backend stderr only -- never source content) and `Services/ConnectionState.cs`
  plus `ViewModels/ConnectionStatusViewModel.cs`.
- The shell's hardcoded "AutomationAI Ready" status text is replaced by a
  binding to the live connection state, with a failure banner exposing the
  message, the log path, and Retry/Exit; `MainWindow` now receives its view
  model from `App` instead of constructing one blind.
- Added `frontend/AutomationAI.Tests/BackendSupervisorLifecycleTests.cs`
  (dispatcher-latency, external-kill restart under a new pid, unlaunchable-
  backend failure path, graceful shutdown, and kill fallback). The existing
  criterion-6 reap assertion in `BackendIntegrationTests` is preserved and
  passing; both real-backend suites share a non-parallel xUnit collection
  because they contend for the same named Job Object.
- `/ingest`, `/generate`, `/verify`, `/repair`, and `/sitl/run` now `await
  job_store.create_job_async(...)` instead of calling the synchronous
  `create_job` from inside async handlers, so every job write takes the same
  writer lock `/jobs/dummy` already used. Added
  `docs/decisions/0007-job-queue-deferral.md` recording that the true
  single-writer job queue/executor is deliberately deferred to Milestone 2.
- Added `backend/requirements.lock`, a fully-transitive hash-locked file
  generated with `uv pip compile backend/requirements.txt --generate-hashes
  --universal --python-version 3.11`; the backend CI gate installs from it with
  `pip install --require-hashes`. `backend/requirements.txt` remains the
  human-facing pin list and now carries the regeneration command.
- CI: both frontend build steps now pass `-p:RestoreLockedMode=true` against
  the committed `packages.lock.json` files.

### Validation


- Ran the Tier 1 handoff gate directly on the dev machine and confirmed it is green: ruff check backend reports zero findings, mypy backend reports success across 22 source files, pytest backend/tests passes 9 of 9, dotnet build and dotnet test on frontend/AutomationAI.sln succeed with 8 of 8 xUnit tests passing.
- Confirmed the repository is git tracked and pushed to origin main, working tree clean.
- Confirmed BLUEPRINT_V2_4.md has not been modified by any prior work.
- Rewrote docs/verification/m1-tier2-checklist.md to separate Implemented status from actually Demonstrated status per acceptance criterion, since several criteria had been marked complete without ever being executed.
- Produced HANDOFF_M1_TO_SONNET.md, a prioritized punch list of remaining Milestone 1 work for the Architect tier: installer packaging pipeline, contract fidelity between openapi.json and the JSON Schemas, a real end to end IPC integration test, an automated occupied-port drill, a UI thread blocking fix in BackendSupervisor startup, and a bare catch block fix in App.xaml.cs.
- Added docs/decisions/0004-client-generation.md recording the approved decision to defer OpenAPI-to-C# client code generation to Milestone 2.
- Confirmed Authenticode signing, dependency lockfile reproducibility checks, and THIRD-PARTY-NOTICES license review remain correctly scoped to Milestone 5 per the blueprint and are not pulled forward.

### Fixed
- Pinned anyio==4.13.0 explicitly in backend/requirements.txt; it was previously only a transitive dependency of the async test suite.
- Wired contracts/openapi.json to all ten JSON Schema files in contracts/schemas via $ref, and added the previously-missing POST /jobs/dummy path.
- Fixed a real mypy configuration-discovery gap: mypy backend, run from the repository root, never actually read backend/pyproject.toml's [tool.mypy] settings, since there was no root-level config file for mypy to discover and its config search does not descend into subdirectories. Added a root-level mypy.ini to close this.
- Fixed a real race condition in backend/tests/test_bootstrap_port.py: the bootstrap handshake line is printed before uvicorn.Server.run() actually begins listen()-ing on the socket, which raced and failed as Connection Refused on the Linux CI runner. Added a bounded retry poll on the client side, matching the pattern BackendSupervisor.cs already uses, without touching backend/app/bootstrap.py.
- Added the missing SubmitDummyJobAsync method to frontend/AutomationAI/Services/IpcClient.cs and an optional workingDirectory parameter to BackendSupervisor.Start(), fixing a real ModuleNotFoundError that occurred when the backend was spawned from a test-runner working directory instead of the repository root.

### Added
- backend/tests/test_contracts.py: validates live Job and ErrorEnvelope API responses against their JSON Schemas using jsonschema.validate, and asserts all ten schema files parse as valid JSON.
- backend/tests/test_bootstrap_port.py: proves criterion 5 (dynamic ephemeral port allocation never collides with an occupied port) at both the unit level and via a real spawned backend subprocess.
- frontend/AutomationAI.Tests/BackendIntegrationTests.cs: spawns the real Python backend as a subprocess, proves an authenticated round trip and bearer-token enforcement over a live socket, proves a real job submit/cancel cycle, and proves the backend process is actually reaped on disposal.
- Both new test suites are wired into .github/workflows/ci.yml and confirmed green in real CI (run 30468428830).

## [0.1.0] - 2026-07-28



### Added
- Initial project scaffolding for Milestone 1.
- API contract definitions and JSON schemas in /contracts.
- Python FastAPI backend with dynamic port allocation (--port 0), session bearer authentication middleware, standard ErrorEnvelope handling, and SQLite WAL Job Store.
- C# WPF frontend solution with MVVM structure, Win32 Job Object process supervision (JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE), and authenticated IPC REST client.
- Unit and integration tests in backend/tests (pytest) and frontend/AutomationAI.Tests (xUnit).
- Decision records D1, D2, and D3 in docs/decisions/.
- CI workflow skeleton and INNO Setup installer script.
