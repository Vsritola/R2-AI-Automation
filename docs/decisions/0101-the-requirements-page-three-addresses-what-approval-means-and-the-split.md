# 0101 — The requirements page: three addresses, what approval means once a click can do it, and the split

- **Status:** Accepted
- **Date:** 2026-08-25
- **Decided by:** the operator, 2026-08-25, at the `P13-H` authoring gate — opened
  immediately after `P13-J` closed at `9b5075d`, with the board at `PASS: 115 rows`, the
  tree clean, the ledger at zero `OPEN` entries and **twenty-seven** LOCAL-ONLY commits
  unpushed under `0095`. Four questions put in one block; **all four answered on the
  recommended option**. That has happened before — `0076`'s four-question gate is the
  recorded instance — and no running tally is asserted here, because tallies in this
  repository have repeatedly disagreed with their own enumerations. **Every answer is
  binding** (`0080` decision 3); the executing session transcribes them and does not
  re-put them.
- **Block:** the gate itself is not a block. It authors one brief —
  `docs/plans/v2/P13-H.md` (L2) — which executes in its own fresh context per
  `run-block` §1.3 as `0085` decision 2 amends it, and it creates one new row,
  `P13-H2`, deliberately `spec:-` under decision 6 below.
- **Model:** Opus 5, the `0080` decision 5 default, for the gate. **`P13-H` is routed to
  Opus 5 as well** — decision 4 examines whether the approval gate is safety-critical
  under `run-block` §5 and finds it is not on that list, so the frontier floor that bound
  `P13-E`, `P13-F` and `P13-G` does not bind here. No escalation was reached; no two-fix
  budget was spent.
- **Helper agents:** none, and **the question was not put** — this session's own
  instructions forbid the Agent and Workflow tools unless the operator asks for them,
  which settles it before the streak does. That was said to the operator in the gate
  message and was not overridden. On `0063`'s precedent this is therefore **not** a
  decline and the run recorded at fifty-six by `0096` and continued by `0097` **does not
  increment**. Every fact sweep in this record was run by the gate session itself.
- **Supersedes / amends:**
  - **Answers `0094` decision 2, which deferred the requirements address to this block by
    name:** *"`P13-H` is where the address gets designed and taken, under its own record.
    This record does not pre-empt its shape."* Decision 3 takes it, and **diverges from
    the shape `0094` sketched** — `GET /requirements`, not `GET /requirements/{id}`.
  - **Answers `0094` decision 3's forward promise** — *"What `P13-H` inherits is a
    replacement, not a retrofit. The page replaces the text editor."* Decision 4 says what
    survives that replacement and what does not.
  - **Opens the frozen HTTP envelope a second time at 2.0.0**, under `0081` decision 4's
    growth clause (*"only when a block needs each piece"*), for the first time since
    `P13-A`. Decision 3 carries the shape; the brief carries the schema diff and moves
    `test_envelope_freeze.py` in the same change, as `0081` decision 4 requires.
  - **Splits `P13-H`** into `P13-H` and a new row `P13-H2`, on `0033` decision 3's
    precedent that a split is created **by record**. `P13-L`'s `dep:` is re-pointed in the
    same change. Decision 6.
  - **Amends nothing frozen beyond that.** `API_VERSION` does not move; no decision record
    is reversed; `0097`'s loop is called and not edited.
  - **Does not touch `0038` decision 4's deferral.** Decision 8 shows why: this block adds
    no accumulating producer, so `0087` decision 7's halt-grade rule is not reached and the
    count stays at five.

## Context — what the gate found before it asked anything

Re-derived first-hand at `9b5075d`, not taken from any brief's assertion:

1. **Nothing in the product can write a requirements file, and that means 2.0.0's
   headline chain cannot run on an installed copy at all.** This is the gate's first
   finding and it reshaped the block. `backend/app/requirements/review.py:82` puts the
   approved set at `resolve_data_dir() / "requirements.json"`. The only function that
   writes it is `draft_requirements` (`extract.py:143`, which calls `write_draft` at
   `:159`), and `draft_requirements` **has no caller anywhere in the product** — a
   repository-wide sweep finds it in `backend/app/requirements/__init__.py`'s export list,
   in `backend/tests/test_requirements.py`, and in one **comment** at
   `backend/eval/extraction.py:72` that says the harness deliberately does not call it
   *"because it writes to the product's fixed-key store under `AUTOMATIONAI_DATA_DIR` and
   this harness writes only where the caller pointed it."* The harness writes its own
   per-fixture `requirements_path(directory)` instead (`backend/eval/verification.py:353`).
   So on a fresh install `load_approved()` raises `RequirementsNotFoundError`, `/verify`
   refuses with `ERR_VERIFY_REQUIREMENTS_NOT_FOUND` (`routes/verify.py:340`), and `0097`'s
   repair loop terminates `aborted` before its first iteration. **`0081` decision 5's
   acceptance criterion 1 — *"free text → requirements → generation → schema-valid
   `VerificationReport` → repair iterations → apply gate"*, on the installed product — has
   no path for its first arrow**, and `backend/eval` is not in the PyInstaller bundle
   (`installer/build_backend.py:88` adds `backend/app/ui` and `backend/prompts` as data;
   `backend.eval` is imported by nothing the entrypoint reaches), so the developer CLI is
   not a fallback a customer has.
2. **The page has never called `/verify`, and never calls the repair trace.** `app.js`
   holds five route constants — `/context/preview`, `/context/text`, `/config/llm`,
   `/generate`, and the three templated `/generate/{job_id}/…` paths. There is no
   `/verify` fetch and no `/requirements` fetch. `read_trace` (`repair/store.py:77`) has
   **no product caller**: `write_trace` is called from `routes/generate.py:577`, and
   `read_trace` appears only in `backend/tests/test_repair.py`. That is the gap `0097`
   named — *"the trace has no fetch address yet … that is `P13-H`'s to add"*.
3. **The frozen envelope is 23 paths, 25 operations, 27 schemas**, and one of those schemas is
   **registered but unconsumed**: `Requirement.schema.json` is entered in
   `components.schemas` and **nothing points at `#/components/schemas/Requirement`** — no
   path body, no other schema. There is no schema at all for the *document* that holds a
   set. (The naive substring count answers **one** here, and that one hit is the components
   entry pointing at the file rather than a consumer pointing at the schema. The first
   draft of this record read that count as a consumer and said the schema was *referenced by
   nothing* without distinguishing the two; it is corrected here rather than left, because
   the distinction is exactly what makes decision 3 a growth of the declared surface rather
   than an addition beside it.)
4. **The served page is five numbered sections** — Connect, Ingest a project, Browse the
   code, Ask for a change, Review and apply — at `index.html:718`, `:734`, `:759`, `:822`
   and `:997`. Section 4 holds the free-text request and the Generate button
   (`startGenerate`, `app.js:1771`).
5. **The `ERROR_HELP` census is pinned at 46** (`backend/tests/test_ui_generate.py:156`),
   and `0042` decision 2 makes every code the backend can emit owe a sentence in that
   table. `test_auth_surface.py` enumerates every route and asserts each is protected or
   allowlisted, so a new router is covered by an existing test rather than by a new one.
6. **Five accumulating producers write under `AUTOMATIONAI_DATA_DIR`** (`PROGRESS.md`:1014,
   moved 4 → 5 at `P13-G` by `0097` decision 5). `requirements.json` is **not** among them
   and is not one: `review.py`'s module docstring states the property in terms — *"One
   fixed-key, self-overwriting file … rewritten in place and never accumulates, exactly as
   `config_store.py` is and for exactly the same reason."*
7. **Four agent system prompts exist** — `generate_st.md`, `requirements.md`,
   `verify_st.md`, `repair_st.md`. This block adds none; it calls the extractor that
   `requirements.md` already drives.
8. **`main.py` registers four tasks** (`:52`, `:67`, `:81`, `:102`) — ingest, generate, the
   dummy demonstration job, and verify — and mounts **fourteen** routers, **thirteen**
   of them behind `protected_dependency` (`health` is the one that is not).

## Decision 1 — the gate's four answers, transcribed and binding

Put as four questions in one block, each with its options and consequences traced before
being offered — the standing rule that an understated con produces a reversal. Answered,
in the order put:

| Question | Answer |
|---|---|
| Nothing in the product can produce the first draft of a requirements list. Should `P13-H` add a way to make one? | **Page asks the model to draft them** |
| Three features in one row — one block or split? | **Split into two rows** |
| How should this block prove the page works? | **Drive the real page + one live run** |
| Author and stop, or author and execute here? | **Write the brief, then stop** |

The executing session does **not** re-put these. Its own gate covers what never carries —
helper agents and model — and nothing else.

## Decision 2 — `P13-H` closes the producer gap, and that is why the block exists

