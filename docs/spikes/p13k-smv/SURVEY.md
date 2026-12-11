# P13-K survey: how much of the defect corpus is formally verifiable

**Block:** `P13-K` | **Records:** `0094 D8`, `0094 D10`, `0081 D3` | **Engine:** NuSMV 2.7.1

A throwaway spike. Nothing here is product, nothing imports it, and
`PINNED_ASSETS` is still `{}`.

`0094` decision 8 required the survey to come **before** the translation, because
the headline number is determined almost entirely by which block gets picked. This
file is that survey. `SUMMARY.md` carries what it means for 3.0.0.

## 1. The population

All twelve fixture directories under `eval/defects/`, and all twenty-two `.st`
files between them -- not a sample. These are hand-authored PLC logic already in
the repository, cut from `testdata/project/PlantLine/PlantLine_PLC`. They were not
written to suit this measurement.

`survey_stats.py` cross-checks the table against the corpus on disk in both
directions before it computes anything: every file named in the table must exist,
and every `.st` file on disk must appear in the table. It printed
`cross-check : PASS` at 12 directories and 22 files. A survey that quietly missed
a file would report a fraction over the wrong population, and nothing downstream
would notice.

## 2. What "the verifiable subset" means here

`BLUEPRINT_V2_5.md` section 9.2, line 149, verbatim:

> Defined verifiable subset: BOOL / bounded-integer state, enumerations, edge and
> timer abstractions. Constructs outside the subset are reported as *unverifiable*
> -- never silently skipped.

That is the whole definition the blueprint gives. It names types, not statements,
so the rule below is the reading this spike applied. **It is a reading, and a
reader may disagree with it** -- which is why the judgement (one IN/OUT verdict per
construct) lives in `survey.tsv` and the arithmetic lives in `survey_stats.py`,
kept apart so you can reclassify a row and re-run without re-checking any sums.

## 3. The classification rule, stated so it can be re-applied

### 3.1 The unit

One **construct**, of two kinds:

| kind | what counts as one unit |
|---|---|
| **D** | one identifier declared with a type in `VAR_INPUT` / `VAR_OUTPUT` / `VAR`. One unit per identifier. |
| **S** | one executable construct: a simple assignment; a function-block invocation; **each condition tested** in an `IF`/`ELSIF` chain; a `CASE ... OF` selector; a `FOR` header. |

Not units: `ELSE` (it tests nothing), a `CASE` label on its own, an empty statement
`;`, `END_IF` / `END_CASE` / `END_FOR`, and blank or comment lines. Statements
nested inside a control structure are counted separately, on their own merits.

### 3.2 The verdict

A construct is **IN** the subset if every type it declares and every operation it
performs is expressible with:

1. `BOOL` state and `AND` / `OR` / `NOT` / `XOR`;
2. **bounded-integer** state -- `INT`, `UINT`, `BYTE`, `WORD`, `UDINT` with a
   finite declared or inferable range -- with comparison and `+` / `-`;
3. **enumerations** (the `E_*` DUTs);
4. the **edge abstraction**, `R_TRIG` / `F_TRIG`;
5. the **timer abstraction**, `TON` / `TOF` driven by a `TIME` preset.

Otherwise it is **OUT**, and the reason is recorded from a fixed vocabulary.

### 3.3 Four sub-rules that decide the awkward cases

These carry real weight -- they are why the number is what it is, so they are
stated rather than left implicit.

- **Struct member access is IN; a whole-struct use is OUT.** Reading
  `fbVfd.stStatus.bFault` is IN, because flattening one `BOOL` member out of a
  struct is mechanical. Assigning `stStatus := fbMotor.stStatus` is OUT, because
  translating it means translating *every* member, and these structs carry `REAL`,
  `STRING(80)` and `DT` members that have no finite encoding. This is the single
  most consequential sub-rule: it is what makes a struct copy drag its
  unverifiable members along with it.
- **A nested FB instance is classified by its own interface.** `fbSensor :
  FB_Sensor_Discrete` is IN (BOOL in, BOOL out). `fbVfd : FB_Vfd` is OUT (its
  interface is `REAL` and `ST_MotorStatus`).
- **A user function call is IN only if its own signature and body are in-subset.**
  `F_Crc16` is IN -- `WORD`/`BYTE`/`INT` and `XOR`/`AND`/`SHR` throughout, so it
  unrolls. `F_Clamp`, `F_Scale`, `F_LinInterp` are OUT on `REAL`; `F_EngUnits` is
  OUT on its `STRING(16)` return.
