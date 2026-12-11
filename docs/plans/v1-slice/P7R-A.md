# Block

**`P7R-A` — make the record say what is true.** Write `0060`'s stored-blob digest
convention into the two places a session actually reads, and clear the cosmetic backlog
that five consecutive handoffs have carried with no owner. Nothing here changes what the
product does; everything here changes whether a later reader can verify what it did.

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 7 |
| Lane | `L4` — infra and records. **No file under `backend/`, `frontend/` or `contracts/` changes** |
| Dep | `P7-A` — the block whose five artifacts are the largest group in `0060`'s correction table |
| Proof | `ev:m2-p7r-a-record-integrity.txt` — **the row ships `proof:-`; set the pointer by hand before the close.** `close-block.ps1:79-87` falls through to a *generated* filename when it finds no `proof:ev:` field, and the block's own evidence and the file the close appends to would then differ by name — `DEF-25`'s shape by filename. `P6-E`, `P6-F` and `P7-A` all had to do this |
| Record | `0060` — created this row; decisions 4, 6, 7 and 8 govern it |

## What this block is

`0060` decided that an evidence digest names the file as the repository stores it, not the
working copy. That decision is currently written **only** in `0060`. A session writing
evidence next week reads `CLAUDE.md` and `docs/verification/EVIDENCE_TEMPLATE.md`, and
neither says anything about which form to digest — which is exactly how the convention came
to contradict itself in the first place.

This block writes it down where it will be found, and then spends its remaining budget on
four small things that are individually trivial and collectively have survived five
handoffs because no row ever owned them.

## What ships

**1. The convention, in `CLAUDE.md`.** Its *Evidence integrity* section gains the rule from
`0060` decisions 1–3: a digest of a tracked artifact is taken over the stored blob and
published with `git show <ref>:<path> | sha256sum`; a digest of an untracked artifact keeps
its on-disk value and **says that it is untracked**. Cite `0060`, not a document path
(RC-1). Keep it to the section's existing register — short, imperative, and naming the
failure it prevents.

**2. The convention, in `docs/verification/EVIDENCE_TEMPLATE.md`.** Same rule, expressed as
the template's own instruction to the session filling it in. **It already carries a digest
instruction and this is an amendment, not an addition** — `§8 OBSERVED: Lines`, line 83,
requires exportable artifacts to be *"enumerated here by filename and SHA-256 hash"* and
says nothing about which form. Amend that sentence; do not append a second, competing rule
elsewhere in the file. Carry `0060` decision 1's ordering note with it — the artifact must
be staged before the digest that pins it can be taken.

**3. Two stale line citations.** `SOURCE_SUFFIXES` is at `backend/app/graph/project_walk.py:47`.
It is cited as `:46` in exactly two places:

- `docs/plans/v1-slice/P7-A.md:93`
- `frontend/AutomationAI.Tests/WorkspaceProjectsTests.cs:392`

> **Corrected in place at execution — `0061` decision 2.** "Exactly two" is wrong: the
> citation appears in **eight** places. Five were fixable and all five were fixed on the
> operator's mid-block answer (the two above, plus `PROGRESS.md:168`,
> `docs/runbooks/target-machine-setup.md:180` and
> `frontend/AutomationAI/MainWindow.xaml.cs:498`). Three are **frozen** and stay wrong:
> `0058:114`, `0059:105`, and `m2-p7a-export-round-trip.txt:177` — which already reads
> *"it is at line 47"* and is correct as written. The claim above is left legible rather
> than rewritten so the contradiction stays visible; `0061` carries the full table.

**Do not touch `WorkspaceProjectsTests.cs:230`.** It cites `project_walk.py:42` for
`PROJECTS_DIR_ENV`, and line 42 *is* `PROJECTS_DIR_ENV` — that citation is correct, and the
incoming handoff's description of "two stale citations" reads as though all three were
suspect. Verified at authoring.

`P7-A.md` is a block brief, not evidence — it is not a frozen surface and may be corrected.
The `.cs` file is a comment change only; **`frontend/**` is frozen and this needs the
bounded exception named in the Halt conditions below.**

**4. The `U+0008` in `PROGRESS.md`'s `P6-B` row.** One byte, at file offset **99180**,
reading `` `<INSTALL>` `` + `U+0008` + `` `ackend` `` where `` `<INSTALL>\backend` `` was
meant. It is the **only** control byte in the file other than the line endings — verified by
a full byte census at authoring, which is the assertion to re-run after the fix. (The
candidate bullet's "offset 3512" is an offset *within the row*, not within the file; derive
it yourself rather than trusting either number.)

