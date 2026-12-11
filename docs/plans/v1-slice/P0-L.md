# Block

**P0-L — `board.ps1 -Check` enforces a rule set its own spec does not describe: reconcile
the three surfaces (implementation, `V1_SLICE_MASTER_PLAN.md` spec, `CLAUDE.md` summary),
decide each divergence (decision `0023`), and stop advertising a control that does not
exist.**

Lane: **L4 (infra)**. Authorized by: the P0-I closing session (2026-08-12), which found
the divergence in flight, left it unfixed as out of scope, and recorded it as a
`PROGRESS.md` candidate; the operator promoted it to this row in the same session and
ordered it **before P0-J**. Register authority: **DEF-29** (to be registered by this
block; the number was verified free at authoring time — re-verify at B0).

Scope, in one paragraph: enumerate what `scripts/board.ps1 -Check` actually enforces;
compare that set against `V1_SLICE_MASTER_PLAN.md`'s spec and `CLAUDE.md`'s summary;
take the operator's decision on each divergence and record it as
`docs/decisions/0023-board-check-rule-set.md`; implement whatever that decision
authorises; register `DEF-29`; and — **mandatory under every disposition** — make
`CLAUDE.md` stop describing a protection the script does not provide.

**Negative scope: no file under `backend/`, `frontend/`, `testdata/`, `contracts/`, or
`.github/` is touched. `scripts/preflight.ps1`, `scripts/write-evidence.ps1` and
`scripts/close-block.ps1` are read-only. No push, ever, in this block (decision
`0019`).** `scripts/board.ps1` is writable **only** to the extent decision `0023`
authorises — if `0023` chooses the amend-the-spec disposition, the script is not edited
at all.

