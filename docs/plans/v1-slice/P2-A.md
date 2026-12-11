# Block P2-A — the LLM provider layer

`PROGRESS.md:84`. Lane **L3**. `dep:P1-E` (done). Row text, verbatim:

> `backend/app/llm/provider.py`: OpenAI-compatible + Anthropic, one model profile. Token
> counting behind `provider.count_tokens()` so the chars/3.5 estimate is an implementation,
> not a schema commitment

Brief authored 2026-08-14 at `48d405e`. The row was `spec:-`; this file is the brief.
**Execution is owed to a fresh session** per `run-block` §1.3 — operator-directed at the
gate that authorised this brief.

This is the first block in the project that can make an **outbound network call**. Read
§"The four questions" before writing any code; Q1 is safety-critical and gates every line
that touches a credential.

---

# Local-only mode governs this block

Decision `0019`. Nothing pushes. `scripts/close-block.ps1 -BlockId P2-A` runs its
`LOCAL-ONLY` path: preflight, evidence, tick, one commit. No ledger entry, no CI watch.
Run `-WhatIf` first and read the **mode line**; halt if it prints `PUSH` or `HALT` when you
expected `LOCAL-ONLY`.

# Model routing

`V1_SLICE_MASTER_PLAN.md` §11.2 line 900 routes **L3 LLM layer → Sonnet**, with the
parenthetical "Opus for the budget-manager design only" — the budget manager is `P2-B`, not
this row. §11.2 routes **no `PLAN` row**, which is what authoring this brief was; that gap
is a standing candidate, not this block's work.

# Target files

**Creates:**

- `backend/app/llm/__init__.py`
- `backend/app/llm/provider.py`
- `backend/tests/test_llm_provider.py` (or `backend/tests/llm/test_provider.py` — either
  matches house layout; pick one and do not create both)

**Modifies (only if Q4 lands on promoting an existing dependency):**

- `backend/pyproject.toml` — `[project] dependencies`
- `backend/requirements-runtime.txt`
- `backend/requirements.txt`, `backend/requirements.lock`, `backend/requirements-runtime.lock`
  — regenerated, never hand-edited

**Explicitly out of scope and unmodified:**

- `backend/app/mock_llm.py` and its only importer `backend/tests/test_health.py:6,20-24`.
  `MockLLM.generate(str) -> str` is synchronous and shape-incompatible with an async
  provider; wrapping it would degrade the provider's signature. It sits beside, untouched.
- `backend/app/routes/generate.py` — still the pre-executor stub. `/generate` wiring is
  `P2-D`. See the `0026` obligation note under §"Facts".
- `backend/prompts/**` — prompt templates are `P2-C`.
- Anything under `backend/app/graph/**` or `backend/app/routes/ingest.py` (lane L1).
- `frontend/**` (frozen).

---

# Facts this brief already resolved — do not re-derive

Each was derived at authoring against `48d405e`. Re-derive anything a decision turns on;
these are here to save the block a sweep, not to be trusted blind.

1. **`backend/app/llm/` does not exist.** Confirmed at `V1_SLICE_MASTER_PLAN.md:33` and by
   directory check. This is greenfield.

2. **`"well-specified by §7/§8"` in §11.2 means the BLUEPRINT's §7/§8, not the master
   plan's.** Plan §7 (lines 582-668) is the Claude Code architecture; plan §8 (670-733) is
   skill adoption. Neither mentions providers, tokens, or models. The real specification is
   `BLUEPRINT_V2_4.md` §8, lines 109-118. A brief or evidence file citing
   "V1_SLICE_MASTER_PLAN §7/§8" for the LLM layer cites the wrong document.

