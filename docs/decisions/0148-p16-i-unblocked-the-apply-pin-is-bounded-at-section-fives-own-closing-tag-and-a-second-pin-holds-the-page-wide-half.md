# 0148 — `P16-I` unblocked: the apply pin is bounded at section 5's own closing tag, and a second pin holds the page-wide half

- **Status:** accepted
- **Date:** 2026-09-04
- **Block:** `P16-I`, lane `L2` — **the unblocking gate `0147` standing obligation 1
  demanded, taken at the head of the resuming execution session.** This record answers the
  locator question, amends `docs/plans/v2/P16-I.md` to move
  `backend/tests/test_ui_apply.py` from `forbidden` into `write_set`, and returns the row
  from `blocked` to executable. Execution then continues in this same session — the
  fresh-session boundary `run-block` §1.3 draws is between *authoring a brief* and
  *executing it*, and this brief was authored at `89788fd` two sessions ago.
- **Model:** Opus 5 (`claude-opus-5`) — checked **first** on entry and recorded here, as
  `0134` decision 5 and the row require. It matches the brief's `model: opus-5`. No
  escalation was reached and the two-fix budget was never opened: the locator was corrected
  on the first attempt and the suite went green in one step.
- **Decided by:** the operator, at this gate, on 2026-09-04, on one plain-language question
  with three costed options and a named recommendation. **The answer came back one step
  STRONGER than recommended.** The recommendation was to bound the slice and stop there;
  the operator took *"bound it, and add a second guard"* — the option that also closes the
  gap bounding leaves open for a future seventh section. That is the second time in three
  gates the answer has gone past the recommendation rather than short of it (`0146`
  decision 1 took a three-way split where two was recommended), and it is recorded here
  because a session that expects the operator to always narrow will write the wrong
  options.
- **Helpers:** **none.** The question was put at this gate, as
  `feedback-operator-works-solo` and `0134` decision 5's read-only-helper clause both
  require, and answered *solo* — the **61st** consecutive solo answer. Ultracode was on for
  this session and does **not** carry that answer; the operator's standing instruction
  outranks it. A second option offering read-only reviewers over the finished diff was on
  the table and was declined.
- **Supersedes / amends:** amends `backend/tests/test_ui_apply.py`'s
  `test_no_user_can_name_a_job_id_or_a_file_to_write` — **the locator only, never the
  guarantee.** It does **not** amend `0043` decision 8, whose guarantee is unchanged and is
  now held by two pins rather than one. It does **not** amend `0112` decision 1; see
  *What this record does not decide*. It **discharges** `0147` standing obligation 1 and
  **carries obligation 2 forward** to `P16-I2` and `P16-I3`.

---

## Context — every number below was re-measured this session, not inherited

`0147` halted `P16-I` at execution with the panel built and one pre-existing test failing.
That record's measurements were **re-derived from scratch** at the head of this session
rather than taken on trust, because `run-block` §1.4 says preconditions are confirmed
first-hand and reality moves between sessions. **They matched exactly**, and one fact
`0147` did not establish was added.

The failure reproduced first, before anything was changed:

```
backend/tests/test_ui_apply.py::test_no_user_can_name_a_job_id_or_a_file_to_write
AssertionError: section 5 carries a <input element outside the verification settings panel
1 failed, 19 passed
```

The pin enforces `0043` decision 8: **nothing a user types may live in section 5**, because
a job id typed by hand would let someone apply an answer they never reviewed — the one
thing the apply confirmation exists to prevent, reached by a side door rather than through
the gate. It located section 5 as an **unbounded tail slice**:

```python
section_five = served[served.find('<section id="review">') :]
```

That was equivalent to *"section 5"* only while `review` was the **last** section on the
page, which it had been since `P1-G`. `0146` decision 2 authorised a sixth section
**after** `review`, so the slice began covering `<section id="simulate">` and the page tail
as well.

### The three options, as measured

| Locator | Slice length | Offending tags outside the settings panel |
|---|---|---|
| Unbounded, as written | 19,462 chars | `<input`, `<select` |
| **Bounded at `review`'s own `</section>`** | **9,424 chars** | **none** |
| Section 6 excised by id from the unbounded slice | 10,529 chars | none |

The first two rows reproduce `0147`'s table to the character. The third was measured for
the first time here.

