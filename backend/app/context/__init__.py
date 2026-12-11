"""Context assembly for LLM calls — `BLUEPRINT_V2_4.md` §7, block `P2-B`.

Two modules, split along the line decision `0030` draws between an algorithm
and a read boundary:

- `budget` is pure. It decides what fits, given text somebody already loaded
  and a way to count tokens. No filesystem, no HTTP, no store.
- `sources` is the adapter. It is the only place in this package that opens a
  file, and every open goes through decision `0030` decision 1's containment
  check.

The split is not cosmetic: it is what lets the whole budget algorithm be
tested without a `tmp_path`, and it keeps the safety-critical surface small
enough to read in one sitting.
"""