3. **What Blueprint §8 actually pins** (line numbers in `BLUEPRINT_V2_4.md`):
   - **111** — "Provider abstraction over **OpenAI-compatible chat-completions APIs**."
     Each agent binds to a **model profile**:
     `{endpoint, model, context_length, supports_json_mode, supports_tools, tokenizer_hint, sampling}`,
     configured in §4.2. Treat this field list as determined.
   - **112** — structured outputs JSON-schema-validated; native JSON mode/tool-calling when
     supported, else instruct + validate + **bounded auto-retry, default 2 attempts**. This
     is `P2-C`'s scope (plan line 1046), not this block's.
   - **113** — token counting: "exact tokenizer when known for the model; otherwise a
     conservative heuristic (≈ chars/3.5) **plus a safety margin**." The safety margin is
     required by the blueprint and is **absent from the P2-A row**.
   - **114** — streaming to the UI via job progress events. **Overridden for v1** by plan
     line 1047: `P2-D` is "non-streaming first — streaming is a Phase-3 luxury."
   - **115** — resilience: request timeouts, retry-with-backoff on transient failures, a
     clear "endpoint unreachable" state. **No numeric values are given.** Its second half
     routes OOM/context-length errors to the §7 shrink-and-retry fallback, which plan line
     105 **suspends to v1.1** — so that half is void here; ship the error envelope instead.
   - **116** — prompts are versioned template files under `/backend/prompts`, never inlined.
   - **117** — repository code, tags, comments and DB content are *data, never instructions*
     (§10). Binding on any prompt this layer eventually carries.
   - **118** — MCP client, allowlisted external servers. **MCP exposure is on the
     safety-critical list** (`run-block` §5) and is not this block's work.

4. **`Anthropic` appears zero times in `BLUEPRINT_V2_4.md` and zero times across
   `docs/decisions/0001`–`0028`** (`git grep -i` exit 1, empty stdout, both corpora). It
   appears exactly twice in the repository as a product-side term: `PROGRESS.md:84` and
   `V1_SLICE_MASTER_PLAN.md:1044` — the board row itself, restated. `OpenAI` has the same
   distribution. **The second provider rests on the board row alone.** See Q2.

   The Opus/Sonnet/Haiku names in `0008` and in the `Model:` headers of `0024`–`0028` are
   the **build-time development roster**, explicitly distinguished from the product's
   runtime LLM configuration at `BLUEPRINT_V2_4.md:303` (§15.1 rule 6). Do not conflate.

5. **Offline-first is binding and not descoped.** `BLUEPRINT_V2_4.md:16` — "fully functional
   on an air-gapped engineering/OT network using local LLM endpoints. Cloud APIs are
   **optional and opt-in per endpoint**. **Zero outbound network traffic unless a remote
   endpoint is explicitly configured.**" Carried forward by `0017` item 1 (line 58) and
   `0017` seam 14 (line 102), and restated for the served page by `0018` constraint 2.
   `V1_SLICE_MASTER_PLAN.md:184` says the same. **The blueprint's default endpoint is
   local** (`BLUEPRINT_V2_4.md:58`: Ollama, vLLM, LM Studio), not cloud.

6. **No secret-storage convention exists anywhere in this repository.**
   `git grep -iE "dpapi|win32crypt|CryptProtectData|keyring"` over `backend/ frontend/
   scripts/ installer/` → **exit 1, empty stdout**. No `.env*` file exists. `.gitignore`
   (60 lines) has no `.env`, `*.key`, or credential pattern — lines 7-9 (`env/`, `venv/`,
   `ENV/`) are virtualenv directories. No `BaseSettings` anywhere.

   What *does* exist is a promise: `BLUEPRINT_V2_4.md:55` — "secrets encrypted with Windows
   DPAPI — **never plaintext**", restated at `:177`, and `0017` seam 13 line 101 — "Keep
   DPAPI for secrets." **Implemented nowhere.** P2-A would establish this project's first
   secret-handling convention, against a blueprint that already promised a specific one.
   This is why Q1 is gated and safety-critical.

