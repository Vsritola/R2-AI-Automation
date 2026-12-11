# Block

**`P3-C` — the prompt box: ask for a change, watch it run, read the answer. And every
refusal the backend can produce becomes a sentence a human can act on (SWEEP-A).**

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 3, line 110 |
| Lane | `L2` (UI) |
| Dep | `P3-B`, `P2-F`, `P2-G` — all `[x] done`, verified in the file at `73026fe` |
| Proof | `ev:m2-p3c-journey.txt` |
| Acceptance criterion | **none directly.** Criterion 3 is orphaned and explicitly not owed here (`PROGRESS.md` candidates, named while authoring `P3-B`) |
| Brief authored | 2026-08-15, against `73026fe`, row was `spec:-` |

**Execution is owed to a fresh session** per `run-block` §1.3. The operator was asked and
chose author-now/build-later — the **twentieth** consecutive time that fork has been put
and answered the same way.

## What this block is, and what `P3-C2` takes

The row as written bundled four things: prompt box, diff view, Apply, and SWEEP-A. Measured
against the last block that fit in one session — `P3-B2`, 349 lines of `app.js`, 43 of
`index.html`, 546 of tests — the four together are roughly three times that. **The operator
was asked at authoring and chose a two-way split.**

- **`P3-C` (this brief)** — the prompt box, `POST /generate`, job progress, the answer, and
  the SWEEP-A mapping over **all 32** error codes. **Nothing here writes to the engineer's
  project, and nothing here reads the diff.**
- **`P3-C2` (new row, `spec:-`)** — the diff view, the Apply button, the explicit
  confirmation, and the applied-result rendering. Safety-critical; owns its own record.

The seam is deliberate and it is not "put the dangerous half last for its own sake". The
server-side safety check on apply is the file-list echo (`0038` decision 1): the caller
sends back `GeneratedDiff.containers[].file` exactly as it was shown, and the server refuses
on any difference. **The display and the lock built from it are one mechanism**, so one
session owns both — which is why the diff went to `P3-C2` with Apply rather than staying
here with the rest of the read-only journey.

`P4-A`'s dependency moves from `P3-C` to `P3-C2` in the same commit as this brief: the
clean-clone rehearsal needs the whole journey, apply included.

**SWEEP-A lands here, whole.** All 32 codes get a sentence in this block even though five
of them (`ERR_APPLY_*`) cannot be provoked from the page until `P3-C2` wires the button.
`DEF-12` is one defect and closes in one place; splitting a lookup table across two blocks
would leave the register half-satisfied and the second half easy to forget.

## This block does not halt by construction — verified, not assumed

`P3-B` halted because it added an HTTP path. **This block adds none, and needs none.** Every
call it makes is already declared and already frozen:

- `POST /generate` — declared, `202` returning `Job`, body `GenerateRequest`.
- `GET /generate/{job_id}/result` — declared, `200` returning `GeneratedCode`.
- `GET /jobs/{job_id}` — declared, and already called by the page at `app.js:425`.

`contracts/openapi.json` declares **20 paths** at authoring and none of them changes here.
`contracts/openapi.json` and `contracts/schemas/**` are **not edited by this block.** If the
executing session finds itself opening either to write, **stop** — something has been
misunderstood and the halt rule applies.

Neither does it touch a safety-critical surface under `run-block` §5. It does not write to
the engineer's project, does not touch the apply/serialization gate, adds no path guard,
changes no auth, and does not touch the system prompt. `GenerateRequest` deliberately has
**no `instructions` field** (`generate.py:157-166`) precisely so a caller cannot replace the
untrusted-content declaration `0031` decision 5 requires — **do not add one, and do not send
one.** That is the one way this block could reach a safety-critical surface, and the
contract already forbids it (`additionalProperties: false`).

## It owes decision record `0042`

Not for a contract change — there is none — but for three things that outlive the block:

1. **The split itself.** A row created into this board is created by record: `0033`
   decision 3 minted `P2-G` that way and `0040` decision 6 ratified the `P3-B`/`P3-B2`
   split the same way. `0042` ratifies this one and records why the diff went with Apply
   rather than with the read-only journey.
2. **The four operator answers below, verbatim**, on the `P2-G`/`0038` and `P3-B2`/`0041`
   pattern — the executing session records them and **does not re-ask them**.
3. **SWEEP-A's dispatch rule and its completeness pin.** How this page turns a refusal into
   a sentence — by `code`, with an HTTP-status fallback — is the answer to a registered
   defect (`DEF-12`) and becomes the rule every later pane follows. The census test is the
   control that keeps it true; a control's existence is governance, and `0023` is the
   record of what it costs when a session believes in one that was never implemented.

**Next free number is `0042`** — verified at authoring, `docs/decisions/` ends at `0041`.

Unlike `0041`, this record does **not** have to land alone and ahead of the code: nothing
here is a third-party byte and nothing depends on the record existing first. Write it in the
same session, before the close.

# Local-only mode governs this block

`0019` is in force. `close-block.ps1` takes its `LOCAL-ONLY` path: preflight, evidence,
tick, one commit. **No push, no ledger entry, no CI watch.** RC-2/RC-3 are suspended;
RC-1 (cite a block id and SHA, never a document path) and RC-4 are not.

Run `close-block.ps1 -BlockId P3-C -WhatIf` first and read the mode line. **Halt if it
prints `PUSH` or `HALT`** when you expected `LOCAL-ONLY`.

# Model routing

`V1_SLICE_MASTER_PLAN.md:899` routes `L2` to **Sonnet**, reason *"Mechanical, against a
frozen envelope"*. Against a frozen envelope, yes — mechanical, no. Thirty-two error
sentences have to be *written*, each naming what the reader should actually do about it,
and the three-way scope control has to be described truthfully rather than plausibly (fact
3 is the trap that makes that hard).

**The operator was asked at authoring and answered Opus.** Recorded so the executing session
knows the routing table was departed from deliberately, not overlooked.

This is still a per-session operator answer and **must be re-asked at the gate**.

# Target files

**Write:**

- `docs/decisions/0042-*.md` — **new.** See above for what it must decide.
- `backend/app/ui/index.html` — a new `<section id="generate">` after `#browse` (`:474`),
  its styles in the existing `<style>` block, and nothing else.
- `backend/app/ui/app.js` — the SWEEP-A table and dispatch, the generalised job poller, the
  generate submit, and the answer rendering.
- `backend/tests/test_ui_generate.py` — **new.** This block's own pins, following the
  one-file-per-block precedent `0040` set in flight (`test_ui_workspace.py` is `P3-A`'s,
  `test_ui_browse.py` `P3-B`'s, `test_ui_graphview.py` `P3-B2`'s).
- `backend/tests/test_ui_workspace.py` — **only if** generalising the poller moves a pin it
  already owns. Change the pin, never weaken it.
- `PROGRESS.md` — candidate rows only. **The status tick is `close-block.ps1`'s and no one
  else's.**
- `docs/verification/evidence/m2-p3c-journey.txt` — machine-written.
- `docs/verification/evidence/p3c-backend.txt`, `docs/verification/evidence/p3c-readback.txt`
  — machine-written, the `OBSERVED:` backing (see below).

**Do not write:**

- `contracts/openapi.json`, `contracts/schemas/**` — no contract change. Opening either to
  write is the halt signal named above.
- `backend/app/graph/**`, `backend/app/routes/ingest.py` — **lane L1.** Not this block's and
  not this lane's. The SWEEP-A census *reads* every module under `backend/app/`; reading is
  not writing and the lane rule is about writers.
