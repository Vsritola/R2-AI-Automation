# Block

**`P6-B` — reduce the frozen WPF shell to a thin launcher: start the backend, show the
session token, open the page. Delete the placeholder views. Write the runbook that makes
the target Bit9 machine's LiteLLM/4o setup survive first contact.**

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 6 |
| Lane | `L2` UI. Touches `frontend/**`, **frozen by `0018` and unfrozen for this block only** by `0055` decision 2 |
| Dep | `P6-A` — a launcher for a backend that cannot start is worth nothing |
| Proof | `ev:m2-p6b-launcher.txt` |
| Record | `0055` decisions 2, 3, 4 and 5 — **read all four before editing anything** |
| Brief authored | 2026-08-18 (UTC), against `c9601a4`, row was created by `0055` |

**Execution is owed to a fresh session** per `run-block` §1.3, and this block more than
most: it touches two safety-critical surfaces (auth/token, and the Job Object it must
leave alone) inside a tree that is frozen except for a named file list.

## What this block is

`installer/installer.iss:26` creates exactly one shortcut, to `AutomationAI.exe`. That
executable is the WPF client `0018` deferred to v1.1: five placeholder views, no
reference to `/ui`, `index.html` or `Process.Start`, and no way for a user to learn the
ephemeral port or the per-launch token. So an installed user today gets a fake dashboard
in front of an invisible product.

This block makes that executable do the only job v1.0 needs from it:

1. Start the backend (it already does this, correctly, and that code does not change).
2. **Show the session token**, with a copy action.
3. **Open the page** at the port the backend reported.
4. Show enough status to tell "running" from "failed", including which LLM provider is
   configured.

Everything else in the shell goes.

## The two things that must not change

**The Job Object.** `Services/BackendSupervisor.cs` holds the backend in a job with
`KILL_ON_JOB_CLOSE` (`Native/JobObject.cs:66`, `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`), and
`backend/app/llm/provider.py:364-367` documents the backend **relying on it**: the CLI
subprocess deliberately does not set `CREATE_BREAKAWAY_FROM_JOB`, because on Windows a
child of a job member joins that job. Break this and a runaway model subprocess outlives
the app with no owner. `0055` decision 2 keeps `BackendSupervisor.cs`, `BackendLog.cs`
and `JobObject.cs` **frozen**. If a change appears to need one of them, **halt**.

**`auth.py`'s fail-closed behaviour.** `backend/app/auth.py` refuses every protected
endpoint when no token is configured, and `AUTOMATIONAI_DEV_NO_AUTH=1` is an explicit
dev-only opt-in that opens all of them. Nothing in this block touches either. The
launcher's job is to *show* the token the supervisor already mints, not to change how
the token works.

## Facts verified at authoring (2026-08-18, at `c9601a4`)

Re-derive in Phase 0.

1. `BackendSupervisor.cs:774-776` sets exactly three child variables —
   `AUTOMATIONAI_IPC_TOKEN`, `PORT=0`, `AUTOMATIONAI_DATA_DIR` — by **assigning into**
   `startInfo.EnvironmentVariables`, which is pre-populated from the parent process and
   is never cleared. **Consequence: every `AUTOMATIONAI_LLM_*` variable set at user or
   machine scope already reaches the backend.** This is why `0055` decision 5 says the
   OpenAI path is setup, not code.
2. The token is 32 random bytes rendered as 64 lowercase hex characters
   (`BackendSupervisor.cs:995`, `GenerateSecureBearerToken`). It is long enough that
   copy-to-clipboard is not a nicety.
3. `emit_bootstrap_handshake` (`backend/app/bootstrap.py`) writes one JSON line carrying
   `port`, `pid`, `api_version` — **and not the token**, which flows the other way. The
   launcher already knows both halves; nothing else does.
4. There is **no `Process.Start` for a browser anywhere** in `frontend/AutomationAI/`.
   The only `UseShellExecute` is `false` at `BackendSupervisor.cs:763`, for spawning the
   backend.
5. The page's token field is `backend/app/ui/index.html:645`. `app.js` reads it from the
   field and holds it in `sessionStorage`; there is **no `searchParams` pickup**. The
   page is served unauthenticated by design (`0028` decision 1).
6. Views to remove: `DashboardView`, `CodeReviewView`, `GraphView`, `SettingsView`,
   `WorkspaceView` (`frontend/AutomationAI/Views/`).
7. `backend/app/routes/settings.py` is a **stub** — `GET` returns `{}` and `POST` echoes
   its input back and stores nothing. It cannot configure the provider or the key.
   **Out of scope here** (`0055`), but know it, because it is where a tester will try.

## The work, in order

### Phase 0 — re-derive preconditions

1. State derivation as `P6-A` Phase 0.1–0.2.
2. Confirm `P6-A` is `done` and that a **built bundle actually starts** — this block's
   whole premise. If it does not, halt; the dep did not hold.
3. Re-derive facts 1–6. Fact 1 is the one that decides whether Phase 3 is code or
   documentation: confirm by reading, not by trusting this brief.

### Phase 1 — strip the shell

Remove the five views from the shipped shell and reduce `MainWindow.xaml` to one window.
`0055` decision 4: **no placeholder data ships.** Deleting a view that renders "Project
Status: Active" is the point, not collateral.

