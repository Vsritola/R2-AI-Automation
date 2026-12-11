# 0109 — The engine runs: a second spawn site is safety-critical, the counterexample carries whole states, and the settings take their own row

- **Date:** 2026-08-27
- **Status:** accepted
- **Block:** none. This is a **gate session**, in the shape `0094` and `0107` used: it
  authors `docs/plans/v2/P14-F.md`, answers the questions that block would otherwise have
  halted on, and adds one board row. It writes **no product code** and ticks **no row**.
  `P14-F` executes against it in a fresh session (`0085` decision 2's precondition is met
  by this record and that brief existing on disk before the boundary).
- **Model:** Opus 5 — `0080` decision 5's default. Decision 1 puts `P14-F` itself at the
  frontier floor; this authoring session changes no safety-critical surface and needs no
  escalation. No gate failed, so the two-fix budget was never opened.
- **Helper agents:** the question was **not put** this session. This session's standing
  instructions forbid the Agent and Workflow tools absent an explicit ask, and the operator
  did not ask — the same condition `0099`–`0102` and `0107` cite for *not put*, and
  therefore **not** a decline: the run does not advance. Ultracode was ON and does not
  override the standing instruction. Four gated questions **were** put, in plain language
  with pros, cons and a recommendation each, and all four were answered — see decisions 2,
  3, 4 and the note under decision 5.
- **Supersedes / amends:** it **amends `0107` decision 7** in two respects, both narrow and
  both stated rather than left to be reconciled. (a) That decision's eleven-row table names
  **`P14-G` alone** as safety-critical; decision 1 below adds **`P14-F`**, on a surface
  `0107` did not weigh. (b) The table becomes **twelve rows** — decision 2 adds `P14-F2`.
  Nothing else in `0107` moves, and `0108` is untouched in full: its declared shape is
  produced here exactly as declared. It **answers** `0087` decision 7's standing halt for
  the verification settings (decision 4). It **corrects a loose phrase** carried in three
  briefs' `forbidden` lists (decision 5). It does **not** open the HTTP envelope — see
  *What this record does NOT decide*.
- **Related:** `0107` (the 3.0.0 gate; decisions 2, 4 and 7), `0108` (the envelope this
  block produces into — decisions 2, 4, 5 and 6 are the shape, unmodified), `0029`
  decision 3 (**the** process-spawning record; its constraint list is decision 1's whole
  substance), `0070` decisions 2 and 3 (the resolve seam and its digest pin), `0096`
  decisions 1 and 7 (the counted summary; the reserved `unverifiable`), `0090` decisions 1
  and 3 (`/config/llm`'s shape, the store's read-versus-write split), `0087` decision 7
  (the one-file bound decision 4 answers), `0038` decision 4 / `0096` decision 5 (retention
  deferral — decision 4 keeps it untouched), `0031` decision 5 (untrusted content),
  `0085` decisions 2 and 3, `0080` decisions 2, 3 and 5, `0095` (pushes paused; why this
  session commits locally).

## Context — measured this session, base commit `5a72e19`

Working tree clean, **ahead 76** of `origin/main`, pushes paused under `0095`.
`PENDING_CI_RECORDS.md` carries **no** `### OPEN` heading — the grep exits 1 with empty
stdout, which is the passing absence. `P14-A`, `P14-B`, `P14-C`, `P14-D` and `P14-E` are
all `[x] done`; `P14-F`'s three deps are therefore satisfied and it is the first
unsatisfied row. `PINNED_ASSETS` carries its one `NuSMV` entry and `vendor/nusmv/NuSMV.exe`
is on disk.

Nine facts were derived first-hand before this record was written, and four of them are
what shaped it. They are restated in `docs/plans/v2/P14-F.md`'s `facts` block with a
`rederive` command each, so the executing session re-runs them rather than trusting this
paragraph.

## Decision 1 — `P14-F` is **safety-critical**: it opens the backend's second child-process site

**`0107` decision 7 named `P14-G` and only `P14-G`.** That was right about `P14-G` — a
fourth agent system prompt — and it missed this, because the gate was weighing prompts and
not processes.

**The fact, measured rather than argued.** `create_subprocess` appears in exactly one file
under `backend/app/`: `backend/app/llm/provider.py`, once in prose at line 364 and once as
a real call at line 379. `backend/app/verification/engine_binary.py:9` states the same
thing as a promise — *"`_run_cli` is the only place the backend starts a child process"* —
and `P14-B`'s own exit criterion greps that module for the process-starter's name and reads
a **non**-match as its passing result. `P14-F` is the block that makes that sentence false.

