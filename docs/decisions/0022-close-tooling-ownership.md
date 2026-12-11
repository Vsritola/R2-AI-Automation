# 0022 — Close-tooling is a named maintenance surface a blocked block may repair in-band; `close-block.ps1` appends a close stanza rather than citing a SHA its evidence file cannot contain

- **Status:** Accepted
- **Date:** 2026-08-12
- **Decided by:** the user, 2026-08-12, presented with two options for where
  close-tooling maintenance lives ((a) named maintenance surface with a standing
  in-band allowance, (b) tooling fixes always take their own block), three shapes for
  the DEF-25 fix ((A) append-stanza, (B) refuse-and-instruct, (C) derive-from-file), and
  a rider on the PUSH path (fix via a shared helper, or record the debt). Chose **(a)**,
  **(A)**, and **the shared helper**.
- **Block:** P0-I
- **Scope:** `scripts/close-block.ps1`, `scripts/board.ps1`, `PROGRESS.md`,
  `MILESTONE_2_MASTER_OUTLINE.md` §1.3 (DEF-25, DEF-28)
- **Related:** DEF-25 (the defect this fixes); DEF-26 (the sibling defect in `board.ps1`,
  same discovery pattern); `0019-local-only-verification.md` (made a block routinely span
  sessions, which is what turns DEF-25 from latent into load-bearing); P0-C (authored
  `board.ps1 -Check`'s SHA-integrity rule, the rule DEF-25 collides with); `0020`
  (this record corrects two citations that point at a bullet it does not contain);
  `0021` (the immediately preceding record, and the skeleton this one follows)

## Context

Two questions, one record, because the second is the third instance of the first.

**DEF-25.** `close-block.ps1`'s LOCAL-ONLY path sets `$localSha = git rev-parse HEAD`
(line 219), resolves the evidence filename from the row's `proof:ev:` field, and when
that file already exists correctly declines to overwrite it — `write-evidence.ps1`
hard-throws on an existing file by design, and that design is right. It then ticks the
row `proof:ev:<file>@$localSha` regardless (lines 248–249). `board.ps1 -Check`'s
SHA-integrity rule (line 215) requires the cited SHA to appear **inside** the evidence
file. That holds only when the file was written by that same run at that same HEAD.

Under `0019` a block routinely spans sessions and its substantive evidence pre-dates its
close, so the pairing is wrong exactly in the case `0019` made normal. The 244–246
message compounds it by asserting a cause — *"this block already wrote one this
session"* — that `Test-Path` does not establish; the file may be from any earlier
session, which is precisely the case that breaks.

The same seam exists on the PUSH path at lines 387–391 / 424, paired with `$headSha`.

**The pattern.** DEF-25 is the **third** defect found in `close-block.ps1` by its own
real use — after the evidence-naming bug fixed at `3598483` and the `NativeCommandError`
in the nested preflight call fixed at `b679cac`. All three surfaced mid-block, in a path
the running block was forbidden to write, and each was found only because a real run
exercised a path nothing else does. `b679cac` was fixed in band anyway, informally,
because P0-G could not close otherwise. There is no owner row for that script and the
next defect will land in the same posture.

That is not a hypothetical. **No preflight gate touches any `.ps1` file, and no
PowerShell test harness exists anywhere in this repository** — no Pester, no
PSScriptAnalyzer, no test directory for scripts. The close tooling's only test is a real
close, and a real close happens inside a block that is forbidden to write it.

**A citation drift found while writing this record.** Both `PROGRESS.md`'s promoted
candidate and DEF-25's register entry attribute the ownership question to
`0020 §"Not decided here"`. **`0020` contains no such bullet.** Its nearest neighbour
asks whether the block lifecycle gets slash-command wrappers *over* `close-block.ps1` —
a different question, about a different artifact. The question's real homes are
`HANDOFF_TO_PLAN.md`'s "Candidates for Plan" item 3 (written by the P0-G session,
commit `39218a9`) and the `PROGRESS.md` candidate promoted to row `P0-I` at `298ed5e`.
Recorded here rather than quietly corrected, because a wrong citation that survives is
how a decision record acquires authority it was never given.

## Decision

**1. The four tooling scripts are a named maintenance surface.**
`scripts/close-block.ps1`, `scripts/board.ps1`, `scripts/write-evidence.ps1` and
`scripts/stop-check.ps1` form one surface, and a block **MAY** repair a defect in it
in-band, without its own brief having named the file, **when all four conditions hold**:

- the defect **blocks that block's own close or board path** — it is not enough that the
  fix is nearby, obvious, or cheap;
- the change is recorded as an **out-of-band change in that block's evidence file**,
  naming the defect and what was altered;
- a **register entry** is opened in `MILESTONE_2_MASTER_OUTLINE.md` §1.3 in the same
  session, per `run-block/SKILL.md` §2's "a fact left only in conversation does not
  survive the session boundary";
- the fix is **pinned by a captured scratch dry-run** in that same evidence file, since
  no automated gate covers these files.

This formalizes what `b679cac` already did informally rather than leaving the next
occurrence to improvisation.

**2. The allowance is bounded, and these are the bounds.** It does **not** extend to
`scripts/preflight.ps1` — weakening a gate to make a close proceed is prohibited by
`CLAUDE.md` and nothing here touches that. It does **not** extend to
`write-evidence.ps1`'s never-overwrite throw (Decision 5). It does **not** extend to any
safety-critical surface — interlock, auth/token, Job Object, path guards, the
apply/serialization gate, MCP exposure — which halt and take a record however reversible
the change looks (`0020` Decision 6). It does **not** extend to lane L1. And it is an
allowance to **repair a blocker**, never a licence to refactor: a tooling improvement
that is not blocking the running block is a candidate row, exactly as before.

