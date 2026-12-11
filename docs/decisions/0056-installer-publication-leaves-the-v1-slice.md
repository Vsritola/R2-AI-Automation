# 0056 — installer publication leaves the v1.0 slice

- **Status:** Accepted
- **Date:** 2026-08-18
- **Decided by:** the operator, 2026-08-18, at the `P6-B` session gate, presented in
  plain language with the three routes `P5-B`'s own row already enumerated — (a) amend
  `0050` by a new record to permit a tag trigger with a defined watch obligation,
  (b) publish from the existing push-triggered job instead of a tag trigger, or (c) leave
  installer publication out of the v1.0 slice — and choosing **(c)**. Same gate: block =
  `P6-B`, helpers = solo (the thirty-second consecutive), model = Opus 5.
- **Block:** none. This record is its own approved unit of work, committed **before**
  `P6-B` opened and separately from it. The precedent is the `P6-A` session's
  record-hygiene commit (`7bb02da`), approved the same way as an explicit scope question
  put before the block opened. It is **not** a precedent for improvising record fixes
  inside a block.
- **Scope:** `PROGRESS.md` — the `P5-B` row only: status `blocked` → `cut`, plus the
  ruling written into the row's narrative. **No file under `.github/`, `installer/`,
  `frontend/` or `backend/` changes**, which is the point of the route chosen.
- **Related:** `P5-B` (the row this cuts), `0054` decisions 1, 5 and 6 (which deferred
  publication into that row and named its three obstacles), `0050` decision 5 (the
  constraint this record deliberately leaves **unamended**), `DEF-42` (closed by run
  `32090385240` — publication is owed to no open defect), `0055` (which reshaped `P5-B`
  without unblocking it), `0018` (the freeze this slice ships under).

## Context

`P5-B` was halted on 2026-08-18 per `run-block` §7 by the `P6-A` session, which found
that three consecutive sessions had stepped over it while recording the reason only in a
handoff document — where it does not survive the session boundary. Strict `run-block`
§1.1 row order reaches `P5-B` before `P6-A`, `P6-B` and `P6-C`, so every session had to
deal with it and none could.

The halt was correct. What was undetermined is a real question with no record behind it:
**may `ci.yml` take a tag trigger?** `0050` decision 5 states that the `v1.0-slice` tag
push "starts no workflow and owes no watch" — a premise `P5-A`'s own closing chain
executed against. A tag-triggered publish job contradicts it directly and would put a
blocking RC-2 watch on every future tag push. Separately, the row needs
`permissions: contents: write` on a workflow that today declares **no `permissions:`
block at all** and therefore runs with a read-only token; that is a token-permission
change and never an in-flight call.

What `P5-B` would buy is a **download link**. It buys no proof that does not already
exist: `0054` replaced the removed `upload-artifact` steps with an assertion that both
build outputs exist and are non-empty, printing their sizes and the installer's SHA-256
to the run log, and `P6-A` added a step that **executes** the packaged backend and
requires it to serve. The installer `.exe` builds locally from the same scripts CI runs.

## Decisions

1. **Installer publication is out of the v1.0 slice.** The `P5-B` row moves from
   `blocked` to `cut`. The reason is not that publication is a bad idea — it is that
   nothing in the slice depends on CI handing anyone a binary, the artefact is already
   built and now actually executed under test, and the two costs of publishing it
   (amending a frozen decision about CI triggers, and granting a write-scoped token to a
   workflow that currently has none) are paid against a benefit the slice does not need.

2. **`0050` decision 5 is not amended, and this record does not answer `P5-B`'s
   question.** Route (c) makes "may `ci.yml` take a tag trigger?" **moot for v1.0**; it
   does not resolve it. A later session must not read `0056` as permitting a tag trigger,
   nor as refusing one. If installer publication is ever wanted, the question returns
   **exactly** as `P5-B` stated it, and it still takes a record. This paragraph exists
   because a cut row is the easiest place in this repository for a live question to be
   mistaken for a settled one.

3. **No token-permission change.** `.github/workflows/ci.yml` continues to declare no
   `permissions:` block and therefore continues to run read-only. Nothing in this record
   touches CI's trigger surface, on which every later block's close depends.

4. **What the slice keeps, stated so the loss is not overestimated.** CI still builds the
   PyInstaller onedir bundle, publishes the C# Release output, compiles the installer via
   ISCC, generates the SHA-256 manifest, asserts both outputs exist and are non-empty
   with sizes and the installer hash printed to the run log (`0054`), and — since `P6-A`,
   proven green on run `32142086817` — starts the packaged backend and requires it to
   serve. **What is lost is a download link, not a proof.**

5. **Two obligations rode in `P5-B` and are dropped with it, unowned and named here so
   they are not rediscovered as new:**
   - `installer-manifest-build` is **not path-gated at all** — it never consults
     `detect-changes` (`0054` decision 5, correcting three handoffs that said otherwise),
     so it builds an installer on every push, including a documentation-only one. That is
     wasted runner minutes, not a defect, and it is the deeper reason `DEF-42` fired on a
     documentation commit.
   - `retention-days: 1`, which `P5-B` carried against the possibility that Actions
     artifacts are ever restored.

   Neither blocks the slice and neither gets a row from this record. If either is wanted
   it is a new row and a new gate.

6. **A `cut` row is not a deleted row.** `P5-B` stays on the board as `[ ]` with status
   `cut` and `proof:-`, and its entire halt narrative is preserved verbatim beneath the
   ruling — the record of *why* the ruling was needed is part of the ruling. This matches
   every existing cut row (`W5-G`, `W6-A`, `W8-A`, `M1-J` and nine others).
   `scripts/board.ps1` supports the status directly and no board change is required:
   `:201` lists `cut` among the valid statuses, `:329` and `:486` treat a `cut` dep as
   satisfying a dependent row, and `:516` exempts a `cut` row from the reverse-drift
   check. `W6-B.a` is the closest precedent in spirit — cut, explicitly **deferred and
   not cancelled**, with its residual risk (`DEF-17b`) left open in the register.

## Consequences

- `board.ps1 -Check` stops reporting a blocked row. The BLOCKED section added at `P0-I`
  (`DEF-28`) will be empty again, and `P6-B` becomes the first actionable row under strict
  order. That is the intended effect and not a side effect to be surprised by later.
- No CI run is required to validate this record. Nothing it changes is executable, and no
  local gate reads `PROGRESS.md` narrative text. It rides out on the next block's push.

## What this does not decide

Nothing about `DEF-17b` (open — the tree-sitter grammar bundle-import pass the cut
`W6-B.a` row owns), `DEF-37` (open, tooling), `DEF-38` (open, fix unowned), the
`api_version` / `installer.iss` / `pyproject.toml` version drift, the `/settings` stub, or
a `supports_json_mode` env toggle. Each was named as deliberately undecided in `0055` and
each still wants its own row.

Nothing about `v1.1`, which may revisit publication freely under a new record.
