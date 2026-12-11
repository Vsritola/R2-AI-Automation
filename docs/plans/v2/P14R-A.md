# P14R-A — the qualified-path defect: the model is built wide enough for the property, and the property's spelling resolves

```yaml
block: P14R-A
lane: L3
dep: [P15-M]
autonomy: ping
model: opus-5             # frontier floor (0080 D5); escalate to fable-5 on the two-fix budget
records: ["0122 D3", "0119 D1", "0120 D5", "0116 D6", "0108 D2", "0113 D2", "0020 D6"]
read_set:
  docs/verification/review-p15/FINDINGS.md: [1401, 1533]   # P15F-05..10; P15E-08 at 1162
  docs/decisions/0119-what-the-acceptance-drill-measured-one-defect-counted-twice-and-a-property-right-about-the-model-and-wrong-about-the-scan.md: [46, 87]
  docs/decisions/0122-the-phase-15-disposition-gate-a-fourteen-row-fix-wave-and-the-p14r-a-fork-answered.md: all
  backend/app/verification/engine.py: [410, 600]
  backend/app/requirements/formalize.py: [100, 200, 400, 520]
  backend/prompts/formalize.md: all
  backend/tests/test_engine_run.py: [600, 700, 900, 940]
  backend/tests/test_formalize.py: [120, 135, 290, 320]
write_set:
  - backend/app/verification/engine.py
  - backend/app/verification/smv.py
  - backend/app/requirements/formalize.py
  - backend/prompts/formalize.md
  - backend/tests/test_engine_run.py
  - backend/tests/test_smv_translation.py
  - backend/tests/test_formalize.py
  - docs/decisions/
  - docs/verification/evidence/v2-p14r-a-qualified-paths.txt
forbidden:
  - backend/app/graph/
  - backend/app/parsers/
  - backend/app/routes/
  - backend/app/repair/
  - backend/app/llm/
  - contracts/
  - frontend/
  - scripts/
  - eval/
facts:
  - id: F1
    claim: "models_for_claims resolves the POU from claim.file + claim.span — the agent's quote location — so the model built for a requirement is nondeterministic under 0119 D4 (P15F-06)"
    at: 3ceda9f
    rederive: 'grep -n -e "pou = _pou_at(line_map, claim.span.start_line)" backend/app/verification/engine.py'
  - id: F2
    claim: "formalize.md mandates dotted paths exactly as the shown ST spells them and its canonical example is the local spelling fbVfd.bEnable — which _resolve_property cannot resolve (P15F-05, probe B)"
    at: 3ceda9f
    rederive: 'grep -c -e "fbVfd.bEnable" backend/prompts/formalize.md'
  - id: F3
    claim: "code_shown's greedy capture extends past a forged closing tag in requirement text, and its pin builds the prompt in the reverse of EMISSION_ORDER (P15F-07, P15F-08, probe A)"
    at: 3ceda9f
    rederive: 'grep -n -e "def a_payload_prompt" backend/tests/test_formalize.py'
  - id: F4
    claim: "apply_properties replaces the stored set's warnings wholesale, and _TOKEN's number arm admits decimal literals classic NuSMV cannot parse (P15F-09, P15F-10)"
    at: 3ceda9f
    rederive: 'grep -n -e "warnings=tuple(warnings)" backend/app/requirements/formalize.py'
exit:
  - id: X1
    claim: "THE FORK, as the operator answered it at 0122 D3 — widen the model: model selection derives from the property's own qualified path (deterministic — a re-run builds the same model for the same requirement, closing P15F-06), and the model is built wide enough that the qualified path resolves. Concretely: a property naming PRG_Labeller.fbEdgeLatch.bIn gets a model rooted at PRG_Labeller with the instance path resolving inside it — 0119 D1's REQ-003 shape checks instead of superseding a correct agent fail. Where the root POU cannot be determined from the property, the claim-POU fallback stands and is stated"
    proof: an engine-level test poses the 0119 D1 shape against the multiplc corpus fixtures and asserts the property resolves and a verdict (not unverifiable) returns; mutate-the-pin recorded
  - id: X2
    claim: "The property language is ONE language: the spelling the prompt teaches resolves. _resolve_property additionally accepts POU-local spellings against the model's own root (the taught fbVfd.bEnable resolves when the model root is its POU), the exact-match-first discipline of 0113 D2 is preserved, and formalize.md's instruction and canonical example agree with what resolves"
    proof: resolver tests for all three spellings (SMV, POU-qualified, local) against one model; mutate-the-pin recorded
  - id: X3
    claim: "The formalizer seam batch lands: code_shown anchored to the real closing tag (a forged tag in requirement text vouches nothing — probe A's case becomes a test), the fixture flipped to EMISSION_ORDER with the forged-tag case added, extraction-time warnings carried forward on apply_properties (or latest-run-wins recorded in this block's record), and the fractional number token dropped"
    proof: four tests, one per seam item; mutate-the-pin recorded
  - id: X4
    claim: "Soundness and semantics decisions this block makes in building wider models (state-space bounds, cross-POU inlining limits, what stays honestly unverifiable) are taken in a NEW decision record, not in flight — the widening is a semantic surface (0020 D6's spirit; 0122 D3 fixes the direction, not the details). 0119 D1's regression fixture (vfd-speed-error-wrong-source) is named in the record with what now happens to it"
    proof: the record exists; the evidence cites it and quotes the fixture's before/after resolution
evidence: v2-p14r-a-qualified-paths.txt
```

## What this block is

The `0119` D1 defect — one defect that cost twice in the acceptance drill —
owned before anyone opens 4.0.0 (`0120` D5), informed by the review's
formalizer group exactly as `0121` D5 planned. The operator answered the fork
at `0122` D3: **widen the model**, against the put recommendation; this brief
executes that answer and does not relitigate it.

## Method

1. Re-run F1–F4; halt on drift. Read the seven ledger entries, `0119` D1 and
   `0122` D3 whole.
2. Write X4's record first: the widening rule, its bounds, and what remains
   unverifiable — then implement selection-from-the-property (X1), the
   resolver's local-spelling acceptance (X2), and the seam batch (X3).
3. The translator's existing inlining (depth, cycle, opaque handling) is the
   widening mechanism — building the containing POU's model — not a rewrite of
   smv.py; if the fix grows beyond selection + resolution + prompt, halt into
   the record. P15E-08's call-argument row resolves under the qualified
   spelling once the right model is built; verify it as part of X2's tests.
4. Bounded by 200k like every fix block; the corpus sweep (P15R-M) runs after
   this row and will catch rendering regressions — do not duplicate it here.
5. Preflight; close.

## Halt conditions

- The widening needing a change to the repair loop, routes, or contracts.
- A state-space blowup that makes the 0119 D1 fixture intractable under the
  default timeout — that is a real fork-cost the record must state, and the
  operator answers it (per the 0122 gate's precedent), not this session.
- Two failed mechanical attempts at any step.
