# 0147 — `P16-I` halted: the sixth section falsifies the apply pin's locator, and the fix lands on a safety-critical surface this block may not touch

- **Status:** accepted
- **Date:** 2026-09-04
- **Block:** `P16-I`, lane `L2` — **execution, halted before close.** The panel is
  built and every pin the brief named holds; one pre-existing test in a `forbidden`
  module fails, and correcting it touches `run-block` §5's apply/serialization gate.
  **Nothing was committed by this session but this record and the board row.**
- **Model:** Opus 5 (`claude-opus-5`) — checked **first** on entry and recorded here,
  as `0134` decision 5 and the row require. No escalation was reached: the two-fix
  budget was never opened, because the blocker was structural rather than a failing
  fix attempt.
- **Decided by:** the operator, at the halt, on 2026-09-04, on one plain-language
  question with three costed options and a named recommendation. **The answer went
  AGAINST the recommendation**: the recommendation was to correct the locator in this
  session under a numbered decision; the operator took *"Stop here and hand it to a
  fresh block"*. That is the conservative reading of `run-block` §7 and it is the one
  recorded.
- **Helpers:** **none.** The question was put at the session's own gate, as
  `feedback-operator-works-solo` and `0134` decision 5's read-only-helper clause both
  require, and answered *solo* — the **60th** consecutive solo answer. Ultracode was on
  for this session and does **not** carry that answer; the operator's standing
  instruction outranks it, which is why the question was put rather than inferred.
- **Supersedes / amends:** nothing frozen. It **does not** edit `0043`, `0112` or
  `0146`, all of which are accepted and stay as written. It **opens** two standing
  obligations and **blocks** `P16-I` on the first of them.

---

## Context — measured this session against `8b769b5`, the tree the block started from

`P16-I` draws the simulator setup panel: a sixth numbered section, the Production
Safety Interlock's registered-target list with a confirmed editor, and the connection
pre-flight. All eleven of the brief's `facts[].rederive` commands were re-run first and
**all eleven matched the brief exactly** — no drift, load-bearing or otherwise.

The panel was then built in full. Against the working tree the full backend suite reads
**2242 passed, 1 failed**, and the one failure is not in anything this block wrote.

## What the failure is

`backend/tests/test_ui_apply.py::test_no_user_can_name_a_job_id_or_a_file_to_write`
enforces `0043` decision 8: **nothing a user types may live in section 5**, because a
job id typed by hand would let someone apply an answer they never reviewed — the one
thing the apply confirmation exists to prevent, reached by a side door rather than
through the gate. The rule is asserted as *"section 5 contains no input of any kind"*,
which the test's own docstring correctly calls a stronger assertion than *"no input
named job id"*.

**It finds section 5 by an unbounded tail slice:**

```
section_five = served[served.find('<section id="review">') :]
```

That was equivalent to *"section 5"* only while `review` was the **last** section on the
page, which it had been since `P1-G`. `0146` decision 2 authorised a sixth section
**after** `review`, so the slice now covers `<section id="simulate">` and the page tail
as well, and the setup panel's form fields trip a pin about the apply gate.

**The diagnosis was proven, not asserted.** A read-only probe against the served page,
writing nothing to disk:

| Slice | Length | Offending tags outside the settings panel |
|---|---|---|
| Unbounded, as written | 19,462 chars | `<input`, `<select` |
| Bounded at `review`'s own `</section>` | 9,424 chars | none |

The bounded slice is section 5 and nothing else; `<section id="simulate">` begins after
it ends. The pin's **own** teeth demonstration — which smuggles `<input id="job-id">`
into a copy of the slice ahead of `#verify-run` — still fires on the bounded form, so
the guarantee over section 5 is unchanged by bounding it.

## Why this halted rather than being fixed in flight

Three separate rules point the same way, and any one of them is sufficient.

1. **`backend/tests/test_ui_apply.py` is in `P16-I`'s own `forbidden` list.** Editing it
   would be refused by `brief_check.py staged-check` and is a brief violation whatever
   its merits.
2. **The apply/serialization gate is on `run-block` §5's list** of surfaces that halt and
   take a decision record *however reversible the change looks* (`0020` decision 6,
   re-expressing `0008` §2.2 rule 3). A locator correction reads as reversible and
   low-risk, which is precisely the shape §5's guard exists for — W5-F's undetermined
   question was literally *"may I add a read-only store method."*
3. **That module's own docstring is where the lesson lives**: *moving a pin and weakening
   a gate look identical in a diff* (`0043` decision 3). The file's authors wrote the
   warning against exactly this pressure.

`CLAUDE.md`'s two-fix budget was never opened. The blocker is structural — no amount of
work inside this block's `write_set` reaches it — so it was identified before any fix
attempt rather than after two.

