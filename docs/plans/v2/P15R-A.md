# P15R-A — ingest degradation honesty: the warnings an engineer can actually read, and the file that no longer aborts the walk

```yaml
block: P15R-A
lane: L1                  # backend/app/graph/** — strictly serial, ONE writer, no fan-out
dep: [P15-M]
autonomy: ping            # PushNotification at close and at halt (0085 D6)
model: opus-5             # 0080 D5 default resumes after Phase 15 (0121 D3, 0122)
records: ["0122 D1", "0121 D6", "0024 Q3", "0075 D6", "0016 Q4"]
read_set:
  docs/verification/review-p15/FINDINGS.md: [70, 300]   # P15A-01/02/08, P15B-04 — the four entries this row fixes
  backend/app/graph/store.py: [1040, 1110]              # warnings_for_project and its JOIN
  backend/app/graph/project_walk.py: [200, 300, 480, 500]
  backend/app/parsers/st_parser.py: [900, 915]
  backend/app/routes/findings.py: all
  backend/tests/graph/test_walk_degradation.py: all
write_set:
  - backend/app/graph/store.py
  - backend/app/graph/project_walk.py
  - backend/tests/graph/test_walk_degradation.py
  - backend/tests/test_findings_route.py
  - docs/verification/evidence/v2-p15r-a-ingest-honesty.txt
forbidden:
  - backend/app/routes/
  - backend/app/parsers/
  - contracts/
  - frontend/
  - scripts/
  - eval/
  - .github/
facts:
  - id: F1
    claim: "warnings_for_project reads ingest_warnings through a JOIN on files.path, so a walk-skip warning naming a never-indexed path can never be returned"
    at: 3ceda9f
    rederive: 'grep -n -e "JOIN files AS f ON f.path = w.file" backend/app/graph/store.py'
  - id: F2
    claim: "st_parser.parse reads path.read_bytes() outside its catch-all and ingest_project awaits parser.parse with no per-file handler, so one read-time OSError fails the whole job"
    at: 3ceda9f
    rederive: 'grep -n -e "raw = path.read_bytes()" backend/app/parsers/st_parser.py'
  - id: F3
    claim: "project_walk.py itself records the duplicate-accumulation wart: walk warnings name paths index_file never runs for, so the per-file DELETE never reaps them"
    at: 3ceda9f
    rederive: 'grep -c -e "duplicate-accumulation wart" backend/app/graph/project_walk.py'
exit:
  - id: X1
    claim: "A project whose root (or one file) was unreadable at walk time returns its WARN_WALK_PATH_UNREADABLE rows through GET /ingest/{project}/findings — the read path no longer requires a files-table match. The wire-visible docstring in routes/findings.py is NOT edited (contract surface; P15R-H owns openings); behavior makes its both-empty sentence true again for genuinely-unknown projects only."
    proof: a new route-level test in test_findings_route.py drives ingest of a tree with an unreadable member and asserts the warning appears in the response; mutate-the-pin (break the fix, watch it fail, restore, SHA-verified) recorded in evidence
  - id: X2
    claim: "A file that fails read_bytes between walk and parse degrades to a per-file warning row and the walk continues — blueprint §6's ladder holds one seam over. The catch lands in ingest_project (or _persist), NOT inside st_parser.parse, whose only-OSError-propagates contract is pinned by base.py and stays"
    proof: a new test in test_walk_degradation.py makes one file unreadable at parse time (post-walk) and asserts the job completes, other files index, and a warning row names the failed path; mutate-the-pin recorded
  - id: X3
    claim: "Walk warnings are regenerated per ingest (0024 Q3): re-ingesting the same troubled tree does not grow duplicate rows"
    proof: test ingests twice and asserts the warning row count is stable; mutate-the-pin recorded
  - id: X4
    claim: "No new public method on GraphStore beyond what this brief names: any signature change to warnings_for_project (or one named new reaper helper) is the W5-F guard's named identifier; anything further halts"
    proof: git diff over store.py public defs quoted in evidence
evidence: v2-p15r-a-ingest-honesty.txt
```

## What this block is

The L1 half of the fix wave (`0122` D1): the DEF-59 lineage finished. `P13-P`
made walk skips durable; `P15-A` found the read path structurally unable to
return them (P15A-01), one read-time failure still aborting the whole job
(P15A-02), and the duplicate-accumulation wart (P15A-08). `P15-B` found the wire
prose asserting the false side of it (P15B-04) — fixed here by behavior, never
by editing the wire docstring.

## Method

1. Re-run F1–F3; halt on drift. Read the four ledger entries whole.
2. Fix the read path first (X1): return walk-warning rows for the project
   without requiring a `files` JOIN match — matching `ingest_warnings.file`
   against the project's resolved directory prefix is the ledger's suggested
   shape; keep the JOIN for file-scoped warnings. Route-level test.
3. Fix the parse-time seam (X2): per-file `OSError` catch in the ingest driver,
   degrade to the `WARN_WALK_PATH_UNREADABLE` family, continue.
4. Fold the reaper (X3) into the same write path: delete the project's
   walk-scoped warnings at ingest start (regenerate-per-ingest, `0024` Q3).
5. Preflight; close. Lane L1: no skill or subagent fan-out writes any of this.

## Halt conditions

- Any fix requiring a contracts/ edit or a change to the findings route's
  envelope (that is P15R-H's opening, and this block may not widen itself).
- A new public store method this brief did not name.
- Two failed mechanical attempts at any step.
