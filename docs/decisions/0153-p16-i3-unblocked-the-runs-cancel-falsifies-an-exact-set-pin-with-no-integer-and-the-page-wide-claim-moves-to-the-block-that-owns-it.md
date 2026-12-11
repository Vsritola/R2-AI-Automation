# 0153 — `P16-I3` unblocked: the run's Cancel falsifies an exact-set pin that carries no integer, and the page-wide claim moves to the block that owns it

- **Status:** accepted
- **Date:** 2026-09-04
- **Block:** `P16-I3`, lane `L2` — **the unblocking gate, taken at the head of the
  execution session and before one byte was written to the product.** This record answers
  the pin question, amends `docs/plans/v2/P16-I3.md` to move
  `backend/tests/test_ui_sitl_deploy.py` out of `forbidden` and into `write_set`, and
  returns the row to executable. Execution then continues in this same session — the
  fresh-session boundary `run-block` §1.3 draws is between *authoring a brief* and
  *executing it*, and this brief was authored at `aa35d12` in the previous session.
- **Model:** Opus 5 (`claude-opus-5`) — checked **first** on entry and recorded here, as
  `0134` decision 5 and the row require. It matches the brief's `model: opus-5`. **The
  two-fix budget was never opened and no escalation was reached**: the halt fired during
  the precondition sweep, with nothing edited and nothing to fix.
- **Decided by:** the operator, at this gate, on 2026-09-04, on one plain-language question
  with **four** costed options and a named recommendation. **The answer came back ON the
  recommendation** — and the recommendation was deliberately written as the **strongest**
  of the four, the option that *moves* the claim rather than merely repairing it in place.
  That is worth recording as a pair with `0152`, whose nine answers were also all on the
  recommendation: two consecutive gates answered on the recommendation, after three
  (`0146` decision 1, `0148`, `0150` decision 3) that each came back at or past it. The
  reading is **not** that the operator has started narrowing. It is that the option set
  finally had the ceiling in it — `feedback: numbers in a gate option are binding` and
  `operator-picks-the-narrowest-option`'s *write the ceiling honestly* are the same
  instruction, and a gate that omits the strongest option converts "past the
  recommendation" into "Other".
- **Helpers:** **none.** The question was put at this gate, as
  `feedback-operator-works-solo` requires, and answered *solo* — the **66th** consecutive
  solo answer, derived from `0152` (65th), `0151` (63rd) and
  `docs/verification/evidence/v2-p16i2-deploy-control.txt` (64th) rather than recalled.
  **Ultracode was on for this session and does not carry that answer**: the operator's
  standing instruction outranks it, and the operator's own message opened with the word
  *solo*.
- **Supersedes / amends:**
  - **retires the last pin still asserting `0151` decision 1's scope line.** That line was
    already superseded *in substance* by `0152` decision 4, which took the run's Cancel.
    What survived it was the **test**, and this record is where the test catches up.
  - **amends `docs/plans/v2/P16-I3.md`**: `write_set` 8 → 10, `forbidden` 68 → 67, and two
    exit criteria are added (`E16`, `E17`).
  - **amends the brief's own *Carried in from `P16-I2`* paragraph**, which predicted that
    neither new journey needs `onProgress`. Decision 4 below corrects it.
  - It does **not** amend `0152` decision 4, `0151` decision 3, `JobModel`, or anything on
    the controller-write path. `DEF-67` stays owned by `P16-M` (`0152` decision 7).

---

## Context — every number below was measured this session

`P16-I3` opened, ran all **seventeen** `facts[].rederive` commands, and **every one matched
its claim with no drift**. No brief halt condition had fired on the facts. The halt came
out of the *pin sweep* that follows them — the sweep `0150` decision 3 made routine after
four count pins were found late — and it found a conflict the brief does not name.

`0152` decision 4 requires the run to gain a Cancel. The natural id for it, on the deploy's
own convention (`sitl-deploy-cancel`), is `sitl-run-cancel`. And
`backend/tests/test_ui_sitl_deploy.py:567` says:

```python
def test_the_deploy_is_the_only_journey_with_a_cancel_control():
    ...
    cancel_controls = set(
        re.findall(r'<button id="([a-z-]*cancel[a-z-]*)"', served)
    )
    assert cancel_controls == {"apply-cancel", "sitl-deploy-cancel"}, (
```

