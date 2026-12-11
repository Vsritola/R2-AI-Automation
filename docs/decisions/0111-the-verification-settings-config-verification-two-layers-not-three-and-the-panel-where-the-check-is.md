# 0111 — The verification settings: `/config/verification`, two layers and not three, and the panel where the check is

- **Date:** 2026-08-27
- **Status:** accepted
- **Block:** none. This is a **gate session**, in the shape `0094`, `0107` and `0109` used:
  it authors `docs/plans/v2/P14-F2.md`, answers the one question `0109` reserved to this
  gate and the three the brief would otherwise have posed, and edits one board row's
  `spec:` pointer. It writes **no product code**, declares **no path** — it authorises
  one — and ticks **no row**. `P14-F2` executes against it in a fresh session, which is
  the answer the operator gave to this gate's fourth question and is `0080` decision 3's
  frozen boundary besides. `0085` decision 2's precondition is met by this record and
  that brief existing on disk before the boundary.
- **Model:** Opus 5 — `0080` decision 5's default. `P14-F2` is lane L2 and touches no
  surface on `run-block` §5's list, so it is not at the frontier floor `0109` decision 1
  put `P14-F` at; this authoring session changes nothing executable at all. No gate
  failed, so the two-fix budget was never opened.
- **Helper agents:** the question was **not put** this session. This session's standing
  instructions carry *do not call the Agent tool unless the user requested it* and *do not
  use workflows or deep-research unless the user requested it*, and the operator did not
  ask — the same condition `0099`–`0102`, `0107` and `0109` cite for *not put*, and
  therefore **not** a decline: the run does not advance and still stands at fifty-seven,
  where `0097` put it. Ultracode was ON and does not override the standing instruction.
  It was said in the gate message rather than spending one of four `AskUserQuestion`
  slots on a foregone conclusion. Four gated questions **were** put, each in plain
  language with pros, cons and a recommendation, and **all four came back on the
  recommended option** — the fifth time that has happened.
- **Supersedes / amends:** nothing is superseded. It **discharges** the one question
  `0109`'s *What this record does NOT decide* reserved by name — *"`P14-F2`'s `/config/*`
  address was not put at this gate … That record is `P14-F2`'s own gate to write"* — and
  `0110`'s *What this record does NOT decide* repeated unchanged. It is therefore **the
  record** that `test_the_only_config_path_is_the_one_the_record_authorises` asks for in
  its own docstring: *"a second path under this prefix appearing **without a record**
  fails here"*. `0109` decision 4 already settled the **store** and is not reopened here;
  this record settles the **address**, the **layers**, the **response shape** and the
  **panel**, which are the four things it left. `0110` decisions 6 and 7 are inherited as
  facts and are not amended.
