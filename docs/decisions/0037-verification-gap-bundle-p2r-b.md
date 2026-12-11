# 0037 — three verification-gap candidates close as one row (P2R-B)

- **Status:** Accepted
- **Date:** 2026-08-15
- **Block:** `P2R-B` (`PROGRESS.md`, Phase 2R), lane **L4**, `dep:P2R-A` (`done`). `spec:-`
  deliberate: operator-directed at the session gate, and this record carries the scope a
  brief would.
- **Model:** Fable 5 — the session's current model, kept at the gate (the fifteenth
  consecutive keep). §11.2's new PLAN route was offered and declined in favour of staying.
- **Decided by:** the user, 2026-08-15, at this session's opening gate. Three questions in
  one interruption, plain-language form: scope and model answered with the recommended
  option; **helper agents declined** — the stricter direction, so every read in this
  session was first-hand. Verbatim answers are quoted in decision 1.
- **Scope:** one decision record; two new test files under `backend/tests/`; one line in
  `backend/pyproject.toml`'s dev extras; one board row, one phase-intro sentence, three
  candidate-bullet retirements and one candidate-bullet addition in `PROGRESS.md`; the
  evidence file. **No change to** any `backend/app` source, any schema under
  `contracts/schemas/`, any existing test, anything in lane L1, `frontend/**`, or any
  frozen surface. **No lock file regenerates** (decision 4 records why that is a fact,
  not an omission).

---

## Why this record exists

The operator asked this session to *"finish up any unresolved issues."* Re-derivation
found nothing broken — tree clean at `5841a9c`, `ahead 116`, `origin/main` `6481bf6`,
board PASS at 47 rows, both hook logs gaining lines across the session boundary. The only
queues are `PROGRESS.md`'s candidates section and the `P2-G` row itself. At the gate the
operator chose to close the three smallest candidates first, in one session, before the
`P2-G` brief is authored.

## Decision 1 — one bundled row, deviating openly from `0036`'s one-row-each note

Answered **"Small fixes first (Recommended)"**; the alternatives put were "P2-G brief
now" and "One fix only" (the strict `0036` disposition).

`0036` §"Not decided here" said each promoted fix "takes its own row". The operator
directed a single row `P2R-B` for exactly three of the five promoted fixes — the
CLI-transport test gap, the symlink-escape pin, and the `anyio` declaration — on the
ground that each is small, none touches a declared HTTP path, none writes lane L1 or any
product module, and the only record-bearing item (the dependency declaration) is carried
by this record. The deviation is stated here rather than smoothed over.

The two remaining promoted fixes — the dummy-job route (a contract question) and the
supervisor's environment forwarding (frozen `frontend/**`) — are **not** bundled and keep
`0036`'s one-row-each disposition. `P2-G`'s brief moves to the next session, unchanged.

Helper agents: the operator declined them for this session. Last session's read-only
grant was scoped and does not carry; the declining streak resumes.

## Decision 2 — the symlink pin lands at the function seam, with a junction on Windows

The unpinned branch is `resolve_readable_source`'s containment refusal after `resolve()`
(`backend/app/context/sources.py:138-143`): a stored path that is textually inside the
projects root but traverses a reparse point pointing outside it. The `..` and absolute
forms have been pinned through the route since `P2-B`
(`test_context_preview_route.py:183-246`); the reparse-point form was pinned nowhere —
carried since the `P2-D` handoff, promoted at `P2R-A`, and the shape the `P2R-A` security
review named in its below-threshold notes.

It is pinned **at the function seam**, not through `POST /context/preview`, because the
route fixture's projects root is the tracked `testdata/` tree (`0027` decision 7 requires
the root inside the process working directory) and a reparse point cannot live in a
tracked tree — while the route's `ProjectPathRejectedError` → 400 mapping is already
pinned four ways and needs no fifth. On Windows the escape is a directory **junction**
(`_winapi.CreateJunction` — creatable without privilege); elsewhere `os.symlink`. There
is deliberately **no skip path**: a machine that cannot create the reparse point fails
the test loudly rather than passing vacuously. A control test with the identical shape
minus the reparse point attributes the refusal to the reparse point, and the refusal
message is asserted to never name the resolved target (`0027:188-190`).

New file: `backend/tests/test_context_read_boundary.py`.

## Decision 3 — the CLI transport is exercised for real, in a new file

`test_llm_provider.py`'s module contract — "No test here makes a network call, spawns a
process, or needs a credential" — was `P2-A`'s exit-proof posture and it stays. Its cost,
named at the `P2R-A` promotion: `_run_cli` (`provider.py:342`), the runner every real
`AnthropicCliProvider` gets by default (`:428`), was exercised by no test at all.

The transport test therefore lands in a **new file**,
`backend/tests/test_llm_cli_transport.py`, which runs the real `_run_cli` with
`sys.executable` executing a stub script that stands in for the installed CLI. Four pins:

1. stdin reaches the child intact as UTF-8 — non-ASCII included — and stdout and the
   return code round-trip;
2. a non-zero exit propagates with stderr, reported rather than raised;
3. expiry of the hard timeout kills the child and raises `ProviderUnavailableError`;
4. the child environment is `0029` decision 3's minimal set — `AUTOMATIONAI_IPC_TOKEN`,
   planted in the parent first, must not cross.

The CLI's *response envelope* stays pinned where it is (`CLI_SUCCESS_ENVELOPE` in
`test_llm_provider.py`, captured from the installed tool); this file adds the previously
unevidenced subprocess mechanics and re-states nothing.

## Decision 4 — `anyio` is declared in the dev extras, and nowhere else

The candidate bullet's first clause was loose and is corrected here: `anyio==4.13.0` is
explicitly pinned in **both** input lists (`backend/requirements.txt:20`,
`backend/requirements-runtime.txt:10`). The real gap is `backend/pyproject.toml`, which
names it in neither tier while the test suite uses its pytest plugin directly
(`pytest.mark.anyio` across nine test files). The fix follows the bullet's own tier
claim: `[project.optional-dependencies] dev` gains `anyio==4.13.0`. Nothing else moves.

The lock files do **not** regenerate: they compile from the requirements input lists
(`backend/requirements.txt:4-6`), which already pin `anyio`, and `pyproject.toml` is not
a compile input. The `0029` decision 5 audit — `uv pip install --require-hashes
--dry-run` against both locks — is re-run and recorded in the evidence file as the
still-resolves proof (`uv`, not `pip`: the venv has no `pip` module, per `0029`).

## Not decided here

- **`P2-G`** and everything `0036` already left to it. Still the next implementation row;
  its brief is the next session.
- **The dummy-job route and the supervisor's environment forwarding** — one row each,
  per `0036`.
- **`jsonschema==4.21.1` has the same dev-extras mirror-gap** (`requirements.txt:21` pins
  it; `pyproject.toml`'s dev extras do not name it). Found while closing the `anyio` gap,
  not in the operator's bundle; added to the candidates section so it stops being
  rediscovered.
- **Which runtime surface is right about `anyio`**: `requirements-runtime.txt` pins it
  explicitly at the runtime tier while `[project] dependencies` omits it, and no
  `backend/app` module imports it directly — one of the two is wrong about the tier.
  `W6-B`/`DEF-17b` packaging owns the shipped set; named, not decided.
