# FIXTURE Z0-C -- the brief the staged-check drill runs against

Not a block. A fixture for `scripts/tools/brief_check.py staged-check`. Its
`write_set` and `forbidden` are written so that all three verdicts can be
provoked with scratch files staged **inside this fixtures directory**, which is
`P12-A`'s own write set -- no probe is ever staged under `backend/`,
`frontend/`, `contracts/` or `.github/`, so the drill cannot leave a stray file
in a tree this block is forbidden to write.

The three directions:

| Scratch path staged | Expected verdict |
|---|---|
| `scripts/tools/fixtures/allowed/probe.txt` | `OK` -- inside `write_set` |
| `scripts/tools/fixtures/forbidden/probe.txt` | `REFUSED` -- matches a `forbidden` glob |
| `scripts/tools/fixtures/stray/probe.txt` | `REFUSED` -- outside `write_set` and the allowlist |

The real trees are listed in `forbidden` below as well, unmatched by any probe.
They are covered instead by `brief_check.py self-test`, whose glob table asserts
`backend/**`, `frontend/**`, `contracts/**`, `.github/**` and the exact-path
`scripts/close-block.ps1` against representative paths -- the same matcher, no
staging required.

```yaml
block: Z0-C
lane: L4
dep: [Z0-A]
autonomy: attended
model: opus-5
write_set:
  - scripts/tools/fixtures/allowed/
forbidden:
  - scripts/tools/fixtures/forbidden/**
  - scripts/close-block.ps1
  - scripts/board.ps1
  - backend/**
  - frontend/**
  - contracts/**
  - .github/**
facts:
  - id: F1
    claim: "scripts/tools/fixtures/ is inside P12-A's write_set, so staging a scratch file here is safe"
    at: a095130
    rederive: "grep -n 'scripts/tools/fixtures/' docs/plans/v2/P12-A.md"
exit:
  - id: E1
    claim: "staged-check passes a staged set inside write_set and refuses one that is not"
    proof: "brief_check.py staged-check scripts/tools/fixtures/staged-check-brief.md"
evidence: z0c-fixture.txt
```

## The allowlist is not in `write_set` and does not need to be

`staged-check` adds `PROGRESS.md`, `docs/verification/PENDING_CI_RECORDS.md`,
`docs/verification/evidence/*` and the brief file itself to whatever the brief
declares. Every block stages those -- the board's tick, the RC-3 ledger entry,
the evidence file, and any forward-append into the next brief -- so requiring
each brief to repeat them would be four lines of noise per brief and one more
thing to get wrong.
