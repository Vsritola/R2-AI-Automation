# Block

**`P8R-E` — give `installer/verify_bundle.py` a bounded readiness wait (`DEF-53`).**
Adopted 2026-08-20 at the operator's gate when `P8R-B` halted on a red watch; registered as
`DEF-53` in `MILESTONE_2_MASTER_OUTLINE.md` §1.3 and as row `P8R-E` in the same commit.

| Field | Value |
|---|---|
| Row | `PROGRESS.md:237`, Phase 8R |
| Lane | `L4` |
| Dep | — (but `P8R-B` carries `dep:P8R-E`, causally) |
| Proof | `ev:m2-p8re-verify-bundle-readiness.txt` — row ships `proof:-`; set the pointer **by hand and last** |
| Record | **None expected.** A CI check gaining a readiness wait is reversible and adds no public contract. If the executing session finds it needs one, that is a halt, not a fold-in |

Every line number here was derived at `0a9b880`. **Re-derive before relying on one.**

## What this block is, and the fact that reframes it

**This repository has already solved this exact race twice.** Once in the shipped C#
supervisor, once in its own Python test suite — and the Python one carries the mechanism
written out in a comment. `installer/verify_bundle.py` was written later, at `P6-A`, and
inherited neither.

So this is **transcription, not design.** The temptation to invent a readiness strategy
should be resisted; there are two working precedents and the job is to follow the one
already written in Python, adapted to this file's own idiom.

**The bundle is not broken. Do not "fix" it.** On run `32330158828` the packaged backend
shipped `ui/`, shipped `prompts/`, started, and emitted a well-formed handshake
`{'port': 55645, 'pid': 7032, 'api_version': '1.0.0'}`. Both HTTP assertions then failed
**27 ms** later with `WinError 10061`, *actively refused*. **A refusal is not a timeout:
nothing was listening yet.**

## The mechanism, proved — this is structural, not a flaky runner

Derive it yourself; it is four files and it takes five minutes. The chain:

1. `backend/app/main.py:192` — `sock, actual_port = get_bound_socket_and_port(requested_port)`
2. `backend/app/bootstrap.py:29-31` — that function calls `sock.bind(...)`, reads
   `sock.getsockname()[1]`, and **returns. It never calls `listen()`.**
3. `backend/app/main.py:193` — `emit_bootstrap_handshake(actual_port)`. **The port is
   published here.**
4. `backend/app/main.py:195-202` — uvicorn is *then* constructed, the shutdown hook
   registered, and `server.run(sockets=[sock])` called. **uvicorn calls `listen()` in
   there.**

A TCP `connect()` against a socket that is **bound but not listening** is refused —
`WSAECONNREFUSED`, which surfaces on Windows as `WinError 10061`. That is precisely the
observed error, and the window between step 3 and step 4 exists on **every single run**.

**The check has simply won that race every previous time** — eleven runs in a row,
including the same job an hour earlier at `b7bf694`. Run `32330158828` is the first red run
in `PENDING_CI_RECORDS.md`'s history. Nothing degraded; a coin that had come up heads eleven
times came up tails.

**The bind-before-handshake ordering is deliberate and correct, and must not be touched.**
`bootstrap.py:12-14` states why: *"Passing this socket directly to uvicorn prevents
port-stealing race conditions."* The port can only be reported because it was pre-bound —
that is the whole point of the function. Moving the handshake after `listen()` would
(a) be a `backend/**` edit this row forbids, (b) break the C# supervisor, which reads the
handshake to *learn* the port before it can poll anything at all, and (c) destroy the
anti-port-stealing property. **The gap is the price of a correct design, and the fix belongs
entirely on the client side.**

## The two precedents — and the one trap in copying them

### Precedent 1 — in this repository's own Python test suite

`backend/tests/test_bootstrap_port.py:82-99`. Read it before writing a line. Its comment
states the diagnosis this block exists to act on:

> *The bootstrap handshake is emitted as soon as the socket is bound, but the socket only
> starts `listen()`-ing once `uvicorn.Server.run()` actually starts up, which happens after
> the handshake line is printed. Poll with a bounded retry to avoid a race against that
> narrow startup window, matching the same pattern `BackendSupervisor` already uses in the
> C# client (`VerifyBackendReadiness`).*

