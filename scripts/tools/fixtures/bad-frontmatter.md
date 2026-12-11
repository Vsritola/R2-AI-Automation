# FIXTURE Z0-B -- one malformed front-matter field, and only one

Not a block. A fixture for `scripts/tools/brief_check.py`. It is identical in
shape to a valid brief except for a single defect: `autonomy` carries a value
outside the three tiers `0080` decision 3 defines. Everything else here is
well-formed on purpose, so the validator's first violation can only be that
field -- which is what `P12-A`'s exit criterion `E2` asserts.

`semi-attended` is the realistic wrong answer rather than an obviously broken
token: a session inventing a fourth tier is exactly the failure `0080`
decision 3 forbids when it says the tier is conferred by the brief and never
self-declared, and a validator that only caught garbage would not catch it.

```yaml
block: Z0-B
lane: L4
dep: [Z0-A]
autonomy: semi-attended
model: opus-5
write_set:
  - scripts/tools/fixtures/
forbidden:
  - backend/**
facts:
  - id: F1
    claim: "the only defect in this file is the autonomy value"
    at: a095130
    rederive: "grep -n 'autonomy:' scripts/tools/fixtures/bad-frontmatter.md"
exit:
  - id: E1
    claim: "the validator refuses this fixture and names the autonomy field"
    proof: "brief_check.py validate scripts/tools/fixtures/bad-frontmatter.md"
evidence: z0b-fixture.txt
```