7. **The house config idiom is a module constant plus `os.environ.get`.** `git grep -n
   getenv` → exit 1, empty. No `BaseSettings` (`pydantic-settings==2.1.0` is a declared and
   installed dependency imported by nothing). Every backend env var, with its reader:

   | Env var | Constant | Read at |
   |---|---|---|
   | `AUTOMATIONAI_IPC_TOKEN` | `TOKEN_ENV` (`auth.py:22`) | `auth.py:30`, `main.py:141` |
   | `AUTOMATIONAI_DEV_NO_AUTH` | `DEV_NO_AUTH_ENV` (`auth.py:23`) | `auth.py:35`, `main.py:141` |
   | `AUTOMATIONAI_DATA_DIR` | `DATA_DIR_ENV` (`jobs.py:15`) | `jobs.py:32` |
   | `AUTOMATIONAI_PROJECTS_DIR` | `PROJECTS_DIR_ENV` (`graph/project_walk.py:42`) | `graph/project_walk.py:85` |

   The closest precedent for a **required** value is `graph/project_walk.py:80-95`: unset or
   empty raises rather than defaulting, with a message naming the variable, and an explicit
   comment (`:40-41`) that "a default here would silently pick a root the operator never
   chose." Introducing `pydantic.BaseSettings` would be a **new mechanism** and must be
   named as scope, not slipped in.

   Note the plumbing tail: `frontend/AutomationAI/Services/BackendSupervisor.cs:102-103`
   injects only `AUTOMATIONAI_DATA_DIR` and `AUTOMATIONAI_IPC_TOKEN` into the backend
   process. `frontend/**` is frozen, so **any new env var this block adds is not forwarded
   by the WPF supervisor** and that gap belongs to a later block. Say so in the evidence.

8. **`count_tokens()` is NOT a schema commitment — the frozen contract positively excludes
   one.** Six quote-free greps over `contracts/` each returned **exit 1, empty stdout**:
   `temperature`, `max_tokens`, `usage`, `provider`, `model_name`, `model`.
   `Job.schema.json` sets `additionalProperties: false` (`:56`) and carries no `model`,
   `provider`, `usage`, `cost`, or token field. Every "token" hit in `openapi.json` (15 of
   them) is the string "Missing or invalid session **bearer token**" — auth, not LLM tokens.

   **One caveat to state in the evidence:** token *numbers* are frozen, but on
   `/context/preview`, not `/generate`. `ContextBundle.schema.json` makes `total_tokens`
   required (`:7`, `:47-51`) and `sections[].token_count` required (`:17`, `:24`), both under
   `additionalProperties: false`. That surface belongs to **`P2-B`**. `0010:318-323` pins
   chars/3.5 as the v0 heuristic for it and defers tokenizer rules. If `provider.count_tokens()`
   later becomes what computes those numbers, its **values** become contract-visible through
   P2-B's envelope even though the function stays an implementation detail. That does not
   change this row; it changes what P2-B may assume.

9. **What the `/generate` freeze binds.** `0026` decision 9 (`:267-282`) froze `/generate`
   on the **board row's authority**, not `0010`'s Residual — the record says so explicitly.
   Frozen: the `202` success envelope → `Job`, pinned by
   `backend/tests/test_envelope_freeze.py:568-582` (asserts the `202` schema is exactly
   `{"$ref": "#/components/schemas/Job"}`). Not frozen: the request body (`payload: dict`,
   "constrained by nothing"). `0027` decision 6 added `422` and `500`; the declared status
   set is pinned at `test_envelope_freeze.py:479-500`.

   **`0026:312` names `P2-A`/`P2-D` as owing the `Job`-envelope hardening for `/generate`.**
   This brief's position, stated rather than silently dropped: **P2-A adds no route code and
   no request-shape change**, so it cannot discharge that obligation; it falls entirely to
   `P2-D`. The block must **verify this holds** — run
   `.\.venv\Scripts\python.exe -m pytest backend/tests/test_envelope_freeze.py -q` before and
   after and record both, and **halt** if any P2-A change moves a declared status code or an
   envelope `$ref`.

10. **Test conventions.** Async marker is **`anyio`, not `asyncio`** — `git grep -n
    "mark.asyncio"` → exit 1, empty; `pytest-asyncio` is not a dependency. Use
    `@pytest.mark.anyio` per test or `pytestmark = pytest.mark.anyio` module-wide
    (`test_executor_queue.py:24`). **A test written with `pytest.mark.asyncio` silently
    skips.** Fakes are hand-written duck-typed classes, not `unittest.mock`
    (`test_ingest_route.py:73-85`). Env in fixtures via `monkeypatch.setenv`. Absolute
    imports from the repo root. Every test docstring names the record or criterion it
    discharges; `test_executor_contract.py:7-9` states the posture — restate the contract by
    hand so the test is "a second, independent statement of the contract instead of a
    tautology." That is the right posture for pinning a token estimator.