Its shape: a `time.monotonic() + 10` deadline (`:88`), `GET /health` in a loop, catch the
connection error, retain it as `last_error`, `time.sleep(0.2)`, and at the deadline **assert
loudly with the last error attached** (`:99`).

### Precedent 2 — the shipped product, frozen and read-only

`frontend/AutomationAI/Services/BackendSupervisor.cs:735-776`. Same shape, three additions
worth taking: a **20 s** deadline (`HealthTimeout`, `:80`), **exponential backoff** (100 ms
doubling to a 1000 ms cap), and — the important one — an **early throw if the child process
exited during the wait**, naming the exit code. It fails at `:774` with a `TimeoutException`
naming the port, the elapsed seconds and the last error.

`frontend/**` is frozen. **Cite it; do not edit it.**

### The trap: `test_bootstrap_port.py` uses `httpx`, and this file may not

`verify_bundle.py`'s module docstring (`:163-167`) refuses exactly that:

> *`urllib` from the standard library rather than `httpx` or `requests`: this script runs in
> CI's installer job, whose dependency set is the two hashed lock files, and a check that
> needs its own dependency is a check that can fail for reasons unrelated to the bundle.*

A session copying the test verbatim imports `httpx` into the installer script and breaks the
one property that docstring defends. **Catch `urllib.error.URLError` / `OSError`, not
`httpx.ConnectError`.** Note `http_request` (`:154-177`) already converts `HTTPError` into a
returned `(status, body)` pair and lets everything else propagate — so a refusal arrives at
the caller as `OSError`, which is what the loop catches.

## Poll `/health` — and why that endpoint specifically

`backend/app/routes/health.py:8` serves `GET /health`, and `backend/app/main.py:92-93`
includes it with a comment that settles the question:

> *Health endpoint (unprotected for ping/readiness checks)*

It is the **only** router in `main.py` included without `protected_dependency` (the eleven
below it at `:97-107` all carry it). So `/health` needs no token, is documented as existing
for readiness, and is what both precedents already poll. Using it is using the intended
contract rather than inventing one.

A raw TCP connect would also discriminate bind from listen and would be defensible. It is
**not** what this brief specifies, because `/health` is strictly stronger — it additionally
rules out a socket that accepts and then hangs before the ASGI app is serving — and because
matching both precedents is worth more than saving four lines. **If `/health` turns out to
be unreachable for a reason this brief did not anticipate, that is a halt, not a licence to
substitute a TCP probe silently.**

## Where the wait goes — this is decided, and the two wrong places are instructive

**Put it in `main()`, inside the existing `if base_url:` guard (`:314`), as the first thing
in that block, with its own `record(...)` rung.**

**Not inside `http_request` (`:154`).** Its docstring pins *"One request, returning
`(status, body)` for error responses too"*, and it is shared by `assert_ui_served` (`:191`),
`assert_prompt_template_resolves` (`:210`) and `stop_backend` (`:235`). A retry there would
retry a legitimate 4xx/5xx and a `/shutdown` that had already succeeded.

**Not inside `assert_ui_served` (`:190`).** A readiness failure would then be recorded as
`FAIL: GET /ui serves the packaged page` — libelling the assertion that is in fact fine.
That misattribution is exactly what made run `32330158828` hard to read: **both** HTTP
assertions failed and **neither** was the real fault. The whole design of this file, per its
docstring, is that each assertion is the only witness to one specific failure. Readiness is
its own failure — bound but never served — and deserves its own rung on that ladder.

**Keep the two HTTP assertions running even when readiness fails.** They will fail; the
readiness rung above them now *explains* why. Introducing a third `SKIPPED` result state is
a larger change to `record()` and `main()`'s failure accounting than this row authorises —
named here so it is left alone, not discovered and built.

### The counts, stated so nobody thinks an assertion was deleted

- `main()` records **5** results today: `ui/ shipped`, `prompts/ shipped`, `process starts
  and emits handshake`, `GET /ui serves the packaged page`, `prompt template resolves`.
  **After this block it records 6.** The final `print` at `:345` interpolates
  `len(results)` and updates itself.