- `backend/app/routes/generate.py` and everything under `backend/app/llm/**` — the backend
  half of this journey is `P2-D`'s, `P2-E`'s and `P2-F`'s and is finished. If the page needs
  a backend change to work, **that is a halt**, not an edit.
- `frontend/**` — frozen for the slice.
- Any Apply control, any diff pane, any placeholder for either. `P3-C2`'s.

# Facts this brief already resolved — do not re-derive

All verified first-hand at authoring against `73026fe`. Line numbers are as of that commit;
re-derive any that has moved rather than trusting the number.

1. **The whole journey's contract already exists.** `POST /generate` takes `GenerateRequest`
   (`project`, `node_ids`, `strategy`, `budget`, `prompt`; only `prompt` required,
   `minLength: 1`) and answers `202` with a `Job`. `GET /generate/{job_id}/result` answers
   `200` with `GeneratedCode`: `schema_version`, `summary`, `edits[]` (each `member_path`,
   `block_kind` of `declaration`|`implementation`, `code`, `rationale`), `warnings[]`.

2. **The page must send `project`, or `P3-C2` is dead on arrival.** This is the single
   easiest thing in the block to get wrong, because omitting it breaks nothing that `P3-C`
   itself can see. `GenerateRequest.project` is optional, and it is *ignored for context
   selection whenever `node_ids` is given* (`generate.py:172-174`) — so it reads as
   discardable. But `read_generated_diff` recovers the project from **the submitted request
   payload** and nowhere else: neither the job row nor the stored answer carries it
   (`generate.py:452-468`, `0035` decision 3). A generation submitted without `project`
   succeeds, returns a perfectly good answer, and can then **never** be diffed or applied —
   `404 ERR_DIFF_NO_PROJECT`, permanently, with no way to repair it but to run the
   generation again. **Always send `project`**, taken from the same `#project-path` field
   section 2 uses. Pin it with a test.

3. **`SelectionStrategy` orders the candidate pool; it does not restrict it.** This corrects
   what the operator's question at authoring implied, and the correction was put to them.
   With `node_ids` non-empty the pool is **always** the seeds *plus their depth-1
   neighbours* — `store.subgraph(seed_ids=node_ids, depth=NEIGHBOUR_DEPTH)` with
   `NEIGHBOUR_DEPTH = 1` (`context/sources.py:218-222`, `:41`). The strategy decides only
   the order in which the budget is spent: `connected` sorts by descending edge degree
   (`:237-239`), `selected` puts the caller's seeds first in the order given (`:241-244`).
   The budget then excludes the tail (`ContextSection.included`/`excluded`), which is what
   makes the ordering matter at all.

   **"Only the node I selected, nothing else" is not available and must not be offered as a
   label.** The three scopes that are real:

   | Page choice | Request sent | What it honestly means |
   |---|---|---|
   | **Around my selection** (default) | `node_ids=[selected]`, `strategy=connected` | the selected unit and what it connects to, most-connected first |
   | **My selection first** | `node_ids=[selected]`, `strategy=selected` | the same code is eligible, but what you clicked is guaranteed into the budget and the neighbours fill what is left |
   | **The whole project** | `node_ids=[]`, `project=<path>`, `strategy=connected` | every unit in the project, most-connected first, trimmed to the budget |

   The first is the backend's own default (`DEFAULT_STRATEGY`, `sources.py:64`) and is this
   page's default. All three are reachable with **no backend change**; `strategy` is a
   frozen field that nothing in the page uses today.

