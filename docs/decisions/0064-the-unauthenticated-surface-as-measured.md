# 0064 — the unauthenticated surface, as measured rather than as remembered

- **Status:** Accepted
- **Date:** 2026-08-19
- **Decided by:** the operator, at a **mid-block halt gate** inside `P7R-C`. The block's own
  halt condition fired before a word of its edit was written: it requires the routers to be
  enumerated first, and says that a further unauthenticated route beyond the page, its
  assets and `/health` makes `0062` decision 6's prescribed wording *itself* incomplete —
  *"halt and take a record rather than extending the sentence in flight."* Two questions
  were put in plain, non-technical language with cost and risk per option. The first asked
  whether to measure the live product before deciding; the operator chose to measure. The
  second put three routes — **(1)** describe the surface as measured and change no
  behaviour; **(2)** disable the three generated documentation URLs first, then describe the
  smaller surface; **(3)** stop cold and hand back with the row `blocked`. The operator chose
  **(1)**.
- **Helpers:** solo. **This session is not counted as a forty-second consecutive decline**
  and the streak recorded at `0062` stands at **41**, for the same reason `0063` recorded a
  non-increment: this session's own system prompt independently forbids agent and workflow
  use unless requested, which *agrees* with the standing answer rather than conflicting with
  it, so no question was put. Recorded deliberately so a later session does not inflate a
  streak from a question that was never asked.
- **Block:** `P7R-C`. Base commit `7aa2aa4`.
- **Scope of this record:** this file, the second sentence of `README.md` §*About the token*,
  `DEF-49` in `MILESTONE_2_MASTER_OUTLINE.md` §1.3, and two entries in `PROGRESS.md`'s
  Candidates section. **No product source is edited** — nothing under `backend/`,
  `frontend/`, `contracts/` or `installer/`. **No auth behaviour changes.** No `Depends` is
  added or removed, `verify_bearer_token` is untouched, and every route answers exactly what
  it answered before this record.
- **Related:** `0062` decision 6 (whose prescription this record **supersedes**, on
  measurement), `0028` decision 1 (the page and its assets, and the pin that could not
  detect this), `0039` decision 1 item 1 (the enumeration this record corrects), `0063`
  decision 2 (which exists so `P7R-C` does not halt looking for a record already written —
  it was written, and it was incomplete), `0060` (which created the `P7R` rows).

## Context

`README.md` §*About the token* has said since before Phase 6 that *"only the page itself and
its assets are served without one."* `0062` decision 6 found that `GET /health` is also
served without one, declined to correct it in flight because **auth is a `run-block` §5
safety-critical surface**, and prescribed the wording a later block should use: *"the page,
its assets and `/health` are the unauthenticated surface."* `0063` adopted that as row
`P7R-C` and recorded decision 2 specifically so the executing session would not halt hunting
for authority that already existed.

The authority existed. It was also wrong — not about `/health`, which it got right, but
about being complete.

`P7R-C` enumerated the routers as its brief demanded, ran the product from source per
`docs/getting-started.md` §2, and probed every candidate URL with `curl.exe` capturing exit
codes. The transcript is `docs/verification/evidence/m2-p7r-c-auth-surface.txt`.

## Decision 1 — the unauthenticated surface, stated as measured

**Decision.** These URLs answer **HTTP 200 with no `Authorization` header**, and this is the
complete set as measured at base commit `7aa2aa4`:

| URL | Returns | Recorded before this session |
|---|---|---|
| `GET /ui`, `GET /ui/**` | the page and its committed static files | yes — `0028` decision 1 |
| `GET /` | `{"status": "ok", "service": "AutomationAI Backend"}` | yes — `0039` decision 1 item 1 |
| `GET /health` | the same body | yes — `0028`, `0039`, `0062` decision 6 |
| `GET /docs` | Swagger UI listing every API path | **no** |
| `GET /redoc` | the same list, rendered differently | **no** |
| `GET /openapi.json` | that list as JSON — **20 paths** | **no** |

`GET /settings` answered **401** with no header and **200** with a valid bearer token in the
same run, so authentication itself behaves exactly as `0028` and `0039` record. **Nothing is
broken.** What is wrong is the description.

**Reason.** Three separate documents make a claim about this surface and each states a
different, smaller set. A security claim that is wrong in the document a reader consults to
decide whether to trust the product is a defect whatever the exposure, and the exposure here
is close to nil: the server binds `127.0.0.1` (`bootstrap.py`), the three generated URLs
carry no project source, no customer data and no token, and the schema they publish is
already committed in this repository as `contracts/openapi.json`, readable by anyone who can
read the source.

**Pin.** The evidence file's section 3 measures every row of that table with its exit code.
The durable pin — a test that enumerates rather than samples — is deliberately **not** built
here; see decision 5.

## Decision 2 — `0062` decision 6's prescribed wording is superseded

**Decision.** `0062` decision 6 prescribed *"the page, its assets and `/health`"*. Measured,
that omits four URLs: `GET /`, `GET /docs`, `GET /redoc` and `GET /openapi.json`. Executing
it verbatim would have replaced one incomplete sentence with another and closed the row
behind it. **This record supersedes that prescription** and is `P7R-C`'s authority for the
sentence it ships.

`0062` is **not rewritten**. Accepted records are frozen; a finding against one is reported,
never applied (`run-block` §4). The correction lives here, which is where the next session
reads it.