- The module docstring says *"The four assertions"* and numbers **4** witnesses, mentioning
  the two filesystem checks in prose instead. That 4-vs-5 drift is **pre-existing**. Add the
  new witness to that list and leave the rest of the numbering alone — reconciling the
  docstring's count with `main()`'s is a separate cleanup and is out of scope.

## The deadline — name it, and do not agonise over the number

Add a constant beside the existing three at `:70-72`, in the same commented style:

```
HANDSHAKE_TIMEOUT_SECONDS = 90
REQUEST_TIMEOUT_SECONDS = 30
SHUTDOWN_GRACE_SECONDS = 20
```

**30 seconds is the recommended value** — comfortably above the product's own 20 s
(`HealthTimeout`) and the test suite's 10 s, well under `HANDSHAKE_TIMEOUT_SECONDS`.

**The value is low-stakes, and here is why, because it is the part most likely to be
over-thought:** with the child-death early exit, the deadline is only ever *reached* when
the process is alive and has never accepted — a genuine hang. Every other failure exits the
loop immediately and accurately. A dead bundle still fails fast; a healthy bundle never
comes near the limit. The number only has to be large enough that a loaded runner cannot
trip it.

**The unfalsifiability trap, which is the whole risk in this block.** From the row, and it
must not be softened:

