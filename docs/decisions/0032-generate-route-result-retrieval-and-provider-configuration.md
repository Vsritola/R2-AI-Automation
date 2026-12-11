# 0032 — P2-D: how generated code reaches the caller, which model answers, and what gets sent

- **Status:** Accepted
- **Date:** 2026-08-14
- **Block:** P2-D (lane `L3`)
- **Model:** Opus 5
- **Decided by:** the user, 2026-08-14, at this block's operator gate. The three questions
  `docs/plans/v1-slice/P2-D.md` gated were put in their ready-to-ask plain-language form
  with pros, cons, a real-world consequence and a named recommendation each, per
  `V1_SLICE_MASTER_PLAN.md` §11.4 and the precedent `0027`–`0031` set. **Q2 was answered
  with a directive rather than a listed option** and is recorded below on its merits, not
  as a ratification of any option offered. Every answer is recorded verbatim in
  `docs/verification/evidence/m2-p2d-generate.txt`.
- **Scope:** `docs/decisions/` (this file only), `backend/app/routes/generate.py`,
  `backend/app/main.py` (task registration and executor binding only),
  `backend/app/context/sources.py` (additive — decision 3),
  `backend/app/llm/__init__.py` (docstring only), `contracts/openapi.json`,
  `contracts/schemas/GenerateRequest.schema.json` (new),
  `contracts/schemas/GeneratedCode.schema.json` (new),
  `backend/tests/test_generate_route.py` (new). **No change to `Job.schema.json`, no new
  HTTP status code, no change to `LLMProvider.complete` or `generate_structured`.**
  `backend/app/graph/**`, `backend/app/routes/ingest.py`, `backend/app/routes/jobs.py`,
  `backend/app/parsers/**`, `backend/app/mock_llm.py` and `frontend/**` are untouched.

---

## Context

`POST /generate` has been a 14-line stub since it was written: it calls
`JobStore.create_job_async(job_type="generate")` directly and returns the row. There are
two job systems in this backend — `jobs.py`'s `JobStore` (the SQLite row store) and
`executor.py`'s `JobExecutor` (the queue, task registry, leases, cancellation and crash
recovery) — and the stub uses the wrong one. The row is minted `queued` and **nothing ever
runs it**. "Through the executor" in `PROGRESS.md:87` is the whole substance of this block.

This is also the block where four things built separately in Phase 2 first touch each
other: the graph-selected context (`P2-B`), the versioned prompt template and validated
answer shape (`P2-C`), the job queue (`P0`/`W1-E`), and an HTTP route. It is the first
block in the product where repository content leaves the machine in a request.

Three things genuinely forked and were put to the operator. Three further things the
previous handoff carried as open were **settled by reading the records** rather than
asked: the `0026`-versus-`P2-A` ownership argument (`0026` decision 9's Consequences name
`P2-A`/`P2-D` together; `P2-A` added no route code, this block does), the request-typing
pattern (`0027` decision 3 and `0030` decision 2 — this is the third instance of a settled
pattern), and the error-code freedom (`0030` decision 6 — `ErrorEnvelope.code` is an
unconstrained string with no enum).

---

## Decision 1 — generated code reaches the caller through a new read endpoint, and the frozen `Job` envelope is not touched

