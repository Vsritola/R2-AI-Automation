# 0061 — a bounded `frontend/**` unfreeze for two comment-only citation fixes

- **Status:** Accepted
- **Date:** 2026-08-18
- **Decided by:** the operator, 2026-08-18, at the `P7R-A` session gate. Three questions
  were put in plain language and answered in one pass. **(1) Row order** — `P7R-A` before
  `P7R-B`, on the reasoning that `P7R-B` is the first block that must *apply* `0060`'s
  digest convention while this row is what writes that convention down. **(2) The freeze** —
  a new bounded `frontend/**` exception was **granted**, comment-only, against the stated
  alternative of leaving the stale citation in place and carrying it into a seventh handoff.
  **(3) Helpers** — **solo**, the fortieth consecutive time delegation has been offered and
  declined, with ultracode ON and its standing fan-out instruction overridden by the answer,
  exactly as at `P6-E`, `0059` and `0060`. A fourth question was put mid-block, once the
  citation census contradicted the brief: the operator chose to fix **all five** fixable
  citations rather than the two the brief named.
- **Block:** `P7R-A`, opened at `9b437cd`.
- **Scope of this record:** the unfreeze granted by decision 1, the citation set settled by
  decision 2, and the platform fact recorded by decision 3. **No behavioural change ships
  under it.** Every edit it authorises is a comment or prose; no expression, no signature
  and no test assertion is touched.
- **Related:** `0018` (froze the WPF client for the v1.0 slice); `0055` decision 2, `0058`
  decision 4, `0059` decision 8 (the three prior bounded unfreezes, each scoped to one row
  and each now spent); `0060` (created `P7R-A`, and decisions 6 and 7 govern its main work);
  `run-block` §4 (a finding against a frozen surface is reported, never applied); `0023`
  (the precedent for a record that corrects a stated control rather than deferring it).

## Context

`P7R-A`'s brief states that `SOURCE_SUFFIXES` — at `backend/app/graph/project_walk.py:47` —
is cited as `:46` in **exactly two places**, and marks that claim *verified at authoring*.
Re-derived at the session gate before any edit, it is cited in **eight**:

| Where | Disposition |
|---|---|
| `docs/plans/v1-slice/P7-A.md:93` | named by the brief — **fixed** |
| `frontend/AutomationAI.Tests/WorkspaceProjectsTests.cs:392` | named by the brief — **fixed** under decision 1 |
| `PROGRESS.md:168` | not named — **fixed** under decision 2 |
| `docs/runbooks/target-machine-setup.md:180` | not named — **fixed** under decision 2 |
| `frontend/AutomationAI/MainWindow.xaml.cs:498` | not named — **fixed** under decisions 1 and 2 |
| `docs/decisions/0058-...:114` | **frozen record — reported, not touched** |
| `docs/decisions/0059-...:105` | **frozen record — reported, not touched** |
| `docs/verification/evidence/m2-p7a-export-round-trip.txt:177` | **frozen evidence, and already correct** — it reads *"it is at line 47"* |

Two traps sit beside these and neither is a defect. `MILESTONE_2_MASTER_OUTLINE.md:81`
cites `project_walk.py:44-46` for the *documented census* — lines 44–46 **are** that comment
block (`32 + 8 + 5 = 45 files`), so the citation is correct. `WorkspaceProjectsTests.cs:230`
cites `project_walk.py:42` for `PROJECTS_DIR_ENV`, and line 42 **is** `PROJECTS_DIR_ENV`.
The brief warned about the second; the first is recorded here because it has the same shape
and a sweep that fixes every `:4x` near `project_walk.py` would corrupt both.

## Decisions

**Decision 1 — `frontend/**` unfreezes for `P7R-A` alone, comment-only, in two files.**
`frontend/AutomationAI.Tests/WorkspaceProjectsTests.cs` and
`frontend/AutomationAI/MainWindow.xaml.cs`, each by a single line, each a stale line-number
reference inside a comment. **The bound is stricter than any of the three prior unfreezes:**
they authorised editing named files, this one authorises editing named *comments*. No
statement, declaration, attribute or test assertion changes; `git diff` over `frontend/` is
two lines out and two lines in, and preflight's .NET format verify and build still gate it.
Like `0055` decision 2, `0058` decision 4 and `0059` decision 8 before it, **this exception
is scoped to its row and is spent when `P7R-A` closes.** A later block wanting `frontend/**`
takes its own record.

**Decision 2 — all five fixable citations are corrected, not the two the brief named.**
Fixing two of eight would have left three live-and-fixable wrong references in the
repository — one of them in the runbook a commissioning engineer is told to read — and
handed a shorter version of the same unowned list to a seventh consecutive handoff, which is
the exact failure `P7R-A` exists to end. The three that remain wrong are **frozen** and stay
that way: two decision records, which `run-block` §4 forbids editing, and one evidence file
which already states the correct line number as a finding. A reader who meets `:46` in any
of the three finds the correction here.

**Decision 3 — `sed -i` silently rewrites a CRLF file to LF, and `git diff` will not show
it.** Measured in this block. Applying `sed -i 's/...//'` to the two `.cs` files — both pure
CRLF, 463 and 1135 line endings — produced files with **CR=0**: every line ending in both
files was rewritten, not just the line matched. `git diff --numstat` nonetheless reported
**`1  1`** for each file, because git normalises line endings for diffing under
`core.autocrlf=true`, so the damage was invisible to the tool a session would naturally
check with. Only a byte count saw it. Both files were restored with `git checkout --` and
the substitution reapplied at byte level, preserving CR=463 and CR=1135 exactly.

This is written into `CLAUDE.md`'s platform-facts section together with the `Write`-tool
form of the same failure — a newly written `.cs` arriving LF fails preflight's ENDOFLINE
check — which until now lived **only in session memory**: `grep -iE 'endofline|crlf'` over
`CLAUDE.md` matched nothing before this block. Both forms are promoted here, because a fact
that survives only in memory is one a fresh session may not have. The rule that covers both:
**edit a CRLF file at byte level, and verify with a CR/LF byte count rather than with
`git diff`.** It is the same discipline `CLAUDE.md` already applies to
`git status --porcelain` and gitignored paths — the check that looks clean is the one that
cannot see the thing you are asking about.

**Decision 4 — no `DEF-nn` is opened, and `DEF-48` remains free.** Nothing here is a defect
in a shipped artifact. Decision 3 is a fact about the development toolchain and its home is
`CLAUDE.md`'s platform-facts section; decisions 1 and 2 are scope, and their home is this
record. This restates `0060` decision 7's reasoning on a second occasion so that the next
session to open a defect number does not renumber around a `DEF` that was never opened.

**Decision 5 — `P7R-A`'s brief is corrected in place, not rewritten.** A one-line pointer to
this record is added beside its "exactly two places" claim. The claim is left legible so the
contradiction is visible rather than silently restated, which is the practice
`MILESTONE_2_MASTER_OUTLINE.md`'s `DEF-45` entry already follows. The brief is a plan
document and not a frozen surface; evidence and decision records are, and none was edited.

## What this record does not do

- It does not authorise any change to `frontend/**` beyond the two comments in decision 1,
  and it does not revive `0055` decision 2, `0058` decision 4 or `0059` decision 8.
- It does not touch `.gitattributes`. `0060` decision 5 refused that and requires a record
  and a refresh procedure of its own; decision 3 above is a reason someone may eventually
  want it, and is **not** that record.
- It does not rewrite any file under `docs/verification/evidence/`.
- It does not change the two frozen decision records that carry the stale citation.
