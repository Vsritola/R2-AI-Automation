# FIXTURE Z0-A -- a valid v2 brief

Not a block. A fixture for `scripts/tools/brief_check.py`, deliberately shaped to
exercise what `docs/plans/v2/P12-A.md`'s own front-matter does not: a `-` dep, an
empty `forbidden` flow list, a `read_set` value of `all`, a single-quoted scalar
carrying both a colon and a doubled-apostrophe escape, and a plain unquoted
scalar. `brief_check.py validate` must accept it.

```yaml
block: Z0-A
lane: PLAN
dep: -
autonomy: ping
model: fable-5
records: ["0080 D2", "0080 D3"]
read_set:
  CLAUDE.md: all
  scripts/board.ps1: [200-235]
write_set:
  - scripts/tools/fixtures/
forbidden: []
facts:
  - id: F1
    claim: 'a single-quoted claim with a colon: it''s parsed whole'
    at: a095130
    rederive: ls scripts/tools
  - id: F2
    claim: "a double-quoted claim"
    at: b1925fb59537e85c523a8fb3968c89b53621ef82
    rederive: "grep -c . CLAUDE.md; echo exit=$?"
exit:
  - id: E1
    claim: "the validator accepts this fixture"
    proof: "brief_check.py validate scripts/tools/fixtures/good-brief.md"
evidence: z0a-fixture.txt
```

## Why the shapes above are the ones chosen

`dep: -` is the board's own spelling for "no dependency" (`board.ps1:221` treats
`-` as none), so the validator has to accept the board's grammar as well as the
flow-list one. `forbidden: []` is the empty-but-present case, which is legal --
`write_set` may not be empty, `forbidden` may. `at` is given once short and once
as a full 40-character SHA because both are real forms in this repository.
