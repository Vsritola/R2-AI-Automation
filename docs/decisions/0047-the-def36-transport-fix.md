# 0047 — The DEF-36 transport fix: the delegated CLI escapes the repo's own hooks

- **Date:** 2026-08-17
- **Status:** accepted
- **Block:** `P4R-B` (row created by this record, the `P2R-A`/`P2R-B`/`P4R-A`
  precedent); also edits `P4-C`'s `dep:`.
- **Supersedes / amends:** nothing. Extends `0046` (which registered `DEF-36` and
  accepted the on-disk replies as `P4-D`'s proof) and follows `0045` (the
  carried-defect bundle pattern). The real-call authorisation here is a **fresh,
  scoped grant** on `0044`/`0046`'s pattern — neither of those records licensed it,
  and this one licenses nothing beyond it.

## Context

`DEF-36` (register §1.3, found at `P4-D`): the delegated CLI inherits the backend's
working directory. A backend started from this checkout hands the child this
repository; the child loads the tracked `.claude/settings.json`, the blocking Stop
hook fires inside every product model call, and the model's forced continuation
displaces its JSON answer from the CLI envelope's `result` field — six failures out
of six across two jobs, while the CLI's own transcripts showed every reply had
already answered correctly. A second, independent defect sat inside the first:
`stop-check.ps1` treated a **null** `$LASTEXITCODE` after the board invocation — the
board never ran at all — as a *failing board* and blocked, against its own
fail-toward-not-blocking design. On a developer checkout the product's core feature
could not return an answer; a packaged install without `.claude/` in its cwd was
unaffected, which is why `P4-D` registered it as a candidate rather than halting.

Both implied fixes are halt-class (`provider.py` is lane L3 and carries three
`run-block` §5 surfaces; `stop-check.ps1` is close-tooling), so neither was taken in
flight. The operator opened this session with *"Let's resolve any issues that prevent
projects progress, and have remained unresolved"* — `DEF-36` being the register's
only open defect — and the gate was put as four plain-language questions. All four
answers are recorded here verbatim because the row is `spec:-` and this record
carries the scope a brief would.

## The gate — questions and answers, 2026-08-17

1. **Fix `DEF-36` now, before `P4-C` tags v1.0-slice?** — *"Fix now, tag waits"*:
   a new row on the `P4R-A` pattern, this record carrying the scope, and `P4-C`'s
   `dep:` gaining the row exactly as it gained `P4-D` at `0045` decision 7. The tag
   then marks a slice whose core feature works from a checkout. (Alternatives
   offered: straight to `P4-C` with the defect open; fix after the tag.)
2. **How is the CLI kept clear of the repo's hooks?** — *"Neutral working folder"*:
   run the child from an empty directory under the tool's own data directory.
   (Alternatives offered: a hook-suppressing CLI flag, declined for depending on a
   flag whose behaviour would need re-verification per CLI version; both.)
3. **What proof closes it?** — *"Offline proof + one real call"*: the test pins
   below **plus one authorised real press** to watch `/generate` succeed end-to-end
   from this checkout — the exact observed symptom, observed gone.
4. **Helper agents?** — *"Fully solo"* — thirtieth consecutive session.

## Decisions

### 1. The bundle is one operator-directed row, `P4R-B`, lane L3

Two fixes: `backend/app/llm/provider.py` (lane L3) with its transport-test pins, and
`scripts/stop-check.ps1` (close-tooling, `0022`). **No lane-L1 path**, no schema
change, no new or changed HTTP path, no frozen-envelope edit, no hook *wiring*
change (`.claude/settings.json` untouched — no `DEF-24` exposure). The session is
solo, so the single-writer discipline is satisfied by construction. `spec:-`
deliberate, on the `P2R-A`/`P2R-B`/`P4R-A` precedent.

### 2. The delegated CLI runs from a neutral directory under the data dir

`_run_cli` now passes `cwd=_neutral_working_directory()` —
`<data_dir>/llm/cwd`, resolved absolute and created on demand — to
`create_subprocess_exec`. The child therefore never sees a project-level Claude
Code configuration of any kind: not this repository's, and not that of whatever
directory a future backend happens to be started from. **User-level configuration
is deliberately untouched**: the CLI's own sign-in lives there, and `P4-A`'s
clean-clone generations ran with the same user-level configuration present and
succeeded, which is the observed proof it does not interfere. The data directory is
where the product already keeps every other piece of runtime state
(`resolve_data_dir`, reused on the `credentials.py`/`schema.py` pattern), and a cwd
under it keeps the delegated child inside the boundary the ProcMon-replacement
obligation will one day assert. All other `0029` decision 3 constraints — exec not
shell, prompt on stdin, hard timeout, no Job Object breakaway, the minimal child
environment — are unchanged.

