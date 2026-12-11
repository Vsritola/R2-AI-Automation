# 0081 — The v2 roadmap: five releases, one verb each, and 2.0.0 "Check it" scoped

- **Status:** Accepted
- **Date:** 2026-08-21
- **Decided by:** the operator, 2026-08-21, in the same nine-round gated interview as
  `0080` — thirty-nine numbered questions; every decision below cites its question.
  The operator's framing request, kept because it shaped everything: plan the releases
  after v1.0.0, with the C# WPF client deferred to the final version.
- **Block:** none — the same authoring session as `0080`. Opens Phase 13; executes
  nothing.
- **Model:** Fable 5, recorded as `0080`'s header records it.
- **Helper agents:** none — the same gate answer.
- **Supersedes / amends:** `0077` decision 2's re-add point, **by name and narrowly**
  (decision 2): "re-added at v2" becomes a split — criterion 7 at 2.0.0, criterion 3
  at 5.0.0. `0018`'s "WPF deferred to **v1.1**" becomes **6.0.0** (decision 2).
  Nothing else in either record moves. `0079` is untouched; `P11-A` executes as
  written (`0080` decision 7).
- **Related:** `0077` (the completion declaration this roadmap continues), `0079` (the
  1.0.0 cut and the v2 branch point), `0017` (the Bit9 register 6.0.0 re-adds),
  `0018` (the UI substrate 6.0.0 replaces), `0034` (the rule library, 5.0.0),
  `0056` (publication, still cut, still untouched), `0060` (the untracked-digest
  clause decision 5 leans on), `0070` (`resolve_external_binary`/`ensure_asset`,
  whose first real caller is 3.0.0), `0080` (how these releases are built).

## Context

v1.0 is complete (`0077`); `P11-A` is authored and pending, and `main` becomes v2 the
moment its tag exists (`0079` decision 5). `ROADMAP.md` indexed "what v2 holds" as a
single next version. The operator asked for the releases after 1.0.0 to be planned,
and the interview surfaced that the backlog is several releases wide, not one: the
operator chose more versions over one overloaded final (Q13).

Facts measured this session that the plan stands on, each re-derived rather than taken
from a document:

- `/verify`, `/repair`, `/sitl/deploy`, `/sitl/run` are stub routes (10–17 lines) whose
  jobs no engine consumes; **`/verify` and `/repair` declare no `requestBody` at all**,
  and no retrieval route exists for a `VerificationReport`. `/eval` holds a 245-byte
  README.
- **The frozen contract already carries Shape A's data model, fully specified:**
  `Requirement` (`kind`: functional/safety/timing; `formalizable`; `formal_property`
  — "invariant, LTL, or CTL"), `VerificationReport` (per-item `status` including
  **`unverifiable`**; mandatory `evidence[]` spans), `TraceabilityMatrix` (rows ending
  in `proof_results`). The schemas anticipate 3.0.0's formal hooks; only the plumbing
  is missing.
- `backend/app/graph/network_exchange.py` is **17 lines, zero defs**;
  `backend/app/graph/pagerank.py` is **15 lines, zero defs** (decision 6).
- The four non-ST parsers are 42-line stubs; `tree-sitter` grammars for C++/C#/SQL are
  pinned wheels already in the box; QuickScript has no grammar and is hand-rolled.
