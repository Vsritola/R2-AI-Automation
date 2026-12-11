# 0049 — The repository record, two rule collisions, and where the tag points

- **Date:** 2026-08-17
- **Status:** accepted
- **Block:** `P4-C2` (brief-authoring session). Authors
  `docs/plans/v1-slice/P4-C2.md` and sets the row's `proof:` field. Executes nothing.
- **Model:** Opus 5 (`V1_SLICE_MASTER_PLAN.md` §11.2 routes a PLAN brief to the planned
  block's lane; this one plans a PLAN row, as `0048` did).
- **Supersedes / amends:** `MILESTONE_2_MASTER_OUTLINE.md` §7 item 4 — **once and
  narrowly**, for one file and three bounded edits (decision 1). Nothing else frozen is
  touched.

## Context

`P4-C2` is the last unticked non-`cut` row on the board and the slice's terminal act. It
was created into the board by `0048` decision 1 when `P4-C` was split, and it carries the
repository's own paperwork plus the `v1.0-slice` tag.

The row was `spec:-`. The operator was asked the `run-block` §1.3 fork and chose
author-then-execute — the **twenty-seventh** consecutive time — so this session authored
the brief. Splitting the row a second time was offered in the same question, with the size
measurement attached, and declined.

Four findings during authoring needed operator decisions. Two are genuine
record-versus-record collisions that `CLAUDE.md`'s halt rule reserves to the operator; two
shape how the record reads. All eight answers are recorded verbatim below because the row
carried no brief when the session opened, and a record is where a gate answer survives.

## The gate — questions and answers, 2026-08-17, against `ce7d188`

Two interruptions. The first four were the standing session gate; the last four were
raised by this session's verification.

1. **Proceed with `P4-C2`, as restated?** — *"Yes, proceed"*.
2. **Brief, or operator-directed at the gate?** — *"Write the brief now, execute next
   session"*. The `P2R-A`/`P1-A2`/`P0-P` PLAN-row counter-precedent was named and not
   taken; a third option, splitting the row into documents and tag, was offered with the
   measurement behind it and declined. **Twenty-seventh** consecutive.
3. **Helper agents?** — *"Solo"*. Read-only helpers were offered for the changelog's
   reading half and declined. An "ultracode" harness default was signalling for
   multi-agent fan-out and was named in the question; the operator's per-session answer
   overrides it, and lane discipline would have stood regardless.
4. **Model?** — *"Opus 5"*.
5. **The forbidden-file collision?** — *"File it away, lift the rule once"*. See decision 1.
6. **Does `BLUEPRINT_V2_4.md` move to `docs/history/`?** — *"Leave it at the top level"*.
   See decision 2.
7. **Does the slice get its own changelog release heading?** — *"Give the slice its own
   heading"*. See decision 3.
8. **How dense are the eight phase entries?** — *"Full narrative, about 50 lines each"*.
   See decision 4.

## Decision 1 — §7 item 4 is lifted once and narrowly, for one file and three edits

`MILESTONE_2_MASTER_OUTLINE.md:438` (§7 item 4) forbids editing
`docs/verification/m1-tier2-checklist.md`, everything under
`docs/verification/evidence/` except a session's own new files, and `BLUEPRINT_V2_4.md`.
Its `P0-K` amendment reaffirms it in as many words: *"The list itself still binds ...
`docs/verification/m1-tier2-checklist.md` in particular is still forbidden."*

`V1_SLICE_MASTER_PLAN.md:808` (§9's disposition table) orders that same file `git mv`'d
into `docs/history/` with a `HISTORICAL — superseded at <sha>` banner, and `P4-C2`'s row
names it among the five.

**Two live records, pointing opposite ways, on the same file.** The `P0-K` reaffirmation
is *later* than the disposition table, so seniority does not settle it. This is the
"genuine plan-versus-reality contradiction" `CLAUDE.md` reserves for the operator, and it
was put rather than resolved in flight.

**Accepted: file it away, and lift the prohibition once and narrowly.** The lift is
legitimate for the same reason `0020` Decision 7's was, in the same document
(`MILESTONE_2_MASTER_OUTLINE.md:471`, *"This prohibition is lifted, once and narrowly"*):
§7 item 4 exists to stop a session quietly rewriting an M1 audit artifact to suit itself.
A dated `HISTORICAL` banner, with every other byte unchanged, is the change announcing
itself — the opposite of what the rule guards against.

**The lift is bounded to exactly three edits on exactly one file:**

1. the `git mv` into `docs/history/`;
2. the `HISTORICAL — superseded at <sha>` banner at the top;
3. repointing the dangling `HANDOFF_TO_PLAN.md` reference at roughly `:245`, reported by
   `P0-K` and never fixed *because of this rule* (candidate at `PROGRESS.md:448`).
   `HANDOFF_TO_PLAN.md` was confirmed absent from disk this session.

**Everything else on §7 item 4's list is unaffected and still binds** — the evidence
directory in particular. A later session reading this record should read it as one
file, three edits, and no precedent for a fourth.

## Decision 2 — `BLUEPRINT_V2_4.md` stays at the repository root

`0048`'s "Not decided here" left this to `P4-C2`. Answered: it does not move.

It is cited by root path across the decision records and in `CLAUDE.md`'s own file table.
Those records are frozen and cannot be repointed, so a `git mv` converts dozens of live
citations into dead ones and buys a tidier root. `BLUEPRINT_V2_5.md` already declares V2.4
superseded in text, so nothing about its location misleads a reader. It is also on §7
item 4's list, and decision 1's lift does not extend to it.

`CLAUDE.md`'s existing statement — V2.4 *"stays on disk as the unmodified original"* —
therefore remains literally true, and no edit to it is owed on this account.

## Decision 3 — the slice gets a changelog release heading, inserted, never rewritten

`CHANGELOG.md` has thirteen `###` entries under `## [Unreleased]` (`:7`) and
`## [0.1.0] - 2026-07-28` at `:708`. Its newest entry is the graph store, 192 commits ago.

**Accepted: insert `## [1.0.0-slice] - <UTC date>`** between `## [Unreleased]` (kept, left
empty) and the existing newest entry, with the eight phase entries under it. A reader then
sees what the tag contains without running git.

**It is a pure insertion. No existing line is rewritten** — `run-block` §4 names
`CHANGELOG.md` history among the frozen surfaces where a finding is reported and never
applied, and the thirteen pre-slice entries fall under the new heading by position rather
than by being edited, which is correct: they are ancestors of the tagged commit.

The alternative — leave everything under `[Unreleased]` — was offered and declined. It is
literally true (nothing has shipped to a user) but leaves the tag as the only place its own
contents are recorded.

## Decision 4 — eight full-narrative phase entries, at the density the existing file uses

`V1_SLICE_MASTER_PLAN.md:992` (§13 item 7) wants *"one phase-level entry per phase, not per
block"*. The board has eight phases: 0, 0R, 1, 2, 2R, 3, 4, 4R.

Two densities were put. **A compact entry of ~20 lines per phase — roughly 160 lines —
was this session's recommendation and was declined.** The operator chose the **full
narrative, ~50 lines per phase, roughly 400 lines**, matching the 30–90-line density of
the file's existing per-block entries.

Recorded plainly rather than smoothed, because it is the block's dominant cost and the
recommendation went the other way. The stated risk was duplication drift against the board
rows and the decision records, and the possibility that the block does not fit one
session. The brief absorbs the second risk by ordering the changelog **first**, when
context is freshest, and by committing at every phase boundary so an overrun hands off
cleanly instead of leaving a half-written tree.

**The reverse-drift constraint that makes that safe:** a session ending before the close
must not have written the evidence file, or `board.ps1 -Check` fails on an evidence file
existing for a row that is not `done`. The brief states the two legal ways out (write it
only in the closing phase, or register a `- partial:` line).

## Decision 5 — the tag is placed after the close commit, and its proof is committed after the tag

Reversible and adding no public contract, so `V1_SLICE_MASTER_PLAN.md` §6.4 permits
deciding it in flight; recorded here because the tag is the slice's terminal act and
`0048` answer 4 already fixed that it is **local**.

**Placed after the close.** `close-block.ps1` writes the evidence stanza, ticks the row and
commits. A tag placed before that would point at a tree whose own `PROGRESS.md` still shows
the slice's last row as `todo`, so an engineer checking out `v1.0-slice` would read the
slice as unfinished.

**Its proof is committed after it.** The evidence file gains the tag's `git tag -n`,
`git rev-parse` and `git cat-file -p` output in one small post-close commit. This is RC-4's
shape one level down — a verdict cannot be committed by the thing it verifies — and the
repository has done it once already: `ec82380` sits directly on top of `P0-K`'s own close
commit `b9a1452` for exactly this reason. Appending does not disturb `board.ps1 -Check`,
whose rule is that the evidence file **contains** the SHA its proof field cites.

The tag message file is written **BOM-free**, for the same reason `git commit -F` requires
it under PowerShell 5.1.

## Decision 6 — two `CLAUDE.md` edits enter scope, named so they are not read as creep

`V1_SLICE_MASTER_PLAN.md` §13 item 4 makes `CLAUDE.md` a documentation deliverable of this
work. Two items enter `P4-C2`'s scope that its row text does not name, both justified by
the same fact: **this is the last row on the board, so a candidate left unowned here has no
future owner.**

1. **`CLAUDE.md:47`'s read-discipline line** still names only `BLUEPRINT_V2_4.md`. The
   candidate at `PROGRESS.md:273` — raised by `P4-C`, which was scoped to a single pointer
   row and left it deliberately — says in its own text *"Natural owner is `P4-C2`"*.
2. **The bash-quote truncation trap is absent from `CLAUDE.md`'s platform facts.** One
   unbalanced quote in a long bash evidence-assembly script makes bash mis-parse, silently
   drop whole sections, and still exit 0; measured at `P4-C`, where a 642-line assembler
   produced a file missing its header and four sections at exit 0. It was found after that
   block's candidates commit had landed, so it has no candidate bullet and no owner. The
   executing session performs the exact operation it governs, twice.

**Not taken:** the `0003-python-packaging.md` addendum (`PROGRESS.md:281`). Amending a
frozen decision record is a different act from a pointer sweep, and `0048` called it
genuinely unowned and out of `P4-C`'s scope. It stays a candidate.

## Decision 7 — the row's `proof:` field is set before it can be used

The row carried `proof:-`. `close-block.ps1:79-87` reads a bare `proof:ev:<file>` field to
choose the evidence filename and **falls through to a generated name**
(`m2-p4c2-close.txt`) when it cannot find one. The substantive evidence the block writes
during execution would then carry a different name from the file the close appends its
stanza to — the `DEF-25` failure shape, which `0022` fixed for content but which a bare
proof field reintroduces by filename.

Set at authoring to `proof:ev:m2-p4c2-repository-record.txt`. This is the same
strengthening `0048` decision 5 applied to `P4-C` and `P4-B` applied on the `P1-E`
precedent, done here for the filename rather than for `Test-Path` weakness.

## Consequences

- `P4-C2` gains a committed brief and a working proof field. It remains the only unticked
  non-`cut` row, and the board stays at 54 rows — no row is created by this record.
- `MILESTONE_2_MASTER_OUTLINE.md` §7 item 4 has a second narrow exception on its record,
  the first being `0020` Decision 7 against item 9. Both are bounded and both say so.
- Four candidates become retirable by `P4-C2`'s execution: the root-file disposition
  (`PROGRESS.md:438`), the dangling pointer (`:448`), the `parsers/**` lane row (`:545`),
  and `CLAUDE.md:47`'s read-discipline line (`:273`). A candidate is retired by the block
  that discharges it, not by this record.
- `DEF-37` and `DEF-38` stay open and unowned by this row. `DEF-37` is worked around
  (Bash, OS-level redirect), not fixed.
- After `P4-C2` closes, **the board has no unticked non-`cut` row.** Nothing in this record
  decides what follows.

## Not decided here

- **What the eight changelog entries say.** Density and heading are fixed; content is the
  executing session's, from the board rows and the decision records.
- **What the `HISTORICAL` banners say verbatim.** `0048` left this open and it stays open;
  the disposition table specifies `HISTORICAL — superseded at <sha>` and the wording around
  it is the executing session's, with the `<sha>` derived per file rather than blanket.
- **Whether the outline's §4/§4.1 wave tables are moved or deleted.** The row says moved
  and that stands; `P0-K`'s deletion precedent for `M1_VERIFICATION_REPORT_From_Fable.md`
  is noted in the brief and not taken.
- **What v1.1 is, or whether there is one.** Out of scope for the block that ends v1.0.
- **Whether cloud pushes resume.** Unchanged and operator-only, per `0019`.
