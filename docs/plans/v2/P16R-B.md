# P16R-B — the wire: a character the PLC cannot hold is refused, a REAL is compared against what the PLC holds, the recorder counts every controller write, and the allowlist catches its six bypasses

```yaml
block: P16R-B
lane: L4                  # backend/app/sitl/ams.py, ads_client.py; the wire tests; serial
dep: [P16-M, P16R-A]      # X1 reports through ERR_SITL_RUN_VALUE_TYPE, which is A's check_value fix; without A the same value lands as ERR_SITL_RUN_FAILED (run.py:1085-1090)
autonomy: ping
model: fable-5            # 0161 D22: safety-critical (the bytes that reach a controller; 0144 D2's byte-for-byte promise)
records: ["0161 D1", "0161 D15", "0161 D18", "0161 D22", "0144 D2", "0136 D2", "0020 D6", "0085 D6"]
read_set:
  docs/verification/review-p16/FINDINGS.md: [71, 400, 620, 736]   # the answered sheet; the P16-M2 section whole
  backend/app/sitl/ams.py: all
  backend/app/sitl/ads_client.py: all
  backend/app/sitl/run.py: [590, 640, 890, 1010, 1060, 1090]   # check_value; _met (:900), _expect (:912) and run_case (:980) -- X2 has to thread the type map through all three -- and the call site at :1069-1082 where `types` is built and then not passed
  backend/tests/test_sitl_run.py: all                          # the Wire recorder (:364-380), the AST allowlist (:1500-1560), the C34 drill
  backend/tests/test_sitl_ads_client.py: [780, 860, 1010, 1025]   # and P16M2-04's other direction: test_client_a_closed_port_raises_the_standard_librarys_error (:1017-1020) asserts a bare OSError, which the docstring must stop contradicting
  backend/tests/test_ads_simulator.py: [820, 880]
  backend/tests/test_sitl_deploy.py: [240, 265, 1110, 1120, 1380, 1440]   # the sibling recorder P16M2-02 names as the alternative shape (:245-263) and its assertion (:1116); the deploy allowlist helper (P16M3-15, :1403)
write_set:
  - backend/app/sitl/ams.py
  - backend/app/sitl/ads_client.py
  - backend/app/sitl/run.py
  - backend/tests/test_sitl_run.py
  - backend/tests/test_sitl_ads_client.py
  - backend/tests/test_ads_simulator.py
  - backend/tests/test_sitl_deploy.py
  - docs/decisions/
  - docs/verification/evidence/v2-p16r-b-the-wire.txt
forbidden:
  - backend/app/sitl/replay.py
  - backend/app/sitl/staging.py
  - backend/app/sitl/cases.py
  - backend/app/routes/
  - backend/app/executor.py
  - backend/app/graph/
  - backend/app/parsers/
  - backend/tools/ads_simulator/    # the double's codec substitutes identically (symbols.py:106); making IT strict would mask the product-side test
  - contracts/
  - frontend/
  - scripts/
  - .github/
facts:
  - id: F1
    claim: "PlcType.encode for STRING encodes with errors=replace and truncates to the declared length, so a character outside windows-1252 reaches the wire as a question mark (C39's codec half, P16M2-01)"
    at: 64e5148
    rederive: 'grep -n -e "raw = text.encode(STRING_ENCODING, errors=\"replace\")" backend/app/sitl/ams.py'
  - id: F2
    claim: "REAL is a four-byte little-endian float, so 0.1 round-trips as 0.10000000149011612, and _met compares an untoleranced expectation with == (P16M2-03)"
    at: 64e5148
    rederive: 'grep -n -e "REAL = PlcType(\"REAL\", 4, \"<f\"" backend/app/sitl/ams.py; grep -n -e "return bool(observed == expected)" backend/app/sitl/run.py'
  - id: F3
    claim: "the Wire recorder's variable_writes reads only Write frames to the symbol-value group (0xF005), so a WriteControl and any write to another group are invisible to the nothing-was-written assertions (C35, P16M1-05 + P16M2-02). The fix is NOT *every non-0xF005 Write*: IG_SYM_RELEASE_HANDLE (0xF006) is written by release_handle on the way out of every typed read (ads_client.py:351-352), so that rule would count a read and fail all five assertions"
    at: 64e5148
    rederive: 'grep -n -e "def variable_writes" backend/tests/test_sitl_run.py'
  - id: F4
    claim: "the AST allowlist recognises a call on a connection only when the receiver is a bare ast.Name already in `bound` (test_sitl_run.py:1563-1566), so getattr, an aliased import, a stashed Name and three more forms pass it (C34, P16M1-04); names themselves are bound three ways (:1509-1514), so it is the CALL-SITE test that is narrow, not the binding; the deploy test has its own copy of the helper (P16M3-15)"
    at: 64e5148
    rederive: 'grep -n -e "def _connection_names" backend/tests/test_sitl_run.py; grep -n -e "def test_hygiene_symbol_info_is_the_only_method_called_on_a_connection" backend/tests/test_sitl_deploy.py'
exit:
  - id: X1
    claim: "PlcType.encode refuses a STRING that windows-1252 cannot carry (strict encode, a typed error) instead of substituting; the timeline can no longer show approved text the controller does not hold (C39, 0144 D2). The run reports it as ERR_SITL_RUN_VALUE_TYPE only once P16R-A has landed -- check_value still passes the value today (run.py:615, errors=replace, P16M1-02, assigned to A) and after this row's X4 wrap the codec error arrives as AdsClientError and is caught at run.py:1085-1090 as ERR_SITL_RUN_FAILED. Hence the dep on A"
    proof: a codec test in test_sitl_ads_client.py and the run-level test P16R-A adds share one fixture string; mutate-the-pin recorded
  - id: X2
    claim: "A REAL expectation is compared against what the PLC can hold: _met normalises the approved literal through the symbol's own codec (decode(encode(expected))) before comparing, LREAL is unchanged, and 0.1 approved against a PLC holding 0.1 is met (0161 D15, answer 14: 'Compare against what the PLC can hold')"
    proof: test_sitl_run.py drives 0.1, 2.3 and 21.7 through respond() and asserts met; a control asserts 0.5 still met and LREAL exact; mutate-the-pin recorded
  - id: X3
    claim: "The recorder counts every CMD_WRITE_CONTROL frame and every CMD_WRITE whose index group is NOT IG_SYM_RELEASE_HANDLE (0xF006) as a controller write -- P16M2-02's Expected exactly, and the reason the rule is not *non-0xF005* -- and the FIVE nothing-was-written assertions (test_sitl_run.py:862, :888, :907, :1213, :1375; the ledger corrected the intake's six) fail against a halted PLC (C35). The sixth site, :944, is a count of 3 and is stated separately if it gains the WriteControl arm. The allowlist stashes ast.Name targets, refuses getattr, accepts a dotted annotation and catches all six aliasing forms the intake's drill lists (C34); the deploy helper gets the same three changes in the same commit (P16M3-15)"
    proof: the C34 EIGHT-form drill from the intake re-run against the new helper -- the unmutated CONTROL still SURVIVES and the other seven are caught, which is the drill's own recorded shape, not *every form refused*; a WriteControl on the double counted; a typed read asserted NOT counted; mutate-the-pin recorded for each
  - id: X4
    claim: "(P16M2-04) AdsClientError's docstring -- *Base class for everything the client raises* (ams.py:224-225) -- is made true in BOTH directions it is false in. Direction one: the codec's struct.error, OverflowError and TypeError (the set check_value already names at run.py:639), plus UnicodeEncodeError once X1 lands, are wrapped as AdsClientError at the client (closing C21 at source, with P16R-A's per-case catch as belt and braces). Direction two: connect_to_router raises a bare OSError BY DESIGN and test_client_a_closed_port_raises_the_standard_librarys_error (:1017-1020) pins it -- so the docstring says so instead of being contradicted, and that pin stays green untouched"
    proof: the docstring quoted before and after; a test asserts the wrap for each of the four exception classes; :1017-1020 asserted green unchanged
  - id: X5
    claim: "The decision record names the strict-encode refusal and the codec-normalised comparison as changes to the bytes-and-verdict surface (0020 D6) and quotes 0161 D15 and answer 14 verbatim"
    proof: the record's path and decision list in the evidence
evidence: v2-p16r-b-the-wire.txt
```

