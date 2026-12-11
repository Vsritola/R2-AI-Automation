# 0163 — `P16R-B`, the wire: the codec refuses what the controller cannot hold, a `REAL` expectation is compared against what it holds, the recorder counts every controller write, and the allowlist follows every alias

- **Status:** accepted
- **Date:** 2026-09-09
- **Block:** `P16R-B`, lane `L4` — **execution**, the second row of the 4.0.0 fix wave
  (`0161` decision 1). Safety-critical (the bytes that reach a controller and the verdict
  a person acts on are `run-block` section 5 surfaces: the apply gate's SITL counterpart,
  and `0144` decision 2's byte-for-byte promise), so the row takes its own record at
  execution (`0020` decision 6), on `0144`'s and `0162`'s shape. Seven review entries:
  `P16M1-04`, `P16M1-05` + `P16M2-02` (merged), `P16M2-01`, `P16M2-03`, `P16M2-04`,
  `P16M3-15`.
- **Model:** Fable 5.1 (`claude-fable-5-1`), checked **first** on entry. The brief's
  `model: fable-5` and `0161` decision 22 route this row to Fable 5; a point release is
  the tier (`0131`'s reading), so the routing is honoured and nothing is owed.
- **Helper agents / workflows:** **not put, and none used.** The operator's opening line
  read, verbatim, *"push e47d13c, then P16R-B"* — it named no helpers, and no Agent,
  Workflow or subagent call was made at any point: the reading, the patching, the
  eight-form allowlist drill, the thirteen-mutation drill, the evidence assembly and the
  close were done by hand. The `0132` ruling gates a helper CALL, and there was none to
  gate; this is neither the prompt-forbids form nor a decline. **The put-and-declined run
  stays at 71** (`0162`'s header, derived there); the 72nd is unearned and must be
  DERIVED before it is written.
- **Operator:** away, then briefly present. The brief's `autonomy: ping` tier (`0085`
  decision 6) applies: a `PushNotification` at close. One line arrived mid-session,
  verbatim *"prefect after that let's pause until tomorrow"*, read as: finish this row,
  then take no further row in this session. No gate question was put.
- **Supersedes / amends:** nothing frozen. **Executes `0161` decision 15** (the operator's
  answer 14) and `0161` decision 1's carve for this row. **Discharges `0162` standing
  obligation 2** (this row read `0162` decision 3 before pinning the codec half: the
  codec pin calls `PlcType.encode` directly and the client pin drives `write_symbol`
  directly, because `check_value` refuses the same character before a task can reach the
  codec). Makes `AdsClientError`'s docstring true in both directions the review found it
  false in (`P16M2-04`).
- **Related:** `0161` D1/D15/D18/D22/D23, `0162` D3/D5/D6/SO-2, `0144` D2/D6/D8, `0136`
  D2, `0134` D5, `0131`, `0085` D2/D6, `0080` D2/D3/D5, `0020` D6, intakes C21, C34, C35,
  C39.

---

## Context — measured this session at the block base `9246c9a`, not carried from the brief

The brief pins its four facts at `64e5148`; three commits touched the write set between
the brief and this block's base — `7bee832` (`P16R-F`), `2a0a512` (`P16R-M`) and `1a965f0`
(`P16R-A`) — and `precheck.py` at session open, before any edit, reported **F1 OK, F2/F3/F4
DRIFT**, every drift a line number and none a claim: `_met`'s `return bool(observed ==
expected)` had moved from `run.py:909` to `:978`, the recorder's `def variable_writes`
from `test_sitl_run.py:364` to `:365`, `_connection_names` from `:1507` to `:1830` and the
deploy allowlist test from `test_sitl_deploy.py:1403` to `:1589`, each with its text
unchanged. Treated as a reasoned exception under `precheck`'s own wording, recorded here
and in the evidence rather than halted on: the brief's claims held, only its pointers had
moved.

`probe_wire.py` — the `P16-M2` review's scratch script, still on disk at its recorded
digest `3d038c4e…6917f9ee` — re-run against the base tree prints the same 231 lines as the
review pasted, except two line cites moved by `P16R-A` and an ephemeral port: probe C2
still reads `REAL 0.1 … == literal: False` (and `2.3`, `21.7`, `100.1`, `3.14`, `0.001`;
`0.5`, `1.5`, `2.25` `True`; every `LREAL` `True`), probe G still reads `MAIN.rReal … write
0.1 then read back == approved: False` and `MAIN.sC39 … read "'ab?d'"`, probe B still
shows `s20.encode(C39) -> 3f where the character was`. Both intake halves reproduced before
anything was changed.

The nothing-was-written assertions: **five** `wire.variable_writes == []` sites at the
brief's commit (`:862`, `:888`, `:907`, `:1213`, `:1375`, as the brief corrected the
intake's six) and **eight** at the block base, `P16R-A` having added three; the count site
(`== 3`) is one at both. `struct.pack` cannot be made to raise `TypeError` by any single
value the ten formats take — a wrong kind is `struct.error` ("required argument is not an
integer" / "not a float"), an out-of-range float is `OverflowError` — so the fourth member
of the codec's exception set is pinned by driving it, not by provoking it (decision 2).

---

## Decision 1 — the codec refuses a `STRING` windows-1252 cannot spell (C39, codec half; `P16M2-01`)

`PlcType.encode` encodes a `STRING` **strictly**: `text.encode(STRING_ENCODING)`, no
replacement. A character outside windows-1252 raises `UnicodeEncodeError`, position
named, at the codec — the first place the fact is known — instead of reaching the
controller as `?`. **This is a change to the bytes that reach a controller** (`0020`
decision 6's surface): before it, the value a person approved and the value the target
held could differ with no error at any layer, which is exactly what `0144` decision 2
promised could not happen.

Two things stay as they were, named rather than slipped past. `wire_name` (`ams.py`) still
encodes a symbol NAME with replacement: the review measured that path as a lookup that
answers `0x710` symbol-not-found for a name outside the code page — harmless, nothing is
written — and it is a candidate bullet, not this row's fix. A `STRING` longer than its
declared length is still truncated by the codec: the review's `P16M2-05` (a candidate),
and `check_value` refuses that case before the first write.

The codec raises the standard library's exception and not `AdsClientError`, deliberately:
`ams.py` is the layout-and-codec module with no client vocabulary, `run.py`'s
`check_value` already refuses the same character by catching `UnicodeEncodeError` by
name, and the wrap is the client's job (decision 2). The four exceptions the codec can
raise are named once, `CODEC_ERRORS` in `ams.py` — `struct.error`, `OverflowError`,
`TypeError`, `UnicodeEncodeError` — so the client's wrap and the executor's check test
the same set.

Pinned by `test_wire_the_codec_refuses_a_string_the_code_page_cannot_spell_instead_of_substituting`
(`test_sitl_ads_client.py`), which shares its fixture string — `"ab" + chr(0x65E5) + "d"`
— with `P16R-A`'s run-level pin in `test_sitl_run.py`, asserts the position, asserts the
substitution it exists to stop, and asserts that a spellable character and the length
truncation are unchanged. Mutations M01 (the lenient encode restored) and M04
(`UnicodeEncodeError` dropped from the set) are caught.

## Decision 2 — the client raises the codec's four exceptions as `AdsClientError`, encoding before the handle (`P16M2-04`, both directions; C21 at its source)

**Direction one.** `AdsConnection.write_symbol` encodes the value BEFORE it asks for a
handle and raises `AdsClientError` — naming the symbol, its declared type and the value,
with the codec's own exception as `__cause__` — for any of `CODEC_ERRORS`. A refused value
puts exactly one frame on the wire, the symbol lookup; no handle is taken, so none is
released, and the controller is untouched. This closes intake C21 at its source:
`run_case`'s per-case catch (`0162` decision 5) keeps `struct.error` and `OverflowError`
beside `AdsClientError` as belt and braces, and its comment now says so.

**Direction two.** `AdsClientError`'s docstring no longer claims to be the base class for
everything the client raises. It says what is not under it and why: `connect_to_router`
raises the socket's own `OSError` BY DESIGN, exactly as the standard library does,
`test_client_a_closed_port_raises_the_standard_librarys_error` pins that contract and is
untouched and green, and the run executor catches `OSError` beside the class at the
connect (`0162` decision 6). On the write path, after direction one, everything the client
raises IS under it.

Pinned by `test_client_write_symbol_raises_the_codecs_four_exceptions_as_ads_client_error`
— three of the four driven through the double (`UnicodeEncodeError` on `MAIN.sText`,
`struct.error` on `MAIN.nInt`, `OverflowError` on `MAIN.rReal`), a frame recorder
asserting the lone `0x0009` lookup, the table asserted unchanged; `TypeError` driven
through a codec that raises it, because no single value provokes it from `struct.pack` —
and by `test_wire_the_error_base_class_says_what_is_not_under_it`. Mutations M02 (the wrap
removed), M03 (the whole wrap moved behind the handle) and M04 are caught. The first run's
M03 — an encode re-added behind the handle while the early, refusing one stayed in place —
ESCAPED, and that transcript is kept in the evidence as a finding about the mutant rather
than the pin: for a refused value the early encode raised first, so the mutant was
equivalent to the fixed code and no pin could tell them apart. Re-aimed to move the whole
wrap behind the handle, it is caught by the frame assertion.

## Decision 3 — a `REAL` expectation is compared against what the controller holds (`P16M2-03`; `0161` decision 15, the operator's answer 14)

`0161` decision 15, verbatim: **Operator's answer (14): *"Compare against what the PLC can
hold (Recommended)"*.** Binding on `P16R-B`: the approved value is **normalised through the
symbol's own codec before the comparison**, so a `REAL` expectation of `0.1` — which today
can never be met, because the value read back is the nearest single-precision float and
the comparison is against the decimal literal — is compared against what the controller
can actually hold. The alternative (refusing a `REAL` expectation that carries no
tolerance, at approval) was declined: it makes a legitimate exact-value expectation
unexpressable and still never puts the codec in the comparison path.

Executed as: `as_the_target_holds(plc_type, value)` in `run.py` is one round trip through
the variable's own codec, `plc_type.decode(plc_type.encode(value))`; `_met` normalises the
approved value through it **in both arms** — the tolerance-free `==` where the defect
lived, and the band, so a tolerance is measured from what the target holds rather than
from the literal — and takes the `PlcType` as a third parameter. The type reaches `_met`
along the one thread the brief permits: `run_case` gains `types`, the batch's resolved
type map that `check_batch` already checked every value against, and `_expect` gains the
expectation's own `PlcType`; the task passes the map it already built. **This is a change
to the verdict surface** (`0020` decision 6): a `pass` now means the reading equals the
value the controller can hold for the approved literal. The timeline entry names the held
value beside the literal whenever the two differ — `expected 0.1 (0.10000000149011612 as
REAL holds it): met` — so a reader sees why, and `LREAL`, the integers, `BOOL` and
`STRING` are unchanged because their round trip is the identity.

Why the round trip cannot raise on the run path: `check_batch` has already put every
approved value, expectations included, through `check_value` against this same resolved
type map, so the codec accepts it; the map is the one resolved before the first write, not
a second lookup on the wire.

Pinned by `test_engine_a_real_expectation_is_compared_against_what_the_target_holds`
(`0.1`, `2.3`, `21.7` written and expected back exactly through the double, `0.5` and an
`LREAL` as controls, the timeline detail asserted) and by
`test_engine_met_normalises_the_approved_literal_through_the_codec` (the comparison
without a wire, both arms, the identity types). Mutations M05 (the normalisation removed
from `_met`), M06 (the timeline no longer names the held value) and M12 (the wrong codec
threaded) are caught.

## Decision 4 — the recorder counts every controller write and excuses only the handle release (C35; `P16M1-05` + `P16M2-02`)

`test_sitl_run.py`'s `Wire` recorder property is renamed `controller_writes` and keeps
every `CMD_WRITE_CONTROL` frame and every `CMD_WRITE` frame whose index group is not
`IG_SYM_RELEASE_HANDLE` (`0xF006`) — `P16M2-02`'s Expected exactly. Not *every non-`0xF005`
Write*, as the brief's own carried-in fact warns: `release_handle` writes `0xF006` on the
way out of every typed read, so that rule counts a read as a controller write and fails
every nothing-was-written pin on a run that wrote nothing. The rename is deliberate: a
property called `variable_writes` that counts a `WriteControl` would be the misnomer C35
hid behind, and the old name promised more than its filter delivered.

All eight `== []` sites and the `== 3` count site read the new property; the count stays
three because a run never sends a `WriteControl` and its typed reads are excused. Pinned by
`test_hygiene_the_recorder_counts_every_controller_write_and_excuses_only_the_release`
against the double: a `WriteControl` counts (`(5, -1)`, the 8-byte body carrying no
group), a typed read does not while its `(3, 0xF006)` release is on the wire, a typed write
counts, and a raw `Write` to memory group `0x4020` counts even though the double refuses it
with `0x702`. Mutations M07 (the `WriteControl` arm dropped) and M08 (the release excuse
dropped, which also breaks the `== 3` count) are caught.

## Decision 5 — the allowlist follows a connection wherever it goes (C34; `P16M1-04`)

The intake named three edits — stash `ast.Name` targets, refuse `getattr`, accept a dotted
annotation. This row makes them and one rule that contains them: **a bound connection name
may appear in exactly two positions** — as the receiver of an attribute, which the
allowlist checks by method name, or as an argument handed to a function DEFINED in the
module at a parameter annotated as the connection type, which makes that parameter a bound
name in turn; the one forwarding call the module uses, `run_in_threadpool(f, *args)`, is
read as the call `f(*args)` it makes. Every other load of a bound name — an alias, a
`getattr`, a tuple or list holding it, a helper taking it unannotated, an attribute or
subscript stash, a return, an f-string — is an escape, listed with its line by the new
`_connection_escapes`. `_is_connection` accepts the bare, string and dotted spellings of
the annotation; `_opens_a_connection` counts the opener spelled bare or through its
module; the stash pin covers every assignment target kind. The three named edits would
have caught the drill's six forms; the rule catches the seventh alias nobody has written
yet, which is what an allowlist on the one module that writes a controller is for.

The intake's eight-form drill, re-run against the new helpers (in memory, no file written):
the unmutated control **SURVIVES** and the other seven are **CAUGHT** — `direct
connection.write_control` and the dotted-annotation helper by the method allowlist
(`forbidden=['write_control']`), `alias = connection` by the stash pin and the escapes,
`getattr`, tuple iteration, list subscript and the unannotated helper by the escapes alone.
Pinned by `test_hygiene_the_connection_is_never_stashed_where_the_pin_cannot_see_it`
(rewritten) beside the unchanged method-allowlist test; mutations M09 (an alias in the
product) and M10 (the connection handed to an unannotated helper) are caught.

## Decision 6 — the deploy allowlist gets the same helpers, and its import pin covers a plain `import` (`P16M3-15`)

`test_sitl_deploy.py`'s allowlist test bound a name by `with open_ads_connection(...) as x`
alone and read attributes on that name alone. It now uses the same four helpers as
`test_sitl_run.py` — its own copy, as the brief says, applied in the same commit — asserts
`_connection_escapes` empty for both modules, and its companion import pin refuses a plain
`import backend.app.sitl.<module>` beside the `ImportFrom` walk it already made, which is
the fourth item `P16M3-15`'s Expected names (`ast.Import` covered) and the one the three
C34 edits do not reach. The drill above ran against this copy too: control survives,
seven caught. Mutation M11 (`getattr` on the deploy package's connection) is caught.

## Decision 7 — what this row did not change, and why

- **`wire_name`'s replacement encode** — a lookup that answers `0x710`, harmless by the
  review's measurement; a candidate bullet, not this row's fix.
- **The codec's truncation and its lenient `BOOL`** — `P16M2-05`, a candidate; the value
  check in front of the codec refuses both.
- **The simulator's codec** (`backend/tools/ads_simulator/symbols.py`, forbidden) still
  substitutes, so the double holds exactly what a runtime would. That leniency masks
  nothing here: the codec pin calls `PlcType.encode` directly, and the client pin asserts
  the double's table unchanged after the refusal rather than reading a `?` back.
- **`test_ads_simulator.py`** is in the write set and untouched: its `string_type` is the
  double's, and its truncation pin describes a fake PLC receiving bytes, which is right.
- **`run_case`'s `struct.error, OverflowError` arms** stay, now belt and braces behind the
  client's wrap; the comment says so.
- **`run.py` beyond `check_value`, `_met` and the signature thread** — untouched, as the
  brief's halt condition requires; the two prose truings are inside `check_value`'s
  docstring and `run_case`'s existing comment.

## Consequences

- The bytes that reach a controller are the bytes a person approved, or nothing: a
  `STRING` the code page cannot spell is refused at the codec, at the client and at the
  executor's value check, three layers where there was one.
- A `REAL` expectation without a tolerance is meetable again, and the timeline says what
  the target holds for the literal whenever that differs from the literal.
- `run_case(connection, case, clock, job_id, types)`, `_expect(..., plc_type)` and
  `_met(observed, expectation, plc_type)` are the signatures; a later row that drives
  `run_case` directly passes the batch type map (`types_of` in `test_sitl_run.py` is the
  fixture for that).
- `ams.CODEC_ERRORS` names the codec's exception set once; `write_symbol` raises exactly
  it as `AdsClientError`.
- Both test modules' allowlists refuse every aliasing form the intake listed and the
  general shape behind them; the deploy import pin refuses a plain `import`.
- The four modules' narrow scope grows from 211 to 217 tests; both censuses of error codes
  are untouched (no code minted).

## Not decided here

- **`wire_name`'s strictness.** A candidate bullet.
- **Whether the codec should refuse truncation and a truthy `BOOL` itself** (`P16M2-05`).
  A candidate, as `0161` dispositioned it.
- **The simulator's own codec.** Forbidden here; a dev tool (`0134` D1).

## Standing obligations this record opens or leaves standing

1. **Any later row that calls `run_case` directly passes the batch type map** (`P16R-D`,
   which keys `run.py`, reads this before touching the call site).
2. **`P16R-B`'s eight-form drill script and its transcript live in this block's evidence**;
   a later change to either allowlist helper re-runs it and records the same shape —
   control survives, seven caught — or explains the difference.
3. **No ahead-count is stated here.** Re-derive it with `git status -sb`; this record is
   written before its own commit and any number would be stale by it.