### The fact `0147` did not establish

**The bound is unambiguous.** A slice that stops at the first `</section>` after the start
is only correct while `review` nests no section of its own — a nested `<section>` would make
the search stop at the *inner* closing tag and silently shrink what the pin watches, and a
narrowed slice and a weakened gate look identical in a diff. Measured: the bounded slice
contains **exactly one** `<section` opening tag and **exactly one** `</section>` closing
tag. The bound is therefore correct today, and decision 1 pins it so it cannot stop being
correct silently.

### What the bound stops watching, traced rather than asserted

Bounding removes section 6 and the page tail from this pin's view. That is only safe if
nothing there can reach a job id or the apply file list, so it was traced:

- **The page tail after section 6 is 359 characters and carries no typed field at all.**
  The unbounded slice's extra coverage over it was empty.
- **Section 6 carries exactly five typed fields** — `sitl-new-id`, `sitl-new-ams`,
  `sitl-new-port`, `sitl-new-host` and the `sitl-target` picker. All five feed exactly two
  destinations, `POST /config/sitl` and `POST /sitl/preflight`. Neither is the apply path.
- **The two values the apply path actually uses have one assignment each**, both from a
  server response: `reviewJobId` at `app.js:3214`, set where the answer is fetched, and
  `reviewFiles` at `app.js:3984`, mapped out of the diff response's own containers.

So the guarantee `0043` decision 8 recorded is untouched by the bound. What the bound does
change is the *future*: a seventh or eighth section could carry a field that reaches the
apply path, and after bounding no pin would see it. That gap is what decision 2 closes.

---

## Decision 1 — the pin bounds its slice at `review`'s own closing tag, and pins the bound

`test_no_user_can_name_a_job_id_or_a_file_to_write` finds section 5 by its start tag and
its **own** end tag, and asserts the slice contains exactly one section.

The test then checks exactly what its docstring has always said it checks — *"section 5
contains no input of any kind"*. Unbounded, it was asserting something **stronger and
unstated**: section 5 *plus everything after it, forever*. That extra reach was an accident
of `review` being last, not a decision anyone took, and it is not weakened by being
removed — it is named.

**The teeth are demonstrated, not argued.** The pin carries its own probe, which smuggles
`<input id="job-id">` into a copy of the slice ahead of `#verify-run` and asserts the check
still sees it. That probe **still fires on the bounded slice**, and the panel's two
permitted field ids still read exactly `verification-scan-time` and
`verification-timeout`. Both were run against the bounded form before this record was
written.

**The `contenteditable` evasion stays refused by name.** `0147` recorded that section 6's
editor could have been built from `contenteditable` elements, passing the pin as written
while putting user-typed values into the very slice it guards. That is improvising around a
gate, which `CLAUDE.md` forbids in the same breath as `pytest.mark.skip`. It was refused
there and is refused here; the panel keeps its real `<input>`, `<select>` and `<textarea>`
elements.

## Decision 2 — a second pin holds the page-wide half, wherever a field is added

A new test, `test_the_apply_path_reads_no_typed_field_anywhere_on_the_page`, asserts that
the four functions on the apply path read **no field value at all**:

```python
for fetcher in ("fetchDiff", "applyConfirmed", "readGeneratedCode", "resetReview"):
    assert ".value" not in _function_body(script, fetcher)
```

This is the option the operator took past the recommendation, and it closes a real gap.
Where decision 1's pin is **structural** and asks *"is there a field here?"*, this one is
**behavioural** and asks *"can the apply path read a field anywhere?"* — so it does not
care which section a future field lands in.

Three things about its shape:

- **It was verified to pass before it was written, and to be non-vacuous.** All four
  function bodies were extracted and measured: `fetchDiff` 1,565 chars, `applyConfirmed`
  2,123, `readGeneratedCode` 924, `resetReview` 919, and none contains `.value`. The pin
  also asserts each body is non-empty, so a renamed function turns the check off loudly
  rather than silently.
- **`resetReview` and `readGeneratedCode` are in the list on purpose.** They are where the
  two pieces of state are *set*. A read smuggled into either would poison what the two
  senders then transmit, and a pin covering only the senders would miss it.
