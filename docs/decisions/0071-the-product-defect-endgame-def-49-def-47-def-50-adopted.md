# 0071 — The product-defect endgame: rows `P9-B`/`P9-C`/`P9-D` adopted; the generated URLs stay by choice; the fourth URL

- **Block:** brief-authoring session, 2026-08-20 (no block open — the board stood at
  64 done / 15 cut / 0 todo when the gate was put). Creates rows `P9-B`, `P9-C` and
  `P9-D` on `0033` decision 3's precedent, rows created into the board by record.
  **The operator chose same-session execution** at this gate (the `P8R-C`/`P8R-D`/
  `P8R-F` shape: author, execute and close serially in one session), so this session
  both authors and executes, one block at a time.
- **Model:** Fable 5. §11.2 routes `P9-B` (lane `L4`) and `P9-D` (lane `L2`) to Sonnet
  and `P9-C` (lane `L1`) to Opus; Fable 5 exceeds each routing minimum, the safe
  direction. Noted as a deviation here and in each block's evidence header, not hidden
  (the `0070` shape).
- **Supersedes / amends:** settles `0064` decision 4's open fork (decision 2 below);
  executes `0064` decision 5's candidate as row `P9-B` (decision 4); **corrects `0064`
  decision 1's table here, not there** — it is short one row (decision 3) — with `0064`
  frozen and unrewritten per `run-block` §4. Amends `0058` decision 8's *"registered
  and deliberately unowned — no row"* disposition for `DEF-47` (decision 5): the
  operator's completeness directive answers the worth question that disposition said
  nobody could answer. Ends `DEF-50`'s *"unowned, fix awaiting a corpus"* state
  (decision 6) by authorising the corpus.
