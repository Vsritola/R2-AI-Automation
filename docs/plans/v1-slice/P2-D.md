# Block P2-D — `/generate` through the executor, non-streaming

`PROGRESS.md:87`. Lane **L3**. `dep:P2-B,P2-C` (both `done`). Row text, verbatim:

> /generate through the executor, non-streaming first. Streaming is a Phase 3 luxury

Brief authored 2026-08-14 at `c05160f`. The row was `spec:-`; this file is the brief.
**Execution is owed to a fresh session** per `run-block` §1.3 — operator-directed at the
gate that authorised this brief.

This is the block where the four things built separately in Phase 2 first touch each other:
the graph-selected context (`P2-B`), the versioned prompt template and the validated answer
shape (`P2-C`), the job queue (`P0`/`W1-E`), and an HTTP route. Today `/generate` is a
14-line stub that creates a job row and returns it, and **nothing ever runs that job**.

Read §"The three questions" before writing any code. **Q1 touches the frozen `Job` envelope**
and is a halt under `CLAUDE.md`'s bar; **Q2 has real-world consequences** — money, a
credential, and whether source code leaves the machine — and belongs to the operator whatever
the records imply; **Q3 is the read boundary**, which `run-block` §5 puts on the
safety-critical list.

---

# Local-only mode governs this block

Decision `0019`. Nothing pushes. `scripts/close-block.ps1 -BlockId P2-D` runs its
`LOCAL-ONLY` path: preflight, evidence, tick, one commit. No ledger entry, no CI watch.
Run `-WhatIf` first and read the **mode line**; halt if it prints `PUSH` or `HALT` when you
expected `LOCAL-ONLY`.

# Model routing

`V1_SLICE_MASTER_PLAN.md:1047` marks this row size **M**. §11.2 at `:900` routes **L3 LLM →
Sonnet**, with the parenthetical "Opus for the budget-manager design only" — that was `P2-B`,
closed. On a plain reading this row routes to **Sonnet**. §11.2 still routes **no `PLAN`
row**, which is what brief-authoring is; that gap is unfixed and remains a standing candidate.
Raise routing at the gate: the operator has chosen to stay on the authoring session's model
at every recent gate, and that is a cost decision, not a technical one.

# Target files

**Creates:**

- `docs/decisions/0032-*.md` — the record Q1, Q2 and Q3 all require. **Next free number is
  `0032`** (`docs/decisions/` runs `0001`–`0031`, 31 files). Commit it **before** the code it
  governs, as `0031` was committed at `b2746e2` ahead of any validation code.
- `backend/tests/test_generate_route.py` — the block's tests. Name follows
  `test_ingest_route.py` and `test_context_preview_route.py`.

**Modifies:**

- `backend/app/routes/generate.py` — the block's centre. Types the request, submits to the
  executor, and carries the task handler, following `routes/ingest.py` structurally.
- `backend/app/main.py` — registers the generate task on `job_executor.registry` and binds the
  executor into the route, exactly as `main.py:44-50` already does for ingest. **This is the
  only reason to touch `main.py`;** do not reorder routers, do not touch the `/ui` block, do
  not touch the auth guard.
- `backend/app/context/sources.py` — **only if Q3 lands on (a)**, and then additively: a
  function that returns the assembled prompt text alongside the bundle, with `build_preview`
  kept as the caller it already is. See the lane note below before writing a line here.
- `backend/app/llm/__init__.py` — **docstring only**, and only to strike the sentence
  "Nothing here is imported by a route. `/generate` wiring is `P2-D`", which this block makes
  false. Do not add an `__all__` to a package that has never had one.
- `contracts/openapi.json` and possibly a new `contracts/schemas/*.json` — **only if Q1 lands
  on an option that adds an endpoint or a response type**, and then the record comes first.

**Explicitly out of scope and unmodified:**

- `backend/app/graph/**` and `backend/app/routes/ingest.py` — lane **L1, strictly serial**.
  `ingest.py` is this block's structural template and must be **read, never edited**. Nothing
  in this block needs the graph store's write surface.
