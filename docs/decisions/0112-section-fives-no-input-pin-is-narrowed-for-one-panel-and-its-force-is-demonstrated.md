# 0112 — Section 5's no-input pin is narrowed for one panel, and its force is demonstrated rather than claimed

- **Date:** 2026-08-28
- **Status:** accepted
- **Block:** `P14-F2`, mid-block. This record exists because the block **halted**:
  `0111` decision 4 places the verification settings panel in section 5, and section 5
  is pinned by `0043` decision 8 to carry no typed-in field of any kind. That pin guards
  the **apply/serialization gate**, which is on `run-block` §5's safety-critical list, so
  it halts and takes a record **however reversible the change looks** (`0020` decision 6,
  re-expressing `0008` §2.2 rule 3). Halting is the system working; it fired correctly at
  `W5-F` and it fired correctly here.
- **Model:** Opus 5 — `0080` decision 5's default. The *surface* is safety-critical and the
  frontier floor applies to it; Opus 5 is the frontier default and no escalation was
  reached, because no gate failed twice and the two-fix budget was never opened.
- **Helper agents:** the question was **not put** this session. This session's standing
  instructions carry *do not call the Agent tool unless the user requested it* and *do not
  use workflows or deep-research unless the user requested it*, and the operator did not
  ask — the same condition `0099`–`0102`, `0107`, `0109` and `0111` cite for *not put*, and
  therefore **not** a decline: the run does not advance and still stands at fifty-seven,
  where `0097` put it. Ultracode was ON and does not override the standing instruction. One
  gated question **was** put, in plain language with pros, cons and a recommendation, and it
  came back **on the recommended option** — the sixth consecutive time.
- **Supersedes / amends:** **amends `0043` decision 8's *pin*, and not its guarantee.** The
  sentence that record wrote — *"There is no input element into which a user could type a
  job id, and this is pinned"* — is untouched and remains true. What moves is the
  *mechanical form* of the assertion in
  `backend/tests/test_ui_apply.py::test_no_user_can_name_a_job_id_or_a_file_to_write`,
  from *no field anywhere in section 5* to *no field anywhere in section 5 outside the
  verification settings panel*. `0111` decision 4 is **not** amended: the panel stays where
  the operator put it.
- **Related:** `0111` decision 4 (the placement this record preserves), `0043` decision 8
  (the pin), `0043` decision 3 (the precedent for moving a pin by record, quoted below),
  `0109` decision 2 (the row), `0020` decision 6 / `0008` §2.2 rule 3 (safety-critical
  surfaces halt), `0018` constraint 3 (there is no JavaScript runner), `0101` decision 7
  (nothing on the page is renumbered), `0080` decisions 3 and 5, `0085` decision 3.

## Context — measured this session, base commit `506c614`

Each of these was derived first-hand, not taken from a brief:

- **The pin is live and it was passing.** With this block's markup stashed out,
  `test_no_user_can_name_a_job_id_or_a_file_to_write` passes. With it restored, it fails,
  naming `<input id="verification-timeout">`. Both runs were performed.
- **The blast radius is exactly one test.** The full backend suite at the moment of the
  halt: **1568 passed, 1 failed**, and the one failure is this pin. Nothing else in the
  block is red, and no other test slices section 5 in a way this panel disturbs — the
  only two that do are `test_ui_generate.py:858` (the panes are *inside* section 5) and
  `:1033` (`#verify-auto` is *not*), and neither moves.
- **No later record amended `0043` decision 8.** The phrase occurs in exactly one file
  under `docs/decisions/`: `0043` itself. This is not a stale pin someone already retired.
- **Section 5 held no typed field before this block.** Enumerated element by element: one
  `<details>`, six `<button>`, four `<p>`, one `<ul>`, one `<table>`, the rest `<div>` and
  `<span>`. The two number boxes this block adds are the first `<input>` elements ever to
  live there.
- **The apply path reads no typed value at all.** `fetchDiff` and `applyConfirmed` read
  the `.value` of **nothing**; both are keyed by the module-level `reviewJobId` and by the
  file list the diff response returned. That is `0043` decision 8's other half, and it is
  pinned separately by `test_the_two_calls_are_keyed_by_the_remembered_job_id`, which this
  record does not touch.

## The question put at the gate, and the answer

Four options, in plain language with pros, cons and a recommendation: keep the placement
and narrow the guard (**recommended**); move the boxes to section 4; show the numbers in
section 5 but edit them in section 4; or stop and hand the panel to a later block. The
operator answered **keep the placement and narrow the guard**.

The three rejected options, with what was actually wrong with them:

