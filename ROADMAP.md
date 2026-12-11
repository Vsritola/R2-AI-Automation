# ROADMAP

**This file is an index, never a copy.** What a roadmap covers lives in six lists that
each have exactly one home; every item below cites its home and restates nothing. A
seventh copy of the backlog is the failure mode this repository already documents —
`CLAUDE.md` forbids duplicating `START_HERE.md`, and `CONTEXT.md` opens by saying a third
overlapping glossary is how drift starts. If a count here disagrees with its home list,
**the home list is right**: every count carries its derivation date and is stale the next
time a row closes. Re-derive; do not trust.

Created 2026-08-21 by block `P9-I`, decision record `0077`, which carries the reasoning
behind every disposition named here. This file points; `0077` explains.

## The version scheme

Semantic Versioning, declared at `CHANGELOG.md:5`. **`1.0.0` was cut 2026-08-21** by
`P9-I` (record `0077`); block `P11-A` (record `0079`) moved the three package-version
declarations to match it and placed the annotated tag **`v1.0.0`** on its close commit.
**`2.0.0` was cut 2026-08-26** by `P13-M` (record `0106`), which moved the same three
declarations again and placed the annotated tag **`v2.0.0`** on its close commit — and
**that tag was minted local**, while `0095` had cloud pushes paused, and has been **on
`origin` since 2026-08-30**. **`3.0.0` was cut 2026-08-28** by `P14-K` (record
`0120`), which moved the same three declarations a third time and placed the annotated tag
**`v3.0.0`** on its close commit — minted local the same way, and on `origin` since the
same day. Both were carried by the one `git push origin main --follow-tags` that `0129`
decision 1 unblocked, and `PROGRESS.md`'s two tag obligations carry that push as
`DISCHARGED`, each citing the dereferenced SHA `git ls-remote --tags origin` returns.
**`4.0.0` was cut 2026-09-14** by `P16-L`, once the release's review and its fix wave had
closed (`P16R-Z`, record `0161` decision 3), which moved the same three declarations a
fourth time and placed the annotated tag **`v4.0.0`** on its close's RC-4 verdict commit —
the commit carrying the `done` tick, `0106` decision 5's branch for a close that pushes.
That commit is local when the close ends and `close-block.ps1` pushes no tags, so the tag
travels only with a later hand push run with `--follow-tags`; `PROGRESS.md`'s `v4.0.0`
tag obligation records whether that has happened, and this file does not.
**No installer is published** at any of the four numbers:
minting a tag is not publication (`P5-B` is `cut`; decision `0056` governs, and the
publication question returns exactly as that row stated it if it is ever wanted). No
older tag is deleted, moved or renamed — **`v1.0-slice`** (`bdb4df7`) records where the
vertical slice was cut, **`v1.0.0`** (`ec19e47`) is what the field package was built
from, and **`v2.0.0`** sits on `P13-M`'s close commit; the records cite all three.

**"v2" names the release era 2.0.0–6.0.0**, planned 2026-08-21 by record `0081`, which
carries every scope decision and supersession; this table points, `0081` explains. Every
release is a major — a deliberate SemVer deviation, stated in `0081` decision 1, kept
honest by `API_VERSION` below. No release carries a date. Releases 2.0.0–5.0.0 are for
the operator's bench; other users arrive at 6.0.0.