**3. DEF-25 is fixed by appending a close stanza.** When the evidence file already
exists, `close-block.ps1` appends a machine-written stanza to it — UTC timestamp, the
SHA about to be cited, the close mode, and the preflight result — and then ticks with
that same SHA. The file thereafter genuinely contains the SHA its proof pointer cites,
so `-Check`'s content rule passes for the same reason it passes on a fresh write, rather
than because the rule was relaxed.

Rejected alternatives, on the merits:

- **(B) refuse-and-instruct** — halt and make the operator point `proof:ev:` at a fresh
  filename. Correct but hostile: under `0019` the multi-session block is the normal case,
  so this converts the normal case into a manual board edit, and a manual board edit is
  the class of act `close-block.ps1` exists to eliminate.
- **(C) derive-from-file** — tick with the SHA on the existing file's own
  `Base commit:` line. No write at all, but the proof pointer then cites a commit
  strictly older than the close it attests to, which weakens what a proof pointer means
  for every future reader.

The precedent for (A) is already in the repository: `91df9a6` (P0-F) and `5cfc93f`
(P0-C) both append machine-written sections to existing evidence files. This makes the
script do by rule what two sessions have already done by hand.

**4. Both close paths share one helper.** The append is implemented once, as
`Add-CloseStanza`, and called from the LOCAL-ONLY path and the PUSH path alike. This is
the anti-drift pattern the file already uses for `Get-EvidenceFileName` and
`Set-ProgressRowDone`, both of which exist because the two paths had already drifted
once. The PUSH path is dead under `0019` and cannot be exercised, so it inherits proven
logic rather than an unverified copy — which is the whole reason to prefer a shared
helper over fixing the live path alone and recording the debt.

**5. `write-evidence.ps1` is NOT relaxed, and this is not a step around it.** Its throw
stands untouched. The append is implemented in `close-block.ps1` with `Add-Content`,
against a file that already exists and whose prior content is preserved byte-for-byte.
The rule that script enforces is *"a session cannot quietly rewrite evidence it doesn't
like"* — appending a dated, machine-written stanza that names its own SHA is the
opposite act, and it is auditable in `git diff` in a way an overwrite is not.

**6. `-WhatIf` previews the pre-existing-file branch specifically.** It reports which
branch it would take and, when the file exists, the exact stanza it would append. This
is not decoration: DEF-25 itself was found by a `-WhatIf` dry run, and the branch that
was invisible to `-WhatIf` is the branch that carried the defect.

**7. The two miscitations are corrected, not silently dropped.** `PROGRESS.md` and
DEF-25's register entry cease to cite `0020 §"Not decided here"` for the ownership
question and cite this record and the real sources instead. `0020` itself is **not**
edited — it is accurate about what it decided; the drift was in the documents citing it,
and rewriting a decision record to match a later miscitation of it would be the more
serious error.

## Consequences

**A blocked close stops being a dead end.** The next session that finds `close-block.ps1`
broken in its own path has a sanctioned route with four named conditions, instead of a
choice between improvising and halting a block that is otherwise complete.

**The evidence file gains a close history.** A multi-session block's evidence file now
carries one stanza per close attempt, in file order. That is strictly more information
than the old behavior, which printed a yellow warning to a terminal nobody archives.

**`board.ps1 -Check` keeps its teeth.** The rule that DEF-25 would have tripped is
unchanged. The fix satisfies the rule instead of exempting anything from it — worth
stating plainly, because the tempting fix for a failing integrity rule is always to
narrow the rule.

**P1-C is unblocked, and is where this gets field-proven.** Its proof file
`m2-w5f-builder.txt` already exists on disk (it carries the reverse-drift allowlist entry
for exactly that reason), so P1-C is the first close that will actually take the
pre-existing-file branch. **P0-I's own close does not exercise it** — `P0-I`'s evidence
file is fresh — and P0-I's evidence says so on its face rather than implying a field
proof it did not perform.

**The allowance's conditions are enforced by reading, not by a gate.** Nothing checks
that a block invoking Decision 1 actually met the four conditions. That is the same
enforcement model as every other rule in `CLAUDE.md`, and it is named here so the gap is
not mistaken for an oversight.

## Not decided here

- **Whether the close tooling gets a real test harness.** Pester or PSScriptAnalyzer
  over `scripts/**`, wired into preflight as a tenth gate, would retire the "no automated
  gate covers these files" premise that Decision 1's fourth condition compensates for.
  It is the structural fix; this record takes the procedural one. Not scheduled.
- **Whether `-WhatIf` should be mandatory before a real close.** The house pattern runs
  it first and `run-block/SKILL.md` §3 instructs it, but nothing enforces it.
- **The bespoke `/block`, `/close`, `/halt` slash-command wrappers** over
  `close-block.ps1` — `0020` §"Not decided here" genuinely leaves this open and it stays
  open. It is the neighbouring question the two miscitations confused with this one, and
  naming it here is how the confusion stops recurring.
- **Whether the PUSH path should be removed outright** rather than maintained dead under
  `0019`. Decision 4 keeps it correct and unexercised; deleting it is a larger question
  about whether cloud pushes ever resume, which `0019` owns.