**One evasion was available and is refused by name.** Section 6's editor could have been
built from `contenteditable` elements instead of `<input>`, `<textarea>` and `<select>`,
which would pass the pin as written while putting user-typed values into the very slice
the pin guards. That is improvising around a gate, which `CLAUDE.md` forbids in the same
breath as `pytest.mark.skip` and a deleted assertion. It was considered and rejected.

## The question put, and the answer

Put in plain language with three costed options and a named recommendation.

| Option | What it costs |
|---|---|
| **Bound the slice at `</section>`** *(recommended)* | One line. The test then checks exactly what its docstring says it checks; teeth proven preserved above. Touches a `forbidden` file and a §5 surface, so it takes a numbered decision |
| Excise section 6 by id, as `#verification-settings` already is | Keeps the *"one exception, named by id"* idiom, but widens the exception from **one panel** to **a whole section** — the widening `0112` decision 1 refused when it was one panel |
| **Stop and hand it to a fresh block** | A whole session. Everything built stays in the working tree, uncommitted and unclosed |

**The operator took the third**, against the recommendation. `P16-I` is set to
`blocked`; the implementation is left in the working tree, uncommitted; nothing this
session built has been staged.

## What is in the working tree at this record's commit, and must not be discarded

Four paths, all inside the brief's `write_set`, none staged:

- `backend/app/ui/index.html` — modified. The sixth section and its stylesheet block.
  1640 → 1974 lines, CRLF preserved throughout (CR 1974 / LF 1974), pure ASCII.
- `backend/app/ui/app.js` — modified. The panel, the editor, the confirmation and the
  pre-flight view. 4765 → 5575 lines, LF throughout, **pure ASCII**, and `node --check`
  parses it clean.
- `backend/tests/test_ui_generate.py` — modified in four places: the five-sections test
  renamed and extended to six with `0146` decision 2's reversal in its docstring; the
  docstring at the old `:1512` that cited it by name; and
  `test_no_new_view_uses_inner_html`'s hand-written tuple plus its docstring, joined by
  this block's five renderers.
- `backend/tests/test_ui_sitl.py` — **new and untracked**. Ten tests, all passing.

Every pin the brief named holds against that tree: six sections in order; the journey
descriptor set still exactly five; the `ERROR_HELP` census still exactly 93; the browser
storage keys still exactly the four `automationai.*` names; zero `const`, zero `let` and
zero arrow functions in `app.js` against 301 `var` statements; and neither `851` nor
`127.0.0.1` anywhere in `app.js` — both live only in the served markup, as `0132`,
`0133` and `0136` decision 3 require of a prefill.

**No evidence file was written and `proof:` stays `-`.** The mutation drill the brief's
`E12` requires was **not** run: a drill against a suite that is already red would record
catches nobody could distinguish from the standing failure. That is the largest single
piece of outstanding work.

## One determination made in flight, recorded here so it is not rediscovered

The confirmation panel names **three** lists, not two. `0146` decision 3 fixes *added*
and *removed*; a third — entries whose `id` stays while their address moves — was added
under master plan §6.4 as a strict addition to that floor. An entry re-pointed from a
simulator to a plant PLC is neither an addition nor a removal, and re-pointing is
precisely the direction `0132` names as the dangerous one; the list weakens nothing,
adds no contract and is reversible. §6.4 requires the pin be named: it is
`test_ui_sitl.py`'s `confirmed_save` selection, which asserts all three. **If the
unblocking gate disagrees, removing the third list costs one `<h4>`, one `<ul>` and
three lines of script.**

## Standing obligations this record opens

1. **`P16-I` is `blocked` until a gate determines how `test_no_user_can_name_a_job_id_or
   _a_file_to_write` locates section 5.** That gate owes: a numbered decision on the
   locator (the three options above, with the measurements already taken); an amendment
   to `docs/plans/v2/P16-I.md` moving `backend/tests/test_ui_apply.py` from `forbidden`
   into `write_set`, since `staged-check` refuses it otherwise; and a note that
   `0112` decision 1's *"exactly one element wide"* reasoning is about a **panel**
   inside a section and does not by itself settle a **section** boundary.
2. **`P16-I2` and `P16-I3` inherit the same collision and must not rediscover it.** Both
   draw into `<section id="simulate">`, so both add markup inside the unbounded slice.
   Whatever the gate decides for this block settles it for them, and their briefs should
   cite this record rather than re-measuring.

## What this record does NOT decide

- **How the locator should be fixed.** Three options are measured and one is
  recommended; the choice is the unblocking gate's.
- **Whether `P16-I`'s remaining exit criteria hold.** `E1`–`E11` pass against the
  working tree described above; `E12`, the mutation drill, is not run and is not
  claimed.
- **Anything `0146` decided.** The three-way split, the sixth section, the confirmed
  editor, the save-needs-a-read property and `DEF-66`'s reassignment all stand exactly
  as that record wrote them.
