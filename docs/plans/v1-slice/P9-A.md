# Block

**`P9-A` — build `0017`'s seams 3 and 4, closing `DEF-38`.**
Adopted 2026-08-20 by record `0070` at the operator's gate, in a session that authored
this brief and executes nothing. Every design question an executing session might be
tempted to decide in flight is settled in `0070`; where this brief and that record could
ever disagree, the record governs.

| Field | Value |
|---|---|
| Row | `PROGRESS.md`, Phase 9 |
| Lane | `L4` (writes one `L3` file, `backend/app/llm/provider.py` — same Sonnet routing either way, §11.2) |
| Dep | — |
| Proof | `ev:m2-p9a-external-binary-seams.txt` — row ships `proof:-`; set the pointer **by hand and last** |
| Record | **`0070` governs.** No further record expected. A session that finds reality contradicting `0070` halts and puts a new gate — it does not improvise on a surface `0029` decision 3 marks SAFETY-CRITICAL |
| Model | Sonnet (`L4`, §11.2) |

Derived at `940f222`; re-derive before relying on any line number.

## The defect, in one paragraph

`0017` bought the Bit9 descope with fifteen migration seams *"binding on v1.0"*. Seam 3
(`resolve_external_binary(name)`: bundled `bin\` → data-root cache → PATH, one function
for every subprocess'd tool) and seam 4 (`ensure_asset(name, sha256, url)`: writes only
under the data root, verifies a pinned digest, has a bundled branch) were never built —
the identifiers appear in **zero** non-doc tracked files. The one place v1.0 runs an
external program, `backend/app/llm/provider.py:339`, calls
`shutil.which(CLI_EXECUTABLE_NAME)` — seam 3's last fallback as its only step. That is
`DEF-38` (`MILESTONE_2_MASTER_OUTLINE.md` §1.3), named in eleven decision records.

## Phase 0 — allowed APIs, verified in-session (do not invent alternatives)

- `shutil.which(name)` — already the PATH step at `provider.py:339`; keeps PATHEXT
  handling on Windows. The **only** PATH-search API this block uses.
- `hashlib.sha256` — streaming file digest; read in binary chunks.
- `backend.app.jobs.resolve_data_dir()` (`jobs.py:18`) — the **only** source of the
  writable data root. Do not re-derive `%LOCALAPPDATA%` by hand (seam 1: one data root,
  one function).
- `sys.frozen` / `sys.executable` — frozen detection. The backend has **no existing**
  frozen-detection helper (`grep -rn 'sys\.frozen' backend/app/` → exit 1, empty — the
  passing result for an absence); this block introduces the only use.
- `httpx` — `httpx==0.26.0`, runtime tier (`backend/requirements-runtime.txt:11`).
  Follow the client-usage idiom already in `provider.py:274` (`httpx.AsyncClient` there;
  a plain synchronous `httpx.Client`/`httpx.stream` is fine here — `ensure_asset` is not
  called from async code in v1.0 and must not pretend to be).
- `os.replace` — atomic within-volume rename for the download commit.
- `tempfile.NamedTemporaryFile(delete=False, dir=...)` **with the dir under the data
  root** — same volume as the destination, or `os.replace` loses atomicity.

Anti-patterns, each with a reason: no `subprocess` anywhere in the new module (it
resolves, never runs — `_run_cli` stays the only process starter in the package); no
`urllib` (httpx is the pinned runtime HTTP client); no env-var override for the search
order (resolution inputs are code constants — `0070` decision 3); no writing anywhere
but under `resolve_data_dir()` (seam 4's letter, and the read-only install contract,
seam 2).

## Phase 1 — red: `backend/tests/test_external_assets.py`

TDD, and **measure the red case** — a fixture that cannot fail demonstrates nothing
(the `P8R-F` lesson). Tests to write first, each pinning a `0070` ruling:

1. **Order:** bundled beats cache beats PATH; each step exercised via `monkeypatch` of
   the module's roots (`tmp_path` dirs) and `shutil.which`.
2. **The fingerprint rule (decision 2):** a right-named file in the cache dir whose
   digest does **not** match its `PINNED_ASSETS` entry is skipped (falls through to
   PATH). Compute the fixture's real digest, then corrupt one byte — the red case must
   be demonstrably red.
3. **No entry, no cache resolve:** a right-named file in the cache dir for a `name`
   absent from `PINNED_ASSETS` is skipped, digest notwithstanding.
4. **Miss everywhere → `None`** (the function mirrors `shutil.which`; the caller owns
   the error).
5. **The CLI guard (decision 3):** `CLI_EXECUTABLE_NAME not in PINNED_ASSETS` — a
   standing assertion, so the constraint outlives this session.
6. **`ensure_asset` branches (decision 4):** bundled hit (digest verified); cache hit;
   cache mismatch treated as absent; download → verify → atomic replace (fake
   transport — `httpx.MockTransport`, the idiom `test_llm_provider.py` already uses for
   the OpenAI-compatible provider); downloaded-digest mismatch → error and **nothing
   left at the destination**; no URL and nothing found → error.
7. **Frozen/dev split:** dev (no `sys.frozen`) has no bundled dir and step 1 misses by
   absence; frozen resolves `<Path(sys.executable).parent>/bin/`.

Windows candidate names: try `name` then `name + ".exe"` for the bundled and cache
steps (`shutil.which` already handles PATHEXT for step 3). Pin with a test rather than
assuming.

## Phase 2 — green: `backend/app/external_assets.py`

One new module, named by this brief (the scope rule): frozen dataclass
`PinnedAsset(sha256: str, url: str | None)`; `PINNED_ASSETS: Mapping[str, PinnedAsset]`
**empty**, with a comment saying an entry takes a decision record (`0070` decision 2);
`resolve_external_binary(name: str) -> str | None`; `ensure_asset(name: str, sha256:
str, url: str | None) -> Path`; exceptions `AssetUnavailableError` and
`AssetVerificationError` (module-local; nothing outside the module need catch them in
v1.0). Docstrings cite `0017` seams 3/4 and `0070` — and remember Pydantic is not
involved here, but the repo's docstring discipline still is: reasoning in `#` comments
where a docstring would leak into a surface.

## Phase 3 — wire the one live call site

`resolve_cli_executable()` (`provider.py:338`): replace the direct
`shutil.which(CLI_EXECUTABLE_NAME)` with
`external_assets.resolve_external_binary(CLI_EXECUTABLE_NAME)`; **keep the existing
`ProviderNotConfiguredError` raise and its message** — `test_llm_provider.py:549`
(`test_a_missing_cli_is_a_configuration_error`) pins that `CLI_EXECUTABLE_NAME` appears
in the message; do not weaken it. Rewrite the docstring at `:336` to cite `0029` **and**
`0070` per decision 3's amendment.

**A known, named consequence — not a surprise to halt on:** that test monkeypatches
`backend.app.llm.provider.shutil.which`. After the wiring, resolution flows through the
new module, so the patch target moves to
`backend.app.external_assets.shutil.which` (or the test patches
`provider.resolve_cli_executable`'s new callee directly). Moving a patch target while
keeping the assertion is mechanical consequence, **not** gate-weakening. If any *other*
test fails for any *other* reason, that is not this paragraph's licence — diagnose it.

Nothing else in `provider.py` moves. `_run_cli`'s subprocess constraints
(`create_subprocess_exec`, stdin prompt, timeout, Job Object note) are SAFETY-CRITICAL
and untouched.

## Phase 4 — the records the fix falsifies

In the same commit as the fix (`0070` decision 5): `BLUEPRINT_V2_5.md` §17 seam-table
rows 3 and 4 (`:310`–`:311`) flip from **NOT IMPLEMENTED** to built, citing `0070` and
the commit; `:151`'s `[v1.0: deferred]` sentence (*"neither function exists"*) is
rewritten to match reality. No other blueprint line. Then append — never substitute —
`DEF-38`'s register line in `MILESTONE_2_MASTER_OUTLINE.md` §1.3 with a dated closure
whose **last** `Status:` reads **closed**, the register's live-status convention.

## Phase 5 — verify, then close

1. Reversal of DEF-38's own measurement: `git grep -c` for `resolve_external_binary`
   and `ensure_asset` over tracked non-doc files now returns hits in
   `backend/app/external_assets.py`, `backend/app/llm/provider.py`, and the test file —
   record the counts. (Remember `git grep` needs `--untracked` before the commit
   exists, or run it after staging — the tracked-only default has bitten before.)
2. Scoped pytest to a file, tail into context; the full suite runs in preflight.
3. `ruff check backend/` and `mypy backend/` — the new module is inside both gates'
   scope; `mypy backend/` (not `backend/app`) is the gate's actual invocation.
4. Preflight, two-fix budget, then `close-block.ps1 -BlockId P9-A` — clean tree first,
   Bash OS-level redirect, `EXITCODE=` marker, bounded PowerShell wait, hold the turn
   (the standing close procedure; three closes ran this way on 2026-08-20 and held).
   The close carries the two inherited local commits (`940f222` and this brief's) out
   with the push — that is the designed shape, not a complication.

## Halt lines

- Any change to `_run_cli` or how the child process is started, to interlock, auth,
  Job Object, path guards, the apply gate, or MCP exposure.
- Any entry added to `PINNED_ASSETS` (takes a record — `0070` decision 2).
- Anything that bundles, downloads, caches, or pins the Claude CLI (`0070` decision 3;
  `0029` decision 3).
- Any new HTTP surface, any `contracts/schemas/**` change, anything under `frontend/**`
  or lane `L1`.
- Any blueprint edit beyond the two lines Phase 4 names.
- A test failure that the Phase 3 paragraph does not exactly describe.

**Brief authored 2026-08-20; execute in a fresh session** (`run-block` §1.3 — the fork
the operator chose again at this gate).
