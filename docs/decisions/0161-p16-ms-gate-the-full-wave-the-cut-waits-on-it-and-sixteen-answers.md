# 0161 — P16-M's gate: 202 findings dispositioned, a sixteen-row fix wave, the cut waits on it, and sixteen answers

- **Date:** 2026-09-07 (the gate was put 2026-09-06; this record is its second half).
- **Status:** accepted
- **Block:** `P16-M`, the disposition gate `0160` decision 5 created, run in three
  halves inside one block: the pre-gate merge and verification (`041fe7c`), the gate
  itself put and executed (`11171d4`), and this record with the briefs as reviewed.
  Every finding cites its own block's base commit (`e8ccccb`, `fe18f72`, `804f58b`,
  `db6115c`, `cf2f0bb`, `6a799c0`, `1610572`, `854667e`); the pre-gate half proved no
  product, tooling or top-level file differs between any of those and HEAD, so every
  cite is line-exact.
- **Model:** **Opus 5 (`claude-opus-5`) for this record half — a deviation from the
  brief's `model: fable-5` and from `0160` decision 3, recorded on the operator's
  explicit answer.** The gate half ran on **Fable 5.1 (`claude-fable-5-1`)** as the
  routing requires, and ended on the operator's instruction *"We're about to run out of
  our fable limit, let's transition to a fresh session"*. The session model was checked
  first, as the habit `0131` and `0136` set requires; the question was put once, briefly,
  in the memory's prescribed form, and the operator answered **"Write it on Opus 5,
  record the deviation"**. Nothing in this record is decided by the writing session: all
  twenty-three decisions below are the operator's answers from the gate, transcribed.
  The routing is **not** amended — `0160` D3 stands for every remaining `P16-M*` and
  `P16R-*` row exactly as written, and `0161` D22 sets the wave's own routing.