Its own docstring says it exists to hold `0151` decision 1's scope line *"so it cannot
drift quietly"*. **The pin worked.** `0152` decision 4 **is** that drift, taken
deliberately and with a record, and the pin caught it exactly as designed. What it cannot
do is amend itself.

**Why the brief missed it, and the reason is the interesting part.** `0150` decision 3
moved four count pins in three forbidden files after a sweep, and `0152` decision 8 moved
two more plus a third that *"the count sweep almost missed"* — `test_ui_sitl.py:510`,
which derives its set by an id-prefix exclusion and **carries no integer**. This pin is the
same blind spot in a second shape: it is an **exact set of two string literals**. There is
no number in it, no `len(...) ==`, and no count assertion of any kind, so a sweep for
moved counts passes straight over it. `F4` records the first shape; nothing recorded the
second.

**`staged-check` would have refused the edit even with the path added to `write_set`.**
Measured against `scripts/tools/brief_check.py:573-582`: `forbidden` is tested **first**
and `continue`s on a hit, so a path in both lists is REFUSED. The entry has to *leave*
`forbidden`, not merely join `write_set` — the same correction `0148` made for
`backend/tests/test_ui_apply.py`, restated here because the brief that follows this record
is the third in a row to need it.

**The sweep was completed before the halt was declared, so this record answers once.**
Every `test_ui_*.py` module was read for count assertions, exact-set comparisons and
served-page regexes. What it found:

| Pin | File | Verdict |
|---|---|---|
| journeys exact set (six) | `test_ui_generate.py:701` | moves to eight — `write_set`, `E9` |
| journey error-box census (six) | `test_ui_generate.py:1957` | moves to eight — `write_set`, `E9` |
| `innerHTML` renderer tuple (sixteen) | `test_ui_generate.py:1421` | new renderers join — `write_set`, `E11` |
| setup-panel derived set, no integer | `test_ui_sitl.py:576` | exclusion grows — `write_set`, `E10` |
| retired five-journeys citation | `test_ui_sitl.py:492` | corrected — `write_set`, `E10` |
| `ERROR_HELP` census (113) | `test_ui_generate.py:377` | **unchanged** — this row coins no code |
| storage keys (four) | `test_ui_generate.py:837`, `test_ui_apply.py:640` | **unchanged** |
| sections (six) | three modules | **unchanged** |
| boxed-error rules (three) / progress rules (one each) | `test_ui_generate.py`, `test_ui_sitl.py` | **unchanged** — ids join existing rules, no rule is added or split |
| `localStorage.setItem` count | `test_ui_graphview.py:432` | **unchanged** — this row writes no key |
| page-wide apply read pin | `test_ui_apply.py:378` | **unchanged** — it inspects four named functions, none of them this row's |
| bounded section-5 apply pin | `test_ui_apply.py:197` | **unchanged** — `0148` decision 1 bounded it at section 5's closing tag, so section 6 markup is outside by construction (`F16`) |
| **cancel controls, exact set of two** | **`test_ui_sitl_deploy.py:584`** | **FAILS — this record** |
| **`the other five journeys` declare no hook** | **`test_ui_sitl_deploy.py:367`** | **passes, and its name stops being true — decision 3** |
| `pollJob` is declared once | `test_ui_sitl_deploy.py:364` | **unchanged** — no second poller |
| `var` floor (>380), ASCII, ES5 | `test_ui_sitl_deploy.py:614`, `test_ui_sitl.py:476,485` | **unchanged and strengthened** — this row adds to `var`, stays ASCII, stays ES5 |
| `#sitl-deploy-cancel[hidden] { display: none; }` literal | `test_ui_sitl_deploy.py:529` | **unchanged, and how is decision 2's second half** |

**Refused by name and not offered as an option:** giving the button an id without the
substring `cancel` in it — `sitl-run-stop` — which would slip past the regex and leave the
test **green while its claim is false**. That is the `contenteditable` evasion `0147` and
`0148` refused by name one file over, and it is refused here on the same ground: a page
control wired to `POST /jobs/{job_id}/cancel` is a cancel control whatever it is called.

---

