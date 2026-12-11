# Block

**`P8R-F` — `close-block.ps1` counts prose as a push (`DEF-54`).**
Registered 2026-08-20 at `4b2157d` during `P8R-E`, after `-WhatIf` for `P8R-B` announced a
push number the brief, the row and `DEF-53` all contradicted. Brief authored 2026-08-20 in
a session that executed none of the three rows it wrote.

| Field | Value |
|---|---|
| Row | `PROGRESS.md:238`, Phase 8R |
| Lane | `L4` |
| Dep | — |
| Proof | `ev:m2-p8rf-push-number-anchor.txt` — row ships `proof:-`; set the pointer **by hand and last** |
| Record | **None expected.** A derivation fix inside a script, pinned by a new test, is reversible and adds no public contract. But see the note on care below: this script is the sole writer of a `done` tick |

Every line number and every count here was derived at
`387e9ae97d2bb40461571a9f610465f33a6220ee`, and the regex results were **measured, not
reasoned** — the numbers below came out of `powershell.exe` running against the real
ledger. **Re-derive before relying on one.**

## The defect

`scripts/close-block.ps1:367-370`:

```
$pushPattern = [regex]::Escape($BlockId) + '\s+push\s+(\d+)'
$existingPushes = [regex]::Matches($ledgerText, $pushPattern) | ForEach-Object { [int]$_.Groups[1].Value }
$pushNumber = 1
if ($existingPushes.Count -gt 0) { $pushNumber = ($existingPushes | Measure-Object -Maximum).Maximum + 1 }
```

`$ledgerText` is the **whole** of `PENDING_CI_RECORDS.md`. The pattern is anchored to
nothing. Any sentence anywhere in that file containing `<id> push <n>` is counted as though
it were an entry, and the next real push takes `max + 1` over prose.

Measured on the real ledger: for `P8R-B` the current pattern finds **6** matches
(`[1,3,2,2,2,3]`) where **2** entries exist; for `P5-A` it finds **11** (`[1,2,3,1,4,5,2,6,7,2,8]`)
where **4** entries exist.

## The cause is broader than `DEF-54`'s entry says, and the ledger diagnosed it three days ago

`DEF-54`'s register entry and this block's row both attribute the miscount to the failure
boilerplate at `close-block.ps1:453-456`, which writes *"Diagnose, then close `<id>` again
(which will open '`<id>` push N+1') once the fix is ready."* **That is one instance, not the
cause.** The cause is the absent anchor, and there is a second, earlier instance that the
boilerplate explanation does not cover.

**`PENDING_CI_RECORDS.md:45`** — the reinstatement note added when `0050` resumed cloud
pushes — contains the phrase *"applies again from `P5-A push 1` onward"*. Ordinary
governance prose, in the file's preamble, written by a human. It is why `P5-A`'s **first**
close was labelled `push 2`.

**And a `P5-A` session already worked this out and wrote it down.** `PENDING_CI_RECORDS.md:447-452`
carries a *"Numbering disclosure"* stating that the entry's `push 2` label was derived from
that phrase — *"prose, not a prior entry"* — that exactly one `P5-A` push had occurred, and
that the label was left as written *"because the script's future numbering counts the same
way"*.

**So this was correctly diagnosed on 2026-08-17, disclosed in the right file, and never
became a defect row or a board item.** It took until `P8R-E` on 2026-08-20 for it to be
registered. That is the durable lesson and it belongs in the evidence: **a disclosure is not
a defect record.** A note explaining a wrong number to the reader who trips over it obliges
nobody to fix it; only a `DEF-nn` with an owning row does.

### What is and is not `DEF-54` — check before assuming a gap is this bug

`close-block.ps1` and its numbering both entered the tree in **one commit**, `23e5a8d`,
2026-08-11 (`P0-B`). Derived with `git log -S` on both the pattern and the boilerplate
phrase; each returns that single commit.

