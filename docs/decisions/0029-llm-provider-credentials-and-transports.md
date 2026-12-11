# 0029 — P2-A: where a provider credential lives, and how each provider is reached

- **Status:** Accepted
- **Date:** 2026-08-14
- **Block:** P2-A (lane `L3`)
- **Model:** Opus 5
- **Decided by:** the user, 2026-08-14, at this block's operator gate. The four questions
  `docs/plans/v1-slice/P2-A.md` gated were put in plain language with pros, cons, a real-world
  consequence and a named recommendation each, per `V1_SLICE_MASTER_PLAN.md` §11.4 and the
  precedent `0027` and `0028` set. **Two answers came back changed rather than chosen**, and
  both changes are recorded below on their merits, not as ratifications: Q1's option (b) was
  accepted *after* the executing session withdrew a wrong objection to it, and Q2 was answered
  with a design the question did not offer. Answers are recorded verbatim in
  `docs/verification/evidence/m2-p2a-provider.txt`.
- **Scope:** `docs/decisions/` (this file only), `backend/app/llm/**` (new),
  `backend/pyproject.toml`, `backend/requirements-runtime.txt`, `backend/requirements*.lock`,
  `backend/tests/`. **No route code**, no `contracts/**`, no `backend/app/mock_llm.py`,
  no `backend/app/routes/generate.py`. Lane `L1` (`backend/app/graph/**`,
  `backend/app/routes/ingest.py`) untouched. `frontend/**` frozen (`0018`) and untouched.
- **Amends:** nothing. Decision 3 **deviates** from `BLUEPRINT_V2_4.md:111` and says so on its
  face; the blueprint is read-only (`CLAUDE.md`) and a deviation is recorded here rather than
  edited into it.
- **Related:** `0008` §2.2 rule 3 and `0020` Decision 6 (the safety-critical halt rule),
  `run-block` §5 (its in-repo restatement), `0017` seam 13 and seam 14 (DPAPI for secrets;
  offline-first), `0018` (the frozen WPF client), `0019` (why nothing pushes), `0026` and
  `0027` (the frozen envelopes this layer will eventually feed), `0028` decision 2 (the
  generalisation of the token category from "the auth scheme" to any surface a secret can
  leak into).

## Context

`P2-A` is the first block in this project that can make an outbound network call, and the
first that can hold a long-lived credential. Neither capability exists anywhere in the
repository today, and the four questions the brief gated all turn on that.

Five facts were re-derived at the gate before anything was decided, and all five held:

1. `backend/app/llm/` does not exist. `Test-Path` → `False`.
2. `httpx==0.26.0` is declared in `backend/pyproject.toml:25` (dev/test tier) and is absent
   from `backend/requirements-runtime.txt`.
3. No secret-storage convention exists.
   `git grep -i -e dpapi -e keyring -e CryptProtectData` over `backend/ frontend/ scripts/
   installer/` → **exit 1, empty stdout**, which is the passing result for an absence claim.
   No `.env*` file exists anywhere in the tree (count 0). `.gitignore` matches no `.env`,
   `*.key`, `secret` or `credential` pattern (`Select-String` → exit 1, no output).
4. The promise those greps fail to find is real and specific: `BLUEPRINT_V2_4.md:55` —
   "secrets encrypted with Windows DPAPI — never plaintext", restated at `:177`, kept by
   `0017` seam 13 (`13. Keep DPAPI for secrets.`).
5. `backend/tests/test_envelope_freeze.py` passed **25/25, exit 0** before any change.

## Decision 1 — a provider credential is stored with DPAPI, never in an environment variable (SAFETY-CRITICAL)

**Decision.** An outbound provider API key is never read from an environment variable and
never written anywhere in plaintext. It is stored DPAPI-protected under
`AUTOMATIONAI_DATA_DIR`, and it is put there by a **one-time console command**
(`python -m backend.app.llm.credentials`) that reads the key from a prompt, encrypts it, and
writes the ciphertext. The provider decrypts it lazily on first use and holds it only for the
lifetime of the call.