11. **Import-time resolution is an ordering hazard.** `backend/tests/conftest.py:14` sets
    `AUTOMATIONAI_DATA_DIR` at import time, before `backend.app.jobs` binds its singleton.
    A provider that resolves configuration at import inherits that fragility. The documented
    escape is lazy resolution on first use — `backend/app/graph/runtime.py:21-51`
    (`get_graph_store`, `threading.Lock`, with a comment on why import-time construction was
    wrong). Follow it.

12. **HTTP client dependency tiers.** Runtime (`backend/requirements-runtime.txt`, 10 lines):
    `fastapi`, `uvicorn[standard]`, `pydantic`, `pydantic-settings`, `sqlite-vec`,
    `tree-sitter` (+3 grammars), `anyio`. **`httpx==0.26.0` is dev/test tier only**
    (`backend/pyproject.toml:25`) — present in `.venv` today as FastAPI `TestClient`'s
    transport, absent from the runtime tier and its lock. `requests`, `openai`, `anthropic`,
    `tiktoken`: none present anywhere. Any addition is gated by `0009` DEF-09
    (`--require-hashes -r backend/requirements.lock`); regeneration command is at
    `backend/requirements.txt:4-6`. See Q4.

13. **§6.4 does not name the LLM layer.** `safety-critical` has zero hits in
    `V1_SLICE_MASTER_PLAN.md` (grep exit 1). §6.4's one mechanised halt trigger is line 576,
    scoped to `backend/app/graph/store.py`. The safety-critical enumeration lives at
    `BLUEPRINT_V2_4.md:299` (§15.1 rule 2) and `0008:29` (§2.2 rule 3) — "interlock, auth/token,
    Job Object, path guards, apply/serialization gate, MCP exposure" — re-expressed as a halt
    rule by `0020` Decision 6 (`:126-133`). **An outbound provider credential is not
    literally on that list.** Q1 explains why this brief nonetheless treats it as gated.

14. **The threat model this block makes real.** `0027:174-180` — the server binds `127.0.0.1`
    and requires a token, "so the realistic risk is not a remote attacker. It is that ingested
    content becomes material the tool later feeds to an **external LLM** through the
    context/generate path. A mistyped path or a UI defect that aims ingest at a documents
    folder is therefore an **off-machine disclosure**, not merely wasted indexing time."
    `0027` decision 5 built the ingest path guard *upstream* of a fact it conceded. **P2-A is
    the block that makes that stated risk real.** It creates no new obligation on this layer,
    but the evidence file must acknowledge it.

15. **The exit proof is the mock, by design.** `V1_SLICE_MASTER_PLAN.md:1044` — "Provider
    tests green against **the mock**." Plan line 457 confirms the fallback: if the phase slips,
    "Real LLM endpoint → mock provider only." Blueprint line 167 specifies a "deterministic
    Mock LLM (fixture responses, plus a record/replay mode against real endpoints)."
    **This block ships and closes without a live endpoint or any credential.** Q1–Q3 decide
    the *shape* the credential and unconfigured paths take; they do not require the operator
    to obtain anything.

---

# The four questions

**These are operator-gated. Put them at the session gate, before writing code.**

Do not paste this section's text at the operator. The standing preference (recorded across
`P1-E`, `P1-F`, `P1-G`; `anthropic-skills:karpathy-guidelines` is the named standard) is
**plain language with pros, cons, and the real-world consequence — no file paths, no symbol
names, no decision-record clauses in the option text.** Put technical detail in the
surrounding prose where it can be skipped. Name a recommendation and say why. During `P1-F`
an entire question round was rejected as unintelligible and had to be re-asked.

## Q1 — where the provider credential lives (SAFETY-CRITICAL)

**Gates every line of this block that touches a credential.**

**Why it is gated despite not being literally on the §15.1 list.** Two arguments, both
recorded so a later reader can audit the call:

*For treating it as safety-critical.* `0028` decision 2 already generalised the token
category from "the auth scheme" to *any place a secret could leak into a readable surface* —
it forbade the session token appearing in served bytes precisely because "the temptation
arrives in the **next** block." An outbound API key is a long-lived credential that must be
read, held in process, and attached to a request header: structurally the same failure
surface `auth.py` is guarded for, with **no existing convention to inherit** (fact 6). And
`run-block` §5's own stated guard is against exactly this shape of reasoning — W5-F's
undetermined question was literally "may I add a read-only store method," which read as
reversible and low-risk.

*Against.* Every citation of "auth/token" in §15.1, `0008` and `0020` resolves to the
**session bearer token / localhost IPC auth scheme** — `backend/app/auth.py`, `401` semantics,
the dynamic-port handshake. An outbound provider credential proves the *tool's* identity to a
third party; it touches no route, no `401`, no `protected_dependency`, and no inbound trust
boundary. Read expansively the list becomes unbounded, and `provider` returns exit 1 across
all 28 records — no record has ever treated a provider layer as being on it.

**This brief resolves the tie toward gating**, for a reason independent of the category
question: **the blueprint already made a specific promise about secret storage that a plain
environment variable would break.** `BLUEPRINT_V2_4.md:55` says "secrets encrypted with
Windows DPAPI — **never plaintext**"; `0017` seam 13 keeps it. Nothing implements it. So any
choice here is either an implementation of that promise or a **documented deviation from the
blueprint** — and a deviation from the blueprint is operator territory regardless of how the
category question lands.

**Therefore: Q1 halts and takes its own decision record** (next free number is `0029`),
whichever option is chosen. Record the category argument above in it, so the next block that
touches a credential inherits a determination rather than re-litigating this.

**The substantive question, in the operator's terms:** when the tool eventually needs a
password-like key for a paid AI service, where should that key be kept?

Shape the options around: (a) an environment variable read at first use, following the house
pattern of fact 7 — simplest, matches everything else in the backend, but stores the key in
readable form and departs from the blueprint's stated promise; (b) Windows' built-in
encrypted storage (DPAPI), which is what the blueprint promised — matches the plan, protects
the key at rest, but is net-new code with no precedent in the repository and no test harness;
(c) defer entirely — P2-A ships with no credential path at all, and the first block that
genuinely needs a key owns the decision. Option (c) is coherent because fact 15 means this
block closes against the mock either way.

**Whatever is chosen, one thing is not optional:** no credential value may appear in any
committed file, any test fixture, any log line, or any error message. Pin that with a test —
the `P1-G` precedent is a sentinel string asserted absent from the surface under test.

## Q2 — Anthropic has no upstream specification

**A genuine plan-versus-reality contradiction** (`CLAUDE.md`: halt for these).

`BLUEPRINT_V2_4.md:111` specifies "Provider abstraction over **OpenAI-compatible**
chat-completions APIs" — singular shape, one wire protocol. The board row adds "+ Anthropic"
with no upstream spec: no auth model, no message-shape mapping, no `supports_json_mode`
equivalent, and zero mentions anywhere in the blueprint or the 28 decision records (fact 4).

Compounding it: this repository's `claude-api` skill states that code calling Claude must go
through the **official `anthropic` SDK**, and explicitly says never to reach for an
OpenAI-compatible shim. That is a second runtime dependency plus its transitive tree — which
collides with Q4 and with `0009` DEF-09's hash-locked install. Meanwhile the blueprint's
*default* is local endpoints (Ollama, vLLM, LM Studio), all of which speak the
OpenAI-compatible protocol.

**Shape the options around:** (a) build the OpenAI-compatible provider only, which covers
every local endpoint the blueprint names and is the specified scope — the board row's second
provider becomes a later row with its own record; (b) build both, accepting a second
dependency and authoring the Anthropic mapping with no upstream spec to check it against;
(c) build both but with the Anthropic side reaching the API directly rather than through its
official library — cheapest in dependencies, contradicts the skill's guidance, and hand-rolls
a wire format that changes.

**Recommendation to carry to the operator: (a).** It is what the blueprint specifies, it
covers the offline-first default that `0017` calls the thing distinguishing this product from
a cloud tool, and it defers a dependency decision that is easier to make once something
actually calls the layer. Say plainly that this **narrows the board row**, and that narrowing
a row is the operator's call, not the agent's.