> A retry loop with a generous timeout and a swallowed error would convert a real packaging
> break into a slow pass — which is `DEF-43` ("a packaging check which does not *execute*
> the artifact proves nothing") wearing new clothes.

So: the wait **raises `CheckFailure` at its deadline**, the message names the port, the
elapsed seconds and the last error seen, and the child-death branch names the exit code —
matching `read_handshake`'s existing message discipline at `:142-151`, which already
distinguishes *"had already exited with code N"* from *"was still alive after Ns"*.

## Proving it — a red-green harness that needs no bundle

The red case is a socket that is **bound and not listening**, which is three lines of
stdlib and reproduces `WinError 10061` exactly. `test_bootstrap_port.py:25-27` already
constructs one for a different purpose (the occupied-port holder) — the same trick proves
the deadline fires.

**Take an absolute deadline as a parameter**, exactly as `read_handshake(process,
deadline)` does at `:110` — not a duration read from the constant inside the function. The
constant is applied once at the call site in `main()`. That is what lets the red case below
run in one second instead of thirty, and it is the difference between a falsification test
that gets written and one that gets skipped for being slow. A signature in this file's
idiom:

```
def wait_until_serving(
    base_url: str, process: subprocess.Popen[str], deadline: float
) -> None:
```

**New test file: `backend/tests/test_verify_bundle_readiness.py`.** Three cases, all
stdlib, none needing a bundle:

1. **Red — the deadline fires loudly.** Bind a socket without calling `listen()`
   (`test_bootstrap_port.py:25-27` constructs exactly that, for a different purpose), point
   the wait at its port with a ~1 s deadline, and assert it raises `CheckFailure` whose
   message carries the port and the last error. *This is the case that proves the check
   still fails, and it is the whole reason this block is a strengthening rather than a
   weakening. If only one test gets written, it is this one.*
2. **Green — a live server is detected.** A stdlib `http.server.HTTPServer` on a thread,
   answering 200 on `/health`, is enough; assert the wait returns promptly. Do **not**
   spawn the real backend — that re-runs the race this block exists to remove and makes the
   test as slow as the thing it is testing.
3. **Child death exits early.** Start a process that exits immediately
   (`subprocess.Popen([sys.executable, "-c", "raise SystemExit(3)"])`), wait for it, then
   call the wait with a bound-but-not-listening port and a **long** deadline. Assert it
   raises well before that deadline and that the message names exit code `3`. This is the
   case that proves a dead bundle still fails *fast*, which is the property the whole
   deadline argument rests on.

### Two mechanical hazards in that test, both predictable

**Import mechanics.** `installer/` has **no `__init__.py`** and is not a package.
**Load the module by path** with `importlib.util.spec_from_file_location`. Do not
`sys.path.insert` + `import verify_bundle`: `mypy backend/` would follow that import into a
file it has never type-checked, `mypy.ini` deliberately does not set `mypy_path`, and the
remedy would be a new `[mypy-verify_bundle]` override — a change to a gate's configuration
to accommodate a test. `spec_from_file_location` types as `Any`, follows nothing, and leaves
`mypy.ini` untouched. **If the executing session concludes it needs a `mypy.ini` change
anyway, the `jsonschema` / `sqlite_vec` overrides are the precedent for the shape — but
anything beyond one `ignore_missing_imports` override is a halt.**

**Import side effects — verified safe, but re-verify.** `verify_bundle.py`'s module body is
constants, class and function definitions only; `main()` is guarded by
`if __name__ == "__main__"` (`:349`), and the `sys.path` mutation lives inside
`bundle_paths()` (`:90-96`, mutating at `:92`), which runs only when called. Importing
the module starts nothing.

## What preflight can and cannot tell you — read this before trusting a green run

`scripts/preflight.ps1`'s nine gates read **`backend/` and `frontend/` only**:
`ruff check backend/` (`:73`), `mypy backend/` (`:76`), `pytest backend/tests` (`:79`), and
three `dotnet` gates over `frontend/AutomationAI.sln` (`:82-88`).

**Nothing in preflight reads `installer/**`.** `verify_bundle.py`'s own docstring says so
(*"no local gate reads `installer/**` or `.github/workflows/**`"*) and it is true.

Two consequences, both load-bearing:

1. **Preflight is green-by-construction for the edited file.** A green preflight is
   evidence about the new *test*, and about nothing else in this block. Say that in the
   evidence rather than letting `exit 0` read as validation of the change.
2. **Run `ruff` and `mypy` against `installer/verify_bundle.py` by hand**, capture both, and
   record them — including the exit codes. They are not gates here; they are the only static
   check the file will get. **Do not add `installer/` to preflight's gates** — that is a
   change to the gate set which this row does not name (candidate, below).

The only thing that truly exercises the change is CI's `installer-manifest-build` job
(`.github/workflows/ci.yml:146-147`, *"Verify the packaged backend starts and serves"*) —
i.e. the very push whose watch this block is trying to turn green. **One shot.** Building
the bundle locally (`python installer/build_backend.py` then
`python installer/verify_bundle.py`) is optional corroboration and proves only the happy
path; it cannot demonstrate the deadline firing, which is what case 1 above is for.

## Exit criteria

1. `installer/verify_bundle.py` waits for the packaged backend to answer `GET /health`
   before the first assertion request, bounded by a **named module constant**.
2. The wait **raises `CheckFailure` at its deadline**, with a message naming the port, the
   elapsed seconds and the last error; and **exits early naming the exit code** if the child
   process died during the wait.
3. It is placed in `main()` inside `if base_url:` with its **own recorded result**.
   `main()` records **6** results; all **5** pre-existing ones survive **unmodified**.
4. `http_request` is **unchanged**. No new third-party import enters the file.
5. `backend/tests/test_verify_bundle_readiness.py` exists with the **red case** proving
   the deadline fails loudly against a bound-but-not-listening port, a **green case**, and
   a **child-death case** proving a dead process fails fast. It loads the module by path,
   and `mypy.ini` is untouched.
6. The module docstring gains the new witness; its pre-existing 4-vs-5 count drift is left
   alone.
7. `ruff` and `mypy` are run **by hand** over `installer/verify_bundle.py`, with output and
   exit codes captured, and the evidence states plainly that **preflight does not read this
   file**.
8. `DEF-53`'s register entry is updated to closed, pointing at this block and its SHA. Mind
   the append convention — a closure is **appended**, and the **last** `Status:` on the line
   is the live one.
9. Preflight exits 0. `proof:` is set **by hand and last**, and the turn is **not** ended
   between setting it and the tick.

## Halt conditions

- **Any edit under `backend/**` → halt.** The bundle is fine; the *check* races. This
  includes the tempting "emit the handshake after `listen()`" — see the mechanism section
  for the three separate reasons that is wrong.
- **Deleting, relaxing or reordering any of the five existing assertions → halt.**
- **Anything that lets a genuinely dead bundle report success → halt.** A swallowed error,
  an unbounded retry, a `try/except: pass` around an assertion.
- Any edit under `frontend/**` → frozen. Cite `BackendSupervisor.cs`; do not touch it.
- Any edit under `backend/app/graph/**` or `backend/app/routes/ingest.py` → lane `L1`, halt.
- Changes to `mypy.ini` beyond a single `ignore_missing_imports` override → halt.
- Adding `installer/` to `scripts/preflight.ps1`'s gates → not named by this row, halt.
- `/health` unreachable from the bundle for an unanticipated reason → halt and say so; do
  not silently substitute a TCP probe.
- **This brief does not confer `OBSERVED:`.** No hand-written observation may appear in the
  evidence (`run-block` §6).

## Then close `P8R-B` — four steps, none optional

`P8R-B`'s substantive work is already on `origin/main` at `ca6995f`; only its tick is
outstanding, and this block is what unblocks it. **Do not push those unpushed commits on
their own** — they ride out with this block's close, per the rule `close-block.ps1` wrote
into the ledger when it halted (*"a second push for any reason — including a fix push after
a red watch — is not this script's call to make"*). Pushing them alone restarts CI against
the same unfixed tree and re-reds the same job. **Re-derive the unpushed count with
`git status -sb`; do not carry a number forward from this brief.**

1. `close-block.ps1 -BlockId P8R-B` after this block's own close. It opens
   **`P8R-B push 2`** automatically. Run `-WhatIf` first and read the mode line.
2. Convert **`P8R-B push 1`** (`docs/verification/PENDING_CI_RECORDS.md:942`) to
   `### CLEARED (superseded)` **with its failure text intact** — the shape `P5-A push 2`/`4`/`6`
   set at `:417`, `:467`, `:506`. §6 splices only at the header it opened, so **push 1 is a
   hand edit.** It matters: the board's OPEN-ledger rule is block-scoped and fires **once the
   row is `done`** — it passes today with the entry OPEN and the row `blocked`, and starts
   failing the moment the tick lands.
3. Delete `P8R-B`'s `- partial:` line from `PROGRESS.md`'s Known-partial evidence allowlist
   (`:271-279`) — only the second use of that allowlist ever, and the rule says remove it at
   the tick.
4. **The `blocked` status needs no hand edit.** Derived, not assumed: `Set-ProgressRowDone`
   matches `^- \[ \] <id> \|` — which a `blocked` row still is — and overwrites
   `$fields[1] = "done"` unconditionally. If the row is somehow not matched it **warns and
   returns false rather than failing**, so watch for that line rather than assuming the tick
   landed.

**Two closes in one session means two pushes and two CI watches**, each needing its own
`gh run watch <id> --exit-status` (RC-2, exactly one per push, no polling loops) and its own
ledger entry opened *before* its push (RC-3). Under RC-4 neither verdict may be committed by
the push that produced it, so the session's designed terminal state is **clean tree, ahead
by the verdict commits** — that is the rest state, not a debt. `close-block.ps1` outruns a
600 s foreground timeout; invoke it via Bash with an OS-level redirect into a log plus an
exit-code marker and block on that marker in a **chained** tool call, because a text response
ends the turn and ending it between the evidence commit and the tick trips reverse-drift.

## Out of scope — named and left

- **Adding `installer/` to preflight's lint, type and test gates.** The strongest candidate
  this block will surface: `installer/**` ships in the product's build path and has no local
  static check at all. A separate row, with its own cost — `ruff` and `mypy` over four
  previously-unchecked files will not come back clean on the first run.
- Reconciling the module docstring's *"four assertions"* with `main()`'s six recorded
  results. Pre-existing, cosmetic, and a distraction inside this block.
- A `SKIPPED` result state in `record()` so downstream assertions do not produce false
  witnesses after a readiness failure. Genuinely worth doing; larger than this row.
- The `httpx`-vs-`urllib` split between `test_bootstrap_port.py` and `verify_bundle.py`.
  Deliberate, documented, and correct as it stands.
- `DEF-38` (`0017`'s `resolve_external_binary` / `ensure_asset` seams) — still unowned, and
  named by `0065`, `0066`, `0068` and `0069` in turn as the strongest single argument
  against calling v1.0 complete.
- `DEF-50`, `DEF-49`, `DEF-47`, `DEF-37`; the data-directory retention policy
  (`0038` decision 4); `0064` decisions 4 and 5.
- `P8R-C` and `P8R-D`. Neither depends on this row, and this row does not touch the context
  budget.