The first answer is not a scope enlargement; it is the repair of context fact 1. Without a
product path that writes a draft, `P13-H` would ship an editor for a file no installation
can contain, `P13-L` would have to drill 2.0.0's acceptance through a CLI that is not in
the bundle, and the product would ship a checking loop that can never once succeed.

**The two rejected options are recorded with what each would have cost**, because they are
the ones a later session will think of first:

- *Page edits an existing file only; the draft comes from the developer CLI.* Rejected on
  context fact 1's second half — `backend/eval` is not bundled, so a customer's installed
  copy has no CLI to run. The chain would remain unreachable in the field while passing
  every test in CI, which is the shape `0077` decision 2 records as the worst kind of
  green.
- *A person types the requirements by hand on the page.* Rejected as the weakest of the
  three rather than as wrong: it needs the same two addresses decision 3 takes anyway, so
  it saves only the extract address, and it converts the product's one automated claim
  about requirements into typing. It is, however, **exactly what the page degrades to when
  no provider is configured**, and decision 3's shape preserves that — `POST /requirements`
  accepts a document a human composed as readily as one the model drafted, and the page's
  editor works with the provider absent.

## Decision 3 — three operations on two new paths, and the address `0094` sketched is not the address taken

`0081` decision 4's growth clause opens the envelope *"only when a block needs each
piece."* Three pieces are needed and each has a producer in this same block:

| Operation | Shape | Why the page needs it |
|---|---|---|
| `POST /requirements/extract` | `202` + `Job`, exactly as `POST /verify` does since `0087` decision 2 | Turn the engineer's free text into a drafted set. It makes a model call, so it goes through the executor and is polled with the loop the page already has |
| `GET /requirements` | `200` + `RequirementSet` | Read the stored document — draft or approved — to fill the editor |
| `POST /requirements` | `200` + `RequirementSet` | Replace the stored document with what the engineer edited, carrying its approval state |