Pair it with a one-line note in `CLAUDE.md`'s platform-facts section: `\b` is a **valid**
Python string escape (backspace), so a Windows path in a normal string literal silently
loses the character after the backslash and fires **no** `SyntaxWarning` — while invalid
neighbours like `\p` warn and survive intact, so the warnings actively point away from the
corruption. `CLAUDE.md` documents the PowerShell form of this trap (a backtick in a
double-quoted string) and not the Python one.

**5. Nothing else.** The version drift and `README.md`'s two false statements belong to
`P7R-B` and must not be pre-empted here.

## Facts verified at authoring (2026-08-18, at `54582c8`)

Re-derive anything you are about to rely on; these are recorded so a contradiction is
visible rather than silent.

- `core.autocrlf=true` on the authoring machine. `git check-attr text eol` reports
  **`unspecified`** for `docs/verification/evidence/**`, so nothing pins those paths.
- `docs/verification/evidence/` holds **101** `.txt` files. **87** have a working-copy
  digest differing from their stored digest.
- **96** distinct SHA-256 strings are recorded inside them: **44** already portable, **13**
  machine-local, **39** pointing at untracked external artifacts. The 13 are enumerated with
  their portable replacements in `0060`'s correction table.
- `PROGRESS.md` contains exactly **one** `U+0008` and no other control byte below `0x20`
  apart from CR and LF.
- `SOURCE_SUFFIXES` is at `project_walk.py:47`; `PROJECTS_DIR_ENV` at `:42`.
- `.gitattributes` exists and covers `testdata/**`, `*.TcPOU`, `*.TcDUT`, `*.TcGVL`,
  `*.exp`, `backend/app/ui/vendor/**`. **This block adds nothing to it** (`0060`
  decision 5).

## Phases

1. **The convention.** `CLAUDE.md` evidence-integrity section, then
   `EVIDENCE_TEMPLATE.md`. Read both in full before editing — they are short, and
   `CLAUDE.md` is always in context anyway.
2. **The citations.** Two edits. Re-derive the line number first; if `SOURCE_SUFFIXES` has
   moved again, fix to what you measure and say so in the evidence.
3. **The control byte.** Fix, then re-run the full byte census over `PROGRESS.md` and
   record both the before and after counts. A census that reports zero is the passing
   result — say so explicitly, because a search finding nothing exits non-zero with empty
   stdout and that is easy to misread later.
4. **The Python-escape note** in `CLAUDE.md`.
5. **Preflight, then close.** Nine gates, exit 0. Two targeted fix attempts maximum.

## Exit criteria

1. `CLAUDE.md` states the stored-blob digest rule and the untracked-artifact exception,
   citing `0060`.
2. `EVIDENCE_TEMPLATE.md` states the same rule as an instruction to the session using it.
3. `project_walk.py:47` is cited correctly in both places that had `:46`; the correct `:42`
   citation is untouched.
4. `PROGRESS.md` contains zero control bytes below `0x20` other than CR and LF, proven by a
   census whose before-count was 1.
5. `CLAUDE.md` carries the Python `\b` note.
6. Preflight exits 0 and the row is ticked by `close-block.ps1`, not by hand.

## Out of scope — named and left

- **Any `.gitattributes` change.** `0060` decision 5 refused it explicitly and said a later
  block wanting it takes its own record. Adding it here is a halt.
- **Rewriting any file under `docs/verification/evidence/`.** `0060` decision 4 and
  `run-block` §4. The 13 stale digests stay where they are; `0060` is the correction.
- **Registering a `DEF-nn`.** `0060` decision 7 keeps `DEF-48` free.
- `README.md`, the guide, the version drift — all `P7R-B`.
- `DEF-47`, working in place (`0059` decision 6), the `/settings` stub,
  `supports_json_mode`, the five stub ViewModels, the `0003-python-packaging.md` addendum,
  and the standing environment cleanup. Unowned before this block and unowned after it.

## Halt conditions

- **`frontend/**` is frozen.** `0059` decision 8's exception was scoped to `P7-A` and is
  spent, exactly as `0055` decision 2 and `0058` decision 4 are. This block needs a
  **comment-only** change to `frontend/AutomationAI.Tests/WorkspaceProjectsTests.cs:392`.
  That is a bounded unfreeze and it is **not** granted by `0060`. **Put it to the operator
  at the session gate**, with the alternative stated plainly: leave the stale `:46` comment
  in place, fix only `P7-A.md:93`, and carry the `.cs` line as a candidate. Do not decide
  it in flight and do not treat this brief as the grant.
- Any edit that would touch a `run-block` §5 safety-critical surface — none is expected
  here; if one appears, the block has drifted.
- If `CLAUDE.md`'s evidence-integrity section turns out to already state a *conflicting*
  rule, halt and record the contradiction rather than picking a side. `0060` was written
  believing it states nothing on the question.
