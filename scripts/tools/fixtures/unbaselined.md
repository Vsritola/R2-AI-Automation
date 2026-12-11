# FIXTURE Z2-C -- a fact that cannot be baselined at all

Not a block. A fixture for `P12-B`'s `BASELINE-UNAVAILABLE` path.

`U1` is pinned at `0000000`. That passes `brief_check.py`'s `^[0-9a-f]{7,40}$`
SHA shape check -- it is a well-formed `at` field -- and is not an object in this
repository, so `git worktree add --detach <dir> 0000000` fails outright and the
fact has **no baseline to compare against**.

The tool must not call that `OK`. An unverifiable precondition is exactly what L2
exists to catch, so `precheck.py` prints `BASELINE-UNAVAILABLE`, names the git
error, and exits **3** -- distinct from `1` (real drift) and from `0` (checked and
unchanged), because the three states call for three different responses from the
session.

```yaml
block: Z2-C
lane: L4
dep: -
autonomy: attended
model: opus-5
write_set:
  - scripts/tools/fixtures/
forbidden: []
facts:
  - id: U1
    claim: "UNBASELINEABLE: 0000000 is a well-formed sha and not an object in this repo"
    at: "0000000"
    rederive: "ls CLAUDE.md 2>&1; echo exit=$?"
exit:
  - id: E1
    claim: "precheck reports U1 BASELINE-UNAVAILABLE and exits 3"
    proof: "precheck.py scripts/tools/fixtures/unbaselined.md; echo exit=$?"
evidence: z2c-fixture.txt
```

## The wider limitation this fixture stands in for

A missing object is the loud case. The quiet one has the same consequence: a
`rederive` that reads state **outside** the working tree -- `git ls-remote`, an
HTTP probe, `command -v bash` -- gets the same answer in the worktree and in the
live tree for reasons that have nothing to do with the tree. The tool reports
`OK` there and that `OK` means *"did not change"*, never *"was verified"*. Only
the outright failure above is machine-detectable; the rest is a limitation each
block's evidence must state for itself.