- `backend/app/parsers/serializer_twincat.py` — the generated-text → `EditKey` bridge is
  `P2-E`, which `PROGRESS.md:88` calls the most under-estimated block in the plan. This block
  produces a validated `GeneratedCode` and stops there. **Do not convert an edit into an
  `EditKey`, and do not call `rewrap`.**
- `backend/app/llm/provider.py` and `backend/app/llm/structured.py` — `P2-A`'s and `P2-C`'s,
  both closed. This block is their **first caller** and changes neither. Any change to
  `LLMProvider.complete`'s signature or to `generate_structured`'s is a halt.
- `backend/app/mock_llm.py` — leave it. `0029` decision 4 forbids any fall-through to it.
- `backend/app/routes/jobs.py` — `/jobs/{job_id}` already serves the job row this block's
  submission mints, because `JobExecutor.submit` calls `JobStore.create_job_async` itself.
  Polling needs no change. Do not touch the dummy job.
- `frontend/**` (frozen, `0018`).

**Lane note on `context/sources.py`.** `CLAUDE.md` defines lane L1 as `backend/app/graph/**`
and `backend/app/routes/ingest.py`; `context/sources.py` is neither. But `PROGRESS.md:85`
labels `P2-B` — which owns that file — as L1, and the plan contradicts itself about it
(`:272` puts `routes/context.py` in L3 while `:270`, `:1045` and the row say L1). The
single-writer rule is about **concurrent** writers, and this block is one serial session; a
later block editing an earlier block's file is ordinary. Proceed if Q3 lands on (a), take the
strict reading — no fan-out, no parallel writer, one session — and record that you did.

---

# Facts this brief already resolved — do not re-derive

Each was derived first-hand at `c05160f` while authoring. Re-confirm any that a decision
turns on; do not spend the session re-deriving the rest.

1. **`routes/generate.py` is 14 lines.** It takes `payload: dict`, calls
   `job_store.create_job_async(job_type="generate")` and returns the row. It imports no
   provider, no template, no context builder.

2. **There are two job systems and the stub uses the wrong one.** `backend/app/jobs.py` holds
   `JobStore`/`JobModel` — the SQLite row store. `backend/app/executor.py` (995 lines) holds
   `JobExecutor`: the queue, the task registry, leases, cancellation, crash recovery. The stub
   calls `JobStore` **directly**, so the row is minted `queued` and **nothing ever runs it**.
   "Through the executor" in the row text is the whole substance of this block.

3. **`routes/ingest.py` is the exact structural precedent** and was written for this purpose.
   It declares a `JobSubmitter` Protocol with the single method it needs, holds a module-level
   `_executor` bound by `main.py:50` through `register_executor`, defines a handler
   `ingest_task(ctx: JobContext, payload: IngestRequest) -> str | None`, and the route calls
   `_executor.submit(NAME, request)` then reads the row back through `job_store.get_job_async`.
   `main.py:44-49` registers the task with a `JobClass` and the payload model.

4. **The frozen `202`/`Job` envelope survives the move.** `JobExecutor.submit` calls
   `JobStore.create_job_async` itself (`executor.py:543-547`), and passes `task_name`
   positionally as `job_type` — so the task name must equal the string the row should carry.
   Use `"generate"`, which is what the stub emits today, and the envelope is byte-identical
   before and after.

5. **A handler's return value becomes `result_ref`.** `executor.py:680-686` transitions to
   `SUCCEEDED` with `result_ref=result`. `ingest_task` returns a project-directory string.