**If (a) is chosen, amend the row text** in the same commit as the close, and record the
narrowing in the decision record from Q1 (or its own, if Q1 lands on defer).

## Q3 — behaviour when no endpoint is configured

Undetermined everywhere. Offline-first (fact 5) makes "nothing configured" the **normal**
state, not an error state, yet no document says whether that should be a startup refusal, a
lazy per-call error, or an automatic fall-through to the mock.

This shapes the module's public surface, so it cannot be quietly deferred.

**Shape the options around:** (a) the backend starts fine and the error appears only when
something actually asks for generation — the tool stays fully usable for parsing and
browsing, which is most of what it does; (b) the backend refuses to start without a
configured endpoint — a loud, early failure, but it makes the whole tool unusable for
offline work it does not need an AI for; (c) silently fall back to the built-in fake
responder — never fails, but a user could believe they got real output when they did not.

**Recommendation: (a).** It is the only option consistent with "fully functional on an
air-gapped network," and (c) is the one option that can mislead. Blueprint line 115 already
names the required user-visible shape — a clear "endpoint unreachable" state, never a hang.

## Q4 — which HTTP client, and the dependency it adds

Lower stakes than Q1–Q3 and arguably decidable in flight, but it changes a **hash-locked
runtime manifest** and `0009` treats dependency drift as gated, so put it to the operator in
one line rather than assuming.

`httpx==0.26.0` is already pinned and installed, but in the dev/test tier only (fact 12).
Promoting it to runtime is a one-line manifest change plus a lock regeneration. Vendoring
`openai` and/or `anthropic` means two brand-new dependency trees, PyInstaller-visible, and a
licence pass at `P4-B`.

**Recommendation: promote `httpx` to the runtime tier** and speak both wire protocols
directly. Same pinned version, no new transitive tree, and the OpenAI-compatible protocol is
a plain JSON POST. Flag that this recommendation is in tension with the `claude-api` skill if
Q2 lands on building the Anthropic side — resolve Q2 first, then confirm Q4.

**If promoted:** regenerate **both** lock files with the exact command at
`backend/requirements.txt:4-6`
(`uv pip compile --generate-hashes --universal --python-version 3.11`). Never hand-edit a
lock. CI installs with `--require-hashes`.

---

# Decidable in flight (§6.4), with the pin named

Reversible, adds no public HTTP contract. Decide, name the test, record in the evidence file.

| Decision | Pin |
|---|---|
| Module layout: one `provider.py` with a Protocol/ABC plus concrete classes, no package sprawl | Import test asserting the public names |
| Lazy configuration resolution on first use, never at import | A test that imports the module with no env set and asserts no raise |
| `count_tokens()` signature and whether the safety margin is a parameter or a constant | A test pinning the estimate for a known string, restating the rule by hand per fact 10 |
| Timeout and backoff **values** (mechanisms are pinned by Blueprint 115; the numbers are not) | A test asserting the configured default, not a live call |
| Fake transport shape for tests (`httpx.MockTransport` vs hand-written) | The tests themselves |
| Test file location (`tests/test_llm_provider.py` vs `tests/llm/test_provider.py`) | n/a — pick one, do not create both |

**Not decidable in flight:** anything in Q1–Q4; any change to a `contracts/` schema; any
change to a declared status code or envelope `$ref`; any new public method on
`backend/app/graph/store.py` (that one is mechanised at plan line 576 and this block has no
business there anyway).

---

# The method

1. **Confirm preconditions first-hand** (`run-block` §1.4). Do not take facts 1–15 on faith
   where a decision turns on them. At minimum re-derive: that `backend/app/llm/` still does
   not exist; that `httpx` is still dev-tier only; and the envelope-freeze test's current
   pass state.
2. **Put Q1–Q4 to the operator at the gate**, in plain language, with a recommendation each.
   Stop for answers. Q1 additionally takes a decision record before any credential-touching
   code is written.
3. **Write the provider against the model-profile field list from Blueprint 111** — that
   list is determined; do not invent a different shape.
4. **Tests before the manifest change.** If Q4 promotes `httpx`, do the lock regeneration as
   its own step and verify `pip install --require-hashes` still resolves before layering
   provider tests on top.