**Reason.** This is the failure mode the halt rule exists for, arriving in its least dramatic
possible form. The prescription was written by a session that had verified `/health` live
and had no reason to doubt itself — `0062` decision 6 says so: *"Verified live this session —
`/health` answered `200` with no header; `POST /graph/query` answered `401`."* Both
statements are true. Neither is an enumeration. A record that verifies the thing it is
looking at cannot, by that act, establish that it looked at everything.

## Decision 3 — three exemptions, three reasons, kept distinct

**Decision.** The corrected sentence groups the surface by **why** each part is exempt, and
does not merge the groups:

1. **The page and its assets** — because a browser opening a URL cannot send an
   `Authorization` header (`0028` decision 1). This citation attaches here and nowhere else.
2. **`GET /` and `GET /health`** — because something outside the product must be able to ask
   whether the backend is alive before it holds a token at all.
3. **`GET /docs`, `GET /redoc`, `GET /openapi.json`** — because FastAPI creates them by
   default and this project has never disabled them. **This is not a justification, it is a
   cause**, and the record says so rather than dressing it up as a design intent that was
   never expressed.

**Reason.** `0063` decision 3 already named the two-reason trap: merging exemptions yields a
sentence that is newly complete and newly wrong about *why*, which is a worse record than the
one it replaces. Measurement added a third group, and the third is the one most easily
mislabelled — writing *"the API documentation is deliberately public"* would invent a
decision nobody took. Naming it as an inherited default is what makes decision 5 obviously
open work rather than a settled choice.

## Decision 4 — nothing is closed, and that is a choice, not an omission

**Decision.** `GET /docs`, `GET /redoc` and `GET /openapi.json` **stay reachable**. This
record changes no code and no route.

**Reason.** Closing them is a one-line change — `docs_url=None, redoc_url=None,
openapi_url=None` on the `FastAPI(...)` constructor — and this session verified it would break
nothing: `contracts/openapi.json` is a committed document that *"nothing regenerates"*
(`backend/tests/test_ui_skeleton.py:363`), and the tests that read the schema call the
`app.openapi()` **method**, not the HTTP route. It is still a **behaviour** change to an
auth surface, which under `run-block` §5 is a decision record and a block of its own, not an
in-flight edit inside a documentation-lane row. It also has a genuine trade-off — `/docs` is
a useful thing to have on a local engineering tool — which deserves its own gate rather than
being settled as a side effect of fixing a sentence. Registered as a candidate, unowned.

## Decision 5 — the pin `0028` specified is a sample, and cannot detect growth

**Decision.** Registered as `DEF-49` and as a candidate row: **no test enumerates the
unauthenticated surface.** The pin `0028` decision 1 called for — *"a test asserting `GET
/ui` returns `200` with no `Authorization` header supplied, and — separately — that a
protected route still returns `401`"* — is implemented (`backend/tests/test_ipc_auth.py`,
seven tests, all against `/settings` and `/ui`) and **passes unchanged however many further
routes are open**.

**Reason.** This is the mechanism, and it is worth stating plainly because it generalises:
`0028`'s pin was written to prove that opening `/ui` had not punched a hole in the scheme,
and it proves exactly that. It was then read by three later records as though it guarded the
*size* of the surface. A sample answers "is this route protected?"; only an enumeration
answers "which routes are not?". The fix has a known shape — walk `app.routes`, assert each
either carries `verify_bearer_token` or appears in an explicit allowlist, so that adding an
unauthenticated route fails a test until someone edits the allowlist and thereby notices.
**It is not built here**: it lands under `backend/tests/`, outside this documentation-lane
row, and a test that pins a safety-critical surface owes its own brief.

## Decision 6 — `0039`'s "byte-for-byte" claim is corrected here, not there

**Decision.** `0039` decision 1 item 1 enumerates `GET /ui`, the files beneath `/ui/`,
`GET /health` and `GET /`, and asserts *"The unauthenticated surface is byte-for-byte the
same set of URLs it was before this block."* That claim was true about **what `0039` itself
changed** — it added nothing — and is false as an enumeration, by three URLs. `0039` is
**not rewritten**. The correction is recorded here.

**Reason.** Same rule as decision 2, and the same reason it matters: `0039`'s sentence is the
strongest claim any record makes about this surface, so a session that finds it and stops
looking has been actively misled. A reader arriving at `0039` in future gets here through
`DEF-49` and through this record's *Related* line.

## What this record does not do

- It does not change auth behaviour. No `Depends` is added or removed, `verify_bearer_token`
  is untouched, `AUTOMATIONAI_DEV_NO_AUTH` is not consulted, and `401` semantics are exactly
  as `0028` and `0039` state them.
- It does not close `/docs`, `/redoc` or `/openapi.json`, or authorise closing them.
- It does not add the enumerating test, or any test.
- It does not rewrite `0028`, `0039` or `0062`, or any evidence file.
- It does not change `docs/getting-started.md`. Its line 84 — *"every route that does real
  work requires one"* — is true as written and stays; its line 167 points at the `README.md`
  section this record corrects, so there is no second copy to keep in step.
- It does not discharge `DEF-48`'s residual gap, `DEF-47`, the retention policy (`0038`
  decision 4), or working in place (`0059` decision 6), and does not renumber around any
  of them.
- It does not tick a row, close a block, or push. `close-block.ps1` remains the only writer
  of a `done` tick.