- Eight node/edge kinds in the frozen contract have schema, validator and index and
  **no producer** (`0077` decision 2's census, unchanged).
- The operator's environment (Q16, Q17, Q39): local-model hardware is **rented on
  demand** (DGX Spark), not owned; a TwinCAT XAE bench **exists** with machine time to
  be kept minimal; the real project corpus is **proprietary** and moves by USB
  round-trip — it cannot be committed.

## Decision 1 — five releases, one verb each; every release a major (Q2, Q4, Q13, Q14, Q18)

| Version | Verb | Contents (by pointer — each release's gate record scopes it fully) |
|---|---|---|
| **2.0.0** | **Check it** | Decision 3. Eval harness, requirement extraction, Verification + Repair agents, B1 (`network_exchange` + criterion 7), `/settings` persistence, `DEF-56`, an SMV spike |
| **3.0.0** | **Prove it** | Formal verification: ST→SMV translation, NuSMV packaged (LGPL; nuXmv stays a user-supplied drop-in, D6), the verifiable subset with `unverifiable` reporting, symbol map, timeout. First real caller of `resolve_external_binary`/`ensure_asset` (`0070`) |
| **4.0.0** | **Run it** | SITL: staged deploy, ADS/OPC-UA, telemetry replay — **and the Production Safety Interlock built in the same change as the first controller write** (§9.3's rule, restated as binding). Mock-first; one tightly-scripted bench drill (Q17) |
| **5.0.0** | **Widen it** | Breadth on `0034`'s rule-library footing: QuickScript + InTouch CSV, SQL, C++/C#, cross-domain routing — **criterion 3 lands here**. RAG/embeddings (decision 8's rented-window pattern), MCP (safety-critical surface, halts for its record), PageRank |
| **6.0.0** | **Ship it** | The WPF rich client (`0018`'s deferral discharged), Bit9/App Control (`V1-DESCOPE-01…10`, Strict Static toggle — seam 5), Authenticode + the IT workflow, multi-user, cosmetic gaps 12/13/33, the two-rebuild reproducibility check |

Sequence 1 (Q14): depth first — check, prove, run, then widen, then ship. Breadth sits
immediately before the release that goes to other people, who are the ones with
Wonderware and SQL; SITL before breadth completes the single-language vertical loop
the way v1.0 was built. No release carries a date (Q3: *"it's done when it's done"*).

**Every release is a major** (Q18a), and this is a **deliberate SemVer deviation,
stated**: most of this work is additive, and `CHANGELOG.md:5` declares SemVer, under
which additive work is a minor. The product version is a release counter for a
single-operator product; the number that keeps SemVer honest is **`API_VERSION`** —
the IPC contract version, halt-grade per `0077` decision 6, which moves only when the
HTTP contract breaks and never follows the product number.

**Other users arrive at 6.0.0, not before** (Q2): releases 2.0.0–5.0.0 are for the
operator's bench. The code-signing certificate clock **waits** (Q9): §17.5's own
trigger — a corporate pilot plausible within six months — is answered no by Q2, and
the 2–6 week lead time is spent when 6.0.0's scope is fixed.

## Decision 2 — the supersessions, by name

- **`0077` decision 2** wrote, twice: *"DESCOPED, re-added at v2."* This record splits
  that commitment: **criterion 7** (two-project NetVar/ADS `network_exchange` drill)
  is re-added at **2.0.0**; **criterion 3** (HMI tag → QuickScript → ST → SQL path) is
  re-added at **5.0.0**, because it requires the deferred language families and the
  rule library. The commitment is moved in daylight, not slid: both criteria remain
  owed, each now to a named release.
- **`0018`** wrote *"WPF deferred to v1.1"* and *"the WPF client is deferred to
  v1.1"*. There is no v1.1; the client lands at **6.0.0**. `0018`'s open question —
  rebuild WPF or adopt a packaged web view — **stays open** and is answered by
  6.0.0's gate record, not here.
- The five records that merely *described* the next version as "v2" (`0017`'s re-add
  column, `ROADMAP.md`'s index) are **re-pointed, not superseded**: "v2" now names the
  release era 2.0.0–6.0.0, and each re-add path resolves to its release above.

## Decision 3 — 2.0.0 "Check it": contents and order (Q6, Q11, Q12, Q15, Q19)

Today generation is single-shot: one call, structured-output validated, bounded retry
on malformed output — nothing checks whether the code does what was asked, and nothing
measures whether a change to the tool helped. 2.0.0 is both checks.

**Order: harness first** (Q12a) — the measuring stick exists before the thing it
measures, so the Verify/Repair loop lands against a baseline instead of an opinion.
The harness ships with **record/replay** from the start, so re-runs after a prompt or
model change replay stored responses instead of paying live calls; the baseline runs
are real spend and compete with development for the same usage windows.

**Contents, as Phase 13 rows (decision 9):** the envelope-opening gate record ·
`/settings` persistence + the `DEF-56` fix (Q15's two pull-ins; gap 18 — in-product
provider configuration — becomes an in-flight option under §6.4 once `/settings`
persists, named in `P13-B`'s row rather than decided here) · eval harness + baseline ·
golden task set (decision 5) · requirement extraction — **model drafts, operator
edits** (Q19c), the same draft-then-approve machinery §9.2 needs for formal properties
at 3.0.0 · Verification agent · Repair agent + coordinator (cap 3, terminate on
all-pass/cap/timeout, trace persisted) · page work in the served page ·
**B1** (Q11): the `network_exchange` scanner from the empty module, then criterion 7's
two-project fixture and drill · an **SMV spike** (Q10): one real FB hand-translated to
SMV, NuSMV run on it, the fraction of the code outside the verifiable subset measured
— throwaway, ships nothing, exists so 3.0.0 is scheduled on evidence · the acceptance
drill · the 2.0.0 version cut in `P11-A`'s shape.

**Deliberately not in 2.0.0:** B2/B-full (more languages — 5.0.0), Shape C beyond the
spike (3.0.0), Shape D's RAG (5.0.0, hardware-gated), SITL (4.0.0), multi-agent
context features that need no loop yet.

## Decision 4 — the frozen envelope opens, minimally, and `API_VERSION` does not move (Q20)

2.0.0 **must** open the frozen envelope — the schemas exist but `/verify` has no
request body and no result route. The opening is **minimal** (Q20a): a `requestBody`
on `POST /verify` and a new `GET /verify/{job_id}/result`, in `0032`'s
`/generate/{job_id}/result` shape. It grows toward the full surface (`/repair` body +
result, a requirements route, traceability retrieval) **only when a block needs each
piece** — declared-but-producerless surface is exactly the eight-kinds failure `0077`
decision 2 recorded. `P13-A` is the gate record that carries the actual schema diff;
the freeze test moves with it in the same change.

**The halt-grade `API_VERSION` question was looked at, and the answer is recorded
rather than assumed** (`0077` decision 6): adding a request body to a POST that
declared none, and adding a new path, breaks **no existing caller** — nothing in the
product or the page calls `/verify` today. `API_VERSION` stays `1.0.0`. After `P11-A`
the package version and `API_VERSION` agree by coincidence; when the package moves to
2.0.0 they will *disagree* again — **that is correct**, and the sentence `P11-A`
leaves near `version.py` is the guard against "fixing" it.

## Decision 5 — 2.0.0's accept-when, and the golden set's two halves (Q21, Q22, Q39)

**Accept when** (Q21c — outcome-measured, result-agnostic):

1. The loop runs end to end **on the installed product**: free text → requirements →
   generation → schema-valid `VerificationReport` → repair iterations → apply gate.
2. Every evidence span in every report resolves to a real file and line range.
3. The harness emits a scorecard, and the **loop-on-versus-loop-off measurement on the
   golden set is mandatory** — but its *direction* is not a gate: if Verify/Repair
   does not improve the pass rate on ST, that is a recorded finding, not a blocker.
   The `P9-H` precedent governs: a drill allowed to fail, answered by fixing or by
   recording, never by declaring around.

**The golden task set has two halves** (Q22c), and the split is load-bearing because
the corpus problem is real (the registered candidate: every tuned number came from a
49-file fixture whose largest node is 31 lines):

- **Deterministic half** — fixture-based tasks with seeded defects for verifier
  precision/recall, committed, runs in CI via record/replay.
- **Real-project half** — tasks drawn from the operator's proprietary TwinCAT
  projects, which **cannot be committed** (Q39): they live outside the repository
  under `AUTOMATIONAI_PROJECTS_DIR`, results are recorded under `0060`'s untracked
  clause, and the limitation is stated in the evidence: **the headline measurement is
  not independently reproducible from the commit.** The USB round-trip to the target
  machine continues for on-machine validation.

## Decision 6 — four stale blueprint claims, recorded (not edited) for the record

`BLUEPRINT_V2_5.md` is read-only; its own header rule says the later record governs.
Continuing `0077` decision 7's list, re-derived this session:

- **§6 "Multi-PLC topology … `[v1.0: shipped]` — `graph/network_exchange.py`"** — the
  file is 17 lines and zero definitions; `W5-G` is `cut`; the eight-kind census names
  `network_exchange` producerless. **Not shipped.** 2.0.0 builds it (`P13-I`).
- **§6 "PageRank-style code scoring … `[v1.0: shipped]` — `graph/pagerank.py`"** — 15
  lines, zero definitions; `W5-H.b` is `cut`; context selection is degree ordering.
  **Not shipped.** PageRank lands at 5.0.0.
- **§3 "v1.0 has no orphan guard"** — stale since `0055`/`P6-A`: the shipped launcher
  supervises the backend and wraps it in the Job Object. The guard exists.
- Both §6 claims are stale in the *favourable* direction — the worse kind, because a
  reader plans against capability that is an empty file.

## Decision 7 — the C# boundary: functional versus cosmetic (Q1, Q7)

For releases 2.0.0–5.0.0, `frontend/**` is **open for work that changes what the
product can do, and shut for work that changes how it looks or which window draws
it.** The test, applied at a gate: *if this change landed and the list of things the
product can do did not get longer, it is cosmetic — 6.0.0.* The served HTML page
remains the UI substrate until 6.0.0 replaces it wholesale (Q1: *"in the final version
we can move entirely away from the HTML"*).

Sorted by that rule: provider configuration from inside the product — functional;
supervision/Job Object hardening — functional (Job Object changes remain halt-grade);
any WPF view or second UI substrate — cosmetic, 6.0.0; gaps 12/13/33 — cosmetic,
6.0.0; **gap 8** (the bare-`"python"` fallback, unreachable on a working install) —
6.0.0 with the shell work that owns that code.

## Decision 8 — operational constraints the plan is built around (Q16, Q17, Q39)

- **Local-model hardware is rented, not owned** (Q16): RAG/embedding work at 5.0.0 is
  built and tested against a mock or small model, then **measured in one scripted,
  bounded rented window** (DGX Spark) — the `P9-H` drill shape applied to hardware.
- **TwinCAT bench time is minimized** (Q17): 4.0.0 proves everything it can against a
  simulated ADS target; the bench gets **one tightly-scripted drill**, planned in
  advance, evidence captured in a single pass. §9.3's interlock-in-the-same-change
  rule is restated in decision 1's table and binds that release's first write.
- **The proprietary corpus cannot leave** (Q39): decision 5's split is the near-term
  answer. The operator named the long-term one — **an abstracted, renamed,
  non-proprietary twin of the real codebase** — which would simultaneously answer the
  registered corpus candidate and unlock cloud-based RAG/embedding testing. Registered
  as a candidate this session; real work, unowned, unscheduled.

## Decision 9 — Phase 13, thirteen rows

`P13-A` (the gate record) through `P13-M` (the 2.0.0 cut), rows in `0080` decision 6's
short form, dependencies as the board states them, `dep:P12-C` at the head so the
operating-model tooling lands first (Q33). Briefs are authored at the Phase 13 gate,
not now — thirteen briefs do not fit one honest session, and the phase gate is where
`0080` decision 3 puts them.

## Consequences

- `ROADMAP.md`'s version-scheme section is rewritten by this session: five releases,
  this record cited, the six index lists untouched. Its "no git tag exists" claim
  remains true and remains `P11-A`'s to retire.
- Criterion 7's drill returns to the board for the first time since `W5-I` was cut.
- The EBRM re-ranker stays a research track, named in `ROADMAP.md`, attached to no
  release.
- Two candidates join `PROGRESS.md`: the abstracted corpus (decision 8) and L3
  evidence generation (`0080` decision 2).
- 6.0.0 inherits `0018`'s open substrate question and the certificate clock. Neither
  is pre-answered here.

## Not decided here

- **Contents of 3.0.0–6.0.0 beyond decision 1's table.** Each release takes its own
  gate record; the SMV spike exists precisely so 3.0.0's is written on evidence.
- **Installer publication.** `P5-B` stays `cut`; `0056` stands verbatim across all
  five releases until a record says otherwise.
- **The `release/v1.0` branch.** `0079` decision 5: cut from the tag when a v1.0 fix
  is real, and not before.
- **Whether 6.0.0's client is WPF-rebuilt or a packaged web view** — `0018`'s open
  question, answered by 6.0.0's gate.
- **Any retention rule for `AUTOMATIONAI_DATA_DIR`**, the three page-setting storages,
  and the remaining registered candidates — exactly where their home lists hold them.
