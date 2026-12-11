# 0132 — `P16-B`'s gate: the allowlist lives at `/config/sitl`, an entry is explicit, and the guard refuses three ways

- **Status:** accepted
- **Date:** 2026-09-01
- **Block:** `P16-B`, lane `L2` — **authoring only.** This session authors this record
  and `docs/plans/v2/P16-B.md`, fills the row's `spec:` field, and edits nothing
  executable. **It builds no interlock, ticks nothing and closes nothing.** The
  interlock itself runs in a fresh session under `0080` decision 3 and takes its own
  record — the one that carries the diff **as applied**, on `0131`'s shape — because
  the Production Safety Interlock is safety-critical and `0128` decision 2, `0020`
  decision 6 and blueprint §16 each say a change to it takes a record however
  reversible it looks. Two records for one block is the shape `0130`/`0131` set for
  `P16-A` and `0111`/`0112` set for `P14-F2`; it is the designed cost, not an overrun.
- **Model:** Fable 5.1 (`claude-fable-5-1`) — `0128` decision 4's routing for every
  Phase 16 block, checked **first** on entry and honoured. Read as the Fable 5 **tier**,
  which is the only thing any routing record names (`0131`'s treatment, repeated). A
  gate record is prose about work, not the work (`0128`'s own words), so nothing here
  needed the tier; the brief carries `model: fable-5` so the session that touches the
  interlock is the one the rule names.
- **Decided by:** the operator, at this gate, on 2026-09-01. Four questions were put in
  plain language, each with costed options and a named recommendation. **Three of the
  four came back *"I don't understand explain more simply"* on the first put** — the
  questions themselves, not the options, carried *"on the wire"*, *"frozen contract"*,
  *"local runtime"*, *"422"* and *"AMS Net ID"*. They were re-put in everyday words (a
  PLC's address *"like a phone number"*; *"the settings page needs a web address where
  it saves and reads the list of simulation PLCs the tool is allowed to write to"*)
  with the same options and the same recommendations, and **all four then came back on
  the recommendation**. Both puts are recorded because the fault was in the wording,
  and the fault is the useful part. Answers: **`/config/sitl`**; **any PLC the
  engineer adds on purpose**; **the engineer must type every part of the address**;
  **three refusal codes, one per situation**.
- **Helper agents:** none wrote a file. Ultracode was **on**, and this session's
  standing instructions define that setting as the operator's opt-in to the Workflow
  tool — `0131`'s reading, repeated. It is used for exactly one thing here, after this
  record and the brief exist and before they are committed: a **read-only adversarial
  review** of both documents, on `run-block` §4's terms for `/code-review` — findings
  reported, dispositioned by this session by hand, nothing applied by a subagent. What
  the review found and what was done with each finding is in *The review* below. The
  question was therefore not put as a question: the operator's session setting
  answered the read half, and the write half was never on the table for a document
  a safety-critical block will execute against. The `P16-A` precedent — a reviewer
  writing scratch files into the session scratchpad — was guarded against by
  snapshotting the session's scratch scripts before the fan-out and listing the
  scratchpad by mtime after it.
  **Overruled by the operator after the fact, the same day, and binding from here on.**
  Asked whether helpers were used, the operator ruled, verbatim: *"If you cannot
  guarantee the same level of code without any bugs or deviations with the use of
  helpers then it should always be asked if they should be used."* The ultracode
  setting is **not** an opt-in that stands in for the question; the question is put
  before any fan-out, every session, whatever the session's prompt says. This session
  did not put it, and that was wrong. That the review was read-only, that every
  finding was dispositioned by hand, and that nothing frozen was touched limits the
  harm and does not excuse it. **No later session may cite this record or `0131` as
  precedent for not asking.**
- **Supersedes / amends:**
  - **Discharges** the question `0130` decision 1 and its *Not decided here* left to
    this row by name — *"the allowlist's address, its entry shape, its store and its
    transport discriminator … answered by `P16-B`'s own record"* — and the one `0128`
    decision 3 left open once `0130` moved the surface. Decisions 1–4.
  - **Is the record `test_the_only_config_path_is_the_one_the_record_authorises`
    asks for** in its own docstring — *"a third path under the prefix still fails,
    still without a record"*. This is the record. The pin is **amended** at execution,
    two paths → three, on `0111` decision 1's exact form, and keeps its full force: a
    fourth path still fails.
  - **Discharges `config_store.py`'s own docstring condition** — *"a third fixed-key
    file would want its own record for the same reason this one did"*. Decision 3 is
    that record.
  - **Authorises three pin amendments** for the executing block to make, each with its
    reason (decision 6): the config-path pin above; `test_the_census_is_not_vacuous`,
    64 → 66; the generated-pair tuple, twelve → thirteen. `with_400` is **unchanged**
    and that is stated rather than left to be checked.
  - **Edits one `PROGRESS.md` row** — `P16-B`'s `spec:` pointer and its trailing
    clause — on `0033` decision 3's precedent. No other row moves.
  - Nothing frozen is removed or narrowed. `0128` decisions 1, 2 and 4 bind every
    determination below and are re-derived, not restated.
- **Related:** `0128` (the 4.0.0 gate — decision 1's transport discriminator and
  "joins by adding a case", decision 2's five-item list for this block and its
  insistence that the call site ship with the check, decision 4's model and autonomy),
  `0130` (`P16-A`'s gate — decision 1 moved the surface here, decision 3's refusal is
  what the empty list must keep producing), `0131` (the envelope record this block
  builds on — `target_id` names an entry; the two hardcoded refusals; the result
  route untouched), `0090` decisions 1, 2, 4 and 6 and `0111` decisions 1, 2 and 3
  (`/config/*`'s address grammar, the generated pair, the one-file store and its
  layers — every determination below is measured against them), `0087` decisions 3
  and 7 (declare-and-serve; the accumulation bound), `0127` decision 3 (served equals
  frozen, both directions), `0032` decision 1 (refusals separated by code), `0042`
  decisions 2 and 3 (a new code owes a sentence, in a fixed order), `0027` decision 3
  and `0030` decision 6 (typed bodies; `code` carries no enum, so a code added or
  removed breaks no contract), `0081` decision 4 (minimal, bounded openings), `0080`
  decisions 3 and 5, `0085` decision 2, `0020` decision 6 and `run-block` §5,
  blueprint §9.3, §10 and §16.

---

## Context — measured this session at `ed98e48`, not carried from `0131`

**Push state first, because it changed under this session's hands and on the
operator's instruction.** The session opened `ahead 1` with a clean tree — `438c620`,
`P16-A`'s verdict commit, RC-4's designed terminal state. The operator's opening
instruction was *"push 438c620, then take P16-B"*, so it was pushed: preflight exit 0
on all ten gates (1789 pytest, 26 of 26 close-tooling), a ledger entry opened by hand
**before** the push (RC-3), `375f490..ed98e48` pushed, **one** blocking
`gh run watch 33561427496 --exit-status` (RC-2), conclusion **success**, 5 of 5 jobs,
and the verdict committed **local and unpushed** (RC-4). That is the regress the
`0060`-era ledger entries describe — a docs-only push owes a run, a watch and a new
local verdict — taken deliberately on the operator's word, and this record's commits
sit on top of that verdict commit. The ledger entry says the same in its own words.

**The SITL surface as `P16-A` left it**, each item re-derived here:

| Thing | Measured state |
|---|---|
| `contracts/openapi.json` | **29 paths, 36 schemas**, no `/config/sitl`. Config paths pinned to **exactly two** (`test_envelope_freeze.py:1299`); SITL paths pinned to exactly three (`:2088`); served == frozen in both directions (`:1257`) |
| `backend/app/routes/sitl.py` | Both write routes `raise _no_target_registered()` — **two** call sites — after validating a typed body. The refusal's message says the interlock *"does not exist yet"* (`:236`); the page's `ERROR_HELP` sentence says the same (`app.js:633`) |
| `test_ui_generate.py` | Census pinned at **64** (`:263`); `with_400` pinned to six routes with both SITL posts in it |
| `backend/app/sitl/` | **Does not exist.** No `require_simulation_target` anywhere; no `AUTOMATIONAI_SITL*` variable anywhere. Three absences, each exit 1 or 2 with empty stdout — the passing shape, stated so it cannot be misread |
| `backend/app/config_store.py` | Two fixed-key files. Its two helpers `_read_stored`/`_write_stored` have **zero** callers outside the module. `_read_stored` returns the empty value on **every** failure — absent file, unreadable file, bad JSON, non-object, validation error — four `return empty` sites |
| `test_auth_surface.py` | Enumerates `app.routes` (`:57`); a route added to the config router inherits protection with **no** `main.py` edit — `0111` Context's finding, still true |
| Pydantic | **2.6.1 accepts a one-member discriminated union** and emits `oneOf` with one member plus `discriminator.propertyName == "transport"` — measured by a one-liner the brief carries as `F9`. The contract carries no `oneOf` and no `discriminator` today (nine files carry `anyOf`, all for nullables) |
| Line endings | `routes/sitl.py` CR=313 and `test_envelope_freeze.py` CR=2261 are CRLF; every other file in the write set is LF |

**What fail-closed costs nothing here, and why that matters.** For the two existing
config files, *"a corrupt file reads as empty"* is a forgiveness — the documented
constant comes back into force. For an allowlist the same behaviour is **default-deny**:
an empty list refuses every write. The store's most permissive failure mode is the
interlock's safest one, which is why decision 3 reuses the helper instead of writing a
stricter reader that could only be less safe.

---

## Decision 1 — the address is **`/config/sitl`**, with `GET` and `POST`, and `POST` replaces the list whole

**The question put at the gate, and the answer.** Three addresses were offered —
`/config/sitl`, `/config/sitl-targets`, `/sitl/targets` — and the operator answered
**`/config/sitl`**, the row's own candidate and the recommendation.

**Why it is right and not merely chosen.** It sits beside `/config/llm` and
`/config/verification`, the noun-per-subsystem grammar `0090` and `0111` fixed, and its
saved file follows theirs (`sitl-config.json`, decision 3). It names the feature the
list belongs to rather than the list, so the rest of blueprint §5 panel 5 — a chosen
target, a connection test — can join as **fields** under this address when their blocks
come, not as a fourth path under the prefix and a fourth record. `/config/sitl-targets`
is honest about today and wrong about the first addition; `/sitl/targets` puts the
guard's admin surface beside the write routes it guards and amends the SITL path pin
for no gain.

**The verb pair is settled mechanically, third time.** `GET` and `POST`, never `PUT`,
for the reason `0090` decision 1 records and `test_config_declares_no_verb_the_envelope_has_never_carried`
pins: every `422` sits on a `post`, and a body-taking `PUT` fails a pin that may not be
weakened. **So `POST` replaces the list whole** — there is no add-one or remove-one
operation, because either would be a second path or a verb the envelope has never
carried. Removing a target is posting the list without it. That is `0090`'s *"full
replacement of the one stored resource"*, applied to a list.

**What this authorises the executing block to edit.**
`test_the_only_config_path_is_the_one_the_record_authorises` becomes an assertion over
a **three**-element sorted list and keeps its full force — a fourth path still fails,
still without a record; the third-path tripwire on a copy of the document becomes a
fourth-path tripwire. The verb assertion is **repeated** for the new path, not
generalised, for the reason `0111` gave: a loop would pass if all three were wrong in
the same way.

## Decision 2 — an entry is **explicit**, transport-discriminated, and one transport exists today

**Two questions put at the gate, and the answers.** *May the list hold any PLC the
engineer adds on purpose, or only the one on this computer?* — **any PLC the engineer
adds on purpose.** *Must every part of the address be typed, or may the port be left
out and assumed 851?* — **every part typed.**

**The entry, fixed here so the brief invents nothing:**

```
AdsTarget                              the one member of the transport union today
  transport   "ads"                    required; the discriminator (0128 D1)
  id          string, required         ^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$ — the name
                                       SitlDeployRequest.target_id and
                                       SitlRunRequest.target_id carry (0131 D2)
  ams_net_id  string, required         six dot-separated decimal octets, each 0–255
                                       (TwinCAT's AMS Net ID form, e.g. 127.0.0.1.1.1)
  port        integer, required        1–65535; NO default
  additionalProperties: false
```

Within one list, `id` is unique and `(transport, ams_net_id, port)` is unique; a
duplicate of either is a `422` at the moment it is posted, not a silent overwrite.
Comparison is exact — no case-folding, no trimming beyond what the pattern refuses.

**The same two uniqueness checks sit on the file model.** A duplicate that reaches the
disk by any route but this one — a hand edit, an older build — is a validation failure,
and decision 3's reader turns a validation failure into the empty list. So a duplicated
`id` on disk is not first-wins, not last-wins and not a fourth guard outcome: it is
*"no target is registered"*, fail-closed, and the tests pin it that way. (The review
found the first draft of the brief deciding this in flight; it is fixed here instead.)

**Why "any address the engineer adds on purpose", and what it costs.** Blueprint §9.3
asks for writes *"only to endpoints explicitly registered as simulation targets on an
allowlist; default-deny"* — the registration act **is** the guard. A locality bound
would be a rule the blueprint does not ask for, that 5.0.0 or the bench would have to
widen, and widening a shipped safety-critical surface is exactly the *"expensive shape"*
`0128` decision 1 built the discriminator to avoid. It would also block `P16-K` outright
if the product does not run on the bench machine. **The cost is stated rather than
softened:** an engineer who deliberately registers a plant PLC's address and calls it a
simulation target will have it accepted. The list trusts the human's declaration; that
is what "explicitly registered" means, and `P16-D`'s connection pre-flight — *"no silent
`add_route_to_plc()`"* — is the next layer, not this one.

**Why nothing is implied.** A safety list assumes nothing: what is stored is exactly
what the engineer confirmed. The blueprint's *"default 851, localhost"* is a **form
prefill** and belongs to the page (`P16-I`); the contract carries no number the list
fills in for you, and the stored file never holds an address the engineer did not
write. A request missing `port` is a `422`.

**The transport seam, and why it is a union of one.** `0128` decision 1 requires the
discriminator from the first commit and address handling written so *"a second
transport joins by adding a case, not by reshaping the store"*. Pydantic 2.6.1 accepts
`Annotated[Union[AdsTarget], Field(discriminator="transport")]` and emits a schema whose
`targets.items` is `oneOf` with **one** member and `discriminator.propertyName ==
"transport"` (Context). So the generated contract already carries the list OPC-UA's
member is appended to, and the guard's transport-specific branch is a `match` on
`transport` with one arm. At 5.0.0 the join is: one model, one union member, one
`match` arm, one `oneOf` entry, one record. The executing block pins `len(oneOf) == 1`
with the comment that the next record amends it to two.

**What an entry does not carry, and why.** No `simulation: true` acknowledgement field:
the list *is* the register of simulation targets and a required literal a client can
always send is a confirmation in appearance only. No `enabled` flag: an entry that
should not be written to is removed, not switched off, because a disabled entry is a
second state the guard would have to reason about. No `description`: nothing reads it.
Each is an **addition** if a later record wants it; none is a change.

## Decision 3 — the stored shape is a **third fixed-key file**, one layer deep, read fail-closed

**`sitl-config.json`**, in the data directory beside `llm-config.json` and
`verification-config.json`, holding `{"targets": [AdsTarget, ...]}` and nothing else.
Replaced whole on every `POST`, written through `config_store.py`'s one atomic write
(`.tmp` sibling, `os.replace`), so it accumulates nothing — `0087` decision 7's bound,
which `config_store.py`'s docstring restates as *"the question is always whether the
store has started to grow"*. It has not: the list holds what an engineer typed, entry by
entry, and is bounded by that act. That docstring's own sentence — *"a third fixed-key
file would want its own record for the same reason this one did"* — is discharged by
this decision, and the docstring gains a paragraph saying so.

**One layer, not two and not three.** `0090` gave the provider three layers and `0111`
gave the verification pair two. The allowlist gets **one**: the saved file. No
environment variable — a variable that silently adds a target is the exact shape a
safety list must not have, and no `AUTOMATIONAI_SITL*` name exists to preserve
(Context). No documented constant — the default *is* the empty list, which is
default-deny, and a constant that named a target would be a target nobody registered.
So the response carries **no `effective`, no `sources`, no `saved`**: with one layer
those three are the same list, and declaring three copies would be the untruth `0090`
decision 3 refused in the other direction. The view is `{"targets": [...]}`; a later
record that adds a layer adds `sources` beside it, an addition.

**Fail-closed is the read's ONLY failure mode, and that is the reason to reuse the
helper rather than the reason to fear it.** `_read_stored` returns the empty value on
an absent file, an unreadable one, malformed JSON, a non-object, and a validation
failure (Context) — for an allowlist, every one of those is *"no target is
registered"*, which refuses every write. A stricter reader that raised instead would
turn a corrupt file into a `500` on the write route, which is not safer, only louder;
a more lenient one that kept the valid entries of a half-bad list would be **less**
safe. The executing block pins the property directly: garbage in the file, and both
write routes refuse with `ERR_SITL_NO_TARGET_REGISTERED`. Nothing is deleted on a bad
read; the next `POST` overwrites it, exactly as the two sibling files behave.

**The two helpers go public** — `read_stored` and `write_stored`, dropping the
underscore — because the interlock module is their third caller and a module reaching
for another's private names is a smell a safety unit should not carry. Zero callers
exist outside `config_store.py` today (Context), so the rename touches two definitions
and their four in-module uses and nothing else. The file's identity — its name constant,
its read and its write — lives with the guard (decision 7), the way `0111` kept
`VERIFICATION_CONFIG_FILENAME` beside its readers; the atomic write stays in one place,
which `_write_stored`'s own docstring says is the point.

## Decision 4 — default-deny is one function, and what it returns is the only way to a write

**`require_simulation_target(target_id: str) -> AllowlistedTarget`**, in
`backend/app/sitl/interlock.py`. It reads the file on **every** call — never at import,
never cached — so a list change takes effect on the next write with no restart, and it
is a plain function with no HTTP in its signature, which is what blueprint §10 means by
*"enforced in the backend service layer — the write path checks the allowlist regardless
of which component requests the write."* The routes call it; a worker would call it;
the page cannot reach it except through a route that calls it.

Three outcomes, separated by code (`0032` decision 1), all raised as the product's own
`APIException` at `400`:

| The list | The `target_id` | Answer |
|---|---|---|
| empty | anything | `ERR_SITL_NO_TARGET_REGISTERED` — **the code `P16-A` hardcoded**, produced now by a real lookup for the same input (`0130` decision 3's promise, kept) |
| non-empty | not an `id` on it | `ERR_SITL_TARGET_NOT_REGISTERED` — new; names the id and says it is not on the list |
| non-empty | an `id` on it | returns `AllowlistedTarget` |

There is no fourth row. A list holding the same `id` twice never reaches the guard as a
list — decision 2 makes it a validation failure and decision 3 reads that as empty.

**`AllowlistedTarget` is a capability, not a lookup result.** A frozen `dataclass`
(`frozen=True, slots=True`) holding the matched entry — **not** a Pydantic model, so it
carries no `model_construct`, `model_copy` or `model_validate` path that mints one
without naming a constructor — constructed **only** inside `interlock.py`. The pin is
over the **bare token**: every occurrence of `AllowlistedTarget` under `backend/app/`
outside `sitl/interlock.py` must be an import line or a type annotation, and any other
occurrence fails, which catches an alias, a subclass and a call alike; the executing
block adds it and drills it. `P16-D`'s ADS client and
`P16-G`'s executor take an `AllowlistedTarget` and never a raw address, so a write path
that skipped the check has nothing to hand the transport. This is `0130` decision 1's
capability shape (an address that was never approved cannot be *expressed* in a
request) carried one step further: it cannot be expressed to the transport either.
Python does not enforce the constructor's privacy. The token pin is a tripwire and the
review is the second control; one path — `dataclasses.replace` on a capability that
was legitimately obtained — names no token, is caught by no grep, and is exactly what
the review exists for. Stated so the pin is not mistaken for a proof.

**No controller auto-discovery, stated as an exit criterion because its absence is the
requirement** (`0128` decision 2). The module exposes no scan, browse, broadcast or
route-adding operation; `/config/sitl` offers `get` and `post` and nothing else; and
the executing block records the absence by **one** alternation over code-shaped forms —
`(add_route_to_plc|broadcast|discover|scan)[a-z_]*\(` — as *zero matches, exit 1*, the
passing shape. One alternation and no `-i`, because this Git-Bash's grep aborts with
exit 134 on `-i` with two `-e` patterns (`CLAUDE.md`'s own bullet, which the first draft
of the brief walked straight into); code-shaped, so the unit's own prose about *no
auto-discovery* cannot match its own criterion.

**What is diagnostics and what is not.** §9.3's *"anything not allowlisted is read-only
diagnostics at most"* binds `P16-D`, which will have reads to offer; this block has no
transport and offers none. Nothing here reads a controller.

## Decision 5 — the call site is installed on both write routes, and they refuse three ways

**The question put at the gate, and the answer: three codes, one per situation.**

`POST /sitl/deploy` and `POST /sitl/run` each, after validating their typed body:

1. call `require_simulation_target(payload.target_id)` — which raises the first two
   refusals in decision 4's table, or returns the capability;
2. then, holding an `AllowlistedTarget` and having **no transport to hand it to**,
   refuse with **`ERR_SITL_NO_TRANSPORT`** at `400`: the target is registered, this
   version has no ADS client, nothing was written. `P16-D` removes this refusal when it
   builds the client, and a code removed breaks no contract because `code` carries no
   enum (`0030` decision 6).

**Why the third refusal is required and not decoration.** `0128` decision 2 insists the
call site ship with the check so the guard is provably wired, and *provably* means
observable from outside: a registered id must answer differently from an unknown one,
or the wiring is prose. `ERR_SITL_NO_TRANSPORT` is that difference. The alternative —
creating a job for `P16-D`/`P16-G` to run later — is `DEF-63`'s shape with a registered
task nobody has written, which `0130` decision 4 and `P16-A`'s brief both refuse by name.

**Why three codes and not two.** With one deny code the page's sentence has to be true
of *"nothing is registered"* and *"that one is not registered"* at once, and the page
(`P16-I`) could not tell *"go register a target"* from *"pick one that exists"* without
parsing a message. `0032` decision 1's rule — distinguishable situations are separated
by code — decides it, and the cost is two sentences.

**What it costs, and the order it is paid in.** Two new codes —
`ERR_SITL_TARGET_NOT_REGISTERED` and `ERR_SITL_NO_TRANSPORT` — each owing a sentence in
`backend/app/ui/app.js`'s `ERROR_HELP` **before** the census moves **64 → 66**, in
`0042` decision 3's fixed order. `with_400` is **unchanged**: the same two routes declare
the same `400`, and the new codes arrive under it. `test_declared_status_codes_are_exactly_the_0027_set`
does not fire, because nothing declares a new status. Both checked at execution rather
than assumed — the *"did not fire"* versus *"was not looked at"* distinction.

**The empty-list code moves with its refusal.** `ERR_SITL_NO_TARGET_REGISTERED`'s
definition leaves `routes/sitl.py` for `interlock.py`, where the guard raises it;
`_no_target_registered()` is deleted, and `routes/sitl.py` imports nothing it does not
use (an unused import fails preflight's ruff gate as `F401`). `test_sitl_route.py`'s
import of the constant follows it to `backend.app.sitl.interlock`; its assertions do
not change. The census reads string literals, not imports, so it finds the moved
definition where it lands.

**Three sentences are trued.** The refusal's message (now the guard's, in
`interlock.py`) and its `ERROR_HELP` sentence both say the interlock *"does not exist
yet"*. After this block that is false, and a sentence that reads as true and is carried
forward false is the harm `CLAUDE.md`'s `SessionStart` bullet exists to prevent. Both are
rewritten to say what is true then: no simulation target is registered; register one at
`/config/sitl`. **The third lives on the frozen surface**: both SITL posts' `400`
description in `contracts/openapi.json` reads *"No simulation target is registered"*
(`0131` decision 1, item 4), and after this block that `400` carries three codes. It is
trued in place to name all three, on `0131` decision 4's precedent for truing a false
description — counted in decision 6 as *existing operations whose declaration changed:
2, descriptions only*, every removal counter still 0. That edit is the only change to
an existing route's declaration this record authorises.

## Decision 6 — what the envelope gains, bounded, and the pins it amends

**Added, and only this** — the second of 4.0.0's two openings (`0130` decision 1), by
addition only (`0128` decision 3):

- `GET /config/sitl` → `200` `SitlConfigView`, `401`, `500`;
- `POST /config/sitl` → `200` `SitlConfigView`, `401`, `422`, `500`, with a `required`
  `requestBody` of `SitlConfigRequest` — **`/config/verification`'s declaration key for
  key**, and pinned by comparison to it rather than to a copied literal, the form the
  result paths use;
- `components.schemas.SitlConfigRequest` and `.SitlConfigView`, each `$ref` to a sibling
  file **generated from its model** (`0090` decision 2's shape, eighth and ninth
  generated schemas under the prefix pattern), each carrying `AdsTarget` under `$defs`
  and the one-member `oneOf` with its `discriminator`.

Both wire models are `{"targets": [AdsTarget, ...]}` today, and they stay **two**
models rather than one: the view is the one that may grow (`sources` if a layer is ever
added; a reachability field from `P16-D`'s pre-flight), and a request must not grow
with it.

**Expected arithmetic, re-derived by census at execution and a halt if any removal
counter is non-zero:** paths 29 → 30; `components.schemas` 36 → 38; operations 33 → 35;
declared response codes +7; operations with a body 16 → 17; `with_400` 6 → 6; existing
operations whose declaration changed 2 — the two `400` descriptions trued (decision 5),
nothing else; every *removed* counter 0; **`API_VERSION` does not move** — it is re-derived against the
contract at `P16-L`, and moving it here is a halt (`0128` decision 3, `0077` decision 6).

**Pins amended, each named so the edit cannot be mistaken for a weakening:**

- `test_the_only_config_path_is_the_one_the_record_authorises`: two → three (decision 1);
- the generated-pair tuple in
  `test_request_schemas_still_match_the_models_they_were_generated_from`: twelve →
  thirteen, `SitlConfigRequest`;
- `test_the_census_is_not_vacuous`: 64 → 66 (decision 5);
- `ALL_SCHEMA_FILES` in `test_contracts.py`: +2, which is what *creates* the validity
  check for the two new files.

**One pin is strengthened locally because `DEF-64` is open.** The tuple pin is
one-directional — it iterates the *model's* keys, so a model that drops a key the file
carries is invisible to it. Fixing the tuple is another row's work (`0131` decision 6).
For its **own** two files this block adds a whole-dict comparison with `$schema`,
`title` and `description` popped, in both directions, so a dropped
`additionalProperties` or a dropped `discriminator` fails here regardless of `DEF-64`.
`$schema` is popped because every generated sibling carries it as this repository's
metadata and `model_json_schema()` never emits it — precisely the key the
one-directional tuple has never seen, and why a both-direction pin that forgot it could
never pass (the review's finding). That is a strengthening
scoped to two new files, not a change to how twelve others are held.

## Decision 7 — one reviewable unit: where the code lives

`0130` decision 1 moved the surface here so that *"the wire shape, the stored shape, the
default-deny check and the enforcement call site"* sit inside one reviewable unit. The
layout that honours it:

| File | Holds |
|---|---|
| `backend/app/sitl/__init__.py` | **new package**, a docstring and nothing else — `P16-C`, `P16-D` and `P16-G` join it |
| `backend/app/sitl/interlock.py` | **the unit**: `AdsTarget`, the `SitlTarget` union seam, `SitlConfigFile`, `SitlConfigRequest`, `SitlConfigView`, `SITL_CONFIG_FILENAME`, `read_sitl_config`/`write_sitl_config`, `require_simulation_target`, `AllowlistedTarget`, `ERR_SITL_NO_TARGET_REGISTERED` (moved from `routes/sitl.py`) and `ERR_SITL_TARGET_NOT_REGISTERED` |
| `backend/app/routes/config.py` | two **thin** handlers for `/config/sitl`, on its siblings' exact form, importing the models from the unit — the route module `0090` decision 6 fixed for the prefix |
| `backend/app/routes/sitl.py` | the two call sites and `ERR_SITL_NO_TRANSPORT`; `_no_target_registered()` and the moved constant leave it, and it imports nothing it does not use |
| `backend/app/config_store.py` | the two helpers made public; a docstring paragraph discharging its own third-file condition |
| `backend/app/main.py` | **untouched and `forbidden`**: the config router is already mounted under `protected_dependency`, and `test_auth_surface.py`'s enumeration proves the new route inherits it (Context). Forbidding the file makes *"no edit needed"* mechanical |

The wire models live in the unit and not in `routes/config.py` — the one departure from
`0090`/`0111`'s layout — because the entry shape *is* the interlock's state and a reader
auditing the guard must not have to open a second file to see what it guards. The
handlers stay in `routes/config.py` so the prefix's three paths are served from the one
module the prefix pin's docstring names.

## Decision 8 — session facts: author and stop, and the executing session's own record

**Author-and-stop was not a question this time.** The operator's opening instruction
named it — *"take P16-B (a spec:- row: author its brief"* — and `0080` decision 3 makes
the fresh-session boundary frozen besides, so same-session execution was not offered
as an option; it would have needed a record amendment and was not asked for.

**The executing session owes record `0133`** — re-derive the number with
`ls docs/decisions/ | tail -3` on `P13-A` decision 6's precedent — carrying the diff as
applied, the arithmetic of decision 6 with both sides printed, the pin amendments as
they fired, the mutation drill (every new pin broken once and restored by SHA-256,
`0131`'s form), and its own read-only review. It also owes the closure report and
`0085` decision 2's precondition check: no later brief exists when it closes, so a
fresh process is the boundary after it, not a `/clear`.

**Autonomy `attended`**, `0128` decision 4 — lane L2, safety-critical, below the
`ping` cap the phase sets and by the phase header's own naming. **No *"recommend
elevation"* sentence** on any halt: the block already runs on the tier `0128` names and
no record authorises one above it.

---

## The review — read-only, after the documents existed, before they were committed

Run under the Workflow tool after both documents existed and before they were
committed: five read-only lenses — records and bounds; mechanics; safety; facts and
claims; executability — each capped at three findings, then two skeptics per finding,
each prompted to refute. **Thirty-five agents, sixteen minutes, fifteen findings: eleven
stood 2/2, two stood 1/2, two were refuted by both.** Four lenses found the same defect
independently (the E5 grep) and three found the same second one (the duplicate on disk).
Every finding was dispositioned by this session by hand; no subagent wrote a file —
`git status --porcelain` before and after listed exactly the two untracked documents,
nothing staged, and the scratchpad's six scripts matched their pre-review SHA-256s.

| # | Finding | Votes | Disposition |
|---|---|---|---|
| 1 | E5's absence proof used `grep -i` with four `-e` patterns — the exact shape `CLAUDE.md` records as aborting with exit 134 and no output — so it could never produce the *"exit 1"* decision 4 called the passing shape; and `-i discover` matches the prose *auto-discovery* the unit's own docstring would carry. Found by four lenses. | 2/2, four times | **Fixed** in both documents: one `-E` alternation, no `-i`, over code-shaped forms (`…[a-z_]*\(`); decision 4 reworded to match. The author of this record wrote the trap into the brief while its own `CLAUDE.md` bullet was in context. |
| 2 | The brief decided a fourth guard outcome — a duplicated `id` on disk *"matches neither"* — that decision 4's three-row table does not have and that no code was named for; the brief's own halt rule would have halted the executing session on it. Found by three lenses; one skeptic refuted the safety-lens form on the ground that the code was determinable by exclusion. | 2/2, 2/2, 1/2 | **Fixed by removing the outcome**: the file model carries the same uniqueness validators as the request, so a duplicate on disk is a validation failure and reads as the empty list under decision 3 — fail-closed, no fourth row, no new code. Decisions 2 and 4 say so; the brief's note and drill follow. |
| 3 | Both SITL posts' frozen `400` description says *"No simulation target is registered"*, false for two of the three codes it will carry; neither document said what happens to it, and the brief's halt bullet had dropped the word *shape* and read as forbidding the edit. | 2/2 | **Fixed**: decision 5 trues both descriptions in place on `0131` decision 4's precedent; decision 6 counts the two changed declarations; the brief's halt bullet says *shape* and names the description edit as the one authorised. |
| 4 | The whole-dict both-direction pin popped only `title` and `description`, but every generated sibling carries a top-level `$schema` the model never emits — so the pin could not pass against a file generated on the siblings' form. | 2/2 | **Fixed**: `$schema` popped, in decision 6 and the brief's step 9, with the reason. |
| 5 | Where `ERR_SITL_NO_TARGET_REGISTERED` is defined after the move was unsaid, and the two documents said *deleted* and *rewritten* of `_no_target_registered()`; `test_sitl_route.py` imports the constant from `routes/sitl.py`, and an unused re-import would fail ruff `F401`. Found by two lenses. | 2/2, 2/2 | **Fixed**: one layout — the constant moves to `interlock.py`, the helper is deleted, the test's import follows, `routes/sitl.py` imports nothing it does not use. Decisions 5 and 7 and the brief's steps 3, 6 and 10 now agree. |
| 6 | The `AllowlistedTarget(` grep misses every Pydantic minting path — `model_copy(update=)`, `model_construct`, `model_validate`, an alias — and the class kind was not fixed. | 1/2 | **Adopted in part**: the class is a frozen slotted `dataclass` (no Pydantic minting API) and the pin is over the bare token — import lines and annotations only. The refuting skeptic was right that no pin closes `dataclasses.replace` on a legitimately obtained capability; decision 4 now says so in terms rather than implying the grep is a proof. |
| 7 | The route-time check is not the write-time check for a queued run; the capability cannot cross the job queue. | 0/2 | **Refuted** — this block creates no queued run, and decision 4 already says a worker calls the guard. **One sentence added anyway** to standing obligation 3, because it is true and cheap: `P16-G` re-checks at lease time. |
| 8 | The `read_set` ranges for `0128`, `0090` and `0131` exclude decisions the brief cites. | 0/2 | **Refuted** as a rule — nothing ties `read_set` to `records:`, and `P16-A`'s brief has the same shape — **and widened anyway**, because the cost is three numbers. |
| 9 | Step 8's *"byte-identical"* round trip is only byte-identical with a trailing newline. | 2/2 (note) | **Fixed**: the sentence now says `+ "\n"`, the form `config_store.py`'s own writer uses. |
| 10 | E9's proof pointed at Method step 10; the census is step 11. | (inside 1) | **Fixed.** |

**What the review cost and bought.** Of the eleven findings that survived both
skeptics, five distinct defects were real, and each would have cost the executing
session a halt or a wrong turn on a surface the brief says it may not decide in flight;
the duplicate-on-disk one was a safety hole in the brief's own design. That is the
argument for reviewing a safety-critical brief before it is committed rather than after
it is executed.

---

## Consequences

- `PROGRESS.md`'s `P16-B` row gains `spec:docs/plans/v2/P16-B.md` and the clause naming
  the commit that authored it (second commit, RC-1's SHA rule). `proof:` stays `-`.
- **The envelope opens for the second and last time in 4.0.0 at `P16-B`**, by one path
  and two schemas. `0128` decision 3's *"additive only"* binds it and the executing
  session prints the counters.
- `config_store.py` gains a third fixed-key file by record, its helpers go public, and
  its docstring's third-file condition is discharged in place rather than left to read
  as still open.
- The `ERROR_HELP` census moves **64 → 66**; two sentences are trued; `with_400` does
  not move. `ERR_SITL_NO_TRANSPORT` is short-lived by design and `P16-D`'s record
  retires it with the census moving again.
- `P16-D` and `P16-G` inherit a signature: an `AllowlistedTarget`, never an address.
  Their briefs say so; their records may not widen it without reopening this one.
- 5.0.0's OPC-UA join is now a union member, a `match` arm, a `oneOf` entry and a
  record — the shape `0128` decision 1 asked for, measured rather than promised.
- This session commits **locally**, twice, on top of the RC-4 verdict commit its own
  push produced. `close-block.ps1` owns the next push, at `P16-B`'s close.

## Not decided here

- **The ADS library and the connection pre-flight.** `P16-D`, with the installer cost
  measured first (`0128` *Not decided here*). Nothing here names a client.
- **What the page shows.** `P16-I` builds the panel; blueprint panel 5's *"default 851,
  localhost"* is that panel's form prefill and binds nothing on the wire.
- **OPC-UA's entry shape.** 5.0.0's gate record, as `0128` decision 1 moved it. The
  seam it lands in is fixed here; its fields are not.
- **An audit line for every interlock decision.** Considered and left: the backend's
  logger runs at `warning` level to stderr under `uvicorn`, so an `info` line would be
  neither visible nor durable, and a durable audit store is a fourth accumulating
  producer under `0087` decision 7 — a candidate row, not a clause in this one.
- **A size bound on the list.** No record asks for one and each entry is a human act;
  named so a later session does not read its absence as an oversight.
- **A connection test at registration.** That is `P16-D`'s pre-flight; registering an
  unreachable target is allowed here and is the honest state of a list with no
  transport behind it.
- **`/settings`.** Still retired in principle, still deferred in fact (`0075` decision
  2, `0089`), still not the home for this, still untouched.
- **Retention of SITL timelines and telemetry.** Where `0128` left it.
- **`DEF-64`'s fix.** Named, open, unowned; decision 6 strengthens two new files
  locally and does not touch the tuple.

## Standing obligations this record opens or leaves standing

1. **`P16-B`'s brief is authored in this session's own commit**, `docs/plans/v2/P16-B.md`,
   and the row's `spec:` pointer lands with it. **Execution is owed to a fresh session**
   on Fable 5 — the operator's instruction and `0080` decision 3's frozen boundary.
2. **The executing session owes record `0133`, the mutation drill, and the evidence
   file** `docs/verification/evidence/v2-p16b-production-safety-interlock.txt`,
   machine-written and verified structurally.
3. **`P16-D`'s and `P16-G`'s briefs, when authored, must carry the `AllowlistedTarget`
   signature as a fact** and cite this record's decision 4. A transport that accepts a
   raw address is a halt. **The capability does not survive the job queue**: a job row
   carries strings, so `P16-G`'s executor calls `require_simulation_target` again at
   lease time, immediately before the transport is handed the entry — a list change
   takes effect on the next *write*, not only the next request.
4. **5.0.0's gate record owes the OPC-UA union member** (`0128` decision 1) against the
   seam decision 2 fixes — `len(oneOf) == 1` is the pin it amends.
5. **The `0085` decision 2 context-reset precondition is met by this record and the
   brief existing on disk** before the boundary; the executing session may open on a
   fresh process or a reset, and must not reset again at its own close, because no
   `P16-C` brief exists.
6. **No ahead-count is stated here.** Re-derive it with `git status -sb`; this record
   was written between two local commits and any number would be stale by the second.
