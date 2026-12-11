# Block

**`P8R-D` — show what the budget left out.**
Adopted 2026-08-20 by record `0069` decisions 2 and 3, chosen by the operator **alongside**
`P8R-C` rather than instead of it. Brief authored 2026-08-20 in a session that executed
none of the three rows it wrote.

| Field | Value |
|---|---|
| Row | `PROGRESS.md:236`, Phase 8R |
| Lane | `L2` |
| Dep | — (**not** on `P8R-C`; see below) |
| Proof | `ev:m2-p8rd-exclusion-surfaced.txt` — row ships `proof:-`; set the pointer **by hand and last** |
| Record | **None expected.** `backend/app/ui/**` is not the frozen `frontend/**`, so §6.4's in-flight latitude applies — **provided the test that pins each change is named and recorded**, exactly as `P8-C` established. A record is owed only if a frozen envelope or a new endpoint turns out to be needed, and that is a halt |

Every line number here was derived at `387e9ae97d2bb40461571a9f610465f33a6220ee`.
**Re-derive before relying on one.**

**No dependency on `P8R-C`, in either direction.** They fix different halves and can land
in either order. If `P8R-C` has already landed, this block's numbers will simply be larger;
nothing here reads the constant.

## What this block is — and the one sentence that reframes it

**Every number this feature needs is already on the wire, already frozen, and already
computed on every single generation. What is missing is the asking.**

`ContextSection.excluded` (`backend/app/context/budget.py:180`) is **required** by
`contracts/schemas/ContextBundle.schema.json` — at `:19` in the item `required` array and
at `:29` as a property. `POST /context/preview` (`backend/app/routes/context.py:82`)
returns it, and that route's own docstring is *"What this tool would send an LLM, and what
it would leave out."*

The page has never asked. Re-derived here rather than inherited — each of these is a
`grep -c -F` over `backend/app/ui/app.js`, and **each exits 1 with an empty count, which is
the passing result for an absence**:

| Token | Count in `app.js` (2207 lines) | `grep` exit |
|---|---|---|
| `context/preview` | 0 | 1 |
| `excluded` | 0 | 1 |
| `included` | 0 | 1 |
| `total_tokens` | 0 | 1 |
| `budget` | **1** | 0 |

The single `budget` hit is `app.js:154`, a comment explaining why the scope choice is
deliberately not persisted. It is not a request field. `BLUEPRINT_V2_5.md:76` already
recorded the gap: `/context/preview` is *"declared and correct but is not called by the
page."*

**So this is a new call, not a new field** — which is why `0069` decision 2 made it a row
rather than folding it into `P8R-C`, and why `P8R-B`'s brief calling it *"UI-only, needs no
contract change, costs nothing"* is right about the contract and incomplete about the work.

## The find that makes this cheap: the page can already express the question

`generateBody` (`app.js:1555-1571`) returns exactly four keys on both branches:

```
{ project, node_ids, strategy, prompt }
```

**All four are valid `ContextPreviewRequest` fields** (`routes/context.py:56-80`:
`project`, `node_ids`, `strategy`, `budget`, `instructions`, `prompt`). The model is
`extra="forbid"`, so this parity is load-bearing rather than incidental — a fifth key
would be a `422`, and there is no fifth key.

Two consequences worth stating plainly:

1. **`generateBody(...)` can be posted to `/context/preview` verbatim.** No second body
   builder, no duplicated scope logic, and no second place for `0042` decision 5's
   always-send-`project` trap to be got wrong.
2. **Omitting `instructions` is what makes the accounting honest.** Left empty — the schema
   default — the preview counts `render_generate_st_prompt()`, the template `/generate`
   actually sends (`routes/context.py:106`, `DEF-34`, `0045` decision 5). So the preview
   prices *the real bundle*, not a smaller one. **Do not send an `instructions` value.**
   Sending `""` explicitly is equivalent and acceptable; sending anything else silently
   makes the numbers describe a bundle nobody will send.

`budget` is likewise omitted, so the preview resolves the same budget the generation will
(`resolve_total_budget`, `budget.py:202-221`). Send it and the two diverge.

## The design, settled: two independent calls, and no path from one to the other

**The preview call may not be able to break a generation.** Fire it as a **separate,
unchained** `postJson` beside the existing one — not `.then`-ed onto it, not awaited before
it, not sharing a `.catch`. Its handler writes to the new element and to nothing else; its
failure path writes to the new element and to nothing else.

That is not a style preference. `startGenerate` is the product's one path to spending
money at a provider, and an informational feature that can throw inside its promise chain
is a way to lose a generation to a display bug. Structuring the two as independent calls
makes "the preview cannot affect the generation" **provable by reading**, which is the only
kind of proof available on this page.

