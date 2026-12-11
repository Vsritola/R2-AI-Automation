# 0023 — `board.ps1 -Check` gains the block-scoped OPEN-ledger rule its spec always required, and loses the `success`-conclusion rule, which cannot be checked honestly and was never implemented

- **Status:** Accepted
- **Date:** 2026-08-12
- **Decided by:** the user, 2026-08-12, presented with the divergence table and three
  dispositions for **each** of the two missing rules ((A) implement, (B) amend the spec,
  (C) defer with a named owner). Chose **(A) implement, block-scoped** for the OPEN-ledger
  rule and **(B) amend the spec** for the `success`-conclusion rule.
- **Block:** P0-L
- **Scope:** `scripts/board.ps1` (the `-Check` half only),
  `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` §9, `CLAUDE.md` ("Hooks in this repo"),
  `MILESTONE_2_MASTER_OUTLINE.md` §1.3 (DEF-29), `PROGRESS.md` (candidate retirement)
- **Related:** DEF-29 (the defect this record disposes of); P0-C (authored `-Check`'s
  SHA-integrity and reverse-drift rules — the ones that *were* implemented);
  `0019-local-only-verification.md` (why both missing rules are inert today, and why the
  ancestor rule was relaxed); `0022-close-tooling-ownership.md` (names `board.ps1` as one
  of the four close-tooling scripts, and is the skeleton this record follows); P0-K
  (commit `41ac8b8`, which built the ledger reader this record reuses); **P0-J**, which
  depends on this block and is the reason it was ordered first; DEF-24 (the same failure
  shape one level up — a control believed to exist because a document says so)

## Context

`scripts/board.ps1 -Check` is the repository's board gate. It runs on `Stop`
(warn-only today) and `close-block.ps1` will not tick a row it fails. **It enforces a
rule set its own specification does not describe**, and it has done so since P0-C
authored it.

Framed precisely, because the framing determines who is at fault: this is
**implementation versus its own spec**, not a wrong sentence in a summary.
`V1_SLICE_MASTER_PLAN.md` §9 is a *specification* — lines 749–753 and 762–767 — and
`CLAUDE.md` was describing that specification faithfully. The **script** is what
diverged.

The measured divergence, derived first-hand at P0-L against
`board.ps1` at SHA-256 `3D1BF6F49BB01CF9F8AD5B7391579B36F9137BF4251EE80AA739927B60953299`:

| Spec (`V1_SLICE_MASTER_PLAN.md:749-767`) | `-Check` (lines 358–488) | Verdict |
|---|---|---|
| proof exists, evidence contains the cited SHA, ancestor holds | lines 400–438 | implemented |
| all deps are `done` or `cut` | lines 450–455 | implemented |
| reverse-drift, with the `partial:` allowlist | lines 459–479 | implemented |
| ancestor of `origin/main` **or** of `HEAD` | relaxed at P0-C/`0019`, reason recorded at the call site (425–429) | **already decided; not reopened here** |
| **"the block owns no OPEN ledger entry"** | nothing | **ABSENT** |
| evidence must **"record a `success` conclusion"** | only `$evContent -notlike "*$sha*"` (line 413) | **ABSENT** |

**Falsified by live state, not only by reading.** At P0-L's B0, an `### OPEN — W5-D2
push 1` entry sat at line 115 of `docs/verification/PENDING_CI_RECORDS.md` and
`board.ps1 -Check` exited **0** with `PASS: 44 rows`. One command demonstrates the gap.

**Two rules were missing, not one**, and a block that disposed of only the ledger rule
would have left the second gap intact while appearing to have closed the finding.

### What P0-L found that its own brief had wrong

The brief's "facts already resolved — do not re-derive" table asserted that `board.ps1`
contains **zero** occurrences of `ledger`, `PENDING_CI` or `OPEN`, verified by grep at
P0-I. That was true when written and **is no longer true**: P0-K (commit `41ac8b8`)
added `-State`, which reads `PENDING_CI_RECORDS.md` and enumerates `^###\s+OPEN\b`
entries at lines 157–182. The divergence itself survives unchanged — **`-Check` still
never opens the ledger** — but the consequence flips: a working, in-repo, same-script
ledger reader already exists, so implementing the ledger rule is a far smaller change
than the brief priced it at. Recorded rather than quietly benefited from, because the
brief instructed re-derivation at B0 for exactly this reason and a stale fact that
survives is how a plan acquires authority over reality.

