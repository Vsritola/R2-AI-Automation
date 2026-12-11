# 0135 — `P16-C` as applied: the simulated ADS target answers six commands, refuses the rest with the real error, and runs on a derived clock

- **Status:** accepted
- **Date:** 2026-09-02 (the session's local date; the machine-written captures in the
  evidence carry UTC)
- **Block:** `P16-C`, lane `L2`, executing `docs/plans/v2/P16-C.md` as authored at
  `205520b` under `0134` (row restated at `4174cd3`).
- **Why this record exists at all.** `0134` decision 1 makes the double a **dev tool**,
  not a product feature, and the brief's Method step 12 says in terms that the executing
  session *"owes no second record unless it deviates from this brief or finds a durable
  fact."* Both happened, so the record is owed rather than optional: three deviations
  (Decision 2) and twelve points the brief's own tables leave open, decided in flight
  under `V1_SLICE_MASTER_PLAN.md` §6.4 and listed here with the test that pins each
  (Decision 1). No safety-critical surface is touched — `backend/app/` is forbidden whole
  to this block and is byte-untouched — so `0020` decision 6 is not what compels this
  record; the brief's own sentence is.
- **Model:** **Opus 5** (`claude-opus-5`) — checked **first** on entry, before the
  preconditions, as the row and the brief both require. `0134` decision 5 routes
  execution for every remaining Phase 16 row to Opus 5, and the brief's `model: opus-5`
  line was met by the session it names. Opus 5 is above `0080` decision 5's *frontier*
  floor, so the ordinary escalation sentence — *"recommend elevation to Fable 5"* —
  would have been owed on a halt after two exhausted fix attempts. **No halt occurred
  and no fix budget was exhausted**, so none is carried.
- **Helper agents:** **every file in this block was written by this session**, and every
  command in the evidence was run by it. `0134` decision 5 is the standing answer for the
  rest of 4.0.0 — read-only helpers need no fresh question, and *"a helper that would
  write is not authorised by this ruling and never was"* — so no question was put and
  none was needed. Read-only helpers were used once, for an adversarial review of the
  finished diff before preflight, on `run-block` §4's terms. **They were requested on
  Opus 5 explicitly**, because a helper runs on the model its agent type configures and
  not on the model of the session that spawned it — the thing that surprised `P16-B`, and
  named here rather than left to surprise again. Forty-eight agents ran: six reviewers,
  forty-two skeptics. The guard against a read-only reviewer writing anyway is mechanical
  and is in the evidence: the repository porcelain and a SHA-256 listing of every
  scratchpad file, before and after, showing **no pre-existing file modified outside this
  session's own capture directories, nothing disappeared, and no new file this session
  did not author**. Ultracode was **on**; it authorised nothing by itself.
- **Supersedes / amends:** nothing. It **applies** `0134` decisions 1–4 without changing
  them, and adds no public contract: no route, no schema, no error code, no dependency,
  no envelope change. `API_VERSION` does not move and `contracts/` is untouched.

## Context — measured this session at `4174cd3`, not carried from the brief

All fifteen of the brief's `facts[]` were re-derived with `scripts/tools/precheck.py`
**before the first edit**, against a throwaway worktree at each fact's `at:` commit:
**15 OK, 0 DRIFT**, the three load-bearing ones (F2, F4, F8) among them. The capture sits
in the evidence with `HEAD` and an empty porcelain beside it, because it cannot be
reproduced afterwards — the block changed the tree.

What landed: five modules at `backend/tools/ads_simulator/` and one new test module at
`backend/tests/test_ads_simulator.py`, **58 tests**, all passing in about 3.5 seconds.
Nothing else in the repository changed. The five `-k` groups the brief's exit criteria
select by (`frames`, `loopback`, `refusals`, `scan`, `hygiene`) were shown to **partition
the module exactly** — collected as sets of node ids and compared, not inferred from
counts that happen to sum: no test in two groups, none in none.

## Decision 1 — twelve points decided in flight, each with the test that pins it

The brief's *The shapes* section fixes the wire layouts and says the executing session
*"pins them as bytes and does not re-derive them"*. It does that. But a table that fixes
a field's position and width does not always fix its value, and a table of refusals does
not fix the **order** two refusals are checked in. Twelve such points came up. Each is
**reversible**, **adds no public contract**, and touches **none** of `run-block` §5's
safety-critical surfaces, so §6.4's latitude applies — on its own terms, which require
naming the test that pins the choice and recording it. Both are done here.

