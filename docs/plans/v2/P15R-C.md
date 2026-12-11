# P15R-C — the serialization gate: an empty block can no longer smuggle LF into a CRLF container

```yaml
block: P15R-C
lane: L2
dep: [P15-M]
autonomy: ping
model: opus-5             # frontier floor (0080 D5) — safety-critical surface
records: ["0122 D1", "0020 D6", "0121 D6"]
# SAFETY-CRITICAL: apply/serialization gate — takes a NEW decision record at execution (0020 D6)
read_set:
  docs/verification/review-p15/FINDINGS.md: [547, 610, 631, 700]  # P15C-02, P15C-06, the carried-in composition note
  backend/app/parsers/twincat_unwrap.py: [260, 300]
  backend/app/parsers/serializer_twincat.py: [190, 230, 330, 400]
  backend/tests/parsers/test_serializer_twincat.py: all
write_set:
  - backend/app/parsers/twincat_unwrap.py
  - backend/app/parsers/serializer_twincat.py
  - backend/tests/parsers/test_serializer_twincat.py
  - backend/tests/test_apply_route.py
  # next two: pins of the defective LF classification, forced by the chartered
  # change; operator-approved extension at the 2026-08-29 gate, recorded by
  # 0124 decision 4
  - backend/tests/parsers/test_twincat_unwrap.py
  - backend/tests/parsers/golden/fb_pump.json
  - docs/decisions/
  - docs/verification/evidence/v2-p15r-c-serialization-gate.txt
forbidden:
  - backend/app/graph/
  - backend/app/routes/
  - backend/app/apply.py
  - contracts/
  - frontend/
  - scripts/
facts:
  - id: F1
    claim: "line_ending is classified CRLF only if the block's own content contains one, so an empty block records LF whatever the container uses"
    at: 3ceda9f
    rederive: 'grep -n -e "if ..r.n. in raw_block.content" backend/app/parsers/twincat_unwrap.py'
  - id: F2
    claim: "encode_block_text normalizes the whole replacement to block.line_ending.sequence, so a text-domain fill of an ending-less block splices LF into a CRLF file"
    at: 3ceda9f
    rederive: 'grep -n -e "block.line_ending.sequence" backend/app/parsers/serializer_twincat.py'
  - id: F3
    claim: "the plain-block branch of _check_replacement refuses only markup-start and entity-start, not CDEnd"
    at: 3ceda9f
    rederive: 'grep -n -e "_XML_MARKUP_START, _XML_ENTITY_START" backend/app/parsers/serializer_twincat.py'
exit:
  - id: X1
    claim: "An ending-less (empty or single-line) block defaults to the container's dominant line ending — or CRLF for a TwinCAT container with no evidence either way — so the text door's own promise ('a text-domain edit lands in the ending the block was observed to use') extends to blocks that observed none. The FB_Pump Speed.Get declaration fill case lands CRLF"
    proof: a text-door test fills a zero-length block in a CRLF container and byte-counts CR in the output (line-ending checks count bytes, never a wrapper's grep); mutate-the-pin recorded
  - id: X2
    claim: "The ]]> refusal covers plain-text blocks too, and the pin's rationale sentence stops claiming XML permits it (P15C-06's docstring half in the same commit)"
    proof: the extended check's test + the corrected pin docstring quoted in evidence; mutate-the-pin recorded
  - id: X3
    claim: "One degraded-file apply composition test pins the refusal chain P15-C traced by hand: a file lossy at apply time is refused before rewrap runs"
    proof: the new test in test_apply_route.py (or test_serializer_twincat.py) drives the composition; mutate-the-pin recorded
  - id: X4
    claim: "A new decision record (next free number) records the semantic choice per 0020 D6 — the surface is the apply/serialization gate, and in-flight latitude does not apply however small the diff looks"
    proof: the record exists and is cited by the evidence
evidence: v2-p15r-c-serialization-gate.txt
```

## What this block is

P15C-02 — the one write-corruption defect the review found on the gate itself:
filling a block that was empty at ingest writes LF line endings into a CRLF
TwinCAT container through the product's text door, and the round-trip proof
cannot object because the spliced XML is well-formed. Plus P15C-06's less
precise refusal and the composition test the carried-in analysis asked for.

## Method

1. Re-run F1–F3; halt on drift. Read the two ledger entries and the carried-in
   answer whole.
2. Decide the default's exact rule (dominant ending of the container's other
   blocks; CRLF when nothing is observable), write the record (X4), then the
   classifier change in `twincat_unwrap.py` — the change lands at classify
   time so the serializer's promise stays exactly as written.
3. X2 and X3. Byte-count every line-ending assertion (`rb` reads; CR and LF
   counts both reported). Treat every editing tool as a line-ending flipper:
   byte-count the files this block edits, in this session.
4. Preflight; close.

## Halt conditions

- The fix wanting to move into `apply.py` or the routes (not this brief's).
- Any test weakening; any pin deleted rather than edited-with-the-change.
- Two failed mechanical attempts at any step.
