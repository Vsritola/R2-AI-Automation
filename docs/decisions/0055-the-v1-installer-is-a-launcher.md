# 0055 — the v1.0 installer is a launcher, and `frontend/**` unfreezes to build it

- **Status:** Accepted
- **Date:** 2026-08-18
- **Decided by:** the operator, 2026-08-18, at the post-audit gate. The 2026-08-18
  final-pass audit found the packaged product dead on arrival and put **one question**
  rather than three defects — *what is the v1.0 installer for?* — with three routes in
  plain language: **(a)** drop the installer and ship run-from-source, **(b)** fix the
  bundle and keep the WPF shell as a launcher, **(c)** fix the bundle and drop the WPF
  shell. The operator answered the prior question first — **the tester needs a
  double-click and cannot use a command line** — which eliminated (a). On that
  constraint the session's recommendation changed from (c) to **(b)** and said so; the
  operator chose **(b)**, plus **assisted first run** for the LLM setup, plus both
  ride-along obligations. Same gate: helpers = **solo** (twenty-ninth consecutive),
  model = **Opus 5**, briefs authored now and executed in fresh sessions (the
  twenty-sixth consecutive time that fork has been put and answered the same way).
- **Block:** none — authoring session at `c9601a4`, no block open. Executed by `P6-A`,
  `P6-B`, `P6-C`.
- **Scope of this record:** `docs/decisions/0055`, `docs/plans/v1-slice/P6-A.md`,
  `P6-B.md`, `P6-C.md`, three new `PROGRESS.md` rows, and `MILESTONE_2_MASTER_OUTLINE.md`
  §1.3 (`DEF-43`). **No product code is written by the authoring session.**