| # | The point the brief leaves open | Decided as | Pinned by |
|---|---|---|---|
| 1 | The brief says *"one `threading.Lock`"*; `advance()` holds it for a whole cycle and then calls the caller's logic, which reads and writes the table through `Scan`. A plain `Lock` deadlocks on the first callback. | **`threading.RLock`** — still one lock object, which is what the brief fixes. | `test_scan_logic_may_read_and_write_the_table_under_the_cycle_lock`, which drives the cycle from another thread under a deadline so a lock that stopped being re-entrant **fails** rather than hangs a CI leg |
| 2 | Whether `0xF003` returns the same handle for repeated requests for one name. | **A fresh handle per request**, as a real TwinCAT runtime issues them: two clients get different handles and releasing one leaves the other valid. | `test_loopback_two_clients_hold_independent_handles` |
| 3 | `AdsSymbolEntry.flags` — the brief fixes the field's position and width, not its value. | **Zero.** No flag is claimed: read-only-ness is enforced by the `0x704` refusal on the write path, not advertised in the entry. | `test_frames_symbol_info_by_name_is_pinned_byte_for_byte` (the whole 49-byte entry, byte for byte) and `test_loopback_symbol_info_by_name_carries_type_size_and_data_type_id` |
| 4 | What a payload too short to hold its own fixed fields answers. | **`0x705`** parameter size not correct — the code already in the brief's table, and the truthful one. | `test_refusals_a_truncated_ads_payload_answers_parameter_size` |
| 5 | What a payload whose declared length disagrees with the bytes that followed answers, and whether that is checked before or after the index group. | **`0x705`, before the group is looked at**: the frame must be self-consistent before what it asks for can be read at all. | `test_refusals_a_frame_level_size_error_is_answered_before_the_group` |
| 6 | The order of the three write-path refusals when more than one applies. | **Unknown handle `0x710`, then not permitted `0x704`, then wrong size `0x705`** — permission is the more fundamental refusal, so a system symbol written with the wrong length answers `0x704`. | `test_refusals_a_write_to_a_system_symbol_answers_not_permitted` and `test_refusals_a_length_that_is_not_the_symbol_size_answers_parameter_size` |
| 7 | On `0xF003`/`0xF009`, whether an unknown name or a wrong read length is reported when both apply; and what `0xF009` answers when the client's buffer cannot hold the entry. | **Name first (`0x710`)**, because *symbol not found* is the more informative answer; a buffer smaller than the entry answers **`0x705`**. | `test_refusals_an_unknown_name_answers_symbol_not_found`, `test_refusals_a_length_that_is_not_the_symbol_size_answers_parameter_size` |
| 8 | What a **served** index group reached through a command that does not serve it answers — the handle groups are `ReadWrite`'s, release is `Write`'s. | **`0x702`**, under the table's own *"any other"* row: each command has its own set of served groups. | `test_refusals_every_unserved_index_group_answers_invalid_index_group`, which drives every combination |
| 9 | The AMS/TCP `reserved` word, and the request AMS header's own `data_length` field. | **Both read and not acted on.** The double constructs only `reserved == 0` frames; a frame carrying anything else still declares a length the reader must honour to stay in sync, and then fails the 32-byte floor or the command-id lookup like any other malformed input — the safe direction. No refusal the brief did not name was invented. | The framing rule itself is pinned by the `frames` group; the **absence** of an extra refusal is stated here rather than pinned, and is named as such |
| 10 | ADS states 7–14, which the brief's table elides with an ellipsis. | **Filled in from Beckhoff's own `ADSSTATE` enum** (`SAVECFG` … `RESUME`), as Method step 3 instructs for *"the ADS states … as named constants"*. Only the values the brief writes out are load-bearing. | `test_frames_every_wire_number_is_the_documented_one` pins `RUN` 5 and `STOP` 6; `test_refusals_an_out_of_range_ads_state_answers_invalid_parameter_values` pins the ceiling at 16 |
| 11 | Whether the ADS port is range-checked at construction. | **Yes, 1–65535** — character for character `AdsTarget.port`'s `Field(ge=1, le=65535)` in `backend/app/sitl/interlock.py`, so the double cannot be started at an identity an allowlist entry could not carry. | The constructor raises; `test_hygiene_the_ams_net_id_grammar_is_the_interlock_grammar` pins the other half of that identity, the Net ID grammar |
| 12 | WriteControl's `device state` word. | **Accepted and ignored**; `ReadState` always answers device state `0`, which is the shape the brief pins. | `test_frames_write_control_is_pinned_byte_for_byte` and `test_frames_read_state_is_pinned_byte_for_byte` |

