# 0053 — the `/ui` mount pins its own JavaScript media type

- **Status:** Accepted
- **Date:** 2026-08-17
- **Decided by:** the operator, 2026-08-17, at the `P5-A` second-follow-on gate,
  presented with the two forks of DEF-41 in plain language and choosing the
  **deterministic label** (pin `application/javascript` ourselves; both premises stay
  true) over accepting the declared charset (which would have required re-deriving the
  ASCII restriction's rationale and `0041` decision 5's measurement, and rewriting the
  two tests that pin them). Same gate: helpers = solo, model = Fable 5.
- **Block:** `P5-A` (second follow-on session; the row's own text names DEF-41's
  premise fork as this session's work).
- **Scope:** `backend/app/main.py` (one private `StaticFiles` subclass at the `/ui`
  mount), `backend/tests/test_ui_browse.py` (one new pin),
  `MILESTONE_2_MASTER_OUTLINE.md` §1.3 (DEF-41 status),
  `docs/verification/evidence/m2-p5a-cloud-resume.txt` (§13).
- **Related:** DEF-41 (the defect), `0041` decision 5 (the decode-by-document-encoding
  measurement this preserves), `0028` (the mount's auth exemption and
  `include_in_schema=False` — untouched), `0050` (the resume whose second CI run
  exposed this), `P3-B`'s ASCII restriction on `app.js` (whose rationale this
  preserves).

## Context

`main.py:140` mounts `/ui` as `StaticFiles`. Starlette's `FileResponse` guesses a
media type only when none is passed (`responses.py:293-294`), and the guess comes from
`mimetypes.guess_type` — which is **platform data, not project data**: Windows'
registry answers `application/javascript` for `.js`, Linux's map answers
`text/javascript`, and Starlette appends `; charset=utf-8` to every `text/*` type. So
the same tree serves different `Content-Type` headers per platform, and the suite's
first-ever Linux pytest run (run `32083639544`) failed the two tests that pin the
no-charset form: `test_ui_browse.py::test_the_served_script_still_declares_no_charset`
and `test_ui_graphview.py::test_the_page_still_declares_utf8` (`2 failed, 810 passed,
3 skipped`). Both pins are deliberate — they guard the ASCII restriction's stated
rationale and `0041` decision 5's browser-verified premise that the vendored library
decodes by the document's declared encoding.

`.js` is the only asset extension under `backend/app/ui/**` the two platforms disagree
on: `.html`, `.txt` (both `text/*`, charset appended identically) and `.json`
(`application/json`, no charset) already serve the same header everywhere.

## Decision

1. **The `/ui` mount serves `.js` as `application/javascript` with no charset
   parameter, on every platform.** A private `StaticFiles` subclass in `main.py`
   rewrites the `content-type` header at `file_response` — the one choke point
   through which every served file passes — whenever the path ends `.js` and the
   response carries a `content-type` at all. The host OS's MIME database no longer
   participates in this surface's behavior.
2. **Both recorded premises stay true, unchanged.** The script is still served with
   no declared charset, so the ASCII restriction on `app.js` keeps its reason and
   `0041` decision 5's measurement remains a description of what ships. Neither
   record is re-derived; the two existing tests are untouched and become the
   cross-platform pins they were always meant to be.
3. **`application/javascript`, not `text/javascript`,** because it is the value the
   premises were measured against (`0041` decision 5's table records it verbatim),
   it is the form Starlette's `text/*` rule never appends a charset to, and browsers
   treat the two identically for classic scripts. Forcing `text/javascript` on both
   platforms is the other fork — the one the operator declined.
4. **The pin.** The two existing tests must pass on both platforms; no local Linux
   pytest exists, so the Linux proof is honestly the watched run. Locally, one new
   test simulates Linux's answer at the seam `FileResponse` actually reads —
   `starlette.responses.guess_type`, bound at import (`responses.py:12`), so patching
   `mimetypes.guess_type` would miss it — and asserts the served header is exactly
   `application/javascript`. Red before this fix, green after, both captured in
   evidence §13.
5. **The 304 path is out of scope by construction, stated so nobody re-derives it:**
   `NotModifiedResponse` whitelists its headers (`staticfiles.py:22-29`) and
   `content-type` is not on the list, which is why the rewrite guards on header
   presence rather than assuming one.
6. **No new public contract.** `/ui` remains absent from `contracts/openapi.json`
   (`0028` decision 4); the subclass is private to `main.py`; `0028`'s auth
   exemption and 401 semantics are untouched.

## Consequences

The backend suite's Linux leg can pass its pytest step for the first time. Windows
behavior is byte-identical — the header value Windows already served is now served
everywhere by declaration rather than by registry accident. An OS dependence nobody
chose is gone from a premise-bearing surface.

## Not decided here

- Nothing about migrating to `text/javascript` (the modern-preference argument was
  heard and declined with the fork).
- Nothing about other mounts or routes — none serve `.js`.
- Nothing about `0028`'s decisions or the UI's auth posture.