- **Related:** `DEF-47`, `DEF-49`, `DEF-50` (`MILESTONE_2_MASTER_OUTLINE.md` §1.3);
  `0028` decision 1 (the sampled pin); `0039` decision 1; `0062` decision 6; `0064`
  (the measured surface); `0058` decision 8 (DEF-47's parking); `0066` decision 6
  (DEF-50's fold into `P8-C`); `m2-p8c-diagram-legibility.txt` §10 (the blocked
  measurement).

## Context

The board is empty again after `P9-A` closed green. The operator's directive at this
gate, verbatim: *"lets fix the product defects. we need a fully complete v1."* Five
defects are open in the register; two are close-tooling (`DEF-37`, `DEF-55`) and are
**not** product defects, so the directive scopes to the other three. Four questions
were put in plain language with a recommendation each, and each answer was the
recommended option:

1. **Scope** — fix all three product defects (`DEF-47`, `DEF-49`'s two open halves,
   `DEF-50`). Afterwards the register's only open entries are tooling, and declaring
   v1.0 complete becomes a records exercise rather than an argument.
2. **DEF-49's fork** — the generated documentation URLs **stay reachable, pinned by
   the enumerating test** (decision 2).
3. **DEF-50's depth** — **measure, then fix, in one block**: build the 200-plus-container
   corpus the register says the fix is blocked on, watch the cap fire, fix the seeding
   as the numbers direct (decision 6).
4. **Execution** — solo (the 43rd consecutive put-and-declined on delegation),
   same-session serial closes, on Fable 5 with the deviation recorded per block.

Re-derived at the gate, against `14bf77d` (tree clean, `ahead 2` — `P9-A`'s RC-4
verdict and `DEF-55`'s registration, riding out with `P9-B`'s close):

- `board.ps1 -Check` → PASS, 79 rows. No OPEN ledger entries. Allowlist section empty.
- The `FastAPI(...)` constructor at `backend/app/main.py:77-82` still sets none of
  `docs_url` / `redoc_url` / `openapi_url` (re-confirming `0064`'s finding).
- Walking `app.routes` live (`.venv` python, `backend.app.main:app`): 27 routes — 20
  `APIRoute`s carrying `verify_bearer_token` via `dependant.dependencies`, and **seven
  open entries**: `/`, `/health`, `/ui` (route), `/ui` (mount), `/openapi.json`,
  `/docs`, `/docs/oauth2-redirect`, `/redoc`. That last is one more than any record
  names — decision 3.

## Decision 1 — three rows, in rising order of weight

**Decision.** `P9-B` (lane `L4`): enumerate and pin the unauthenticated surface,
closing `DEF-49`. `P9-C` (lane `L1`): make the apply round-trip byte-faithful, closing
`DEF-47`, under its own record (`0072`, authored with that block's brief). `P9-D`
(lane `L2`): build the over-200-container corpus, measure the seed cap firing, fix the
seeding, closing `DEF-50`. `P9-B` ships with its brief; `P9-C` and `P9-D` are created
`spec:-` and take their briefs at their turn, in this session, at the operator's
election above.

**Reason.** Smallest and safest first: `P9-B` changes no behaviour, so it cannot
destabilise the two blocks behind it; `P9-C` is small but sits on a safety-critical
surface and owes a record; `P9-D` is the largest and ends with the only genuinely open
design question, which the measurement is for. Rows are created now, not one-by-one,
so that if this session dies the board itself carries the plan.

## Decision 2 — the generated URLs stay reachable, and it is now a choice

**Decision.** `GET /docs`, `GET /redoc`, `GET /openapi.json` and `GET
/docs/oauth2-redirect` remain reachable without a token. No constructor argument
changes. What `0064` decision 3 could only call *"a cause, not a justification"* — an
inherited FastAPI default nobody chose — is converted by this record into a decision
somebody took, at an operator gate, with reasons.

**Reason.** The exposure argument `0064` measured stands: the server binds
`127.0.0.1`, the three URLs carry no project source, no customer data and no token,
and the schema they publish is committed in this repository as
`contracts/openapi.json`. Against that near-nil exposure, `/docs` has real value on a
local engineering tool. Disabling was offered at the gate (one verified-harmless line)
and declined. What made the open state a defect was never the reachability — it was
that no record chose it and no test bounded it. This record chooses it; `P9-B`'s pin
bounds it.

## Decision 3 — the surface is eight entries, not seven: `/docs/oauth2-redirect`

**Decision.** The route-table walk found `GET /docs/oauth2-redirect` — FastAPI's
default Swagger OAuth2 redirect helper, generated alongside `/docs` — answering
without a token. `0064` decision 1's table omits it; so does `README.md` §*About the
token*, which claims to state the surface *"in full"*. `README.md` is corrected by
`P9-B`. `0064` is frozen and not rewritten; this record is the correction's home,
exactly as `0064` decision 2 was for `0062` decision 6's shortfall.

**Reason.** The omission has the same mechanism `0064` decision 5 diagnosed in
`0028`'s pin, one level up: `P7R-C` probed the URLs it knew FastAPI generates and
measured each faithfully — a probe of known URLs is itself a sample, and cannot find
the URL nobody knew to probe. The route table is the enumeration; the walk found in
one pass what three documents and one live measurement missed. That the pin's own
authoring turned up a fourth URL before the test existed is the strongest evidence
yet that the enumerating form is the right pin.

## Decision 4 — the pin's design, fixed here so the executing block decides nothing

**Decision.** One new test file, `backend/tests/test_auth_surface.py`, named by
`P9-B`'s brief. Mechanism: import `app` from `backend.app.main` and
`verify_bearer_token` from `backend.app.auth`; walk `app.routes`; an `APIRoute` is
**protected** iff `verify_bearer_token` is among `d.call for d in
route.dependant.dependencies`. Three assertions, all load-bearing:

1. **Coverage** — every route is protected **or** its path appears in an explicit
   allowlist; the failure message names the uncovered path.
2. **No stale entry** — no allowlisted path is protected (an entry that stops being
   open must be removed, so the allowlist cannot rot into overstating the surface).
3. **No dead entry** — every allowlisted path exists in the route table (a deleted
   route must leave the allowlist, same reason, other direction).

The allowlist is grouped in source by `0064` decision 3's three reasons — the page
and its assets; liveness; the generated documentation family — one, two, and four
paths respectively (the `/ui` route and mount share one path; the redirect helper
is the fourth of the documentation family). Red first: the
test is run once with `/docs/oauth2-redirect` deliberately absent and must fail
naming it, captured in evidence, before the full allowlist goes in.

**Reason.** Each assertion kills one observed failure mode: assertion 1 is `0064`
decision 5's fix (growth fails loudly); assertions 2 and 3 keep the allowlist honest
in both directions, because a pin that can silently overstate or understate the
surface reproduces the documentation drift this defect *is*. The red-first run
proves the test can fail — the `P8R-F` lesson, and the reason the fourth URL is the
deliberately-omitted entry: the red case is then the exact historical failure.

## Decision 5 — `DEF-47` is owned: the worth question is answered by the directive

**Decision.** `DEF-47` (apply drops the trailing newline inside `<Implementation>`
CDATA) is row `P9-C`, lane `L1`, `backend/app/parsers/serializer_twincat.py` being
the expected seat of the fix. The fix's design — and the answer to whether TwinCAT's
own tolerance even matters when the product's promise is byte-faithfulness — is
`0072`'s job, authored with `P9-C`'s brief, because the apply/serialisation gate is
`run-block` §5 safety-critical and pre-settling it by record is what §5 demands.

**Reason.** `0058` decision 8 parked this defect because *"promoting it would mean
building a fix to a frozen surface without being able to state what the fix is
worth."* The operator's directive states the worth: a fully complete v1. The product's
headline guarantee is a lossless write; a round-trip one byte short of TwinCAT's own
serialised form is the headline guarantee with an asterisk, and removing the asterisk
is what completing v1 means for this surface. Whether TwinCAT *minds* remains
unestablished (no installation available) and `0072` must not claim otherwise — the
fix is justified by the product's own bar, not by TwinCAT's.

## Decision 6 — `DEF-50` is owned: the corpus is authorised, the fix is gated on the numbers

**Decision.** `DEF-50` is row `P9-D`, lane `L2`. The block: (a) build a synthetic
corpus of **at least 250 containers** (comfortably past the 200 cap; generator
committed, corpus generated at measure time, not committed); (b) re-run `P8-C`
section 10's blocked measurement — seed count, returned node count, `truncated`
flags, and wall-clock at the cap and past it; (c) fix the seeding as the numbers
direct. The fix may be decided in-block **only within `V1_SLICE_MASTER_PLAN.md`
§6.4's bar**: reversible, no public contract, landing in `backend/app/ui/**` (lane
`L2`), pinned by a named test. Raising `MAX_QUERY_LIMIT`, touching any
`backend/app/graph/**` constant, or changing the query envelope is **outside** that
bar and halts for its own record. `0066` decision 6's sentence stands: this record
does not authorise `limit: 5000` — it authorises the measurement that decides.

**Reason.** The register's own analysis: the right fix (a bigger seed, a paged tree,
a different view) is unknowable without watching the cap actually fire, and the
measurement has been `BLOCKED:` since `P8-C` for want of a corpus no row was
authorised to build. Measure-then-fix in one block was the operator's choice at the
gate over splitting or accepting the cap. The corpus is generated rather than
committed because 250 XML files exist to make two numbers move, not to be a fixture
the suite depends on — `P8-D`'s corpus questions stay where `0066` left them.

## Decision 7 — what closes what

`P9-B`'s closing commit appends `DEF-49`'s register closure (last `Status:`
**closed**), citing this record and the block. `P9-C`'s does the same for `DEF-47`
citing `0072`; `P9-D`'s for `DEF-50` citing this record and its measurement. After
the three closes the register's open set is `DEF-37` and `DEF-55`, both
close-tooling — at which point *"fix the product defects"* is discharged and the
completion question returns to the operator with the strongest remaining argument
against it gone.