Every ledger entry above `P0-B push 1` (`:397`) therefore had its number written **by hand**.
`W4 push 2` (`:52`) has no `push 1` beside it and **is not this defect** — it predates the
code. A session that "fixes" a pre-script gap is corrupting a historical record, and the
hard halt below covers it.

The instances actually attributable to the script, measured over all **28** block ids the
ledger's headers name. **The row's "already fired three times" is an undercount** — `P5-A`
was miscounted at all four of its closes and `P8R-B` at its second, so the true figure is
**five miscounts across two blocks**:

| Block | Header numbers | Reading |
|---|---|---|
| `P5-A` | `2, 4, 6, 8` | Four closes, four miscounts. The first from `:45`'s prose, the next three from the boilerplate each failed push wrote |
| `P8R-B` | `1, 3` | First close correct; second miscounted after push 1 failed |
| all 26 others | `1`, or consecutive from `1` | Unaffected |

## The row's proposed pattern is close, and measurably wrong in one place

The row suggests `(?m)^### .*<id> push (\d+)`. Anchoring to a header line is right. The
greedy `.*` is not: on `PENDING_CI_RECORDS.md:942`,

```
### CLEARED (superseded) — P8R-B push 1 (push failed; superseded by P8R-B push 3)
```

the greedy form backtracks to the **last** match on the line and captures **3** — the number
in the "superseded by" clause — rather than **1**, the entry's own label. Measured: greedy
returns `[3,3]` for `P8R-B` where the two headers are numbered 1 and 3.

Today that changes no outcome, because a maximum is taken and the higher number is a real
header anyway. It stops being harmless the moment a supersede note names a push that never
materialises — after which the script skips a number for a push that did not happen, which is
the same class of bug this row exists to remove.

## The em-dash is not available as an anchor — `board.ps1` already settled that

The obvious tighter anchor is the em-dash that separates a header's status from its label
(`### CLEARED — <id> push <n> (...)`), and `close-block.ps1:61` already holds
`$Dash = [char]0x2014` for writing it.

**Do not use it.** `board.ps1:375-377` records the reason, in the sibling script, for the
sibling rule:

> Match `'^### OPEN'` and never the em-dash that follows it: 5.1's `Get-Content` mangles
> em-dashes on an ANSI-codepage read, so a rule keyed to one fails on a platform quirk.

`board.ps1` states it twice — at `:165-168` and again at `:375-377` — and both of its ledger
scans obey it. A fix in `close-block.ps1` that keys on the em-dash would contradict a
deliberate, recorded choice in the one other script that reads the same file. It was tried
while authoring this brief, it works, and it is **rejected on that ground alone.**

## The fix, settled and measured

```
$pushPattern = '(?m)^###[^\r\n]*?' + [regex]::Escape($BlockId) + '\s+push\s+(\d+)'
```

Three properties, in the order they matter:

1. **`^###` anchors to an entry header**, so prose in the preamble, in an entry body, or in
   the failure boilerplate is not counted. Same anchor `board.ps1` uses, minus the status
   word, because this pattern must see `OPEN` and both `CLEARED` forms.
2. **`[^\r\n]*?` is lazy**, so each header yields **its own** label rather than a later
   number mentioned on the same line. This is what the row's `.*` gets wrong.
3. **No em-dash**, per the section above. `\s+push\s+` is kept from the current pattern
   rather than tightened to single spaces — strictly more tolerant, and it is already
   proven against every header in the file.

### Measured: red, green, and no historical number moved

Run against the real ledger and against a fixture carrying `close-block.ps1:453-456`'s
boilerplate verbatim:

| Case | Current | Fixed | Correct |
|---|---|---|---|
| Fixture: one cleared entry + the boilerplate naming `push 2` | next = **3** | next = **2** | 2 |
| Fixture: a superseded header naming a later push on its own line | `[1,3,3]`, next = 4 | `[1,3]`, next = 4 | 4 |
| Real ledger, **all 28 block ids** | — | — | — |

