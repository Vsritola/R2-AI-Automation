# 0069 — the context budget ceiling, priced and chosen

- **Status:** Accepted
- **Date:** 2026-08-20
- **Decided by:** **the operator**, at block `P8R-B`'s pricing gate. That is the whole
  point of the row: `0066` decision 7 wrote it so it **cannot discharge itself by picking
  a number**, and *"a session that picks a new default without that gate has skipped the
  only part of this row that needed a human."* The executing session derived, priced and
  recommended; the number is the operator's. They were gated four times — once at
  `run-block` §1.2 on whether to run the row, and three times on the pricing, because the
  first two answers were questions back rather than choices, and each of those questions
  exposed an error in the comparison (decision 8).
- **Helpers:** solo. **Not counted as a further consecutive decline** — the system prompt
  independently forbade agent and workflow use, so the delegation question was never put.
  Same non-increment `0063`–`0068` and `P8R-A` recorded.
- **Arises from:** `DEF-52`, raised at `P8-A` 2026-08-19; promoted to row `P8R-B` by
  `0066` decision 7; brief authored at `2eaa3ae` (`docs/plans/v1-slice/P8R-B.md`).
- **Measurement cited, not re-derived:** block `P8-A`, evidence
  `m2-p8a-real-project-measurement.txt` at **`c02eea8`** (RC-1: block id and SHA, never a
  path). The operator's real project was **not available this session**, so nothing about
  it was opened and no fixture was substituted for it — see decision 9.
- **Touches:** `0030` (the Context Budget Manager, whose decision 4 set the default and
  the environment override), `0026` (the frozen `ContextBundle` envelope, whose
  `excluded` field is the channel decision 2 relies on), `0032` (provider configuration,
  and decision 3's single-code-path rule that makes the preview and the real generation
  the same selection), `0044` (which owns the cost gate and records no price),
  `0066` decision 7 (the row this discharges), `DEF-50` (the upstream seed cap, which
  bounds the answer — decision 4), `MILESTONE_2_MASTER_OUTLINE.md` §1.3 (`DEF-52`'s
  register entry, updated here).

## Context

The shipped default admits **11 of 79** candidate code nodes on the operator's real
project, against **34 of 50** on the bundled fixture. Every generation on real code has
been written from a seventh of the context the engineer selected, and nothing on screen
said so.

**The cause is node size, not node count.** And `DEF-33`'s 94-token figure is **not
refuted — it is incomplete**. The real median is **93**, within one token of it. What a
47-file synthetic corpus could not show is the tail: mean **189**, p90 **548**, max
**1864**. A record that reads as *"the old measurement was wrong"* would itself be wrong;
the old measurement was taken against a distribution whose tail the corpus did not
contain.

### Where the 8000 goes, and why `5354` must never be quoted as a constant

Derived first-hand this session at `8469f1f`:

```
8000   DEFAULT_TOTAL_BUDGET                       budget.py:41
-800   reserved for the model's output            RESERVED_OUTPUT_FRACTION 0.10, budget.py:48
=7200  fillable                                   fillable_tokens(), budget.py:234-236
-1846  agent instructions + the user's question   FIXED_SECTIONS funded first, budget.py:119-121
=5354  left for graph_selected_code               ELASTIC_SHARES 1.0, budget.py:130-135
```

`5354` is the **residue** on one particular run with one particular question. There is no
line in the codebase that says it. **A longer question shrinks the code allowance
one-for-one** — the limit an engineer experiences moves with what they type, which is
itself a thing they cannot currently see.

`resolve_total_budget` (`budget.py:202-221`) resolves **request → `AUTOMATIONAI_CONTEXT_BUDGET`
→ `DEFAULT_TOTAL_BUDGET`** and ignores an unparseable or non-positive environment value
rather than raising. **8000 is a default, not a cap.**

### The fill rule is what makes "11 of 79" mean what it means

`_fill_one` (`budget.py:239-273`) **stops at the first chunk that does not fit** and marks
every chunk after it excluded, tried or not. So the 11 are not the 11 that happened to fit
— they are the prefix before the first node too large, and the remaining 68 were never
weighed. That is a deliberate reading of the greedy-fill rule and its docstring says so:
stopping *"makes the answer readable: everything up to the cut fitted, everything after it
did not."*

The consequence for pricing is that **a partial raise buys an unpredictable amount**. Only
a budget that funds the *entire* pool is guaranteed to admit all of it.

## Two findings that changed the shape of the choice