- **Related:** `0018` (froze the WPF client for the v1.0 slice — this record bounds an
  exception to it), `0028` decision 1 (the page is served unauthenticated and the token
  is pasted by hand), `0029` decisions 3 and 4 (the CLI is resolved by name on PATH; a
  stored key is decrypted lazily), `0031` decision 3 (`supports_json_mode`), `0017`
  (Bit9 descope and the fifteen migration seams), `DEF-38` (seam 3 unbuilt),
  `DEF-17b` (deferred packaging risk — this record does **not** close it), `0054`
  (the installer job's assertion step, which is exactly the gate that passes either way).

## Context

The audit drove the product end to end from source and it worked — ingest, graph,
context preview, a real model call, a minimal diff, and a lossless write back into a
real `.TcPOU` with the GUID preserved. It then built the PyInstaller bundle and **ran
it**, which nothing in this repository has ever done. It died at import:

```
RuntimeError: Directory '...\AutomationAIBackend\_internal\ui' does not exist
[PYI-21976:ERROR] Failed to execute script 'main' due to unhandled exception!
```

`installer/build_backend.py` passes **zero** `--add-data` arguments. Two runtime data
directories are therefore absent from every bundle ever built: `backend/app/ui/`
(mounted at import, `main.py:165`) and `backend/prompts/` (`structured.py:45`). Fixing
only the first yields a backend that starts and then fails at generation.

No gate can see this. Preflight's nine gates never read `installer/**`; CI's
`installer-manifest-build` builds the bundle and then asserts its outputs "exist and are
non-empty" (`0054`), which an 8.1 MB broken exe satisfies. **Nothing anywhere executes
the packaged backend.**

Behind that sat the undecided question. `installer/installer.iss:26` creates exactly one
shortcut, to `AutomationAI.exe` — the WPF shell `0018` deferred to v1.1 and froze. Its
five views are placeholders; it contains no reference to `/ui`, `index.html` or
`Process.Start`, so it never opens the real page. And the page is not reachable by hand
either: the port is ephemeral and the session token is minted per launch
(`BackendSupervisor.cs:995`) and never displayed.

## Decision 1 — the v1.0 installer ships a launcher, not a client

Route **(b)**. The installed product is: the backend bundle, plus the WPF executable
reduced to a **thin launcher** whose whole job is to start the backend, show the user
the session token, and open the page.

Route (c) — a new Python launcher — was recommended first and **withdrawn on
measurement** once the double-click constraint was known. `BackendSupervisor` is the
only thing in the repository that mints the token, sets the child environment, reads the
bootstrap handshake for the port, and holds the backend in a Job Object. Rebuilding that
in Python means reimplementing the **Job Object**, which `CLAUDE.md` names
safety-critical, and which `backend/app/llm/provider.py:364-367` documents the backend
*depending on*: the CLI subprocess deliberately does not set `CREATE_BREAKAWAY_FROM_JOB`
because the supervisor's job with `KILL_ON_JOB_CLOSE`
(`frontend/AutomationAI/Native/JobObject.cs:66`) is what guarantees a runaway child dies.
Route (c) would have silently dropped a documented safety property to avoid touching a
frozen tree. That is the wrong trade and this record says so explicitly, so a later
session does not re-propose it as the cheap option.

## Decision 2 — `frontend/**` unfreezes, bounded to the launcher

`0018` froze `frontend/**` for the v1.0 slice and `CLAUDE.md` restates it. This record
creates a **bounded exception**, not a general thaw. `P6-B` may edit only:

- `frontend/AutomationAI/MainWindow.xaml` and its code-behind
- `frontend/AutomationAI/App.xaml` and its code-behind
- `frontend/AutomationAI/Views/**` — **to delete or unregister**, not to build out
- `installer/installer.iss` — shortcut, name and version fields only

Everything else under `frontend/**` — in particular `Services/BackendSupervisor.cs`,
`Services/BackendLog.cs` and `Native/JobObject.cs` — **stays frozen**. A change that
needs one of those halts and comes back for a record. `frontend/AutomationAI.Tests/**`
may gain tests but may not lose or weaken one.

## Decision 3 — the launcher displays the token; it does not put it in a URL

Displaying the session token in the launcher window is a change to the **auth/token
surface**, which `run-block` §5 makes safety-critical however reversible it looks. It is
authorised here on named terms:

- The launcher may show the token **and offer a copy-to-clipboard action**.
- The user pastes it into the page's existing field (`backend/app/ui/index.html:645`).
  The page keeps its `0028` decision 1 shape: served unauthenticated, carrying no token
  value, reading the token from operator input only.

**Refused, and not to be re-proposed without a new record:**

- **The token in the URL** (`?token=…`). It would remove the paste step, and it puts a
  live credential into browser history, and into any referrer or log that sees the
  address. `0028` decision 1 made the paste field a deliberate choice; this record keeps
  it.
- **Injecting the token into the served page.** The page is served unauthenticated by
  design, so any local process can fetch it. A page that carries the token hands the
  token to every local process, which is precisely what the bearer boundary exists to
  prevent.
- **A fixed or hardcoded token, or `AUTOMATIONAI_DEV_NO_AUTH=1`.** The first leaves a
  live credential in a readable file; the second (`backend/app/auth.py:23`) opens every
  protected endpoint to anything on the machine. `auth.py` fails closed deliberately and
  nothing in this work may undo that.

## Decision 4 — the shipped shell shows no placeholder data

`DashboardView.xaml` renders the literal strings "Project Status: Active" and "Index
Freshness: Up-to-date" with nothing behind them; `CodeReviewView.xaml` is an empty
`TreeView`. Shipping those to a tester is worse than shipping no shell: it invites
feedback on a fiction and it costs trust when discovered. `P6-B` removes the five views
from the shipped shell. They stay in git history and may return in v1.1.

## Decision 5 — the OpenAI/LiteLLM path is setup, not code

The target Bit9 machine will drive a local LiteLLM gateway (`http://localhost:4000/v1`)
in front of an OpenAI 4o deployment, rather than the Claude Code CLI. **No provider code
is written for this.** `OpenAICompatibleProvider` already exists
(`backend/app/llm/provider.py:178`) and is selected by `AUTOMATIONAI_LLM_PROVIDER`
(`backend/app/routes/generate.py:255`); `BackendSupervisor.cs:774-776` **adds to** the
inherited environment and never clears it, so `AUTOMATIONAI_LLM_*` variables set at user
or machine scope reach the backend with no change to the launcher.

What this costs instead is a **runbook**, folded into `P6-B` at the operator's
direction, because three details are individually small and each one fails as
"generation is broken":

1. `AUTOMATIONAI_LLM_ENDPOINT` is the **base URL** — `provider.py`'s `completions_url`
   appends `/chat/completions`. Setting the full path yields a doubled suffix.
2. The DPAPI store is **current-user scope by deliberate design**
   (`credentials.py:123-129`, `CRYPTPROTECT_LOCAL_MACHINE` explicitly not set). A key
   stored while logged in as an administrator **cannot be read by the tester's account**.
   It must be stored under the account that will run the product.
3. `credentials_dir()` resolves under `AUTOMATIONAI_DATA_DIR`, which the launcher sets
   itself. The credentials CLI must run with the **same** value or the key lands where
   the launched backend will not look.

Two defaults are also wrong for a 4o-backed gateway and belong in the runbook:
`DEFAULT_CONTEXT_LENGTH` is `1_000_000` (`generate.py:154`), Claude-scale — set
`AUTOMATIONAI_LLM_CONTEXT_LENGTH=128000`; and `supports_json_mode` defaults to `False`
(`provider.py:135`) with `generate.py` never setting it, so `response_format` is never
sent even to a model that supports it. Structured output falls back to
prompt-plus-validate-and-retry, which works — `structured.py` validates and retries
either way — but is the less reliable path. **If generation flakes on the target
machine, that is the first thing to suspect.** Adding an env toggle for it is
in-flight-eligible under `V1_SLICE_MASTER_PLAN.md` §6.4 (reversible, and `ModelProfile`
is documented at `provider.py:111-127` as deliberately outside the frozen contract), but
it is **not owed by these blocks** and wants its own row.

**No API key value is recorded in this repository**, in any brief, runbook, or evidence
file. The key is typed into the DPAPI store on the target machine at setup time.

## Decision 6 — `DEF-43` is registered, and the fix ships with a test that *executes*

The bundle defect enters the register as **`DEF-43`**. Its fix is `P6-A`, and the fix is
not complete without a check that **runs the packaged backend**. A check that builds it,
or that asserts its outputs exist, is the gate that already passes — `0054` added exactly
that assertion and it passed on a bundle that cannot start. This is the failure shape
`CLAUDE.md` warns about, caught in the wild.

`DEF-17b` is **not** closed by this. It reserved the frozen-bundle worry for tree-sitter
grammar imports; the live defect is missing data files. Both can be true.

## What this record does NOT decide

- **Version drift.** `installer.iss:2` and `backend/pyproject.toml:7` say `0.1.0`, the
  API says `1.0.0`, the tag is `v1.0-slice`. Real, unowned, and deliberately not folded
  in — it wants its own row.
- **`P5-B`** (installer publication as a Release asset). Reshaped by this record but not
  resolved by it; publishing a launcher that works is a different question from
  publishing one that does not, and `P5-B`'s three obstacles are untouched.
- **The `/settings` stub.** `backend/app/routes/settings.py` echoes back whatever is
  POSTed and stores nothing. It is the endpoint a tester would most naturally expect to
  configure a provider, and it configures nothing. Registered as a candidate row, ranked
  above the other stubs of audit item 6; **not** fixed here, and `P6-B` may not fix it.
- **`DEF-38`**, seam 3 (`resolve_external_binary`). Untouched. `0048` decision 3 left the
  version it lands in to a later operator call and this record does not take it.
- **Whether outbound network policy on the Bit9 machine permits the LiteLLM gateway to
  reach its upstream.** Bit9 whitelists executables; egress is a separate policy. The
  backend itself only talks to `localhost`, so this is the gateway operator's question —
  but it is worth settling before the site visit, because it invalidates the test plan
  rather than degrading it.
