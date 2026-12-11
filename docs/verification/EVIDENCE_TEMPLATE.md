# Evidence Template

> **This is a template, not evidence.**
>
> To use it: copy this file to `docs/verification/evidence/m2-<block>-<subject>.txt`
> and fill it only with output produced by commands actually executed in that
> session. Never commit a placeholder identifier — PID, hash, count,
> timestamp, or run id — into an evidence file. A step that cannot be run is
> recorded `BLOCKED` with its reason, never invented or approximated.

---

## Header

- **Block id:**
- **Written (UTC):**
- **Model:**
- **Governing authority:** `.claude/skills/run-block/SKILL.md` at `<commit SHA>` —
  cite the SHA, per RC-1, not the path alone.
- **Governing brief:** [the `spec:` path from the block's `PROGRESS.md` row, with the
  commit SHA that carried it; or `PROGRESS.md row <ID>` where the row is `spec:-`.]
- **Base commit:**
- **Head commit:**
- **Verification mode:** [`LOCAL-ONLY` under decision `0019`, else `PUSH`.]

> **Header fields changed 2026-08-12, decision `0020`.** `Act model + mode:` and
> `Governing rules revision:` are retired with the Cline stage machine and the off-repo
> rules files — there is no mode, and nothing to hash. `Governing handoff:` becomes
> `Governing brief:`, because the brief is now a tracked file rather than a rotating
> handoff. **Existing evidence files keep the old fields** — they record what really
> governed those sessions, and rewriting them would falsify the record.
>
> When `scripts/close-block.ps1` writes evidence it emits **its own** header
> (`Block id`, `Written (UTC)`, `Governing brief`, `Base commit`, `Verification mode`)
> via `write-evidence.ps1`. This template governs the hand-assembled case; where the two
> differ, the script is what actually ran.

## §1 Environment

Verbatim tool versions (e.g. `python --version`, `uv --version`, etc.), exactly
as printed by the commands actually run in this session.

## §2 Commands Executed

Verbatim list of every command run, in the exact order it was run.

## §3 Outputs

Verbatim, unabridged output for each command listed in §2, in the same order.

## §4 CI

- Run id:
- Conclusion:
- headSha:
- Job conclusions (every job, by name):

## §5 Gate / Exit-Criterion Proofs

Each gate or exit criterion this block was required to satisfy, cross-referenced
to the specific §3 output that proves it.

## §6 Invariants Held

Each invariant this block was required to preserve, with the `git diff` (or
absence of diff) that demonstrates it held.

## §7 Deviations

List every deviation from the governing handoff, or the single word `None`.

## §8 OBSERVED: Lines

This section is used **only** when the governing **brief** explicitly designates the
block as hardware-gated or UI-observed. That designation is never self-declared by the
executing session — it must already be present in the brief. The full rule, including
the artifact-enumeration requirement, is `.claude/skills/run-block/SKILL.md` §6
(re-homed there from the retired `Cline_Rules_Act_Mode_Architect.md` §4 by decision
`0020`).

When a block is so designated, every exportable artifact produced during
observation (ProcMon PML/CSV captures, screenshots, application logs, test
logs, etc.) must be enumerated here by filename and SHA-256 hash, and that
hash names the file **as the repository stores it** — it is taken over
the stored blob, and the command that regenerates it is published beside the
number: `git show <ref>:<path> | sha256sum` (decision `0060`). A working-copy
digest is machine-local and is **not evidence**, because a reader cannot
reproduce it from the commit this record cites. **Stage the artifact before
you digest it** — the blob does not exist until `git add` has run, and a
digest taken first silently records the working-copy number again. An
artifact that is **untracked** has no stored form: keep its on-disk digest
and say here that it is untracked, reproducible only alongside the artifact
itself. If the governing brief does not designate this block as
hardware-gated or UI-observed, this section is omitted entirely — no
`OBSERVED:` line is authorized in that case.

## §9 Record Hygiene

Verbatim output of `git status --porcelain`, `git log origin/main --oneline
-N`, and `git status -sb`. These three are the committed proof of compliance
with the closure report defined in `.claude/skills/run-block/SKILL.md` §3 — the record
that a block's closure report was derived from git, not from session intent.

Remember that `git status --porcelain` proves nothing about a **gitignored** path. If
this block produced one — a `PATHFINDER-<date>/` directory, for instance — run
`git check-ignore -v` on it and label the limitation rather than presenting a clean
porcelain as if it covered everything.