**Reason.** The blueprint already made a specific promise about secret storage and nothing
implements it. An environment variable is the house idiom for *configuration*
(`auth.py:22-23`, `jobs.py:15`, `graph/project_walk.py:42`) and would have been the cheap
answer, but it stores the value in readable form and would therefore be a documented
**deviation from the blueprint**, which is operator territory regardless of how the
category question in Decision 2 lands. The operator chose the blueprint's own answer.

**A wrong objection, withdrawn.** The executing session first argued option (b) was close to
unbuildable — "a safe with no door" — because the v1.0 slice has no settings screen through
which a key could be entered, and `frontend/**` is frozen. The operator did not accept that
framing and was right not to: the door does not have to be a screen. A one-time console
command populates the store with no UI at all, and is a few dozen lines. The objection is
recorded because it was made at the gate and because the reasoning error is instructive —
"no UI exists" was treated as "no input path can exist".

**Constraints, binding on this and every later block.**

- No credential value may appear in any committed file, test fixture, log line, error
  message, or served byte. Pinned by a sentinel test, following the `P1-G` / `0028`
  precedent of asserting a deliberately-absent value.
- Current-user DPAPI scope, not machine scope: the ciphertext is useless if copied to
  another machine or read by another account.
- The reader raises rather than defaulting when no credential is stored. There is no
  fallback to an environment variable — a fallback would silently reintroduce the plaintext
  path this decision exists to close.
- The setup command never echoes the key and never accepts it as a command-line argument,
  where it would land in shell history and in the process table.

**Non-Windows.** DPAPI is a Windows API. The backend targets Windows (`0018`; the WPF
supervisor launches it), so this is not a portability regression, but the module raises a
clear typed error rather than crashing with an import failure elsewhere, and the tests skip
rather than fail off-Windows.

## Decision 2 — an outbound provider credential is on the safety-critical list

**Decision.** For the purposes of `run-block` §5 / `0008` §2.2 rule 3 / `0020` Decision 6, a
credential proving *this tool's* identity to a third party is on the safety-critical list,
alongside the inbound session token. A block touching one halts and takes a record.

**Reason, both sides, so a later block inherits a determination instead of re-litigating it.**

*Against.* Every citation of "auth/token" in `BLUEPRINT_V2_4.md:299` (§15.1 rule 2) and
`0008:29` resolves to the **session bearer token / localhost IPC scheme** — `auth.py`, `401`
semantics, the dynamic-port handshake. An outbound provider key touches no route, no `401`,
no `protected_dependency`, and no inbound trust boundary. `provider` returns exit 1 across
all 28 prior records: no record has ever treated a provider layer as being on the list. Read
expansively the list becomes unbounded.

*For, and decisive.* `0028` decision 2 already generalised the category from "the auth
scheme" to *any place a secret could leak into a readable surface*, and did so precisely
because "the temptation arrives in the **next** block". This is that next block. An outbound
key is long-lived, must be read, held in process, and attached to a request header —
structurally the same failure surface `auth.py` is guarded for, with **no existing
convention to inherit**. And `run-block` §5's own stated guard is against exactly the shape
of reasoning in the paragraph above: W5-F's undetermined question was literally "may I add a
read-only store method", which read as reversible and low-risk.

## Decision 3 — the Anthropic provider delegates to the locally installed Claude Code CLI (SAFETY-CRITICAL)

**Decision.** The Anthropic provider does **not** speak HTTP to `api.anthropic.com`, does not
vendor the `anthropic` SDK, and holds no Anthropic credential. It invokes the separately
installed, separately authenticated Claude Code CLI as a child process
(`claude --print --output-format json --model <id>`), writes the prompt to the child's stdin,
and parses the child's JSON result. Authentication, updates, and account management belong
entirely to that installed tool.

**Reason.** This is the operator's design, given at the gate in answer to Q2, and the analogy
they drew is exact: as an editor integrates an assistant that the user installs and signs
into separately, rather than embedding a copy of it. It was not among the three options the
question offered, and it is better than all three:

- It ships nothing Anthropic inside this program — no second dependency tree, no transitive
  surface, no `P4-B` licence obligation, nothing for PyInstaller to bundle.