**When:** on the Generate click, after every existing guard has passed, immediately
alongside the `/generate` post. Not before the guards — a refused generation should produce
no request at all. Not on selection or scope change — that is a better feature and a
bigger one; see Out of scope.

**Cost, stated:** exactly one extra request per generation. It re-runs the same selection
the generation runs — blocking SQLite reads plus source-file opens, off the event loop
(`routes/context.py:93-103`). On a large project that is real work, and it is the price of
the feature. It does not sit on the critical path to the model call.

## What the page may say, and the one thing it must not

**It must not tell the user to set `AUTOMATIONAI_CONTEXT_BUDGET`.**
`BackendSupervisor.cs:102-105` forwards four `AUTOMATIONAI_*` names —
`DATA_DIR`, `IPC_TOKEN`, `WORKSPACE_DIR`, `PROJECTS_DIR` — and this is not one of them.
Re-derived first-hand here, and it is `0069` decision 6's whole reason for declining option
D. **Telling an engineer running the installed product to set a variable the product cannot
receive is worse than saying nothing**: it converts a visible limit into a fix that appears
to have failed. `frontend/**` is frozen, so nothing in this slice can make the advice true.

**What is reachable, and therefore what the page may suggest:** narrowing the scope in
section 4's own dropdown, or selecting a smaller part of the project in section 3. Both are
controls on the page in front of them.

## What to show

Read the `graph_selected_code` section out of the returned bundle and report, in ordinary
words, **how many units this request includes, how many it leaves out, and the token cost
against the budget**. Numbers the engineer can act on; no jargon from this brief.

Three cases, and all three must be handled:

1. **Nothing excluded.** Say so positively — silence reads as "the feature is broken", and
   a request that fits is information too.
2. **Code excluded.** The ordinary case and the reason this row exists. Report the counts
   and point at the two reachable controls.
3. **`agent_instructions` or `user_prompt` excluded.** Rare, serious, and **distinct**: the
   model is being sent no instructions, or not the engineer's own question. `budget.py`'s
   `FIXED_SECTIONS` funds both first precisely so this should not happen, and if it does the
   answer will be wrong in a way that looks fine. This case gets its own sentence, not a
   number folded into case 2.

**Counts, not an id list.** `included` and `excluded` carry node ids, which are not the
names an engineer knows a POU by; rendering 68 opaque ids would be noise, and mapping them
to display names means coupling section 4 to section 3's node table. Naming the dropped
units is a genuinely better feature and a separate row — see Out of scope.

**Wording constraint:** the numbers describe *what a request with these settings selects*.
They are a second, independent call — not the generation's own accounting, which the frozen
result envelope does not carry. Do not word it as a report of what was sent.

**`textContent`, never `innerHTML`.** `app.js:26-29` records that the page has no
sanitiser, and `test_ui_generate.py:381-398` already pins `renderAnswer` on exactly this.

## The element

One new element in section 4 of `backend/app/ui/index.html`, immediately after
`<p id="generate-error" role="alert"></p>` (`index.html:839`). It arrives asynchronously
after a click, so it needs a polite live region — `role="status"` — or a screen-reader user
never learns their code was truncated. Two polite regions in one section is acceptable;
silence is not.

The id must not collide with the five names `GENERATE_JOB` claims
(`generate-status`, `generate-error`, `generate-progress-track`, `generate-progress-bar`,
`generate-run`) — `test_ui_generate.py:347-378` fails loudly if two journeys claim one
element, and that test is the reason to check rather than a reason to worry.

## What pins it — three existing tests, one new

**Two existing pins pick this up for free, and that is worth verifying rather than
assuming:**

- `test_ui_workspace.py:107-118` resolves **every** root-relative URL literal in the script
  against the app's declared paths. A new `"/context/preview"` literal is checked
  automatically. Note its own warning: the scan is textual, so a quoted path **in a
  comment** is checked as though the script called it.
- `test_ui_skeleton.py:116` asserts the served assets are the committed bytes, so both
  edited files are covered against a stale-serve.

**One existing pin must be extended:** `test_ui_generate.py:435-448`,
`test_the_generate_journey_calls_the_paths_it_is_meant_to`, carries the named list
`("/generate", "/generate/{job_id}/result", "/jobs/")` and exists precisely so a refactor
that drops a call cannot leave the suite green. **Add `/context/preview` to that list.**

