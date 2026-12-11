# Block

**`P8-A` — measure the graph against a real TwinCAT project.** Adopted 2026-08-19 by
`0065` at the board-exhausted gate following `P7R-D`.

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 8 |
| Lane | `USER` — **the operator runs the measurement**, on a machine this agent never touches |
| Dep | — |
| Proof | `ev:m2-p8a-real-project-measurement.txt` — row ships `proof:-`; set the pointer by hand before the close |
| Record | None new required unless the measurement contradicts a frozen number |

## The gap

The only corpus ever ingested is `testdata/project/PlantLine` — 47 files, 45 indexed
containers. **Every tuned number in the product descends from it:**

| number | where | value |
|---|---|---|
| `GRAPH_WHOLE_MAX_NODES` | `backend/app/ui/app.js` | 2000 |
| `GRAPH_WHOLE_DEPTH` | `backend/app/ui/app.js` | 6 |
| request token cap | `backend/app/context/budget.py` | 8000 |
| `graph_selected_code` | `DEF-33`'s register entry | 94 tokens |

`PROGRESS.md` candidate [24] already asks for this measurement and states in terms that
**no real project has ever been measured**. Re-derive each row above before relying on
it; line numbers move.

## The constraint that shapes the whole block

The operator has a real TwinCAT project. It **cannot leave the target computer** and
cannot be copied to the development machine. That is not an obstacle to work around — it
is the product's actual deployment story, and this block is the first time the product is
exercised the way it is meant to be used.

**Two facts make this safe, both derived 2026-08-19 and both worth re-deriving:**

1. **The graph path performs no network I/O and calls no LLM.** A recursive grep over
   `backend/app/graph/` and `backend/app/routes/ingest.py` for
   `llm|anthropic|openai|http[sx]?\.|requests\.|urlopen` exits **1 with empty output** —
   that absence is the finding. The LLM is reached only from `apply.py`,
   `context/sources.py`, `llm/**`, `routes/context.py` and `routes/generate.py`, none of
   which this block touches. **Ingest and graph-building are pure local parsing.**
2. **v1.0 parses Structured Text only.** `st_parser.py` is 882 lines with zero
   `NotImplementedError`; `sql_parser.py` and `quickscript_parser.py` are 42-line stubs
   with 5 each, and their blocks `W6-A` and `W6-C` are both `cut`. A corpus is not
   required to carry SQL or QuickScript, and any expectation that those parse is wrong.

## What the measurement script must and must not emit

The agent writes the script; the **operator runs it and pastes back its output**. The
output is the only thing that crosses the boundary, so its contents are a design
constraint, not a courtesy:

- **MUST emit:** node count; edge count; **counts by kind** for both; container count;
  how many containers failed to decode as UTF-8; ingest wall time; whether the
  whole-project view trips `GRAPH_WHOLE_MAX_NODES` and reports `truncated`; a real
  `graph_selected_code` token figure; the distribution of node degree (min/median/max is
  enough to say whether the layout will survive).
- **MUST NOT emit:** file names, POU/GVL/DUT names, variable names, comments, any source
  text, or any path below the project root. If a name is genuinely needed to interpret a
  number, emit a **salted hash prefix**, and say in the evidence that it is one.
- The script prints **one aggregate block** and nothing else, so the operator can read
  every character before pasting it.

## What ships

1. The measurement script, committed, so the measurement is reproducible by anyone with a
   project — this is what makes the evidence citable rather than anecdotal.
2. An evidence file recording the operator's pasted output **verbatim**, labelled a
   **transcribed report, not captured output**, exactly as `P7R-D` §3 did.
3. A comparison table: each tuned number above, the fixture value, the real value, and
   whether the real project falsifies it.
4. Any finding as a **`DEF-nn` row and a candidate**, next free `DEF-50`.

## Exit criteria

1. Every number in the table above is either confirmed against the real project or
   recorded as falsified, with the measured value.
2. The evidence states **which corpus** it is about. The installed product's *Add
   project* copies the chosen folder into `<workspace>\projects\<name>` (`0058`
   decision 3), so driving the product and driving the backend from source are two
   different corpora and conflating them makes the numbers unattributable.
3. The no-egress claim is re-derived in this session and recorded with its exit code,
   not carried from this brief.
4. Preflight exits 0; the row is ticked by `close-block.ps1`, not by hand.

## Halt conditions

- **If the real project cannot be ingested at all, that IS the finding.** Record it and
  stop. **Do not start fixing the parser** — that is a new row, not this block's diff.
- **The agent does not receive, request, or store any of the project's source.** If
  answering a question would need the code itself, halt and say so.
- **`AUTOMATIONAI_PROJECTS_DIR` must resolve inside the backend process's working
  directory** (`project_walk.py` enforces it), so a corpus outside the repository needs
  the backend **started from** that directory, not merely pointed at it. This cost the
  `P4-A` session a backend restart.
- A number that contradicts a **frozen** surface is a record, not an edit.

## Out of scope — named and left

- Fixing anything the measurement finds.
- Re-tuning `GRAPH_WHOLE_MAX_NODES` or the token cap. Measuring is this block; changing a
  tuned constant is a separate row with its own reasoning.
- Any open-source corpus. That was offered at the adoption gate and the operator chose the
  target-machine route; it stays a candidate.
