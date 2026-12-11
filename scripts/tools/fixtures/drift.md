# FIXTURE Z2-B -- one fact that has drifted, one that has not

Not a block. A fixture for `P12-B`'s E2: `scripts/tools/precheck.py` must report
`DRIFT` and exit non-zero when a fact's `rederive` answers differently now than it
did at the fact's own `at` commit.

Both facts are pinned at `a095130` (`P11-A`'s RC-4 verdict commit, the last commit
before `scripts/tools/` existed at all -- `P12-A` created it).

- **D1 drifts by construction.** `scripts/tools/precheck.py` is the file `P12-B`
  adds. It cannot exist at `a095130` and must exist now, so the two runs disagree
  on both the output and the exit code. The fixture is anchored to this block's
  own write set rather than to some unrelated file, so nothing outside
  `scripts/tools/` can silently make it stop drifting.
- **D2 does not drift.** `CLAUDE.md` is tracked at `a095130` and tracked now, so
  both runs answer identically. Without it the fixture would prove only that the
  tool can say `DRIFT`, not that it can tell the two apart.

```yaml
block: Z2-B
lane: L4
dep: -
autonomy: attended
model: opus-5
write_set:
  - scripts/tools/fixtures/
forbidden: []
facts:
  - id: D1
    claim: "DRIFTS: scripts/tools/precheck.py exists now and did not exist at a095130"
    at: a095130
    rederive: "ls scripts/tools/precheck.py 2>&1; echo exit=$?"
  - id: D2
    claim: "DOES NOT DRIFT: CLAUDE.md is tracked at a095130 and tracked now"
    at: a095130
    rederive: "ls CLAUDE.md 2>&1; echo exit=$?"
exit:
  - id: E1
    claim: "precheck reports D1 DRIFT, D2 OK, and exits 1"
    proof: "precheck.py scripts/tools/fixtures/drift.md; echo exit=$?"
evidence: z2b-fixture.txt
```

## Why drift is measured this way

`0080` decision 2's field set is closed and a fact records no expected output, so
"has this drifted?" is answered by re-running the command at the fact's own `at`
commit in a throwaway `git worktree` and comparing. Nothing marks a fact
load-bearing, so **every** drift exits non-zero: a false halt costs a gate
question, a false pass costs a block built on a stale fact.