- **Move to section 4** is the option the operator had *already declined* at `0111`'s own
  gate, and re-taking it in flight would have reversed an answer rather than implemented
  one. Its substantive cost is the one `0111` decision 4 records: a control far from its
  effect is the exact shape that made the provider panel need a *"where this came from"*
  table before it was honest.
- **Show in 5, edit in 4** splits one setting across two sections, so a reader who finds
  the numbers cannot change them where they found them. More page, less product.
- **Hand it to a later block** would ship `P14-F2` with both numbers adjustable only by a
  program talking to the backend — which is the precise failure `0109` decision 2 split
  this row *to avoid*, and `P14-E`'s D-1 warrant for the setting existing at all.

## Decision 1 — the pin is narrowed to one named panel, and never to a class of element

`test_no_user_can_name_a_job_id_or_a_file_to_write` now asserts that no `<input>`,
`<textarea>` or `<select>` appears anywhere in section 5 **outside `#verification-settings`**.
The panel is excised from the slice **by its own id**, not by tag, not by a class, and not
by a heuristic — so the exception is exactly one element wide and a second panel added
later inherits nothing.

**Why this is an amendment and not a weakening**, stated in the terms `0043` decision 3
already set for this module — *"moving a pin and weakening a gate look identical in a
diff"*:

- **The guarantee is unchanged.** `0043` decision 8's property is that nothing a user types
  can reach a job id or the file list an apply is confirmed against. Neither box goes near
  either: both carry integers to `POST /config/verification`, and the apply path reads no
  typed value from anywhere, which is separately pinned and was re-derived above.
- **Its force is demonstrated, not claimed.** The amended test adds a negative assertion in
  the shape this repository uses elsewhere: an `<input>` inserted into a **copy** of the
  served section, outside the panel, still fails the same assertion. A pin whose force is
  only asserted in prose is a pin nobody has checked, and this module's own docstring is
  where that lesson is written down.
- **The narrowing is visible from both sides.** The panel's two field ids are named in the
  test, so an input smuggled into section 5 under a *different* id fails, and an input
  added to the panel under a *new* id fails too until this record is amended again.

**What is deliberately not done.** The pin is not relaxed to *"no input whose id contains
`job`"*, and not to *"no input outside a `<details>`"*. Both would be narrower to write and
wider in effect, and the whole value of `0043` decision 8's formulation is that it is blunt:
the defect it catches is a field existing at all, not what it is called. A blunt wall with
one named door in it is still a wall. A wall keyed on naming conventions is not.

## Decision 2 — `0111` decision 4's placement stands, and is not re-decided here

The panel stays inside `#verification-pane`, above `#verification-report`, in section 5.
Nothing is renumbered and no sixth section is created (`0101` decision 7's convention,
inherited). This record changes a test; it does not reopen a placement the operator
answered eight days' worth of records ago and again at this gate.

## What this record does NOT decide

- **`0043` decision 8's other half.** The remembered job id is still one module-level
  variable, still set where the answer is fetched and cleared when a generation starts, and
  `test_the_two_calls_are_keyed_by_the_remembered_job_id` is untouched.
- **Whether section 5 should hold settings in general.** It holds *these* two, because
  `0111` decision 4 put them beside the check they change. A future block wanting a third
  field there meets the same wall and writes its own record.
- **The apply confirmation.** `0043` decision 1's two-step confirmation is untouched, and
  no byte of the apply flow moved in this block.
- **Either default.** `0111` decision 5 stands: `DEFAULT_ENGINE_TIMEOUT_SECONDS` is 600 and
  `DEFAULT_SCAN_TIME_MS` is 10, and `backend/app/verification/**` carries a zero diff.

## Standing obligations this record opens or leaves standing

1. **`backend/tests/test_ui_apply.py` was not in `P14-F2`'s `write_set`.** It is edited
   anyway, under this record and the operator's answer, and the block's evidence records it
   as a **deviation** by name rather than letting a staged-set check discover it. The brief
   listed `docs/decisions/` conditionally and for a *different* reason — a durable
   `P14-H`/`P14-I`/`P14-J` fact — so this record's existence is itself a second deviation,
   and one the repository's own rules compel: a safety-critical surface halts and takes a
   record.
2. **Pushes remain paused under `0095`**, and `0111`'s obligation 3 leaves that standing.
   No ahead-count is stated here; re-derive it with `git status -sb`.
3. **The three `P13-M` obligations are unchanged and still owed** — the `v2.0.0` tag push,
   the stale `dist/` tree, the unmeasured 2.0.0 installed-file counts.
4. **`0110` decision 3's silent fallback** is still named as a cost, still open, still has
   no row.