6. **`result_ref` has no consumer anywhere in this repository.** A grep across `backend/app`
   and `contracts` finds it written (`executor.py:685`, `jobs.py`'s SQL and model,
   `routes/jobs.py:42`'s dummy `ref://dummy-results/{job_id}`) and **read by nothing**. No
   endpoint resolves a ref; no schema describes one. This is Q1.

7. **`Job.schema.json` is `"additionalProperties": false`.** `result_ref` is typed
   `["string", "null"]` and *described* as "Reference or URI to the result artifact". Adding a
   field to carry generated code is a break of a frozen envelope and a halt under `CLAUDE.md`.

8. **`0026` decision 9 settles the ownership argument the handoff left open.** `/generate` is
   in the freeze on the `P1-E` board row's authority (not `0010`'s Residual), and `0026`'s
   Consequences name **"`P2-A`/`P2-D` harden against the `Job` envelope for `/generate`"** —
   both, not one. `P2-A` added no route code and `P2-D` adds it, so **`P2-D` owns it**. This
   is resolved by reading; it is not an open question and needs no gate.

9. **`/generate` has no `requestBody` in `contracts/openapi.json`.** The entry declares
   `202` → `Job` plus `401`/`422`/`500` → `ErrorEnvelope`, and nothing else. `0026` says of
   all five journey routes that the request bodies "are `payload: dict` ... and therefore
   constrained by nothing". Typing this request follows `0027` decision 3 (`/ingest`) and
   `0030` decision 2 (`/context/preview`) — it is the third instance of a settled pattern.

10. **No test posts `/generate`.** The only occurrences in `backend/tests/` are
    `test_envelope_freeze.py:587-591`, a static assertion about the openapi document. So
    typing the request body **cannot break a passing test** — this block does *not* face
    `0030`'s constraint, where `test_contracts.py:115` posted `{}` and asserted `200`.
    `0026`'s freeze-surface table records the `Job` pin as "REAL but INDIRECT ... **no test
    posts `/ingest` or `/generate`**" and assigns the direct pin to `P1-F`, which did not
    deliver it. This block can discharge the `/generate` half. See exit criterion 7.

11. **The prompt seam is already specified and names this block.**
    `render_generate_st_prompt()` takes no arguments, and its own docstring reads: "This
    string is the whole stable prefix of every generation request: `P2-D` passes it as
    `instructions`, `sources.py:302-306` puts it in the `agent_instructions` section, and
    `budget.py:93` makes that section the entire prefix." It carries no volatile content by
    design — **no timestamp, no run id, no counts** — or prefix caching breaks for the whole
    product. Do not append anything per-request to it.

12. **`generate_structured` is the driver and its contract is explicit.**
    `generate_structured(provider, prompt, *, system, max_attempts=STRUCTURED_MAX_ATTEMPTS)
    -> GeneratedCode`. It raises `StructuredOutputError` when every attempt fails validation,
    and it **deliberately does not catch `ProviderError`** — its docstring says "an endpoint
    that is down is a different failure from a model that answers badly, and `P2-D` maps them
    separately." That mapping is this block's job.

13. **`ContextBundle` carries IDs, not text.** `ContextSection.included` and `.excluded` are
    `list[str]` of chunk ids. `Chunk.text` exists but never leaves `sources.py`.
    `build_preview` returns the bundle alone. **There is therefore no existing function that
    returns the prompt string**, and the bundle cannot be turned into one from outside the
    module. This is Q3.

14. **`build_preview`'s signature**, for the caller this block becomes:
    `build_preview(store, *, project=None, node_ids=(), strategy=DEFAULT_STRATEGY,
    budget=None, instructions="", prompt="", count_tokens=None) -> ContextBundle`. It is
    **blocking** — `routes/context.py:94` runs it through `run_in_threadpool` and says why:
    the store's reads are blocking SQLite and the preview opens source files. A task handler
    runs on the event loop and must do the same.

15. **Nothing constructs a provider.** `backend/app/llm/__init__.py` states it outright:
    "Nothing here is imported by a route. `/generate` wiring is `P2-D`." There is no factory,
    no runtime accessor, no dependency.

16. **No LLM configuration surface exists.** The only `AUTOMATIONAI_*` variables in
    `backend/app` are `CONTEXT_BUDGET`, `DATA_DIR`, `DEV_NO_AUTH`, `IPC_TOKEN` and
    `PROJECTS_DIR` — none of them LLM-related. `routes/settings.py` is a two-endpoint stub
    taking `settings: dict` and persisting nothing. **No default `ModelProfile` ships**,
    which `0031`'s "Not decided here" names and leaves open. This is Q2.

