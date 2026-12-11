# 0057 — a real model call from the installed product

- **Status:** Accepted
- **Date:** 2026-08-18
- **Decided by:** the operator, 2026-08-18, at the `P6-D` session gate, presented in plain
  language with pros, cons and a recommendation for each question. Same gate: block =
  `P6-D` (confirmed against the restated goal), helpers = **solo** — the thirty-fourth
  consecutive time — and model = Opus 5.
- **Block:** `P6-D`. Unlike `0056`, this record is **owed by** its block rather than
  standing apart from it: the block cannot take its fourth step without the authority this
  record grants, so the questions were put at the opening gate and the answers transcribed
  here before the call was made.
- **Scope:** authority only. This record permits one class of action inside `P6-D` and
  changes no contract, no default and no file under `backend/`, `frontend/`, `installer/`
  or `.github/`. `P6-D`'s own writes are confined to `docs/**`.
- **Related:** `0044` (which authorised a real call for `P4-A` **only** — its Scope
  section enumerates `P4-A`'s files, and reading it as blanket authorisation is the error
  this record exists to prevent), `0029` decision 3 (the delegated-CLI transport and its
  constraints), `0029` decision 1 and 4 (credentials resolved lazily, never at import),
  `0031` decision 5 (the untrusted-content declaration as a safety-critical surface),
  `0027` decision 7 (the containment rule), `0055` decision 5 (`supports_json_mode` left
  unowned), `run-block` §5 (the surfaces that halt rather than being decided in flight),
  `DEF-38` seam 3, and `DEF-45`/`DEF-46`/`DEF-47` (what the drill found).

## Context

Phase 6's exit criterion says a tester who cannot use a command line must be able to
"install, launch and **drive** the product end to end". Three rows closed under that
heading without driving it: `P6-A` proved the packaged backend starts, `P6-B` proved the
shortcut launches, `P6-C` is a source-side containment test. `P6-D` is the drill that
closes the gap.

Its fourth step is a real model call, and that call is made from a transport nothing has
ever exercised: a PyInstaller bundle with a different `sys.path`, a different working
directory and a different parent process (the WPF launcher, not a shell). Three
`run-block` §5 safety-critical surfaces are touched the moment it happens — auth/token,
the Job Object, and the untrusted-content declaration now loaded from inside the bundle.
`V1_SLICE_MASTER_PLAN.md` §6.4's in-flight latitude does not reach any of them, so the
questions were put at the gate rather than decided while working.

## Decisions

**Decision 1 — the drill may make one real model call from the installed product, on the
default route.** Recommended and accepted. A journey that stops before generation does not
test the thing the product exists for, and the installed transport is precisely what is
unproven. The cost is one real call, the same order as `0044`'s.

**"The default route" is the operative phrase and it means: change nothing.** No provider,
endpoint, model, credential or context-length variable was set. `resolve_provider()`
(`generate.py:255`) therefore took `DEFAULT_PROVIDER = anthropic_cli` (`generate.py:147`)
with `DEFAULT_MODEL = claude-opus-5` (`:153`), and the packaged backend delegated to the
Claude CLI resolved by name on `PATH`. The product's own launcher window displayed
`LLM provider: anthropic_cli (default)`, which is the runtime confirmation that no
configuration was applied.

**Decision 2 — the credential route was none of the three the brief anticipated, and the
reason matters.** The brief's `Q2` offered (a) an unauthenticated localhost gateway,
(b) a DPAPI entry left by an earlier source-side session, or (c) an environment variable.
**All three belong to the `openai_compatible` transport, which is not the default.** The
route actually taken was: **no credential at all**. `AnthropicCliProvider` holds no key; it
delegates to a CLI that manages its own already-signed-in session in the user profile, and
`provider.py:414` passes exactly `PATH, SYSTEMROOT, USERPROFILE, HOME, APPDATA,
LOCALAPPDATA` to the child so it can find them. No credential was configured, stored, read
or written by this drill, and no key value exists anywhere in its evidence.

**What a clean target machine would have had instead, stated because it is the point of
the exercise:** no `claude.exe` on `PATH`. `resolve_cli_executable()` would raise
`ProviderNotConfiguredError` and the generation leg would not have run. On this machine it
resolved to `C:\Users\<user>\.local\bin\claude.exe` — under the user profile, not under
`Program Files`, and not inside `{app}`. That the call succeeded here is therefore a fact
about this machine as much as about the product, and every quotation of the result must
carry that qualification.

**Decision 3 — a blocked generation leg would not have blocked the block.** Recommended
and accepted: had the model been unreachable, the leg would have been recorded as
`BLOCKED: <reason>` with a `DEF-nn` raised, and `P6-D` would still have closed on the
nine-tenths of the journey and the whole dependency measurement that do not depend on it.
**This did not arise** — the call succeeded — and the decision is recorded anyway so a
later session does not have to re-litigate it.

**Decision 4 — the drill measures host dependencies; it does not fix them.** Anything the
drill found outside `docs/**` is registered and halted on, per `P6-D`'s findings policy.
Three findings landed this way: `DEF-45` (frozen `frontend/**`), `DEF-46`
(`installer/**`), `DEF-47` (the apply/serialisation gate, itself safety-critical). None was
fixed. Registering and halting **is** the successful outcome here.

## Consequences

- One real model call was made and is recorded. `job-541463a2`, `state=succeeded`, one
  implementation edit with four caveats returned, applied as a single hunk with the POU's
  `Id="{…}"` byte-identical.
- The bundled prompt template is now proven byte-identical to source — SHA-256
  `E76075BF2442D4C61FC7BAB2C0644B25E9B36BC18C25FBF5731E185AB80B26A0` on both, `cmp` exit 0
  — and the untrusted-content declaration survives into the bundle. `P6-A` proved the
  template *resolves*; this proves *what it resolves to*.
- The Job Object contract holds in the installed layout: killing only `AutomationAI.exe`
  took `AutomationAIBackend.exe` down with it.
- This record does **not** authorise a real call for any later block. Like `0044` before
  it, its scope is one block. A session that reads it as standing permission is making the
  same mistake this record was written to prevent.

## What this does not decide

- **Whether the target machine will run the product.** It will not, on the default route,
  without a `claude` binary and a signed-in session that nothing in the installer provides.
  That is `DEF-38` seam 3 and it is not decided here.
- **`supports_json_mode`.** Left at `False` throughout, deliberately unset, per `0055`
  decision 5. Generation behaved correctly without it; nothing here changes its status.
- **Any fix for `DEF-45`, `DEF-46` or `DEF-47`.** Each needs its own row, and `DEF-47`
  will need its own record if the fix reaches the serialiser.
- **The version drift** (`API_VERSION = "1.0.0"` against `0.1.0` in `installer.iss:2` and
  `backend/pyproject.toml:7`), observed again here in the launcher's `API 1.0.0` line
  against an install rooted at `app-v0.1.0`. Named in `0055`/`0056` as undecided; still
  undecided.
