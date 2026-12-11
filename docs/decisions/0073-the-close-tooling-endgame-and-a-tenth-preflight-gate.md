# 0073 — The close-tooling endgame: `DEF-37` and `DEF-55` adopted as row `P9-E`; the tooling gets a tenth preflight gate, hand-rolled and bounded to `close-block.ps1`

- **Block:** brief-authoring session, 2026-08-20, derived at `66d8bee` (no block open — the
  board stood at **67 done / 15 cut / 0 todo** when the gate was put; `board.ps1 -Check`
  `PASS: 82 rows`). Creates row `P9-E` on `0033` decision 3's precedent, rows created
  into the board by record. **The operator chose the fresh-session split** at this gate:
  this session authors the record, the brief and the row, and **stops**; a fresh session
  executes. That is `run-block` §1.3's mandate and this repository's dominant practice —
  chosen at essentially every `spec:-` gate from `P1-A` through `P8R-C`/`P8R-D`/`P8R-F`,
  and again at `P9-A` (`90d2313`); a dozen of those commits carry *"execution owed to a
  fresh session"* in their own subject lines. The **counter**-precedent is same-session
  execution, taken at `P5-A` and then three times running at `P9-B`/`P9-C`/`P9-D` under
  `0071`. So this gate **returns to the norm** after that run of three, and it is stated
  here only because a reader arriving from `0071` would otherwise expect the
  implementation to sit in this commit and read its absence as an abandoned block.
- **Model:** Opus 5. §11.2 routes lane `L4` to Sonnet, and routes PLAN work to the model
  of the lane being planned — Sonnet again. Opus exceeds that minimum, the safe
  direction. Noted here and owed in the executing block's evidence header, not hidden
  (the `0070`/`0071` shape).
- **Supersedes / amends:** retires the first bullet of `0022`'s *"Not decided here"* —
  *"Whether the close tooling gets a real test harness. Pester or PSScriptAnalyzer over
  `scripts/**`, wired into preflight as a tenth gate … It is the structural fix; this
  record takes the procedural one. **Not scheduled.**"* Decision 3 below schedules it,
  and decision 4 bounds it to less than that bullet imagined. Ends `DEF-37`'s and
  `DEF-55`'s *"open; candidate raised at …"* state (decision 1). `0022` is **not
  rewritten** — it is accurate about what it decided, and the drift would be in a later
  record claiming otherwise.