17. **`0029` decision 4 is binding on how that configuration behaves.** The backend starts
    normally with nothing configured; the error appears only when generation is requested, as
    a typed error naming exactly what is missing; configuration resolves **lazily on first
    use, never at import** (follow `graph/runtime.py:21-51`, and note why: `conftest.py:14`
    sets `AUTOMATIONAI_DATA_DIR` at import time); and there is **no silent fall-through to
    `MockLLM` or any canned response** — the one option that could let a user believe they
    received generated code when they did not.

18. **`0029` decision 3 shapes the two provider choices.** The Anthropic provider is the
    locally installed Claude CLI invoked as a child process — ships no SDK, holds no
    credential, needs internet and a signed-in account, **cannot work air-gapped**.
    `OpenAICompatibleProvider` covers the local and air-gapped case (Ollama, vLLM, LM Studio
    at `BLUEPRINT_V2_4.md:58`) and a hosted endpoint, and only the hosted case needs the DPAPI
    key path.

19. **A bare exception from the handler loses the distinction Q-nothing can recover.**
    `executor.py:664-671` catches any non-`ExecutorError` and writes
    `{"code": "ERR_JOB_FAILED", "message": str(exc)}` to the row. `JOB_ERROR_CODES` is a
    closed frozenset of six executor-owned codes. To give `ProviderError` and
    `StructuredOutputError` distinguishable codes on the job row, the handler must catch them
    and choose the code itself. `ErrorEnvelope.code` is an unconstrained string with no enum
    (`0030` decision 6), so new values break no frozen contract.

