# CLAUDE.md

Contract for agents working in this repository. The human-facing equivalent is
`START_HERE.md`; do not duplicate content between them.

## What this project is

An offline-first tool for industrial automation engineers. It parses TwinCAT
Structured Text (including `.TcPOU` / `.TcDUT` / `.TcGVL` XML containers), builds a
code graph, and uses an LLM to write changes back into the original XML losslessly.
Python 3.11 + FastAPI backend on `127.0.0.1`; a C# WPF solution exists but is **frozen
in v1.0** (decision `0018`).

## The one rule that matters most

**Halt, do not improvise.** If a decision record, a contract, or a block brief does not
determine what you need, **stop and hand back**. Do not guess. A guess lands in a
frozen surface and three later blocks build on it. This has fired correctly before
(block W5-F) and that was the system working.

The bar, per `V1_SLICE_MASTER_PLAN.md` §6.4: you **may** decide in flight any choice
that is **reversible** and **adds no public contract**, provided you name the test that
pins it and record it. **Halt** for anything touching a frozen HTTP envelope, the
graph store's *write* surface, or a genuine plan-versus-reality contradiction.

**That latitude does not apply to safety-critical surfaces** — interlock, auth/token,
Job Object, path guards, the apply/serialization gate, MCP exposure, and the
untrusted-content declaration in the system prompt (prompt-injection hardening,
`0031` decision 5). Those halt and take
a decision record however reversible the change looks (decision `0020` Decision 6,
re-expressing `0008` §2.2 rule 3 after its old enforcement point was retired).

## Where things live

| Thing | File |
|---|---|
| **What to do next** | `PROGRESS.md` — the only task-state file |
| Why the plan is shaped this way | `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` |
| Frozen answers | `docs/decisions/` (`0001` onward). **Not `docs/adr/`** |
| **How to run a block** | `.claude/skills/run-block/SKILL.md` — the session procedure |
| Defect register | `MILESTONE_2_MASTER_OUTLINE.md` §1.3 |
| Governance, RC-1…RC-4 | `MILESTONE_2_MASTER_OUTLINE.md` §7 |
| Pushes owing a CI verdict | `docs/verification/PENDING_CI_RECORDS.md` |
| What v2 holds, by index | `ROADMAP.md` — points at the six backlog lists, never copies them; counts there are derivation-dated (record `0077`) |
| Proof a gate ran | `docs/verification/evidence/*.txt` |
| Product spec | `BLUEPRINT_V2_5.md` — **read-only**; supersedes `BLUEPRINT_V2_4.md`, which stays on disk as the unmodified original. V2.5 folds in `0017` and `0018` rather than being overridden by them; any *later* record still governs where they disagree |

**Do not read `BLUEPRINT_V2_5.md`, `BLUEPRINT_V2_4.md` or `MILESTONE_2_MASTER_OUTLINE.md`
whole.** They are 356, 304 and 587 lines. **V2.5 is the one you will reach for** — it is
the live product spec and the longer of the two blueprints — and it is the one this line
did not name until `P4-C2`. Grep the section you need and read with `offset`/`limit`.

## There is no issue tracker

This repository does **not** use GitHub Issues. Never run `gh issue create`,
`gh issue list`, `gh issue view`, `gh issue comment`, or `gh issue close` here. Work
items are rows in `PROGRESS.md`. See `docs/agents/issue-tracker.md`.
`gh run view` / `gh run watch` / `gh run list` are used constantly and are fine.
There are **no triage labels** — dispositions go in the `DEF-nn` register.

## How work runs — skills, not modes

The Cline Plan/Act/Architect model is **retired** (decision `0020`). There are no
`S1`/`S2`/`S3` stages, no Act-versus-Plan mode, and no `Cline_Rules_*.md` file to load —
those lived outside this repository and no session reads them. If a document you are
reading assumes a mode switch, it is describing a period that ended; check `0020`.