### Why the `success`-conclusion rule is different from the ledger rule

The spec requires the evidence file "to record a `success` conclusion". Implementing
that as written means searching evidence text for a success token, and **that was
measured across all 38 files under `docs/verification/evidence/` before any disposition
was chosen**: 30 contain the token `success` somewhere, 8 do not. The hits are prose and
tool chatter — ruff's own `Success: no issues found in 65 source files`, and preflight's
`ALL PRE-FLIGHT GATES PASSED SUCCESSFULLY!`. A check that a defect report fails and a
linter's stdout passes is not a check; it is the exact "control believed to exist
because a document says so" failure that DEF-24 records and that this block exists to
end.

The deeper problem is referential. `success` is a **GitHub Actions run conclusion**, and
under `0019` no run occurs: `close-block.ps1` writes `Verification mode: LOCAL-ONLY --
no CI run (decision 0019)` into the header of every close, and the most recent close
evidence states at line 149 that no Actions run occurred for its commits. **The rule
names a value the system no longer produces.**

A precise anchor does exist — `ALL PRE-FLIGHT GATES PASSED`, machine-written by
`preflight.ps1` — and it is present in **7 of the 8** `done` rows' evidence. It fails on
`m2-p0-b-close.txt`, the one PUSH-mode close, which recorded a real CI verdict instead.
Adopting it would therefore (a) silently redefine the rule from "CI was green" to
"local preflight passed", and (b) retro-fail an already-closed row. Making it whole
requires a new machine-written conclusion token in `close-block.ps1` — a file P0-L's
brief holds **read-only**. That is why the two rules take different dispositions: one is
absent and implementable, the other is absent and, today, not honestly implementable.

## Decision

**1. The OPEN-ledger rule is implemented, in the block-scoped form the spec specifies.**
A row whose status is `done` fails `-Check` if `docs/verification/PENDING_CI_RECORDS.md`
contains an `### OPEN` entry whose header names **that row's block id**. The rule is
placed with the other `done`-row rules, and that placement is the spec's meaning: RC-4
says a block owes a watched verdict before it is closed, so a `done` row owing one is
the state worth catching. A `todo` row owning an OPEN entry is the normal mid-flight
state and is not an error.

Detection matches `^###\s+OPEN\b` — deliberately **not** the em-dash that follows it,
because PowerShell 5.1's `Get-Content` mangles em-dashes on an ANSI-codepage read and a
rule that depends on one is a rule that fails on a platform quirk. This is the same
pattern `-State` already uses, and the ledger is read with `-Encoding utf8` on both
halves for the same reason.

**2. The `success`-conclusion rule is removed from the specification, and this record
says plainly that a spec is being narrowed to match code.** `V1_SLICE_MASTER_PLAN.md`
§9 stops requiring it. This is the move this repository is otherwise careful never to
make, and it is justified here only because the specified check cannot be performed
honestly: the measurement above shows a token search passes on a linter's stdout, and
`0019` removed the CI conclusion the phrase referred to. **The rule is not being
deferred and it is not being quietly dropped** — it is deleted from the spec, with the
reason and the measurement recorded here, so that a future reader finds an argument
rather than an absence.

**3. `CLAUDE.md` stops describing a protection the script does not provide.** This was
mandatory under every disposition and was not part of the operator gate. Its "Hooks in
this repo" description of `-Check` is rewritten to state what the script does on the day
it is read, **and to state explicitly what it does not do** — it does not check for a
success conclusion. Naming the absence is the point: the harm DEF-29 records is a
session believing a control exists, and a description that merely stops mentioning the
rule leaves the next reader to rediscover the gap.

**4. `CLAUDE.md`'s flat form was imprecise as well as unimplemented, and the precise
form is the one implemented.** The spec says "**the block owns** no OPEN ledger entry";
`CLAUDE.md` dropped that qualifier and said "no OPEN ledger entry" flatly. These are
different rules with different behavior on live data: the flat form fires on
`W5-D2 push 1` — a deliberate, legitimate open record owned by the DEF-19 obligation and
by a wave block that is not a row on this board — and would make `-Check` fail until an
unrelated obligation was discharged. **The block-scoped form is implemented and the flat
form is explicitly rejected**, and a regression case in the pin proves `W5-D2 push 1`
still passes.

