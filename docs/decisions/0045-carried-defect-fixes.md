# 0045 — The carried-defect bundle: P4R-A fixes what P4-A measured

- **Date:** 2026-08-17
- **Status:** accepted
- **Block:** `P4R-A` (row created by this record, the `P2R-A`/`P2R-B` precedent);
  also creates row `P4-D` and edits `P4-C`'s `dep:`.
- **Supersedes / amends:** nothing. Extends `0044` (which registered the defects)
  and follows `0036`/`0037` (the carried-item disposition pattern).

## Context

`P4-A`'s rehearsal was the first block to put a real model behind the product, and it
registered four measured defects (`MILESTONE_2_MASTER_OUTLINE.md` §1.3, `DEF-32`–`DEF-35`)
on top of `P3-C`'s still-open `DEF-31`. The post-`P4-A` handoff carried all five unowned:
none had a board row, and the four smallest together break the product's entire
out-of-the-box first-use path — the default configuration times out on its own first
request, reports the failure under the wrong code, offers advice naming settings the
default transport does not have, and the page abandons the paid-for answer and then
advises the one action that makes it permanently unreachable.

The operator asked this session to fix what has persisted across handoffs. The gate was
put as four plain-language questions; all four answers are recorded here verbatim
because the row is `spec:-` and this record carries the scope a brief would.

## The gate — questions and answers, 2026-08-17

1. **Which defects does this session fix in code?** — *"All four small ones"*:
   `DEF-31`, `DEF-32`, `DEF-34`, `DEF-35`, as one operator-directed bundle with this
   record, closed by the scripted close. (Alternatives offered: only the two cheapest;
   bookkeeping only.)
2. **What happens to `DEF-33`?** — *"Own block, before the tag"*: a `todo` row `P4-D`
   (lane `L1`, own brief, fresh session) and `P4-C`'s `dep:` gains `P4-D`, so the
   v1.0-slice tag cannot land while the slice's most serious defect is open.
   This supersedes the register-only disposition chosen at `P4-A`'s mid-block gate,
   which was a decision about *that rehearsal*, not about the defect's lifetime.
3. **Helper agents?** — *"Fully solo"* — twenty-fifth consecutive session.
4. **Author `P4-B`'s brief afterwards?** — *"No — next session"*; one block, one session.

## Decisions

### 1. The bundle is one operator-directed row, `P4R-A`, lane L3

Four fixes, four product files, plus tests: `backend/app/routes/generate.py`,
`backend/app/llm/provider.py`, `backend/app/routes/context.py`,
`backend/app/ui/app.js`. **No lane-L1 path** under `CLAUDE.md`'s definition
(`backend/app/graph/**`, `routes/ingest.py`), no schema change, no new or changed HTTP
path, no frozen-envelope edit. The session is solo, so the single-writer discipline is
satisfied by construction. `spec:-` deliberate, on the `P2R-A`/`P2R-B`/`P0-P` precedent.

### 2. DEF-31 — `resolve_provider()` moves inside a `try` that maps it

`generate_task` called `resolve_provider()` at `generate.py:326`, outside the `try` at
`:354-363`; `ProviderNotConfiguredError` is not an `ExecutorError`, so the executor's
bare `except Exception` wrote the blanket `ERR_JOB_FAILED` — masking exactly the
sentence SWEEP-A rates most load-bearing. The fix wraps the resolve call in its own
`try`/`except` **at the 5% "Resolving the configured model" phase**, mapping to
`GenerateFailure(ERR_GENERATE_NOT_CONFIGURED, ...)` there rather than moving the call
down into the existing `try`: the failure then still occurs at the phase whose name
says what it was doing, which is what made `DEF-31`'s own diagnosis quick. The
duplicated two-line mapping is the price of that honesty and is deliberate.

**The test is the reason the defect existed.** The existing
`test_provider_failures_are_distinguishable` raises the exception from *inside* the
provider's generate call — the lazy-credential path, where the mapping already applied.
The new test drives the *resolve* path the way reality does: an unknown
`AUTOMATIONAI_LLM_PROVIDER` value via the environment, no mocking of the seam under
test, asserting the raised error **is** an `ExecutorError` carrying
`ERR_GENERATE_NOT_CONFIGURED`. It fails red on the pre-fix code.

### 3. DEF-32a — `DEFAULT_TIMEOUT_SECONDS` becomes 300.0, both transports

Measured basis (`0044` decision 3, evidence `m2-p4a-rehearsal.txt` §D): the bare CLI
answered the byte-identical minimal request in **57.4 s** against a 60 s deadline —
success at the shipped default is close to a coin flip — and with a 300 s per-attempt
deadline two independent real generations completed (617 s and 618 s total across
attempts, each attempt under 300 s). The constant moves 60.0 → **300.0**.

The constant is shared by `OpenAICompatibleProvider`, so the HTTP transport's deadline
rises too. Accepted deliberately: a local model behind an OpenAI-compatible address is
the transport's stated first-class case and is not fast either, and one constant with
one recorded value beats two numbers to maintain. Blast radius: a genuinely hung
endpoint now takes up to 300 s to report `ERR_GENERATE_PROVIDER_UNAVAILABLE` per
attempt. The value pin at `test_llm_provider.py:232` is updated in the same commit —
that pin exists so the number is a recorded choice, and this record is the recording.