- **Related:** `DEF-37`, `DEF-55` (`MILESTONE_2_MASTER_OUTLINE.md` §1.3); `0022`
  (close-tooling ownership — the surface this block repairs, and the record that
  named this harness and left it unscheduled); `DEF-25` (the prior `close-block.ps1`
  defect whose fix — `Add-CloseStanza` — this block moves house and must not regress);
  `DEF-36`, whose **`stop-check.ps1` half** is the precedent `DEF-55` cites: a null
  `$LASTEXITCODE` was routed to the non-blocking path at `P4R-B`, and this record points
  the same guard the same way one script over;
  `0019`/`0050` (local-only, then the resumption that made the PUSH path live again —
  the path `DEF-55` lives in); `0060` (evidence digests, for the harness's own artifacts).

## Context

The board is empty again after `P9-B`, `P9-C` and `P9-D` closed green. The operator's
directive at this gate, verbatim: *"Let's finish any remaining defects."*

The register's live set was re-derived line by line rather than taken from the handoff —
each entry's **last** `Status:` is the live one, a closure being appended rather than
substituted. Of **42** entries, two are open **and actionable**:

| Defect | Raised | Substance |
|---|---|---|
| `DEF-37` | `P4R-B`, 2026-08-17 | `close-block.ps1`'s `git add` dies on git's `warning: LF will be replaced by CRLF` when the caller merges stderr — killing the close **between the tick and its commit** |
| `DEF-55` | `P9-A`, 2026-08-20 | `close-block.ps1`'s verdict branch cannot tell *"could not fetch the verdict"* from *"the run failed"* — it wrote a FAILURE ledger note for a run that had **succeeded**, and halted |

Two further entries read not-closed and are **not** defects to fix, stated here so a
later session does not re-derive them as work:

- **`DEF-20`** is a process condition, not a repair. Its structural remediation landed
  as `close-block.ps1` itself; its closing condition is a wave close with zero
  unobserved pushes, and its clock restarts at `P0-P`. Nothing to build.
- **`DEF-14`** reads *"Due before W9 (SWEEP-B)"*, and `SWEEP-B` is **`cut`**
  (`PROGRESS.md`, decision `0018` — no generated C# client in v1.0). The entry is
  dispositioned by a cut row and merely reads stale, the same shape `P8-E` corrected for
  `DEF-23` and `DEF-51` under `0068` decision 7. It is **out of `P9-E`'s scope** by the
  operator's answer at this gate and is left registered.

`DEF-48`'s underlying gap stays registered by `0062` decision 7's explicit choice and is
not reopened here.

**Both actionable defects are in one file, and neither blocks a running close** — so
`0022` decision 1's in-band allowance does **not** apply and cannot be stretched to
cover them. Its first condition is that the defect blocks *that block's own* close;
these have been sitting quietly for three days and one day respectively. They need a
brief that names the file, which is what this record authorises.

**They are also the same defect twice.** `DEF-37` is the closer believing a native
command's *informational stderr* means failure. `DEF-55` is the closer believing a
*missing* verdict means a red verdict. Both are the script trusting a channel that is
lying to it, and in both the guard points the wrong way — toward declaring failure on
an ambiguous signal, in a script whose failures land in the permanent record. `DEF-55`'s
own entry names the precedent: `stop-check.ps1` was fixed at `P4R-B` to route a null
`$LASTEXITCODE` to its **non-blocking** path for exactly this reason.

## Decision 1 — one row, `P9-E`, both defects, lane `L4`

Not two rows. They share a file, a failure family, and a fix mechanism (route the
ambiguous signal through a helper that reports three states instead of two). Two rows
would mean two closes against the same script, with the second editing a file the first
had just restructured — more risk, not less, and the second close would be running a
closer whose helpers had moved under it.

`P9-E` ships `spec:docs/plans/v1-slice/P9-E.md`, authored in this session and committed
beside this record. It ships **`proof:-`**: the reverse-drift rule fires on the proof
*pointer*, not on the file, so the executing session sets the pointer by hand and last,
then holds the turn to the tick.

Both register entries gain an ownership line in this session — `open, owned by P9-E` —
the `0066` shape for `DEF-51`. Neither is marked closed here; only the executing block
closes them, from its own measurements.

## Decision 2 — both fixes are fixed in shape here, so the executing session decides nothing

`0022` decision 1's fourth condition exists because **no automated gate covers these
files**. This block changes that (decision 3), but the fixes land *before* the harness
can have been proven, so the shapes are frozen here rather than left to a session
working inside a closer it is simultaneously editing.

**`DEF-37` — one guarded-native helper, every `git`/`gh` call site through it.**
The guard already exists in this file, at the nested preflight call (`b679cac`): save
`$ErrorActionPreference`, drop to `'Continue'`, run, capture `$LASTEXITCODE`, restore in
a `finally`. `DEF-37`'s own entry names the fix as *"give the `git add`/`git commit`
sites the same stderr guard."* It is implemented **once**, as a helper, and every native
call site is routed through it — the anti-drift pattern this file already uses three
times (`Get-EvidenceFileName`, `Set-ProgressRowDone`, `Add-CloseStanza`), each of which
exists because two paths had already drifted into two behaviours once.

The census is **25 executing call sites** at `66d8bee` — 21 `git`, 4 `gh` — at lines
226, 231, 238, 294, 348, 349, 351, 352, 356, 420, 421, 426, 427, 429, 436, 445, 448,
449, 486, 487, 553, 554, 556, 557, 562. Routing only the three sites `DEF-37` names
would leave twenty-two identically-shaped traps behind a fix that claims to have removed
them.

**That census was taken with PowerShell's own parser, and the brief requires the
executing session to re-take it the same way** — `[System.Management.Automation.Language.Parser]::ParseFile`,
filtering `CommandAst` nodes whose `GetCommandName()` is `git` or `gh`. **A text search
answers a different question and answers it wrongly:** a line-wise match for `git `/`gh `
returns **39** lines against the parser's **25**, and the 14-line difference —
`31, 137, 207, 233, 414, 415, 428, 442, 452, 472, 501, 502, 538, 539` — is entirely
comments and quoted strings. Among them `:414`/`:415` are the `-WhatIf` push preview,
`:428`/`:442` are operator-facing halt messages naming commands to run by hand, and
`:472`/`:501`/`:502`/`:538`/`:539` are prose written verbatim into evidence files and
ledger entries. Rewriting any of those 14 is a regression disguised as thoroughness, and
grep cannot tell them apart from the real thing. This repo has been bitten by exactly
this shape before — `P1-B`'s zero-count census, `git status --porcelain` on a gitignored
path — where the convenient check is the one blind to the question.

**`DEF-55` — verdict resolution reports three states, not two.**
The current branch is `if ($verdict.conclusion -ne 'success')` at `:460`, which folds
*unfetchable* into *red*. It becomes a helper returning `Success` / `Failure` /
`Unavailable`:

- the verdict fetch is retried on failure — **3 attempts, 5 seconds apart**, a bound
  named here so it is not invented at 2am;
- a fetch that never yields a conclusion (non-zero `gh` exit, unparseable JSON, or a
  `conclusion` that is null or empty) resolves **`Unavailable`**;
- `Unavailable` writes a ledger note saying **verdict unavailable — network**, naming the
  run id and the attempts, and halts. It **never** writes a `Conclusion:` line the run did
  not produce, and never renders `**` around an empty string;
- a fetched non-`success` conclusion resolves `Failure` and takes the existing branch
  unchanged.

`gh run watch`'s exit code stays recorded but stays **non-authoritative** — the script
already says so on its face at `:452` (*"Verified verdict (gh run view, not the watch
transcript alone)"*), and `DEF-55` is what happens when a null result is nonetheless
allowed to speak.

## Decision 3 — the harness is hand-rolled, and this is the deviation from what `0022` named

`0022` named *"Pester or PSScriptAnalyzer."* Measured on this machine, at this gate:

| Command | Result |
|---|---|
| `Get-Module -ListAvailable -Name PSScriptAnalyzer` | **no output — not installed** |
| `Get-Module -ListAvailable -Name Pester` | **3.4.0 only**, `C:\Program Files\WindowsPowerShell\Modules\Pester\3.4.0\Pester.psd1` |
| `$PSVersionTable.PSVersion` | `5.1.19041.6456` |

Pester 3.4.0 is the 2016 version Windows ships. Its assertion dialect is `Should Be`,
not the `Should -Be` of every current example, and its faking support is too weak for
the case `DEF-55` most needs tested — a fetch that fails the way a network failure fails.
A future session reading those tests would be reading a dialect the documentation no
longer teaches, in a repository whose whole discipline is that a record must be
re-derivable by someone who was not there.

Pester 5 would have to be installed from PowerShell Gallery. That makes it the **first
dependency in the push gate that does not come from a hashed lock file** — this repo
installs Python packages via `uv pip install --require-hashes -r backend/requirements.lock`
precisely so that a gate cannot change underneath it — and it breaks the offline-first
premise the product is built on.

**So: hand-rolled.** `scripts/tests/close-block.tests.ps1`, with its own small assertion
helper, in the repository, pinned by being our own code. The precedent is already here
and load-bearing: `board.ps1 -Check` is a hand-rolled validator enforcing a rule set no
framework knows about, and `0023` is the record of what happened when *its* rule set and
its spec disagreed. The cost is named rather than waved past — roughly thirty lines of
assertion plumbing we maintain, and a record (this one) that must say why the framework
`0022` named was not used, so the next reader does not treat it as an oversight.

**`0022` is not weakened by this.** Its decision 1 allowance and its four conditions are
untouched. What changes is the premise its fourth condition compensates for — *"no
automated gate covers these files"* — which becomes false for `close-block.ps1` and
stays true for the other three.

## Decision 4 — coverage is bounded to `close-block.ps1`; the other three are a candidate

`0022` treats `close-block.ps1`, `board.ps1`, `write-evidence.ps1` and `stop-check.ps1`
as one surface. The harness covers **`close-block.ps1` only**.

It is the file that has now produced **five** defects purely by being used for real —
the evidence-naming bug at `3598483`, the `NativeCommandError` at `b679cac`, `DEF-25`,
`DEF-37`, `DEF-55` — and it is the only one of the four that writes a `done` tick, opens
a ledger entry, or pushes. Covering `board.ps1` properly means covering a validator with
its own documented rule set and its own history of spec divergence (`0023`), which turns
a two-defect repair into a multi-session project while the two open defects wait behind
it.

The remaining three become a **candidate row in `PROGRESS.md`**, named and unowned. Not
scheduled here, and deliberately not smuggled into `P9-E`'s scope.

## Decision 5 — the testable helpers move to `scripts/close-block.lib.ps1`

`close-block.ps1` executes top to bottom the moment it is loaded, so a test cannot
dot-source it without triggering a real close. Two shapes were put; the operator chose
extraction.

The pure helpers — `Get-EvidenceFileName`, `Set-ProgressRowDone`, `Add-CloseStanza`, plus
the two new ones from decision 2 — move into `scripts/close-block.lib.ps1`, which
`close-block.ps1` dot-sources. Behaviour is unchanged; the tests load the lib and never
the closer.

The alternative — a `-LoadOnly` switch making the closer return after defining its
functions — was rejected on the merits: a three-line diff to a file edited with
gate-level care is genuinely attractive, but it leaves the closer permanently carrying a
parameter that exists only for testing, on a script whose `param()` block is read by
every future session as the contract for how a block closes.

**One consequence that must be handled, not discovered.** `Fail` ends in `exit 1`. In a
dot-sourced lib under a test host, `exit` kills the test run — the harness would report
green by dying. So: **lib functions signal failure by `throw`**, with their message text
unchanged; `close-block.ps1` converts a thrown lib error into the existing `Fail` shape
(`HALT: <message>`, exit 1). The two `Fail` calls inside `Add-CloseStanza` are the only
existing sites affected. The tests assert the throw, which is strictly more than the
current code permits anyone to assert.

## Decision 6 — the gate is blocking, preflight becomes **ten** gates, and five live claims change

A gate that does not block is not a gate. The tooling tests run as preflight's tenth
gate through the existing `Run-Gate` helper, which checks `$LASTEXITCODE` and exits 1 —
so a red harness stops a push, which is the entire point.

Two premises make this safe rather than expensive, both measured at this gate:

- **CI never runs `preflight.ps1`.** A sweep of `.github/workflows/` returns exactly one
  hit, and it is a comment. The gate is local to this machine's PowerShell 5.1, so no
  runner needs anything installed. It also means the harness is **not** enforced in CI,
  which is stated here so nobody later assumes otherwise.
- The harness is pure PowerShell over fixtures in a temporary directory. It adds
  seconds, against a preflight that already outruns a 600-second foreground timeout on
  pytest, mypy, a .NET build and 16 xUnit tests.

**"Nine gates" is asserted in exactly five live places**, derived at `66d8bee` over
`CLAUDE.md` and `scripts/*.ps1`. The block changes all five and nothing else; touching
anything in the second table is a halt line:

| Must change | Why |
|---|---|
| `CLAUDE.md:146`, "Before any push" step 1 | It is the instruction sessions actually follow |
| `close-block.ps1:330`, `:504` — `$preflightResult` | Machine-written verbatim into every future evidence file — a stale count here forges a record |
| `close-block.ps1:406` — the inline `SkipPreflight` ternary-equivalent | Same string, written into the **ledger entry**; it drifts from the other two if missed |
| `close-block.ps1:259` — the `NativeCommandError` comment | Explains why the preflight call is guarded; a comment that miscounts the thing it explains is how the next reader loses trust in it |

`preflight.ps1` itself asserts no total — its gates are numbered in comments, so gate 10
is an addition, not an edit to a claim.

| Must NOT change | Why |
|---|---|
| `CHANGELOG.md` history | Frozen surface (`run-block` §4); it describes a period when there were nine |
| `PENDING_CI_RECORDS.md` past entries | Same — a closed ledger entry records what was true at its push |
| Block briefs `P1-E` … `P8R-E` | Historical records of their own moment |
| `BLUEPRINT_V2_5.md` §11's nine-gate line | **Read-only** (`CLAUDE.md`). It goes stale on this block and is **recorded as drift, not edited** — joining the drift list the `P9-D` handoff already carries |

The recurring cost — a hard-coded gate count in three machine-written strings that
falsifies itself every time a gate is added — is real and is **not** fixed here. Having
`preflight.ps1` publish its own gate count for `close-block.ps1` to cite is the
structural answer; it is named as a candidate and left unscheduled, deliberately, so
this block does not grow a second refactor inside the first.

## Decision 7 — what closes what

- **`DEF-37` closes** when every executing native call site in `close-block.ps1` runs
  through the guarded helper, and the harness contains a test that **fails against the
  unguarded form and passes against the guarded one** — the red-first proof, in the
  harness rather than in a scratch file, so it keeps proving it on every future preflight.
- **`DEF-55` closes** when verdict resolution reports three states, and the harness pins
  all four cases (fetch throws; conclusion empty; conclusion `failure`; conclusion
  `success`) with no network involved.
- **`0022`'s "not scheduled" harness bullet is retired** when `scripts/tests/close-block.tests.ps1`
  exists, runs as preflight gate 10, and a captured red-then-green transcript for both
  defects is in the evidence file.
- **`P9-E` closes** by `close-block.ps1` — using, on its very first real run, the closer
  this block just restructured. That is not a hazard to be avoided; it is the field proof,
  and it is the same standing the `DEF-25` fix took at `P1-C`. The `-WhatIf` preview
  before the real close is where a regression in the moved helpers surfaces, and it is
  **mandatory** for this block whatever the house habit is elsewhere.
- **Nothing here declares v1.0 complete.** `0071` decision 7 returns that question to the
  operator once the product defects are closed; they are, and `P9-E` closes the tooling
  ones. The question stands at the next empty-board gate, unprejudiced by this record.

## Not decided here

- **The other three tooling scripts' coverage** (decision 4). A candidate row, unowned.
- **Whether `preflight.ps1` should publish its gate count** rather than have it
  hand-copied into three strings in `close-block.ps1` (decision 6). A candidate row.
- **`DEF-14`'s stale entry** — dispositioned by a cut row, out of scope by the operator's
  answer, left registered and untouched.
- **`DEF-20`'s closing condition.** Unchanged; it measures from `P0-P` and no session may
  close it by assertion.
- **Whether the PUSH path's `-WhatIf` should exercise the verdict helper.** `-WhatIf`
  deliberately makes no `gh` call, so the new helper is unreachable under it; the harness
  covers it instead. Worth revisiting only if a third verdict defect appears.