- **It asserts what the sibling pin's docstring has claimed in prose since `P3-C2` while
  nothing checked it.** That docstring says *"`fetchDiff` and `applyConfirmed` read the
  `.value` of nothing at all"* and points at
  `test_the_two_calls_are_keyed_by_the_remembered_job_id` as the pin that holds it. That
  test asserts only that both functions **are keyed by** `reviewJobId` — a weaker claim than
  the prose. The gap was found while costing this option and is closed by it.

### Where it sits, and why not beside the pins it belongs with

It is placed after `test_a_refused_generate_click_destroys_nothing` rather than next to the
two `0043` decision 8 pins, because **both of those docstrings say "the pin above"** and an
insertion between them would silently re-point that phrase at the new test. The reason is
written into the new test's own docstring so the placement does not read as carelessness to
the next session.

---

## The brief amendment this record makes

`docs/plans/v2/P16-I.md` is amended in four places, all inside the block's own
`write_set`:

1. **`backend/tests/test_ui_apply.py` moves from `forbidden` into `write_set`.**
   `brief_check.py staged-check` refuses the file otherwise, and **a `forbidden` glob beats
   a `write_set` entry**, so the entry alone would not have been enough had the path sat
   under a forbidden directory — it does not; it is named individually and the individual
   line is removed. This is the same move `0142` decisions 8 made for
   `backend/tests/test_sitl_deploy.py`, for the same class of reason: the block's own
   authorised change falsified a pin in a module it was otherwise forbidden to touch.
2. **A thirteenth exit criterion, `E13`,** covering both decisions above.
3. **`E12`'s claim gains the two new mutations** the drill owes.
4. **`docs/decisions/0148-*.md` joins `write_set`.** This record is itself an
   artifact the block must stage, and `staged-check` refused it until the brief
   named it — the same shape `P16-G`'s brief already used for `0144` and `0145`.
   Found by running `staged-check` rather than by reasoning about it, which is
   the point of running it.

---

## What this record does not decide

- **Anything about `0112` decision 1.** `0147` standing obligation 1 asked for a note on
  this and here it is: `0112` decision 1's *"the exception is exactly one element wide"*
  reasoning is about a **panel** *inside* section 5, taken by id so that a second panel
  added later inherits nothing. It says nothing about where section 5 **ends**. A boundary
  and an exception are different questions, and bounding the slice neither widens `0112`'s
  exception nor creates a second one — the settings panel remains the only exception, still
  taken by id, still exactly one element wide. The option that *would* have widened it —
  excising section 6 by id — was measured, offered, and not taken.
- **Anything `0146` decided.** The three-way split, the sixth section, the confirmed
  editor, the save-needs-a-read property and `DEF-66`'s reassignment all stand exactly as
  that record wrote them.
- **Whether `P16-I`'s remaining exit criteria hold.** `E1`–`E11` held against the working
  tree at the halt and are re-run at close; `E12`'s mutation drill and `E13` are this
  session's work and are claimed only by the evidence file, never by this record.
- **The third list on the confirmation panel.** `0147` recorded, under master plan §6.4,
  that the panel names three lists — added, removed, and entries whose `id` stays while
  their address moves — where `0146` decision 3 fixed only the first two. It invited this
  gate to disagree and priced the reversal at one `<h4>`, one `<ul>` and three lines of
  script. **This gate does not disagree**: re-pointing a registered entry from a simulator
  to a plant PLC is the direction `0132` names as the dangerous one, and a confirmation
  that showed it as neither an addition nor a removal would be silent about the only change
  that matters. The list stays, pinned by `test_ui_sitl.py`'s `confirmed_save` selection.

## Standing obligations

1. **`P16-I2` and `P16-I3` inherit nothing from this collision, and that is the point.**
   `0147` obligation 2 warned that both draw into `<section id="simulate">` and would
   rediscover the same failure. Decision 1's bound settles it for them permanently: the
   slice stops at `review`'s closing tag, so markup added to section 6 by either row is
   outside it by construction. **Their briefs cite this record and re-measure nothing.**
   What they *do* inherit is decision 2's pin — a field either row adds must not become
   readable by the apply path, which is a property of `app.js`, not of the markup.
2. **A future section 7 is watched by decision 2's pin and by nothing structural.** If a
   later row wants the structural guarantee extended to a new section, that is a new
   decision and a new pin, not a widening of this one.
