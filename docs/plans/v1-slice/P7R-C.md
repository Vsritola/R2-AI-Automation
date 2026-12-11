# Block

**`P7R-C` — say correctly which routes are served without a token.** `README.md` tells a
reader that the page and its assets are the entire unauthenticated surface. `GET /health`
is also served without one, deliberately. The sentence is not dangerous, but it is a
security claim that is wrong in a document people read to decide whether they trust this
thing, and it has been carried since before Phase 6.

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 7R |
| Lane | `L4` — documentation. **No file under `backend/`, `frontend/`, `contracts/` or `installer/` changes** |
| Dep | `P7R-B` — it wrote the surrounding text and named this defect rather than fixing it |
| Proof | `ev:m2-p7r-c-auth-surface.txt` — **the row ships `proof:-`; set the pointer by hand before the close** (`close-block.ps1:79-87`) |
| Record | `0062` decision 6 — created this candidate **and prescribes the wording** |

## What this block is

`README.md` §*About the token* (lines 133-137 at `055a090`) reads:

> The backend **refuses to start** without `AUTOMATIONAI_IPC_TOKEN`, before it binds a
> socket, so a misconfigured launch never opens an unauthenticated listener at all. Every
> API route requires it as a bearer token; only the page itself and its assets are served
> without one, because a browser opening a URL cannot send an `Authorization` header
> (decision `0028` decision 1).

The second sentence is incomplete. `backend/app/main.py:92-93` registers the health router
with **no** `Depends(verify_bearer_token)` under the comment *"Health endpoint (unprotected
for ping/readiness checks)"*, while the four routers below it — `settings`, `ingest`,
`graph`, `source` — each carry `protected_dependency`.

**This block executes a prescribed correction; it does not decide one.** `0062` decision 6
named the defect and deliberately left it, for two reasons that agree: it was a fourth
`README.md` correction `P7R-B`'s brief did not authorise, and **auth is a `run-block` §5
safety-critical surface**, where the rule is a decision record rather than an in-flight
edit however small. That record now exists and is this block's authority. It says a later
block correcting the sentence

> should say precisely that the page, its assets and `/health` are the unauthenticated
> surface.

Wording beyond that prescription is a halt, not an editorial choice.

## The trap: two exemptions, two different reasons

The page and its assets are unauthenticated because **a browser opening a URL cannot send
an `Authorization` header** (`0028` decision 1). `/health` is unauthenticated because it is
a **ping/readiness probe** — something outside the product needs to ask "are you alive?"
before it holds a token at all.

These are different justifications. The corrected sentence must keep them distinct. Merging
them into one clause produces a sentence that is now *complete* and newly *wrong about why*,
which is a worse record than the one being replaced.

## What ships

1. **`README.md` §*About the token*, second sentence only** — corrected to name the page,
   its assets and `GET /health` as the unauthenticated surface, with the two reasons kept
   separate and the `0028` decision 1 citation left attached to the clause it actually
   supports.
2. **Nothing else.** No code change, no route change, no change to what `/health` returns
   or to who may call it.

## Facts verified at authoring (2026-08-19, at `055a090`)

- `README.md` is **163 lines**, not the 146 that `0062` and the incoming handoff both cite —
  that figure predates `P7R-B`'s own edits to the same file. Re-derive before quoting a
  line number.
- `README.md:135` carries the sentence quoted above.
- `backend/app/main.py:92` is the comment, `:93` the unprotected `include_router(health.router)`.
- `docs/getting-started.md` mentions health **zero times** (`grep -i health`, exit 1, empty
  output — that absence is the passing result).
- `docs/getting-started.md:84-85` says *"every route that does real work requires one"*,
  which is **true as written** — `/health` does no real work — and needs no change. Note it
  wraps across a line break, so a line-bounded grep for the phrase returns nothing; that is
  a grep artifact, not an absence.
- `docs/getting-started.md:167` points readers at `README.md#about-the-token`. Correcting
  the README is therefore sufficient; there is no second copy to keep in step.

## Exit criteria

1. The sentence names the page, its assets and `GET /health` as the unauthenticated surface.
2. The two distinct reasons are still distinct, and `0028` decision 1 is cited only for the
   page/assets clause.
3. Live behaviour is **re-verified this session** and captured in evidence with exit codes:
   `/health` answers `200` with no `Authorization` header, and a protected route answers
   `401` without one.
4. No file under `backend/`, `frontend/`, `contracts/` or `installer/` changes; auth
   behaviour is untouched.
5. `docs/getting-started.md` is unchanged, unless step 3 contradicts it.
6. Preflight exits 0; the row is ticked by `close-block.ps1`, not by hand.

## Out of scope — named and left

- **Any change to auth behaviour** — adding or removing a `Depends`, touching
  `verify_bearer_token`, or altering `/health`. This block corrects a *description*.
- `AUTOMATIONAI_DEV_NO_AUTH=1`, which `README.md` already describes correctly as the
  explicit local-development opt-out.
- **`DEF-48`'s residual gap** (`0062` decision 7) — nothing asserts a built installer is not
  older than the tree it was built from. Registered, still unowned, not this block.
- **The environment cleanup** — that is `P7R-D`.
- `DEF-47`, working in place (`0059` decision 6), the `/settings` stub,
  `supports_json_mode`, the five stub ViewModels, the `0003-python-packaging.md` addendum.

## Halt conditions

- **Auth is a `run-block` §5 safety-critical surface.** This block may correct a
  *description*; it may not change a *behaviour*. If step 3 shows `/health` is now
  protected, or a protected route answers `200` without a token, **halt and record the
  contradiction** — do not write whichever version reads better. That is `P7R-B`'s bar and
  it applies unchanged.
- **Enumerate the routers before writing the sentence.** If a further unauthenticated route
  exists beyond the page, its assets and `/health`, then `0062` decision 6's prescribed
  wording is itself incomplete — **halt and take a record** rather than extending the
  sentence in flight. The prescription is authority for exactly what it says.
- **`frontend/**` is frozen** and this block has no reason to touch it. `0059` decision 8's
  exception was scoped to `P7-A` and is spent.