- It removes the Anthropic credential question entirely rather than answering it, which is
  why Decision 1's key path is now needed only for a **hosted OpenAI-compatible** endpoint.
- It sidesteps a genuine collision. This repository's `claude-api` skill requires that code
  calling Claude go through the official SDK and forbids an OpenAI-compatible shim; Q4's
  recommendation was to promote `httpx` and speak both protocols directly. Delegation
  dissolves the fork: it is not a library call, so neither branch binds.

**Verified at the gate, not assumed.** `claude.exe` resolves on this machine
(`C:\Users\maddv\.local\bin\claude.exe`), and `claude --help` documents `-p/--print`
("Print response and exit (useful for pipes)"), `--output-format` (`text` | `json` |
`stream-json`, "only works with --print"), `--input-format`, and `--model`. The design rests
on flags read from the installed tool's own help output, not from memory.

**Deviation from the blueprint, stated plainly.** `BLUEPRINT_V2_4.md:111` specifies
"Provider abstraction over **OpenAI-compatible chat-completions APIs**" — one wire protocol.
A subprocess transport is not that. `Anthropic` appears zero times in `BLUEPRINT_V2_4.md` and
zero times across `0001`–`0028`, so the second provider rests on the `PROGRESS.md:84` board
row alone, and *how* it is reached rests on this record alone. The board row is **not**
narrowed: it asked for OpenAI-compatible + Anthropic and it gets both.

**Offline-first is preserved and its boundary named.** `0017` item 1 and seam 14 are
untouched: zero outbound traffic unless an endpoint is explicitly configured. On an
air-gapped OT network the Anthropic provider cannot work — that tool needs internet and an
account — and that is the correct outcome, because the blueprint's default endpoints
(Ollama, vLLM, LM Studio, `BLUEPRINT_V2_4.md:58`) are local and are served by the
OpenAI-compatible provider. The air-gapped case loses nothing it was promised.

**Process-spawning constraints. This is the new safety-critical surface.**

- The executable is resolved with `shutil.which` and is **never** taken from caller input,
  request payload, or ingested project content.
- `shell=False`, argument list form. No string is ever handed to a shell.
- The prompt is written to **stdin only** — never as a command-line argument, where it would
  be visible in the process table and in any shell history.
- A hard timeout bounds every call and the child is killed on expiry.
- The child's environment is an explicit minimal dict. It does not inherit
  `AUTOMATIONAI_IPC_TOKEN`, and it is never handed the DPAPI-protected key from Decision 1.
- A non-zero exit, an empty stdout, or unparsable JSON all surface as this layer's typed
  error. Nothing partial is ever returned as if it were an answer.
- **No `CREATE_BREAKAWAY_FROM_JOB`, now or later.** The WPF supervisor puts the backend into
  a Job Object named `AutomationAI_Backend_Job` with
  `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` (`frontend/AutomationAI/Native/JobObject.cs:66`,
  assigned at `frontend/AutomationAI/Services/BackendSupervisor.cs:511-551`). On Windows a
  process created by a process already in a job is assigned to that job automatically unless
  the job permits breakaway *and* the child is created with `CREATE_BREAKAWAY_FROM_JOB`.
  This block sets no such flag, so a delegated CLI process dies with the backend. This is
  written down so that a later block does not add a breakaway flag for an unrelated reason
  and silently orphan a child process that the Job Object exists to prevent.
- `0027:174-180` names the disclosure threat this layer makes real — that ingested plant
  content becomes material the tool feeds to an external LLM. Delegation does not change
  that threat; it changes only which program carries the bytes off the machine. The
  ingest-side path guard `0027` decision 5 built is upstream of this and remains the control.

## Decision 4 — an unconfigured provider is not a startup failure

**Decision.** The backend starts normally with no provider configured. The error appears only
when generation is actually requested, as a typed error naming exactly what is missing —
no endpoint, no stored credential, or no installed CLI. There is **no** silent fall-through
to `MockLLM` or to any canned response.