**Not decided here:** an environment override for the deadline. That is a configuration
surface (`0029` decision 4 / `0044` decision 6 territory) and takes its own record if
anyone needs it.

### 4. DEF-32b — the `ERR_GENERATE_PROVIDER_UNAVAILABLE` sentence stops lying about the default transport

The sweep sentence sent every reader to `AUTOMATIONAI_LLM_ENDPOINT` and
`AUTOMATIONAI_LLM_CREDENTIAL` — variables that do not exist on `anthropic_cli`, the
default. Rewritten transport-honest: the default CLI transport first (installed,
signed in, model name, and that a long request can exceed the tool's deadline), then
the `openai_compatible` half naming endpoint and credential. SWEEP-A's two-direction
census is unaffected — same code, new sentence.

### 5. DEF-34 — the preview counts the instructions the generator actually sends

`routes/context.py:101` passed `request.instructions` (default `""`) where
`routes/generate.py:347` passes `render_generate_st_prompt()` — so the product's only
"what leaves my machine" surface understated every send by the whole agent-instructions
section, and computed different per-section budgets from the same request. `0032`
decision 3 shared the code path; the *arguments* had drifted, exactly as
`sources.py:288-289` warned.

Fix: the route defaults empty instructions to `render_generate_st_prompt()` —
`request.instructions or render_generate_st_prompt()`. A caller-supplied non-empty
value is still honored (the field stays useful for a client that intends different
instructions); an empty one now means "what the server will actually send", which is
the only honest reading of a preview. **No schema change**: field, type and default are
untouched; only the server's interpretation of the schema default moves. The old
expressible intent "count zero instructions" is retired knowingly — it was the lie
`DEF-34` describes. Pinned by a parity test: the route's `agent_instructions` count
equals `build_prompt_payload`'s for the same request.

### 6. DEF-35 — the page waits out the server's own worst case, and stops advising the impossible

`POLL_MAX_ATTEMPTS` 600 → **1800** (thirty minutes at the unchanged one-second
interval). Sizing is derived, not guessed: the server's worst case is
`STRUCTURED_MAX_ATTEMPTS` (3) × the provider deadline (300 s) = 900 s, and the page
ceiling now clears it with 2× headroom. Because `DEF-32` and `DEF-35` compose — that
composition is what made a paid-for answer unreachable — the relationship itself is
pinned: a new test asserts the page's ceiling exceeds the server's computed worst case,
importing both constants, so neither can be moved past the other silently again.

The give-up message loses *"reload to check on it"* — a reload discards the only copy
of the job id (`0043` holds it in memory deliberately), so the advice could not be
followed. The message now says the job may still be running on the server and that this
page can no longer follow it. The considered `0043` decision (no hand-typed job ids) is
not reopened here.

### 7. DEF-33 becomes row `P4-D`, and the tag waits for it

`- [ ] P4-D | todo | L1 | dep:P4-A | spec:-` — the span/store/context seam is lane L1,
strictly single-writer, and the fix must not ride in a bundle. `run-block` §1.3 fires
when it is taken: the brief does not exist and is authored in its own session.
`P4-C`'s `dep:` gains `P4-D`, encoding the operator's "before the tag" structurally
rather than as a sentence someone must remember.

### 8. The six-handoff CLAUDE.md debt is discharged

Two facts promoted into `CLAUDE.md` §"Platform facts that have already cost time",
under the operator's direction that this session fixes what persists across handoffs:
the `curl`-is-`Invoke-WebRequest` alias (carried as a memory-only fact through six
handoffs), and the `AUTOMATIONAI_PROJECTS_DIR`-must-resolve-inside-the-backend's-cwd
constraint (`project_walk.py` enforces it; it cost the `P4-A` session a backend
restart to discover).

## In-flight values, named for the test that pins each

| Choice | Value | Pin |
|---|---|---|
| Provider deadline | 300.0 s | `test_llm_provider.py` resilience-defaults pin |
| Page poll ceiling | 1800 attempts × 1000 ms | `test_ui_workspace.py` give-up pin |
| Ceiling ≥ server worst case | 1800 s ≥ 3 × 300 s | new compositional pin, `test_ui_workspace.py` |
| Preview instructions default | `render_generate_st_prompt()` when caller sends none | new parity test, `test_context_preview_route.py` |
| Resolve-failure mapping | `ERR_GENERATE_NOT_CONFIGURED` at the 5% phase | new resolve-path test, `test_generate_route.py` |

## Not decided here

- An environment override for the provider deadline (decision 3).
- Wiring `/context/preview` into the page — the candidate stands; this record only
  makes the endpoint's answer honest when a caller arrives.
- `P4-D`'s design. The brief owns it; nothing here constrains the span/store/context
  choice beyond the register's measurements.
- The interlock-paragraph test (`P4-A` in-flight item 3, dropped) — named as a
  candidate in `PROGRESS.md`, needs a session authorised to spend real model calls.