Durable rules this brief operates under — read, do not restate: `CLAUDE.md` (halt rule,
evidence integrity, platform facts, context economy), `.claude/skills/run-block/SKILL.md`
(procedure, closure report), decision `0019` (LOCAL-ONLY close), decision `0022`
(close-tooling is a named maintenance surface — `board.ps1` is one of its four scripts,
so Decision 1's four conditions apply to any in-band repair discovered mid-block).

# Local-only mode governs this block

Pushes are off (decision `0019`, durable). Close via
`scripts/close-block.ps1 -BlockId P0-L`, `-WhatIf` first; confirm the printed mode line
reads `Close mode: LOCAL-ONLY` and the preview names
`docs/verification/evidence/m2-p0l-check-rules.txt`. Halt on `PUSH` or `HALT`.

**Note the DEF-25 interaction.** `close-block.ps1` now appends a `## CLOSE STANZA` when
the evidence file already exists (decision `0022`, landed at P0-I). If this block spans
sessions and writes its evidence early, its close will take that appending branch — and
that would make P0-L, not P1-C, the **first field exercise of the DEF-25 fix**. If that
happens, say so explicitly in the evidence and note it against DEF-25; do not let the
field proof happen silently.

# Model routing

`V1_SLICE_MASTER_PLAN.md` §11.2 is the sole model guidance (decision `0020` Decision 3).
L4 block; probes may go to the cheap tier.

# Target files

| Path | State | Written by |
|---|---|---|
| `docs/decisions/0023-board-check-rule-set.md` | new | B1 |
| `scripts/board.ps1` | modified **only if `0023` authorises it** | B2 |
| `CLAUDE.md` | modified (the false/imprecise `-Check` description) — **mandatory under every disposition** | B2 |
| `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` | modified **only if `0023` chooses the amend-the-spec disposition** | B2 |
| `MILESTONE_2_MASTER_OUTLINE.md` §1.3 | modified (DEF-29 registration) | B3 |
| `PROGRESS.md` | modified (candidate retirement only; the P0-L tick is written solely by `close-block.ps1`) | B3 / close |
| `docs/verification/evidence/m2-p0l-check-rules.txt` | new | close script + B3 append |

**Read-permitted / write-forbidden for this entire session:** everything not in the table.
`CLAUDE.md` is writable **only** for the `-Check` description in its "Hooks in this repo"
section — nothing else in that file is in scope. **No history rewrite, ever. No push,
ever, for any reason, in this block.**

# Context gathering (for the executing session)

**CONSTRAINT:** no file over 50 lines is read whole where a smaller read suffices.

- `scripts/board.ps1` — lines 160–290 (`-Check` in full; it is the subject).
- `V1_SLICE_MASTER_PLAN.md` — lines 738–760 only. **Do not read whole.**
- `CLAUDE.md` — the "Hooks in this repo" section, lines ~150–165.
- `docs/decisions/0022-close-tooling-ownership.md` — as the `0023` template and because
  its Decision 1 governs any in-flight repair here.
- `docs/verification/PENDING_CI_RECORDS.md` — the OPEN entry at line 115 and its
  surrounding entry only; grep `^### OPEN`.
- **Do not read:** `BLUEPRINT_V2_4.md`, `store.py`, `st_parser.py`, anything under
  `backend/` or `frontend/`.

# Facts this brief already resolved — do not re-derive

| Fact | Consequence for this block |
|---|---|
| `V1_SLICE_MASTER_PLAN.md` lines 751–753 specify `-Check` as *"three rules, not six: proof exists and resolves to a green ancestor commit; all deps are `done` or `cut`; **the block owns no OPEN ledger entry**. Plus the reverse-drift rule."* | This is a **spec**, not a doc summary. `CLAUDE.md` was describing the spec faithfully; the **script** is what diverged. Frame the block as "implementation vs its own spec", not "a wrong sentence in CLAUDE.md". |
| `board.ps1` contains **zero** occurrences of `ledger`, `PENDING_CI` or `OPEN` — it never opens the ledger file. Verified by grep at P0-I. | The ledger rule is not weak or partial; it is **absent**. |
| Falsified by live state, not only by reading: an `OPEN` entry (`W5-D2 push 1`) sits at line 115 of `PENDING_CI_RECORDS.md` **right now**, and `-Check` exits **0**. | The gap is demonstrable in one command. Capture that as B0 evidence before changing anything. |
| **Two** specified rules are missing, not one. The spec also requires proof to *"record a `success` conclusion"*; `-Check` checks the SHA is present and is an ancestor, never that any success was recorded. | `0023` must dispose of **both**. Do not close having decided only the ledger one. |
| The spec says *"**the block owns** no OPEN ledger entry"* — block-scoped. `CLAUDE.md` drops that qualifier and says *"no OPEN ledger entry"* flatly. | These are different rules. The flat form fires on `W5-D2 push 1` (owned by a block that is not a row); the block-scoped form does not. `CLAUDE.md` is imprecise **as well as** describing something unimplemented. |
| Under `0019` a LOCAL-ONLY close writes **no ledger entry at all**, and no CI runs, so **both** missing rules are currently **inert** — they could not fire even if implemented. | This is the strongest argument for the amend disposition and must be put to the operator honestly. It is *not* an argument that the gap is harmless: the harm is a session believing a control exists. |
| The ancestor rule was **deliberately relaxed** at P0-C/`0019` to accept ancestor-of-`origin/main` **or** ancestor-of-`HEAD`, with the reason recorded at the call site. | That divergence from "green ancestor commit" is **already decided** and is not reopened here. Name it as settled so it is not mistaken for a third gap. |
| No preflight gate touches any `.ps1`, and no PowerShell test harness exists (no Pester, no PSScriptAnalyzer) — confirmed at P0-I. | The §6.4 "name the test that pins it" obligation is met by **captured scratch dry-runs**, the house pattern. B2 names the pins. |
| `board.ps1`'s dep parser splits on `,` with **no trim**: `dep:A, B` yields a dep named `" B"` that fails the dep-exists check. | Any row edit this block makes must use `dep:A,B` with no spaces. |

# The fix

## 0023 — operator-gated, one question per divergence

Present the operator with the divergence table and take a disposition for **each** of the
two missing rules. Record as `docs/decisions/0023-board-check-rule-set.md`, following
`0022`'s skeleton (title as a full-sentence claim; Status/Date/Decided-by/Block/Scope/
Related bullets; Context / Decision / Consequences / Not decided here; bold-numbered
Decision bullets **including explicit negative decisions**).

For each of the two rules, the options are:

- **(A) Implement it.** Restores what the plan specified. Note honestly that under
  `0019` it is inert and cannot fire until cloud pushes resume, so this buys correctness
  against a future state, not protection today. For the ledger rule, implement the
  **block-scoped** form the spec actually specifies — not `CLAUDE.md`'s broader flat
  form, which would fire on the legitimate `W5-D2 push 1` entry.
- **(B) Amend the spec.** Record that the rule is deliberately dropped, with `0019` as
  the reason, and bring `V1_SLICE_MASTER_PLAN.md` into line with the implementation.
  Smallest surface — but it narrows a spec to match code rather than meeting it, which
  is the move this repo is otherwise careful never to make. If chosen, `0023` must say
  plainly that this is what is happening.
- **(C) Defer with an owner.** Keep the rule specified, record it as owed, and name the
  condition that reactivates it (cloud pushes resuming). Honest about inertness without
  narrowing the spec.

**Mandatory under every disposition, and not subject to the gate:** `CLAUDE.md` stops
describing `-Check` as validating something it does not. Whether the end state is
"implemented", "dropped" or "deferred", the sentence a session reads must match reality
on the day it reads it. This is the whole harm the finding names.

## B2 pins