**None of these is a shape the brief fixed and this session changed.** Every layout the
brief writes out is implemented as written and pinned as bytes.

## Decision 2 — three deviations from the brief, each with its reason

### 1. The drill flipped the byte order rather than dropping the marker — and the reason is measured, not asserted

Method step 10 names *"a `<` dropped from one `struct` format"* as one of the thirteen
mutations. **That mutation was run and is undetectable here**, and the measurement is in
the evidence rather than the reasoning: all **nine** struct formats in the package are
naturally aligned, so the native form has the same size as the little-endian form, and
the native byte order on x86-64 **is** little-endian. The AMS header packs to identical
bytes both ways (`little == native -> True`). Both CI legs are x86-64, so this is not a
local accident.

The mutation that actually tests what the marker is there for is the **opposite** byte
order, and that one is caught (`little == big -> False`). It was drilled in its place.
Both are shown, so a later reader is not left to wonder why the brief's wording and the
drill table disagree.

**Consequence:** the drill ran **fourteen** mutations, not thirteen — twelve of the
brief's thirteen as written, the byte-order flip standing in for one, and one extra
described next.

### 2. Two tests were added the brief did not enumerate, both pinning shapes the brief itself fixes

- **`test_frames_every_wire_number_is_the_documented_one`.** Without it the refusal tests
  were **self-consistent**: they compared a response against the package's own constant,
  so a constant changed in the package and read back by the test would have agreed with
  itself. The brief's thirteenth mutation — *"`0x701` for notifications changed to
  `0x0`"* — would have **escaped** if applied at the constant. So the wire numbers are
  now pinned against written-down literals, and the mutation was drilled twice: **M9a**
  at the server (caught before the test existed) and **M9b** at the constant (caught only
  because it does). This is the one place the drill changed the tests rather than only
  exercising them, and it is what let the drill be honest.
- **`test_loopback_a_string_is_windows_1252_nul_padded_and_truncated_on_write`.** The
  brief fixes `STRING(n)` as *"n+1 bytes, windows-1252, NUL-padded, truncated on write"* —
  four separate ways to be wrong, and the ten-type round trip exercised none of them
  directly, because its value fitted and was ASCII. Added after the read-only review
  named the gap. Its two non-ASCII characters are written as `\u` escapes so the source
  file stays pure ASCII, which the census in the evidence confirms.

### 3. The standalone entry point gained `flush=True`, after driving it found a real defect

`E1` asks only that `--help` exits 0. Driving the module the way `P16-J` will — as its
own process, reading its endpoint line from a pipe — **hung until the timeout killed
it**: Python block-buffers stdout when it is a pipe, so the endpoint line never reached
the parent. **A terminal run cannot find this**, because a terminal is line-buffered,
which is why exercising the artifact rather than only testing it is what found it. The
two startup lines now flush, and `test_hygiene_the_standalone_cli_announces_its_endpoint_to_a_pipe`
pins it by starting the module from a parent process under a deadline. The fix is inside
the write set (`__main__.py`).

## The mutation drill — fourteen mutations, fourteen caught, fourteen restored

Every new pin broken once at byte level, the pin that should catch it run, the file
restored from bytes captured before the edit, and the restoration verified by **SHA-256**
rather than assumed. The full table is in the evidence. Two things about the harness are
worth carrying forward:

1. **The bytecode caches are deleted before each run.** A mutation that does not change a
   file's length can otherwise be masked by a cached `.pyc`, because the cache is
   validated on the source's mtime at **one-second** resolution — and a drill applies,
   runs and restores well inside one second. This is a general trap for any
   mutation harness in this repository, not a fact about this block.
2. **The `backend/app` import mutation was made on a scratch copy**, not in the tree,
   because `backend/app/` is forbidden to this block and the brief's Method step 10 says
   *"a scratch copy"* for exactly that reason. The clean copy answers exit 1, the mutated
   copy exit 0, and the same rule the pytest pin applies finds the same line. **The
   in-tree pytest pin was therefore drilled by its rule and not by its file**, and that
   limitation is stated in the evidence rather than glossed.