## What this block is

`0144` D2 promised the controller holds the approved bytes, byte for byte, and `P16-M2`
found two ways it does not: a substitution on encode and a comparison against a value the
wire cannot carry. The two test-only fixes (the recorder, the allowlist) are the ones written
to cover each other and both blind today. The decision on the REAL comparison was the gate's
(answer 14) and is not re-put.

## Method

1. Re-run F1–F4; halt on drift. Read the `P16-M2` section whole. `probe_wire.py` is **not in
   the evidence** — it is an untracked scratch file whose path and digest are recorded at
   `v2-p16m2-review-wire.txt` §2. Re-run its C2 and G to see `0.1` fail; **if it is gone,
   re-derive both from the output pasted at §3a** — this is a baseline read, not a fix
   attempt, and the two-attempt budget does not run on it.
2. Write the record (X5), then fix in order X1, X2, X3, X4, one pin each, mutating each.
3. Narrow scope: `pytest backend/tests/test_sitl_ads_client.py backend/tests/test_ads_simulator.py
   backend/tests/test_sitl_run.py backend/tests/test_sitl_deploy.py -q`, output to a file.
4. Preflight; close.

## Budget

`0161` D18. Estimate ~143k (reading ~45k). Well inside the band; no split point is owed.

## Halt conditions