1. **Before/after gap pin.** Capture `-Check`'s exit code and output against the live
   board *with* the OPEN ledger entry present, before any change. That is the
   demonstration that the rule is absent. Keep it whatever the disposition.
2. **If `0023` authorises implementation:** a sandbox pin in the P0-I pattern — copy
   `board.ps1` to a scratch sandbox, prove the copy SHA-256-identical to the committed
   one, and run it against doctored **copies** of `PROGRESS.md` and the ledger. Cover at
   minimum: a block with its own OPEN entry (must fail), a block with none (must pass),
   and the `W5-D2 push 1` case (must **pass** under the block-scoped rule — this is the
   regression the flat form would cause). Never doctor the live board to test it.
3. **If `0023` chooses amend or defer:** the pin is the captured divergence table plus
   the diff showing spec and `CLAUDE.md` now agree with the code. State plainly that no
   behavior changed.

# Execution steps

**B0 — preconditions, each ending in a halt-if.** 0.1 `git status --porcelain` empty;
halt if not. 0.2 `board.ps1 -Check` exits 0; halt if not. 0.3 Row `P0-L` present, `todo`,
deps `done`; halt if not. 0.4 `Test-Path docs/verification/evidence/m2-p0l-check-rules.txt`
is False; halt if not. 0.5 `close-block.ps1 -BlockId P0-L -WhatIf` prints
`Close mode: LOCAL-ONLY`; halt on `PUSH`/`HALT`. 0.6 Re-verify **DEF-29** is still free
and that the OPEN ledger entry still exists at `PENDING_CI_RECORDS.md` — if it has been
cleared meanwhile, the live demonstration in pin 1 changes and the brief's facts table
must be re-derived, not assumed.

**B1 — 0023.** Present the divergence table and both rules' options, take the operator's
decisions, write the record, commit locally, run `scripts/local-backup.ps1`. **This is an
operator gate; do not proceed past it autonomously.**

**B2 — implement what `0023` authorises**, plus the mandatory `CLAUDE.md` correction. Run
the applicable pins. Commit locally + backup.

**B3 — register DEF-29** in outline §1.3, retire the promoted candidate line in
`PROGRESS.md`. Commit locally + backup.

**B4 — close.** Preflight detached with output to a file (`Start-Process` pattern per
`CLAUDE.md`), tail the result. Two targeted fix attempts maximum; never weaken a gate.
Assert the staged set by derivation. Then `-WhatIf`, read the mode line, then the real
close — detached, output redirected. After it returns: `board.ps1 -Check` exits 0, and
append a § to `m2-p0l-check-rules.txt` carrying the pin transcripts (machine-written;
pipe real output). Closure report per `run-block/SKILL.md` §3.

# Failure protocol

**Max retries:** two targeted attempts per failing gate, then halt (`CLAUDE.md`). **Halt
conditions:** any push; any edit to a write-forbidden path; any need to weaken a
preflight gate; `-WhatIf` reporting a mode other than LOCAL-ONLY; **any temptation to
edit `scripts/board.ps1` beyond what `0023` authorises** — the whole point of this block
is that the script and its spec disagreed, and fixing that by improvising a third
behavior would reproduce the defect one level up. **Fabricating or implying a run that
did not happen is the one unforgivable failure; a captured failure is acceptable,
`BLOCKED: <reason>` is acceptable.**

**Split point:** B1 alone is independently committable. If context pressure hits, close
out B1 and leave B2–B3 for a fresh session under this same brief — but see the DEF-25
interaction above before writing evidence early.

# Repo state at authoring time (2026-08-12)

`HEAD = 4b3cf68`, branch `main`, `ahead 37` of `origin/main` (grows under `0019` — not a
target), working tree clean, `board.ps1 -Check` PASS 43 rows. `P0-L`, `DEF-29`, `0023`
and `m2-p0l-check-rules.txt` all verified free. The OPEN ledger entry (`W5-D2 push 1`) is
at `PENDING_CI_RECORDS.md` line 115. Re-derive all of this at B0; trust none of it from
here.

# Exit criteria

**Closes:** decision `0023` exists and disposes of **both** missing rules explicitly;
`CLAUDE.md`'s `-Check` description matches what the script does on the day it is read;
whatever `0023` authorises is implemented and pinned; `DEF-29` registered; the promoted
candidate line retired from `PROGRESS.md`.

**Does not close:** the Stop-guard flip (**P0-J**, which now depends on this block);
handoff retirement and the derived state view (**P0-K**); field proof of the DEF-25 fix
(**P1-C**, unless this block's own close takes the appending branch — see the DEF-25
interaction note); the evidence-transcript auditor, `smart-explore` ST grammar, CI
path-gating extension, and `ResolveBackendLaunch` fallback removal (candidates,
unchanged).