Both were derived first-hand, and both make an option cost more than the brief priced it.

**1. The exclusion is served, and the page never asks for it.** `ContextSection.excluded`
(`budget.py:180`) is required by the frozen contract
(`contracts/schemas/ContextBundle.schema.json:19,29`) and returned by `/context/preview`
(`routes/context.py:82-86`), whose own docstring is *"What this tool would send an LLM,
and what it would leave out."* But `backend/app/ui/app.js` — 2207 lines — contains
`excluded` **zero times**, `context/preview` **zero times**, `included` and `total_tokens`
**zero times**, each `grep -c` exiting **1 with empty output**, which is the passing result
for an absence. The page calls only `/ingest`, `/jobs/`, `/graph/query`,
`/graph/subgraph`, `/source/window` and the four `/generate*` routes. `BLUEPRINT_V2_5.md:76`
already records this in terms: `/context/preview` is *"declared and correct but is not
called by the page."*

And on the generation path the exclusion is computed and thrown away: `build_prompt_payload`
returns a `PromptPayload` carrying `.bundle`, and `.bundle` appears **zero times** in
`backend/app/routes/generate.py`, which uses only `.prompt` and `.system`.

**So the brief's framing — "UI-only, needs no contract change, costs nothing" — is right
about the contract and incomplete about the work.** No envelope changes, but the page must
start making a call it does not make today. That is a row, not a fold-in.

**2. Documenting the environment variable does not reach the installed product.**
`frontend/AutomationAI/Services/BackendSupervisor.cs:102-105` forwards
`AUTOMATIONAI_DATA_DIR`, `_IPC_TOKEN`, `_WORKSPACE_DIR` and `_PROJECTS_DIR` — and **not**
`AUTOMATIONAI_CONTEXT_BUDGET`. In the packaged app there is no way to set it, and
`frontend/**` is frozen for the v1.0 slice. This was already a `PROGRESS.md` candidate
(promoted 2026-08-15 at `P2R-A`); its consequence for `DEF-52` had not been drawn.

## The four options as priced

Token figures are derived; the multipliers are the durable half and survive any price
change.

| | option | input tokens per request, real project | vs today | fixes | leaves broken |
|---|---|---|---|---|---|
| **A** | Keep 8000, surface the exclusion | **7115** | 1.00× | the silence | the thinness — still 11 of 79 |
| **B** | Raise the ceiling | see below | ≤2.36× | the thinness | the silence, on any project that still overflows |
| **C** | Scale the ceiling to project size | varies | 1×–2.5× | the thinness, proportionally | needs a rule nobody has; and still needs A |
| **D** | Keep 8000, document the env var | 7115 | 1.00× | nothing on its own | **inert in the installed app** (finding 2) |

Ceilings, with the code allowance each yields after the output reserve and the 1846-token
fixed sections:

| ceiling | code allowance | vs the 14916-token pool | vs the largest pool `DEF-50` permits | sent on the real project today |
|---|---|---|---|---|
| 8000 (shipped) | 5354 | 0.36× — drops 68 of 79 | 0.22× | 7115 |
| 18625 | 14916 | 1.00× exactly | 0.61× | 16762 |
| 20000 | 16154 | 1.08× | 0.66× | 16762 |
| **32000** | **26954** | **1.81×** | **1.09×** | **16762** |
| 200000 | 178154 | 11.94× | 7.23× | 16762 |

**One Generate press is one to three model calls.** `STRUCTURED_MAX_ATTEMPTS = 3`
(`llm/structured.py:63`) and a retry re-sends the **entire** original prompt plus the
validation error (`build_retry_prompt(prompt, last_error)`, `structured.py:451`). A
per-request figure that ignores retries understates the worst case by up to 3×.

**What this repository knows about price is a magnitude and not a rate.** `0044`, which
owns the cost gate, records both halves of it in its own words: the cost *"lands on the
operator's existing CLI account, not on any credential this product holds"* (`:395`), and
*"at ~8000 tokens of context per request this is cents"* (`:84-85`). **No per-token rate
exists anywhere** — a search of every `.md` and `.py` file in the repository for one
returns nothing, and the only `$` value in the backend is `0.01` in
`backend/tests/test_llm_provider.py:67`, a captured stand-in inside a fixture envelope.
(`0054` also carries dollar figures; they are GitHub Actions storage spend, not model
tokens.)