4. **SWEEP-A's surface is exactly 32 distinct codes**, machine-derived at authoring:

   ```
   $codes = Get-ChildItem -Recurse .\backend\app\ -Filter *.py |
     Select-String -Pattern '"(ERR_[A-Z_]+)"' -AllMatches |
     ForEach-Object { $_.Matches } | ForEach-Object { $_.Groups[1].Value } |
     Sort-Object -Unique
   # => 32
   ```

   `ERR_APPLY_CONFIRMATION_MISMATCH`, `ERR_APPLY_NO_PROJECT`, `ERR_APPLY_NOT_PRODUCIBLE`,
   `ERR_APPLY_PATH_REJECTED`, `ERR_APPLY_WRITE_FAILED`, `ERR_CONTEXT_PATH_REJECTED`,
   `ERR_DIFF_NO_PROJECT`, `ERR_DIFF_NOT_PRODUCIBLE`, `ERR_DIFF_PATH_REJECTED`,
   `ERR_EXECUTOR_UNAVAILABLE`, `ERR_GENERATE_INVALID_ANSWER`, `ERR_GENERATE_JOB_NOT_FOUND`,
   `ERR_GENERATE_NOT_CONFIGURED`, `ERR_GENERATE_PROVIDER_UNAVAILABLE`,
   `ERR_GENERATE_RESULT_MISSING`, `ERR_GENERATE_RESULT_NOT_READY`,
   `ERR_INGEST_PATH_REJECTED`, `ERR_INTERNAL_SERVER_ERROR`, `ERR_JOB_ATTEMPTS_EXHAUSTED`,
   `ERR_JOB_CANCELLED`, `ERR_JOB_FAILED`, `ERR_JOB_LEASE_LOST`, `ERR_JOB_NOT_FOUND`,
   `ERR_JOB_TERMINAL`, `ERR_JOB_UNKNOWN_TASK`, `ERR_NO_SESSION_TOKEN`,
   `ERR_REQUEST_VALIDATION`, `ERR_SOURCE_FILE_NOT_FOUND`, `ERR_SOURCE_FILE_NOT_INDEXED`,
   `ERR_SOURCE_LINE_OUT_OF_RANGE`, `ERR_SOURCE_PATH_REJECTED`, `ERR_UNAUTHORIZED`.

   Re-run the census at execution; if the count is not 32 a module changed and the brief is
   stale, not the code. **Do the census in Python inside the test**, never through a shell:
   the PS 5.1 embedded-quote trap (`CLAUDE.md`, Platform facts) returns a silent zero-count
   for exactly this pattern, and it already cost `P1-B` a deleted evidence file.

5. **Today's page dispatches on HTTP status, not on code.** `refusalMessage`
   (`app.js:305-319`) branches on `401` and `422` and otherwise passes the envelope's own
   `message` through. Six call sites: `:759`, `:822`, `:848`, `:1040`, `:1072`, `:1098`.
   `envelopeMessage` (`:266-271`) reads `payload.message` with a fallback; the ingest path
   handles `400` bespokely at `:360-368`. Two comments in the file already name this block:
   `:125` and `:303` ("the general mapping over every error code is P3-C's (SWEEP-A)").
   **The sweep replaces the dispatch, not the messages that are already good.** Every
   sentence today's page produces must survive at least as informative — the `400`
   configuration-problem wording at `:361-367` and the token wording at `:307-310` are the
   two to preserve deliberately.

6. **The job poller is hardwired to the ingest pane.** `pollJob` (`:413-467`) writes
   `#job-status` through `setStatus` (`:232`), `#job-error` through `setJobError` (`:246`),
   the bar through `setProgress` (`:254-262`), re-enables `#ingest` through `releaseButton`
   (`:287-289`), and on success calls `loadGraph()` from `finishJob` (`:396-411`). A
   generate job is polled through the very same `GET /jobs/{job_id}`. **Generalise it; do
   not copy it.** A second 55-line poller is two places for one bug to live.

7. **The generate job reports four real progress phases**, so the bar is not decoration:
   `0.05` "Resolving the configured model", `0.15` "Selecting context from the graph",
   `0.35` "Asking the model", `0.9` "Storing the generated code" (`generate.py:325`, `:329`,
   `:352`, `:365`). The job type is `"generate"` (`:71`), and `/generate/{job_id}/result`
   refuses a job of any other type with `ERR_GENERATE_JOB_NOT_FOUND` (`:402-407`) — so
   pasting an ingest job id into the generate flow has a defined, mappable answer.