**5. Negative decision — the ancestor relaxation is NOT reopened.** `-Check` accepts a
SHA that is an ancestor of `origin/main` **or** of local `HEAD`, where the spec says
"green ancestor commit". That divergence was decided deliberately at P0-C under `0019`,
with the reason recorded at the call site, and it is strictly more permissive by
construction — nothing that passed before can newly fail. It is named here as **settled**
so a future audit does not mistake it for a third gap.

**6. Negative decision — nothing else in `board.ps1` is touched.** The default view,
`-State`, `-Id`, the row parser and the reverse-drift rule are unchanged. P0-L's brief
names improvising a third behavior in this script as a halt condition, on the ground
that fixing a spec-versus-code disagreement by inventing a new one reproduces the defect
one level up. That bar held.

**7. A missing ledger file is a FAILURE, not a silent pass.** If
`PENDING_CI_RECORDS.md` is absent, `-Check` fails with a named message rather than
treating "no file" as "no OPEN entries". A gate that passes when its own input has
vanished is the DEF-24 shape — protection in appearance only — and this repository has
paid for that shape once already.

**8. The fix is pinned by captured scratch dry-runs, not by an automated gate.** No
preflight gate touches any `.ps1` and no PowerShell test harness exists here — no
Pester, no PSScriptAnalyzer. The §6.4 "name the test that pins it" obligation is
therefore met the way P0-I and P0-C met it: the script under test is proven SHA-256
identical to the committed one, and it is run against **doctored copies** of
`PROGRESS.md` and the ledger in a sandbox outside the repository. The live board is
never doctored to test a rule that guards it. Cases pinned: a `done` row owning its own
OPEN entry (must FAIL), the same row with no OPEN entry (must PASS), and the
`W5-D2 push 1` regression (must PASS under the block-scoped rule — the case the flat
form would break).

## Consequences

**The ledger rule is correct and inert, and both halves of that sentence matter.** Under
`0019` a LOCAL-ONLY close writes no ledger entry and no CI runs, so the rule cannot fire
today. It buys correctness against a future state, not protection now. **That is not an
argument the gap was harmless:** the harm DEF-29 names is a session reading `CLAUDE.md`,
believing the board is guarded against closing a block that owes a verdict, and acting
on that belief. That harm was live for the whole time the rule was absent, and it is
what Decisions 3 and 4 end.

**P0-J is unblocked.** The Stop guard flips to blocking there, and the operator ordered
this block first on the ground that a gate should not be made session-blocking while its
rule set knowingly diverges from its own spec. After this record, what `-Check` enforces
and what its spec and `CLAUDE.md` describe are the same set. P0-J can proceed on the
question it actually owns — loop valves and the exit-2 contract — without inheriting
this one.

**`-Check` reads a second file, and that is a new failure mode.** It now depends on
`PENDING_CI_RECORDS.md` being present and parseable. Decision 7 makes that dependency
loud rather than silent, but the dependency is real: a ledger corrupted the way it was
corrupted before (repaired at `23e5a8d`) could produce a header the scan misreads. The
scan is anchored on `^###\s+OPEN\b` at line start, which is the most stable feature that
file has.

**One specified rule is gone for good.** After Decision 2 there is no record anywhere
requiring evidence to carry a success conclusion. If cloud pushes resume and a real CI
verdict exists again, re-adding it is a **new** decision with a real anchor available —
not the resumption of a deferred obligation, because it was not deferred.

## Not decided here

- **Whether `close-block.ps1` should write a machine-readable conclusion token** — a
  single line stating the close's verdict in a fixed form. That is what would make a
  precise success-conclusion rule implementable, and it is the natural home for the
  question Decision 2 closes. `close-block.ps1` is read-only in P0-L's brief, so it is
  named, not taken.
- **Whether `-Check` should also report board-wide OPEN entries as a warning**, the way
  `-State` lists them. The block-scoped rule is a gate; a board-wide notice is
  information. Conflating them is how the flat form got into `CLAUDE.md` in the first
  place, so the two are kept apart and the notice is left to `-State`.
- **Whether the close tooling gets a real test harness.** `0022` §"Not decided here"
  already leaves this open and it stays open; Decision 8 is the compensating control, not
  a resolution. It is now the third record to name it.
- **Whether `-Check`'s full rule set should be enumerated in the spec** rather than
  summarised as a count. §9 says "three rules, not six" while the script enforces
  fourteen distinct failures; the summary is not wrong about the *gate's* rules but it
  invites the exact audit that produced DEF-29. Not changed here beyond what Decision 2
  requires.