So a magnitude carries forward and a rate does not: if 8000 tokens is cents, decision 1's
2.36× on the measured project is a few more cents per request, and the multiplier is the
form that survives a price change. The default provider is the installed Claude CLI on the
user's own sign-in (`generate.py:144-153`), so this lands as usage against their own plan
rather than as a per-request invoice. The operator was offered a conversion against a rate
they supplied and did not need one.

**Scale, for proportion:** `DEFAULT_CONTEXT_LENGTH = 1_000_000` (`generate.py:154`). The
shipped ceiling is **0.8%** of the model's window; 32000 is **3.2%**. Nothing here is near
a capability limit. This is a spend decision and nothing else.

## Decisions

**1. `DEFAULT_TOTAL_BUDGET` rises from 8000 to 32000.** The operator's answer, given at
the third pricing gate after they asked *"which answer ensures that if it costs more it
won't drop code"*. **Not changed by this block** — `P8R-B`'s halt conditions forbid it in
terms, and the row exists to produce the question and record the answer. It becomes row
`P8R-C` (decision 3).

**2. The page surfaces what was left out.** The operator chose it alongside decision 1
rather than instead of it. It is a `backend/app/ui/**` change requiring a call to
`/context/preview`, which the page does not make today; **no frozen envelope moves.** It
becomes row `P8R-D` (decision 3).

**3. Two rows are adopted, both `spec:-`.** `P8R-C` (lane `L3`,
`backend/app/context/budget.py`) and `P8R-D` (lane `L2`, `backend/app/ui/**`). Neither is
implemented here. They ship `spec:-` on the `0065` decision 6 / `0066` decision 8
precedent: the executing session authors the brief, commits it, and executes in a fresh
session. **Recording the decision without adopting the rows would recreate exactly the gap
`0066` decision 7 closed** — a defect saying *someone should decide this* with no board row
obliging anyone to act on the answer.

**4. 32000 rather than 20000, because a ceiling costs nothing until the project grows into
it.** Spend is `min(pool, allowance) + fixed`, so 20000, 32000 and 200000 all send the
same **16762** tokens on the measured project today. The differentiator is headroom, and
headroom is bounded by something upstream: the seed query caps at **200 containers**
(`DEFAULT_QUERY_LIMIT`, the latent `DEF-50`), the measured project sits at **121** and has
never tripped it, and at that project's measured ratio of 188.8 tokens per pool node the
cap cannot produce a pool larger than about **24655** tokens. 32000 yields an allowance of
26954, which covers it with 9% to spare. **200000 was priced and not chosen**: it costs the
same today but removes the rail entirely, and the rail is what bounds a whole-project
selection on a corpus nobody has measured.

**The 24655 figure is an extrapolation from one project's node-size ratio and is labelled
as one.** A project of a different shape moves it. It is a reasoned bound, not a
guarantee, and decision 2 is what makes the difference visible if it is ever wrong.

**5. Option C — scaling the ceiling to project size — is declined, with its re-open path
named.** Four reasons, in the order they carried weight: the saving lands only on small
projects, which is not the case anyone generates against; the scaling rule would be fitted
to **two** data points in existence (one fixture, one real project), and a formula fitted
to two points fails invisibly on the third; it does **not** remove the need for decision 2,
because the stop-at-first-miss fill means some project always truncates — so the real
comparison was C+A against B+A for the same visible outcome and considerably more
machinery; and **B already scales itself downward**, since a small project has a small pool
and sends less regardless of the ceiling. **C becomes the right answer** if this is ever
run routinely across many projects of very different sizes and token spend starts to bite.
It can be built on top of decision 1 without wasting it.

**6. Option D — documenting `AUTOMATIONAI_CONTEXT_BUDGET` — is declined as a standalone
remedy, for a reason that is not "it is unnecessary".** It is **inert in the packaged
product** (finding 2): the supervisor does not forward the variable, and `frontend/**` is
frozen. Documenting a control the shipped app cannot receive tells people to fix a problem
they can neither see nor reach. **It is revisitable** the moment the supervisor forwards
it — already a `PROGRESS.md` candidate — and this record does not fold it into `P8R-C`'s
scope, because the operator chose two things and folding in a third is a session deciding
rather than recording.

