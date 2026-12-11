# 0075 — `P9-G` splits into four rows; the six user-facing gaps and how each is fixed; `backend/app/routes/**`, `errors.py`, `apply.py` and `context/**` get lanes

- **Block:** `P9-F`'s close gate, 2026-08-20, derived at `6c5a66e` (the board stood at
  **69 done / 15 cut / 3 todo**, `board.ps1 -Check` `PASS: 87 rows`, tree clean and
  `ahead 1` — `6c5a66e` being `P9-F`'s own RC-4 verdict commit). Written under `0074`
  decision 2, which owes `P9-G`'s scope to the session that closes `P9-F`.
- **Model:** Opus 5. §11.2 routes lane `L4` to Sonnet and PLAN work to the model of the
  lane being planned; Opus exceeds that minimum, the safe direction. Put at the gate with
  the cost stated and chosen there.
- **Helper agents:** none. Put at this session's gate and declined, the **46th**
  consecutive time. Ultracode was ON and does not override it.
- **Supersedes / amends:** amends `0074` decision 1's four-row shape — `P9-G` becomes
  four rows, on `0074` decision 2's own terms (see decision 1). Amends the
  envelope-freeze pin on `/settings` (decision 3) and `V1_SLICE_MASTER_PLAN.md` §4.1's
  lane table (decision 7). `P9-I`'s row is edited to author record **`0076`**, this
  number being taken.