**On the real ledger, every one of the 28 blocks yields the same next number under both
patterns. `DIFFERS: 0`.** `P5-A` goes from 11 matches to 4 (`[2,4,6,8]`) and still yields 9;
`P8R-B` from 6 to 2 (`[1,3]`) and still yields 4.

That measurement is the direct evidence for the hard halt below: **the fix cannot renumber
anything, because it changes no derived number for any block already in the file.** Re-run it
in the block and put the table in the evidence — this is the single most reassuring artifact
this row can produce.

## Where the test lives, and why it is a Python test for a PowerShell bug

**Nothing under `scripts/` is checked by anything.** Derived: `preflight.ps1` runs seven
`Run-Gate` calls plus two inline gates — the nine `CLAUDE.md` names — and the two static ones
are `ruff check backend/` and `mypy backend/` (`preflight.ps1:73, 76`). CI's backend job runs
the same two (`.github/workflows/ci.yml:62-65`). **No linter, type checker or test reads
`scripts/**` today**, and `git grep -l close-block` over `backend/tests` and `scripts` returns
only the scripts themselves.

So the only gate that can guard this script is a **pytest module under `backend/tests/`**,
which both preflight and CI run. Suggested name:
`backend/tests/test_close_block_push_numbering.py`.

**Two engines, because the repository's own rule is to cross-check and record both.**

- **Always, on both matrix legs.** CI's backend job runs on `ubuntu-latest` **and**
  `windows-latest` (`ci.yml:41-44`). The test reads `scripts/close-block.ps1`, extracts the
  `$pushPattern` assignment, reconstructs the effective expression by joining its two
  single-quoted literals around `re.escape(block_id)`, and applies it to the fixture with
  Python's `re`. Every construct the settled pattern uses — `(?m)`, `^`, a negated class, a
  lazy quantifier, `\s+`, `(\d+)` — behaves identically in both engines, and **the test's
  docstring should say so**, because that equivalence is the assumption the whole approach
  rests on. Note the pattern's `\r` and `\n` live inside a PowerShell **single-quoted**
  string, so they reach the regex engine as the two-character escapes both engines want;
  a double-quoted string there would be a different bug (`CLAUDE.md`, Platform facts).
- **Additionally, on Windows only.** A `pytest.mark.skipif(sys.platform != "win32")`
  cross-check that runs the real pattern through `powershell.exe` against the same fixture,
  on the precedent of `test_llm_provider.py:47-51`'s `WINDOWS_ONLY`. This is what makes the
  claim true of the engine that actually runs in production rather than of a stand-in.

**The skip is a platform skip, not a weakened gate.** The Python assertion runs everywhere
and is the gate; the PowerShell leg is the cross-check. If the subprocess proves unreliable
in CI, **halt and report it** — do not quietly delete the leg and do not `xfail` it.

### The fixture

Inline in the test module, not a committed ledger file. It must carry **both** prose shapes,
because both are real:

1. The failure boilerplate sentence from `close-block.ps1:453-456`.
2. A preamble-style sentence naming `<id> push 1`, the `:45` shape.

And a **third assertion** guarding the fixture itself: that `close-block.ps1` still contains
the boilerplate phrase the fixture reproduces. Without it, a later edit to the script's
wording leaves a fixture quietly representing prose that no longer exists — a test that
passes about nothing, which is the failure shape this repository keeps catching.

## Edit this script with the care given to a gate

`close-block.ps1` is the **sole writer of a `done` tick and of a block's closing commit**.
The blast radius of a mistake here is every future close.

- Run `-WhatIf` and read the mode line before and after the change, on a block id with
  existing entries and on one with none. It is what caught `DEF-54` in the first place.
- **A change that makes a close skip or mis-write its ledger entry is worse than the
  miscount it fixes.** RC-3 exists because an unrecorded push is an unverifiable one.