**7. No invented monetary figure enters this record, this block's evidence, or either new
row — and the one figure the repository does hold is quoted rather than suppressed.**
`0044` records a **magnitude** (at ~8000 tokens per request, *"this is cents"*) and where
the cost lands (the operator's own CLI account). It records **no rate**, and none exists
anywhere in the repository, so the magnitude cannot be converted to a number here. The
multipliers and token deltas are therefore the durable form: *"2.36× what leaves on every
request"* survives a price change; *"$0.04"* does not. **The earlier draft of this record
said something stronger and wrong** — that no monetary statement existed at all — and
decision 8 records why.

**8. Three errors were corrected in the artifact rather than quietly. Two were surfaced by
the operator's questions rather than by the analysis; the third by this block's own
structural verification pass, which is the third consecutive block that pass has caught
something in.**

- **The option table overstated B.** It read *"costs 2.36× on every project"*. That is the
  real project's figure. On the bundled fixture the same raise costs **1.10×** (pool 6017,
  sent 7179 → 7863), because spend follows the pool and not the ceiling. The corrected
  form materially weakened option C, which had been recommended against on other grounds.
- **The premise that overflowing the ceiling costs more was wrong, and backwards.** The
  budget is a hard cap — `assemble`'s contract is *"a bundle whose `total_tokens` never
  exceeds `total_budget`"* — so there is no path that spends past the number. What
  overflow costs is **code**, not money. Cost is the one thing about the current behaviour
  that never surprises anyone; completeness is the thing that does.
- **A crashing grep produced a false absence, and it was nearly published as a finding.**
  A draft of this record asserted that `0044` records nothing about cost, on the strength
  of `grep -n -i -e cost -e price -e token <0044>` returning empty. It returns empty
  because **GNU grep 3.0 in this environment aborts on `-i` with two or more `-e`
  patterns** — exit **134**, not 1 — and an aborted search is byte-identical to a passing
  absence check. Re-run without `-i`, that file yields eleven matching lines, including
  both statements decision 7 now quotes. **In a repository where an absence is routinely
  the passing result, this is the worst available failure shape**, so this block's evidence
  reproduces the crash beside the corrected search rather than merely using the right
  command. It belongs in `CLAUDE.md`'s platform-facts section; not added by this record,
  which does not own that file.

**9. `P8R-B`'s precondition paragraph contradicts itself, and the contradiction is
recorded here so a later session does not re-litigate it.** The brief asserts *"this row
cannot be executed without the operator's real project. `0066` decision 7 and the row both
say so."* **Neither says so.** `0066` decision 7 requires *the measured comparison* put to
the operator, and the measurement already existed at `P8-A`; the `PROGRESS.md` row cites
those numbers as settled. The brief's own next sentence carves out the exception — *"the
pricing half that rests only on `P8-A`'s already-committed numbers may still be written"* —
and **all nine of its exit criteria fall in that half.**

The project was confirmed unavailable at the open gate. Accordingly: **no measurement was
taken, the fixture was not substituted, and the measurement half is recorded `BLOCKED:` in
this block's evidence.** Every number in this record is either committed `P8-A` evidence or
derived from source at `8469f1f`. A future brief should scope such a precondition to the
work that needs it rather than to the row.

**10. One new candidate, named and not built: the provider is already told what each
request cost, and discards it.** The installed CLI's success envelope carries
`total_cost_usd`, and `_extract_cli_text` (`llm/provider.py:496-502`) documents in terms
that this layer ignores *"usage and cost fields"*. A tool that asked its operator to price
four options in the dark could instead report what each request actually cost. **Out of
scope for this row** — it adds a public surface and belongs to a block with its own gate —
and it goes to `PROGRESS.md`'s Candidates section, which is the documented home for real
work with no id.

## What this record does not do

- **It changes no constant and writes no product code.** `DEFAULT_TOTAL_BUDGET` is still
  8000 at this commit, and `app.js` still never calls `/context/preview`. Decisions 1 and 2
  are commitments discharged by `P8R-C` and `P8R-D`.
- **It does not fix `DEF-50`.** Decision 4 *depends* on the 200-container seed cap to bound
  the answer, and that cap is still latent and still unowned — `P8-C` folded in the
  measurement, not the fix. Past 200 containers the seed query drops containers before the
  budget ever sees them, and no ceiling addresses that.
- **It does not unfreeze `frontend/**`.** Decision 6's re-open path runs through the
  existing supervisor candidate, not through this record.
- **It discharges no standing obligation.** Unchanged from `0066` decision 9 and `0068`:
  `DEF-38` — still the strongest single argument against calling v1.0 complete — the
  data-directory retention policy (`0038` decision 4), `0064` decisions 4 and 5 with
  `DEF-49`, `DEF-47`, and `DEF-37`.
- **It confers no `OBSERVED:` designation**, and `P8R-B`'s brief declines to confer one.
  Nothing in this block's evidence is hand-observed.