**New assertions this block owes**, each naming what it pins (§6.4's condition):

1. The new element id is referenced by the script **and** served by the page — the same
   shape as `test_ui_generate.py:347-378`, which does not cover it because the element
   belongs to no `*_JOB` descriptor.
2. The preview request body is `generateBody`'s, and carries **no** `instructions` and
   **no** `budget` key — the two omissions the honest accounting depends on.
3. The preview call is **not chained** to the generate call: the generate promise chain in
   `startGenerate` is unchanged, and the preview's own `.catch` writes only to the new
   element.
4. The page contains **no** occurrence of `AUTOMATIONAI_CONTEXT_BUDGET`. A one-line
   absence assertion, and the cheapest guard there is against the one thing this feature
   must not say.
5. All three display cases above are reachable in the render function — the same technique
   `test_the_answer_view_renders_what_makes_an_answer_reviewable` uses on `renderAnswer`.

## The honesty rule — put this in the evidence, in these terms

**There is no JavaScript runner in this repository and `0018` constraint 3 forbids adding
one** (*"Plain HTML and JavaScript. No build step, no bundler, no `npm`"*).
`test_ui_generate.py:1-19` says it in the module docstring and it is true of every test
this block will write: **no assertion below proves anything the page's script does at
runtime.** Each is about the *text* of a committed file or the *bytes* of a served
response.

So the evidence must state, in a sentence a reader cannot miss, that these tests prove the
page **says** the exclusion and never that it **shows** it. A passing suite here is not a
working feature, and letting it read as one would be the single most likely way this block
misleads a future session.

## Exit criteria

1. `backend/app/ui/app.js` posts `generateBody(...)` to `/context/preview` on the Generate
   click, as an **independent** call, after every existing guard.
2. The request carries no `instructions` and no `budget` key.
3. `backend/app/ui/index.html` serves one new element in section 4 with `role="status"`,
   colliding with no `GENERATE_JOB` id.
4. All three display cases are implemented, using `textContent`.
5. The page contains no occurrence of `AUTOMATIONAI_CONTEXT_BUDGET`, and suggests only the
   two reachable controls.
6. `test_ui_generate.py:435-448`'s path list includes `/context/preview`.
7. The five new assertions above exist, and each names in its docstring what it pins.
8. The evidence carries the honesty paragraph above, and the re-derived absence table with
   its exit codes.
9. `DEF-52`'s register entry gains this block's disposition for the surfacing half. Mind
   the append convention — the **last** `Status:` on the line is the live one — and if
   `P8R-C` has not yet landed, the entry must still read open against `P8R-C`.
10. Preflight exits 0. `proof:` is set **by hand and last**, and the turn is **not** ended
    between setting it and the tick.

## Halt conditions

- **Any change to `ContextBundle`, `ContextSection` or `contracts/schemas/**` → frozen
  envelope, halt.** Including the tempting one: `additionalProperties: false` at both
  levels means the bundle may not grow a friendlier field for the page to read.
- **Any new endpoint, or any change to `POST /context/preview`'s request or response →
  halt.** The whole point of this row is that the endpoint already exists and is correct.
- **Any edit under `backend/app/context/**` or `backend/app/routes/**` → halt.** This row
  is the page. If the page appears to need a backend change, that is the halt, not the fold-in.
- **Any edit under `frontend/**` → frozen.** The supervisor's environment list is cited
  here as evidence; it is not touched.
- **Any edit that puts the preview call in the generate promise chain → halt** and re-put
  the design question. An informational call that can fail a generation is the failure this
  block is shaped to avoid.
- **Any text on the page naming `AUTOMATIONAI_CONTEXT_BUDGET` → halt.** `0069` decision 6.
- **Adding a JS test runner, bundler or `npm` → `0018` constraint 3, halt.**
- Any edit under `backend/app/graph/**` or `backend/app/routes/ingest.py` → lane `L1`, halt.
- Changing `DEFAULT_TOTAL_BUDGET` → that is `P8R-C`, halt.
- **This brief does not confer `OBSERVED:`.** No hand-written observation may appear in the
  evidence (`run-block` §6).

## Out of scope — named and left

- **Naming the excluded units rather than counting them.** Needs an id-to-name mapping the
  browse pane holds; a real feature, a separate row.
- **Previewing on selection or scope change**, so the engineer sees the cost before
  spending a model call. Better than what this row builds; it needs event wiring and
  debouncing, and `0069` decision 2 asked for the exclusion to be *visible*, which one call
  per generation achieves.
- **Surfacing the generation's own bundle.** `PromptPayload.bundle` exists
  (`context/sources.py:320`) and `routes/generate.py` never reads it — `.bundle` appears
  **zero times** there, `grep -c` exiting 1. Reaching it from the page means carrying it
  through the job result envelope, which is frozen. Named, left, and **not** a defect: the
  preview path answers the same question without touching a contract.
- **Forwarding `AUTOMATIONAI_CONTEXT_BUDGET` from the supervisor.** Already a `PROGRESS.md`
  candidate; `frontend/**` is frozen for this slice.
- **Reconciling the page's browser-storage keys.** `test_ui_generate.py:451-465` pins
  exactly three and an open candidate row owns the reconciliation. **This block adds no
  fourth key** — the preview is not persisted.