**`.claude/skills/run-block/SKILL.md` is the session procedure.** Read it when you start,
close, or halt a block. Model routing: `V1_SLICE_MASTER_PLAN.md` §11.2 for v1-era rows
(through `P11-A`); `0080` decision 5 for Phase 12 onward (Opus 5 default, Fable 5 as the
recorded escalation, frontier floor for safety-critical surfaces) — and nothing else.

Skills are adopted **subject to constraints**, and the constraints are binding. The two
that will bite silently:

- **`/do` may not push, may not commit a status field, and may not close a block.** Its
  own protocol pushes after each verified phase and commits on a verification pass. Here
  `scripts/close-block.ps1` owns the push and is the sole writer of a `done` tick
  (`0019`'s no-push mode ended at `0050`; the constraint never depended on it). It also
  **may not fan out parallel writers into lane L1**.
- **`/learn-codebase` is for first-contact sessions only.** It instructs reading every
  source file in full; Context economy below says the opposite and **wins**.

Full set and the rest of the constraints: `run-block/SKILL.md` §4.

## Record rules — these are not optional

- **RC-1** — cite a **block id and commit SHA**, never a document path. A handoff path
  resolves to different text within a week.
- **RC-2** — every push is followed by **exactly one** blocking
  `gh run watch <id> --exit-status`, in the same session. No polling loops.
- **RC-3** — the ledger entry for a push is opened **before** the push. Recording
  *"Run id: not yet assigned at commit time"* is a true statement of state, not a
  placeholder. `<TBD>` or `XXXXXXX` is a hard failure.
- **RC-4** — a CI verdict cannot be committed by the push that produced it. Commit the
  verdict **locally and unpushed**; the session ends `ahead 1` with a clean tree. That
  is the designed terminal state. The next session pushes it first.

## Evidence integrity

- Evidence files are **machine-written**. Pipe real command output into them. The only
  hand-written content is a header block and a `RESULT` line restating a value already
  present verbatim in the same file.
- **Never record a result from a command you did not actually run.** If something
  cannot run, write `BLOCKED: <reason>`. A captured failure is acceptable; a fabricated
  pass is not.
- Record the **exit code** of any command whose *absence* of output is the evidence. A
  search that finds nothing exits non-zero with empty stdout — that is the passing
  result, and say so explicitly so the record cannot be misread later.
- `git status --porcelain` proves nothing about a **gitignored** file. Check with
  `git check-ignore -v` first and label the limitation.
- **A `RESULT` line must restate output its own command produced *at its own moment*.**
  A live filesystem check re-run at assembly time answers about the wrong moment — the
  block itself changed the tree, so `ls -d docs/history` says "exists" *because this
  block just created it*. Ask the pre-block state instead: `git ls-tree <base> --
  <path>`. And verify the assembled file **structurally** — section count, first and
  last line, each `RESULT` read against the output above it — then regenerate rather
  than patch if any pair disagrees. Bit `P4-C2` twice in one session; promoted from
  session memory at `0050` decision 8.
- **A digest names the file as the repository stores it, not your working copy.** For a
  tracked artifact, take the SHA-256 over the **stored blob** and publish the command
  that regenerates it beside the number: `git show <ref>:<path> | sha256sum`. A
  working-copy digest is machine-local and is **not evidence** — a reader cannot
  reproduce it from the commit the record cites, and under `core.autocrlf=true` it
  already differs from the stored form for 87 of the 101 files under
  `docs/verification/evidence/` as measured at `0060` (the directory has since
  grown). **The blob does not exist until the artifact is
  staged**, so `git add` the artifact *before* digesting it; a digest taken first
  silently records the working-copy number again. An **untracked** artifact keeps its
  on-disk digest and the record **says it is untracked** — reproducible only alongside
  the artifact itself, a limitation to be labelled rather than a defect to be fixed.
  Decision `0060`, which also carries the portable values for the 13 machine-local
  digests already recorded; those files are **not** rewritten.

## Lanes — single writer

`backend/app/graph/**` and `backend/app/routes/ingest.py` are **lane L1, strictly
serial**. One writer, ever. Two agents making locally-correct changes to the same seam
produce a coherent-looking module nobody designed, and preflight passes either way.

**No skill or subagent fan-out writes L1.** `/do`, `/pathfinder` and workflow fan-outs
parallelise by design and know nothing about a serial lane — and because preflight passes
either way, this failure is silent by construction. Reads may fan out; writes may not.

`frontend/**` is **frozen** in v1.0. No block writes to it.

## Before any push

1. `powershell.exe -ExecutionPolicy Bypass -File .\scripts\preflight.ps1` — ten gates,
   must exit 0. If it exits non-zero and printed **no** `Gate Failed:` line, it was
   Gate 0 (`dotnet` not on PATH); Gate 0 has no try/catch and dies silently.
2. Two targeted fix attempts maximum, then halt. **Never** weaken a gate — no
   `pytest.mark.skip`, no `xfail`, no `# noqa`, no `# type: ignore`, no deleted
   assertion — to make it pass. Record the conflict and stop.
3. Assert the staged set by derivation, not from memory. Halt on any unexpected path,
   any `*.db` / `-wal` / `-shm`, or any missing expected file.
4. **`forbidden` beats `write_set`.** `scripts/tools/brief_check.py staged-check` tests every
   staged path against the brief's `forbidden` globs first and refuses on a hit before
   `write_set` is consulted (`brief_check.py:573-584`), so a path that appears in both lists
   is refused: when a gate record opens a forbidden path to a block, take it OUT of
   `forbidden` in the same edit that puts it INTO `write_set`. Four consecutive records had
   to make that correction after the fact (`0148`, `0150`, `0153`, `0154` decision 2).
   Written at `P16-M` by `0161` decision 10, discharging `0154` SO-3.
5. **A preflight failure you did not cause is measured before it is re-run.** A session that
   meets a gate failure its own change cannot explain re-runs the failing test or gate alone,
   several times, and records the rate, before re-running preflight whole -- a gate that
   passes at random is a coin flip, not a pass (`DEF-68` was one; `0154` decision 2 and
   SO-2, which handed this to "every block" and so to nobody). Written at `P16-M` by `0161`
   decision 10.

## Hooks in this repo

Two, both `powershell.exe`, never `pwsh` — see Platform facts below.

**Both use the same JSON shape.** Hook config nests `event → matcher group → hooks
array` for *every* event. `Stop` and `SessionStart` support no matcher *pattern*, so the
`matcher` key is omitted — that is not a different *shape*. Getting this wrong is
`DEF-24`: P0-C wired `Stop` flat, with the command object directly in the event array,
and from that commit `.smoke.log` stopped gaining lines across three later sessions —
the malformed entry appears to have taken the previously-working `SessionStart` hook down
with it. **A hook you have not seen fire is not wired.** Prove both logs gain lines in a
fresh session before trusting either.

- **`SessionStart` → `.claude/hooks/smoke.ps1`.** Appends a timestamped line to
  `.claude/hooks/.smoke.log` and always exits 0. It fired 12 times with distinct PIDs
  between 00:04Z and 11:19Z on 2026-08-12, then went silent for 4h51m — that silence
  **was** `DEF-24`, and P0-C fixed it in the same row that caused it. **It has fired in
  every session since**; re-derived 2026-08-18, the log stands at 192 lines with the two
  most recent at `2026-08-18T13:03:49Z` and `13:04:04Z`, and `.stop-check.log` at 204
  with `2026-08-18T13:03:42Z`. **Re-derived again 2026-08-22** against a deliberately
  spawned fresh session (`claude -p`, tools disallowed), because a third-party plugin's
  hooks had just been activated — see the bullet below. `.smoke.log` 340 → **341**
  (`2026-08-22T21:02:44Z SMOKE-OK pid=28204`, a PID distinct from every prior line) and
  `.stop-check.log` 351 → **352** (`2026-08-22T21:02:50Z STOP-CHECK exit=0 PASS: 112
  rows`). Both gained exactly one line from the same six-second session; both still fire.
  The old wording of this line said only "went silent",
  reading as a live outage, and four consecutive handoffs carried it forward as false.
- **`Stop` → `scripts/stop-check.ps1`.** Runs `board.ps1 -Check`. **Blocking since
  P0-J:** pass ⇒ exit 0; fail ⇒ exit 2 with the board failure on stderr, which the Stop
  contract routes back to the model as the reason the session must continue (verified at
  `DEF-30` by a complete raw fetch of hooks.md — line 2435: a Stop hook blocking via
  exit 2 "routes the same way as `reason`: Claude receives the stderr message"). A crash
  exits 1 = non-blocking by contract, the safe direction for a guard. **Two valves, in
  order, pinned by a seven-case sandbox matrix:** valve 1 honors stdin's
  `stop_hook_active` (documented on Stop input, hooks.md line 2365 — `true` when this
  stop is itself the continuation a block caused; never block again); valve 2 blocks at
  most **once per session** via marker `.claude/hooks/.stop-blocked-<session_id>.log`
  (the `.log` suffix is what keeps it gitignored — verified). Degraded form: empty or
  malformed stdin, or no `session_id`, **never blocks**. Above both valves the platform
  itself overrides a Stop hook after **8 consecutive blocks** without progress
  (`CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` raises the cap). The note that once lived here —
  "the Stop contract does not document a guaranteed mechanism against a repeated-block
  loop" — was an artifact of a truncated docs fetch, not a fact about the contract; the
  real stdin shape was also captured live before the flip (`.stop-stdin-probe.log`,
  2026-08-12T23:15:56Z: `session_id` and `stop_hook_active` both present). See `DEF-30`.
- **Two is the count of hooks *this repository* configures, not the count that fires.**
  From 2026-08-22 the user-scope `claude-mem` plugin contributes its own `SessionStart`,
  `Stop`, `UserPromptSubmit`, `PreToolUse` and `PostToolUse` hooks — it had been installed
  since 2026-08-11 but was inert because it shells through `bun`, which was not installed,
  and its runner exits 1 with no fallback. Installing `bun` activated all of them at once.
  **A second `Stop` hook beside a *blocking* one is exactly the shape `DEF-24` came in**,
  so it was verified rather than assumed: in one spawned session both repo logs gained a
  line (above) **and** claude-mem registered its own session and ran its own `Stop` hook
  at `21:02:52Z`. The repo's guard exited 0 on a passing board; the two do not interfere.
  claude-mem's are `async: true`, which is why they cannot block. **This is user-scope and
  invisible to the repository** — nothing in `.claude/settings.json` changed and
  `git status` is silent about it, so the only way a later session learns of it is this
  bullet. Re-verify after any plugin change.
- **Both logs are gitignored** (`.gitignore`'s `*.log`). They are the only firing
  evidence there is, and `git status --porcelain` says nothing about them.
- **`board.ps1 -Check`** validates `PROGRESS.md`. For a row that is `done`: proof
  resolves to an evidence file that exists and **contains the SHA its own proof field
  cites**; that SHA is an ancestor of `origin/main` **or** of local `HEAD` (fallback
  added at `0019`, kept at `0050` — strictly more permissive, harmless now that commits
  reach the remote again); deps are `done`/`cut`;
  and **the block owns no OPEN ledger entry** — **block-scoped**, so an `### OPEN` entry
  naming a *different* block does not fire it (`W5-D2 push 1` is exactly that case and
  legitimately passes). Plus **reverse-drift** — a not-yet-`done` row whose own `proof:`
  field already names an evidence file that exists on disk. The pointer, not the file, is
  the trigger: a stray evidence file beside a `proof:-` row is invisible to `-Check`
  (P15I-03 — this line used to claim the file alone fired it; `PROGRESS.md`'s own
  description was the accurate one). A row exempts itself from that rule with a
  `- partial: <file> | owner:<id> | reason:...` line under `PROGRESS.md`'s
  "Known-partial evidence" section — a deliberate, reasoned exception, removed the moment
  the block actually closes.
- **What `-Check` does NOT do**, stated rather than left to be rediscovered: it does not
  check that an evidence file records a `success` conclusion. The master plan specified
  that and the script never implemented it; decision `0023` **deleted the requirement**
  rather than deferring it, because a token search for "success" passes on 30 of the 38
  files under `docs/verification/evidence/` — ruff's own stdout among them — and
  `success` is a GitHub Actions run conclusion, which under `0019` did not exist
  (`0050` resumed pushes without resurrecting the deleted rule). The
  OPEN-ledger rule above was **equally absent** until `P0-L` implemented it (`DEF-29`);
  the harm in both cases was a session believing a control existed.

## Platform facts that have already cost time

- **`pwsh` is NOT installed.** Only Windows PowerShell 5.1. Hooks and scripts must
  invoke `powershell.exe`. A hook with a missing interpreter fails *non-blockingly* —
  protection in appearance only.
- **PowerShell 5.1 has no `&&`, no `||`, no ternary, no `??`, no
  `ConvertFrom-Json -AsHashtable`.**
- **PowerShell 5.1 native-command stderr trap:** `some.exe ... 2>&1` while
  `$ErrorActionPreference = 'Stop'` wraps stderr output in a terminating
  `NativeCommandError` even on a clean run — it doesn't just set `$LASTEXITCODE`. Drop
  `$ErrorActionPreference` to `'Continue'` around the single call (save/restore it) when
  you only want the exit code, e.g. `git merge-base --is-ancestor`. Found writing
  `board.ps1`'s SHA-ancestry check (P0-C); caught by that check's own scratch dry-run
  before it shipped.
- **`Get-Content` defaults to the ANSI codepage in 5.1.** Reading a UTF-8 file back
  renders em-dashes as mojibake. That is a *read* artifact, not corruption. Pass
  `-Encoding utf8` on **both** read and write for `docs/**`.
- **A BOM-less `.ps1` is itself decoded as ANSI, and that one IS corruption.** Distinct
  from the read artifact above: a literal `§` authored into a script with the Write tool
  arrives in the *running* script as `Â§` and is written out that way, so a `.ps1` that
  generates prose — an evidence append, a generated doc — silently corrupts its own
  output. Second trap in the same breath: **a backtick inside a double-quoted PowerShell
  string is the escape character**, so ``"`0025"`` is a NUL escape, ``"`board"`` is a
  backspace, and an unrecognized sequence just drops the backtick — prose full of
  backtick-quoted identifiers is mangled with no error. Keep any prose-writing script
  **pure ASCII and assert it** (`[System.IO.File]::ReadAllBytes($p) | Where-Object { $_
  -gt 127 }` must be empty), substitute non-ASCII at write time from a token, and put
  literal prose in **single-quoted here-strings** (`@'...'@`) so backticks and `$` land
  verbatim. If mojibake does land, `git checkout --` the file and regenerate — do not
  patch it in place. In an evidence-integrity repo the corrupted artifact *is* the record.
- **The Python form of that trap is worse, because it is silent by design.** `\b` is a
  **valid** Python escape — backspace — so a Windows path written into a normal string
  literal (`"<INSTALL>\backend"`) quietly loses the character after the backslash and
  emits a `U+0008` byte, and **no `SyntaxWarning` fires**. Invalid neighbours like `\p`
  *do* warn and survive intact, so the warnings actively point **away** from the one
  escape that destroyed something. Use a raw string or forward slashes for any path in a
  literal, and census the bytes when prose is generated through Python. One such byte had
  been sitting in `PROGRESS.md` since `P6-B`; `P7R-A` removed it.
- **The venv is Python 3.11: an f-string may not hold a backslash
  inside its braces.** `f"CR={data.count(b'\r')}"` raises
  `SyntaxError: f-string expression part cannot include a backslash`
  when the file is **compiled**, so the script dies before its first
  line and every guard in it is dead. Bare `python` here is 3.13,
  which allows the line, so it passes there and fails under `.venv`.
  Bind the value first (`cr = data.count(b"\r")`, then `f"CR={cr}"`)
  and run `-m py_compile` with the interpreter that will run the
  script before any probe, patch or assembler launches. It recurred at
  `TE-S2`'s gate (`38084db`: six in three sessions) while two memory
  notes already said so.
- **Three ways to silently convert a CRLF file to LF, and `git diff` sees none of them.**
  `frontend/**` is checked out CRLF and preflight's .NET format gate fails on LF, so this
  breaks a push. **(a)** The **Write** tool emits LF — a newly written `.cs`/`.xaml` fails
  ENDOFLINE. **(b)** `sed -i`
  rewrites **every** line ending in the file, not just the line it matched: measured at
  `P7R-A`, one substitution took `WorkspaceProjectsTests.cs` from CR=463 to **CR=0** and
  `MainWindow.xaml.cs` from CR=1135 to **CR=0**. **(c)** The **Edit** tool did it too at
  `P13-F`, and **this line said the opposite until then**. Two independent measurements in
  one session, 2026-08-25, each with no other writer touching the file in between:
  `backend/app/requirements/review.py` went **CR=175 → CR=0** across a single `Edit`, and
  `backend/app/ui/app.js` **CR=2893 → CR=0** across another. It cost nothing there —
  `backend/**` carries no `-text` rule and no gate reads its line endings, so git
  normalises to LF on commit and the stored blob is unchanged — but it would break a
  `frontend/**` edit the moment that tree unfreezes.
  Evidence: `ev:v2-p13f-verifier.txt@ad89035`.
  **The old wording was not unchecked prose — it was a real observation that no longer
  holds, and the two measurements are left standing against each other rather than
  reconciled.** `P6-B` (2026-08-18) changed `App.xaml` and `App.xaml.cs` with `Edit` and
  both stayed CRLF and passed the gate; `P13-F` measured the opposite seven days later.
  Each is a byte count before and after, so neither is in doubt, and the likeliest
  explanation is a change in the tool between those dates — which nothing here records or
  could record. **So trust neither: byte-count the file you actually edited, in the
  session you edited it.** That is the rule whichever behaviour is current, which is why
  the disagreement changes nothing about what to do. **Treat every editing tool as a
  flipper.**
  **`git diff --numstat` reported `1 1` for
  each** of the `sed -i` cases and only the real change for both `Edit` cases — git
  normalises line endings for diffing under `core.autocrlf=true`, so the tool
  you would naturally check with cannot see any of the three. **Edit a CRLF file at byte
  level** (read `rb`, replace, write `wb`) **and verify with a CR/LF byte count, never with
  `git diff`.** Same shape as `git status --porcelain` and gitignored paths: the clean-looking
  check is the one blind to the question. (a) and (b) promoted from session memory at
  `0061` decision 3; (c) corrected in place at `P13-F`, on the precedent of the
  `SessionStart` bullet above — a wording that read as true and was carried forward false
  by four consecutive handoffs is the harm this section exists to prevent.
- **`gh ... -q '.jobs[] | [.name] | @tsv'` will not parse under PowerShell** — the
  parser reads the jq expression as PowerShell syntax and nothing executes. Run jq
  expressions through a POSIX shell.
- **PS 5.1 mangles a native command's argument when it contains embedded double quotes.**
  `git grep -n -F '"additionalProperties": false'` reaches git as a broken pattern and
  exits 1 with no output — a silent false-empty indistinguishable from "found nothing".
  5.1 wraps space-containing args in quotes but does not escape embedded `"` for
  `CommandLineToArgvW`, so the receiving program parses a different string than the
  script wrote. It returned a **zero-count census** on P1-B's first sweep run; that
  file was deleted and everything re-captured. Give natives **quote-free patterns only**
  (`git grep -n -e additionalProperties`) and do the precise quoted match with a cmdlet
  (`Select-String -Pattern '"additionalProperties":\s*false'`), which receives the string
  directly with no native marshalling. Cross-check the two counts and record both.
- **GNU grep 3.0 in this Git-Bash ABORTS on `-i` with two or more `-e` patterns** — exit
  **134**, not 1, and it prints nothing. An aborted search is therefore byte-identical to a
  passing absence check, and in this repository absences are load-bearing everywhere: *"zero
  matches, exit 1"* is the shape half the evidence files use to prove something is not there.
  It produced a false finding that reached a draft of record `0069` and was caught only by
  the structural verification pass. Same family as the three traps above and the two below —
  `git status --porcelain` on a gitignored path, `git diff` on a line-ending flip,
  `Measure-Object -Line` on blank lines: **the clean-looking check is the one blind to the
  question.** Run one `-e` per invocation, or use a single alternation pattern, and **always
  capture the exit code** — a bare `grep … | head` reports *head's* status, so the pipe hides
  the 134 as effectively as it hides a 1. Found at `P8R-B`, recorded by `0069` decision 8,
  written here at `P9-F`.
- **`git grep` with a LEADING-SLASH pattern silently returns zero matches**, and in this
  repository that is catastrophic because **every route name begins with a slash**.
  `git grep -l -e /settings` returns **0 files, exit 1**; `git grep -l -e //settings`
  returns **102**. Cause proven at the `0085` session, not inferred: MSYS rewrites an
  argument that looks like an absolute Unix path into a Windows path **before the native
  binary sees it**, so git searches for `C:/Program Files/Git/settings`. The proof is one
  line — `python -c "import sys; print(sys.argv[1:])" /settings` prints
  `['C:/Program Files/Git/settings']`. **`grep` is NOT affected** — it is an MSYS binary
  and the conversion applies only to native Windows executables (`git.exe`,
  `python.exe`), which is why a plain `grep` cross-check disagrees with `git grep` and
  the plain one is right. Use `git grep -e //route` or `MSYS_NO_PATHCONV=1`, and
  **cross-check any route sweep with plain `grep`**. This is the same family as the four
  traps above — zero matches with exit 1 is exactly what a passing absence check looks
  like — and it has already cost something real: `0075` decision 2's `/settings` caller
  table missed `backend/tests/test_ui_skeleton.py:150`, a live assertion that would have
  broken the retirement it authorised.
- **MSYS path conversion reaches ANY native Windows `.exe`, not just `git.exe`.** The
  leading-slash trap above is not a `git` property. Invoked from Git-Bash, the Inno
  installer received its own switches rewritten into Windows paths — the installer's own
  log records `"C:/Program Files/Git/VERYSILENT"` — so setup ran **interactively**,
  waited, and exited 2 having installed nothing; the identical command line invoked from
  PowerShell exited 0 (`P14-J`; promoted here by `0119` decision 7, executed at
  `P15R-L`). Slash-led switches for any native executable need `MSYS_NO_PATHCONV=1`, a
  doubled slash, or a PowerShell invocation — and an "installer ran but installed
  nothing" symptom from a bash-driven setup should be checked against this first.
- **`git ls-remote origin refs/heads/main`**, never `git rev-parse origin/main` — the
  latter reads a possibly-stale local ref and will confirm a SHA another lane
  superseded.
- **Multi-line commit messages: use `git commit -F <file>`.** A PowerShell here-string
  (`git commit -m @'…'@`) gets mangled by the tool wrapper — the content parses as
  separate arguments and the commit fails with `error: pathspec 'N' did not match any
  file(s)`. Recorded by the P0-G session, hit again and worked around the same way when
  closing P0-F. **Write that message file BOM-free.** `Set-Content -Encoding utf8` under
  5.1 emits a BOM, and `git commit -F` reads it as part of the first line — the subject
  then renders as `﻿P0-C: …` in `git log` forever. Author it with the Write tool, or
  with `[System.IO.File]::WriteAllText($p, $s, (New-Object System.Text.UTF8Encoding $false))`.
- **`close-block.ps1` outruns a 600s foreground timeout** — its nested preflight runs
  the full pytest suite, mypy, a full .NET build and 16 xUnit tests. Run it detached with output
  redirected to a file (`Start-Process … -RedirectStandardOutput <file> -NoNewWindow
  -Wait -PassThru`, then read `.ExitCode`), which also satisfies the never-let-a-full-suite
  -run-into-the-transcript rule below.
- **Piping into a PowerShell *function* does not bind its parameter.** A function without
  a `process` block silently receives `$null`, so `Get-FileHash … | Add-Line` writes an
  empty line. In an evidence file that is a claim with nothing behind it. Capture to a
  variable, assert it is non-empty, then write. Hit while appending P0-F's close
  cross-reference; caught by reading the file back before committing.
- **`Measure-Object -Line` does not count blank lines** and disagrees with
  `Select-String`'s `LineNumber`. Do not use it to assert a file's length in evidence.
  Recorded by the P0-G session.
- **`curl` in PowerShell 5.1 is an alias for `Invoke-WebRequest`**, not the curl
  binary — different flags, and the result is a response object, not the body text.
  Use `curl.exe` when you mean curl. Promoted at `0045` after surviving six handoffs
  as a memory-only fact.
- **`AUTOMATIONAI_PROJECTS_DIR` must resolve inside the backend process's working
  directory** (`project_walk.py` enforces it), so a corpus outside the repository — a
  scratchpad clone, a throwaway fixture — needs the backend *started from* that
  directory, not merely pointed at it. Cost the `P4-A` session a backend restart.
- **One unbalanced quote in a long bash script silently drops whole sections and still
  exits 0.** Measured at `P4-C`: a 642-line evidence assembler produced a file missing its
  header and four sections, and reported success. Bash does not fail on the imbalance — it
  swallows the following lines into the open string, so the *shape* of the output is wrong
  while every command that did run ran fine. **Exit code proves nothing about
  completeness.** In an evidence-integrity repo this is the worst failure shape there is:
  a real transcript that is quietly missing the part that would have contradicted you.
  Three defences, all cheap: put prose in **single-quoted heredocs** (`<<'EOF'`) so
  nothing inside is interpreted; route every command through one small `run()` helper
  rather than hand-quoting each; and run **`bash -n <script>`** before executing it. Then
  verify the artifact **structurally** — count its sections, check its first and last
  line — never by exit code. Same rule as the BOM/backtick traps above: **do not generate
  prose from a script at all** if the Write tool will do.

## Context economy

- **One block, one context** — a fresh process **or** a context reset inside a live
  session, at every block boundary. Was *"one block, one session"*; amended by `0085`
  decision 2, because the drain runs several blocks in one Remote Control session and the
  rule's purpose was never process isolation — it was that block N+1 does not start with
  block N's context loaded. **Binding precondition: do not reset unless the next block's
  brief already exists on disk.** After a reset the brief is the only surviving state, so
  a reset at a `spec:-` boundary destroys context that has nowhere to be written. Distinct
  from `run-block` §1.3's author-then-execute split, which is **unchanged** and is a
  different rule stated in nearly identical words.
- `store.py` is 1693 lines, `st_parser.py` 986. **Grep for the symbol first**, then
  read around the hit with `offset`/`limit`.
- Test output to a file, tail into context. Never let a full-suite run's stdout enter the
  transcript. Narrow the scope during a block; the full suite runs in preflight.
- Delegate "where is X / does Y exist" to a cheap read-only subagent and take the
  10-line answer.
- **This section overrides `/learn-codebase`**, which instructs reading every source file
  in full and calls that non-negotiable. It is not, here. First-contact sessions only.
  Mid-project, `/smart-explore` is the sanctioned route — but it has **no grammar for
  Structured Text or `.TcPOU`/`.TcDUT`/`.TcGVL` XML**, and a missing query compiles to
  **zero symbols silently**. Treat any ST or XML result from it as unproven.

## Scope

Do not add features, files, endpoints, dependencies, or refactors the block's brief did
not name. If you find something worth doing that is out of scope, say so and continue —
it becomes a candidate row in `PROGRESS.md`, not this block's work.