8. **A failed generation carries its own code in the job row.** `GenerateFailure`
   (`generate.py:191-202`) exists precisely so `executor.py` writes `exc.code` instead of a
   blanket `ERR_JOB_FAILED` — "an endpoint that is down versus a model that answers badly"
   must not reach the caller as the same opaque code. `JobModel.error` carries the envelope
   shape or `null` (`jobs.py:56`). **So SWEEP-A must be reachable from a job row, not only
   from an HTTP response**: the terminal-state message reads `job.error.code` through the
   same table. That is the one asymmetry in the sweep and the test must cover it.

9. **Nothing configures a provider on this machine, and that is the state a real user
   meets.** `AUTOMATIONAI_LLM_PROVIDER` is unset (verified at authoring). The default is
   `anthropic_cli` (`generate.py:147`), which delegates to the separately installed Claude
   CLI — present here at `C:\Users\maddv\.local\bin\claude.exe`, resolved by name on PATH
   and never from caller input (`provider.py:325-339`, `0029` decision 3) — and needs
   internet. The first thing a user with nothing configured sees is therefore
   `ERR_GENERATE_NOT_CONFIGURED`, which makes that one entry the most load-bearing sentence
   in the whole table. **It must name the four variables**: `AUTOMATIONAI_LLM_PROVIDER`,
   `AUTOMATIONAI_LLM_MODEL`, `AUTOMATIONAI_LLM_ENDPOINT`, `AUTOMATIONAI_LLM_CREDENTIAL`
   (`generate.py:134-138`).

