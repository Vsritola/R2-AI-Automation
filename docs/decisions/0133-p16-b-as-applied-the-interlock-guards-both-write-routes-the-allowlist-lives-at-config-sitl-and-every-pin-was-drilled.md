# 0133 — `P16-B` as applied: the interlock guards both write routes, the allowlist lives at `/config/sitl`, and every pin was drilled

- **Status:** accepted
- **Date:** 2026-09-01 (the session's local date; the machine-written captures in the
  evidence carry UTC and read `2026-09-02`)
- **Block:** `P16-B`, lane `L2`, executing `docs/plans/v2/P16-B.md` as authored at
  `23f5f1f` under `0132` (row restated at `1754004`; `0132` amended at `2d6321a`). This is
  the record `0132` decision 8 said the executing session owes: the diff **as applied**,
  the arithmetic with both sides printed, the pin amendments as they fired, the mutation
  drill, and the read-only review — `0131`'s shape, for the same reason `0131` had it: the
  Production Safety Interlock is safety-critical and every change to it takes a record
  however reversible it looks (`0128` decision 2, `0020` decision 6, blueprint §16).
- **Model:** Fable 5.1 (`claude-fable-5-1`) — checked **first** on entry, before the
  preconditions, and honoured: `0128` decision 4 routes every Phase 16 row to Fable 5, and
  the point release is read as the Fable 5 **tier** (`0131`'s treatment, `0132`'s
  repeated). The brief's `model: fable-5` line was met by the session it names.