Keep `frontend/AutomationAI.Tests/**` green. Tests may be added; none may be removed or
weakened. Preflight runs 16 xUnit tests and that count should not fall.

### Phase 2 — launcher behaviour

The single window shows, at minimum:

- backend state — starting / running / failed, with the failure text when it failed;
- the **session token**, with a copy-to-clipboard action (`0055` decision 3);
- an **Open AutomationAI** action that calls `Process.Start` on
  `http://127.0.0.1:<port>/ui` using the port from the handshake;
- the configured **LLM provider**, read from the inherited environment — `anthropic_cli`
  when unset — so a tester can tell at a glance which one they are about to exercise.

**Refused by `0055` decision 3, and not to be re-litigated in flight:** the token in the
URL; the token injected into the served page; a fixed token; `AUTOMATIONAI_DEV_NO_AUTH=1`.
If the paste step seems worth removing, that is a **new record**, not a judgement call.

### Phase 3 — the runbook

Write `docs/runbooks/target-machine-setup.md` (new directory is fine; it is documentation,
not a contract). It is a checklist for the operator's admin visit, and it exists because
each item below fails as an indistinguishable "generation is broken":

1. **Provider selection** — set at user or machine scope so the launcher inherits it
   (fact 1):
   - `AUTOMATIONAI_LLM_PROVIDER=openai_compatible`
   - `AUTOMATIONAI_LLM_ENDPOINT=http://localhost:4000/v1` — **the base URL.**
     `OpenAICompatibleProvider.completions_url` appends `/chat/completions`; including it
     yields a doubled suffix and a 404.
   - `AUTOMATIONAI_LLM_MODEL=<the gateway's name for the 4o deployment>` — take it from
     the gateway's own model list, not from a guess. The default is `claude-opus-5`
     (`generate.py:153`), which that gateway will not know.
   - `AUTOMATIONAI_LLM_CONTEXT_LENGTH=128000` — the default is `1_000_000`
     (`generate.py:154`), Claude-scale and wrong for 4o.
   - `AUTOMATIONAI_LLM_CREDENTIAL=<name>` — the name the key is stored under, not the key.
2. **The key** — stored via `backend/app/llm/credentials.py`'s CLI, and **two things
   must both be true or it silently will not be readable**:
   - stored while logged in as **the account the tester will run as**. DPAPI here is
     current-user scope by deliberate design (`credentials.py:123-129`;
     `CRYPTPROTECT_LOCAL_MACHINE` is explicitly not set, so ciphertext written by an
     administrator is useless to the tester);
   - stored with the **same `AUTOMATIONAI_DATA_DIR`** the launcher uses, because
     `credentials_dir()` resolves under it.
3. **Verification, on the machine, before leaving** — launch, paste the token, ingest a
   small project, and run one real generation end to end. Startup proves nothing about
   generation; the audit's whole finding was a gate that passed on a product that could
   not run.
4. **If generation flakes** — suspect `supports_json_mode` first. It defaults to `False`
   (`provider.py:135`) and `generate.py` never sets it, so `response_format` is never
   sent even to a model that supports JSON mode; structured output falls back to
   prompt-plus-validate-and-retry (`0055` decision 5). This is a known, recorded gap with
   no env toggle — do not improvise one here.

**No API key value goes in this file, or in any file in this repository.** Refer to the
key by its credential name only.

### Phase 4 — evidence and close

Evidence must show the launcher **actually launching**: the handshake line, the port, the
browser opening, and one authenticated request succeeding. `OBSERVED:` lines are **not**
available to this block — `run-block` §6 confers that designation through the brief, and
this brief does not confer it, because the artifacts here are exportable. Back every
claim with a log line, an exit code, or a readback.

Then preflight, assert the staged set by derivation, `close-block.ps1 -BlockId P6-B`.

## Anti-patterns

- **Do not touch `BackendSupervisor.cs`, `BackendLog.cs` or `JobObject.cs`.** Frozen by
  `0055` decision 2. Halt instead.
- **Do not build out a view.** The five views are deleted, not improved. This block ships
  less UI than it found.
- **Do not put the token in a URL or a file.** `0055` decision 3.
- **Do not write an API key anywhere in the repository.**
- **Do not fix `/settings`.** It is a stub, it is tempting, and it is out of scope.
- **Do not add a provider, a model list, or a settings UI.** `0055` decision 5: the
  OpenAI path is setup, not code.
- **PS 5.1 traps that have already cost sessions here:** a BOM-less `.ps1` is decoded as
  ANSI; a backtick inside a double-quoted string is an escape; `Get-Content` defaults to
  the ANSI codepage. Write prose with the Write tool, not from a script.
- **`git status --porcelain` proves nothing about a gitignored path.** Check with
  `git check-ignore -v` first.

## What is deliberately NOT owed here

- **The version drift**, **`P5-B`**, **`DEF-38`**, **`DEF-17b`**, the `/settings` stub,
  and the `supports_json_mode` toggle. All named in `0055` as not decided.
- **Any change to `backend/app/ui/**`.** The page is not this block's subject; it already
  works, and `0028` decision 1 governs its token handling.
- **Any change under `backend/app/graph/**` or `routes/ingest.py`** — lane `L1`.
- **Installing or configuring anything on the target machine.** That is the operator's
  admin visit; this block writes the checklist they will follow.