- **Helper agents / workflows:** the question was **put** at the gate half (`0160` D3:
  a `P16-M` session whose prompt does not forbid helpers puts it) and answered
  ***"Solo, plus a read-only review of the briefs at the end"*** — **not a decline; the
  put-and-declined run stays at 70** (`0158`; the chain is re-derived session by session
  in `P16-M13`'s evidence). One read-only Workflow ran on that authorisation and nothing
  else did: sixteen reviewers, one per authored brief, `model: 'fable'` on every agent,
  two skeptics per serious finding. It was stopped by hand as the Fable limit
  approached — **all sixteen reviewers had returned; the skeptic pass had run for one
  finding only** — and no helper wrote a file (a sha256 listing and `git status
  --porcelain` were taken before it and matched after). Every surviving finding was
  **re-derived by hand** before it changed a brief. **This record half is solo and put no
  question**: its own session prompt carries the *do not use the Agent tool or workflows
  unless the user asked* line, the prompt-forbids form that settles the question without
  putting it (`0099`–`0102`'s shape), so the run does **not** advance past 70.
- **Operator:** present and answering. Seventeen `AskUserQuestion` answers in five
  rounds — the helper question alone, then the four drafted rounds of four — every one
  transcribed verbatim the moment it was given, into
  `docs/verification/review-p16/FINDINGS.md` under *The gate, as put and answered* and
  into the decisions below. **Sixteen answers took the recommended option; answer 12
  went past it.** Two further operator instructions given in the same session are
  binding and are quoted at D14 and D18.
- **Amends / corrects:** nothing frozen. **Executes `0160` decision 5.** Discharges
  `0154` SO-3 and SO-2 (D10), `0150` SO-3 (D11) and `0149` SO-1 (row `P16R-H` plus D23
  items 6 and 51). Closes nothing in the register by itself: `DEF-64`, `DEF-67` and
  `DEF-69` each gain an owner and close when their row lands (D20). Corrects `0144:174`
  and `run.py:331`'s C19 sentence (D23 item 1) and thirteen further record claims the
  machine contradicts (D23). `0158` decision 2's *honestly labelled* sentence is
  **not** amended here — `P16R-K`'s own record supersedes it when the fix lands
  (D23 item 48).
- **Related:** `0160` (the phase this discharges) D1/D3/D4/D5/D6/SO-1/SO-2/SO-3,
  `0122` (the precedent gate) D1/D2/D7/D11/D12, `0158` D2/D3, `0157` D2, `0156` D6,
  `0154` D2/SO-2/SO-3, `0152` D3/D7, `0151` D2, `0150` D2/SO-3/SO-4, `0149` D2/D3/D4/SO-1,
  `0145` SO-2, `0144` D2/D4/D7/D12, `0143` SO-3, `0134` D5, `0130` D4, `0129` D1/D5,
  `0128` D4, `0127` D3, `0126` D5, `0125` D1/D2/D3, `0124` D2, `0123` D5, `0121` D3/D5,
  `0115` D7, `0113` D5, `0109` D6, `0108` D2, `0087` D7, `0085` D2/D6, `0080` D2/D3/D5,
  `0044` D7, `0038` D4, `0031` D5, `0030` D6, `0029` D3, `0027`, `0020` D6, `0011`.

## Context

Thirteen read-only review blocks (`P16-M1`…`P16-M13`) banked **202 entries** in
`docs/verification/review-p16/FINDINGS.md` — every status row DONE, none PARTIAL, every
Coverage line reading *remainder: none*. `P16-M` merged three duplicate pairs (199 rows
after the merges, both ids kept on each), folded in `INTAKE.md`'s nineteen confirmed
defects and twenty-one hand-off rows, and **verified before presenting**: all 86 S1, S2
and safety-critical cites resolve at HEAD (80 code, 6 record), and the thirteen blocks'
own probe scripts were re-run against HEAD from the pre-gate session. **None was
downgraded or struck.**

**The disposition table — one row per entry, zero blank — is in `FINDINGS.md`'s
*Dispositions* section**, written by this block. This record carries the summary, the
gate answers, the substance of every record-only disposition, the declined options with
their costs, and the intake's outcomes.

**The arithmetic, binding on every option below:** **86 fix-now** (82 in a wave row, 4
executed by `P16-M` itself at the gate as `0122` D7 did) · **5 DEF-nn** (one `DEF-64`,
four `DEF-67`; `DEF-69`'s entries are fix-now in row `P16R-C`) · **56 candidate** (56
entries, written as 31 board bullets — 25 ledger groups plus the six earlier records
promised and never wrote) · **55 record-only** = **202**. Of the 60 entries flagged
`safety-critical: yes`, **44 are fix-now or DEF-nn** and 16 are candidate or record-only
(no-finding entries, record halves and prose).

## Decision 1 — the fix wave exists: Phase 16R, fifteen fix rows and a terminal row

**Operator's answer (1): *"Full wave (Recommended)"*** — over the safety-critical rows
only and over register-only. Sixteen board rows, `P16R-A`…`P16R-O` plus the terminal
`P16R-Z`, each briefed by `P16-M` at this gate, each bounded by D18, L1 strictly serial,
safety-critical rows each taking a decision record at execution (`0020` D6), every brief
naming the test that pins its fix with mutate-the-pin in its exit criteria, all executing
in fresh contexts (`0085` D2). **Board order is execution order: the safety-critical rows
first.** The carve — **87 fix-now/DEF entries across the fifteen fix rows**:

| Row | What it fixes | Lane | Safety-critical / record | Model | Entries | Est. |
|---|---|---|---|---|---|---|
| `P16R-A` | The controller-write path, executor half — `run.py`, `run_store.py`, `case_store.py`, `interlock.py` prose, one route refusal | L4 (`sitl/`) | **yes** / record | Fable 5 | 18 — `P16M1-01/-02/-03/-06/-08/-10/-13/-14/-15/-16/-17/-20/-22/-23`, `P16M3-17`, `P16M4-06`, `P16M4-11`, `P16M5-03` | ~216k |
| `P16R-B` | The wire: codec, recorder, the AST allowlist — `ams.py`, `ads_client.py`, `test_sitl_run.py`, the deploy allowlist helper | L4 (`sitl/`) | **yes** / record | Fable 5 | 7 — `P16M1-04`, `P16M1-05`+`P16M2-02`, `P16M2-01/-03/-04`, `P16M3-15` | ~143k |
| `P16R-C` | `DEF-69`: the qualified-name seam — `replay.py`, `staging.py`, `cases.py`, `sitl_cases.md`, the seam test | L4 (`sitl/`) | **yes** / record | Fable 5 | 4 — `P16M3-01/-02/-03/-16` | ~165k |
| `P16R-D` | `DEF-67`: duplicate case ids refused by the product — `cases.py`, `case_store.py`, `routes/sitl.py`, `run.py` keying | L4 (`sitl/`) | **yes** / record | Fable 5 | 4 — `P16M1-19`, `P16M3-10`, `P16M4-07`, `P16M7-11` | ~100k |
| `P16R-E` | The word *confirmed* is a person's word — `replay.py`, `routes/sitl.py`, the two replay schemas, the page's promote gate | L4 (`sitl/`) + L2 | **yes** / record (the seventh envelope opening) | Fable 5 | 4 — `P16M3-04`, `P16M4-08`, `P16M5-07`, `P16M7-01` | ~106k |
| `P16R-F` | The result readers and the file writers — four stores, two routes, `repair/store.py`, their torn-file tests | L4 | no / none | Opus 5 | 8 — `P16M1-07/-18`, `P16M3-11/-12`, `P16M4-01/-02/-03/-13` | ~120k |
| `P16R-G` | One execution per approval: the executor after a shutdown or crash — `executor.py` | L4 (spine) | **yes** / record | Fable 5 | 1 — `P16M5-01` | ~115k |
| `P16R-H` | The telemetry importer's `0149` SO-1 defects — `replay.py` | L4 (`sitl/`) | no / none | Opus 5 | 4 — `P16M3-05/-06/-07/-09` | ~120k |
| `P16R-I` | The page: Stop controls, editors, a record reader, a confirm pass — `app.js` | L2 (page) | no / none | Opus 5 | 7 — `P16M6-01/-02`, `P16M7-02/-03/-04/-06/-07` | ~135k |
| `P16R-J` | The translator and the merge rule — `smv.py`, `subset.py`, `engine.py`, `formalize.py`, `formalize.md`, `measure_project.py` | L4 (verification) | no / **record** | Fable 5 | 9 — `P16M8-01/-02/-03/-04/-07`, `P16M9-04`, `P16M10-06/-08`, `P16M12-10` | ~135k |
| `P16R-K` | The L1 lane and the unwrap: TwinCAT's own `<ST>` form, the persist re-read, the capped marker | **L1 — strictly serial, one writer** | **yes** / record | Fable 5 | 4 — `P16M9-01/-02/-03/-14` | ~115k |
| `P16R-L` | The LLM transport and the declaration — `provider.py`, `formalize.py`, `routes/requirements.py`, the eval runner | L3 (`llm/`) | **yes** / record | Fable 5 | 3 — `P16M10-01/-02/-03` | ~115k |
| `P16R-M` | Tests-only pins, `DEF-64` among them | L4 (tests) | no / none | Opus 5 | 10 — `P16M1-12`+`P16M3-14`, `P16M3-18`, `P16M4-12`, `P16M5-04/-05/-06`, `P16M11-05/-06/-08` | ~78k |
| `P16R-N` | Docs truing — `run-block/SKILL.md`, `README.md`, `ROADMAP.md`, one `main.py` comment | L4 (docs) | no / none | Opus 5 | 2 — `P16M11-01/-02` (plus `P16M13-19`'s record-only prose fix, riding along) | ~60k |
| `P16R-O` | The error codes in the contract — `contracts/openapi.json`, the schemas, `test_envelope_freeze.py` | L4 (contracts) | no / **record** (an envelope edit) | Opus 5 | 2 — `P16M5-08/-09` | ~121k |
| `P16R-Z` | Terminal close-out: the derived 4.0.0 finalization declaration | PLAN | no / none | Opus 5 | 0 | ~120k |

**Two answers grew the wave after it was costed.** The three shapes put at the gate were
the full wave (83 entries, 15 briefs), the safety-critical rows only (45 entries, 9
briefs) and register-only. Answer 12 then moved `P16M8-07` and `P16M12-10` into `P16R-J`
and added `engine.py` to its write set; answer 16 created `P16R-O` from `P16M5-09` and
`P16M5-08`. **The wave as authored is therefore 87 entries over fifteen fix rows plus
the terminal row**, two more rows and four more entries than the option text costed.
That growth is recorded rather than smoothed over: the operator approved 83/15 and got
87/16, by their own two later answers in the same sitting.

**Dependencies are file-serialisation, not preference.** `P16R-B` waits on `A` (its X1
reports through A's new code, and both write `run.py`); `E` waits on `A` and `D` (its
opening declares their codes); `H` waits on `C` and `E` because `C`, `D`, `E` and `H`
all write `replay.py`; `O` waits on `E`, `F` and `L`, each of which mints an error code
in a route module `O`'s census reads; `Z` waits on all fifteen. Rows `A`, `D`, `E`, `F`,
`G` and `I` all touch `app.js` — `I` owns it under lane L2 and the others take one
`ERROR_HELP` sentence each; **no two of them run concurrently**, and each brief says so.

## Decision 2 — the declined options, recorded with their costs

`0122` D2's discipline: what was not chosen, and what choosing it would have cost.

1. **The safety-critical rows only** (`A`, `B`, `C`, `D`, `E`, `G`, `K`, `L` plus `Z` —
   45 entries, 9 briefs). Cost of taking it: **38 fix-now entries left unowned**, among
   them all four S1 page bugs (`P16R-I`), the four broken result addresses answering 500
   where the contract declares a named 404 (`P16R-F`), the four prover defects that let
   the headline feature say *proved* about a PLC that does the opposite (`P16R-J`), the
   `0149` SO-1 importer defects (`P16R-H`) and every stale pin (`P16R-M`). Declined.
2. **Register only** — write `DEF-nn` entries and cut. Cost: **the controller-write
   defects ship open**, including the approval TOCTOU, the tolerance a `BOOL` or `STRING`
   can never meet, the `STRING` outside windows-1252 reaching the PLC as `?`, the
   recorder blind to `WriteControl`, and the run that re-executes itself after a crash.
   Declined.
3. **Cut 4.0.0 now with the open defects declared**, or **cut after the safety-critical
   rows only** (answer 2's other two options). Cost of the first: a released version
   whose changelog declares six known controller-write defects. Cost of the second: ten
   rows land after the tag and the declaration is written twice. Both declined — see D3.
4. **Keep the ledger's own candidate suggestion on the eleven raised entries** (answer 3's
   other option). Cost: four S1 page bugs and the `.tmp` family stay on the board as
   bullets nobody is scheduled to reach. Declined — see D4.
5. **Add a follow-up review row** for the untouched callers `P16M10-01` points at
   (answer 4's other option). Cost: a fourteenth review row and a second phase gate for
   a read that fits inside the fix row that owns the seam. Declined — see D5.
6. **`0154` SO-3's sentence only, or decline both** (answer 9's other options). Cost of
   declining: the *forbidden beats write_set* correction is made after the fact for a
   fifth consecutive record, and SO-2's measure-the-rate rule keeps living in no document
   a session reads. Declined — see D10.
7. **The narrow result-address wording, or decline** (answer 10's other options). Cost:
   the checklist catches five of the eight accumulating producers and misses the three
   written by a `GET` or by a `POST` that serves nothing back. Declined — see D11.
8. **Write the three board corrections only** (answer 11's other option). Cost: six
   candidates that four separate records promised stay unwritten for a sixth time.
   Declined — see D12.
9. **Record-only until the bench** for the delegated CLI's tool restriction (answer 13's
   other option). Cost: a child process that reaches a real filesystem runs with whatever
   tools its print mode defaults to, for the length of a version. Declined — see D14.
10. **Refuse a `REAL` expectation that carries no tolerance at approval** (answer 14's
    other option). Cost: a legitimate exact-value expectation becomes unexpressable, and
    the wire's own codec still never enters the comparison. Declined — see D15.
11. **A narrower over-approximation** for the timer semantics (answer 15's other option).
    Cost: more `unverifiable` verdicts on correct code, which is the failure mode
    `0126` was written to avoid. Declined — see D16.
12. **Error codes as documentation** — the codes live in the page census alone (answer
    16's other option). Cost: 43 codes the tool answers stay in no document, and an API
    client cannot know what a call can return. Declined — see D17.

## Decision 3 — the version cut waits on `P16R-Z`

**Operator's answer (2): *"The whole wave (Recommended)"*.** 4.0.0 is cut after the
wave's terminal row. `P16-L`'s `dep:` is re-pointed to add `P16R-Z` in the same change
that creates the wave — the widening half `0101` D6 found easy to forget, and the reason
`0160` D5 kept the fix wave as separate rows in the first place: *"what keeps the version
cut from being committed in advance to a review's outcome"*. `P16-K` is untouched by this
gate and remains where `0157` SO-3 left it.

## Decision 4 — the eleven raises are kept

**Operator's answer (3): *"Keep all the raises (Recommended)"*.** Eleven entries the
sheet raised above the ledger's own *candidate* suggestion keep the higher disposition,
each labelled `RAISED` in its note so a reader can see the gate did it and not the block:
`P16M3-12` and `P16M4-03` (the `finally: unlink` family at four more replace-writers →
`P16R-F`), `P16M3-15` (C34's three changes applied to the deploy allowlist helper →
`P16R-B`), `P16M3-16` (the seam pin → `P16R-C`), `P16M6-01`, `P16M6-02`, `P16M7-02`,
`P16M7-03` (four S1 page bugs) and `P16M7-07` (→ `P16R-I`), `P16M11-05` (raised from
record-only) and `P16M11-08` (→ `P16R-M`). Nothing moved **down** at this gate, at any
point.

## Decision 5 — the unreviewed surface, accepted in writing; the targeted read folds into `P16R-L`

**Operator's answer (4): *"Fold a targeted read into the fix row (Recommended)"*.** No
fourteenth review row. `P16R-L`'s **second step** reads every site that assembles and
sends the model's instructions in `routes/requirements.py`, `eval/runner.py`,
`eval/formalize.py` and the harness — the three untouched-since-`v3.0.0` files where
`P16M10-01` found a live safety-critical seam from the transport side. **The rest of the
list is accepted uncovered, in writing** (`0122` D11's shape):

1. Files untouched since `v3.0.0` and excluded by `0160` D1: `routes/ingest.py`,
   `st_parser.py`, `builder.py`, `identity.py`, `incremental.py`, `network_exchange.py`,
   `apply.py` and `line_map.py` beyond the lines named, `auth.py`, `credentials.py`,
   `routes/repair.py`, `routes/context.py`, `eval/verification.py`, `eval/scorecard.py`,
   `repair/repair.py`, the parser stubs.
2. Tests: 86 of 96 modules censused by command (ten censuses covering all 96) but not
   read whole beyond their census hits; the ten sampled were read whole.
3. The frontend beyond the nine C# test files and the lines `P16M11-14/-15` cite;
   `frontend/**` is frozen.
4. `Job.schema.json` and the 29 schema files untouched since `v3.0.0`; the served
   OpenAPI document below the path level (`0127` D3's next step, `P16M5-10`).
5. The 92 pre-Phase-16 CI ledger entries beyond their headers and two fields; every
   record before `0121`.
6. No eval run, no engine run, no provider process — the installed CLI's live tool
   defaults (`P16M10-02`) are **unmeasured**, which is why D14 makes verifying them
   `P16R-L`'s first step; the vendored `cytoscape.min.js`; the fixtures by inventory only.
7. Deployment, non-local backup and deployment documentation — the operator's standing
   exclusion (`0121` D1, `0160` D1), untouched by this gate.

## Decision 6 — `DEF-69`, first axis: the tool fills in the full name

**Operator's answer (5): *"The tool fills in the full name (Recommended)"*.** A bare
identifier is **qualified against the deploy inventory at import and at draft time**, and
the rewritten name is shown in the review table so a person sees what the tool did. **An
ambiguous short name is refused with both spellings shown, and never guessed.** Binding
on `P16R-C`, which takes its own record; the refusal names an error code, and
`check_names` stays the single assertion the seam is tested through in all three modules.
`P16M1-21` is the executor half and needs no change: `check_names` is correct; the seam
is upstream.

**`P16R-C` opens with a halt the review found and the gate did not settle:** no import
request and no draft request carries a target or a deploy id, so *which* deploy inventory
qualifies a bare name is undetermined. The row puts that question to the operator before
any edit rather than assuming *the latest verified deploy record for the target the set
will run on*. It is a design line the row's own record must carry.

## Decision 7 — `DEF-69`, second axis: members, root-declared **and** PLC-confirmed

**Operator's answer (6): *"Only members a person approved, confirmed on the PLC
(Recommended)"*.** A member such as `MAIN.fbPump.Q` is admitted **only when its root is a
declared inventory entry AND the PLC confirms that exact member at run start** — both,
not either. The writable set therefore grows by exactly the approved names and by nothing
the inventory implies. The PLC confirmation is the **existing** `resolve_types` lookup,
not a new read; the review established that, and `P16R-C`'s brief says so.

## Decision 8 — the interrupted run: refuse a second attempt, **and** close the row at shutdown

**Operator's answer (7): *"Never re-run without a person, and close the row at shutdown
(Recommended)"*.** Two guards, both, in `P16R-G`:

1. The executor **refuses any second attempt of a controller-writing run** with its own
   `ERR_JOB_`-prefixed error code, so a crash can never re-execute one.
2. A graceful shutdown **writes the interrupted run to a finished-with-error state at
   once** (a `CancelledError` arm in `run()`), so no half-done row waits in the queue.

`run()` is the one path for all ten task classes, so the row's record must state how wide
guard two's arm is. `0144`'s six refusals presuppose one execution per approval; this is
what makes that true. `0144` D4 is the requirements-digest decision and carries no
one-execution sentence — the phrase is the ledger's inference and is cited as such.

## Decision 9 — the API refuses a case-set replacement while a run is queued or running

**Operator's answer (8): *"Yes, refuse with its own error code (Recommended)"*.**
`POST /sitl/cases` refuses a replacement while a `sitl_run` row is queued or running.
The refusal answers **422** — the only status that operation declares, and a `400` would
need `P16R-E`'s opening and the `with_400` exact-set pin. It is reached through **one new
read-only query on `JobStore`**, so `backend/app/jobs.py` joins `P16R-A`'s write set and
the row's record carries the method it adds; the row also names both exact code censuses,
because a new `ERR_` literal moves the count in `test_ui_generate.py` **and** in
`test_ui_sitl_replay.py`. The code itself is **declared by `P16R-E`'s opening** (D17).

## Decision 10 — the two `CLAUDE.md` sentences

**Operator's answer (9): *"Both sentences (Recommended)"*.** Executed at the gate by
`P16-M` itself, as items **4** and **5** under *Before any push* — item 4 is
`P16M11-18`'s fix-now-at-the-gate disposition, item 5 is `P16M13-10`'s candidate
disposition, executed here rather than written as a board bullet:

- **Item 4, `P16M11-18`, discharging `0154` SO-3:** *forbidden beats `write_set`* — `brief_check.py`
  tests every staged path against the brief's `forbidden` globs first and refuses on a
  hit before `write_set` is consulted, so a path in both lists is refused; when a gate
  record opens a forbidden path to a block, it comes **out** of `forbidden` in the same
  edit that puts it **into** `write_set`. Four consecutive records (`0148`, `0150`,
  `0153`, `0154` D2) had to make that correction after the fact.
- **Item 5, `P16M13-10`, discharging `0154` SO-2:** a preflight failure you did not cause is
  **measured before it is re-run** — the failing test or gate alone, several times, with
  the rate recorded, before preflight runs whole. `DEF-68` was a gate that passed at
  random; `0154` D2 handed this rule to *"every block"* and therefore to nobody.

`CLAUDE.md` was open to `P16-M` for these two sentences and nothing else. X4 is
discharged by their presence.

## Decision 11 — the gate checklist's standing question, in the wide wording

**Operator's answer (10): *"The wide wording (Recommended)"*.** `0150` SO-3 is
discharged. The gate checklist carries this question:

> **Any per-job path a task or a route writes under the data directory is an accumulating
> producer**, and needs the record's retention sentence — with a declared
> `GET /<thing>/{job_id}/result` address as its commonest instance.

The narrow form (*declaring a result address is proposing a producer*) is **true but
incomplete**, and `P16M4-04` measured by how much: it catches **five of the eight**
producers on the board. The three it misses are the ones written by a `GET` (`apply/`,
written by `GET /generate/{job_id}/diff`) or by a `POST` that serves nothing back
(`backups/<job_id>/`, written by `POST /generate/{job_id}/apply`) or read at a different
address (`repair/`). The wide wording catches all eight. No retention rule exists for any
of them (`0038` D4, extended five times, the fifth at `0150` D2) — that remains open and
is not this gate's to close.

## Decision 12 — board hygiene: the nine writes

**Operator's answer (11): *"Write all nine (Recommended)"*** — the six candidates records
promised and never wrote, **and** the three board corrections, all at the gate.

**The three corrections** (`0161` D12 stamps each in place):

1. **`P16M11-13`, two retired candidates still listed** — the walk-skip reaper bullet and
   the SITL-stubs half of `P15B-02`. Each is retired **with a paragraph saying when and
   why**, not deleted: the board is history as well as a queue.
2. **`P16M11-17`, a count** — the tests-hardening bullet said six `os.environ` mutation
   sites; the census at `854667e` finds **forty-seven** across twelve modules
   (`P15J-08` had counted six **in one file**). Corrected in place.
3. **`P16M13-11`, a closed item still listed open** — `P15B-08` was fixed at `P16-I2`
   (`070aba1`) under `DEF-66` and `0151` D2, and the route-reader consistency batch still
   carried it. Narrowed out of the batch, the closure named.

**The six promised candidates** are written as board bullets under D21 and are counted
there, not twice here: `0129` D5's two stale `W5-D2 push 1` sentences (`P16M12-02`),
`0132`'s interlock audit line (`P16M12-03`), `0136` D5's `strict=True` consistency sweep
(`P16M12-04`), `0143` SO-3's `code_shown` reading together with `0142`'s deleted-or-moved
file limitation (`P16M13-09`), and `0149` D4's 9.3 resampling correction (`P16M13-16`).
Each had been promised by a record and carried by no board bullet; two of them had been
handed to *"whoever opens `backend/app/context/` next"*, which `P16-R2` did without
meeting them.

## Decision 13 — the merge rule, decided inside `P16R-J`

**Operator's answer (12): *"Decide it inside the prover fix row"* — the one answer that
went past the recommendation.** The recommendation was a candidate; the operator took the
stronger option and made it a decision the fix row's own record must carry. Two things
follow:

- **A requirement whose property names its own root is always posed** — claim or no
  claim. That is the `0108` D2 merge rule as it applies to `P16M8-07`, and it is settled
  here, not deferred.
- **The `unverifiable`-versus-`fail` override (`0123` D5, `0108` D2) is answered in
  `P16R-J`'s record**, at execution, by the block that can see both arms.

`P16M8-07` and `P16M12-10` move from candidate to fix-now in `P16R-J`; `engine.py` joins
its write set. The `0108` D2 merge rule itself lives in `routes/verify.py`, which
`P16R-J`'s brief forbids, and its pins live in `test_verify_route.py` — the row's brief
names both, and a `formalize.md` edit owes `0115` D7's version bump, the census pin and a
scoring run.

## Decision 14 — the delegated CLI: flags verified first, every tool disallowed, no flag means halt

**Operator's answer (13): *"Restrict it to answering only, flags verified first
(Recommended)"*, under the opening instruction quoted below.** Binding on `P16R-L`, in
this order:

1. **First step, before any edit:** verify the installed Claude CLI's flag spellings
   against its own help output and **record them**. No provider process ran anywhere in
   the review; `P16M10-02` and `P16M10-03` are the two facts in this gate with no
   measurement behind them.
2. Start the delegated program with **every tool disallowed** (the repository's own
   `--disallowedTools` precedent) and pass the system prompt through the program's
   system-prompt flag if the check finds one. The installed tool documents **two**
   system-prompt flags (replace and append) plus file forms and two tool flags; the row's
   record answers replace-versus-append and flag-versus-file **before** the argv edit.
3. **If no tool-restriction flag exists, the row halts** with the finding. It does not
   guess.

The argv pin is an exact list, so every flag added is named in it.
`ERR_FORMALIZE_BUDGET_TOO_SMALL` is a **new** code and moves both exact code censuses.

**The operator's opening instruction, verbatim, which reshaped questions 13 and 14:**

> *"Two facts no probe measured must be settled inside the wave rather than at the gate:
> the installed CLI's tool flags, and the bench."*

Neither is measured at this gate, and neither is deferred to `P16-K`.

## Decision 15 — a `REAL` expectation is compared against what the PLC can hold

**Operator's answer (14): *"Compare against what the PLC can hold (Recommended)"*.**
Binding on `P16R-B`: the approved value is **normalised through the symbol's own codec
before the comparison**, so a `REAL` expectation of `0.1` — which today can never be met,
because the value read back is the nearest single-precision float and the comparison is
against the decimal literal — is compared against what the controller can actually hold.
The alternative (refusing a `REAL` expectation that carries no tolerance, at approval)
was declined: it makes a legitimate exact-value expectation unexpressable and still never
puts the codec in the comparison path.

## Decision 16 — the timers model the real behaviour

**Operator's answer (15): *"Model the real behaviour (Recommended)"*.** Binding on
`P16R-J`, `0126`'s shape, three parts:

- A timer called from **mutually exclusive arms** gets the **combined trigger of every
  arm**; today a timer bound in two arms never fires.
- A **skipped call keeps its state and outputs frozen**, which is what the PLC does;
  today a timer under a guard resets where the PLC freezes.
- **Two calls on one path in one scan are flagged `unverifiable` with a warning**, rather
  than modelled.

Beside them in the same row: the `FOR` counter holds its final value after the loop
instead of becoming a constant; a qualified enum label's write no longer vanishes (both
grammars in one commit); `INVARSPEC`/`CTLSPEC` leave the keyword set and the prompt,
because `parse_output` cannot read what they emit; and the cap field reports what
`0125` D3 left. The narrower over-approximation was declined — more `unverifiable`
verdicts on correct code is the failure `0126` exists to prevent.

## Decision 17 — the frozen document is the authority on error codes

**Operator's answer (16): *"The document is the authority (Recommended)"*.** Descriptions
are **contract**, not documentation. Every one of the 44 operations in
`contracts/openapi.json` names the error codes it can answer, a pin holds the list, the
verify result's 404 names all four of its codes, and the eight prose-only mentions become
declarations. This created **row `P16R-O`** and moved `P16M5-09` and `P16M5-08` from
record-only and candidate to fix-now.

**What `P16R-O` cannot do, deferred in writing:** the served-versus-frozen comparison for
**codes** is not buildable in that row. No route decorator declares any error response,
the served document carries no error responses at all, and `backend/app/` is forbidden to
a contracts row. The comparison therefore **stays at the path level**, and `P16R-O`'s own
record carries the deferral. Its census must reach the codes raised in `auth.py`,
`interlock.py`, `replay.py` and `executor.py`, not the route modules alone.

**Ordering.** Rows that mint a code in a route module land first — `P16R-E`'s opening
declares the 409 `ERR_JOB_TERMINAL` on cancel (owed since `P15B-01`) plus `P16R-A`'s and
`P16R-D`'s refusal codes; `P16R-F` coins `ERR_GENERATE_RESULT_UNREADABLE`; `P16R-L` coins
`ERR_FORMALIZE_BUDGET_TOO_SMALL`. `P16R-G`'s is an `ERR_JOB_` code on the executor,
outside a route module, and `P16R-O`'s brief names that as a halt condition rather than
an assumption.

## Decision 18 — the 200k target and the 300k ceiling

**The operator's instruction, given between rounds 1 and 2, verbatim:**

> *"Also the tasks should remaining around 200-300k context so divide them into
> additional tasks if needed."*

**A 200k target and a 300k ceiling per fix row, estimated per brief at authoring.** Every
brief carries a `## Budget` section with its own measured estimate; the numbers in D1's
carve table are those, and they are the authority — a board row that disagrees with its
brief is the board being stale. **No row exceeds the ceiling**; `P16R-A` at ~216k is the
largest and is the only row past the 200k target, which the operator's wording permits.
Rows whose measured estimate would have exceeded the ceiling were split at authoring.

This supersedes, for Phase 16R only, the flat 200k cap `0160` SO-3 and `0122` D1 used;
`0160` SO-3's underlying rule — *the cap is a coverage rule, not a speed rule; a block
may close PARTIAL with the remainder named, but may not close DONE with unread surface* —
is untouched.

## Decision 19 — helpers: solo, plus one read-only review of the briefs

**Operator's answer (H): *"Solo, plus a read-only review of the briefs at the end"*.**

**This is not a decline, and the put-and-declined run stays at 70** (`0158`; `0157` and
`v2-p16j-acceptance-drill.txt:14` both claim a 70th that the session-by-session chain
gives to `0158`, and `0158` is the correction). The question was put because `0160` D3
says a `P16-M` session whose prompt does not forbid helpers puts it, and this one's did
not.

**What ran, exactly:** one read-only Workflow, sixteen reviewers, one per authored brief,
`model: 'fable'` on every agent, two skeptics per serious finding. It was stopped by hand
as the Fable limit approached, with **all sixteen reviewers returned and the skeptic pass
run for one finding only**. A sha256 listing and `git status --porcelain` taken before it
matched after, so no helper wrote a file. **Every surviving finding was re-derived by
hand before it changed a brief**, and the ones dropped are named with their reason in
this block's evidence. The review found blockers in nine of the sixteen briefs; the
substantive ones are folded into D6, D9, D14, D17 and the board rows above.

**The record half put no question and does not advance the run**: its own session prompt
forbids helpers, which settles it without asking (`0099`–`0102`'s form).

## Decision 20 — the three open register entries get owners

**Executed at the gate.** Each register line in `MILESTONE_2_MASTER_OUTLINE.md` §1.3 now
names its owner and cites this decision; each closes when its row lands:

- **`DEF-64`** → **`P16R-M`** (test-only). The schema-agreement test is one-directional;
  the fix is the whole-dict comparison the file already writes three times, applied to
  the tuple (`P16M5-04`). Open and unowned since `P16-A`.
- **`DEF-67`** → **`P16R-D`**. The product refuses a duplicate case id at the posted set
  and at the run's batch, each with its own code (`P16M1-19`, `P16M3-10`, `P16M4-07`; the
  page half `P16M7-11` owes nothing, it already refuses).
- **`DEF-69`** → **`P16R-C`**, whose gate answered the two design forks the register left
  open (D6 and D7). The ST-keyword leak `P16M3-01` names closes with it.

## Decision 21 — thirty-one candidate bullets

**Executed at the gate**, at the end of `PROGRESS.md`'s Candidates section, each stamped
`0161` decision 21 and each naming its ledger ids so the cite, the claim and the command
stay in `FINDINGS.md`:

**The fifty-six candidate dispositions leave as thirty-one board bullets and one
`CLAUDE.md` sentence**, and the arithmetic is worth stating because the two counts
differ: **50** entries fall into the **25** ledger groups below, one board bullet each;
**5** more are the ids earlier records promised, written as **6** bullets (`P16M13-09`
carries two distinct promises — `0143` SO-3's `code_shown` reading and `0142`'s
deleted-or-moved-file limitation — so it earns two); and the fifty-sixth, `P16M13-10`,
is **not** a bullet at all — its substance is `CLAUDE.md`'s new item 5 under D10.
50 + 5 + 1 = 56; 25 + 6 = 31.

**The twenty-five ledger groups**, one board bullet each:
`bullet-boundary`, `bullet-census`, `bullet-cli-errors`, `bullet-codec-depth`,
`bullet-contract-prose`, `bullet-deploy-oserror`, `bullet-egress`, `bullet-endings`,
`bullet-eval`, `bullet-executor`, `bullet-frontend`, `bullet-guards`,
`bullet-import-robustness`, `bullet-import-tidy`, `bullet-lock`, `bullet-loop-rule`,
`bullet-messages`, `bullet-page-facts`, `bullet-page-session`, `bullet-run-polish`,
`bullet-stale-counts`, `bullet-stale-docs`, `bullet-store`, `bullet-translator`,
`bullet-wire-checks`.

**Six more for the candidates earlier records promised and never wrote** — D12's other
half, listed there, from the five ids `P16M12-02`, `P16M12-03`, `P16M12-04`,
`P16M13-09` (two bullets) and `P16M13-16`.

## Decision 22 — model routing, row by row

**Fable 5 on `A`, `B`, `C`, `D`, `E`, `G`, `J`, `K`, `L`; Opus 5 on `F`, `H`, `I`, `M`,
`N`, `O`, `Z`.** Answer 1's option text costed the wave with the safety rows on Fable,
so taking the full wave took that routing with it. `0134` D5's frontier floor for
safety-critical surfaces is the reason for the first list; `0134` D5 point 2 is the
reason for the second. `P16R-J` is on Fable although it takes no safety-critical surface,
because it is the headline feature's soundness and was costed there.

Each brief's `model:` front-matter field carries this, and **`0080` D5's rule that a
session cannot change its own model still binds**: check the session model first, and if
it does not match, that is the operator's call, put once and briefly — exactly as it was
put for this record half, and answered.

## Decision 23 — the fifty-five record-only dispositions, each with its substance

`0122` D12's shape. Each is the whole of what the finding becomes; there is no other
home for any of them. Cites are against each block's base commit.

**Record corrections — a record says something the machine contradicts.**

1. **`P16M1-09`** (`0144:174`, safety-critical) — **the C19 signed-zero sentence is
   corrected here.** `0144`'s *"the one pair that survives both … encodes to identical
   bytes on the wire, so there is nothing to refuse"* and `run.py:331`'s *"the gap is
   closed rather than ignored"* both **overstate the closure**: `approved_or_refuse`
   compares with `==`, `check_value`'s float arm accepts any finite number, and
   `json.loads('-0.0')` preserves `-0.0`, so signed zero passes both gates and writes
   different bytes than were approved. The practical hazard is negligible — IEC 61131
   compares `-0.0 = 0.0` — but the prose is load-bearing for later blocks, so the
   correction is the disposition.
2. **`P16M12-01`** (`0131:93`) — `0131`'s CR counts (285/2219) are the **pre-review**
   pair; the evidence and `0132` hold 313/2261.
3. **`P16M12-07`** (`0122:190`) — *"sixteen ping blocks"*; there are **fifteen**.
4. **`P16M12-08`** (`0128:48`) — *"13 cut"*; **fifteen**.
5. **`P16M12-09`** (`0130:58`) — *"eight days"* for one day; a misquote of `0111`.
6. **`P16M12-12`** (`0126:230`) — `0126` D5 **does** state the `TP_clk` expiry convention
   that `P16M8-13` called unstated. The two entries answer each other.
7. **`P16M13-01`** (`0142:526`) — `0142` says the census reads **83** in three places
   where its own D9 and the tree say **84** (`0143` D4).
8. **`P16M13-02`** (`0149:38`) — `0149` calls `P16-H` the **fourth** envelope opening;
   the contract says the **sixth**.
9. **`P16M13-03`** (`0150:231`) — `0150` **retains the sentence its own CORRECTION
   paragraph calls false**. Read the correction as the true half.
10. **`P16M13-04`** (`0156:38`) — `0156` lists **twelve** records as an eleven-record
    chain.
11. **`P16M13-05`** (`0156:405`) — `0156` **mints the sixth retention extension it says
    it does not mint** (the last derived one was `0150`'s fifth).
12. **`P16M13-06`** (`0157:18`) — `0157` and `v2-p16j-acceptance-drill.txt:14` both claim
    the **70th** solo-run decline; the session-by-session chain gives 69 at `0156` and 70
    at `0158`, and `0158` is the correction. Both are frozen surfaces and are **not**
    edited; this is the record of the collision.
13. **`P16M13-12`** (`0143:53`) — `0143`'s pre-edit census quotes a **post-edit** count
    (2193 for 2174).
14. **`P16M13-14`** (`0156:290`) — `0156` D6 says the `P16-J` brief names the UIA dump by
    filename; **only the evidence does**. A `run-block` §6 wording question, not a defect
    in the evidence.
15. **`P16M13-17`** (`0145:275`) — `0145` D8 reports a **third** `DEF-65` occurrence the
    register does not carry. Caught before that push and never corrected.
16. **`P16M13-18`** (`0141:41`) — `0141` names **five** SHAs for four unpushed commits.
17. **`P16M13-19`** (`0144:624`) — `0144` D12 quotes a `main.py` comment **as** `0138`
    D6; the comment's own citation is wrong. The one-line prose fix rides `P16R-N`.
18. **`P16M5-11`** (`docs/plans/v2/P16-M5.md:13`) — that brief mislabels `executor.py` as
    the Job Object's home; the Job Object is the frozen C# supervisor's.
19. **`P16M13-13`** (`CHANGELOG.md:71`) — the `[3.0.0]` entry says the `v3.0.0` tag is
    **local**; it was pushed at `0129`. History, not edited; the 4.0.0 entry says so.

**Two record premises the code lens falsified — each answered by the row that owns it.**

20. **`P16M13-07`** (`0152:105`, safety-critical) — `0152`'s **only-mechanism premise is
    false of the reply path**: the model's reply can write `how: confirmed` on its own
    column guesses. `P16R-E`'s record names it, and D-nothing here supersedes `0149` D2
    or `0152` D3 — the fix makes them true again.
21. **`P16M12-05`** (`0125:132`) — `0125` D3's marker meaning is **overtaken by `0158`
    D2, unnamed**. `P16R-K`'s record names both.
22. **`P16M13-08`** (`0158:184`) — `0158` D2's *"honestly labelled"* is **false on every
    pool over 2,000 nodes**. `P16R-K`'s record supersedes the sentence when the fix
    lands; it is not amended here.

**No-finding entries, stated because a safety-critical surface was asked about in
writing.**

23. **`P16M3-22`** (`telemetry_replay.md:29`, safety-critical) — **the untrusted-content
    declaration is in place in both rendered prompts**, before the material it governs:
    `untrusted` appears exactly twice in each rendered text, the rule section precedes
    *What you are given*, the front matter is stripped, both marker sentences are
    present, the shown marker lines equal the constants and the built user turns, each
    user turn opens with its own framing sentence, and a code section spelled inside a
    column header or a requirement vouches for nothing. `0031` D5 is a safety-critical
    surface; this is the written confirmation X1 asked for.
24. **`P16M4-15`** (`routes/config.py:401`) — `0149` D1 holds: two forbid bodies on two
    files; a corrupt config reads empty and the guard refuses.
25. **`P16M9-12`** (`sources.py:353`) — `0158`'s open question answered: the node path
    needs **no** pairwise treatment; the cut is by id where `SELECTED` promises caller
    order.
26. **`P16M4-05`** (`routes/jobs.py:208`) — `DEF-66`'s closure confirmed at the route;
    two residues are candidates at most.
27. **`P16M7-09`** (`test_ui_sitl.py:601`) — `0155` SO-2 discharged by
    `test_ui_sitl_replay.py:547`. Stated so the next rename argues against the right test.
28. **`P16M7-10`** (`test_ui_sitl_deploy.py:473`) — `0153` SO-2's shapes: two modules
    search raw bodies; all 37 positive pins are code-backed today.
29. **`P16M6-03`** (`test_ui_generate.py:1533`) — `0155` (a) **dissolves**: the file-wide
    markup pin already covers what the 32-name tuple pins.

**Counts, censuses and answered questions.**

30. **`P16M4-04`** (`routes/sitl.py:914`) — `0150` SO-3 answered by count: five of the
    five declared `/result` addresses are producers, but three of the eight producers have
    no `/result` address. The wider sentence is D11's checklist question.
31. **`P16M4-16`** (`routes/sitl.py:210`) — the codes census: **54 declared, all raised,
    all in `app.js`; 43 absent from `openapi.json` by design** (`0030` D6). This is the
    measurement behind D17.
32. **`P16M5-10`** (`contracts/openapi.json:1578`) — F3 resolved: 37 false, 0 true;
    `/shutdown`'s inline object is open; served-versus-frozen below the path level is
    `0127` D3's next step.
33. **`P16M11-07`** (`test_envelope_freeze.py:1208`) — a docstring says *51
    `additionalProperties` sites*; there are **86**. Already carried as candidate 68b.
34. **`P16M9-13`** (`test_context_pool_batches.py:238`) — the two *capped is True* pins
    pin the over-report and move with `P16M9-03` in `P16R-K`.
35. **`P16M8-12`** (`test_verification.py:749`) —
    `test_the_product_now_has_six_agent_prompts` asserts **seven**. Renamed in `P16R-M`.
36. **`P16M10-11`** (`test_repair.py:1954`) —
    `test_the_prompt_version_census_is_one_one_two_one_one_one` holds **seven**. Renamed
    in `P16R-M`.
37. **`P16M11-10`** (`test_public_corpus.py:73`) — that test pins the **current** parse
    of the `<ST>` form as golden, so it **will move when `P16R-K` lands**. Expected, not
    a regression; the row's brief says so.

**The ADS double's leniencies, recorded so a drill against it is not overread.**

38. **`P16M2-06`** (`protocol.py:185`) — the client names **twenty** ADS states, the
    double **sixteen**; a target in `EXCEPTION` cannot be driven against the double, and
    each side's count is pinned by its own test.
39. **`P16M2-07`** (`symbols.py:292`) — the double stores a written value **decoded** and
    re-encodes it on read, so it does not always return the bytes it was given. A drill
    that reads bytes back off it is not a drill against a runtime.
40. **`P16M2-08`** (`server.py:460`) — the double is **lenient where the client is
    strict**, and every test measured the client against the double: `respond()` checks
    the Net ID, the port and the command id and nothing else, and `info_entry` answers
    `0xF005`/`0` for every symbol, which one test pins as if it were a runtime's answer.
    `P16-K`'s bench is where that would show.

**Product residues with no fix scheduled.**

41. **`P16M1-21`** (`run.py:563`, safety-critical) — `DEF-69`'s executor half:
    `check_names` is correct, the seam is upstream in `P16R-C`.
42. **`P16M8-08`** (`smv.py:3940`) — `INVARSPEC`/`PSLSPEC` are emitted verbatim and are
    unreadable by `parse_output`; the fix is `P16M10-06`'s, inside `P16R-J`.
43. **`P16M8-09`** (`smv.py:2680`) — a poisoned tail's instances never enter the model.
    Sound, but the reason names no construct.
44. **`P16M8-10`** (`verification/store.py:73`) — `write_report` has no `finally` and
    uses a fixed `.tmp` name: the same family `P16R-F` fixes elsewhere, left here.
45. **`P16M8-11`** (`test_smv_translation.py:929`) — the four timer *semantic* tests are
    substring pins; the simulation shape exists only in the probe.
46. **`P16M8-13`** (`smv.py:4143`) — `TP_clk`'s expiry convention is stated in `0126` D5
    (see item 6); the authority is not cited at the code.
47. **`P16M9-11`** (`sources.py:351`) — a selected id the store does not hold previews as
    empty, with no marker.
48. **`P16M10-07`** (`formalize.py:166`) — `code_identifiers` is a bare-word set, so a
    variable named `X`, `F`, `G` or `U` can never be named in a property.
49. **`P16M6-08`** (`app.js:46`) — seven comment sentences describe a page that no longer
    exists.
50. **`P16M7-15`** (`app.js:7839`) — the page composes no `NOT_READY` sentence; the
    replay's own *"Press Import again"* is unreachable.
51. **`P16M3-21`** (`replay.py:948`) — **`0149` SO-1's resampling half, answered as a
    no-finding**: a `wait` in ms becomes `ceil(ms / cycle_time_ms)` cycles, so a pulse can
    only be lengthened to the next cycle boundary and never dropped; the whole elapsed
    wait is carried across unchanged samples; and the change-only rule drops nothing
    without a deadband. With one it drops a ramp — that is `P16M3-05`, fixed in `P16R-H`.
    The blueprint's *"resamples the series to the PLC cycle time"* is `P16-L`'s marker
    (see item 55's sibling in D21).
52. **`P16M9-05`** (`serializer_twincat.py:386`, safety-critical) — pre-`0124` line maps
    still carry `lf`; **re-ingest after upgrade is a release note `P16-L` owes**.
53. **`P16M11-15`** (`BackendSupervisorResolutionTests.cs:45`) — three frozen C# pins
    worth the 6.0.0 gate's eye, and five stale line cites. `frontend/**` is frozen; this
    is the whole of the finding.
54. **`P16M12-06`** (`0124:74`, safety-critical) — `0124` D2's
    **re-ingest-after-upgrade consequence is owned nowhere** and `[Unreleased]` is empty.
    An obligation on `P16-L` (SO-2 below).
55. **`P16M13-15`** (`CHANGELOG.md:7`, safety-critical) — **the 4.0.0 declaration list,
    record-only**, collected because `P16-L` has no brief and nineteen of the twenty
    records `0140`–`0159` hand it something. It is SO-2 below, in full.

## The intake, discharged

Every `INTAKE.md` Part 1 item and Part 2 row carries its own outcome **in that file** —
an outcome line under each of the nineteen, an `Outcome` column on the twenty-one-row
register — written by this block. In summary:

- **All nineteen confirmed defects were re-derived** by `P16-M1` against `e8ccccb` and
  **every one reproduces**; three were narrowed in the re-derivation (C31, C36, C38).
  **None has stopped reproducing.** Six are on the controller-write path and are
  safety-critical; all six are owned by `P16R-A`, `P16R-B` or `P16R-C`.
- **Every Part 2 row leaves carried, answered or evidence-only.** The register hand-offs
  resolve as: `0149`-SO1 → `P16R-H` plus D23 item 51; `0150`-SO3 → **D11**; `0150`-SO4 →
  the `bullet-census` candidate; `0151`-D2 → answered (`P16M4-05`, D23 item 26);
  `0153`-SO2 → answered (`P16M7-10`, item 28); `0153`-SO3 → the `bullet-page-facts`
  candidate; `0154`-SO1 → `P16M11-15` (item 53); `0154`-SO3 → **D10**; `0155`-a →
  dissolved (`P16M6-03`, item 29); `0155`-c → evidence-only, as the register says;
  `0155`-SO2 → discharged (`P16M7-09`, item 27); `0156`-ctx → evidence, applied;
  `0158`-oos → answered (`P16M9-12`, item 25); `0145`-SO2 → `P16R-A`'s prose fixes;
  `P15`-dispositions → the records lens, `P16-M12`/`P16-M13`; `P16-J`-drill →
  informational.
- **The three open register entries** leave owned, not closed: `DEF-64` → `P16R-M`,
  `DEF-67` → `P16R-D`, `DEF-69` → `P16R-C` (**D20**).

## Consequences

- **Sixteen new board rows and one re-pointed row.** Phase 16R exists; `P16-L`'s `dep:`
  now names `P16R-Z`, so **4.0.0 is not cut until the wave closes**.
- **Sixteen briefs on disk** under `docs/plans/v2/`, all sixteen passing
  `brief_check validate`, fifteen `precheck`-clean at authoring and `P16R-Z`'s two
  board-state facts pinned to the commit that holds them.
- **Ten of the sixteen rows take a decision record at execution:** the **eight**
  safety-critical rows `A`, `B`, `C`, `D`, `E`, `G`, `K`, `L` under `0020` D6, plus
  `P16R-J` (`0126`'s shape, for D13's and D16's semantic choices) and `P16R-O` (an
  envelope edit under `0127` D3's discipline). Each brief names the record it will write.
- **`CLAUDE.md` gained two sentences** (D10) and nothing else.
- **The register gained three owner lines** (D20); **the board gained thirty-one
  candidate bullets and four corrections** (D21, D12).
- **Nothing was fixed by this block.** Not one line of product code, not the one-line
  prose fixes the gate approved: they execute in their own contexts under their own
  briefs (`0085` D2), which is `0160` D5's separation and the whole reason the gate is a
  row of its own.
- The next session opens `P16R-A` with a fresh context and its brief as the only input.

## Standing obligations this record opens or leaves standing

1. **The gate checklist carries D11's wide producer question.** *Any per-job path a task
   or a route writes under the data directory is an accumulating producer, and needs the
   record's retention sentence.* It is asked at every gate that declares a new per-job
   path, until a record retires it. Note what it does **not** do: no retention rule
   exists for any of the eight producers (`0038` D4, extended five times, the fifth at
   `0150` D2), and this question does not create one.
2. **What `P16-L`'s changelog owes**, collected here because `P16-L` has no brief and the
   list otherwise lives across twenty records (`P16M13-15`, `P16M12-06`, `P16M13-13`,
   `P16M13-16`):
   - `DEF-61` closed — stale excerpts left out and named on the preview, in
     `/context/text` and on the page; the capped marker no longer counted as a unit
     (`0140` D5, `0141`).
   - The sixth agent prompt: simulation cases drafted from the approved list and the
     selected code, draft-then-approve, a stale file refusing the draft (`0142` D7,
     `0143`).
   - The `/sitl/run` executor behind six refusals; the seventh accumulating producer
     `sitl-runs/`; a run leaving the controller as it left it (`0144` D7/D10, `0145`).
   - Telemetry replay from a registered folder; the seventh prompt; the eighth producer
     `sitl-replay/`; resampling done at run time against the live clock rather than at
     import (`0149` D4/SO-2, `0150`).
   - The page's sixth section and its four panels; the page's first Cancel controls;
     `DEF-66` fixed so a cancelled running job answers `running` and turns `cancelled` at
     its next checkpoint (`0146`, `0151` D3, `0152`, `0155`).
   - `DEF-67` and `DEF-69` open on the controller-write path — **now owned by `P16R-D`
     and `P16R-C`, so the entry states their state at the cut** — and `DEF-68` resolved
     with one frozen C# test amended (`0152` D7, `0154`, `0157`).
   - 4.0.0's accept-when and the drill's result (`0156` D1, `0157` D1 superseding D2's
     method).
   - `DEF-62` closed — the seed cap by id order, the measured batch width 495, the
     pairwise edge fetch (`0159`).
   - **The counts as of `854667e`:** census 113, prompts 7, registrations 10, producers
     8, envelope 37 paths and 47 schemas, `API_VERSION` unmoved at `1.0.0`. **Every one
     of these moves in the wave** — `P16R-A`, `-D`, `-F`, `-G`, `-L` each mint a code and
     `P16R-E` and `-O` open the envelope — so `P16-L` re-derives them at the cut and does
     not copy these.
   - The seven prompts re-read as a set (`0149` SO-2).
   - The tags pushed at `0129` (`P16M13-13`) — `README.md` and `ROADMAP.md`'s stale
     "local" sentences are `P16R-N`'s, the `CHANGELOG` history is not edited.
   - `BLUEPRINT_V2_5.md` section 5 panel 5's marker and section 9.3's resampling
     sentence trued (`0149` D4, `0152`, `0155`, `0156`, and `P16M13-16`'s candidate).
   - `P16M12-06`'s re-ingest-after-upgrade note (D23 item 54).
3. **`P16R-C` opens with a halt, not an edit** (D6): which deploy inventory qualifies a
   bare name is undetermined, and the row puts it to the operator before touching a file.
4. **`P16R-L` verifies the installed CLI's flags before it edits anything, and halts if
   no tool-restriction flag exists** (D14). The two facts this gate did not measure — the
   CLI's print-mode tool defaults and its flag spellings — are settled inside that row,
   on the operator's own instruction, and are not deferred to `P16-K`.
5. **`P16R-O`'s served-versus-frozen comparison for error codes is deferred in writing**
   (D17) and its own record carries the deferral.
6. **Left standing, untouched:** every obligation `0145`–`0160` left open, including
   `0149` SO-2 (`P16-L`), `0157` SO-3 (`P16-K`), `0158`'s, and `0160` SO-1's rule that a
   later record handing `P16-M` something new appends it to `INTAKE`'s register with an
   owner rather than to a record alone.
