# 0125 — P15R-D's delivery guarantee: the declaration is delivered or nothing is sent

- **Date:** 2026-08-29
- **Status:** accepted
- **Block:** `P15R-D`, discharging `P15D-01/02/03/04/05/11` per `0122` decision 1's
  disposition table. Written **after** the transport half (X1/X2, `provider.py`
  only — not safety-critical) and **before** the X3 implementation, as the
  brief's method orders: the X3 surface is the untrusted-content declaration's
  delivery (`0031` decision 5), so `0020` decision 6 requires this record
  however small the diff looks — in-flight latitude does not apply.
- **Model:** Fable 5, above the frontier floor `0080` decision 5 sets for
  safety-critical surfaces; the brief routes to Opus 5 and the operator launched
  the session on Fable 5, so no routing rule is weakened.
- **Base commit at authoring:** `1a7822c` (HEAD; F1–F4 rederived clean this
  session, exit 0 each, before any edit).
- **Amends / corrects:** nothing frozen. Decision 4 extends the `P15R-D` brief's
  `write_set` on `0124` decision 4's precedent. Decision 3 makes
  `budget.py:189-192`'s docstring sentence true rather than deleting it.
- **Related:** `0122` D1, `0121` D6, `0119` D3, `0031` D5, `0030` D4/D5/D6,
  `0032` D3, `0020` D6, `0042` D2/D3 (ERROR_HELP), `0113` D7 (last census
  amendment); findings `P15D-01`..`P15D-05`, `P15D-11`.

## The defect being closed (P15D-04, S1, safety-critical)

`GenerateRequest.budget` admits any value >= 1 and `AUTOMATIONAI_CONTEXT_BUDGET`
reaches the same resolver. `assemble` funds the FIXED sections first but may
exclude them — its own pass-1 comment states the intended contract: *"the tool
may report that they do not fit, but it may not quietly drop them to make room
for code"* (`budget.py:321-324`). Nothing read the report. `PromptPayload.system`
is `""` by documented design when `agent_instructions` is excluded
(`sources.py:321-324`), `generate_task` sent `system=payload_text.system`
unchecked, and both transports degrade an empty system to a prompt-only call
(`provider.py`). The rendered `generate_st.md` is ~1,847 estimated tokens, so any
budget under ~2,053 stripped the untrusted-content declaration — `run-block` §5's
safety-critical surface (`0031` decision 5) — while the untrusted project content
still went out. A budget that fit the instructions but not the question sent a
generation carrying no `user_prompt` the same way.

## Decision 1 — the rule: delivered or nothing is sent

At `generate_task`, after `build_prompt_payload` returns and **before any
provider call**, the accounting is read back: for each FIXED section
(`agent_instructions`, `user_prompt`), if the bundle's section carries a
non-empty `excluded` list, the job fails typed — no provider call is made,
nothing is sent. On the generate path both chunks are always offered
(`GenerateRequest.prompt` is `min_length=1`; `instructions` is always
`render_generate_st_prompt()`), so a non-empty `excluded` on a FIXED section
means exactly one thing: the budget could not fit it.

Alternatives weighed and declined:

- **Floor the budget** (silently raise it until the FIXED sections fit):
  declined. It spends more than the engineer configured without saying so —
  the same silence this block exists to remove — and it re-flows the budget
  arithmetic, which the brief names as a halt condition rather than a design
  option.
- **Refuse at the route (`422`)**: declined. Budget resolution happens inside
  the task (`resolve_total_budget` reads the env var at execution time), so a
  route-level pre-check would duplicate the arithmetic and could drift from
  the one place that decides what a model is shown (`0032` decision 3). A
  job-level refusal also moves no HTTP envelope: the frozen status sets are
  untouched, and `ErrorEnvelope.code` is an unconstrained string by `0030`
  decision 6, so a new code breaks no frozen contract.
- **Check `payload_text.system == ""` instead of the bundle**: declined. The
  bundle is the honest accounting and distinguishes "the caller passed no
  instructions" (`excluded == []`) from "the budget dropped them"
  (`excluded == ["agent_instructions"]`); the empty-string test cannot.

The check sits before the `0.35` "Asking the model" progress report, so the
failure reports at the phase whose name says what it was doing — selecting
context — per `0045` decision 2's convention.

## Decision 2 — the code, the census, and the seam's extent

The failure is `GenerateFailure(ERR_GENERATE_BUDGET_TOO_SMALL, ...)`. No
existing code fits: `ERR_GENERATE_INVALID_ANSWER` describes the model's reply,
`ERR_GENERATE_NOT_CONFIGURED` describes provider configuration, and
`ERR_GENERATE_UNKNOWN_PROJECT` is a route-level `422` fixed to a different
meaning. The message names the resolved budget, the section that did not fit,
and the request's `budget` field — and deliberately **not**
`AUTOMATIONAI_CONTEXT_BUDGET`: `0069` decision 6 pins that the packaged
product cannot receive that variable (the frozen launcher forwards four
`AUTOMATIONAI_*` names and this is not one), so naming it converts a visible
limit into a fix that appears to have failed. The census pin caught exactly
this in-session — the first sentence draft named the variable and
`test_the_page_never_names_the_context_budget_variable` fired — and the
request-field advice is universally true because the request outranks the
environment in `resolve_total_budget`'s precedence.