## Decision 1 — the row may edit `backend/tests/test_ui_sitl_deploy.py`, and the entry LEAVES `forbidden`

`backend/tests/test_ui_sitl_deploy.py` moves out of the brief's `forbidden` list
(68 → 67 entries) and into its `write_set` (8 → 10, the other new entry being **this
record's own file** — `staged-check` refuses a record the brief does not name, measured at
`P16-I` with `0148` and again at `P16-H` with `0150`).

**The scope is exactly two named tests**, and that bound is the decision rather than a
description of it. `P16-E`'s rule — one named test per module — is stretched to two here
because both are the same amendment seen twice: `0152` decision 4 added a second Cancel,
and each test encodes the assumption that there was only one. Nothing else in that module
is opened. In particular `test_the_cancel_button_never_renders_cancelled_from_its_own_answer`
(`:472`), which is `DEF-66` moved to the page and the load-bearing test in the file, is
**not touched** — and the run's own Cancel is built to satisfy the same property in this
row's module, not by widening that one.

---

## Decision 2 — the page-wide claim MOVES to `test_ui_sitl_cases.py`, on `0151` decision 5 item 3's precedent

`test_the_deploy_is_the_only_journey_with_a_cancel_control` is **renamed and moved, not
bumped**. Bumping its set from two literals to three would leave a test named *the deploy
is the only journey with a cancel control* asserting that it is not — the claim deleted
while the test goes on passing, which is what this repository calls weakening.

**The precedent is in this same file family and is the operator's own.** `0151` decision 5
item 3 refused exactly this move one file over: `test_ui_sitl.py`'s panel test carried a
**global** count of journey descriptors inside a test whose name was about the *setup
panel*, and rather than bump it from five to six that record replaced it with an assertion
about the panel's own subject and sent the global count to `test_ui_generate.py`, *where
the name is about journeys and the number belongs*. The cancel-control set is the same
shape: a **page-wide** exact set filed under the deploy panel.

So:

- **`backend/tests/test_ui_sitl_deploy.py` keeps only what is about its own control.** The
  moved test is replaced there by an assertion with the deploy as its subject — that the
  deploy's Cancel is served hidden with an explicit display rule and is wired to
  `jobCancelUrl` — and its name says so.
- **`backend/tests/test_ui_sitl_cases.py`, this row's own new module, gains the page-wide
  pin**: `test_every_cancel_control_on_the_page_is_one_a_record_authorised`, asserting the
  exact set `{"apply-cancel", "sitl-deploy-cancel", "sitl-run-cancel"}` — **three**, and
  the number is written into the option the operator answered, so it is binding. Each is
  named against the record that authorised it (`0043` decision 1, `0151` decision 1,
  `0152` decision 4), so a fourth control added without a record meets the same wall the
  second one just met, and a *renamed* one still does not slip past.

**The second half, and it is a byte-level trap.** `test_ui_sitl_deploy.py:529` asserts the
literal substring `#sitl-deploy-cancel[hidden] { display: none; }`, and `index.html:1106`
today reads `#sitl-confirm[hidden], #sitl-deploy-cancel[hidden] { display: none; }`.
Appending `, #sitl-run-cancel[hidden]` to that selector list **destroys the substring** and
breaks a test this record did not open. The new control therefore takes a **rule of its
own**, and the deploy's rule is not edited at all. This is recorded because the failure
would have looked like an unrelated regression in a file nobody meant to touch.

---

## Decision 3 — the hook pin is renamed, because its name stops being true while it stays green

`test_the_other_five_journeys_declare_no_hook_and_the_poller_is_otherwise_unchanged`
(`:367`) **does not fail**: it names its five descriptors explicitly and each still
declares no `onProgress`. It is renamed anyway, because after this row the deploy has
**seven** others and one of them — the run — declares a hook (decision 4). A name that says
*the other five journeys declare no hook* over a suite in which one of the others does is
false to any reader who does not open it, and green forever.

The replacement asserts the property that is actually load-bearing and does not encode a
count: **the five journeys that shipped before the hook existed still declare none**, which
is the real claim (*adding the hook cost the five nothing*), plus the poller's three
untouched behaviours — the give-up condition, the backoff schedule and `TERMINAL_STATES` —
which are what the test's second half was always about.