**Two new contract schemas**: `RequirementSet.schema.json` (the document —
`approval`, `source`, `requirements[]`, `warnings[]`, mirroring
`backend/app/requirements/models.py`'s `RequirementSet`, and `$ref`-ing the
`Requirement.schema.json` that has sat unreferenced since the freeze) and
`RequirementsExtractRequest.schema.json` (the free text, and decision 5's `replace` flag).
The envelope moves **23 → 25 paths, 25 → 28 operations, 27 → 29 schemas**, and
`test_envelope_freeze.py` moves in the same change as `0081` decision 4 requires. The exact
counts are the executing session's to derive and assert, not to copy from here.

**`GET /requirements`, not `GET /requirements/{id}`.** `0094` decision 2 sketched the
latter and this record deliberately does not take it: the store is **one fixed-key
document**, not a collection, and a path parameter would be a lie the URL tells about the
machine behind it. The same reasoning `0035` decision 5 applied to error codes applies to
addresses — a different concept must not borrow a misdescribing name. If a later release
gives requirement sets identity, that is a new path and a new record, not a parameter this
one guessed at.

**`POST` for the save, not `PUT` or `PATCH`.** Not taste: `contracts/openapi.json` declares
`get` and `post` and nothing else across all 23 paths. A single `PUT` would make this the
only verb of its kind in the product.

**A separate `POST /requirements/approve` was considered and rejected.** It would let the
page approve a document the server had never been shown — approval of *something*, with no
guarantee it is the text the engineer read. Approval is a field of the document and travels
with it.

**The extraction task returns no `result_ref`.** `verify_task` returns one because a report
is per-job; a drafted set is not — it lands at the fixed key, and the page reads it with
`GET /requirements` once the job row reaches `succeeded`. The task signature already
permits it (`str | None`). **The honest limitation, recorded rather than discovered:** two
concurrent extraction jobs would race for one key. This is a single-operator loopback
product and the store has been fixed-key since `P13-E`; the brief states the limitation and
does not invent a locking scheme for it.

**`API_VERSION` stays `1.0.0`.** Not re-decided here — `0081` decision 4 already examined
the halt-grade question and recorded the answer for exactly this case: adding a path breaks
no existing caller. Nothing in the product or the page calls `/requirements` today, because
it does not exist.

## Decision 4 — what "approved" means once a click can do it

`0094` decision 3 wrote the property that this decision has to either keep or knowingly
break: *"Nothing in this module ever writes the word `approved`. Approval is a human edit
to a file on disk, which is what makes it mean anything."*

**It is kept, restated at the right level.** The property that mattered was never *"a text
editor was involved"* — it was ***no machine-written document is ever approved***. So:

- **`write_draft` is not touched.** It keeps refusing a document that claims approval, and
  it stays the only writer the **extractor** may call. A model reply can therefore never
  arrive approved, however the extraction was triggered.
- **A second writer is added** — the one `POST /requirements` calls — which accepts a
  document carrying either approval state. It is reachable only from the review route,
  which is reachable only from a human action on the page.
- **`load_approved`'s refusal is untouched**, and it stays the only way anything downstream
  reads the set. `routes/verify.py:344` and `repair/coordinator.py:66` keep the behaviour
  they have.

**The cost of this answer, stated rather than hidden:** approval becomes one click where it
was a deliberate edit to a JSON file, and a click is easier to make carelessly. Two things
bound that, and both are the brief's to implement: the approve control is a **separate
action from the save**, so approval is never a side effect of editing text; and the page
**shows the whole set as it will be stored** at the moment of approval, so what is approved
is what was read.

**Is this safety-critical under `run-block` §5?** Examined rather than assumed, because
getting it wrong in either direction is expensive. §5's list is interlock, auth/token, Job
Object, path guards, the apply/serialization gate, MCP exposure, and the untrusted-content
declaration in a system prompt. The approval gate is **on none of them**: it does not
decide what reaches a customer's source — that is the apply gate, untouched here and behind
its own confirmation — and this block authors no prompt. It is a **correctness** gate over
what the verifier is aimed at, and a bad approval produces a bad *report*, not a bad
*write*. So `P13-H` routes to Opus 5, the `0080` decision 5 default, and the frontier floor
that bound `P13-E`, `P13-F` and `P13-G` does not apply. **The path-containment question is
also examined and is empty**: no part of the requirements path is caller-supplied — it is
`resolve_data_dir()` plus a module constant — so there is no containment policy here to get
wrong, exactly as `P13-E` recorded.

## Decision 5 — extraction refuses to overwrite an approved set unless told twice

`RequirementsExtractRequest` carries a `replace` boolean, default `false`. With it false and
an **approved** document already stored, the job refuses before the model is called.

**This is not invented here; it is the guard the eval harness already has, moved into the
product.** `backend/eval/extraction.py:82` carries `approved_already()` with its reasoning
attached: the refusal is made *"before any call is spent, not after … a guard that only
fires there protects the operator's approval and not their money."* Both halves apply to a
person clicking a button on a page — an accidental re-draft costs a model call **and**
destroys a set they had read and accepted.

Refusing before the call is what makes the flag worth having; a flag checked after the reply
arrives would protect only the file.

## Decision 6 — the split: `P13-H` and `P13-H2`, and what the second row deliberately does not carry

The row named three features. It becomes two rows:

- **`P13-H` — the requirements list on the page.** Decision 3's three operations, the
  editor and approve control, and the page's ability to draft from the request text.
  `proof:ev:v2-p13h-requirements-page.txt`.
- **`P13-H2` — the report and the repair trace on the page.** The verification pane
  (`POST /verify`, poll, `GET /verify/{job_id}/result`, render the claims with their
  evidence spans), the repair-iteration pane, and the **one** new address the trace needs.
  `proof:ev:v2-p13h2-report-and-trace.txt`, `dep:P13-H`, lane `L2`.

**The seam is mechanical, not aesthetic.** The two halves share no data, no address, and no
part of the page: one writes a document the engineer authors, the other reads two documents
jobs produce. The measured case for splitting is the comparison the operator was shown —
`P13-F` shipped 5,144 insertions and `P13-G` 5,942, and **each did one thing**; the
unsplit row is three, plus a contract opening, plus a new page section.

**`P13-H`'s proof file is renamed** from `ev:v2-p13h-loop-page.txt`, which described the
unsplit row. No evidence file exists at either name, so no reverse-drift window opens
(`board.ps1 -Check` fires on a file existing for a row that is not `done`, and neither
does).

**`P13-L`'s `dep:` gains `P13-H2`** in the same change — the acceptance drill needs both
halves, and a dependency left pointing at `P13-H` alone would let it start against a page
with no report on it.

**`P13-H2` ships `spec:-` on purpose, and this record is what makes that deliberate rather
than overdue** — the distinction `0074` decision 2 drew when it created `P9-G` the same way.
Who owes the brief: **the session that closes `P13-H`**. What fact is missing, stated so a
later reader can check whether it has arrived: **until `P13-H` ships, no verification report
and no repair trace can exist on an installed product at all** (context fact 1), so a brief
written now would design a display for data nothing can produce — the producerless-surface
failure `0081` decision 4 forbids, one layer up from the addresses it forbids it for. The
brief also wants two things only `P13-H`'s execution can supply: the page conventions its
new section establishes, and whether the trace's address is best hung off the generation job
id (`0097` decision 1 puts the loop inside that job, so there is no other id it could be).

## Decision 7 — where the requirements live on the page, and why not a sixth section

**Inside section 4, "Ask for a change", above the Generate button.** The five numbered
sections do not move and nothing is renumbered.

**The reason is the loop's placement, not layout taste.** `0097` decision 1 puts the repair
loop **inside the generation job**, and the loop reads the approved set
(`repair/coordinator.py:66`). So an approved set must exist **before the Generate button is
pressed**, or a run with the loop switched on terminates `aborted` at once. A new section
placed *after* section 4 would read as a later step while having to be *acted on* earlier —
the page would teach the journey in the wrong order, and the first thing an engineer did
with the loop on would be the thing that silently disables it.

**This is a `run-block` §6.4 in-flight decision recorded rather than left to the executing
session**, on `0097` decision 7's precedent: it is reversible, it adds no public contract,
and the test that pins it is named in the brief. It is recorded because section placement is
the kind of thing three later blocks build on, and because `P13-H2` has to put a second pane
somewhere and should inherit a stated convention rather than infer one.

**The switch is surfaced here too** — `0097` decision 6a left `P13-H` the obligation, and
it costs no new surface to discharge: the page states, beside the Generate button, that the
repair loop is off unless `AUTOMATIONAI_REPAIR_ENABLED` is set, and names the variable. **A
read address for the flag was considered and rejected**: it would be a fourth operation
whose only content is a boolean, and `0081` decision 4's clause does not open the envelope
for a convenience.

## Decision 8 — no new accumulating producer, and no new agent prompt

Both stated because both are the kind of thing a reader assumes moved.

- **The producer count stays at five.** `0087` decision 7 makes a **new accumulating**
  producer halt-grade. `requirements.json` is fixed-key and self-overwriting (context fact
  6), so it is not one, and it is not new — `P13-E` created the store. This block gives it
  its first writer in the product and moves no counter. `PROGRESS.md`'s obligation is
  **not** edited, and an unchanged obligation line is an exit criterion so that the
  non-move is proved rather than asserted.
- **The prompt count stays at four.** This block calls `render_requirements_prompt`
  (`extract.py:51`) and authors nothing. `0031` decision 5's safety-critical rule is not
  reached, and `test_requirements.py`'s enumeration floor stays where `P13-G` left it.

## Decision 9 — live calls: **4 extraction runs, hard ceiling 12 model calls**

`0044` decision 1's terms are **re-adopted verbatim** and bind the executing session — set
no `AUTOMATIONAI_LLM_*` variable at all; capture what leaves before it leaves; send nothing
but the block's own synthetic text; record every reply.

**The arithmetic, stated so nobody reconstructs it.** One extraction is **one agent call**.
`STRUCTURED_MAX_ATTEMPTS` is 3, so one run's worst case is **3 model calls**, and
4 × 3 = **12**.

**12 is a ceiling on the authorisation and not a target** — `P13-F` was authorised 72 and
spent 25, `P13-G` 96. A re-run of a failed attempt is a new call and counts. If the ceiling
is reached the block **halts** and records what it bought; it does not ask for more
mid-session.

**What the live calls are for, and what they are not.** They are for the operator's answer
to question 3: one genuine end-to-end run of *free text typed on the page → a drafted set →
edited → approved*, which is the arrow context fact 1 says has never once run. They are
**not** for measuring extraction quality — that is not this block's question and no number
about it is a gate here.

## Decision 10 — the drill is real, `OBSERVED:` is not conferred, and that is the stronger form

The operator chose to drive the real page. `run-block` §6 would let this brief mark the
block UI-observed and permit hand-written `OBSERVED:` lines. **It does not**, on `0074`
decision 4's precedent and for that record's reason: **the browser tooling in this
environment cannot export a screenshot**, and a designation whose central artifact cannot be
produced yields `OBSERVED:` lines with nothing behind them — precisely the non-conforming
shape §6 exists to prevent.

So every claim about the drill is backed by an artifact that **can** be exported, and the
evidence enumerates each by filename and SHA-256 (`0060`: digest the **stored blob** for
anything tracked, `git show <ref>:<path> | sha256sum`, and **stage before digesting**; an
untracked artifact keeps its on-disk digest and the record **says it is untracked**):

- the backend log for the session, filtered from the launch line onward — **not** a bare
  `grep -c` over the file, which counts earlier days' entries and has misled before;
- the browser's own network log, which is how a page interaction is cited — **never** the
  click itself;
- a readback of the job row the extraction created, and of the stored
  `requirements.json` before and after approval;
- the assembled prompt, captured before the call under decision 9.

**The drill is against the served page on a locally-run backend, not the installed
product.** The row says *the served page*, and the installed-product drill is `P13-L`'s
under `0081` decision 5. The evidence **says so plainly**, because the gap between those two
is exactly what `DEF-43`, `DEF-44`, `DEF-45` and `DEF-46` were each made of — *a check that
does not execute the artifact proves nothing about it* — and a reader must not be able to
mistake one for the other.

## Consequences

- The frozen envelope opens for the second time at 2.0.0, and for the first time gains
  paths that are **not** about verification.
- `PROGRESS.md` gains one row (`P13-H2`), one `dep:` edit (`P13-L`), one `spec:` fill and
  one `proof:` rename (`P13-H`). Board goes 115 → 116 rows.
- The `ERROR_HELP` census moves off 46 for the first time since `P13-F`. How far is derived
  by the executing session from the codes it actually coins, not predicted here — `0042`
  decision 2's obligation is what binds, and `test_ui_generate.py`'s pin is **amended, not
  weakened**, in the same change that coins them.
- `main.py` registers a **fifth** task. That file has been edited by `P13-F` and not since;
  it is in `P13-H`'s `write_set` for this line alone.
- After `P13-H` and `P13-H2`, `P13-L`'s `dep:` is `P13-H,P13-H2,P13-J,P13-K,P13-P`, of
  which `P13-J` and `P13-P` are `done` and `P13-K` is unblocked but waiting on a NuSMV
  binary the operator supplies (`0094` decision 8).
- The close runs **LOCAL-ONLY** under `0095`; `-WhatIf` reporting `PUSH` is a halt.

## What this record does NOT decide

- **How the report and the trace are drawn.** `P13-H2`, per decision 6, brief owed to the
  session that closes `P13-H`.
- **The repair trace's address.** Named as `P13-H2`'s to take, under its own record, for
  the same reason `0094` decision 2 gave for deferring this one: the block that consumes an
  address should design it.
- **Whether the loop helps.** `P13-L` — loop-on versus loop-off on the golden set,
  mandatory, direction a finding either way (`0081` decision 5).
- **Whether extraction is any good.** No precision number about drafted requirements is
  taken here, and decision 9 says the live calls are not for measuring one.
- **A `/repair` body or result path.** `0097` decision 1 declined them and `0081`
  decision 4's clause still stands unused for that route; nothing here changes either.
- **Traceability retrieval.** `TraceabilityMatrix.schema.json` remains a declared shape with
  no path and no producer. Still later than 2.0.0.
- **A retention rule for the data directory.** `0038` decision 4's deferral is untouched and
  is not extended, because decision 8 adds nothing for it to cover.

## Determined by the records — carried, not re-litigated

- **`frontend/**` is frozen** (`0018`) and the served HTML page is the UI substrate until
  6.0.0 (`0081` decision 7). This block is squarely inside that: the list of things the
  product can do gets longer, which is `0081` decision 7's own test for functional.
- **Lane L1 is `backend/app/graph/**` and `routes/ingest.py` only.** `P13-H` touches
  neither and is not L1. The graph store is not read or written here at all.
- **The apply gate is safety-critical and is not touched.** Decision 4 examines the
  boundary explicitly rather than leaving it to be assumed.
- **Evidence is machine-written**, digests are taken over the **staged blob** (`0060`), and
  a `RESULT` line restates output its own command produced at its own moment.
- **`close-block.ps1` is the sole writer of a `done` tick** and of the closing commit.
- **Repository-relative paths only** (DEF-18, `0013`, `0016` Q8).
- **RC-1 through RC-4** bind; under `0095` the close is LOCAL-ONLY, so RC-2 and RC-3 have
  nothing to open a ledger entry for.