Coining a code carries the standing cost `0042` decision 3 designed in: the
sentence goes into `ERROR_HELP` (`backend/app/ui/app.js`) **in the same
commit**, and `test_ui_generate.py`'s two-way census moves 59 → 60 in the
documented order — sentence first, both directions green, the count moved last.

**The repair loop does not share the seam.** Verified this session, not
assumed: `run_repair_loop` receives `request=payload.prompt` (the raw request
string) and no payload; the repair and verification agents build their own
system prompts (`render_repair_st_prompt()`, `repair.py:249-254`) with their
own untrusted-content framing (`build_repair_prompt`, `repair.py:192-195`), and
a repo grep for `PromptPayload`/`build_prompt_payload` under `backend/app/repair/`
hits only prose. The single pre-call check in `generate_task` therefore covers
every path that sends the generation agent's payload. The other
`build_prompt_payload` callers — `/context/preview` and `/context/text`
(previews: nothing is sent), `routes/requirements.py` and the eval harness
(their own briefs' surfaces) — are out of this block's scope and unchanged.

## Decision 3 — the context pool admits its cap (P15D-05, not safety-critical)

Recorded here because it makes a documented sentence true rather than deleting
it: `ContextBundle`'s docstring claims a store-capped read is reported in
`excluded`, and no mechanism existed.

- `select_pool` reads the no-selection pool at the store's real bound —
  `GraphQuery(limit=MAX_QUERY_LIMIT)` (5000) instead of the implicit
  `DEFAULT_QUERY_LIMIT` (200) — and now returns `(pool, store_capped)`, where
  `store_capped` ORs the `truncated` flag of **every** read that fed the pool:
  the project query, the seeded-selection subgraph (membership), and the
  edge-fetch subgraph (whose truncation degrades CONNECTED ordering, which
  decides what the budget includes — a capped ordering signal is reported the
  same way rather than silently).
- `build_prompt_payload` appends `STORE_CAPPED_MARKER` to the
  `graph_selected_code` section's `excluded` when the flag is up — the same
  fold-in the unreadable-path entries already use, and the only channel the
  frozen envelope has. The ids beyond a cap are unknowable by construction
  (the store returns `truncated: bool`, not the dropped rows), so the **fact**
  of the cap is the reportable thing. The marker is parenthesized prose, which
  cannot collide with a real node id (`plc:<kind>:<hash>`).
- `ContextBundle`'s docstring is reworded to state that mechanism precisely.
  The envelope does not move: `excluded` is `array of string` in the frozen
  schema at both levels, and no field is added.

A >5000-node project still previews incompletely — that is the store's
documented read bound, not this block's to move — but it now says so on the
face of the bundle instead of previewing as complete.

## Decision 4 — write_set extension, on `0124` decision 4's precedent

The brief's `write_set` omits four files this record's decisions force, all
pins or mechanical carriers of the chartered change, none external
dependencies — the exact shape `P15R-C` hit, resolved by in-session extension
recorded in the block's own record, and documented to organizational memory as
the disposition for this pattern:

1. `backend/tests/test_generate_route.py` — the X3 pin's only correct home:
   the test drives `generate_task` with a tiny budget and counts zero provider
   calls, and this is the file that owns `generate_task`'s job-path tests.
2. `backend/app/ui/app.js` — the `ERROR_HELP` sentence for the new code;
   forced same-commit by the census pin ("that standing cost is the point").
3. `backend/tests/test_ui_generate.py` — the census count 59 → 60, amended in
   the documented order, never weakened.
4. `backend/tools/measure_project.py` — caller of `select_pool`, whose return
   shape Decision 3 changes; preflight's mypy gate covers it, so it moves in
   the same commit. The measuring tool also gains the capped flag in its
   report, since silently dropping it there would recreate the defect shape
   inside the instrument that measures it.

`scripts/tools/brief_check.py staged-check`'s refusal of these paths is quoted
verbatim in the evidence rather than resolved by editing the brief's
`write_set` after the fact: a block may not silently re-authorise itself
(`0119` decision 5's discipline).

## The pins

- X1: `test_exit_with_empty_stderr_carries_the_stdout_head` (P15D-11's exact
  shape), plus the authoritative-stderr, truncation-bound and both-streams-empty
  pins beside it (`test_llm_provider.py`).
- X2: `test_a_2xx_non_json_body_is_a_typed_refusal_not_a_decode_crash`,
  `test_a_4xx_refusal_carries_the_body_head`,
  `test_a_5xx_failure_carries_the_body_head`,
  `test_an_empty_error_body_leaves_the_message_bare` (`test_llm_provider.py`).
- X3: the tiny-budget job test in `test_generate_route.py` (typed failure,
  zero provider calls), and a budget-level exclusion pin in
  `test_context_budget.py` beside the existing fixed-section tests.
- X4: the >200-node pool test and the capped-read marker test in
  `test_context_preview_route.py`.

Each new pin is mutation-tested (break the fix, watch the pin fail, restore by
SHA-256) in the block's evidence.
