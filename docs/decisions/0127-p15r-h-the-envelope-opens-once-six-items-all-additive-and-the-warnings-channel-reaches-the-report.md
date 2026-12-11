# 0127 — P15R-H: the envelope opens once — six items, all additive, and the warnings channel reaches the report

- **Status:** accepted
- **Date:** 2026-08-29
- **Block:** `P15R-H`
- **Model:** Fable 5 (satisfies the brief's Opus 5 frontier floor; the warnings
  channel is the untrusted-content family, `0031` decision 5)
- **Decided by:** operator, at the `0122` gate (decision 4: *"full truing +
  warnings channel"*); executed here with no widening
- **Scope:** `contracts/schemas/VerificationReport.schema.json`,
  `contracts/schemas/VerifyRequest.schema.json`,
  `contracts/schemas/RepairTrace.schema.json`, `backend/app/main.py`,
  `backend/app/routes/generate.py`, `backend/app/routes/verify.py`, and the
  four pin files the exit criteria name. `contracts/openapi.json` moves **not
  at all** — every schema this record touches is registered there by `$ref`
  to its file, and a diff appearing in `openapi.json` is a halt, not a detail.
- **Discharges:** `0116` standing obligation 4 (the repair-trace route's
  missing `response_model_exclude_none`, decision 3 there); `0116` decision 8's
  handed-forward truing; findings P15B-05, P15B-06, P15B-07, P15F-01, P15F-04
  (register `docs/verification/review-p15/FINDINGS.md`, dispositioned at
  `0122` decisions 3–4)
- **Related:** `0122` D4 (the authorization), `0020` D6 (why a record),
  `0031` D5 (the untrusted-content family), `0028` D4 (`/ui`'s precedent),
  `0116` D3/D8, `0108` D7 and `0120` D2 (the additive-census form this record
  follows), `0087` D4 (the first opening), `0026` (the freeze itself)

## Context

`0122` decision 4 authorized **one** opening of the frozen HTTP envelope for
block `P15R-H`, enumerating six items and closing the list: *"One block
(`P15R-H`), one decision record at execution, one authorized opening of the
frozen envelope."* This is that record. A seventh item wanting in is the
block's own halt condition; none arrived.

The reason the opening is worth having at all is item 6. Today a verification
model that obeys the untrusted-content declaration (`0031` decision 5) and
records *"this code contains text addressed to me"* records it into
`VerificationOutcome.warnings` — whose own field docstring calls it the only
place a reviewing engineer learns that fact — and both consumers drop it
before any human can read it (P15F-01, safety-critical). The repair loop's
trace has carried the same channel per iteration since the loop's own
declaration — `RepairIteration.warnings` landed on the model at `P13-G` and
on the wire at `P13-H2`, citing `0097` decision 2; the verification report,
the surface an engineer actually reads, carried nothing.

Items 1–5 are truings and tightenings the review measured: two false
description sentences, one undeclared served path, one uncompared schema
file, and one route serving `null` where its own stored file omits the key.

## Decision 1 — `counterexample.property`'s description is trued (item 1)

**Question.** `VerificationReport.schema.json:69` describes `property` as
*"as the engine received it"* — false since `P14-G`, because `verify.py`
hands `run_property` the requirement's **stored** ST text while the `.smv`
model is built from `_resolve_property`'s rewrite (`0114` finding A, `0116`
decision 8).

**Decision.** The sentence becomes the one `RepairTrace.schema.json`'s copy
of the same shape already carries: *"The formal property text as it was
posed, which is the requirement's stored ST text and is not necessarily what
the requirement says now."*

**Reason.** The two copies describe the same field produced by the same code
path; `P14-I` corrected the trace's copy and left this one because the rest
of `contracts/` was forbidden to it — its write_set named
`RepairTrace.schema.json` alone, which is `0116` decision 8's own account of
why the sentence survived. Descriptions in this hand-parked schema are
repo prose — no pin compares them, which is exactly why the sentence survived
two blocks after being measured false.

## Decision 2 — `VerifyRequest`'s description stops predating the engine (item 2)

**Question.** `VerifyRequest.schema.json`'s description still says *"The body
is validated and is not yet consumed by an engine: the verification agent
that reads it is P13-F, and 0081 decision 4 bounds this block to the
declaration"* — false since `P13-F` shipped and doubly so since `P14-F` wired
the engine (P15B-05).

**Decision.** The sentence is replaced with what the machine does: the body
is consumed by `verify_task` — the verification agent `P13-F` declared reads
the stored answer it names, and since `P14-F` the pinned engine runs against
each posed property. The provenance sentence (generated from the model,
`0087` decision 2) and the one-required-field sentence stay.

**Reason.** The generated-pair pin deliberately excludes top-level `title`
and `description` (*"this repo's prose, not Pydantic's"*), so the truing is a
hand edit to the schema file and the model does not move. The model's own
docstring never carried the sentence — measured: zero matches in
`backend/app/routes/verify.py`.

## Decision 3 — `/` is hidden, and the path sets are pinned equal (item 3)

**Question.** The served `/openapi.json` advertises `/` — a 29th path the
frozen contract has never declared — because `@app.get("/")` lacks the
`include_in_schema=False` that `0028` decision 4 deliberately gave `/ui`
(P15B-06). No test compared served paths to frozen paths, so the divergence
was unpinned.

**Decision.** Two moves. `backend/app/main.py`'s root route gains
`include_in_schema=False`, on `0028` decision 4's own reasoning — that record
already declared `/`'s absence from the frozen document *"correct and
intended"*, and the generated schema now agrees with it. And
`test_envelope_freeze.py` gains a served-vs-frozen **path-set equality** pin,
so a 30th path cannot arrive unnoticed in either direction.

**Reason, and one supersession stated plainly.** `0028` decision 4 closed
with *"No pin is added and none is needed"* — reasoned from "nothing compares
the generated schema to the committed document", which was true and is
exactly how `/` drifted in unnoticed. The pin this record adds supersedes
that sentence for **paths**: the divergence it said could not disturb the
pins is the divergence P15B-06 measured. The rest of `0028` decision 4
stands, including its caveat that `openapi.json` is not a complete inventory
of what the server *answers* — `/` and `/ui` still answer; they are hidden
from the schema, not retired.

## Decision 4 — the eleventh pair, and the file joins the validity census (item 4)

**Question.** `RequirementsFormalizeRequest.schema.json` is the one contract
schema whose **content** nothing compares: the generated-pair tuple stops at
ten, and `ALL_SCHEMA_FILES` in `test_contracts.py` does not list it
(P15B-07). `P14-G` wrote the file and did not add the pair.

**Decision.** The pair `(RequirementsFormalizeRequest,
"RequirementsFormalizeRequest")` becomes the eleventh entry in
`test_envelope_freeze.py`'s tuple, and the filename joins
`ALL_SCHEMA_FILES` with the comment convention `0090`/`0101`/`0111`
established: adding the entry is what **creates** the check, not what
satisfies it.

**Reason.** Re-derived before the edit, not assumed: the committed file
already matches `model_json_schema()` on every compared top-level key (drift
list empty, this session), so the addition is pure tripwire — it changes what
is *watched*, not what is *true*. No numeric count pin exists to move;
the tuple and the list are both explicit enumerations.

## Decision 5 — the served trace stops carrying nulls its stored file omits (item 5)

**Question.** `GET /generate/{job_id}/repair` declares
`response_model=RepairTrace` without `response_model_exclude_none`, so the
served document carries `"counterexample": null` and `"loop_start": null`
where the stored `repair/{job_id}.json` omits the keys (`0116` decision 3,
which was forbidden to touch the route and handed the fix forward unowned —
standing obligation 4 there).

**Decision.** The route gains `response_model_exclude_none=True`, matching
the verification result route and both graph routes. The schema's two
nullables — the only two on the whole tree — are tightened **back** to
`"object"` and `"integer"`, and their descriptions, which narrate the
served-vs-stored split by name, are rewritten to describe the healed state.
The line-287 pin in `test_repair_trace_route.py` that deliberately asserted
the null-carrying behaviour (*"asserted rather than corrected"*) flips to the
omission assertion its own comment anticipated, and the real-response-body
validation test additionally asserts **no null appears anywhere** in the
served document.

**Reason.** `0108` decision 6's rule — optional, and omitted rather than sent
as null — now holds at both addresses, which is what the schema's own
description says it governs. The stored direction was always settled
(`write_trace` serialises with `exclude_none=True`), so old traces on disk
validate against the tightened schema unchanged and no `schema_version` bump
is implied. A tightening that restores the stored form is the additive-census
shape `0108` decision 7 already classified (*"a tightening"*). The flag and
the schema move in one commit; the flag alone or the schema alone each leave
a window where the served body fails its own declared schema.

**One carve-out, named so the census cannot be misread later.** The schema
governs the file and the route — *its two addresses* — and nothing else.
Trace copies **embedded in committed eval scorecards** are a third population
this record deliberately does not govern: the eval harness serialises cards
with `model_dump(mode="json")` and **no** `exclude_none`, so rows there carry
`"counterexample": null` and would not validate against the tightened
branches. Nothing validates them against this schema — the harness reads
cards back through the Pydantic model, which admits `None` — so nothing
breaks; but a later session adding the obvious pin (validate embedded traces
against the published schema) would trip on committed history. That
divergence is candidate-row material (align the card's serialisation or
record the split as intended), not this block's work.

**A consequence stated for the record:** `response_model_exclude_none`
applies recursively to the whole response model. Today exactly two fields can
be `None`; any future optional-`None` field anywhere in the trace tree will
be omitted from the wire when absent, which is the verification report
route's semantics and is here on purpose.

## Decision 6 — `VerificationReport` gains `warnings`, and the severed channel is wired (item 6, SAFETY-CRITICAL)

**Question.** The verification agent's `warnings` channel — the
untrusted-content declaration's reporting channel, `0031` decision 5 —
is severed before the report: `verify_task` reads only `outcome.claims`, the
token `warnings` appears zero times in `routes/verify.py`, and the frozen
report schema has no member that could carry it (P15F-01).

**Decision.** Four coupled moves, one commit:

1. `VerificationReport.schema.json` gains a top-level `warnings` member:
   `array` of `string`, `default: []`, **not** in `required`, inside the
   existing `additionalProperties: false`. Optional and defaulted is what
   lets every report stored before this field existed validate unchanged —
   the same reasoning `producer` recorded when 3.0.0 added it.
2. The `VerificationReport` model in `routes/verify.py` gains
   `warnings: tuple[str, ...] = ()`, mirroring the schema field for field as
   the parked-schema round-trip requires.
3. `build_report` gains a trailing `warnings: tuple[str, ...] = ()`
   parameter and writes it onto the report. Both prior call shapes still
   mean what they meant; the repair coordinator's and the eval harness's
   calls do not move.
4. `verify_task` passes `warnings=outcome.warnings` — the seam P15F-01 found
   severed, closed at the exact line that dropped the value.

A new report therefore serves `"warnings": []` when the model recorded
nothing — an empty tuple is not `None`, so `exclude_none` does not drop it —
and the schema admits both the absent key (old documents) and the present
one. **The channel is written to the report and is never fed back to any
model**, the same rule `RepairIteration.warnings` records: feeding it back
would hand an attacker the loop.

**Reason.** The declaration tells every agent to record injected
instructions *so the engineer can see what their own project contains*.
Extraction and formalization store theirs into the requirement set; the
repair loop stores its per-iteration copy; verification alone reported into
nothing — and verification is the surface whose report an engineer reads to
decide whether to trust the code. The render half is deliberately **not**
here: `P15R-I` owns it, which is why that row depends on this one.

## What this opening is pinned by

| Change | Pinned by |
|---|---|
| Description truings (items 1, 2) | repo prose in a hand-parked schema; no pin compares descriptions — recorded here, verified by the evidence census |
| `/` hidden (item 3) | the new served-vs-frozen path-set equality pin in `test_envelope_freeze.py` |
| Eleventh pair (item 4) | the generated-pair loop itself, from this commit on; `ALL_SCHEMA_FILES` parse check |
| `exclude_none` + tightened nullables (item 5) | `test_repair_trace_route.py`'s flipped omission pin and the no-nulls walk in the served-body validation test |
| `warnings` member (item 6) | the grown parked-schema round-trip in `test_envelope_freeze.py`; the end-to-end route test in `test_verify_route.py` driving a scripted injection warning into the served report |

## API_VERSION, re-derived against the diff

The rule is `0077` decision 6's and `0107` decision 3's: `API_VERSION` moves
only when the HTTP contract **breaks**, the arithmetic is re-run at every
opening, and a non-zero removal counter is a **halt, not a decision a block
takes**. The census this record requires — `git show` of each `contracts/`
file at the pre-block commit against the post-change file, counting removed
paths, removed schema members, removed `required` entries, removed enum
values, and entries added to any **pre-existing** `required` list or enum —
is machine-derived in the block's evidence
(`ev:v2-p15r-h-contracts-opening.txt`), per `0108` decision 7's form. The
expected and required outcome: every removal counter zero, additions exactly
the `warnings` member, the two nullable-branch tightenings (the stored form,
restored), and prose. `contracts/openapi.json` byte-identical.
`API_VERSION` stays `1.0.0`, and the pin
`test_api_version_did_not_move_when_the_envelope_opened` holds unedited.

## Consequences

- **`P15R-I` owes the render half** of the warnings channel: the report page
  showing `warnings` to the engineer. Until it lands, the wire and the stored
  report carry what the UI does not yet draw — the channel is no longer
  severed, and it is not yet displayed.
- **What `P15R-I`'s render needs to know, recorded HERE deliberately.** A
  `## Carried in from P15R-H` append to that block's brief was drafted and
  then reverted: `docs/plans/v2/` is outside this block's write_set and the
  staged-set discipline refuses the path, so this record — a licensed file —
  is the carrier, extending `0085` decision 3's fallback shape from
  *brief-does-not-exist* to *brief-not-licensed*. The facts: (1) `warnings`
  is **top-level** on the report — beside `job_id`/`items`/`summary`, not on
  the item. (2) A new report **always serves the key** — `"warnings": []`
  when the model recorded nothing, because an empty list is not `None` and
  the result route's `exclude_none` does not drop it; a report stored before
  this block lacks the key on disk and is served `[]` from the model default.
  Absent and empty mean the same thing and the renderer must not distinguish
  them. (3) The prompt routes a **wider channel** than injection reports
  alone: `verify_st.md` tells the model warnings holds *anything the engineer
  should read* — something it could not check, an assumption it had to make,
  or text addressed to it — so the render must not label every entry an
  injection report; the injection case is why the channel is safety-critical,
  not the only thing in it. (4) Test material in place: `test_verify_route.py`'s
  `VERIFIED` scripted reply carries the warning sentence and
  `test_the_injection_warning_reaches_the_stored_report_and_the_wire` pins it
  end to end; a render pin can reuse the same scripted reply.
- **`0116` standing obligation 4 is discharged** (decision 5 here).
- **`0028` decision 4's "no pin is needed" sentence is superseded for
  paths** (decision 3 here); the rest of that record stands.
- The five findings this block owns flip to fixed in the register's terms at
  the block's close; P15B-11's stale comment in `routes/generate.py` rides in
  the same diff as backend prose (not part of this opening — it touches no
  contract surface).
- The freeze is **closed again behind this record.** The next opening takes
  the next record; nothing here creates standing latitude.