| Version | Verb | Holds (by pointer) |
|---|---|---|
| 2.0.0 | Check it | `0081` decision 3; board Phase 13. Eval harness, Verify/Repair loop, criterion 7 |
| 3.0.0 | Prove it | `0107`; board Phase 14, twelve rows — eleven at `0107` plus `P14-F2` (`0109` decision 2). Formal verification (ST→SMV, NuSMV), scoped by *defect class*, not construct fraction. **Cut 2026-08-28** by `P14-K` (record `0120`), with the acceptance drill's regression declared on the changelog's face (`0119` decision 1) |
| 4.0.0 | Run it | `0128`; board Phase 16, fourteen rows at the gate, thirty-one on the board (derived 2026-09-19). SITL over **ADS only** — and the Production Safety Interlock lands as its own row *before* any transport exists (`0128` D2), stricter than §9.3's same-change floor. Envelope opens by addition only (D3); Fable 5 on every row, spending `0080` D5's standing pre-endorsement (D4); `DEF-61`/`DEF-62` owned here (D5). **Cut 2026-09-14** by `P16-L`, after the release's review and fix wave (`0161`, closed by `P16R-Z`) and one bench pass against real TwinCAT (`P16-K`), which registered `DEF-70`–`DEF-72` and fixed none |
| 5.0.0 | Widen it | `0175`; board Phase 17, twenty-one rows at the gate, twenty-nine on the board (derived 2026-09-19). Breadth on `0034`'s rule-library footing — **all four language families** (QuickScript + InTouch CSV, SQL, C++, C#), cross-domain routing, and **criterion 3 lands here**, the last of `0077` D2's two descoped criteria. **Seven producerless node/edge kinds get producers**, finishing the census `P13-J` began. RAG ships **no embedding model** — user-sourced, panel-configured (D5) — and the scale measurement is owed, not gating. **OPC-UA reads and browses but does not write** (D2) and **MCP speaks outward only** — the read/query server, not the client (D3); both remainders move to 6.0.0. PageRank retires §6's false `[v1.0: shipped]`. `DEF-70`–`DEF-72` and `DEF-68`'s residue all owned here (D6). Four rows are **lane L1** and strictly serial. Model routing is `0080` D5 unmodified (D7) |
| 6.0.0 | Ship it | WPF client (`0018` discharged), Bit9 re-add (`0017`), signing, multi-user, **and two remainders moved here by `0175`** — OPC-UA's controller-write path (D2) and the MCP client (D3), neither cancelled, both owed by this release's gate. Gate record owed |

How these are built — the gate/brief/autonomy operating model — is record `0080`.

## Two name collisions, so nobody rediscovers them

- **`API_VERSION` is not the product version.** `backend/app/version.py` holds the **IPC
  contract version** — pinned to `info.version` in `contracts/openapi.json` and the
  bootstrap handshake — and moves only when the HTTP contract breaks. It reads `1.0.0`.
  Bumping it to match a product release is a frozen-contract change and a halt.
  **`P11-A` made the coincidence look like agreement** — since `0079` the three package
  declarations also read `1.0.0`, so four strings agreed and exactly one of them was
  governed by a frozen contract. **`P13-M` ended that**: since `0106` the three package
  declarations have visibly disagreed with `API_VERSION` — `installer/installer.iss`,
  `backend/pyproject.toml` and `backend/app/__init__.py` read `4.0.0` since `P16-L`
  while `API_VERSION` reads `1.0.0` — so the divergence is on the face of
  the files. **That is the correct state, not a defect to be fixed.** Each cut has
  re-derived it against the contract rather than citing the cut before: `0106` decision 2
  found that between `v1.0.0` and the 2.0.0 cut the envelope added 5 paths and 6 schemas and
  removed **0** paths, methods, schemas or properties; `0120` decision 2 found 2 paths and
  3 schemas added against `v2.0.0` and **0** removed; and `P16-L` found 9 paths and 14
  schemas added against `v3.0.0`, **0** removed and nothing newly required, with the same
  zero against `v2.0.0` and `v1.0.0`. Nothing broke, and `API_VERSION` has not moved
  across three release boundaries.
  `backend/tests/test_envelope_freeze.py` is the machine that holds it.
- **`BLUEPRINT_V2_5.md` is a document revision, not product v2.** Now that "V2" names a
  release, "V2.5 the blueprint" and "V2 the product" are two things wearing one name —
  `CONTEXT.md`'s *project* entry happening a second time. The blueprint's number is its
  own revision counter and says nothing about any release.

## What v2 holds — by pointer

