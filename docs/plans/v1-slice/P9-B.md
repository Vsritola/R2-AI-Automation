# Block

**`P9-B` — enumerate and pin the unauthenticated surface, closing `DEF-49`.**
Adopted 2026-08-20 by record `0071` at the operator's gate. Every design question is
settled in `0071` decisions 2–4; where this brief and that record could ever disagree,
the record governs. This block **changes no behaviour**: no route, no auth code, no
constructor argument moves.

| Field | Value |
|---|---|
| Row | `PROGRESS.md`, Phase 9 |
| Lane | `L4` (one new test file, records, one README bullet) |
| Dep | — |
| Proof | `ev:m2-p9b-auth-surface-pin.txt` — row ships `proof:-`; set the pointer **by hand and last** |
| Record | **`0071` governs.** A session finding reality contradicting it halts and puts a new gate |
| Model | Sonnet (`L4`, §11.2); session runs Fable 5, deviation recorded in the evidence header (`0071` header) |

Derived at `14bf77d`; re-derive before relying on any line number.

## The defect, in one paragraph

`DEF-49`'s two open halves (`0064` decisions 4 and 5): no record had *chosen* whether
FastAPI's generated documentation URLs stay reachable without a token, and no test
enumerates the unauthenticated surface, so it can grow silently — which is exactly how
those URLs reached Phase 7 unrecorded while three documents claimed to enumerate the
surface. `0071` decision 2 settles the first half (they stay, by choice). This block
builds the second: the enumerating pin. Authoring it already paid out once — the
route-table walk found `GET /docs/oauth2-redirect`, a fourth generated URL that
`0064` decision 1's measured table and `README.md`'s *"in full"* list both miss
(`0071` decision 3).

## Phase 0 — allowed APIs, verified in-session by the `0071` probe

- `backend.app.main.app` — imported exactly as `test_ipc_auth.py:9` already does.
- `backend.app.auth.verify_bearer_token` — the dependency to detect, by identity.
- `app.routes` — the Starlette route table; the probe saw 27 entries.
- `fastapi.routing.APIRoute` — `isinstance` split; an `APIRoute` is protected iff
  `any(d.call is verify_bearer_token for d in route.dependant.dependencies)`.
  Verified live at `14bf77d`: exactly the 20 schema paths report protected; `/`,
  `/health`, `/ui` report open.
- Non-`APIRoute` entries (`starlette.routing.Route` for the four generated URLs,
  `starlette.routing.Mount` for `/ui`) carry no dependant and are allowlist-only.

Anti-patterns: no `TestClient` and no HTTP in the new test — the behavioural samples
(`401`/`200`) already live in `test_ipc_auth.py` and stay there; this pin is
structural, and a request-based version would just be a bigger sample. No route
changes, no `main.py` edit, no `auth.py` edit — a diff touching `backend/app/**` at
all means this block has gone wrong. No `app.openapi()` regeneration; `contracts/`
untouched.

## Phase 1 — red: `backend/tests/test_auth_surface.py`

Write the test with the allowlist **deliberately missing `/docs/oauth2-redirect`**
(the historical failure, replayed). Run scoped (`-q --tb=short`, output to file,
tail in): the coverage assertion must **fail naming that path**. Capture the failure
in evidence. A pin that cannot fail pins nothing (`P8R-F`; `0071` decision 4).

## Phase 2 — green: the full allowlist

Three assertions per `0071` decision 4 — coverage, no stale entry, no dead entry —
over an allowlist grouped by `0064` decision 3's reasons:

1. **Page and assets** (browser cannot send the header — `0028` decision 1): `/ui`
   route, `/ui` mount.
2. **Liveness** (askable before a token exists): `/`, `/health`.
3. **Generated documentation family** (inherited default, kept by choice — `0071`
   decision 2): `/openapi.json`, `/docs`, `/docs/oauth2-redirect`, `/redoc`.

Same scoped run goes green; then the full `test_ipc_auth.py` + new file together,
still scoped, to prove the samples and the enumeration coexist.

## Phase 3 — the records

In the closing commit: **(a)** `README.md` §*About the token*, third bullet only —
add `GET /docs/oauth2-redirect` to the family and cite `0071` alongside `0064` for
the list now being chosen and pinned rather than merely measured; the *"in full"*
claim becomes true again. **(b)** Append — never substitute — `DEF-49`'s register
line in `MILESTONE_2_MASTER_OUTLINE.md` §1.3: dated closure, both halves, the fourth
URL, citing `0071` and this block; **last `Status:` reads `closed`**. No other
register line. `0064` is **not** rewritten (`run-block` §4).

## Phase 4 — verify, then close

1. `ruff check backend/` and `mypy backend/` (the gate's actual invocation — it
   covers `backend/tests/`).
2. Preflight, two-fix budget, then `close-block.ps1 -BlockId P9-B`: evidence
   committed first (clean tree), `proof:ev:` pointer hand-set without `@sha`,
   `-WhatIf` (PUSH mode, cheap) read before the real run, Bash OS-level redirect,
   `EXITCODE=` marker, bounded wait, **hold the turn to the tick** — the close
   carries the two inherited commits out with the push (designed shape).
3. RC-2: one blocking `gh run watch --exit-status`; RC-4: verdict commit local-only.

## Halt lines

- Any diff under `backend/app/**`, `frontend/**`, `contracts/**`, or lane `L1`.
- Any route, auth, or constructor change — including "harmless" ones.
- The walk finding a route `0071`'s probe table does not list (surface moved under
  us — that is a new fact, not an allowlist entry).
- Any register edit beyond the single `DEF-49` append; any edit to `0064`.