- **Helper agents:** **every file in this block was written by this session**, and every
  command in the evidence was run by it. The question `0132`'s amendment makes binding —
  *ask before any fan-out, every session, whatever the prompt says* — was answered in the
  operator's opening instruction itself, verbatim: *"Let's complete all tasks for P16-B,
  fable 5.1 helpers can be used as read only."* That is the operator's answer, given
  before the question could be put, and it authorises exactly one thing: **read-only**
  helpers. They were used for one read-only adversarial review of the finished diff and
  this record (*The review*, below), after both existed and before preflight, on
  `run-block` §4's terms for `/code-review`. No subagent wrote a file in the repository or
  the scratchpad: the scratchpad's scripts were snapshotted by SHA-256 before the fan-out
  and listed by modification time after it, and `git status --porcelain` before and after
  listed the same fifteen paths (`--untracked-files=all`; fourteen in the plain form, which
  folds the new package into one entry) with nothing staged (`P16-A`'s guard, applied).
  **One thing the operator's line did not name and this record does:** the thirty-three
  reviewers ran as the read-only `Explore` agent type, whose configured model resolved to
  **Opus 5** (`claude-opus-5[1m]`, recorded per agent in the task output), not this
  session's Fable 5.1. They read the safety-critical surface and changed nothing; every
  finding was re-verified by this session on Fable 5.1 before anything was acted on, and
  the two skeptics per finding are what the dispositions rest on. Ultracode was **on** for
  the session; under `0132`'s ruling that setting authorised nothing by itself, and this
  record does not cite it as if it had.
- **Supersedes / amends:**
  - **Opens the frozen envelope for the second and last time in 4.0.0** (`0130` decision 1,
    `0132` decision 6), by addition only (`0128` decision 3): one path, `/config/sitl`,
    with `GET` and `POST`; two `components.schemas` entries, `SitlConfigRequest` and
    `SitlConfigView`, each a sibling-file `$ref` to a schema generated from its model.
    **The one edit to an existing route's declaration** `0132` decision 5 authorised is
    made: both SITL posts' `400` description is trued to name the three codes it now
    carries. Nothing is removed, narrowed, or moved (decision 7's counters).
  - **Amends three pins and one list, each with its reason** (`0132` decision 6, decision 6
    below): `test_the_only_config_path_is_the_one_the_record_authorises` two → three;
    the generated-pair tuple twelve → thirteen; `test_the_census_is_not_vacuous` 64 → 66;
    `ALL_SCHEMA_FILES` +2. `with_400` is **unchanged**, measured rather than assumed.
  - **Moves one constant and deletes one helper**: `ERR_SITL_NO_TARGET_REGISTERED` leaves
    `backend/app/routes/sitl.py` for `backend/app/sitl/interlock.py`, where the guard
    raises it; `_no_target_registered()` is deleted (`0132` decision 5).
  - **Makes two helpers public**: `config_store.py`'s `_read_stored` → `read_stored`,
    `_write_stored` → `write_stored` (`0132` decision 3), and discharges that module's own
    third-file condition in its docstring.
  - **Discharges `0132` standing obligation 2** (this record, the drill, the evidence).
    Standing obligations 3 to 5 of `0132` stand as written and are restated at the end.
- **Related:** `0132` (this block's gate — every determination below is that record's,
  applied), `0130` and `0131` (`P16-A`'s gate and envelope record: the hardcoded refusal
  this block replaces with a lookup, `target_id` naming an entry, the result route
  untouched), `0128` decisions 1 to 4, `0090` and `0111` (the `/config/*` grammar and the
  generated pair), `0087` decisions 3 and 7, `0127` decision 3, `0032` decision 1, `0042`
  decisions 2 and 3, `0027` decision 3, `0030` decision 6, `0081` decision 4, `0080`
  decisions 3 and 5, `0085` decision 2, `0060` (digests over stored blobs), `run-block`
  §3, §5 and §7, blueprint §9.3, §10 and §16.

---

## Context — measured this session at `2d6321a`, not carried from the brief

**Push state first.** The session opened `ahead 4` with a clean tree — `3b7d9ac` (the
RC-4 verdict for the `438c620` push), `23f5f1f` and `1754004` (the brief and the row),
`2d6321a` (`0132`'s amendment) — with `origin/main` at `ed98e48`, read by `git ls-remote`.
No pause file exists, the ledger holds no `### OPEN` entry, and `board.ps1 -Check` passed
171 rows. The close is therefore in `PUSH` mode, owned by `close-block.ps1`, which carries
those four commits and this block's two.

**Preconditions, re-run by `precheck.py` before the first edit and captured with `HEAD`
and an empty porcelain beside it** (evidence section 01): **12 OK, 2 DRIFT** — `F9` and
`F13`, each with the baseline reading `exit=127` because `.venv` is gitignored and absent
from the throwaway worktree, and each with a live line equal to its claim (`2.6.1
['discriminator', 'oneOf', 'title'] transport 1`; `29 36 False`). The four load-bearing
facts held: `F2` (served == frozen, both directions, at `:1257`), `F3` (two raise sites
at `:260` and `:277`), `F9` (the one-member union), `F14` (four `return empty` sites).
The block started from the state the brief described.

**Line endings, before the first edit** (evidence section 18): `routes/sitl.py` CR=313 and
`test_envelope_freeze.py` CR=2261, CRLF; every other file in the write set LF. Both CRLF
files were edited at byte level (`rb`, `\r\n` needles, `wb`) and end the block CRLF at
CR=336 and CR=2446 with **no mixed file** (the evidence's section 18 is the measurement;
the freeze test gained one line after the review trued its seam docstring); every LF file
is still LF; every new file is LF.

---

## Decision 1 — the envelope diff as applied: one path, two components, two descriptions trued

`contracts/openapi.json` was edited **canonically** — the stored bytes were first shown to
equal `json.dumps(doc, indent=2) + "\n"`, the parsed document was edited, and it was
written back the same way; the census in decision 7 asserts the same round trip on both
sides.

- **`/config/sitl`** is `/config/verification`'s declaration **key for key** — the same
  keys in the same order at every level, names swapped — placed **directly after** it.
  `GET` → `200` `SitlConfigView`, `401`, `500`; `POST` → `200` `SitlConfigView`, `401`,
  `422`, `500`, with a `required` `requestBody` of `SitlConfigRequest`. Every `401`, `422`
  and `500` is byte-for-byte the sibling's; only the two `200` schema refs and the prose
  differ, and the pin
  `test_sitl_config_is_declared_in_the_verification_config_shape` holds it to the sibling
  rather than to a copied literal.
- **`components.schemas.SitlConfigRequest`** and **`.SitlConfigView`**, each
  `{"$ref": "./schemas/<Name>.schema.json"}`, placed **directly after
  `VerificationConfigView`** so the three config pairs sit together; the path is placed
  beside its sibling for the same reason. (`P16-A` appended its three at the end; both
  placements are additions and neither pin reads order.)
- **Both SITL posts' `400` description** — *"No simulation target is registered"*, false for
  two of the three codes the `400` now carries — is trued in place to name all three, on
  `0131` decision 4's precedent, and the two descriptions are kept **identical** because
  `test_both_sitl_write_routes_declare_the_refusal_they_produce` asserts `deploy_400 ==
  run_400`. Drill `M14` reverted one of the two and that pin fired.

**The two schema files were generated, not typed.** The generator (`gen_schema.py`, in the
evidence) first proved itself against `P16-A`'s `SitlDeployRequest.schema.json`: regenerated
from its model minus the description, it equals the stored file minus the description,
values and key order alike (`keys-and-values-equal=True key-order-equal=True`). Only then
did it write the two new files, on the same form — `$schema`, `title`, `description`, then
every key `model_json_schema()` emits. Each carries `AdsTarget` under `$defs` and
`targets.items` as a `oneOf` with **one** member and `discriminator.propertyName ==
"transport"` (with the `mapping` Pydantic adds beside it).

## Decision 2 — the shapes as landed, and the two places the shape was read rather than decided

```
AdsTarget                          extra=forbid, frozen
  transport   Literal["ads"]       const "ads" in the schema; the discriminator
  id          str                  Field(pattern=^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$) -- IN the schema
  ams_net_id  str                  validated: six dot-separated decimal octets, each 0-255
  port        int                  Field(ge=1, le=65535); REQUIRED, no default

SitlTarget = Annotated[Union[AdsTarget], Field(discriminator="transport")]

_TargetList(BaseModel)             NOT on the wire: carries `targets` and the ONE uniqueness
                                   validator all three models below inherit
SitlConfigRequest(_TargetList)     extra=forbid, frozen; targets required, may be empty
SitlConfigView(_TargetList)        extra=forbid, frozen; targets required
SitlConfigFile(_TargetList)        extra=ignore, frozen; targets = ()

AllowlistedTarget                  @dataclass(frozen=True, slots=True); entry: AdsTarget
require_simulation_target(target_id: str) -> AllowlistedTarget
```

Every line of that is `0132` decision 2 and the brief's *shapes* block, applied. Two things
were **read from the record rather than decided**, and are stated so the reading is
reviewable:

1. **The AMS Net ID grammar admits one spelling per address.** `0132` decision 2 fixes
   *"six dot-separated decimal octets, each 0–255"* and *"comparison is exact — no
   case-folding, no trimming beyond what the pattern refuses"*. An exact string comparison
   only makes the address-uniqueness check honest if the grammar admits one spelling per
   address, so an octet is `0` or `[1-9][0-9]{0,2}` — a leading zero (`01.0.0.1.1.1`) is a
   `422`, because accepting it would let two spellings of one controller pass the
   uniqueness check. Pinned by name in `test_explicit_ams_net_id_grammar_is_validated_not_merely_typed`.
   Any widening is a record. **The test caught the first implementation**: its
   trailing-newline case (`127.0.0.1.1.1\n`) passed Python's `re.match` against a `$`
   anchor, which accepts a newline before the end; the check now uses `fullmatch`. The
   `id` pattern, enforced by pydantic-core's own engine, refused `sim-1\n` correctly all
   along.
2. **A numeric-string `port` is coerced to the integer.** `"851"` posts as `851`, exactly
   as `context_length` and both verification integers behave (Pydantic's lax mode, the
   shape `0132` fixes without `strict`). The session's first draft of the test expected a
   `422` there; that expectation was the session's, not the record's, and the test now
   says what the record says. The stored file holds the integer either way, so the address
   on disk is never ambiguous. A `strict` port is an addition a later record may make.

**One validator, shared through a base class.** The brief asked for *"one
`model_validator`, shared"* between the request and the file. `_TargetList` carries the
`targets` field and the one `_targets_are_unique` validator; the three wire and file models
subclass it, each with its own `model_config` and its own wire-visible docstring (the base
has none and is not on the wire). So the request and the file **cannot** disagree on what a
duplicate is, which is the property the sharing exists for; the view inherits it too, at no
cost. Drill `M02` overrode the validator on the file model alone and the
duplicate-on-disk pin fired. **The address key is ADS-specific** —
`(transport, ams_net_id, port)` is `0132` decision 2's tuple — so a second transport adds
its own key there, and the check is typed over the seam so mypy points at that line the
moment a second member arrives without one. The review found the seam comment omitting
that edit from its join list; the comment, the freeze pin's docstring and this record now
name it.

**The read-versus-write asymmetry is pinned in both directions.** `SitlConfigFile` is
`extra="ignore"` at the top level and `AdsTarget` is `extra="forbid"`, so a future top-level
key is ignored while an unknown key *inside an entry* makes the whole file read as empty
(`test_store_is_lenient_at_the_top_level_and_strict_per_entry`); drill `M16` flipped the
entry to `ignore` and three pins fired, the whole-dict schema comparison among them.

## Decision 3 — the store: a third fixed-key file, read fail-closed, and two helpers made public

`sitl-config.json`, `{"targets": [...]}`, in the data directory beside its two siblings;
`SITL_CONFIG_FILENAME`, `read_sitl_config()` and `write_sitl_config()` live in
`interlock.py` beside the guard, the way `0111` kept `VERIFICATION_CONFIG_FILENAME` beside
its readers. `config_store.py`'s two helpers dropped their underscores (`F6` had shown zero
callers outside the module; the four in-module call sites and the two prose mentions in its
comments were updated, and `test_config_route.py` needed no edit), and its docstring gained
the paragraph `0132` decision 3 asked for: the third file exists by record and the store
has still not started to grow.

**Fail-closed, pinned seven ways plus two.** Seven forms of garbage in the file — not JSON,
a list, a string, `targets` not a list, an entry missing three parts, an entry missing
`port`, an entry with an unknown transport — each read as the empty list, each make both
write routes answer `ERR_SITL_NO_TARGET_REGISTERED`, none delete the file, and `GET
/config/sitl` reports `{"targets": []}` over each. A duplicated `id` on disk and a
duplicated address on disk read the same way: **not first-wins, not a fourth guard
outcome**, exactly as `0132` decisions 2 and 4 say. Drill `M10` made the reader construct a
failed validation unvalidated (*"garbage read as a list"*) and seven pins fired; `M09` made
the atomic replace a copy and both the new and the existing `.tmp` pins fired.

**Accumulates nothing.** Two writes leave one file; a list posted, read back through `GET`
and posted again is **byte-identical** on disk, because the entry's keys land in the
model's order and `write_stored` serialises the same way every time.

## Decision 4 — the guard, the capability, and the pin over the bare token

`require_simulation_target(target_id: str) -> AllowlistedTarget` reads the file on **every**
call (pinned: a list emptied between two calls refuses on the second; a file corrupted
between two calls refuses on the second), has no HTTP in its signature (pinned by
`inspect.signature`), and produces `0132` decision 4's three outcomes and no fourth:
empty list → `ERR_SITL_NO_TARGET_REGISTERED`; a non-empty list without the id →
`ERR_SITL_TARGET_NOT_REGISTERED`, naming the id; the id on the list → the capability. Drill
`M01` removed the empty-list arm and `M13` made the unknown-id arm answer the empty-list
code; each was caught by the direct-call pin and by a route pin.

**The transport branch is a `match` with one arm.** `match entry.transport: case "ads":
return AllowlistedTarget(entry=entry)`, with the comment naming OPC-UA's arm. mypy 1.8
accepts the exhaustive match over `Literal["ads"]` with no fall-through and no
`assert_never` (evidence section 17: `Success: no issues found`, run live over the
finished tree), and the converse is **drilled, not asserted**: `M20` adds `"opcua"` to the
discriminator's `Literal` with no second arm, and mypy exits non-zero naming
`Missing return statement` — so a second member added to the union and not to the match
fails type-checking rather than falling off the end. The review found the first draft of
this paragraph stating that as an established result while the only mypy capture in the
scratchpad was a stale red one; both halves are now measured.

**`AllowlistedTarget` is a frozen, slotted dataclass**, constructed only in `interlock.py`:
no `model_validate`, `model_construct` or `model_copy`; no `__dict__`; assignment raises
`FrozenInstanceError`. The entry it holds is frozen too, and `model_copy` or
`model_construct` on `AdsTarget` mint a new *entry*, never a capability, so a legitimately
obtained capability cannot be re-pointed except through the constructor forms the caveat
below names (the review probed exactly this and both skeptics confirmed it).

**The pin over the bare token is implemented by AST, at NODE granularity.**
`test_the_capability_token_is_only_ever_imported_or_annotated_outside_the_unit` walks every
`.py` under `backend/app/` except the unit and classifies every node that *is* the token: a
`Name` (or a quoted forward reference) inside a function argument, return or `AnnAssign`
annotation is permitted, an unaliased `ImportFrom` alias is permitted, and every other
token node — an alias (`M04`), a call (`M05`), a subclass, an `import ... as`, a bare name, a
string — is an offence *whatever shares its line*; a textual occurrence with no node behind
it, a **comment or docstring**, is an offence too. **The first form of this pin was
line-granular and the review broke it**: a forged construction sharing a line with a
permitted annotation — `t: AllowlistedTarget = AllowlistedTarget(...)`, the very shape both
call sites use — passed with zero offences (found independently by two lenses, 2/2 and
2/2). The pin was rewritten by node, a self-check test over thirteen synthetic sources pins
its own capability (each permitted form passes, each forbidden form fails, the same-line
mint included), and drill `M19` mints on the call site's own line and is caught. The
package-docstring catch was real and immediate too: `backend/app/sitl/__init__.py` named
the token in prose, the pin fired on its first run, and the sentence now says *"the
capability the guard returns"*. `0132` decision 4's caveat stands as written:
`dataclasses.replace` on a legitimately obtained capability names no token, a name
assembled at runtime names none either, and the review is the second control.

**The route annotates what it holds.** Both write routes read
`target: AllowlistedTarget = require_simulation_target(payload.target_id)` — the annotation
is the one permitted form besides the import, so the E4 grep prints one import line and two
annotation lines outside the unit, and the pin is demonstrably non-vacuous (it asserts at
least two permitted occurrences exist).

**No controller auto-discovery**, checked the way `0132` decision 4 specifies: one
alternation over code-shaped forms — `(add_route_to_plc|broadcast|discover|scan)[a-z_]*\(`
— over `backend/app/sitl/`, zero matches, exit 1, and the same regex inside
`test_no_controller_auto_discovery_anywhere_in_the_package`. Nothing in the package names
the route-adding operation even in prose.

## Decision 5 — both write routes call the guard, and refuse a third way

Each handler validates its typed body, calls the guard, and — holding a capability with no
transport to hand it to — raises `_no_transport(target.entry.id)`, code
`ERR_SITL_NO_TRANSPORT` at `400`, naming the id. The guard is wired at **exactly two call
sites** (pinned textually and by AST, one call inside `deploy_sitl` and one inside
`run_sitl`; drill `M03` deleted one and three pins fired). `_no_target_registered()` and
the constant's definition left the module; `routes/sitl.py` imports exactly what it uses,
and ruff's `F401` gate is green. The result route is untouched.

**No job row, still.** `test_the_registered_refusal_writes_nothing_and_creates_no_job_row`
points the route module at a fresh store and reads its jobs table after both refusals:
empty. `DEF-63`'s shape does not come back through the third refusal, and the data
directory holds the same files before and after.

**The census moved in `0042` decision 3's order, and the order is on record.** The two new
sentences went into `ERROR_HELP` and the existing `ERR_SITL_NO_TARGET_REGISTERED` sentence
was trued first; `test_every_backend_code_has_a_sentence` and its reverse were green while
`test_the_census_is_not_vacuous` fired reporting `assert 66 == 64` (evidence section 13,
captured before the number moved); only then did the pin move to 66. `F10`'s two *"does not
exist yet"* sentences are gone: the grep exits 1 across both files.

## Decision 6 — the pins as they fired, and the one that stayed silent

| Pin | Before | After | What was seen |
|---|---|---|---|
| `test_the_only_config_path_is_the_one_the_record_authorises` | two paths | three, fourth-path tripwire, verb assertion repeated a third time | **Fired** on the third path before amendment — `At index 1 diff: '/config/sitl' != '/config/verification'` — with `test_the_served_path_set_is_exactly_the_frozen_path_set` **green in the same run** (evidence section 13) |
| `test_the_census_is_not_vacuous` | 64 | 66 | **Fired** reporting 66 with both direction pins green, before the number moved |
| the generated-pair tuple | twelve | thirteen, `SitlConfigRequest` | Green on first run; drill `M06` (a `port` default) made it fire alongside the both-direction pin |
| `ALL_SCHEMA_FILES` | 23 | 25 | Creates the validity check for the two new files. The first draft of this row read 22 → 24, two numbers typed from memory; the review parsed the literal at `2d6321a` and in the tree and both skeptics confirmed 23 → 25 — the +2 was right, the absolutes were not |
| `with_400` | six routes | six routes | **Did not move** — the census prints `with_400 moved: NO` with both sets, and `test_declared_status_codes_are_exactly_the_0027_set` did not fire, because nothing declares a new status. Checked rather than assumed |

Five pins are **new** in `test_envelope_freeze.py`: the key-for-key comparison to the
sibling declaration; the view pin on `LlmConfigView`'s form; the **whole-dict,
both-direction** comparison for the two generated files with `$schema`, `title` and
`description` popped (`DEF-64`'s local answer — drill `M11` dropped `$schema` from one file
and it fired; `M07` made the union a bare model and it fired beside the model-level seam
pin); the one-member `oneOf` pin with the 5.0.0 comment; and the live producerless test
for the third config path, which also reads `401` from both operations. The SITL path pin
(`F5`) is untouched.

## Decision 7 — the additive-only arithmetic, and `API_VERSION` did not move

Re-derived by machine over `git show 2d6321a:contracts/openapi.json` and the working tree,
both first shown to round-trip `json.dumps(indent=2) + "\n"` byte-identically (evidence
section 10):

| Measure | Base | After | Verdict |
|---|---|---|---|
| paths | 29 | 30 | ADDED — `/config/sitl` |
| `components.schemas` | 36 | 38 | ADDED — `SitlConfigRequest`, `SitlConfigView` |
| operations | 33 | 35 | ADDED — the `get` and the `post` |
| declared response codes | 132 | 139 | ADDED — the seven on the new path |
| operations with a `requestBody` | 16 | 17 | ADDED — the `post` |
| `with_400` | 6 | 6 | SAME, same six members |
| `required` lists / entries | 3 / 5 | 3 / 5 | SAME |
| existing operations whose declaration changed | — | 2 | the two SITL posts, **descriptions only** |
| existing `components.schemas` entries changed | — | 0 | — |
| every removal counter | — | 0 | — |
| `info.version` / `API_VERSION` | 1.0.0 | 1.0.0 | **did not move**; `backend/app/version.py` is `forbidden`, unstaged, porcelain empty |

Every number `0132` decision 6 predicted is the number measured.

---

## The mutation drill — twenty mutations, twenty caught, twenty restored, and two that taught something

Every new pin was broken once at **byte level**, run against the check meant to catch it,
restored from the captured bytes and verified by SHA-256 (evidence section 14, `0131`'s
form). The brief's ten (`M01`–`M12`, with `M04`/`M05` splitting the alias and the call),
six more the session added — the unknown-id arm (`M13`), one `400` description un-trued
(`M14`), the AMS grammar disabled (`M15`), an entry made lenient (`M16`), the third code
made to reuse the second (`M17`), the new `POST`'s `422` removed (`M18`) — and two the
review caused: the capability minted on the same line as a permitted annotation (`M19`,
caught by the rewritten pin) and a second transport literal added with no second `match`
arm (`M20`, caught by mypy rather than pytest — the one mutation checked by the type
checker, because the claim it tests is a type-checking claim).

**`M17` is the one that taught something, and the pin it exposed was fixed before the
drill was re-run.** With `ERR_SITL_NO_TRANSPORT` given the *value* `"ERR_SITL_TARGET_NOT_REGISTERED"`,
the live-route pin **passed**: it compared the wire against the same constant the mutation
had changed, so it was pinning *"the route emits what the module calls the code"*, not
*"three distinct codes, one per situation"*. Two other pins caught the mutation — the
census read 65 and the reverse direction found an orphaned sentence — so the mutation was
never uncaught, but the pin named for it was tautological with respect to the constant's
value. `test_live_routes_refuse_three_ways_one_code_per_situation` now asserts the three
codes as **literal strings** first, and the final run reads 20 of 20. Recorded because it is
the same shape as `P16-A`'s `M09`: a pin that reads through the thing it is meant to check
cannot see that thing change. **`M19` is the second**, and it came from outside: the review
found the line-granular token pin (decision 4) before any drill had, because every drill
mutation the session wrote happened to put the mint on its own line — the drill tests the
mutations its author can imagine, which is the argument for the review beside it.

## The review — fourteen findings, twenty-eight skeptic votes, and what was done with each

Run under the Workflow tool after the diff and this record existed and before preflight,
under the operator's read-only authorisation: five read-only lenses — records and bounds;
mechanics; safety; facts and claims; whether the tests pin — each capped at three findings,
then two skeptics per finding, each prompted to refute. **Thirty-three agents, twelve
minutes, fourteen findings: six stood 2/2, one stood 1/2, seven were refuted by both.** Two
lenses found the same defect independently (the line-granular token pin). Every finding was
dispositioned by this session by hand; no subagent wrote a file in the repository or the
scratchpad (evidence section 15: the scratchpad's SHA-256 listing before and after differs
only in the two listings themselves, and the porcelain reads fifteen lines before and after
with nothing staged).

| # | Finding | Votes | Disposition |
|---|---|---|---|
| 1 | The AMS Net ID leading-zero refusal is a shape decided in flight, not a reading; the port coercion is the only true reading. | 0/2 | **Refuted, and kept as a reading.** Both skeptics: `0132` decision 2 delegates the grammar's internals to *"the pattern"* it never spells out and pins exact comparison plus address uniqueness, which are jointly true only if one spelling names one controller; the same parametrised test refuses whitespace and a trailing newline on the same authority. Decision 2 above states the reading so it can be disagreed with. |
| 2 | The AMS grammar is invisible on the frozen surface (a validator, not a schema `pattern`), so a client validating the file passes bodies the server refuses. | 0/2 | **Refuted; noted.** The uniqueness checks are equally off the wire and always were; `0132` fixed the schemas as *generated from the model* and the file's description says the grammar is validated beyond the declared type. A schema `pattern` for the octets is an addition a later record may make. |
| 3 | The record is `accepted` and cites an evidence file and a review that do not yet exist. | 0/2 | **Refuted** — Method steps 13 → 14 → 15 order record, review, evidence by construction, and `0131`'s review adjudicated the identical finding. Filled now. |
| 4 | The token pin permits whole LINES: `t: AllowlistedTarget = AllowlistedTarget(...)` passes. | **2/2** | **Fixed** (decision 4): node granularity, a thirteen-case self-check, drill `M19`. |
| 5 | The seam's *"reshaping nothing"* omits `_require_unique_targets`, typed and keyed to ADS. | **2/2** | **Fixed** (decision 2): the comment, the freeze pin's docstring and this record name the address key as an edit of the join; the check is typed over the seam so mypy points at it. |
| 6 | `AdsTarget` still carries `model_copy` etc., so a capability can be re-pointed. | 0/2 | **Refuted**: both skeptics ran it — the entry is frozen, `model_copy` mints a new entry and leaves the capability untouched; re-pointing still needs the constructor forms `0132` decision 4's caveat names. One clarifying sentence added to decision 4 and the unit's comment. |
| 7 | `port: true` is accepted and stored as `1` — an address the engineer did not type; the server accepts what its schema rejects. | 1/2 | **Pinned as observed, not decided.** The mechanism is real (both skeptics reproduced it live); the refuting skeptic is right that it is the siblings' lax convention `0132` fixed the field with, and the same divergence already holds for `"851"`. A `strict` port narrows a shape the record fixed, so it is **not decided here**: named below as a question for the operator, with the recommendation, and pinned by name in the test so a record that adds `strict` fails a test rather than a memory. |
| 8 | The unknown-id help sentence folds the empty-list remedy back in, and no shipped surface states the cost of registering a plant PLC. | 0/2 | **Refuted**: the separation `0132` decision 5 buys is by code and exists; the two sentences carry disjoint diagnoses; the cost is a gate-record sentence about a policy, not user-facing copy. |
| 9 | `Status: accepted` with a placeholder review section and no after-capture. | 0/2 | **Refuted** for the same reason as 3, and the count the finding disputed was the plain-porcelain fourteen versus the `-uall` fifteen; the header now names both. |
| 10 | The pin table's `ALL_SCHEMA_FILES` 22 → 24 is wrong; the literal moved 23 → 25. | **2/2** | **Fixed** (decision 6): two absolutes typed from memory, corrected by parsing the literal. |
| 11 | The one-arm `match` type-safety claim is stated as a result while the only mypy capture is stale and red. | **2/2** | **Fixed** (decision 4): cited to the live mypy in evidence section 17, and the converse drilled as `M20`. |
| 12 | Same defect as 4, found by the tests-pin lens with the parameter-default and one-line-def variants. | **2/2** | **Fixed** with 4; both variants are in the self-check. |
| 13 | The port test cannot fail for the whole of its name (a JSON boolean is a non-integer that is coerced), and its docstring's positive claims are asserted nowhere. | **2/2** | **Fixed**: the test is renamed to what it refuses, and a second test pins the three lax coercions by name — `"851"`, `851.0` and `true` — as observed, on `0131`'s treatment of the `10.0` asymmetry. |
| 14 | The empty-list help sentence is untrue in the fail-closed case, where the file is non-empty. | 0/2 | **Refuted**: the sentence's referent is the allowlist as the product defines and displays it — `GET /config/sitl` shows `[]` over a corrupt file — and its second clause is conditional. |

**What the review cost and bought.** Of the seven findings that survived at least one
skeptic, six were real and each changed a file: the line-granular pin was a genuine hole in
the one mechanical control over minting the capability, on the exact shape the shipped call
sites use; the wrong table numbers were the session typing rather than measuring; the mypy
claim was prose about a run that had never been captured green. The seventh (`true` → `1`)
is real and is deliberately not decided here.

## Deviations from the brief, each with its reason

- **The token pin is AST-based rather than a grep, and node-granular after the review.**
  The brief said *"pinned by a test that greps the tree"*; the test walks the tree and
  classifies each token node, which catches everything a grep would and also a bare
  `AllowlistedTarget,` on its own line inside a parenthesised import (permitted) versus the
  same token inside a call on the same line as an annotation (refused). The E4 grep the
  brief names is still run and printed in the evidence.
- **Eight mutations beyond the brief's list** (`M13`–`M20`); the brief's list is a floor.
- **A base class carries the shared validator** rather than one decorator applied twice
  (decision 2). The sharing is the property; the mechanism is stated.
- **Two prose mentions of `_write_stored` in `config_store.py`'s comments were updated**
  beyond the *"four in-module call sites"*, so no sentence there names a function that no
  longer exists. A `#:` comment on `target_id` in `routes/sitl.py` was trued the same way.
- **The view also inherits the uniqueness validator**; the brief placed it on the request
  and the file. Harmless on a value built from a validated file, and stated.
- **The AMS grammar refuses a leading zero** and **a numeric-string `port` is coerced** —
  both readings of `0132`, stated in decision 2 so a reviewer can disagree with the reading
  rather than discover it.
- **Three mypy suppression comments were written into the new test module and removed**
  when E11's own sweep found them, before any commit: two attribute assertions were
  rewritten through `dataclasses.fields` and `getattr`, and the frozen-assignment probe
  through `setattr`. The sweep exists for exactly this and it worked on the session that
  wrote the file — and then fired a second time on the two sentences that *described* the
  removal by quoting the literal — a confession quote re-plants the retired literal, and
  an absence grep cannot tell prose about the thing from the thing; both sentences now
  paraphrase, and the sweep was re-run after they were rewritten.
- **`MILESTONE_2_MASTER_OUTLINE.md` is in the write set and is untouched**: no defect was
  found or closed here, and `DEF-64` stays where `0131` decision 6 and `0132` left it.

## What this record does NOT decide

- **The ADS library and the connection pre-flight**, `P16-D` — and with them the retirement
  of `ERR_SITL_NO_TRANSPORT` (standing obligation 3 below).
- **What the page shows.** `P16-I`; the two `ERROR_HELP` sentences describe the product as
  it is, and *"851, localhost"* is that panel's prefill, not the list's assumption.
- **OPC-UA's entry shape.** 5.0.0's gate record amends the one-member pins (obligation 4).
- **A `strict` port.** JSON `true` reads as port `1` today and `"851"` as `851` — the
  siblings' lax convention, which `0132` fixed the field with and this block pins as
  observed (review finding 7). **A question for the operator, not decided here:** whether
  `port` (and the two `gt=0` sibling integers, for consistency) should refuse anything
  that is not a JSON integer. The recommendation is yes, at `P16-D`'s record when the
  transport that would use the port arrives, as a narrowing of a safety-critical surface
  under `0020` decision 6 — a one-line change, a one-line pin amendment, one drill row.
- **A size bound, an `enabled` flag, an audit line, a connection test at registration, a
  schema `pattern` for the AMS octets.** Each an addition if a later record wants it; none
  exists.
- **`/settings`.** Untouched, still retired in principle and deferred in fact.
- **`DEF-64`'s fix.** Named, open, unowned; two files are held both ways locally.
- **`API_VERSION`'s value at 4.0.0.** `P16-L`, by derivation.
- **`0085` decision 2's context-reset precondition is NOT met after this block.** No
  `P16-C` brief exists on disk, so the boundary after this block is a fresh process, not a
  reset.

## Standing obligations this record opens or leaves standing

1. **`close-block.ps1` owns the close** — preflight, the ledger entry before the push, one
   push carrying the four earlier local commits and this block's two, one blocking watch,
   the tick, and the RC-4 verdict committed local and unpushed. Nothing here is ticked by
   hand.
2. **The evidence file** `docs/verification/evidence/v2-p16b-production-safety-interlock.txt`
   is machine-written and verified structurally before it is committed, and this record's
   review section is filled from it.
3. **`P16-D` retires `ERR_SITL_NO_TRANSPORT`** and, in doing so, owes: the census 66 → 65,
   the sentence removed from `ERROR_HELP` in `0042` decision 3's order, both SITL posts'
   `400` description re-trued to two codes, the literal pin in
   `test_live_routes_refuse_three_ways_one_code_per_situation` amended, and a drill in
   `M17`'s shape. Its client takes an `AllowlistedTarget` and never an address (`0132`
   standing obligation 3, unchanged), and `P16-G`'s executor calls
   `require_simulation_target` again at lease time.
4. **5.0.0's OPC-UA gate record amends three one-member pins** — the two file-level
   `len(oneOf) == 1` assertions and the model-level one — adds a `match` arm, and adds its
   own address key in `_require_unique_targets` (the edit the review found the seam
   comment omitting); the `_AMS_OCTET` grammar is ADS-specific and a second transport
   brings its own address validator.
5. **No ahead-count is stated here.** Re-derive it with `git status -sb`; this record is
   written before the block's two commits and any number would be stale by the first.