- **Acceptance criteria 3 and 7** — the cross-domain graph path and the NetVar/ADS
  `network_exchange` drill. Formally descoped from v1.0 by `0077` decision 2, whose
  single re-add point `0081` decision 2 supersedes by name with a split: **criterion 7
  at 2.0.0, criterion 3 at 5.0.0**. The criteria text lives in
  `MILESTONE_2_MASTER_OUTLINE.md` §5, rows 3 and 7. With them travels their contract
  footprint: the eight node/edge kinds that have a contract and no producer, enumerated
  in `0077` decision 2.
- **Gaps 8 and 18** — the two `frontend/**` gaps. Deferred to v2 by the operator at
  `0077` decision 6; the gap list is `0075` decision 8. Placed by `0081`: gap 18
  (in-product provider configuration) is an in-flight option at 2.0.0's `P13-B`;
  gap 8 (the bare-`"python"` fallback) waits for 6.0.0's shell work.
- **`V1-DESCOPE-01`…`10`** — the ten suspended Bit9/Strict-Static clauses, each with its
  *Re-added by* column, in `docs/decisions/0017-bit9-descope.md`. All re-add at
  **6.0.0** (`0081` decision 1). Seam 5 (Strict Static as an implemented toggle) is
  deliberately absent from v1.0 as `V1-DESCOPE-08`.
- **The EBRM re-ranker** (blueprint §9.4) — a research track, attached to no release
  (`0081` consequences).

## The six lists, indexed (counts derived 2026-09-19 — re-derive before relying)

| # | List | Home | Derived 2026-09-19 |
|---|---|---|---|
| 1 | `V1-DESCOPE-nn` register | `docs/decisions/0017-bit9-descope.md` | 10 items |
| 2 | Cut from v1.0 | `PROGRESS.md` "Cut from v1.0 — recorded, not deleted" | 14 rows in the section; 15 `cut` rows on the whole board (`P5-B` sits in Phase 5) |
| 3 | Candidates | `PROGRESS.md` "Candidates — named, not yet owned" | 131 bullets — the `P9-F`-audited set with its verdicts, plus later gate additions |
| 4 | Standing obligations | `PROGRESS.md` "Standing obligations — not blocks, but not forgettable" | 24 bullets |
| 5 | Defect register | `MILESTONE_2_MASTER_OUTLINE.md` §1.3 | 60 entries; 4 open — `DEF-70`, `DEF-71` and `DEF-72` by the word, `DEF-68`'s residue by its field's own prose — and 8 with no `Status:` field; on 2026-08-21 `DEF-14`/`DEF-17b`/`DEF-20` plus `DEF-48`'s residual gap remained registered (`0074`); that date's census with its categories, and the method, in `0077` decision 4 |
| 6 | Descoped criteria + deferred frontend gaps | `0077` decisions 2 and 6; release placement in `0081` decisions 2 and 3 (criteria text in outline §5; gap list in `0075` decision 8) | criteria 3 and 7; gaps 8 and 18 |

## What is deliberately NOT scheduled

Nothing in this file is a commitment, and the absence of a date anywhere above is
deliberate. In particular:

- **Installer publication and any release tag** — not scheduled. The question returns
  exactly as `P5-B` stated it, takes a record when it does (`0056` decision 2), and this
  file must not be read as pre-answering it.
- **The two tooling candidates** (board-tooling test coverage; preflight publishing its
  own gate count) — put to the operator and declined at `0074` decision 7. Registered,
  not scheduled.
- **The code-signing certificate clock** — deliberately not started (`0081` decision 1):
  §17.5's own trigger is answered no while other users wait for 6.0.0; the 2–6 week lead
  time is spent when 6.0.0's scope is fixed.
- **`DEF-56`'s fix** — documented in the register; **scheduled at 2.0.0's `P13-B`**
  (`0081` decision 3); close-tooling changes remain `0022`/`0073`-gated and the fix
  takes its own record line there.
- **Everything in lists 3 and 4** stays exactly where its home list holds it: a
  candidate is named, not owed, and a standing obligation binds conduct, not a release.