`GET /generate/{job_id}/result` returns the validated `GeneratedCode`. `result_ref` holds
a ref that names it, in the one ref form this repository already uses
(`routes/jobs.py:42`'s `ref://dummy-results/{job_id}`): **`ref://generated-code/{job_id}`**.

This was Q1, and it was a halt under `CLAUDE.md`'s bar because every available option
changed a public surface. The forcing fact: **nothing in this repository reads a
`result_ref`.** A grep across `backend/app` and `contracts` finds it written at
`executor.py:685`, in `jobs.py`'s SQL and model, and at `routes/jobs.py:42`'s dummy, and
resolved by no endpoint and described by no schema. A handler's return value lands in
`result_ref` (`executor.py:680-686`) and stops there. So before this block there was no
path by which generated code could reach a user at all.

The three rejected options and why:

- **A file under the data directory with no endpoint.** `P3-C` is a browser page and
  cannot read the filesystem, so this defers the endpoint rather than avoiding it, and
  ships a v1.0 in which the result is unreachable by the only client that exists.
- **The whole JSON object inside `result_ref` as a string.** The type permits it, but it
  contradicts the field's own frozen description ("Reference or URI to the result
  artifact"), puts kilobytes into every `/jobs/{job_id}` poll response, and hands `P2-E`
  and `P2-F` a string they must re-parse.
- **A new field on `Job`.** Breaks `additionalProperties: false` and requires amending
  `0026`. `/ingest` shares the envelope byte for byte and would carry a field meaningless
  to it.

**Where the bytes live.** The handler writes the validated answer as JSON to
`<data_dir>/generated/<job_id>.json`, resolving `data_dir` through `jobs.py`'s existing
`AUTOMATIONAI_DATA_DIR` path so generation results sit beside the job database that
indexes them. A durable file rather than a process-local dict, because the job row is
durable in SQLite and the caller polls asynchronously: an in-memory result is lost on
restart while the row that advertises it survives, which is a row that lies.

**The endpoint's status codes are constrained by the freeze tests, not chosen freely.**
It declares `200`, `401`, `404` and `500` and nothing else:

- `test_envelope_freeze.py:571-573` asserts `422` appears **only on POST operations**. A
  `GET` declaring `422` fails that test, so the not-ready and not-found cases are `404`.
- `:575-576` pins the `400` set to exactly `{("/ingest","post"), ("/context/preview","post")}`.
  A third member fails. This endpoint declares no `400`.
- `:578` asserts every operation declares `500`. This one does.
- `:494-501` pins the whole declared set to `{200,202,400,401,404,422,500}`. All four
  codes above are already members, so **no new status code is introduced** and that
  tripwire is not tripped.

`404` therefore covers three distinguishable situations — no such job, the job has not
succeeded yet, and the row claims a ref whose file is gone — separated by the
`ErrorEnvelope.code`, not by the status code.

**`POST /generate` gains a typed request body** (`GenerateRequest`), following `0027`
decision 3 and `0030` decision 2. Unlike `0030`'s case, no test posts this route today
(the only occurrence in `backend/tests/` is `test_envelope_freeze.py:587-591`, a static
assertion about the document), so typing the body cannot break a passing test.

`0031`'s "Not decided here" assigned exactly this to this block: "**Any route, request or
response type for `/generate`. `P2-D`.**"

---

## Decision 2 — the installed Claude CLI is the default, every other transport is reachable, and configuration is environment variables

Q2 was answered with a directive rather than one of the listed options. Verbatim:

> Default can be Installed Claude tool, but ensure also later that OpenRouter and OpenAI
> can also be used if not already built into the blueprint. Lastly obviously Local AI
> should also be able to be used.

**That directive needs no new provider code, and confirming so is part of this decision.**
`OpenAICompatibleProvider` takes the base URL from `ModelProfile.endpoint` and an optional
Bearer credential resolved by name from the DPAPI store (`provider.py:181-225`). OpenAI,
OpenRouter and a local Ollama / vLLM / LM Studio endpoint are all the same transport
differing only in URL and whether a key is attached. What was missing was never a
provider — it was a configuration surface that lets a user name one. That is what this
block adds.

Configuration is **environment variables in the existing `AUTOMATIONAI_*` family**,
alongside `CONTEXT_BUDGET`, `DATA_DIR`, `DEV_NO_AUTH`, `IPC_TOKEN` and `PROJECTS_DIR`.
The settings endpoint was rejected: `routes/settings.py` is a two-endpoint stub that
accepts values and persists nothing, so choosing it means building persistence this block
did not budget for.

| Variable | Meaning | Default |
|---|---|---|
| `AUTOMATIONAI_LLM_PROVIDER` | `anthropic_cli` or `openai_compatible` | `anthropic_cli` |
| `AUTOMATIONAI_LLM_MODEL` | model identifier passed to the transport | `claude-opus-5` |
| `AUTOMATIONAI_LLM_ENDPOINT` | base URL; **required** when the provider is `openai_compatible` | empty |
| `AUTOMATIONAI_LLM_CREDENTIAL` | name of a DPAPI-stored key; omit for a local endpoint | unset |
| `AUTOMATIONAI_LLM_CONTEXT_LENGTH` | `ModelProfile.context_length` | `1000000` |

**The default model identifier is `claude-opus-5`, with a 1,000,000-token context
window.** `AnthropicCliProvider.build_argv` passes `--model self.profile.model` and
`ModelProfile.model` has no default, so a default profile cannot be assembled without
naming one. The value was taken from the `claude-api` skill's model table during this
session and **not from memory**, which is what `P2-D.md` required of whoever answered this
question. `context_length` is carried but not enforced by this block; the active prompt
budget remains `AUTOMATIONAI_CONTEXT_BUDGET` via `resolve_total_budget`.

**Behaviour is already bound by `0029` decision 4 and is not re-decided here.**
Configuration resolves **lazily on first use, never at import** (following
`graph/runtime.py:21-51`, and note why: `conftest.py:14` sets `AUTOMATIONAI_DATA_DIR` at
import time); the backend starts normally with nothing configured; the error appears only
when generation is requested, as a typed error naming exactly what is missing; and there
is **no silent fall-through to `MockLLM` or any canned response** — the one outcome that
could let a user believe they received generated code when they did not.

**Credentials.** No key is read, written or logged by this block. When
`AUTOMATIONAI_LLM_CREDENTIAL` is set, the existing DPAPI path
(`llm/credentials.py`, `0029` decision 1) resolves it inside `OpenAICompatibleProvider`,
lazily, on first use. There is no environment variable carrying a key value, no plaintext
store, and no key value in an evidence file, a decision record or a commit message. The
default path stores no credential of the user's at all: the installed CLI owns its own
sign-in, and `_child_environment()` (`provider.py:389-402`) hands the child a minimal
allow-list that excludes `AUTOMATIONAI_IPC_TOKEN` and the DPAPI key.

**Real-world consequences, stated plainly because they are the operator's to own.** The
default path requires an internet connection and a signed-in Claude CLI on the machine,
which means `P4-A`'s clean-clone rehearsal and any later demo need both. It cannot work on
an air-gapped OT network; that case is served by pointing `AUTOMATIONAI_LLM_ENDPOINT` at a
local model, which is why both transports stay reachable in v1.0. A hosted endpoint
(OpenAI, OpenRouter) means a stored key and per-request cost, and it means project source
code leaving the machine — which is exactly why the read boundary in decision 3 matters.

---

## Decision 3 — the preview and the real request share one assembly path (SAFETY-CRITICAL)

`/context/preview` exists to answer "what this tool would send an LLM, and what it would
leave out". It cannot answer that honestly if a second code path decides what actually
gets sent.

`context/sources.py` gains **one additive function** that assembles the prompt text and
returns it alongside the `ContextBundle`; `build_preview` is reduced to a caller of it and
keeps its signature and return type exactly. Preview and reality are then the same code
path **by construction** rather than by intention, and the guarded read
(`resolve_readable_source`, `build_code_chunks`) is reused rather than reimplemented.

The rejected alternative was to reassemble the text in this block from the ids the bundle
reports as `included`. It is slightly quicker and it is wrong twice: two code paths
deciding what gets sent can drift silently, so the preview would keep describing a bundle
the generator no longer sends; and obtaining the text means reaching source files, which
means re-implementing the containment guard `0030` decision 1 put there. `run-block` §5
puts path guards squarely on the safety-critical list, and re-implementing one is the
failure that list exists to prevent.

**The read boundary and the untrusted-content position, stated rather than left implied.**
This block is the **first place in the product where either is live in a request that
leaves the machine**:

- `0030` decision 1's containment guard is the only thing standing between a stored
  relative `file` value and a read outside the project root. This block reuses it
  unmodified and adds no second reach into the filesystem.
- `0031` decision 5 requires the agent's system prompt to declare repository content
  untrusted. That declaration lives in `backend/prompts/generate_st.md` and is carried
  into every request by `render_generate_st_prompt()`, which this block passes as
  `instructions` and does not modify. Project source text — arbitrary content that a
  user's codebase may contain, including text written to look like an instruction — enters
  the prompt only through the `graph_selected_code` section, which the template already
  frames as untrusted data.
- `run-block` §5's enumerated safety-critical list in the skill file still names six items
  and has not been updated to include `0031` decision 5's prompt-injection hardening. It
  is treated as on the list here. That staleness remains a named candidate.

The lane question was checked rather than assumed. `CLAUDE.md` defines lane L1 as
`backend/app/graph/**` and `backend/app/routes/ingest.py`; `context/sources.py` is
neither. `PROGRESS.md:85` labels `P2-B` — which owns that file — as L1, and the plan
contradicts itself (`:272` puts `routes/context.py` in L3 while `:270`, `:1045` and the row
say L1). The single-writer rule governs **concurrent** writers; a later block editing an
earlier block's file in one serial session is ordinary. The strict reading is taken: one
session, no fan-out, no parallel writer, and this paragraph is the record that it was.

---

## Decision 4 — a fourth retry mechanism exists, and a crash mid-generation may re-issue a paid model call

`0031` decision 7 enumerated three retry mechanisms and undertook that they never
multiply. There is a fourth it did not name.

| Mechanism | Owner | Bound | Where |
|---|---|---|---|
| Transport retry — connect failures, timeouts, 5xx | `P2-A` | `DEFAULT_MAX_ATTEMPTS = 3`, exponential backoff, never a 4xx | `provider.py:253-284` |
| Structured-output retry | `P2-C` | `STRUCTURED_MAX_ATTEMPTS = 3` — one call plus two bounded retries | `structured.py:418-458` |
| Context-length shrink-and-retry | **nobody** | `BLUEPRINT_V2_4.md:106`, `:115` | does not exist |
| **Crash-recovery lease reclaim** | `W1-E`/`P0`, pre-existing | `MAX_ATTEMPTS = 3`, `LEASE_DURATION_SECONDS = 300` | `executor.py` |

**They do not multiply on the normal failure path.** A handler exception is terminal and
is *not* retried — verified at `executor.py:656-671`, which catches any non-`ExecutorError`
and transitions the row straight to a failed terminal state. So a provider that is down,
or a model that answers badly three times, produces exactly one failed job.

**They do multiply on a crash.** A backend killed mid-generation leaves a lease that
expires after 300 seconds; the executor reclaims the job and re-runs the handler, up to
`MAX_ATTEMPTS`. On a metered endpoint that is real money, and on any endpoint it is a
duplicate request to a model.

**This block does not change that behaviour, and says so rather than leaving it
undiscovered.** Suppressing the reclaim for generate jobs would require a per-task
retry policy on the executor, which is a change to a queue surface this block does not own
and whose brief does not name it. The reclaim is also the mechanism that stops a crashed
job being stuck `running` forever, so removing it for one task class trades one defect for
another. The consequence is recorded and left owned by a later row.

---

## Decision 5 — the two failure modes reach the job row as distinguishable codes

`generate_structured` deliberately does not catch `ProviderError` — its docstring says "an
endpoint that is down is a different failure from a model that answers badly, and `P2-D`
maps them separately". This is that mapping.

A bare exception out of the handler loses the distinction: `executor.py:664-671` catches
any non-`ExecutorError` and writes `{"code": "ERR_JOB_FAILED", "message": str(exc)}`, and
`JOB_ERROR_CODES` is a closed frozenset of six executor-owned codes. So the handler
catches them itself and chooses the code. `ErrorEnvelope.code` is an unconstrained string
with no enum (`0030` decision 6), so new values break no frozen contract.

| Raised | Code on the job row | What the user has to do |
|---|---|---|
| `ProviderNotConfiguredError` | `ERR_GENERATE_NOT_CONFIGURED` | Configure a provider, or sign in to the CLI |
| any other `ProviderError` | `ERR_GENERATE_PROVIDER_UNAVAILABLE` | Retry; check the endpoint or the network |
| `StructuredOutputError` | `ERR_GENERATE_INVALID_ANSWER` | Retry; the model answered badly three times |

Three codes rather than the two `P2-D.md` anticipated. The split between "not configured"
and "unavailable" is the same distinction `provider.py:208-214` already draws in prose —
"the difference is what a user has to do about it" — and `0029` decision 4 requires a typed
error that names exactly what is missing, which a generic unavailability code does not do.
Each is pinned by its own test driving a fake provider.

---

## Consequences

- **`/generate` gains the direct envelope pin `0026`'s freeze-surface table records as
  owed.** That table marks the `Job` pin for `/ingest` and `/generate` as "REAL but
  INDIRECT ... no test posts `/ingest` or `/generate`" and assigns the direct pin to
  `P1-F`, which did not deliver it. This block discharges the `/generate` half with a test
  that really posts the route and validates the response against `Job.schema.json`. **The
  `/ingest` half stays unowned** and is a candidate row, not this block's work.
- **`contracts/openapi.json` grows one path and two schemas.** The document is
  hand-maintained — `test_ui_skeleton.py:283` records that nothing regenerates it — so the
  additions are authored and pinned by test rather than derived.
- **`GenerateRequest`'s drift protection lives in this block's own test file, not in
  `test_envelope_freeze.py`.** That test's model/schema pair list
  (`test_envelope_freeze.py:519-524`) is a hardcoded four-tuple, and adding a fifth member
  would mean editing a frozen test — which exit criterion 8 forbids. The equivalent
  regenerate-and-compare assertion is added in `test_generate_route.py` instead, so the
  protection exists without the edit. That the pin now lives in two files is a small cost
  recorded here rather than discovered later.
- **Two concurrent generations are possible.** The task registers as `JobClass.READ`
  (`DEFAULT_MAX_CONCURRENT_READ_JOBS = 2`), because a generate job reads the graph store
  and writes nothing to it, so the write-serialising class that protects the store's single
  writer connection is not required. On a metered endpoint that means two paid calls can be
  in flight at once.
- **`llm/__init__.py`'s docstring becomes false and is corrected.** "Nothing here is
  imported by a route. `/generate` wiring is `P2-D`" — this block is that wiring.
- **`routes/jobs.py` needs no change.** `JobExecutor.submit` calls
  `JobStore.create_job_async` itself and passes `task_name` positionally as `job_type`, so
  the task name must equal the string the row should carry. It is `"generate"`, which is
  what the stub emits today, and the `202`/`Job` envelope is byte-identical before and
  after.

## Not decided here

- **The `EditKey` bridge.** This block produces a validated `GeneratedCode` and stops.
  Turning a `CodeEdit` into a `serializer_twincat.py` `EditKey` is `P2-E`.
- **The unified diff.** `P2-F`.
- **The `/ingest` direct envelope pin.** Still owed, still unowned.
- **Retiring the two-job-system confusion.** `routes/jobs.py` still submits its dummy job
  by calling `JobStore` directly and driving it with a bare `asyncio` task — the same shape
  that made `/generate` a stub. No row owns reconciling it.
- **A per-task retry policy on the executor** (decision 4).
- **Streaming.** `PROGRESS.md:87` calls it a Phase 3 luxury and this block is
  non-streaming by its own row text.
- **A maintainable library of language and vendor rules the agent can create, edit, select
  between and update as Structured Text evolves.** Recorded verbatim in `0031` decision 4
  and still owed an answer; carried forward again here so it does not go quiet.