- A fix that needs `run.py` beyond `check_value`, `_met`, **and the signature thread X2 requires**
  — `_met` has no `PlcType` and the resolved `types` map (built at `:1069`) is never passed on,
  so the codec can reach `_met` only through `run_case(:980) -> _expect(:912) -> _met(:900)`.
  Those three signatures ARE permitted; anything else in `run.py` is `P16R-A`'s (and A is now
  this row's dep, so it has landed). A contract edit is a halt either way.
- The C34 drill leaves a form the new helper still passes after two attempts.
- Two failed mechanical attempts at any step (no elevation sentence: already Fable 5).

## Carried in from `P16-M` (the review's findings, re-derived by hand 2026-09-06)

Measured in the session that applied the review, not taken from it.

- **X2 cannot reach the codec without a signature change.** `_met` (`run.py:900`) takes
  `(observed, expectation)` and no `PlcType`; `_expect` (`:912`) calls it; `run_case` (`:980`) is
  called as `run_case(connection, case, clock, job_id)` at `:1080-1081`. The `types` map is built at
  `:1069` and goes only to `check_batch`. Halt condition 1 now names the thread explicitly.
- **`0xF006` is a write on every READ.** `IG_SYM_VALUE_BY_HANDLE = 0xF005` and
  `IG_SYM_RELEASE_HANDLE = 0xF006` (`ams.py:126`, `:129`); `release_handle` sends a `write` to
  `0xF006` (`ads_client.py:351-352`) and `read_symbol` releases in a `finally`. So *every non-0xF005
  Write* counts a read as a controller write and breaks all five assertions.
- **Five, not six.** `grep -n "wire.variable_writes" backend/tests/test_sitl_run.py` returns
  `:862, :888, :907, :944, :1213, :1375` — five `== []` and one `len(...) == 3` at `:944`.
- **The codec's exception set is `(struct.error, OverflowError, TypeError)`** (`run.py:637-640`),
  not `UnicodeEncodeError`; that one arrives only with X1's strict encode.
- **`docs/plans/v2/P16R-B.md` is tracked and LF-only (CR=0) before and after this edit.**
