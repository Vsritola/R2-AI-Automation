# P15R-D — transport and prompt delivery: failures that name themselves, a declaration that cannot be silently stripped, and a context pool that admits its cap

```yaml
block: P15R-D
lane: L2
dep: [P15-M]
autonomy: ping
model: opus-5             # frontier floor (0080 D5) — the D-04 half is safety-critical
records: ["0122 D1", "0119 D3", "0031 D5", "0020 D6", "0121 D6"]
# SAFETY-CRITICAL: the untrusted-content declaration's delivery (P15D-04) — takes a NEW decision record at execution (0020 D6)
read_set:
  docs/verification/review-p15/FINDINGS.md: [724, 840]   # P15D-01..05, D-11
  backend/app/llm/provider.py: [250, 320, 480, 500]
  backend/app/routes/generate.py: [250, 262, 555, 605]
  backend/app/context/budget.py: [180, 200, 310, 340]
  backend/app/context/sources.py: [210, 240, 315, 330]
  backend/tests/test_llm_provider.py: all
  backend/tests/test_llm_cli_transport.py: all
write_set:
  - backend/app/llm/provider.py
  - backend/app/routes/generate.py
  - backend/app/context/budget.py
  - backend/app/context/sources.py
  - backend/tests/test_llm_provider.py
  - backend/tests/test_llm_cli_transport.py
  - backend/tests/test_context_budget.py
  - backend/tests/test_context_preview_route.py
  - docs/decisions/
  - docs/verification/evidence/v2-p15r-d-transport-and-delivery.txt
forbidden:
  - backend/app/graph/
  - backend/app/parsers/
  - backend/app/verification/
  - backend/app/llm/credentials.py
  - contracts/
  - frontend/
  - scripts/
facts:
  - id: F1
    claim: "the CLI non-zero-exit path raises with stderr-or-'no stderr' and stdout is in scope, unused (0119 D3's exact seam)"
    at: 3ceda9f
    rederive: 'grep -n -e "no stderr" backend/app/llm/provider.py'
  - id: F2
    claim: "the 2xx JSON decode is unguarded and both non-2xx HTTP paths report only the status code"
    at: 3ceda9f
    rederive: 'grep -n -e "_extract_openai_text(response.json())" backend/app/llm/provider.py'
  - id: F3
    claim: "GenerateRequest.budget admits any value >= 1, assemble may exclude FIXED sections, and generate_task sends payload_text.system unchecked — so a small budget strips the untrusted-content declaration while project content still goes out"
    at: 3ceda9f
    rederive: 'grep -n -e "budget: int | None = Field(default=None, gt=0)" backend/app/routes/generate.py'
  - id: F4
    claim: "select_pool builds its no-selection GraphQuery with no limit argument, so DEFAULT_QUERY_LIMIT=200 applies over ORDER BY id and truncated is dropped"
    at: 3ceda9f
    rederive: 'grep -n -e "GraphQuery(projects=" backend/app/context/sources.py'
exit:
  - id: X1
    claim: "A CLI exit N with empty stderr and an envelope on stdout produces a message carrying a truncated stdout head (P15D-01); the pin is P15D-11's exact shape: non-zero exit + empty stderr + stdout envelope"
    proof: the new test in test_llm_provider.py; mutate-the-pin recorded
  - id: X2
    claim: "A 2xx non-JSON body raises ProviderResponseError, honoring LLMProvider.complete's raise-a-ProviderError contract (P15D-02); both non-2xx paths carry a truncated body when one exists (P15D-03)"
    proof: tests for the HTML-200 case and a body-carrying 4xx; mutate-the-pin recorded
  - id: X3
    claim: "A budget that cannot fit the FIXED sections (agent_instructions, user_prompt) fails the generation as a typed job failure BEFORE any provider call — the declaration is delivered or nothing is sent (P15D-04). No HTTP status set changes: the refusal is job-level, so the envelope does not move. The record this block takes (0020 D6) fixes the exact rule"
    proof: a test submits a tiny budget and asserts the job fails typed with zero provider calls; mutate-the-pin recorded
  - id: X4
    claim: "A >200-node project stops previewing as complete: the pool read is raised to the store's real bound and a store-capped read is surfaced in the bundle the honest way the envelope allows (P15D-05); ContextBundle's frozen shape does not move"
    proof: a test builds a >200-node store and asserts the pool sees past the old cap and/or the cap is reported; mutate-the-pin recorded
evidence: v2-p15r-d-transport-and-delivery.txt
```

## What this block is

The `0119` D3 intake item at its measured seam plus its two transport siblings,
the safety-critical budget hole P15D-04 (a reachable input that silently strips
the prompt-injection declaration — `run-block` §5's list, `0031` D5), and
P15D-05's silently-capped context pool. One theme: what is sent, and what
failed, must be sayable.

## Method

1. Re-run F1–F4; halt on drift. Read the six ledger entries whole.
2. Transport first (X1, X2 — provider.py only), then the record + X3 (the
   delivery guarantee), then X4. For X3 the bundle already knows a FIXED
   section was excluded — the check reads `agent_instructions.excluded` /
   `user_prompt.excluded` at `generate_task` before the provider call, and the
   same check guards the repair loop's payload path if it shares the seam.
3. ContextBundle and every HTTP envelope stay byte-identical — verify with the
   existing freeze pins; if any fix wants a contract field, halt (P15R-H owns
   the one authorized opening, and it is already scoped).
4. Preflight; close.

## Halt conditions

- Any envelope movement (status sets, schema files, response shapes).
- The X3 rule needing more than a pre-call check (e.g. re-flowing the budget
  arithmetic) — halt into the record rather than redesign in flight.
- Two failed mechanical attempts at any step.