- **Related:** `0074` (the completion sequence and the audit that produced this scope);
  `0041` (where a page setting lives); `0038` decision 4 (data-directory retention, still
  deferred, and decision 2's reason for retiring `/settings` rather than building it);
  `0030` (the `/context/preview` read boundary, which decision 4 must not re-implement);
  `0027` decision 6 (the `422` envelope's `detail`, which decision 5 narrows);
  `0024` Q3 (which named the warnings sink and not the tap — decision 6);
  `0046` decision 3 (the precedent for a path laned nowhere being fixed by a record,
  not in flight).

## Context

`P9-F` audited all 37 candidates and produced, as its exit criterion, a classified list
of **fifteen** live product-facing gaps with each one's lane and frozen-surface status
(`ev:m2-p9f-candidate-audit.txt`@`42431c9a`, section 9). `0074`'s row for `P9-G` had
named seven; the audit confirmed all seven and found eight more.

The operator's answer at this gate, asked how much `P9-G` should take on: **everything
that actively misleads a user** — six of the fifteen. Not chosen: the three cosmetic
page gaps, the two inside the frozen C# app, the two proof-and-tooling gaps, and the two
that no user can reach.

The six, in the operator's own framing:

| # in the audit | The gap, as a user meets it |
|---|---|
| 5 | A settings address that accepts settings and silently discards them |
| 7 | An error that hands the user a web link an offline tool cannot open |
| 14 | No way to see the code before it is sent to a model — only a count |
| 16 | A demo job that fakes progress instead of running through the real engine |
| 22 | Two things both called *"project"*; picking the obvious one succeeds, then never works |
| 31 + 38 | Warnings the ingest writes to disk that nothing ever reads back |

## Decision 1 — `P9-G` becomes four rows, and that is `0074` decision 2 speaking, not a new plan

`0074` decision 1 created `P9-G` as one row. `0074` decision 2 then said, in terms, that
its lane *"is set when the brief is written: the audit labels each gap's lane, and a fix
list mixing an `L1` graph change, an `L2` colour and a frozen-contract question **cannot
be scheduled as one row**."*

The chosen scope mixes three lanes and six frozen-surface decisions. So the sentence
fires, and `P9-G` splits. Each row is **one lane and one coherent surface**, on the
`P3-B`/`P3-B2` and `P3-C`/`P3-C2` precedent — the original row is narrowed and siblings
are added; **no row is cut and no `dep:` breaks**:

| Row | Lane | Gaps | Why these together |
|---|---|---|---|
| `P9-G` | `L1` | 22 | The graph/apply seam. Strictly serial, one writer |
| `P9-G2` | `L1` | 38, 31 | Same lane, and 31 is only reachable by a user once 38 exists |
| `P9-G3` | `L5` (new, decision 7) | 5, 16, 7 | The HTTP edge. Three small changes, every fork pre-settled below |
| `P9-G4` | `L2` + `L3` | 14 | The page and the context route |

`P9-G3` carries three gaps and that is deliberate, against `0074` decision 1's general
objection to bundling. The objection was that *one halt anywhere strands the rest*; it
applies to a bundle holding **undecided** questions. Every fork in `P9-G3` is settled in
decisions 2, 3 and 5 below, at an operator gate, so the executing session decides nothing
in flight — the `0070`/`0071`/`0073` shape. This is the same reasoning `0071` used to put
both `DEF-49` bullets in one row.

`P9-H`'s `dep:` becomes `P9-G,P9-G2,P9-G3,P9-G4`. The board supports a comma-separated
list and eight rows already use one; verified against `board.ps1:216-221` rather than
assumed.

## Decision 2 — `/settings` is **retired**, not built

`backend/app/routes/settings.py` is seventeen lines: the getter returns
`{"api_version": ..., "settings": {}}` and the setter echoes its argument back. The page
has never called it; `0041` deliberately keeps page settings in browser storage, and
`app.js:100` says so in a comment.

**Retire it.** The route is deleted, and its declaration is removed from
`contracts/openapi.json`.

Building it was the alternative and was declined at the gate for two reasons that are
recorded so this is not re-litigated. First, a real `/settings` would create a **third**
answer to *"where does a page setting live"* — browser-tab, browser-permanent, and now
disk — which is precisely the confusion candidate #12 already warns about, and it would
need the reconciliation that candidate asks for before it could be coherent. Second, a
settings store on disk is a new producer under `AUTOMATIONAI_DATA_DIR` with no cleanup
rule, and `0038` decision 4 defers exactly that rule, explicitly, at the operator's own
Q4 answer. Retiring removes an untruth without inventing a new place for user data.

**What retiring costs, derived at `P9-F` and stated here so no session discovers it
mid-block.** `/settings` has no *product* caller but it has six *test* callers, and one
of them is a frozen-envelope pin:

- `backend/tests/test_ipc_auth.py` uses `GET`/`POST /settings` as its protected-route
  stand-in at `:18`, `:31`, `:44`, `:59`, `:74` and `:87` — six of its seven tests.
  **They are re-pointed at another protected route, not deleted.** Any route carrying
  `verify_bearer_token` serves; the tests are about the token, not about `/settings`.
  Re-pointing a test at an equivalent subject is not weakening it. **Deleting one of
  those six, or dropping an assertion limb to make the move easy, is.**
- `backend/tests/test_contracts.py:225-246` — two tests pinning `/settings`'s response
  shape. These **are** deleted, because their subject is deliberately removed by this
  record. That is the one legitimate reason to delete a test and the record is the
  authority for it.
- `backend/tests/test_envelope_freeze.py:363-404` — the *"Decision 6 — `/settings` is
  pinned against its declared inline schema"* section. **This record amends that pin**:
  a pin on a route that no longer exists cannot be honoured, and removing the route is
  the decision, not a workaround for a failing test. The section is removed with the
  route, in the same commit, and the commit message says so.
- `app.js:100` and `:2180` carry comments naming the route. They are corrected.

**Halt line:** if re-pointing any of the six `test_ipc_auth.py` tests cannot be done
without weakening it, the block halts and this decision returns to the operator. The
never-weaken-a-gate rule outranks this record.

## Decision 3 — `/jobs/dummy` is **made real**, not retired

This reverses the answer first given at the gate, and the reversal is recorded because
the reason matters more than the outcome: **the option was put with an understated
cost, and the operator was told so and asked again.** The stated cost of retiring was
*"loses a free way to exercise the progress-and-cancel UI"*. The real cost, traced at
`P9-F`, is four test modules standing on the route:

- `backend/tests/test_jobs.py:126-150` — submit-and-cancel, twice.
- `backend/tests/test_contracts.py:82-87` — the `Job` envelope validated against
  `Job.schema.json` through a *real submitted job*.
- `backend/tests/test_generate_route.py:515-520` — that a **non-generate** job asked for
  a generate result behaves correctly. The dummy route is the only cheap way to make a
  foreign job.
- `backend/tests/test_ingest_route.py:6` and `:410` — comments recording that the
  `202`/`Job` envelope was proven at `/jobs/dummy` and not on the route that does the work.

Retiring would put a cancellation test, an envelope-conformance test and a
foreign-job test into the blast radius at once, with no guarantee a rebuilt cancellation
test is reliably cancellable against a real job — and this repository forbids settling
for a weaker test.

So: **`/jobs/dummy` keeps its path and its declared envelope, and stops pretending.** It
is submitted through the same executor path every other job uses, instead of
`routes/jobs.py:50`'s bare `asyncio.create_task(simulate_dummy_job(job.id))`. The
dishonesty the operator objected to — a route that behaves unlike every other — is what
is removed. Every existing test keeps its subject and none is rebuilt.

**Not decided here:** whether a demonstration route belongs in a shipped product at all.
That is a product question, it is not what makes this gap *misleading*, and it can be
taken any time without a code change.

## Decision 4 — the user sees the exact text, through a **new read-only address**

`/context/preview` has had a caller since `P8R-D` (`app.js:1666`), and what it displays
is accounting: *"9 of 14 selected units fit"*, tokens against budget. The engineer never
sees the code. The reason is structural, not an oversight: `ContextBundle` is
`extra="forbid"` with `additionalProperties: false` **at both levels**
(`budget.py:158-182`, `:185-199`), so the text cannot cross that envelope at all.

Three options were put. **A new read-only address that returns the exact text** is
chosen. The other two are recorded with why they lose:

- *Widening the existing preview* would unseal an envelope that `0026` sealed on purpose.
  A deliberate guarantee is not a convenient place to put a new field.
- *Showing it from what the page already knows* was the cheapest and is the most
  dangerous. The page knows which units it selected; it does not know what the budget
  admitted. The two agree today and would drift silently, and **a display that lies is
  worse than one that says nothing** — the same failure shape as `DEF-34`, where the
  preview understated every send by a whole section and answered plausibly while doing it.

**Binding constraints on the new address, so it is not re-litigated in flight.**
`0030` decision 1 governs what may cross out of `sources.py`, and `0033` decision 6
forbids re-implementing the assembly outside that module to get at the text —
re-implementing it would re-implement the containment guard. The new route therefore
calls the existing assembly path and returns what `0032` decision 3 already allows it to
hand back. It is **read-only**, it is **protected** like every other route (it returns
the user's proprietary code, so it is not allowlist material), and it takes its own
schema under `contracts/schemas/`. Adding a public surface is outside §6.4's in-flight
bar by that section's own terms, which is why it is decided here.

## Decision 5 — the `422` envelope's `detail` is stripped of pydantic's `url` key

`errors.py:82` places `jsonable_encoder(exc.errors())` on the envelope. `0027` decision 6
put it there deliberately and that reasoning stands: the detail describes the caller's own
request body, so it leaks nothing the sender did not send. **This record narrows it, and
does not reverse it.** Pydantic v2 adds a `url` key to every error —
`https://errors.pydantic.dev/2.6/v/less_than_equal` in the capture at
`ev:p3b-readback.txt:151` — and an offline-first tool handing the operator a link it
cannot open is a wrong note in the one place the product is already apologising.

The key is removed from each error before the detail reaches the envelope. Everything
else in the detail is unchanged.

This is a change to the **output shape of a safety-critical handler** (`run-block` §5),
which is why it is here and not an in-flight edit. Two things the executing session may
not do: it may not withhold the rest of the detail, which would undo `0027` decision 6;
and it may not filter by matching on the URL's text, which would break silently the day
pydantic changes the domain — remove the key by name.

## Decision 6 — ingest warnings get a reader, and the wrong-cause message is fixed after it

`P8R-A` closed `DEF-51` by giving `GraphStore.append_warnings` its first product caller
(`project_walk.py:200`), so the warnings now persist. Nothing reads them back:
`store.py` has one `INSERT` at `:702`, two `DELETE`s at `:768` and `:873`, and **no
`SELECT`** — proven at `P9-F` by an exhaustive listing of all fourteen references plus a
targeted absence check. `0024` Q3 named the sink; nothing ever named the tap.

Two changes, in this order, in one row:

1. **A reader on `GraphStore`** — internal, lane `L1`, and the row's brief must name the
   identifier, because `run-block` §5's guard requires the current block's brief to name
   any new public method on the graph store by name.
2. **A new read-only address** that returns **what the ingest found for a project**:
   its warnings, **and the PLC project names the parser stamped**. `IngestSummary` is
   deliberately *"not a wire type and not persisted"* (`project_walk.py:66`) and turning
   it into one would make a helper into a public contract, a bigger change than adding a
   route — and `routes/ingest.py:90` returns only `summary.project_dir` today, so the
   stamped names reach the user by no path at all.

   **The stamped-names half belongs to this address and not to `P9-G`, and the reason is
   recorded so neither row drops it.** The operator's answer on candidate 22 had two
   limbs: refuse the bad value loudly, *and* have the ingest report tell you the stamped
   names it found. The first limb is `P9-G`'s refusal message and needs no new surface.
   The second limb needs somewhere to be reported, and this address is that place —
   one address answering *"what did the ingest make of my project"*, rather than two
   addresses added in two rows for two halves of the same question. `P9-G`'s brief cites
   this paragraph so the limb is visibly owned rather than silently lost.

**Then, and only then, candidate 31.** `unwrap` checks well-formedness with
`ET.fromstring(raw)` on the raw bytes (`twincat_unwrap.py:228`), so a container whose XML
declaration disagrees with its bytes takes `WARN_XML_MALFORMED` — which names the wrong
cause: the file is not broken, its declared encoding and its bytes disagree. The
behaviour is defensible and is **not changed**; the *message* is. It is sequenced second
because until a reader exists no user can read the message, so fixing it first would be
fixing something nobody could see.

## Decision 7 — five paths get lanes, and a fifth lane exists

`V1_SLICE_MASTER_PLAN.md` §4.1 lanes four things. It lanes **nothing** for
`backend/app/routes/**` other than `ingest.py`, `generate.py` and `context.py`, nor for
`errors.py`, `apply.py` or `backend/app/context/**` — derived at `P9-F`, and four of the
six gaps in this record live in those paths. This is the same omission `0046` decision 3
recorded for `parsers/**`, laned nowhere until `P4-C2` added a row, and it is fixed the
same way: **by a record, not by a session inventing one mid-block.**

Three assignments, each on the coupling that already exists:

- **`backend/app/context/**` → `L3`.** `routes/context.py` is already `L3` and `0030`'s
  read boundary couples the two; splitting them across lanes would put one writer on the
  route and another on the module it serves.
- **`backend/app/apply.py` → `L1`.** It reads the graph store and drives the serializer,
  both `L1`, and it is the apply gate. It is `L1` for the same reason `parsers/**` is:
  a second writer here corrupts the same seam.
- **`backend/app/routes/**` (everything not already claimed), `backend/app/errors.py`
  and `backend/app/models/**` → a new lane, `L5 — API edge`, parallel with all.**

`L5` is a new lane letter rather than a second `L1`-style row because these modules carry
**no serialisation requirement**: they are independent of each other and of the graph
seam, exactly as `L2` and `L3` are. Giving them `L1` would impose strict seriality that
nothing needs and would make the schedule slower for no safety gained. Giving them `L3`
would say the LLM lane owns the settings route, which is false.

§4.1 gains the row in this record's own commit, so the table and the decision land
together.

## Decision 8 — what is deliberately left out of `P9-G`, and what the completion record owes

Nine of the fifteen gaps are not in scope. `P9-I`'s record — now **`0076`** — must name
them, because a completion claim over an unstated list is the failure this whole sequence
exists to avoid:

- **Three cosmetic page gaps** (12, 13, 33): two settings in different browser storages,
  the diagram hiding the tree, node kinds sharing an undocumented colour. Lane `L2`, no
  contract, no user gets stuck.
- **Two inside `frontend/**`** (8, 18): the bare-`"python"` launch fallback, and the
  packaged app being unable to configure a provider because `BackendSupervisor.cs:102-105`
  forwards four `AUTOMATIONAI_*` variables and neither the context budget nor the five
  `AUTOMATIONAI_LLM_*` names. **These are real and cannot be taken while `frontend/**` is
  frozen**, which is an operator decision and not a scoping one. `0069` already recorded
  that gap 18 makes one of `P8R-B`'s priced options inert in the packaged product.
- **One proof gap** (21): the interlock paragraph of `generate_st.md:115` has never been
  exercised against a real model. `0044`'s optional item 3, still undone.
- **One that adds a public surface for a convenience** (34): the provider is told
  `total_cost_usd` on every request and discards it (`provider.py:501-507`).
- **Two the tooling candidates** (36, 37), already declined at `0074` decision 7.

## Not decided here

- **Whether a demonstration route belongs in a shipped product.** Decision 3.
- **The reconciliation of the three page-setting storages.** Candidate 12; `0041`'s
  Consequences already record the split, and retiring `/settings` (decision 2) removes
  the third framing rather than settling the other two.
- **Any retention rule for `AUTOMATIONAI_DATA_DIR`.** `0038` decision 4 still defers it,
  and decision 2 above is written so as not to add a producer that would need one.
- **Whether `frontend/**` unfreezes.** Decision 8. Gaps 8 and 18 wait on it.
- **Criteria 3 and 7's disposition.** `0074` decision 5; `P9-I` owns it and `0076` states it.
- **The exact identifier of the new `GraphStore` reader.** Decision 6; `run-block` §5
  requires the executing row's own brief to name it, so `P9-G2`'s brief does.