- **An array is classified by its element type.** `ARRAY[0..255] OF BYTE` is IN.
  `ARRAY[1..64] OF ST_AlarmRecord` is OUT. Marked IN on the rule as stated, but
  see the state-space note in `SUMMARY.md` section 4 -- IN is not the same as
  tractable.

## 4. The result

Machine-generated, in full, in `survey-table.txt`. Reproduce with:

```bash
python docs/spikes/p13k-smv/survey_stats.py docs/spikes/p13k-smv/survey.tsv eval/defects
```

| fixture | units | in | out | in-subset |
|---|---:|---:|---:|---:|
| alarm-ack-level-not-edge | 15 | 13 | 2 | 86.7% |
| clean-clamp-inverted-limits | 7 | 0 | 7 | 0.0% |
| clean-edgelatch-rising-output | 13 | 13 | 0 | 100.0% |
| clean-engunits-kpa | 7 | 1 | 6 | 14.3% |
| clean-sequencer-hold-request | 14 | 14 | 0 | 100.0% |
| conveyor-trip-delay-slows-estop | 12 | 9 | 3 | 75.0% |
| cylinder-clamp-debounce-units | 4 | 4 | 0 | 100.0% |
| modbus-tx-counter-rollover | 14 | 13 | 1 | 92.9% |
| pid-reset-leaves-integral-term | 15 | 1 | 14 | 6.7% |
| recipe-index-guard-off-by-one | 11 | 8 | 3 | 72.7% |
| sensor-span-percent-division | 11 | 1 | 10 | 9.1% |
| vfd-speed-error-wrong-source | 15 | 2 | 13 | 13.3% |

**Set-wide: 79 of 138 constructs are in subset -- 57.2 percent.**

Why constructs are out, ranked:

| reason | count | share of out-of-subset |
|---|---:|---:|
| `REAL` | 33 | 55.9% |
| `STRUCT-WHOLE` | 8 | 13.6% |
| `STRING` | 8 | 13.6% |
| `USER-FN-OUT` | 5 | 8.5% |
| `NESTED-FB-OUT` | 3 | 5.1% |
| `ARRAY-OF-STRUCT` | 2 | 3.4% |

## 5. The choice of translation subject

Made **after** the survey and on the survey's own number, which is what `0094`
decision 8 required.

- **Median of the twelve fractions: 73.86 percent.** Twelve values, so the median
  is the midpoint of the sixth and seventh.
- The sixth and seventh are `recipe-index-guard-off-by-one` at 72.7 percent and
  `conveyor-trip-delay-slows-estop` at 75.0 percent. **Both sit 1.14 points from
  the median** -- an exact tie, and unavoidably so, because the median *is* their
  midpoint.
- **The tie-break is stated in `survey_stats.py` as a constant**, not chosen after
  the numbers were seen: absolute distance to the median, then the larger construct
  count, then fixture id. Larger construct count, because more surface means the
  measurement rests less on any single call.
- That selects **`conveyor-trip-delay-slows-estop`, 12 constructs to 11**.

**Chosen: `conveyor-trip-delay-slows-estop`, in-subset fraction 75.0 percent,
against a set median of 73.86 percent.**

Said plainly, because the tie is real: `recipe-index-guard-off-by-one` was an
equally defensible subject and would have measured something different but not
less true -- a bounded-integer range check, where this one measures a timer and a
safety interlock. The tie-break rule decided it, and the rule was written before
the tie was known to exist.

## 6. The finding the numbers did not have to produce

**The distribution is bimodal, not clustered.** `0094`'s method assumed a median
would be meaningful; it is, but only just, and the shape is the more useful result.

- Widest gap between adjacent fractions: **58.4 points, from 14.3% to 72.7%**.
- **Five** fixtures below it, spanning 0.0% to 14.3%.
- **Seven** fixtures above it, spanning 72.7% to 100.0%.
- **Zero** fixtures inside it.

There is no middle. A block in this corpus is either mostly verifiable or almost
entirely unverifiable, and which one it is turns on a single question: does it
carry `REAL` state. The brief asked for this to be reported in `SUMMARY.md` if it
turned up, and it did.

## 7. Files

| file | what it is |
|---|---|
| `survey.tsv` | 138 rows, one per construct. The judgement. |
| `survey_stats.py` | the arithmetic and the corpus cross-check. |
| `survey-table.txt` | machine-generated output of the above. |
| `fb_conveyor.smv` | the hand translation of the chosen fixture. |
| `symbol-map.tsv` | SMV name to ST symbol, per section 9.2's symbol-mapping requirement. |
| `render_trace.py` | applies the map to a transcript. |
| `nusmv-transcript.txt` | the engine run, piped. |
| `trace-st-names.txt` | the same transcript in ST symbol names. |
| `SUMMARY.md` | what this means for 3.0.0. |