## The review — forty-two findings, forty-two refuted, and the two that changed something anyway

Six read-only reviewers, one per dimension (wire-layout fidelity, the refusal table,
scope and the forbidden list, whether the pins are real, threading and hang analysis,
ordinary correctness), each finding then handed to a skeptic told to **refute** it and to
default to refuted when the brief leaves the point open. **Forty-two raised, forty-two
refuted, none survived.**

That is not the same as the review having found nothing, and this record does not present
it that way. Several refutations conceded a **real mechanism** and classified it as a
point the brief leaves open — precisely Decision 1's list, which is why that list is
twelve entries and not the smaller number a first pass would have produced. And one
finding, refuted as *"a test-coverage preference"*, named a genuine gap on a shape the
brief **does** fix; it produced the STRING test above. **A refuted finding is not
automatically a worthless one**, and two of these changed the work.

## What this record hands the blocks that follow, as facts

- **To `P16-D`:** the refusal ordering in Decision 1 rows 4–8 is what a client will meet,
  and it is now a fact rather than an inference — a wrong-size read answers `0x705`, a
  system-symbol write answers `0x704` **before** size is considered, and a served group
  reached through the wrong command answers `0x702`. `0134` decision 6's own list —
  the pyads Windows import fact, the endpoint-mapping question with its safety flag, and
  the four real failures to pre-flight against — stands unchanged and unprejudiced: **no
  ADS library was added**, and the three dependency declarations are byte-identical to
  the base commit.
- **To `P16-J`:** the standalone drill runs, end to end, and the evidence records a
  complete transcript of it — the endpoint line, `ReadDeviceInfo`, `ReadState`, a handle
  by name, a typed read, the free-running cycle counter advancing over ADS, and a
  notification refused with `0x701`. Deviation 3 is the thing that would otherwise have
  bitten that block on its first run.
- **To `P16-G`:** the cycle counter and cycle time are readable over ADS at the two
  `PlcTaskSystemInfo` names, and both refuse a write.
- **To `P16-K`:** whether a real TwinCAT runtime answers those two paths by these exact
  names is that block's single drill to confirm. **A mismatch there is a finding, not a
  defect here** — the brief says so and this record repeats it so the drill is not
  mistaken for a regression. `AdsSymbolEntry.flags` being zero (Decision 1 row 3) is a
  second thing worth comparing against a real runtime on the same bench.

## What this record does NOT decide

- **Which ADS library `P16-D` ships**, and how its client maps an allowlist entry to a
  TCP endpoint. `P16-D`'s record, with the installer cost measured first (`0128`).
- **Notifications, sum-up commands, the reserved `0xF004`, symbol and data-type upload
  streams.** Each is refused with the real ADS error today; each is an addition under a
  later record if a block needs it. None is stubbed.
- **The OPC-UA double.** 5.0.0 (`0128` decision 1).
- **What `P16-F` deploys against.** `0134` named this; nothing here changes it.
- **Whether the operator overrides `0134` decision 5 for `P16-D` or `P16-K`.** Flagged in
  those rows; theirs to answer at each gate.

## Standing obligations this record opens or leaves standing

1. **`P16-D`'s brief cites `0134` decision 6 and Context** for the pyads fact and the
   endpoint question, **and this record's Decision 1** for the refusal ordering its client
   will meet. It still carries the `AllowlistedTarget` signature fact `0132` standing
   obligation 3 requires.
2. **The absence that keeps the double out of the bundle is load-bearing and is pinned.**
   Nothing under `backend/app/` or `installer/` may import `backend.tools`; PyInstaller
   collects what `backend/app/main.py` imports, so the day that absence ends is the day a
   fake PLC ships to a customer. `test_hygiene_nothing_in_the_product_or_the_installer_imports_backend_tools`
   is the guard, and it is not decoration.
3. **Loopback-only is a construction, not a default** (`0134` decision 4). `serve()` takes
   no host, the CLI offers no host option, and the package holds exactly one address
   literal. A later block that adds a host parameter halts to `0134`, not to this record.
4. **`0133` standing obligations 3 and 4 stand as written**, untouched by this block: the
   third refusal `ERR_SITL_NO_TRANSPORT` still stands on both write routes and `P16-D`
   retires it.
5. **No ahead-count is stated here.** Re-derive it with `git status -sb`; this record is
   written before its own commit and any number would be stale by the first.
