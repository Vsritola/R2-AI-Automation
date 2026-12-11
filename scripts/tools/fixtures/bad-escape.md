# FIXTURE Z2-A -- the escape trap, in a brief that is otherwise clean

Not a block. A fixture for `P12-B`'s E4 guard in `scripts/tools/brief_check.py`.

Every other field here is valid, so the refusal below is attributable to one
thing and nothing else: `F1`'s `rederive` is a **double-quoted** scalar carrying
`\|`. `unescape_double` honours `\n`, `\t`, `\"` and `\\` and for every other
escape appends the character and **discards the backslash**, so this scalar
parses to `grep -n "^def parse_front_matter|^def validate_doc" ...` -- a basic
regular expression matching a literal pipe. Zero matches, exit 1, empty stdout,
which is the passing shape of half the absence proofs in this repository.

`F2` is the same command written the documented way -- a single-quoted scalar,
verbatim -- and is here so the fixture shows the fix beside the fault.

```yaml
block: Z2-A
lane: L4
dep: -
autonomy: attended
model: opus-5
write_set:
  - scripts/tools/fixtures/
forbidden: []
facts:
  - id: F1
    claim: "REFUSED: a double-quoted rederive whose backslash-pipe is silently dropped"
    at: 179c4af
    rederive: "grep -n \"^def parse_front_matter\|^def validate_doc\" scripts/tools/brief_check.py"
  - id: F2
    claim: "the same command written correctly -- single-quoted, verbatim"
    at: 179c4af
    rederive: 'grep -n "^def parse_front_matter\|^def validate_doc" scripts/tools/brief_check.py'
exit:
  - id: E1
    claim: "brief_check.py validate refuses this fixture, naming facts[F1].rederive"
    proof: "brief_check.py validate scripts/tools/fixtures/bad-escape.md; echo exit=$?"
evidence: z2a-fixture.txt
```

## Why the guard refuses rather than warns

`precheck.py` runs unattended under `0080` decision 3's `ping` and `auto` tiers.
A warning in a tool nobody is watching is a warning nobody reads, and the failure
it would let through is the worst shape available here: a real command, really
executed, printing a clean-looking nothing, marking a fact `OK` that was never
checked. The single-quoted form has no such hazard and costs one character.