- Touch the numbering derivation and nothing else in the file.

## Exit criteria

1. `scripts/close-block.ps1:367`'s `$pushPattern` is the header-anchored, lazy, dash-free
   form above. Nothing else in the script changes.
2. `backend/tests/test_close_block_push_numbering.py` exists, extracts the pattern from the
   script rather than restating it, and carries: the **red** case (the boilerplate fixture,
   which the current pattern miscounts), the **preamble** case, the **superseded-header**
   case, and the fixture-correspondence assertion.
3. The Windows-only `powershell.exe` cross-check exists and is a platform `skipif`, with the
   reason naming .NET regex semantics.
4. The evidence carries the **28-block regression table** as command output — every block id
   in the ledger, its next number under both patterns, and the `DIFFERS: 0` line. This is the
   proof that no historical number moved.
5. The evidence records the corrected causal account: the absent anchor, the `:45` preamble
   instance, and the `:447-452` disclosure that diagnosed it at `P5-A` on 2026-08-17.
6. `DEF-54`'s register entry is updated to closed against this block and its SHA, and its
   causal description is corrected from "the boilerplate at `:456`" to the unanchored
   pattern. Mind the append convention — a closure is **appended**, and the **last**
   `Status:` on the line is the live one.
7. `-WhatIf` output for at least two block ids is captured in the evidence, before and after.
8. Preflight exits 0. `proof:` is set **by hand and last**, and the turn is **not** ended
   between setting it and the tick.

**This block closes through `close-block.ps1` like any other** — which means it will open a
`P8R-F push 1` ledger entry using the pattern it just changed. Say so in the evidence: the
fix's first live use is its own close.

## Halt conditions

- **Do not renumber, rewrite, reword or "correct" any existing ledger entry.** The
  historical numbers stay as they are, gaps included. The operator was offered the option of
  editing a past failure record so a counter looked tidy and **declined it** at `P8R-E`. This
  is the row's hard halt and the regression table exists to prove it was honoured.
- **Do not touch `PENDING_CI_RECORDS.md:45` or `:447-452`.** They are the evidence for this
  block's causal account. Deleting the prose that caused the miscount would destroy the
  record and fix nothing — the pattern is the defect, not the sentence.
- **Do not key the pattern to the em-dash.** `board.ps1:375-377`, above.
- **Any other change to `close-block.ps1` → halt.** Its evidence writing, its staging
  assertions, its RC-3 entry construction, its RC-4 verdict commit and its tick are all out
  of scope.
- **RC-2 and RC-3's substance is not in scope** — one blocking watch per push, the entry
  opened before the push. This row changes how a number is derived, nothing about the rules.
- **`board.ps1`'s block-scoped OPEN-ledger rule is not in scope.** It reads `'^###\s+OPEN\b'`
  and is unaffected by this pattern; leave it alone.
- **No `pytest.mark.skip`, `xfail`, `# noqa` or `# type: ignore` to make the new test pass.**
  The platform `skipif` on the PowerShell leg is the one sanctioned skip and it is
  conditional on the platform, not on the result.
- **This brief does not confer `OBSERVED:`.** No hand-written observation may appear in the
  evidence (`run-block` §6).

## Out of scope — named and left

- **A static gate over `scripts/**`.** The finding that nothing checks these scripts is real
  and is the reason this test lives in `backend/tests/`, but adding `scripts/` to
  `preflight.ps1` or to CI is a separate row. It sits beside the same unowned finding for
  `installer/**`, which `P8R-E`'s evidence section 12 proved and which still has no row.
- **`board.ps1`'s ledger scans.** Correct as written, and deliberately so.
- **The `W4 push 2` gap** and every other pre-`23e5a8d` number. Hand-written, not this bug.
- **Making the ledger machine-parseable** — a structured header, a front-matter block, an
  index. A larger idea, worth a candidate row, and not something to start inside a
  one-pattern fix.
