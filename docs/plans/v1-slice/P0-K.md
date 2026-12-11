# Block

**P0-K — `board.ps1` grows the derived state view; the stale handoff files are retired.**

Lane: **L4 (infra)**. Dep: **P0-I** (single writer on `board.ps1`, and 0022's ownership
answer governs this edit too). Authorized by: `V1_SLICE_MASTER_PLAN.md` §7.3 and
decision `0020`, which deferred exactly this to its own block: *"deleting
`HANDOFF_TO_PLAN.md`, whose four sections are all derivable from git and which is
precisely where DEF-20 and DEF-21 hid — … needs `board.ps1`/`close-block.ps1` to grow
the derivation first."* Both root handoff files are stale in fact: each still describes
P0-G, which closed before P0-H ran.

Scope: add a read-only `-State` switch to `scripts/board.ps1` that derives and prints
the four sections `HANDOFF_TO_PLAN.md` used to transcribe — Working Tree, Pushed,
Unpushed, Pending CI — from git and the ledger, never from memory. Then delete
`HANDOFF_TO_PLAN.md` (§7.3's explicit instruction), decide `HANDOFF_TO_ACT.md`'s
disposition at an operator gate, and fix every repository reference to either file.

**Negative scope: `-Check` and the default view are not touched beyond what P0-I already
did. `close-block.ps1` is touched only if the reference-sweep finds it naming a handoff
file. No push (0019).**

# The plan/reality tension B0 must put to the operator

§7.3 says `HANDOFF_TO_PLAN.md` **is deleted** — no tension there. For
`HANDOFF_TO_ACT.md`, §7.3 says it "survives only as a generated scratch slot holding a
copy of the current brief," while the post-`0020` procedure (`run-block` §1) makes the
`PROGRESS.md` row plus its `spec:` brief "the whole input" — a scratch copy has no
remaining consumer named anywhere. Two defensible readings:

- **(a) Delete both.** The scratch-slot clause described the Cline handoff world;
  `0020` retired that world; a generated copy nobody reads is drift waiting to happen
  (the DEF-20/DEF-21 lesson §7.3 itself cites).
- **(b) Implement the scratch slot.** `close-block.ps1` (or the block-open procedure)
  regenerates `HANDOFF_TO_ACT.md` from the current row's `spec:` file, honoring §7.3 as
  written.

This is a genuine §6.4 plan-versus-reality question, so it is **decided by the operator
at B0, not in flight**. Record the choice in the block evidence; if the operator wants
it durable, it is one bullet in an amendment section of 0022 (P0-I's record) — do not
open a new record for one bullet unless asked.

# Facts this brief already resolved — do not re-derive

| Fact | Consequence |
|---|---|
| The four sections and their derivations: Working Tree ⇐ `git status --porcelain`; Pushed ⇐ `git ls-remote origin refs/heads/main` (never `git rev-parse origin/main` — stale-ref trap, `CLAUDE.md`); Unpushed ⇐ `git log --oneline origin/main..HEAD` against the ls-remote SHA; Pending CI ⇐ the `### OPEN — ` entries of `docs/verification/PENDING_CI_RECORDS.md`. | `-State` prints these four, labeled, each from the live command — no cached ref, no transcription. |
| PS 5.1 native-stderr trap: `git merge-base --is-ancestor … 2>&1` under `$ErrorActionPreference='Stop'` throws even on success. `board.ps1` lines 223–240 already carry the save/restore pattern. | Copy that in-file pattern for any ancestry/ls-remote plumbing in `-State`. |
| `ls-remote` needs the network. Under `0019` a session may be offline. | `-State` must degrade honestly: print `Pushed: UNAVAILABLE (<error>)`, exit 0 — a read-only view must never hard-fail the board, and an absent answer must be labeled absent, not defaulted. |
| `HANDOFF_TO_PLAN.md` (169 lines) still opens "P0-G complete and closed", `ahead 18`; its Candidates item 3 is the close-tooling ownership question **0022 now owns** — deletion loses nothing once 0022 exists (P0-I dep guarantees that ordering). `HANDOFF_TO_ACT.md` (21 lines) is a pure pointer to P0-G's brief. | Delete/retire per the B0 decision; nothing in either file needs rescuing beyond what 0022 already carries. |
| Known referrers at plan time: `CLAUDE.md` does not name the handoff files; `PROGRESS.md`'s promoted candidate (removed at plan time) did; `V1_SLICE_MASTER_PLAN.md` §7.3 and `0020` Consequences discuss them (historical record — do not edit decisions; the master plan gets a one-line dated annotation, not a rewrite). | The reference sweep is `Grep 'HANDOFF_TO'` across the repo at execution; fix living documents, annotate the plan, never touch `docs/decisions/**` history. |
| No PS test harness exists; pins are captured dry-runs. | Pin below. |

# The pin

Run `board.ps1 -State`; separately run the four underlying commands by hand; capture
both outputs side by side in evidence and state that they agree (or where they differ,
why — e.g. a commit landing between the two invocations). Run it twice: once with the
tree clean, once with a scratch file present (then deleted), showing Working Tree
reporting both states truthfully. Offline degradation: if the network is up, pin the
UNAVAILABLE path by pointing at an unreachable remote name in a scratch invocation only
if that is implementable read-only; otherwise record `NOT EXERCISED: network up,
degraded path untested` — an honest gap beats a simulated one.

# Execution steps

**B0.** Preconditions (clean tree; `-Check` 0; row todo, dep done; evidence file
`m2-p0k-handoff.txt` absent; `-WhatIf` mode LOCAL-ONLY). Then the operator gate on
HANDOFF_TO_ACT disposition (a)/(b). **Do not pass autonomously.**
**B1.** Implement `-State` (read-only; no write path touched). Run the pin. Commit
locally + `scripts/local-backup.ps1`.
**B2.** `git rm HANDOFF_TO_PLAN.md`; apply the B0 decision to `HANDOFF_TO_ACT.md`;
reference sweep (`HANDOFF_TO` across the repo), fix living docs, dated annotation in
the master plan §7.3 noting the derivation now exists and the deletion executed.
Commit locally + backup.
**B3.** Close: preflight detached, `close-block.ps1 -BlockId P0-K` (`-WhatIf` first,
then detached real run), `board.ps1 -Check` 0, append the pin transcript to the
evidence file, closure report per `run-block` §3.

# Failure protocol

Two attempts, then halt. Halt on: the operator declining B0; `-State` needing a write
anywhere; any reference fix that would edit `docs/decisions/**` or a frozen surface;
mode line not LOCAL-ONLY. Deleting the wrong file is not recoverable by memory — `git rm`
only ever the two named files, verified by `git status --porcelain` before committing.

# Repo state at plan time (2026-08-12)

`HEAD = 5cfc93f`, clean, `ahead 31`, `-Check` PASS 40 rows. Both handoff files present
at repo root and stale as described. Re-derive at B0.

# Exit criteria

**Closes:** `-State` exists, pinned, degrades honestly; `HANDOFF_TO_PLAN.md` deleted;
`HANDOFF_TO_ACT.md` dispositioned per the operator; references fixed; §7.3 annotated.

**Does not close:** any change to `-Check` semantics; the evidence-transcript auditor;
anything the reference sweep finds that lives in a frozen surface (reported, not
applied — `0020` Decision 5's review-skill rule generalizes: findings against frozen
surfaces are findings).