- **Related:** `0109` (decisions 2 and 4 — the row's creation and its store), `0110`
  (decisions 6 and 7 — the timeout is not hypothetical, and the two call sites), `0090`
  (decisions 1, 2, 3 and 4 — `/config/llm`'s address, its two schema files, its
  three-part view and its read-versus-write split; every decision below is measured
  against it), `0087` decision 7 (the one-file bound `0109` decision 4 answered),
  `0038` decision 4 / `0096` decision 5 (the retention deferral, untouched),
  `0032` decision 2 (environment variables as the configuration mechanism — decision 2
  below adds none), `0101` decision 7 (nothing on the page is renumbered),
  `0075` decision 2 (`/settings` is retired and is not the home for this),
  `0107` decision 3 / `0108` decision 7 (`API_VERSION` does not move),
  `0080` decisions 2, 3 and 5, `0085` decisions 2 and 3, `0060`, `0020` decision 6.

## Context — measured this session, base commit `6ef62b9`

`P14-F` closed locally at `6ef62b9`; the engine runs, and both numbers it runs against
are constants. `P14-F2`'s row (`PROGRESS.md`, created by `0109` decision 2 at `f442bca`)
says of its own address, in bold, that it **is not pre-approved and is halt-grade at this
row's own approval gate**. That is the question this record exists to answer.

What is on disk at `6ef62b9`, each checked first-hand rather than taken from the row:

- **`/config/llm` is the only declared path under the prefix.** `contracts/openapi.json`
  declares 26 paths and exactly one begins `/config/`. `test_envelope_freeze.py:1152`
  asserts `config_paths == [CONFIG_PATH]` against a single-element list, and
  `CONFIG_PATH` is spelled `/config/llm` in **two** test modules
  (`test_envelope_freeze.py:1140`, `test_config_route.py:36`).
- **The mutation vocabulary is `POST`-only and is asserted, not assumed.**
  `test_envelope_freeze.py:695` asserts `all(method == "post" for _, method in with_422)`
  and `:693` asserts `with_body <= with_422`. A body-taking `PUT` fails both.
  `test_config_declares_no_verb_the_envelope_has_never_carried` asserts the whole
  contract's verb set is `{"get", "post"}`.
- **Neither number has an environment variable today.** A census of `AUTOMATIONAI_*` in
  `backend/app` returns sixteen distinct strings — thirteen real names and three prefix
  fragments the pattern also catches — and **none** matches `TIMEOUT` or `SCAN`: empty
  output, exit 1, which is the passing shape for an absence in this repository and is
  recorded as such rather than left to be read as a failed search.
- **`DEFAULT_ENGINE_TIMEOUT_SECONDS = 600`** (`smv.py:165`) and **`DEFAULT_SCAN_TIME_MS =
  10`** (`smv.py:205`), and both reach the engine as keyword arguments already:
  `models_for_claims(...)` at `routes/verify.py:694` and `run_property(...)` at `:709`,
  which are the two sites `0110` decision 7 named.
- **The store's shape is settled and its halt is discharged.** `config_store.py` holds
  one filename constant and one `.tmp` sibling constant, writes through
  `os.replace`, and its module docstring carries the standing halt `0109` decision 4
  answered.
- **A new route on the existing config router inherits protection.**
  `main.py:168` includes `config_routes.router` with `protected_dependency`, and
  `test_auth_surface.py` enumerates `app.routes` rather than a hand-kept list, so a second
  path under this router needs **no** edit there. Stated because the opposite would have
  been a silent hole.
- **`#provider-error` is not a boxed error element.** It occurs exactly once in
  `index.html` — as the element itself — and appears in none of the three `#browse-error,
  …` CSS lists at lines 181, 190 and 198. `app.js` sets its `textContent` and adds no
  `.shown` class. So the provider panel already uses a second, simpler idiom, and the trap
  those three lists carry does not apply to anything shaped like it.

## Decision 1 — the address is `/config/verification`, with `GET` and `POST`

**The question put at the gate, and the answer.** Three addresses were offered —
`/config/verification`, `/config/engine`, `/config/verify` — with the observation that
names in `contracts/openapi.json` are frozen once declared and only a record moves them.
The operator answered **`/config/verification`**.

**Why it is right and not merely chosen.** The two settings are not both about the
engine. `verification_timeout_seconds` bounds the checker; `scan_time_ms` is an
assumption about the **PLC being modelled**, consumed by the translator in
`models_for_claims` before any engine runs. `/config/engine` would therefore be true of
one value and misleading about the other, permanently, in the one file this repository
treats as frozen. `/config/verify` collides in the reader's eye with the `/verify` job
endpoint and breaks the noun-shaped naming every other declared path under `/config`
follows. `verification` is the only one of the three that is honest about both values,
and it matches the file name `0109` decision 4 already fixed, `verification-config.json`.

**The verb pair is settled mechanically and is not a preference.** `GET` and `POST`,
never `PUT`, for exactly the reason `0090` decision 1 records for `/config/llm`: the
contract declares a `422` on every body-taking operation, and
`test_declared_error_codes_are_each_deliverable` asserts every `422` sits on a `post`. A
body-taking `PUT` fails a pin that may not be weakened, and
`test_config_declares_no_verb_the_envelope_has_never_carried` exists precisely so that
argument stops being true loudly rather than quietly if a later record introduces another
verb. It has not.

**What this authorises the executing block to edit, named so the edit cannot be mistaken
for a weakening.** `test_the_only_config_path_is_the_one_the_record_authorises` becomes an
assertion over a **two**-element sorted list naming both paths, and keeps its full force:
a **third** path under the prefix still fails it, still without a record. The two
`CONFIG_PATH` constants stay spelled as they are and a second constant joins them; the
sibling assertion `list(doc["paths"][CONFIG_PATH]) == ["get", "post"]` is repeated for the
new path rather than generalised, because a loop over both would pass if either were
wrong in the same way. `0081` decision 4's *"minimally"* holds: one path, two operations,
and nothing else under the prefix.

## Decision 2 — two layers, not three: this block adds no environment variable

**The question put at the gate, and the answer.** Whether the two numbers should also be
settable from a Windows environment variable, the way the five `AUTOMATIONAI_LLM_*`
settings are, or only from the page with the measured constant underneath. The operator
answered **page only**.

**The precedence is therefore two-layer, resolved per value:** the saved file, then the
documented constant. Not three, and the middle layer of `/config/llm`'s
environment-then-saved-then-constant chain simply does not exist here.

**Why.** `0109` decision 4's own warrant for building a page control at all is that *"an
engineer on the shop floor cannot set a Windows environment variable and restart a
backend"* — and `scan_time_ms` is the value a customer whose PLC scans at 20 ms must
correct or get every timing verdict wrong by a factor of two. An environment layer added
alongside would serve a different user (a site fixing values across many machines) at the
cost of two permanent variable names, a wider `sources` vocabulary, and the specific
failure the provider panel had to build a whole table column to make visible: a variable
set long ago silently overriding what the page just saved.

**The con is stated rather than softened.** A site that wants these two numbers fixed
centrally across many machines has no way to do it and must set them per machine on the
page. That is a real loss and it is the answer's cost, not an argument against it: nothing
in the product reads such a variable today, so this decision **adds no capability and
removes none**. `0032` decision 2 is untouched — it froze environment variables as *a*
configuration mechanism and this declines to add two more, which is not a narrowing of it.
A later record may add the layer; decision 3 below is written so that doing so widens a
`Literal` and edits no shape.

## Decision 3 — the response carries `effective`, `sources` and `saved`, and `effective` is not nullable

**Three parts survive the loss of a layer, and the reason is not symmetry with
`/config/llm`.** With two layers, `effective` looks derivable from `saved` — but only to
someone who already knows the constants. The page does not, and **must not**: a `600` and
a `10` typed into `app.js` is the same constant in two places with no gate between them,
which is the drift this repository spends most of its tests preventing. `effective` is how
the page learns the default without duplicating it. `sources` is what turns *"600"* into
*"600, the built-in default"* rather than *"600, which you saved"* — the distinction a
user checking whether their save took has no other way to make. `0090` decision 3's
reasoning, arriving at the same answer from two layers instead of three.

**`sources` is narrower here, and narrower on purpose.** `ConfigSource` carries four
members — `environment`, `saved`, `default`, `unset`. Under decision 2 neither of these
two values can ever be `environment`, and neither can be `unset` because a documented
constant always resolves. The response therefore declares its own
`Literal["saved", "default"]` rather than reusing `ConfigSource`. Reusing the wider type
would declare on the wire two states the machine cannot produce, which is the same class
of untruth `0090` decision 3 refused when it added the fourth member rather than reporting
`default` for a null. Widening it later — if an environment layer is ever added — is a
one-line change to a `Literal` and a record, which is the shape a contract change should
have.

**`effective` is declared non-nullable and `saved` is declared nullable, and this
deliberately diverges from `LlmConfigView`.** That view uses one `LlmConfigValues` class
for both halves, all five fields nullable, and it is right to: `endpoint` and
`credential_name` have no documented constant, so a null `effective` is a real and
reachable state there. Here it is not — both values always resolve to an integer greater
than zero — so one shared nullable class would declare a state the machine cannot reach.
The divergence is named rather than left for a reader comparing the two siblings to
discover: **two classes, because the two halves genuinely differ**, and the test that
holds it is a populated round-trip through the on-disk schema with nothing saved.

**Field names and constraints, fixed here so the brief invents none of them.**
`verification_timeout_seconds` and `scan_time_ms`, both integer `> 0` on the `gt=0`
pattern `LlmConfigRequest.context_length` uses, both optional and nullable on the request
because the resource is replaced whole and *"nothing saved for this value"* is a real
state (`0090` decision 2). `extra="forbid"` on the request, `extra="ignore"` on the file
model — `0109` decision 4's carried-forward shape, itself `0090`'s read-versus-write
distinction, unchanged. Two new files under `contracts/schemas/`, generated from the
models and joined to the round-trip pins, exactly as `0090` decision 2 required of
`/config/llm`'s pair; the directory holds 30 today and will hold 32.

## Decision 4 — the panel sits in section 5, above the check results, and uses the plain status idiom

**The question put at the gate, and the answer.** Section 5 beside the verification pane,
or section 4 beside the AI-provider panel. The operator answered **section 5, above the
check results**.

**Why.** The control sits with the thing it changes. A setting placed far from its effect
is the exact shape that made `/config/llm`'s panel need a *"where this came from"* table
before it was honest — someone changes a value, sees nothing happen, and has no way to
find out why. Section 5 already holds `#verification-pane`, the `Check this change`
button and the report; the panel joins them. **Nothing is renumbered and no sixth section
is created** — `0101` decision 7's convention, inherited here rather than re-decided, as
`0102` and `P13-H2` each inherited it.

**The panel follows `#provider-panel`'s idiom, and that choice avoids a trap no test can
see.** A collapsed `<details>`, a `.help` paragraph, a `toolbar` of fields, a save button,
a `<p role="status">` and a `<p role="alert">` whose text is set directly — **not** the
boxed-error idiom. `index.html` hides boxed error elements through three explicit id
selector lists (lines 181, 190, 198); an element added to the markup and omitted from them
has no `display: none` rule at all and renders as an empty bordered box on every page
load, forever. There is no JavaScript runner (`0018` constraint 3) and no renderer in the
test suite, so every unit test passes with it on screen. `#provider-error` is already
outside those lists and is styled as an ordinary paragraph, so copying it inherits the
safe shape rather than the trap. The block's own CSS rules for the new panel are named in
the brief's write set for the same reason.

**The help text says what lowering the timeout costs.** Not decoration: `0110` decision 6
measured three models in the bundled corpora that did not finish inside 60 seconds, so a
user who lowers this number will see those requirements reported as *couldn't be checked*
rather than as failures. A control whose cost is discoverable only by using it is the
thing `#verify-note` already exists to avoid one section earlier.

## Decision 5 — neither default moves in this block

`DEFAULT_ENGINE_TIMEOUT_SECONDS` stays 600 and `DEFAULT_SCAN_TIME_MS` stays 10.

`0110` decision 6 is binding and says why: 600 was measured by `P14-D` against models
carrying **no property**, which its own comment calls *"a floor on what `P14-F` must
allow, not a ceiling"*, and `P14-F`'s sweep then found three models exceeding 60 s. The
number should not be lowered without re-measuring, and re-measuring is not this block's
work. `P14-E` fixed 10 as `P13-K`'s own costing basis and the coarsest step keeping this
corpus's shortest preset above one tick.

So this block changes **who chooses the numbers, not what they are** (`0109` decision 2),
and `BLUEPRINT_V2_5.md` §4.7 is satisfied before it as well as after: the run was already
bounded and the bound was already reported. Both call sites take the value as a keyword
already (`0110` decision 7), so the substitution passes an argument and moves no
signature.

## What this record does NOT decide

- **`API_VERSION` does not move.** `0107` decision 3 makes moving it a halt and `0108`
  decision 7 re-derived it. Adding a path to the envelope is additive and neither record
  is disturbed.
- **The retention policy for the report store.** `0038` decision 4 / `0096` decision 5's
  deferral stands. A second fixed-key, self-overwriting file is not a fourth accumulating
  producer — `0109` decision 4 settled that and it is not reopened.
- **Which module the new store's code lives in.** `0109` decision 4 fixed the file, its
  name, its write path and its two models; it did not say whether the functions sit in
  `config_store.py` or a sibling module. That is reversible, adds no public contract and
  touches no surface on `run-block` §5's list, so it is a `V1_SLICE_MASTER_PLAN.md` §6.4
  in-flight determination — made in the brief, with the test that pins it named, rather
  than left to the session.
- **Whether an environment layer is ever added.** Decision 2 declines to add one now and
  decision 3 makes adding one later a `Literal` widening plus a record. Nothing here
  forbids it.
- **`VerdictStatus`.** Still three-valued; `0109` decision 5 is untouched.
- **`/settings`.** Still retired and still not the home for this (`0075` decision 2). Its
  seventeen-line stub is not touched by this block.
- **Re-measuring the engine timeout against models that carry properties.** `0110`
  decision 6 leaves that open and no row is created for it here.

## Standing obligations this record opens or leaves standing

1. **`P14-F2`'s brief is authored in this session's own commit**, `docs/plans/v2/P14-F2.md`,
   and the row's `spec:` pointer lands with it. **Execution is owed to a fresh session** —
   the operator's answer to this gate's fourth question, and `0080` decision 3's frozen
   boundary independently of it.
2. **`0109`'s obligation 1 and `0110`'s obligation 1 are discharged by this record and
   that brief** — *"`P14-F2` is unbriefed, by design"* and *"`P14-F2` is still
   unbriefed, by design"*. Both records are **frozen and are not edited**; a reader who
   reaches those two lines reaches this record through the board row, which is the same
   route `0109` decision 5 left for the three briefs carrying *"`P14-F` opens it"*. Said
   explicitly because a sentence that reads as true and is carried forward false is the
   harm `CLAUDE.md`'s `SessionStart` bullet exists to prevent.
3. **The three `P13-M` obligations are unchanged and still owed** — the `v2.0.0` tag push,
   the stale `dist/` tree, the unmeasured 2.0.0 installed-file counts. Nothing here
   discharges any of them.
4. **Pushes remain paused under `0095`.** This session commits locally and the tree ends
   clean. **No ahead-count is stated here** — `0109`'s own obligation 5 recorded one and it
   was wrong within the same session, for the reason `run-block` §3 gives. Re-derive it
   with `git status -sb`.
5. **`0110` decision 3's silent fallback** is still named as a cost, still open, and still
   has no row. Untouched here.
6. **A block that adds a rendering rule still owes the corpus sweep** `0110` decision 1
   describes. `P14-F2` adds none, so it does not owe one; the obligation stands for
   `P14-H` and `P14-I`.