Pinned red-first by
`test_the_child_runs_from_the_neutral_data_dir_cwd_not_the_backends`: the red run
(captured in the evidence) shows the stub child reporting **this repository** as
its cwd; green shows `<data_dir>/llm/cwd`, created on demand, never the test
process's own cwd. An autouse fixture points `AUTOMATIONAI_DATA_DIR` at pytest's
tmp tree for every test in the module, so the suite never mkdirs into the real
per-user data directory — that fixture is part of the contract, not scaffolding.

### 3. The guard routes a null verdict to its crash path

`stop-check.ps1`: `$LASTEXITCODE` is only ever set by a native command, so a null
value after the board invocation means `board.ps1` **never ran at all**. The script
now logs `STOP-CHECK exit=1 NO-VERDICT` and exits 1 — the contract's non-blocking
error path — instead of falling through to the block branch. "Did not run" is not
"failed": blocking on a non-verdict is precisely what displaced every model answer
inside the delegated calls. The genuine-failure path (exit 2, stderr reason, both
valves, one-block-per-session marker) is byte-for-byte the old logic and is
re-pinned, not re-designed.

Pinned by a five-case sandbox matrix (captured in the evidence, scripts under test
proven byte-identical to the committed fix and to HEAD respectively, doctored
**inputs** only, markers confined to the sandbox): (1) passing stub board → exit 0;
(2) failing stub board, fresh session → exit 2 BLOCK, marker, reason on stderr;
(3) the no-verdict harness → exit 1 `NO-VERDICT`, **no marker**; (4) the **HEAD
control** under the identical harness → exit 2 BLOCK with `board-exit=` empty, the
live `DEF-36` log signature reproduced; (5) failing board with
`stop_hook_active=true` → exit 0 SKIP, valve 1 untouched. The no-verdict condition
is synthesised by a function-shadow harness (`powershell.exe` resolved as a
function, so no native runs and `$LASTEXITCODE` stays null) — the same *shape* as
the live failure without needing to reproduce the CLI's stripped environment.
**Why the stripped child environment yields no verdict is observed, not
explained**, and this record deliberately does not assert a mechanism for it; the
fix is correct for every cause of a null verdict.

### 4. The proof is the offline pins plus one real press — scoped, not standing

The operator authorised **one real generation press** against the fixed transport,
from this checkout, to observe the symptom gone: job `succeeded` where `P4-D`
recorded six `ERR_GENERATE_INVALID_ANSWER`, and no new `STOP-CHECK BLOCK` line in
`.claude/hooks/.stop-check.log` over the call window. Terms, on `0044`/`0046`'s
pattern: built-in default configuration (no `AUTOMATIONAI_LLM_*` set), the
synthetic `testdata` corpus only, one press (one to three calls, bounded by
`STRUCTURED_MAX_ATTEMPTS`), the sent payload's hash and the reply recorded in the
evidence. **This is not a standing licence** — any future real call is a fresh
operator gate, as `0046` said in as many words and this record repeats.

### 5. Register and board bookkeeping

`DEF-36`'s §1.3 entry closes citing this record and the fix commit. The candidate
bullet in `PROGRESS.md` is replaced by a promotion note on the house pattern.
`P4-C`'s `dep:` becomes `P4-B,P4-D,P4R-B`. Next free defect stays `DEF-37`; next
free decision becomes `0048`.

## Not decided here

- **Why powershell.exe under the CLI's stripped six-variable environment produced
  no verdict** — observed at `DEF-36`, made harmless by decision 3, mechanism
  unestablished. Worth nothing further unless it recurs somewhere a null verdict
  is not already routed safely.
- **The interlock-paragraph test, data-dir retention, and every other carried
  candidate** — unchanged by this record; see `PROGRESS.md` Candidates.
- **Whether `/generate`'s delegated child should also drop `--print`'s inherited
  stdio beyond what `0029` decision 3 already strips** — no evidence anything
  else leaks; not opened.

## Consequences

- On a developer checkout, `/generate` can return an answer again; the tag `P4-C`
  applies will describe a product whose core feature works from the repository it
  is tagged in.
- The delegated CLI's session transcripts now land under the *data directory's*
  slug in `~/.claude/projects/`, not this repository's — the recovery route
  recorded at `P4-D` (match transcripts by mtime against the job window) still
  works, one directory over.
- A future guard failure that produces no verdict logs `NO-VERDICT` loudly and
  never blocks a session — the diagnosable signal `DEF-36` lacked.