**`0029` decision 3 is titled `(SAFETY-CRITICAL)` and says of exactly this:
*"Process-spawning constraints. This is the new safety-critical surface."*** So this is not
a new designation invented here; it is an existing one arriving at its second instance.
`CLAUDE.md` and `run-block` §5 make such a surface a **mandatory halt** and a decision
record however reversible the change looks (`0020` decision 6, re-expressing `0008` §2.2
rule 3). This record is that record, taken at the gate rather than mid-session, which is
what the operator chose when the question was put.

**And this instance is not merely the second — it is the first where untrusted content
reaches the child.** The CLI provider's `argv` is entirely product-built; the prompt goes
in on stdin precisely so it is never an argument. The SMV model text `P14-F` hands NuSMV is
**derived from ingested project content**, which is the class of input `0031` decision 5
governs. `engine_binary.py`'s docstring says of itself that *"nothing here reads caller
input, a request payload, or ingested project content"* — true of the resolver and about to
stop being true of the runner beside it.

**Consequences, each binding on `P14-F`:**

- **Model routing: the frontier floor** (`0080` decision 5, `run-block` §5's list).
- **Every constraint in `0029` decision 3's list is re-satisfied at the new site, and the
  brief's exit criteria assert each one separately** rather than asserting "it follows
  `_run_cli`". A shared helper was considered and rejected below.
- **The model text is a file, never an argument.** NuSMV takes a model path; the path is
  product-derived under the data root and the content never appears in `argv`. This is the
  same rule as the prompt-on-stdin one, applied to the medium the engine actually accepts.
- **No `CREATE_BREAKAWAY_FROM_JOB`, now or later** — the WPF supervisor's Job Object with
  `KILL_ON_JOB_CLOSE` is what makes the child die with the backend, and a spawn that opts
  out of it leaves NuSMV running after the product exits. This is not hypothetical here:
  the `P14-D`/`P14-E` evidence sweeps orphaned a NuSMV process behind a `timeout.exe`
  wrapper that did not reap it.
- **A hard timeout bounds the run and the child is killed on expiry**, and on expiry the
  item is reported rather than the job failing — §4.7's own text, and decision 6 below.
- **Any deviation from this list is a halt**, not an in-flight decision, whatever §6.4
  would otherwise allow.

**Why not extract a shared spawn helper from `_run_cli` and call it from both.** It was the
obvious move and it is refused. `_run_cli` is inside `backend/app/llm/` and its every
constraint is documented against *that* caller — a minimal environment chosen for the CLI's
needs, a neutral cwd whose reason is `DEF-36`, stdin as the input channel. Generalising it
would put a safety-critical surface's guarantees behind a parameter list, where a later
caller satisfies the signature and not the reasoning. Two sites, each stating its own
constraints against its own child, is more code and less rope. `0029` decision 3's list is
the shared thing, and it is shared as a **record**, which is the form that cannot be
partially satisfied by accident.

## Decision 2 — the two settings take their own row, `P14-F2`; `P14-F` builds the runner

**The question put at the gate, and the answer.** `P14-F`'s row, as `P14-D`'s D-3 and
`P14-E`'s D-1 successively wrote it, makes one block responsible for the engine runner, the
counterexample parser, the report merge, the first `unverifiable`, a new declared `/config`
path, a second stored configuration file and a settings-page panel. The operator was asked
whether to split and answered **split**.

**The reason that decides it.** Decision 1 makes `P14-F` a safety-critical surface. The
settings half opens the **frozen HTTP envelope**, which is independently halt-grade. A
session that halts on the envelope question part-way through building a process-spawning
site is the worst available shape: the halt is correct, and it ends the session with a
half-built safety surface uncommitted. Splitting removes that intersection entirely.

**`P14-F2`** — lane L2, `dep:P14-F` — carries `verification_timeout_seconds` and
`scan_time_ms`: the `/config` path, the stored file, the settings-page panel, and the
substitution of the stored values for the constants at the runner's call site. Its brief is
**not** authored here; it is authored at its own gate, when the runner exists and its call
site is a fact rather than a plan.

**The con, stated rather than softened, because two earlier gates answered otherwise.**
`P14-D`'s D-3 and `P14-E`'s D-1 both say, in the row and in their briefs, that the settings
land **at `P14-F`**. After this record that sentence is literally false, and a later reader
finding the row text and the board disagreeing is exactly the harm `CLAUDE.md`'s
`SessionStart` bullet exists to prevent. Two things close it. **First**, both gates were
asked *"here or later"* and neither was asked *"or later still"*: each argued only that a
setting shipped **before** an engine exists is an adjustable value that adjusts nothing, and
that argument is untouched — `P14-F2` follows `P14-F`, so the engine exists. **Second**, the
reassignment is written where the obligation now lands, in this session's own commit:
`P14-F`'s row text is edited to hand the two settings to `P14-F2`, and `P14-F2`'s row
carries the full hand-over. That is the discipline `P14-D` and `P14-E` each used for the
same pair of settings, applied a third time.

**What does not change.** The enforcement of the timeout is `P14-F`'s, using
`DEFAULT_ENGINE_TIMEOUT_SECONDS` as the bound until `P14-F2` makes it adjustable. §4.7 is
satisfied at `P14-F` — the run is bounded and the reason is reported — and `P14-F2` changes
who chooses the number, not whether there is one. The same holds for `DEFAULT_SCAN_TIME_MS`,
which `P14-E` already threads through `translate_pou` as a keyword.

## Decision 3 — the counterexample stores the **whole valuation** in every state

**NuSMV prints only what changed.** Measured in the spike's own transcript: state `1.1`
carries **11** assignments and state `1.2` carries **4**, and the four are the symbols whose
values differ. A parser that stores what it read stores a delta.

**Answered: each stored state carries every symbol, unchanged values carried forward from
the previous state.** The first state is complete as printed; each later state is the
previous one overlaid with what the engine printed for it.

**Why.** `P14-I` feeds this trace to the Repair agent and `P14-H` shows it beside the
report. A delta makes both consumers reconstruct the state, each able to get it wrong in
its own way — and `0107` decision 3 refused to flatten the counterexample into `notes`
precisely so the Repair agent would not be *"parsing English back into states"*. Storing a
delta hands it a different reconstruction problem for the same reason. `0108` decision 4
fixed `states` as an ordered array of assignment lists and did not say which; this is that
determination, made once, here, rather than in flight.

**The cost is named.** Reports grow by roughly the symbol count times the state count — the
spike's own two-state CTL trace goes from 15 stored assignments to 22. Reports accumulate
one file per job with no retention rule (`0096` decision 5, extending `0038` decision 4), so
this makes an already-growing store grow faster. That deferral is unchanged and this record
does not reopen it; it is noted so the next block that does reopen it has the number.

**Pinned, not trusted.** `P14-F`'s exit criteria assert the property directly: a state whose
printed assignment list is shorter than the first state's still round-trips every symbol,
and the value carried forward is the previous state's and not a default.

## Decision 4 — `verification-config.json`: a second fixed-key file, and `0087` decision 7's halt is answered

`backend/app/config_store.py`'s own docstring is a standing halt: *"if this store ever needs
more than one file, or a file whose size grows with use, that is a fourth accumulating
producer, `0087` decision 7 does not cover it, and the block proposing it halts and takes its
own record."* The question was put at the gate against three options and answered: **a second
fixed-key, self-overwriting file.**

**Why it is the right answer and not merely the chosen one.** What `0087` decision 7 bounds
is *accumulation* — one file per job, per session or per project, or a file that grows with
use. `verification-config.json` is none of those: fixed name, rewritten whole through the
same write-to-sibling-then-`os.replace` path, with at most one stale `.tmp` sibling in the
kill-between-write-and-replace case. `0038` decision 4's deferred retention policy covers the
producers that **do** grow and is untouched by this.

**The two rejected options, with what was actually wrong with them.** Folding the values into
`llm-config.json` was rejected because `GET /config/llm` reports that file's whole `saved`
block to the page: two verification numbers would appear inside the provider panel's saved
view, which is wrong on the wire and would need the view narrowed — more contract movement,
not less. Environment-variables-only was rejected because `P14-E`'s entire warrant for the
scan time is that a customer whose PLC scans at 20 ms gets every timing verdict wrong by a
factor of two unless they can correct it, and an engineer on the shop floor cannot set a
Windows environment variable and restart a backend. That is the case `0090` already rejected
for the provider settings, on the same reasoning.

**The shape, carried forward verbatim from `P14-D` and `P14-E` so `P14-F2` invents none of
it:** `extra="ignore"` on the read model and `extra="forbid"` on the request model —
`0090`'s read-versus-write distinction unchanged; every failure reads as empty rather than
raising, as `read_config` already does; both fields integer `> 0` on the `gt=0` pattern
`LlmConfigRequest.context_length` uses; defaults `DEFAULT_ENGINE_TIMEOUT_SECONDS` and
`DEFAULT_SCAN_TIME_MS`, both **measured** and neither picked.

**This authorises the store and not the address.** See *What this record does NOT decide*.

## Decision 5 — `VerdictStatus` stays three-valued; the engine's vocabulary is its own

Three briefs carry the line *"`VerdictStatus` stays three-valued. `P14-F` opens it"* in their
`forbidden` lists (`P14-C`, `P14-D`, `P14-E`). The first half is right and the second half is
a loose reading, corrected here before a session acts on it.

**The two vocabularies are already different, and that is measured.**
`backend/app/verification/models.py:46` declares
`VerdictStatus = Literal["pass", "fail", "unknown"]` — the vocabulary the **agent's reply**
is validated against. `backend/app/routes/verify.py:261` declares the item's
`status: Literal["pass", "fail", "unknown", "unverifiable"]` — the **wire** vocabulary,
four-valued since `0087` decision 3.

**`0096` decision 7's reasoning is entirely about the agent**, in its own words: *"a model
that answers `unverifiable` fails validation and is retried"*, because *"I read it and could
not tell"* is `unknown` and belongs to a language model, while `unverifiable` is a statement
a formal engine makes about the language. Widening `VerdictStatus` would let the agent emit
the fourth value and destroy that distinction — the opposite of redeeming the reservation.

**So `P14-F` redeems `unverifiable` on the wire without touching `VerdictStatus`.** The
engine's verdict is carried in the engine's own type inside the verification package, and
the merge happens where the wire item is built. `backend/app/verification/models.py` is
therefore **forbidden** to `P14-F`, and the three briefs' phrase is superseded by this
paragraph rather than by an edit to those frozen documents.

## Decision 6 — the merge, the recount, and the three ways the engine reaches no verdict

`0108` decision 2 fixed the merge rule *"so `P14-F` does not decide it in flight"*. It is
not re-decided here. Three things it did not settle are settled now, because each is a
question the machine asks and the rule does not answer.

**(a) `summary` is recounted from the merged items.** `build_report` today calls
`count_claims(claims)` — the **agent's** claims. That is correct at 2.0.0, where items and
claims are the same set with the same statuses. After the merge they are not: an item the
engine moved to `unverifiable` or flipped to `fail` would be counted under its superseded
status, and `summary` would disagree with the list beneath it. `0096` decision 1's rule is
that the summary is counted **from `items`**; this makes the code say what the rule already
said. `summary.total` still means *"requirements checked"* and still equals the approved
requirement count, because the merge changes statuses and never the item set — the
one-to-one invariant `0108` decision 2 rests on is untouched.

**(b) `unverifiable` is emitted when the engine could not read the code, never when it had
nothing to read.** `0108` decision 2 lists three ways the engine reaches no verdict — the
requirement is not formalizable, the POU is outside `P14-C`'s subset, the engine did not
run — and says the item is then what 2.0.0 produced, `producer` `"agent"`. It also says
`unverifiable` is emitted *"only in `BLUEPRINT_V2_5.md` §9.2's sense: a construct outside the
defined subset"*. Read together those two sentences appear to give the middle case two
answers. **They do not, and the distinction is the whole point of §9.2's word
*reported*.** `unverifiable` is a **finding about the code** — the engine was asked a
question it could not answer *because the language is outside the subset*, and §9.2 requires
that be reported rather than silently skipped. The other two cases are not findings about
the code at all: no property was ever posed, or no engine was present. So:

- **no `formal_property`** → `producer` `"agent"`, status unchanged. Nothing was asked.
- **engine absent or engine failed to start** → `producer` `"agent"`, status unchanged.
  Nothing could be asked.
- **a property was posed and the POU is outside the subset** → `producer` `"engine"`,
  status `unverifiable`, `notes` naming the construct and the classifier's own reason.
- **a property was posed and the run was killed at the timeout** → `producer` `"engine"`,
  status `unverifiable`, `notes` naming the bound. §4.7's *"partial results plus the reason
  are reported"*, and `P14-D`'s D-3 hand-over says exactly this.
- **a property was posed and the engine answered** → `producer` `"engine"`, status from the
  engine, the agent's superseded verdict preserved in `notes` as a sentence, and a
  `counterexample` when it was refuted.

**(c) The exit code is not the verdict.** NuSMV exits **0** on a run in which two of four
specifications are **false** — measured in the spike transcript, `NUSMV-EXIT=0`. The verdict
is parsed from the `-- specification … is false` / `is true` lines. A runner that read the
exit code would report every refuted property as a pass. This is stated in a record rather
than only in a comment because it is the single most inviting mistake in the block.

## Decision 7 — `P14-F` does **not** depend on `P14-G`; the property has a producer today

`Requirement.formal_property` is null on all 32 fixture requirements and `0107` decision 7
gives its **LLM** producer to `P14-G`, which is not among `P14-F`'s deps. Read quickly, that
says `P14-F` builds a runner nothing can reach — a counterexample producer with no live
input, which would make `0108` decision 6's *"the gap is one block wide"* false.

**It is not so, and this was verified rather than reasoned.** `POST /requirements` accepts a
whole `RequirementSet`, whose `Requirement` carries `formal_property` as a real nullable
field. A set posted with a property validates and is stored:

```
RequirementSet.model_validate({... "formal_property": "AG !(a & b)" ...})
  -> requirements[0].formal_property == 'AG !(a & b)'
```

That route is *"the only operation in the product that may store an approved set"* and
*"the only thing that reaches this route is a person acting on the served page"*
(`0101` decision 4). **A human-supplied formal property is therefore §9.2's human review
step in its most basic form, and it works today.** `P14-G` adds the drafter that proposes
one; `P14-H` adds the page that edits it before it runs. `P14-F` needs neither to produce a
real counterexample end to end, and its `dep:` list is correct as `0107` wrote it.

## Decision 8 — the engine's absence is a first-class path, and it is the dev-checkout default

`resolve_engine_binary()` returns **`None` in this working tree**, run this session. The
resolver tries the frozen payload's `bin/` (absent — not frozen), then
`resolve_data_dir()/bin` (empty), then `PATH` (no NuSMV). `vendor/nusmv/NuSMV.exe` is in the
repository for the **installer** to place; nothing in a dev checkout puts it where the
resolver looks.

**So the runner's most common state during development is "no engine".** That is not an
error and must not fail the job: per decision 6 the items stay agent-produced and the report
is exactly what 2.0.0 produced. `P14-F`'s exit criteria assert this arm directly, and the
brief requires the **real** end-to-end arm as well — the executing session places the binary
where the resolver finds it, records how, and the evidence carries both runs. A block that
tested only the absent arm would ship an unexercised engine, which is the shape `DEF-43`
already cost this project once: *"a packaging check that does not execute the artifact
proves nothing."*

## What this record does NOT decide

- **The HTTP envelope does not open here.** `P14-F2`'s `/config/*` address was **not** put
  at this gate — the store was, and only the store. A new declared path opens
  `contracts/openapi.json` and edits
  `test_envelope_freeze.py::test_the_only_config_path_is_the_one_the_record_authorises`,
  whose own docstring says *"a second path under this prefix appearing without a record
  fails here"*. That record is `P14-F2`'s own gate to write, exactly as `P14-D` and `P14-E`
  each reserved it. `P14-F` adds **zero** declared paths and `contracts/**` is forbidden to
  it.
- **`API_VERSION` does not move.** `0107` decision 3 makes moving it a halt and `0108`
  decision 7 re-derived it; nothing here disturbs either.
- **The retention policy for the report store.** Decision 3 makes reports larger and says
  so; `0038` decision 4 / `0096` decision 5's deferral stands.
- **`TraceabilityMatrix.proof_results`** stays declared and empty — `0108` decision 3, and
  its re-add point is still the candidate row that record named.
- **`P14-F2`'s brief.** Authored at its own gate, per `0080` decision 3 and `run-block`
  §1.3's author-then-execute split.
- **Whether the engine should run per requirement or per POU with several properties at
  once.** `P14-F`'s brief makes this an in-flight determination under §6.4 — it adds no
  public contract and is reversible — and requires the choice be named with the test that
  pins it.

## Standing obligations this record opens or leaves standing

1. **`P14-F2` is unbriefed**, by design. Its gate answers the address question above.
2. **The three `P13-M` obligations are unchanged and still owed** — the `v2.0.0` tag push,
   the stale `dist/` tree, the unmeasured 2.0.0 installed-file counts. Nothing here
   discharges any of them.
3. **`ROADMAP.md`'s 3.0.0 row said *eleven rows*** and is corrected to twelve in this
   session's commit, derivation-dated per `0077`.
4. **The three briefs carrying *"`P14-F` opens it"* about `VerdictStatus`** are frozen
   documents and are **not** edited. Decision 5 is the correction, and a reader who reaches
   those lines reaches this record through `P14-F`'s brief.
5. **Pushes remain paused under `0095`.** This session commits locally and the tree ends
   clean. **No ahead-count is stated here**, and the first draft of this line stated one
   and was wrong within the same session: it said `ahead 77`, and RC-1's follow-up commit —
   citing the brief's SHA, which cannot exist until the brief is committed — made it 78
   before the session ended. That is `run-block` §3's rule arriving in a decision record
   rather than a closure report: *a count written into a report is stale the moment the
   next commit lands*. Re-derive it with `git status -sb`.