**Reason.** Offline-first (`0017` item 1) makes "nothing configured" the *normal* state, not
an error state: parsing, indexing and browsing are most of what this tool does and none of it
needs an LLM. A startup refusal would make the tool unusable for the work it was built for.
A silent fake would be worse than either — it is the one option that can let a user believe
they received generated code when they received a placeholder. `BLUEPRINT_V2_4.md:115`
already names the required user-visible shape: a clear "endpoint unreachable" state, never
a hang.

Configuration resolves **lazily on first use, never at import**, following
`backend/app/graph/runtime.py:21-51` and for the reason recorded there:
`backend/tests/conftest.py:14` sets `AUTOMATIONAI_DATA_DIR` at import time, so a module that
binds configuration at import inherits that ordering fragility.

## Decision 5 — `httpx` is promoted to the runtime dependency tier

**Decision.** `httpx==0.26.0` moves from the dev/test tier into
`backend/requirements-runtime.txt` and `[project] dependencies`. Both lock files are
regenerated with the exact command at `backend/requirements.txt:4-6`. No vendor SDK
(`openai`, `anthropic`) and no `tiktoken` is added.

**Reason.** The OpenAI-compatible protocol is a plain JSON POST. `httpx` is already pinned,
already installed, and already present as FastAPI `TestClient`'s transport. Decision 3
removes the only reason a vendor SDK would have been considered.

**What the promotion actually costs, measured rather than asserted.** An earlier draft of
this decision claimed the promotion "adds no new transitive tree". That is true of
`backend/requirements.lock`, whose input list already carried `httpx`, and **false** of
`backend/requirements-runtime.lock`, which gained four packages when regenerated:
`httpx==0.26.0`, `httpcore==1.0.9`, `certifi==2026.7.22` and `sniffio==1.3.1` — 25 inserted
lines against 2 deleted. All four were already vendored in the dev tier and hash-pinned, so
nothing new enters the repository; what grows is the *shipped* set, and `W6-B`/`DEF-17b` owns
that once a bundle exists. The claim is corrected here rather than left standing, because a
frozen surface asserting an unmeasured number is the failure mode this project's evidence
rules exist to prevent.

`uv pip install --require-hashes --dry-run -r backend/requirements-runtime.lock` audits 28
packages and reports "Would make no changes", exit 0 — so `0009` DEF-09's hash-locked install
still resolves. It was run with `uv`, not `pip`: the project virtualenv has no `pip` module
(`No module named pip`), which is itself worth knowing before a later block writes an install
step around one.

## Not decided here

- **No route code.** `/generate` wiring is `P2-D`. `0026:312` names `P2-A`/`P2-D` as owing the
  `Job`-envelope hardening for `/generate`; this block adds no route and no request-shape
  change, so it cannot discharge that obligation and it falls entirely to `P2-D`. The block
  **verifies** this by running `backend/tests/test_envelope_freeze.py` before and after.
- **Prompt templates** are `P2-C` (`backend/prompts/**`, `BLUEPRINT_V2_4.md:116`).
- **Token *values*** on `/context/preview` are `P2-B`. `ContextBundle.schema.json` makes
  `total_tokens` and `sections[].token_count` required under `additionalProperties: false`;
  if `provider.count_tokens()` later computes those numbers its values become
  contract-visible through P2-B's envelope even though the function stays an implementation
  detail. That changes what `P2-B` may assume, not this row.
- **Env-var plumbing to the WPF client.** `BackendSupervisor.cs:102-103` forwards only
  `AUTOMATIONAI_DATA_DIR` and `AUTOMATIONAI_IPC_TOKEN` into the backend process, and
  `frontend/**` is frozen (`0018`). Any new environment variable this layer reads is
  therefore **not** forwarded by the frozen client. This block avoids adding a required one —
  the credential store lives under the already-forwarded `AUTOMATIONAI_DATA_DIR` — but the
  gap is real for any later block that needs one.
- **Which model profile ships as the default configuration**, and the `/generate` request
  shape that selects one. Both belong to the block that first serves a real request.
- **Streaming.** `V1_SLICE_MASTER_PLAN.md:1047` makes `P2-D` non-streaming first and
  defers streaming to Phase 3, overriding `BLUEPRINT_V2_4.md:114`.