20. **A fourth retry mechanism exists that `0031` decision 7 did not enumerate.** That record
    named three — the provider's transport retry (3), this block's structured-output retry
    (3), and the unbuilt context-length shrink-and-retry. But `executor.py` also carries
    `MAX_ATTEMPTS = 3` and re-runs a handler after a **crash-recovery lease reclaim**
    (`LEASE_DURATION_SECONDS = 300`; `ingest_task`'s own docstring warns "a job may be re-run
    after a crash-recovery reclaim"). A handler exception is terminal and is *not* retried —
    verified at `executor.py:656-671` — so the mechanisms do not multiply on the normal
    failure path. They do on a **crash**: a backend killed mid-generation can re-issue the
    model call when the lease expires. On a metered endpoint that is real money, and on any
    endpoint it is a duplicate request. Name it in `0032` and say which way this block goes.

21. **Job class.** `MAX_CONCURRENT_WRITE_JOBS = 1`; `DEFAULT_MAX_CONCURRENT_READ_JOBS = 2`.
    Ingest is registered `WRITE` because that is what stops two ingests holding the store's
    single writer connection. A generate job **reads** the graph store and writes nothing to
    it.

22. **Repo state.** `HEAD` `c05160f`, tree clean, `ahead 97`, `origin/main` `6481bf6`.
    `board.ps1 -Check` PASS at 45 rows. `pytest --collect-only -q` = **604**. Evidence
    directory 52 tracked files. Decisions `0001`–`0031`. Known-partial allowlist empty.
    `### OPEN — W5-D2 push 1` is the only OPEN ledger entry and names a different block, so
    the block-scoped rule legitimately passes.

---

# The three questions

Three, not five. The questions `P2-A`, `P2-B` and `P2-C` each carried five because five
things genuinely forked; here the ownership question (fact 8), the request-typing pattern
(fact 9) and the error-code freedom (fact 19) were **settled by reading the records** rather
than put to the operator, which is the outcome the halt rule is supposed to produce. What
remains are three real forks.

Each question below carries a technical statement and a **ready-to-ask** plain-language
form. Put the plain-language form to the operator: no file paths, no symbol names, no record
clauses, pros and cons in real-world terms, and a named recommendation. That shape has been
accepted first time for six consecutive sessions.

## Q1 — how does generated code reach the caller? (frozen envelope; the block's core)

**Technical.** `POST /generate` returns a `Job` and the caller polls `/jobs/{job_id}`. The
handler's return value lands in `result_ref`, a `["string","null"]` field the frozen schema
*describes* as "Reference or URI to the result artifact", on an object with
`additionalProperties: false`. A `GeneratedCode` is a summary plus one or more edits, each
carrying a whole replacement block of Structured Text — kilobytes, not a reference. **Nothing
in the repository reads a `result_ref`.** So there is no path today by which the generated
code reaches the user, and every option changes a public surface.

- **(a) A new read endpoint.** `GET /generate/{job_id}/result` returns the validated
  `GeneratedCode`; `result_ref` holds the ref that names it. Adds a path to
  `contracts/openapi.json` and a new response schema. `Job` is untouched, and `result_ref`
  keeps meaning what its description says.
- **(b) A file under the data directory, `result_ref` holds the path.** No new endpoint. But
  `P3-C` is a browser page that cannot read the filesystem, so it would need (a) anyway —
  this defers the endpoint rather than avoiding it, and ships a v1.0 in which the result is
  unreachable by the only client that exists.
- **(c) The whole JSON object inside `result_ref` as a string.** No new endpoint and no
  schema change; the type permits it. But it contradicts the field's own frozen description,
  puts kilobytes into every poll response, and `P2-E`/`P2-F` inherit a string they must
  re-parse.
- **(d) Add a field to `Job`.** Breaks `additionalProperties: false` and requires amending
  `0026`. `/ingest` shares the envelope byte for byte and would carry a field meaningless to
  it.

**Recommendation: (a).** It is the only option that both serves the client that actually
exists and leaves the frozen envelope alone. Its cost is one endpoint and one schema, which
is exactly what `0031`'s "Not decided here" already assigned to this block: "**Any route,
request or response type for `/generate`. `P2-D`.**"

> **Ready to ask.** When the assistant finishes writing code, that code has to get back to
> you somehow. Right now there is a slot for the answer, but nothing in the program ever
> looks in it — so the code would be generated and then be unreachable. Three ways to fix
> that: **(a)** add a small new "fetch my finished code" request the screen can make once the
> job says it is done — clean, and it is what the eventual user interface will need anyway;
> **(b)** save the code to a file on your disk and put the filename in the slot — no new
> request needed, but the screen cannot open files on your disk, so we would end up building
> (a) later regardless; **(c)** cram the whole thing into the existing slot — quickest today,
> but it makes every routine "is it done yet?" check drag the full code along with it, and
> the next two pieces of work inherit the mess. I recommend **(a)**.

## Q2 — which assistant does `/generate` actually call, and how is that configured? (real-world consequences)

**Technical.** Nothing constructs a provider and no configuration surface exists (facts 15,
16). Two transports are built and closed: `AnthropicCliProvider` (child process, the
installed CLI's own sign-in, no credential stored here, needs internet) and
`OpenAICompatibleProvider` (HTTP; a local endpoint works offline, a hosted one needs the
DPAPI key path from `0029` decision 1). **No default `ModelProfile` ships**, so a model
identifier must be named. `0029` decision 4 already fixes the *behaviour* — lazy resolution,
no startup failure, a typed error naming what is missing, never a silent fake — but not the
*surface*: environment variables, the settings endpoint, or a config file.

This is operator territory on three counts independent of the records: it decides whether
source code leaves the machine, whether a paid credential is involved, and what `P4-A`'s
clean-clone rehearsal depends on. A CLI-backed default makes the Phase 4 demo require
internet and a signed-in tool on the demo machine.

**Two sub-questions, and both need answering:**

- **Which transport is the default**, and is the other reachable in v1.0 at all?
- **What names the configuration** — environment variables in the existing
  `AUTOMATIONAI_*` family, or fields on the settings endpoint (a stub today that persists
  nothing, so using it means building persistence this block did not budget for)?

**Recommendation:** environment variables in the existing family, both transports reachable,
**the installed CLI as the default when it resolves**, and a typed "nothing is configured"
error otherwise. It stores no credential, adds no ongoing cost, and matches the design the
operator themselves gave at `0029`'s gate. **Do not name a model identifier from memory** —
the `claude-api` skill's tables are the only trustworthy source in this repository, and this
brief deliberately does not name one.

**Whichever way this lands, credentials are on the safety-critical list** (`0029` decision 2,
`run-block` §5). It takes a decision record however small the change looks.

> **Ready to ask.** This is the piece that finally makes the program talk to an AI, so we
> have to say which AI and how you set that up. Two ways are already built. **(a) Use the
> Claude tool already installed on this machine** — it is signed in under your own account,
> so the program never stores a password or key of yours, and there is nothing extra to buy
> or set up. It does need an internet connection, and it means the demo later on needs one
> too. **(b) Point it at an AI service by address** — this can be a model running entirely on
> your own machine with no internet at all, which matters for locked-down factory networks;
> or a paid online service, which would mean storing a key and paying per request. I
> recommend we make **(a)** the default and leave **(b)** fully available for the offline
> case, because it costs nothing, stores no secret of yours, and is the design you chose
> before. Either way, if nothing is set up the program will say plainly what is missing — it
> will never quietly make up an answer and present it as real code.

## Q3 — does `/generate` send exactly what the preview promised? (read boundary; SAFETY-CRITICAL)

**Technical.** `/context/preview` exists to answer "what this tool would send an LLM, and
what it would leave out". But its bundle reports **chunk ids**, not text (fact 13), so this
block cannot obtain the prompt string from it. Two ways forward:

- **(a) Extend `context/sources.py` additively** with a function that returns the assembled
  text alongside the bundle, and have `build_preview` remain a caller of it. Preview and
  reality are then the same code path **by construction**, and the guarded read
  (`resolve_readable_source`, `build_code_chunks`) is reused rather than reimplemented.
- **(b) Reassemble the text in this block** from the ids the bundle reports as `included`.
  Two code paths then decide what gets sent, and they can drift silently — the preview would
  keep claiming a bundle the generator no longer sends. Worse, obtaining the text means
  reaching source files, and re-implementing that reach means re-implementing the containment
  guard `0030` decision 1 put there.

**Recommendation: (a),** decisively. (b) re-implements a path guard, which `run-block` §5
puts squarely on the safety-critical list.

**This takes a decision record either way.** The block reads project source files off disk to
build a prompt and then sends their contents to a model — the `0030` decision 1 read boundary
and `0031` decision 5's untrusted-content declaration both bind here, and this is the **first
block where either is live in a request that leaves the machine**. `0031` decision 5 added
prompt-injection hardening to the safety-critical list; `run-block` §5's own list in the skill
file still enumerates six items and has not been updated (a named candidate). Treat it as on
the list.

> **Ready to ask.** The program already has a "preview" screen whose whole promise is to show
> you exactly what will be sent to the AI before anything is sent. It turns out the preview
> currently reports a *list of what it picked*, not the actual text — so if I am not careful,
> the part that really sends the request could end up assembling something slightly different
> from what you were shown, and the preview would be quietly lying. I want to fix that by
> making both use one and the same routine, so what you see is what gets sent, guaranteed
> rather than merely intended. The alternative is to write a second, separate assembler for
> the sending side, which is a little quicker now and risks exactly the mismatch above — and
> it would mean rewriting the safety check that keeps the program from reading files outside
> your project folder. I recommend the first.

---

# Decidable in flight (§6.4), with the pin named

Each of these is reversible, adds no public HTTP contract, and is **not** on the
safety-critical list. Decide it, name the test, and record the choice in the evidence file.

1. **Task name `"generate"`.** It must equal the `job_type` the row should carry (fact 4), and
   `"generate"` is what the stub emits today. Pinned by asserting `job.type == "generate"` on
   the `202`.
2. **`JobClass.READ`.** A generate job reads the graph store and writes nothing to it (fact
   21), so the write-serialising class is not required. This does permit two concurrent
   generations. Pinned by the registration assertion; state the concurrency consequence in
   evidence.
3. **The request model's field list and its optionality.** Follow `ContextPreviewRequest`
   (`extra="forbid"`, `frozen=True`) and reuse its vocabulary — `project`, `node_ids`,
   `strategy`, `budget`, `prompt` — so the preview a user ran and the generation they then
   request are expressed in the same terms. `prompt` is the one field that should be
   **required and non-empty**: unlike a preview, a generation with no question is meaningless.
   Pinned by a `422` test on the empty body and a `200`-path test on a minimal one.
4. **The two error codes.** `ErrorEnvelope.code` is an unconstrained string (`0030` decision
   6, fact 19), so the handler may catch `ProviderError` and `StructuredOutputError` and write
   distinct codes on the job row. Follow the existing `ERR_<AREA>_<CONDITION>` shape. Pinned
   by two tests driving a fake provider that raises each.
5. **Where the `instructions` string comes from.** `render_generate_st_prompt()`, called once
   per request and passed straight through (fact 11). Do not cache it in a module global on a
   first-use path — it is a file read, it is cheap, and a stale global is the kind of thing
   that survives a template edit and is found three blocks later.
6. **Running the blocking assembly off the event loop** with `run_in_threadpool`, as
   `routes/context.py:94` does and for the reason recorded there (fact 14). Pinned by the
   existing suite staying green under the async test client.

**Not decidable in flight, for the avoidance of doubt:** anything in Q1, Q2 or Q3; any change
to `Job.schema.json`; any new public method on `backend/app/graph/store.py`; any change to
`LLMProvider.complete` or `generate_structured`'s signatures.

---

# The method

1. **Confirm the preconditions first-hand** (`run-block` §1.4). Facts 6, 13, 15 and 16 are the
   ones the decisions turn on — re-derive those four before writing `0032`. Reality moves
   between sessions and this brief is only as good as the commit it was written at.
2. **Put the three questions to the operator** in their ready-to-ask form, batched into one
   interruption. Record every answer **verbatim** in the evidence file before acting on it,
   including any answer that asks for something no option offered — `0030` set that precedent
   and `0031` followed it.
3. **Write `docs/decisions/0032-*.md` and commit it before any code it governs.** That is the
   `b2746e2` precedent and it is what makes the record a decision rather than a description.
4. **Then build, narrowest first:** the request model and the `422`, then the task registration
   and the `202`, then the handler against a fake provider, then the two error paths, then the
   retrieval path Q1 chose.
5. **A fake provider, not a mock LLM.** `LLMProvider` is an ABC with one abstract method;
   a test double implementing `complete` is three lines and needs nothing from
   `backend/app/mock_llm.py`, which `0029` decision 4 forbids reaching for anyway.
   `test_llm_provider.py` and `test_structured_output.py` already establish the pattern.

# Execution steps

1. Open the session on `run-block`; restate the goal; take the operator's yes.
2. Re-derive facts 6, 13, 15, 16 and the repo state in fact 22.
3. Ask the three questions. Record answers verbatim.
4. Author and commit `0032`.
5. Implement, narrowest first, per The method.
6. Scoped test run to a file, tail into context. Never let a 604-test run's stdout into the
   transcript.
7. `powershell.exe -ExecutionPolicy Bypass -File .\scripts\preflight.ps1` — nine gates, exit
   0. `ruff` and `mypy` cover `backend/` **including tests**: run `mypy backend/`, never
   `mypy backend/app`. Two targeted fix attempts maximum, then halt. Never weaken a gate.
8. Assemble the evidence file in Python; parts read as `utf-8-sig`, output UTF-8 LF no BOM,
   assert 0 non-ASCII and 0 CR, read back and compare. **Never author a `## CLOSE STANZA`
   header** — `close-block.ps1` writes its own (`DEF-25`).
9. Commit the evidence file **before** `close-block.ps1`, which halts on a dirty tree. Take
   the extra commit; never amend.
10. `close-block.ps1 -BlockId P2-D -WhatIf` first, read the mode line, then run it detached
    with output redirected to a file. Watch `git rev-parse HEAD` to detect completion — its
    stdout replays the whole `git log`, so grepping it for HALT/FAIL hits old commit subjects.
    If the background task hangs after it finishes, `dotnet build-server shutdown` from a
    separate foreground call releases it.
11. Closure report per `run-block` §3: working tree, unpushed commits, what did not close,
    deviations.

# Failure protocol

- **Two targeted fix attempts** on a preflight gate, then halt and record the conflict.
- **Halt, do not improvise**, if any of these appears: a Q1 answer that requires a `Job`
  schema change; a Q2 answer that requires storing a credential in a way `0029` decision 1
  does not describe; a need to add a public method to `backend/app/graph/store.py`; a need to
  change `LLMProvider.complete` or `generate_structured`; or any discovery that contradicts
  facts 4, 6 or 8, since Q1 rests on them.
- **`P2-E`'s work is not this block's.** If the temptation arises to turn a `CodeEdit` into an
  `EditKey` "while everything is loaded", that is the scope rule firing. Name it and leave it.
- A captured failure is acceptable evidence; a fabricated pass is not. If something cannot
  run, write `BLOCKED: <reason>`.

# Repo state at authoring time (2026-08-14, `c05160f`)

Tree clean, `ahead 97`, `origin/main` `6481bf6`. `board.ps1 -Check` PASS at 45 rows.
`pytest --collect-only -q` = 604. Evidence directory 52 tracked files. Decisions `0001`–`0031`;
next free `0032`. Known-partial allowlist empty. Re-derive all of it; these are stale the
moment the next commit lands.

**Brief authored without `/make-plan`.** That skill is `run-block` §4's sanctioned route for a
`spec:-` row, but it fans out subagents and the operator declined helper agents at this
session's gate — the fifth consecutive refusal. Its Phase 0 documentation discovery was
performed by hand instead, as it was for `P2-A`, `P2-B` and `P2-C`. The binding constraint —
that the output is a **file** here plus the `PROGRESS.md` row — is satisfied.

# Exit criteria

1. `POST /generate` with a typed body returns `202` and a `Job` that validates against
   `Job.schema.json` unchanged.
2. The job **runs**: the task is on `job_executor.registry`, the executor leases it, and the
   row reaches a terminal state without the caller doing anything but poll.
3. **The plan's own exit proof** (`V1_SLICE_MASTER_PLAN.md:1047`): a test drives
   graph-selected context → rendered template → provider → validated `GeneratedCode`, and
   asserts the answer is schema-valid Structured Text arriving from a graph-selected context.
4. The generated answer is **retrievable by the caller** by whatever path Q1 chose, pinned by
   a test that fetches it.
5. `ProviderError` and `StructuredOutputError` produce **distinguishable** failures on the job
   row, each pinned by its own test.
6. The prompt actually sent contains the rendered system prompt as its stable prefix and the
   graph-selected code, asserted rather than assumed — a fake provider capturing its argument
   is the cheapest pin.
7. `/generate` gains the **direct envelope pin** `0026`'s freeze-surface table records as owed
   and unbuilt (fact 10) — a test that really posts the route and validates the response
   against the schema. If Q1's answer makes this impossible, say so explicitly and leave the
   obligation named rather than silently unmet.
8. `test_envelope_freeze.py` and `test_contracts.py` **pass unchanged** — no test edited to
   accommodate new code.
9. `docs/decisions/0032-*.md` committed **ahead of** the code it governs, and it answers Q1,
   Q2 and Q3, names the fourth retry mechanism (fact 20), and states the read-boundary and
   untrusted-content position (Q3).
10. Nine preflight gates exit 0. No `pytest.mark.skip`, `xfail`, `# noqa`, `# type: ignore`
    or deleted assertion anywhere in the diff.
11. The collected test count moves from **604** by exactly the number of tests this block
    adds, and the evidence file states that number.