**This is the fourth time in three blocks that a test name encoding a count has had to be
renamed rather than patched** (`0146` decision 2's sections test, `0151` decision 5's
journeys test, `0152` decision 8's journeys test again, and this). The pattern is handed
forward as standing obligation 2.

---

## Decision 4 — `RUN_JOB` declares `onProgress`, and the brief's prediction that it would not is corrected

The brief's *Carried in from `P16-I2`* section says: *"Neither journey here needs it — the
cases draft is seconds and the run reports its own progress through the ordinary tick."*
**That is wrong, and it is corrected here rather than quietly worked around.**

`E8` requires the run's Cancel to be **absent while no run is running**. The only hook that
fires on a job reaching `failed` or `cancelled` is `onProgress`: `finishJob`
(`backend/app/ui/app.js:1481`) calls `releaseButton` and `renderJob`, then `onSucceeded`
**only** on `succeeded`, and writes the error box otherwise. A Cancel retired from
`onSucceeded` would stay on screen forever after a run that failed or was cancelled —
answering `409` on every press, which is the exact shape `0151` decision 3 built the
deploy's tick to avoid. `pollJob`'s own comment already states the reason the hook is
invoked at `renderJob`'s call site rather than only on non-terminal ticks: *so a journey
can also use it to retire a control the moment its job stops*.

**This is an in-flight decision under `V1_SLICE_MASTER_PLAN.md` §6.4, not a gate
question**, and the three conditions are met explicitly: it is **reversible** (a descriptor
key, additive and optional since `0151` decision 4); it **adds no public contract** (no
route, no schema, no error code, no storage key, nothing on the wire); and it is **pinned
by a named test** — `test_the_run_cancel_is_retired_the_moment_the_job_stops` in this row's
own module, which asserts the hook exists on `RUN_JOB` and that its body hides the control
on a terminal state. It touches none of `run-block` §5's surfaces. The **cases draft
declares no hook** and the brief's prediction holds for that one.

---

## What this record does not decide

- **`DEF-67`.** Untouched and still owned by `P16-M` (`0152` decision 7). The page-side
  refusal `0152` decision 2 requires is this row's `E5` and is unchanged; the backend
  half stays where it was handed.
- **Cancel for the other four journeys.** Still the candidate row `0152` decision 4
  narrowed from five to four. This record moves the *pin*; it does not build a fifth
  control, and the new page-wide set is exactly three.
- **`cancel_requested` on the job envelope.** `0151` decision 3 declined it and wrote its
  ceiling. Not reopened. The run pane polls, exactly as the deploy does.
- **Whether `test_ui_sitl_deploy.py` should have been forbidden at all.** It was correctly
  forbidden for the *code* it pins; what this record establishes is narrower — that a page
  row which changes a page-wide fact needs write access to wherever that fact is asserted,
  which is an argument for moving the assertion (decision 2), not for opening the file
  permanently. It returns to `forbidden` for `P16-I4`.

---

## Standing obligations

1. **`P16-I4` inherits the page-wide cancel-control pin and must not bump it blind.** It
   adds the **ninth** journey descriptor and its own panel. If it adds a Cancel, the set
   goes to four **and the record that authorises it must be named in the test**, which is
   the property decision 2 built. If it adds none, the set stays at three and that is an
   assertion it should run unchanged, not skip. Handed to `P16-I4`'s gate.
2. **An exact set of string literals is a count pin with no number in it.** Two shapes have
   now been missed by a count sweep in two consecutive blocks: a set derived by an
   id-prefix exclusion (`0152` decision 8, `F4`) and an exact set of literals (this
   record). **A pin sweep must search for `== {` and for served-page `re.findall` over
   markup, not only for `len(...) ==` and bare integers.** Handed to `P16-I4` and to
   `P16-M`, and it is the second half of the four-copy census pattern `0150` standing
   obligation 4 already handed to `P16-M`.
3. **A page-wide fact asserted inside a panel-scoped test module is a defect waiting for
   the next panel.** Three have now been found — `0151` decision 5 item 3's journey count,
   this record's cancel set, and decision 3's hook name. `P16-I4` and `P16-M` should expect
   more of them in `test_ui_sitl.py` and `test_ui_sitl_deploy.py` and should look **before**
   writing, not after a red run.