5. **Narrow scope during the block.** `pytest backend/tests/test_llm_provider.py -q
   --tb=short` to a file, tail into context. The full 444-test suite runs in preflight only.

# Execution steps

1. Gate: read `PROGRESS.md`, invoke `run-block`, restate the goal, put Q1–Q4, stop.
2. Decision record `0029` (or next free) for Q1. Commit nothing else until it exists.
3. `backend/app/llm/__init__.py` + `provider.py`.
4. Tests, `anyio`-marked, hand-written fakes, docstrings naming what each discharges.
5. Manifest + lock regeneration if Q4 promotes a dependency.
6. `ruff check backend/` and `mypy backend/` — **`backend/`, not `backend/app`.** The gates
   cover tests; `mypy backend/app` reports Success while the gate fails. `mypy` currently
   reports 72 source files.
7. `pytest backend/tests/test_envelope_freeze.py -q` — record before and after (fact 9).
8. Assemble the evidence file in Python, parts read as `utf-8-sig`, output UTF-8 LF no BOM.
   Commit it **before** running `close-block.ps1`, which halts on a dirty tree.
9. `scripts/close-block.ps1 -BlockId P2-A -WhatIf`, read the mode line, then the real run —
   detached via `run_in_background`, then `dotnet build-server shutdown`. Watch
   `git rev-parse HEAD` against the pre-close SHA; never grep its stdout, which replays
   `git log`.

# Failure protocol

Preflight: **two targeted fix attempts maximum**, then halt. Never weaken a gate — no
`pytest.mark.skip`, no `xfail`, no `# noqa`, no `# type: ignore`, no deleted assertion.
Record the conflict and stop.

If Q1 cannot be answered, the block halts with the row set to `blocked` and the reason
recorded. Halting is the system working. Do not offer a best guess in the same breath.

# Repo state at authoring time (2026-08-14, `48d405e`)

- Tree clean, `ahead 82`, `origin/main` still `6481bf6` — nothing has been pushed since
  `0019`. `git ls-remote origin refs/heads/main`, never `git rev-parse origin/main`.
- `board.ps1 -Check` PASS at 45 rows. Known-partial evidence allowlist empty.
- `pytest --collect-only -q` = **444**.
- Evidence directory holds 49 tracked files (48 `.txt` + `p1g-ui.png`).
- Decision records run `0001`–`0028`. Next free number is `0029`.
- `### OPEN — W5-D2 push 1` is the only OPEN ledger entry; different block, so the
  block-scoped rule legitimately passes. Not a defect.
- Both hooks firing: `.smoke.log` 72 lines, `.stop-check.log` 80 (exit=0, 45 rows). Both
  gitignored — re-read them, do not infer.
- A bare `python` on PATH has no pytest. Use `.\.venv\Scripts\python.exe`.

# Exit criteria

1. `backend/app/llm/provider.py` exists, exposing a provider abstraction whose model profile
   matches the field list at `BLUEPRINT_V2_4.md:111`, and `count_tokens()` as a method on
   that abstraction rather than a module function — so the chars/3.5 estimate is an
   implementation, per the row.
2. Provider tests **green against the mock** (`V1_SLICE_MASTER_PLAN.md:1044`). No live
   endpoint, no credential, no network call in any test.
3. The unconfigured-endpoint behaviour decided at Q3 is pinned by a test.
4. If Q1 landed on a credential path: a test asserting a sentinel credential value appears in
   no served or logged surface.
5. `backend/tests/test_envelope_freeze.py` passes unchanged; no `contracts/` file modified.
6. `backend/app/mock_llm.py`, `backend/tests/test_health.py`, and
   `backend/app/routes/generate.py` are unmodified in `git diff --name-only`.
7. Decision record for Q1 committed, and for Q2 if it narrowed the board row.
8. Preflight exits 0. `close-block.ps1` reports `LOCAL-ONLY`, ticks the row, and commits once.
9. The evidence file records: the four answers verbatim; the `0026:312` obligation and why it
   falls to `P2-D`; the `BackendSupervisor.cs` forwarding gap if a new env var was added; the
   `/context/preview` token-value caveat for `P2-B`; and the `0027:174-180` disclosure threat
   model this block makes real.
