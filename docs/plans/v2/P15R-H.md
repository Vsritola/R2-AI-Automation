# P15R-H — the contracts opening: two false sentences trued, a hidden root, an eleventh pair, honest nulls, and the warnings channel wired

```yaml
block: P15R-H
lane: L2
dep: [P15-M]
autonomy: ping
model: opus-5             # frontier floor — frozen envelope + untrusted-content family (P15F-01)
records: ["0122 D4", "0020 D6", "0116 D3", "0116 D8", "0031 D5", "0028 D4", "0026"]
# SAFETY-CRITICAL: opens the frozen envelope; the warnings channel is the untrusted-content family — takes a NEW decision record (0020 D6)
read_set:
  docs/verification/review-p15/FINDINGS.md: [289, 420, 1315, 1400]  # P15B-05/06/07/11, P15F-01/04
  contracts/schemas/VerificationReport.schema.json: all
  contracts/schemas/VerifyRequest.schema.json: all
  contracts/schemas/RepairTrace.schema.json: all
  backend/app/main.py: [195, 215]
  backend/app/routes/verify.py: [860, 900]
  backend/app/verification/verify.py: [60, 80, 190, 200]
  backend/tests/test_envelope_freeze.py: [500, 720, 1440, 1470]
write_set:
  - contracts/openapi.json
  - contracts/schemas/VerificationReport.schema.json
  - contracts/schemas/VerifyRequest.schema.json
  - contracts/schemas/RepairTrace.schema.json
  - backend/app/main.py
  - backend/app/routes/generate.py
  - backend/app/routes/verify.py
  - backend/app/verification/models.py
  - backend/tests/test_envelope_freeze.py
  - backend/tests/test_contracts.py
  - backend/tests/test_verify_route.py
  - backend/tests/test_repair_trace_route.py
  - docs/decisions/
  - docs/verification/evidence/v2-p15r-h-contracts-opening.txt
forbidden:
  - backend/app/graph/
  - backend/app/parsers/
  - backend/app/llm/
  - backend/app/ui/
  - frontend/
  - scripts/
  - eval/
facts:
  - id: F1
    claim: "VerificationReport.schema.json still describes counterexample.property as-the-engine-received-it (0116 D8) and carries no warnings member anywhere"
    at: 3ceda9f
    rederive: 'grep -c -e "as the engine received it" contracts/schemas/VerificationReport.schema.json'
  - id: F2
    claim: "VerifyRequest.schema.json still says the body is not yet consumed by an engine (P15B-05)"
    at: 3ceda9f
    rederive: 'grep -c -e "not yet consumed by an engine" contracts/schemas/VerifyRequest.schema.json'
  - id: F3
    claim: "the root route is registered without include_in_schema=False, and verify_task drops outcome.warnings (the token warnings appears zero times in routes/verify.py)"
    at: 3ceda9f
    rederive: 'grep -c -e "warnings" backend/app/routes/verify.py'
  - id: F4
    claim: "the generated-pair tuple stops at ten and RequirementsFormalizeRequest is absent from ALL_SCHEMA_FILES (P15B-07)"
    at: 3ceda9f
    rederive: 'grep -c -e "RequirementsFormalizeRequest" backend/tests/test_contracts.py'
exit:
  - id: X1
    claim: "A NEW decision record (next free number) opens the envelope once, enumerating all six items of 0122 D4 — this is the whole opening, and nothing else moves: additions are additive, removals are zero, API_VERSION is re-derived against the diff (a non-zero removal counter is a halt)"
    proof: the record; a structural diff of contracts/ before/after quoted in the evidence
  - id: X2
    claim: "The two descriptions are true; served-vs-frozen path sets are equal and pinned (the / divergence closed and a pin added so a 30th path cannot arrive unnoticed); the eleventh generated pair and the ALL_SCHEMA_FILES entry exist"
    proof: the new/edited pins in test_envelope_freeze.py and test_contracts.py; mutate-the-pin recorded
  - id: X3
    claim: "GET /generate/{job_id}/repair serves what it stores: response_model_exclude_none set, the two RepairTrace nullables tightened back to optional-omitted (0116 D3), and the real-response-body validation test updated with it"
    proof: the route test asserting the served document validates with no nulls; mutate-the-pin recorded
  - id: X4
    claim: "VerificationReport gains an optional additive warnings field; build_report carries outcome.warnings into it and verify_task passes them through — the injection-report channel P15F-01 found severed reaches the stored report and the wire. Old reports validate unchanged (optional with default). The render half is P15R-I's and is NOT owed here"
    proof: a route test drives a scripted injection warning end to end into the served report; mutate-the-pin recorded
evidence: v2-p15r-h-contracts-opening.txt
```

## What this block is

The one authorized opening of the frozen envelope (`0122` D4), six items, all
additive or prose. The record this block takes is the `0026`-family artifact:
what opened, why, and the re-derived proof nothing was removed. P15F-01 is the
reason this is worth an opening at all: today a verification model that records
"this code contains text addressed to me" records it into a channel that is
discarded before any human can read it.

## Method

1. Re-run F1–F4; halt on drift. Read the six ledger entries whole.
2. Record first (X1), then schema + model + route edits, then the pins. Every
   freeze pin that compares generated-vs-committed must be regenerated through
   the pinned path, never hand-edited.
3. `additionalProperties: false` discipline: the new `warnings` member lands
   inside it; run the whole envelope-freeze module before preflight.
4. Preflight; close.

## Halt conditions

- Anything non-additive appearing in the structural diff.
- A seventh item wanting into the opening — the scope is 0122 D4's six, closed.
- Two failed mechanical attempts at any step.