10. **The local stand-in, exactly.** `openai_compatible` with `AUTOMATIONAI_LLM_ENDPOINT`
    set and **no credential** is a supported, documented configuration, not a hack:
    *"Leave it `None` for a local endpoint — Ollama, vLLM and LM Studio need no key, and
    asking for one would break the offline-first default"* (`provider.py:170-179`). The
    stand-in must:

    - serve `POST {endpoint}/chat/completions` — the URL is `endpoint.rstrip('/') +
      "/chat/completions"` (`provider.py:198-206`);
    - answer `{"choices": [{"message": {"content": "<text>"}}]}` — anything else raises
      `ProviderResponseError` (`_extract_openai_text`, `provider.py:299-317`);
    - put a JSON `GeneratedCode` in that `content` string (fact 1's field list);
    - name a `member_path` that resolves inside `testdata/project` so **`P3-C2` can reuse
      the same stand-in** for a real diff and a real apply.

    Returning prose instead of JSON is how the red case is provoked: `StructuredOutputError`
    maps to `ERR_GENERATE_INVALID_ANSWER` at `generate.py:362-363`. An unreachable endpoint
    gives `ERR_GENERATE_PROVIDER_UNAVAILABLE` (`:360-361`); unsetting the endpoint gives
    `ERR_GENERATE_NOT_CONFIGURED` (`:358-359`). Three of the table's entries can therefore
    be observed in the browser rather than only asserted.

    **The stand-in is a scratchpad file and is never committed.** Its full source goes into
    `m2-p3c-journey.txt` verbatim, which is what makes the run reproducible. It is a test
    double for a paid external service; putting it in the product tree would leave something
    that reads like a feature.

11. **There is no JS runner and `0018` constraint 3 forbids adding one**
    (`test_ui_skeleton.py:1-12`, which states the boundary once so it is not rediscovered).
    Every UI pin is a static assertion over the committed text, a real route test, or an
    `OBSERVED:` line. `P3-B2` proved the cost of that boundary — `setDiagramView` returned
    early and showed the wrong node on every view switch after the first, and **no test in
    this repository could have caught it.** The observation step is load-bearing here for
    the same reason.

12. **The page's storage keys, and this block adds none.** `sessionStorage`:
    `automationai.session-token`, `automationai.window-size` (`app.js:81-82`).
    `localStorage`: `automationai.graph-view` (`:120`). A candidate row is already open to
    reconcile the two storages in one record. **The scope control does not persist** — it
    returns to "Around my selection" on every load. That is a deliberate choice, not an
    oversight: a remembered "whole project" would silently spend a much larger budget on the
    next request, and adding a fourth key to an unreconciled pair makes the open candidate
    harder, not easier.

13. **`GET`/`POST /settings` persists nothing** — a 17-line stub. "Changeable in the
    settings" means a control on this page, exactly as it did for `P3-B`.

14. **No Apply control, no diff pane, not even disabled ones.** A greyed-out Apply button
    that cannot work is a worse answer than no button: it invites the click that this block
    cannot honour, and it puts an apply affordance on the page one block before the machine
    checkable gate behind it is wired. `P3-C2` adds both, together.

# The questions — put to the operator at authoring, answered, do not re-ask

Recorded verbatim on the `P2-G`/`0038` and `P3-B2`/`0041` pattern. The executing session
copies these into `0042` and **must not re-put them**. It still runs its own per-session
gate (helper agents, model), which nothing here carries.

### Q1 — the size split

*"P3-C is about 3x the size of the last block that fit in one session. How should it be
split?"*

**Answered: two rows — ask, then review-and-apply.** `P3-C` is the prompt box, the answer
and SWEEP-A; `P3-C2` is the diff view and Apply. The reasoning put to the operator: keeping
the preview and the write together is the safer arrangement rather than the riskier one,
because the server's confirmation check is built from the very file list the preview
displayed, so one session owns both halves of that lock. `P4-A` re-points to `P3-C2`.

### Q2 — how a generation is actually run while building

*"To build and prove this, the tool has to actually ask an AI for code. How should that
happen during the work?"*

**Answered: local stand-in only.** No real model call, no network, no cost, nothing leaving
the machine, and — the reason that matters most for this repository — an answer that is
identical on every run, so the recorded evidence is reproducible by someone else. The Claude
CLI *is* installed here and a real run was offered and declined. Fact 10 specifies the
stand-in exactly. **The evidence must state plainly that the model's own wording was never
exercised**, in the same breath as the `OBSERVED:` lines, rather than leaving a reader to
infer it.

### Q3 — how much of the project the model is shown

*"When you ask for a change, how much of your project should the AI be shown?"*

**Answered: default to "what I selected plus what it connects to", and build the other
scopes into the page as a control the user can change.** Fact 3 is the correction that
answer needs and it was put to the operator: `SelectionStrategy` orders the pool rather than
restricting it, so *"only the thing I selected"* does not exist at the backend and must not
appear as a label. The three real scopes are the table in fact 3. Ship all three, default to
the first, and describe each in the words fact 3 uses.

### Q4 — telling the user their code is sent to a provider

*"Should the prompt box tell you that generating sends your code to the AI provider?"*

**Answered: one line naming where it goes.** Static text beside the Generate button naming
the configured provider and saying that the selected code is sent to it. The larger option —
wiring `POST /context/preview` so the exact outgoing text can be inspected first — was
offered and declined as beyond this row's scope. It is worth a candidate row: the endpoint
exists, `0032` decision 3 gave it the ability to report the actual text, and nothing calls
it. **Promote that candidate; do not build it here.**

The provider name comes from `AUTOMATIONAI_LLM_PROVIDER`, which the page cannot read — it is
a server-side variable and `/settings` persists nothing. So the line names the **default**
and the variable, not a live value: *"unless configured otherwise, this sends the selected
code to the Claude CLI on this machine; set `AUTOMATIONAI_LLM_PROVIDER` to change it"*.
Wording is decidable in flight; the honesty of it is not — **do not write a line that claims
to know which provider is live.**

# The `OBSERVED:` designation — conferred here

`run-block` §6: the designation is conferred by the block's own brief and is never
self-declared. **It is conferred for `P3-C`**, because fact 11 means the page's behaviour
cannot otherwise be shown at all.

Enumerated artifacts, each machine-written, each committed with the block:

- `docs/verification/evidence/p3c-backend.txt` — the probe backend's own stdout and stderr
  for the whole session, captured to file. Precedent: `p3b2-backend.txt`.
- `docs/verification/evidence/p3c-readback.txt` — every `javascript_tool` readback of page
  state, verbatim, each with the expression that produced it. Precedent:
  `p3b2-readback.txt` (2018 lines).
- The stand-in's complete source, inside `m2-p3c-journey.txt` (fact 10).
- The submitted request body and the job row, read back from the backend, for at least one
  generation per scope choice — three in total. This is what proves fact 3's table is what
  the page actually sends rather than what this brief hoped it would.

**Screenshots are deliberately not enumerated.** This harness cannot export one; that is now
proven at `P3-A`, `P3-B` and `P3-B2`. Drive the page and read state back instead — it is
stronger evidence than an image anyway, because it can be diffed.

# Decidable in flight (§6.4), with the pin named

Reversible, adds no public contract, and the pin is named — so decide it and record it:

1. **Generalising `pollJob`** (fact 6) — parameterise the target elements, the button to
   release and the on-success callback. **Pin:** `test_ui_workspace.py`'s existing ingest
   pins keep passing unchanged, plus a new assertion that the generate journey names its own
   status and error elements. If an existing pin has to *move*, move it; if it has to be
   *weakened*, halt.
2. **The wording of each of the 32 sentences.** **Pin:** the census test for presence in
   both directions, plus a spot assertion on the three that carry the most weight —
   `ERR_GENERATE_NOT_CONFIGURED` (must name the four variables, fact 9), `ERR_UNAUTHORIZED`
   (must not regress `:307-310`), `ERR_GENERATE_INVALID_ANSWER` (must say the model answered,
   and answered wrongly — not that the tool broke).
3. **The HTML and CSS of section 4**, reusing the existing `.pane`, `.toolbar`, `.field` and
   `.help` vocabulary. **Pin:** the served-page test asserts the new element ids exist.
4. **Whether the answer view shows each edit's `code` in full or behind a disclosure.**
   **Pin:** a test asserting `rationale` and `member_path` are rendered for every edit —
   those two are what make the answer reviewable, and neither may be hidden.

**Not decidable in flight, halt instead:** any edit to `contracts/**`; any edit under
`backend/app/graph/**` or `routes/ingest.py`; any new field on `GenerateRequest`, above all
an `instructions` field; any Apply or diff affordance; anything that would make the page
send a prompt the user did not type.

# The method

Red-then-green where it earns its keep, which here is the census. Write the completeness
test **first**, against an empty table: it must fail with a list of 32 missing codes, and
that list is the block's own work-list. `P3-B2`'s red was informative precisely because it
failed for a different reason than predicted — expect the same and read the failure rather
than assuming it.

Order the work so the sweep lands before the feature that depends on it: a generate journey
built on top of a finished error table is a smaller thing than one built alongside it.

# Execution steps

1. Re-run the fact-4 census. **If the count is not 32, stop and reconcile** — a module
   changed since authoring and this brief is the stale artifact, not the code.
2. Write `docs/decisions/0042-*.md`. Q1–Q4 verbatim, the split's ratification, SWEEP-A's
   dispatch rule and its census pin.
3. Write the census test in `test_ui_generate.py`, both directions. Watch it go red and
   record the red output — it is the work-list.
4. Build the SWEEP-A table and dispatch in `app.js`; re-point the six `refusalMessage` call
   sites and the ingest `400` branch (fact 5), preserving the two messages named there.
   Green.
5. Generalise the poller (fact 6). `test_ui_workspace.py` stays green.
6. Add `<section id="generate">` to `index.html`: prompt box, the three-way scope control
   defaulting to "Around my selection", the provider line (Q4), Generate button, progress,
   status, error, and the answer view.
7. Wire `POST /generate` — **always sending `project`** (fact 2) — then poll, then
   `GET /generate/{job_id}/result`, then render `summary`, `warnings` and every edit's
   `member_path`, `block_kind`, `rationale` and `code`.
8. Write the pins: the `project`-is-always-sent test, the three scope requests, the
   job-row-error path (fact 8), and the answer-view rendering.
9. Stand up the stand-in and the probe backend. Drive the page: one generation per scope
   choice; then the three red cases — endpoint unset, endpoint unreachable, endpoint
   answering prose. Read every result back with `javascript_tool` into `p3c-readback.txt`.
10. Assemble `m2-p3c-journey.txt`: the census (red then green), the stand-in's source, the
    request bodies, the `OBSERVED:` lines, and the plain statement that no real model was
    called.
11. Promote candidates: the `/context/preview` wiring (Q4), plus anything found and left.
12. Preflight, then `close-block.ps1 -BlockId P3-C -WhatIf`, read the mode line, then close.

# Failure protocol

Two targeted fix attempts on a failing gate, then halt (`CLAUDE.md`). **Never weaken a
gate** — no `skip`, no `xfail`, no `noqa`, no `type: ignore`, no deleted assertion.

Specific halts for this block:

- The page needs a backend change to complete the journey → **halt.** The backend half is
  finished and frozen; if it is not, that is a plan-versus-reality contradiction and takes a
  record, not an edit.
- The census returns a count other than 32 and the difference is not explained by a commit
  you can name → **halt.**
- Anything wants an `instructions` field on the request → **halt**, and read `0031`
  decision 5 before writing a line.
- `close-block.ps1 -WhatIf` prints anything but `LOCAL-ONLY` → **halt.**

# Repo state at authoring time (2026-08-15, `73026fe`)

- Tree clean; `ahead 144`; `origin/main` at `6481bf6` and unchanged (`0019`).
- `board.ps1 -Check`: **PASS, 49 rows, exit 0** — before this brief's own row edits.
- `docs/decisions/` ends at `0041`; **next free is `0042`**.
- `contracts/openapi.json` declares **20 paths**.
- Known-partial allowlist **empty**. `### OPEN — W5-D2 push 1` remains the only OPEN ledger
  entry, deliberate (`0036`) and naming a different block.
- `backend/app/ui/` holds `index.html` (483 lines), `app.js` (1191 lines), `fixtures/` and
  `vendor/`.
- `AUTOMATIONAI_LLM_PROVIDER` unset; `claude.exe` on PATH.

# Exit criteria

1. A human can type a request on the page, choose one of three scopes, submit it, watch four
   real progress phases, and read the model's answer — summary, warnings, and every edit's
   member path, block kind, rationale and code. Shown by `OBSERVED:` lines with the readback
   backing enumerated above.
2. **Every one of the 32 codes has a sentence**, proven by a census test that fails in both
   directions — a code with no entry, and an entry no module emits. `DEF-12` is closable
   after this block; say so in the evidence and mark it in the register.
3. **`project` is sent on every generation**, proven by a test, so `P3-C2` has a diff to
   read. The evidence states this explicitly as the handoff to the next block.
4. All three scope choices produce the request fact 3's table specifies, proven by the
   readbacks — not by assertion about intent.
5. `0042` is committed, carrying Q1–Q4 verbatim, the split's ratification, and SWEEP-A's
   dispatch rule.
6. Preflight 9/9, exit 0. `close-block.ps1` takes its `LOCAL-ONLY` path. Tree clean at close,
   `ahead` grown, nothing pushed.
7. No Apply control and no diff pane exist on the page. `P3-C2`'s row is `todo` with its
   brief still `spec:-`.
