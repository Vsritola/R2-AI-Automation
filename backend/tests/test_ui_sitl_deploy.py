"""`P16-I2`: the pins for the deploy control — section 6's second panel (`0151`).

What these can and cannot prove, on `test_ui_sitl.py:1-18`'s pattern and for the
same reason. There is no JS runner anywhere in this repository and `0018`
constraint 3 forbids adding one, so **no test in this module proves anything the
page's script does at runtime**. Every assertion below is about the *text* of a
committed file or the *bytes* of a served response. A passing run is not a
working control, and reading it as one is the most likely way this block misleads
a later session; the mutation drill in `docs/verification/evidence/
v2-p16i2-deploy-control.txt` is what covers the gap, exactly as `0102` decision 5
recorded for `P13-H`.

Three of these carry real weight and the rest are hygiene.

**`test_the_cancel_button_never_renders_cancelled_from_its_own_answer`** is the
one that matters, because it is `DEF-66` moved from the backend to the page. The
backend half is fixed in this same diff: `POST /jobs/{job_id}/cancel` now calls
`JobExecutor.request_cancel` instead of writing `cancelled` onto the row, so a
**running** job answers `running` with the flag set and turns `cancelled` at its
next checkpoint (`0151` decisions 2 and 3). A page that rendered that answer's
state as the outcome would rebuild exactly the lie the backend just stopped
telling — either reporting nothing had happened, or, against any older backend,
reporting a stop that had not happened yet. The page holds *stopping* itself and
**keeps polling** until the row says otherwise.

**`test_the_deploy_record_is_fetched_once_at_staging_complete`** is the second.
`GET /sitl/deploy/{job_id}/result` answers from the **end of staging** onward and
not only at `succeeded` (`0138` decision 6), which is the entire reason that
address is shaped the way it is. The job then waits up to fifteen minutes for the
engineer to activate the configuration in TwinCAT XAE — and the instructions for
doing that are the record's own six checklist sentences. Fetching the record only
at the end would leave the engineer looking at a one-line status for the whole
wait while the sentences that tell them what to do sat unread on the other side
of an address built to hand them over (`0151` decision 4).

**`test_every_field_of_the_deploy_record_reaches_the_page`** is the third, and it
is taken from the Pydantic models themselves rather than from a hand-written
list. A hand-kept list shrinks silently — that is `test_no_new_view_uses_inner_
html`'s known shape and `P16-G`'s AST allowlist's — and a field the render
function never mentions is a field the engineer never sees, which `0114` finding
C already cost this project once.
"""

import re
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.routes.sitl import SitlDeployRequest
from backend.app.sitl.deploy import (
    PHASE_PROGRESS,
    SitlDeployObservation,
    SitlDeployResult,
    SitlDeployStagedFile,
    SitlDeployStep,
    SitlDeployVariable,
)

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
UI_DIR = REPO_ROOT / "backend" / "app" / "ui"
APP_JS = UI_DIR / "app.js"

#: The renderer that draws the record, and the three helpers it draws through.
#: Named here once so the field census below can look in all four: a field
#: rendered inside a helper is rendered, and requiring every one of them to
#: appear in the top-level function body would have forced the record into one
#: unreadable function to satisfy a test.
RECORD_RENDERERS = (
    "renderSitlDeployRecord",
    "appendSitlDeployFact",
    "appendSitlDeployNames",
    "appendSitlDeployTable",
)


def _script_text() -> str:
    return APP_JS.read_text(encoding="utf-8")


def _served_page() -> str:
    return client.get("/ui").text


def _balanced(script: str, start: int) -> str:
    """The text from `start` to the brace that closes the one before it.

    `test_ui_generate.py`'s helper, copied rather than shared for the reason
    `test_ui_sitl.py`, `test_ui_apply.py` and `test_ui_ingest_findings.py` each
    carry their own copy: `conftest.py` is not the home of a text-scanning
    helper that only the UI modules use. Brace-matched rather than
    regex-terminated, and the scanner skips string literals, because a sentence
    is free to contain a brace.
    """
    index = start
    depth = 1
    in_string = False
    while index < len(script) and depth:
        char = script[index]
        if in_string:
            if char == "\\":
                index += 1
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
        index += 1

    assert depth == 0, "braces are unbalanced from this point in app.js"
    return script[start : index - 1]


def _function_body(script: str, name: str) -> str:
    opening = re.search(rf"function\s+{name}\s*\([^)]*\)\s*\{{", script)
    assert opening, f"app.js declares no function {name}"
    return _balanced(script, opening.end())


def _descriptor_body(script: str, name: str) -> str:
    opening = re.search(rf"var\s+{name}\s*=\s*\{{", script)
    assert opening, f"app.js declares no descriptor {name}"
    return _balanced(script, opening.end())


def _code_only(text: str) -> str:
    """`text` with its JavaScript comments removed, string literals intact.

    **Load-bearing here, and this module earned it at `P16R-I`.** The census in
    `test_the_deploy_record_reader_tells_its_three_404s_apart_by_code` asserts
    `result.status === 404` is ABSENT from `readSitlDeployRecord`, and the
    comment that block added to the same function quotes that exact line to
    explain why the code no longer uses it. A census corrupted by its own
    document's prose about the census is a trap this repository has sprung
    several times; `test_ui_sitl_cases.py` and `test_ui_sitl_replay.py` carry
    the same helper for the same reason.

    Character by character rather than by regex, because `//` inside a string
    literal is not a comment and this file holds URL templates.
    """
    out = []
    index = 0
    in_string = ""
    while index < len(text):
        char = text[index]
        pair = text[index : index + 2]
        if in_string:
            out.append(char)
            if char == "\\":
                out.append(text[index + 1 : index + 2])
                index += 2
                continue
            if char == in_string:
                in_string = ""
            index += 1
            continue
        if char in ('"', "'"):
            in_string = char
            out.append(char)
            index += 1
            continue
        if pair == "//":
            end = text.find("\n", index)
            index = len(text) if end == -1 else end
            continue
        if pair == "/*":
            end = text.find("*/", index)
            index = len(text) if end == -1 else end + 2
            continue
        out.append(char)
        index += 1
    return "".join(out)


def _section_six(served: str) -> str:
    start = served.find('<section id="simulate">')
    assert start != -1, "the page serves no section 6"
    end = served.find("</section>", start)
    assert end != -1, "section 6 is not closed"
    return served[start:end]


def _record_render_text(script: str) -> str:
    return "\n".join(_function_body(script, name) for name in RECORD_RENDERERS)


# ---------------------------------------------------------------------------
# E1 -- the control is served, where the record says it goes
# ---------------------------------------------------------------------------


def test_the_deploy_control_is_served_inside_section_six_below_the_setup_panel():
    """**`E1`.** Where this panel sits was decided and is not re-decidable here.

    `0146` decision 2 put a **sixth** numbered section on the page and `0146`
    decision 1 split what goes in it across three rows. This is the second of
    the three, and it goes inside `<section id="simulate">`, **below** the setup
    panel and **outside** any `<details>`: the registered-target list is a
    setting that is configured once and then not looked at, which is why it is
    collapsed; deploying is the step itself.

    The five journey elements and the two controls are all asserted to be inside
    section 6 rather than merely present on the page, because "present
    somewhere" would pass for markup that had landed in the wrong section
    entirely -- and section 5 is the one it would most plausibly have landed in,
    which is the mistake `0101` decision 7's convention exists to prevent.
    """
    served = _served_page()
    section = _section_six(served)

    for element_id in (
        "sitl-deploy-target",
        "sitl-deploy",
        "sitl-deploy-cancel",
        "sitl-deploy-status",
        "sitl-deploy-error",
        "sitl-deploy-progress-track",
        "sitl-deploy-progress-bar",
        "sitl-deploy-record",
    ):
        assert re.search(rf'\bid="{re.escape(element_id)}"', section), (
            f"#{element_id} is not served inside section 6"
        )

    # Below the setup panel, and outside it. `</details>` closes the collapsed
    # registered-target panel; everything this block draws comes after it.
    details_end = section.find("</details>")
    assert details_end != -1, "section 6 no longer holds the setup panel"
    assert section.find('id="sitl-deploy"') > details_end, (
        "the deploy control is inside the collapsed setup panel"
    )

    # The sections themselves are unmoved. Asserted here as well as in
    # test_ui_generate.py because this block's whole surface is inside the last
    # one, and a block that added a seventh would pass every other test here.
    assert re.findall(r'<section id="([a-z]+)">', served) == [
        "connect",
        "workspace",
        "browse",
        "generate",
        "review",
        "simulate",
    ]


def test_the_deploy_body_is_exactly_what_the_request_model_declares():
    """**`E1`'s other half.** The body is `{project, target_id}` and no more.

    `SitlDeployRequest` sets `extra="forbid"` and declares exactly those two,
    both required, so a third field is a `422` at the moment of the click --
    a failure every route test passes either way and only a real press finds.
    That is the trap `0114` decision 5 spent a live drill on, asserted here
    against the model instead.

    **The project comes from `resolveGraphProject` and never from section 2's
    path box** (`0043` decision 9, and `F14`). A path satisfies every check
    this page can make and resolves to no indexed container at all; it cost
    `P3-C2` its first drive. The control inherits that resolver's two refusals
    -- no graph loaded, and a solution holding more than one PLC project --
    rather than restating them.
    """
    script = _script_text()
    body = _function_body(script, "startSitlDeploy")

    assert set(SitlDeployRequest.model_fields) == {"project", "target_id"}
    assert SitlDeployRequest.model_config["extra"] == "forbid"

    posted = re.search(r"postJson\(\s*SITL_DEPLOY_URL.*?\}\)", body, re.S)
    assert posted, "startSitlDeploy does not post to SITL_DEPLOY_URL"
    sent = set(re.findall(r"^\s*([a-z_]+):", posted.group(0), re.M))
    assert sent == set(SitlDeployRequest.model_fields), sent

    assert "resolveGraphProject()" in body, (
        "the deploy resolves its project somewhere other than the shared "
        "resolver, which is 0043 decision 9's refusal"
    )
    assert "project-path" not in body, (
        "the deploy reads section 2's path box; that value resolves to no "
        "indexed container (0043 decision 9)"
    )


# ---------------------------------------------------------------------------
# E4 -- the live step text
# ---------------------------------------------------------------------------


def test_the_live_step_text_is_the_jobs_own_phase_text():
    """**`E4`.** What an engineer reads during a fifteen-minute wait.

    The deploy task writes a sentence into `phase_text` at every phase change
    and moves the progress with it: `router` 0.3, `loading` 0.5, `stopped` 0.7,
    `running` 0.9, then 1.0 (`0139`, `F5`). Those sentences say which of the
    four the target is in and what to do about it, and they are the only thing
    on screen that changes while the job waits on an action **the engineer**
    has to take in TwinCAT XAE.

    The deploy renders them through the shared `renderJob`, which is what makes
    this assertion about `renderJob` rather than about a deploy-specific
    renderer: writing a second one would have been a second place for the same
    line to live. **A tick carrying no `phase_text` renders the state and the
    percentage and never an empty dash** -- the field is optional on the job
    envelope and the separator is conditional on the value, not on the key
    existing.

    The four phase numbers are read off `PHASE_PROGRESS` rather than typed
    here, so a block that re-schedules the phases fails this instead of leaving
    a stale comment behind.
    """
    script = _script_text()
    body = _function_body(script, "renderJob")

    assert "job.phase_text ?" in body, (
        "renderJob no longer makes the phase sentence conditional on its value"
    )
    assert "setProgress(journey, job.progress)" in body
    assert 'setStatus(' in body

    # The deploy journey goes through it: it declares no renderer of its own.
    descriptor = _descriptor_body(script, "DEPLOY_JOB")
    assert "renderJob" not in descriptor, (
        "the deploy draws its own tick line instead of the shared one"
    )

    # And the phases the sentences come from are the four the task declares.
    assert set(PHASE_PROGRESS) == {"router", "loading", "stopped", "running"}
    assert PHASE_PROGRESS["router"] == 0.3
    assert sorted(PHASE_PROGRESS.values()) == [0.3, 0.5, 0.7, 0.9]


# ---------------------------------------------------------------------------
# E5 -- the record arrives while you wait, once
# ---------------------------------------------------------------------------


def test_the_deploy_record_is_fetched_once_at_staging_complete():
    """**`E5`, `0151` decision 4.** The checklist arrives during the wait.

    Three separate properties, and each of the three has a mutation in this
    block's drill:

    1. **Through the shared poller's one optional hook**, not a second timer
       loop. `pollJob` was parameterised at `P3-C` precisely so that a journey
       needing something extra declares it rather than copying fifty-five lines
       of polling; this file's own comments refuse the second loop in three
       places.
    2. **At staging-complete, not at the end.** The gate is the progress the
       deploy task reports the moment staging finishes, which is the same
       number `PHASE_PROGRESS` gives the first watch phase. Below it the record
       does not exist yet and the address answers `404`
       `ERR_SITL_DEPLOY_RESULT_NOT_READY`, which is an ordinary state and is
       drawn as nothing rather than as an error.
    3. **Once.** A fifteen-minute watch at this page's backoff is a great many
       ticks, and the record does not change again until the job ends, so the
       fetch is guarded by a flag the control owns.

    The end-of-job read in `onSucceeded` is a **different** read and is not what
    this pins: staging writes the record with `status: "staged"` and no
    observations, and the watch rewrites it with the device, its version, every
    observation, `resolved`, `missing` and `verified_after_s`. Showing the
    staged copy as the outcome would report a deploy that never finished.
    """
    script = _script_text()
    descriptor = _descriptor_body(script, "DEPLOY_JOB")

    assert "onProgress" in descriptor, (
        "the deploy declares no onProgress hook, so nothing fetches the "
        "record until the job is over"
    )

    poller = _function_body(script, "pollJob")
    assert "journey.onProgress(job)" in poller, (
        "pollJob never invokes the hook the descriptor declares"
    )

    tick = _function_body(script, "sitlDeployTick")
    # The NEGATED read, not merely the name. Asserting the token alone passes
    # for a tick that sets the flag and then ignores it, which is precisely the
    # re-fetch-every-tick mutation this is here to catch -- measured while
    # writing the drill, and the reason this line reads the way it does.
    assert "!sitlDeployRecordFetched" in tick, "the fetch is not guarded"
    assert "sitlDeployRecordFetched = true" in tick, (
        "the guard is never set, so it guards nothing after the first tick"
    )
    assert "SITL_DEPLOY_STAGED_PROGRESS" in tick, (
        "the fetch is not gated on staging having finished"
    )
    assert "readSitlDeployRecord" in tick

    # The gate is the number the task actually reports, asserted against the
    # task's own table rather than trusted.
    gate = re.search(
        r"var SITL_DEPLOY_STAGED_PROGRESS = ([0-9.]+);", script
    )
    assert gate, "app.js declares no staging-complete progress constant"
    assert float(gate.group(1)) == PHASE_PROGRESS["router"], (
        "the page's staging-complete gate and the task's first watch phase "
        "have drifted apart"
    )

    # The flag is cleared when a new deploy starts, or the second deploy of a
    # session would never fetch its record at all.
    assert "sitlDeployRecordFetched = false" in _function_body(
        script, "startSitlDeploy"
    )

    # And there is exactly ONE polling loop on this page.
    assert len(re.findall(r"^function pollJob\(", script, re.M)) == 1


def test_the_five_journeys_that_predate_the_hook_declare_none_and_the_poller_is_unchanged():
    """**`E6`.** The cost of touching shared machinery, asserted not assumed.

    `pollJob` is the one loop every journey runs through, so a change to it is
    a change to ingest, generation, the requirements draft, the formalize
    draft and the verification at the same time. The hook is additive and
    optional; the five descriptors that shipped before it declare nothing, and
    the loop's three real behaviours -- when it gives up, how it backs off,
    and what counts as terminal -- are untouched.

    **RENAMED at `P16-I3` (`0153` decision 3), and the assertions below are
    byte-identical.** The old name said *the other five journeys*, which was
    true of a page with six. `P16-I3` adds the seventh and eighth, so the
    deploy now has **seven** others -- and one of them, the run, declares the
    hook (`0153` decision 4). A name claiming that the deploy's others declare
    none would have been false to anyone who did not open the file, and green
    forever, which is the failure this repository has now renamed four tests
    to avoid.

    What the five named below actually pin is the claim that survives and is
    the one worth having: **adding the hook cost the journeys that predate it
    nothing.** The count of journeys lives where the name is about journeys.
    """
    script = _script_text()

    for name in (
        "INGEST_JOB",
        "GENERATE_JOB",
        "REQUIREMENTS_JOB",
        "FORMALIZE_JOB",
        "VERIFY_JOB",
    ):
        assert "onProgress" not in _descriptor_body(script, name), name

    poller = _function_body(script, "pollJob")
    assert "consecutiveErrors + 1 >= POLL_MAX_ERRORS" in poller
    assert "pollIntervalMs(waitedMs)" in poller
    assert "TERMINAL_STATES.indexOf(job.state) !== -1" in poller
    assert "}, interval);" in poller

    assert 'var TERMINAL_STATES = ["succeeded", "failed", "cancelled"];' in script


# ---------------------------------------------------------------------------
# E7 -- every field of the record reaches the page
# ---------------------------------------------------------------------------


def test_every_field_of_the_deploy_record_reaches_the_page():
    """**`E7`.** The census is taken from the models, never from a list here.

    `SitlDeployResult` declares eighteen fields and every one of them is the
    record's content -- the address deployed to, the folder staged into, the
    checklist, the inventory, the status, what the watch saw, and what the
    runtime did and did not know. A field this panel never mentions is a field
    the engineer never sees, and a hand-written list of them would shrink
    silently.

    **`missing` is DATA and is drawn as an ordinary state.** A variable the
    runtime did not know is a fact about the deploy, not a failure of it, and
    routing it into the error box would be `0035` decision 5's mistake made one
    panel over.
    """
    script = _script_text()
    drawn = _record_render_text(script)

    for field in SitlDeployResult.model_fields:
        assert f"record.{field}" in drawn, (
            f"SitlDeployResult.{field} is never drawn by the deploy panel"
        )

    # The nested models too: a checklist step is a number and a sentence, an
    # observation is four things, a staged file four, an inventory entry four.
    nested = {
        "steps": SitlDeployStep,
        "files": SitlDeployStagedFile,
        "inventory": SitlDeployVariable,
        "observations": SitlDeployObservation,
    }
    for label, model in nested.items():
        for field in model.model_fields:
            assert re.search(rf"\b\w+\[\w+\]\.{re.escape(field)}\b", drawn), (
                f"{model.__name__}.{field} ({label}) is never drawn"
            )

    # `missing` never reaches the error box.
    assert "setJobError(DEPLOY_JOB, record.missing" not in drawn
    assert "sitl-deploy-empty" in drawn, (
        "an empty list is not drawn as an ordinary state"
    )


def test_the_deploy_panel_never_offers_to_open_the_staging_folder():
    """The staging folder is a path on this machine and the browser cannot
    open it.

    It is shown so the engineer can open it themselves -- the staged containers
    and an `ACTIVATE.md` carrying the same checklist are in it. What the panel
    must not do is dress that path as something clickable, because a link a
    browser silently refuses is worse than a path plainly printed. `0026`'s
    rule, applied to the one path this block puts on screen.
    """
    script = _script_text()
    drawn = _record_render_text(script)

    assert "record.staging_dir" in drawn
    for forbidden in ('createElement("a")', "file://", ".href", "window.open"):
        assert forbidden not in drawn, (
            f"the deploy record builds {forbidden}, which would offer to open "
            "a local folder the browser cannot open"
        )


# ---------------------------------------------------------------------------
# E9 -- the page's first Cancel button
# ---------------------------------------------------------------------------


def test_the_cancel_button_never_renders_cancelled_from_its_own_answer():
    """**`E9`, and `DEF-66` moved from the backend to the page** (`0151` D1, D3).

    This is the assertion the whole block turns on. Cancelling a **running**
    job is cooperative: the flag is set and the row becomes `cancelled` when the
    task reaches its next checkpoint, about two seconds later for a deploy. So
    the answer to the page's own cancel request says `running`, truthfully, and
    a page that rendered that answer's state would be reporting either that
    nothing had happened or -- against the backend as it stood before this same
    diff -- a stop that had not happened yet.

    So the control writes its **own** stopping sentence, keeps the poller it
    already started running, and lets the row decide when the deploy has
    actually stopped. Three things are asserted, and each has a mutation:

    - the cancel handler reads no state out of its own response;
    - it does not start, restart or stop the poller;
    - the button is absent from the served bytes and appears only while a
      deploy is running, which is what stops it from being a control that
      would answer `409` on every press.
    """
    script = _script_text()
    served = _served_page()
    body = _function_body(script, "cancelSitlDeploy")

    assert "jobCancelUrl(" in body, "the cancel button posts somewhere else"
    assert "sitlDeployStopping = true" in body

    # It never reads the state its own request answered with.
    for forbidden in (
        "payload.state",
        "renderJob(",
        "finishJob(",
        '"cancelled"',
    ):
        assert forbidden not in body, (
            f"cancelSitlDeploy references {forbidden}; the row decides when "
            "this deploy has stopped, not the answer to the cancel"
        )

    # And it does not touch the loop that is already following the job.
    assert "pollJob(" not in body, (
        "the cancel restarts the poller, which would follow the job twice"
    )

    # The page's own sentence, not a job state.
    assert "var SITL_DEPLOY_STOPPING_TEXT" in script
    stopping = re.search(
        r'var SITL_DEPLOY_STOPPING_TEXT =\s*\n?\s*"([^"]+)', script
    )
    assert stopping and "Stopping" in stopping.group(1), stopping

    # Hidden in the served bytes, and given an explicit display rule rather
    # than relying on which of the user-agent's and this sheet's wins.
    assert re.search(
        r'<button id="sitl-deploy-cancel"[^>]*\shidden', served
    ), "the Cancel button is served visible with no deploy running"
    assert "#sitl-deploy-cancel[hidden] { display: none; }" in served

    # AMENDED AT `P16R-I`, not weakened. The terminal reset moved out of the
    # tick and into `stopSitlDeployControls`, so that pollJob's two error exits
    # can reach the same reset (`P16M6-01`). The property asserted is the one
    # this pin always asserted -- the Cancel is retired the moment the job
    # stops -- now read through the function that does it, plus the wiring that
    # gets there.
    tick = _code_only(_function_body(script, "sitlDeployTick"))
    assert "stopSitlDeployControls()" in tick, (
        "the tick's terminal branch no longer reaches the stop reset"
    )
    stop = _code_only(_function_body(script, "stopSitlDeployControls"))
    assert "showSitlDeployCancel(false)" in stop, (
        "nothing retires the Cancel button when the job reaches a terminal "
        "state, so it would stay on screen answering 409 on every press"
    )
    assert "sitlDeployJobId = null;" in stop
    assert "sitlDeployStopping = false;" in stop
    assert "showSitlDeployCancel(true)" in tick


def test_a_cancelled_deploy_keeps_its_record_on_screen():
    """**`E9`'s second half, and `F10`.** Cancelling destroys nothing.

    The watch loop is `checkpoint()` then a read-only pre-flight, and
    `staging.write_manifest` has already written the record before the loop
    begins. So a cancelled deploy has written nothing to any controller and
    `GET /sitl/deploy/{job_id}/result` still answers `status: "staged"` with the
    checklist and the inventory in it. The panel therefore does **not** clear
    what it has drawn when a job stops -- the checklist an engineer was halfway
    through is still the truth about what is on their disk.

    The record area is cleared exactly once, when a NEW deploy starts, because
    that record is about a different job.
    """
    script = _script_text()

    tick = _function_body(script, "sitlDeployTick")
    assert 'clear(el("sitl-deploy-record"))' not in tick, (
        "a terminal tick wipes the record, so a cancelled deploy loses the "
        "checklist describing files that are still on disk"
    )

    start = _function_body(script, "startSitlDeploy")
    assert 'clear(el("sitl-deploy-record"))' in start, (
        "a new deploy inherits the previous job's record"
    )


def test_the_deploy_cancel_is_one_click_and_sends_from_the_button_itself():
    """`0151` decision 1's surviving claim about THIS control (`0153` D2).

    **What this test used to assert was that the deploy is the only journey
    with a cancel control. That was true when it was written and is not any
    more** -- and the pin catching it is the pin working, not failing. `0152`
    decision 4 gave the run a Cancel deliberately and with a record, because
    `ERR_SITL_RUN_ALREADY_RUNNING`'s own sentence tells the engineer to wait
    for a run or cancel it while no control existed.

    The page-wide exact set **moved** to `test_ui_sitl_cases.py`, where the
    name is about the page and the number belongs, rather than being bumped
    from two to three here: a test named *the deploy is the only journey with
    a cancel control* asserting that it is not would be the claim deleted
    while the test went on passing. That is `0151` decision 5 item 3's own
    precedent, applied to the record that superseded `0151` decision 1.

    What is left is this control's own subject, and it is the DIFFERENCE the
    two records made on purpose. **This Cancel is one click.** Cancelling a
    deploy destroys nothing -- the staging folder and its manifest are already
    written and the record still reads back with status `staged` afterwards --
    so the button sends straight from its own handler. The run's does not: a
    run stops **between cases** and leaves the controller holding whatever the
    last completed case wrote, so that one is confirmed first. Wiring a
    confirmation in here, or wiring this button to something that merely opens
    a panel, would erase a distinction two records drew deliberately.
    """
    script = _script_text()
    served = _served_page()

    handler = re.search(
        r'el\("sitl-deploy-cancel"\);\s*if\s*\([^)]*\)\s*\{\s*'
        r'\w+\.addEventListener\("click",\s*(\w+)\)',
        script,
    )
    assert handler, "nothing wires the deploy Cancel button"
    assert handler.group(1) == "cancelSitlDeploy", (
        f"the deploy Cancel is wired to {handler.group(1)} rather than to the "
        "function that sends. One click is this control's own property, and "
        "the run's confirmed Cancel is what makes it a distinction"
    )

    # And the function it is wired to really does send, rather than revealing
    # something and waiting for a second press.
    body = _function_body(script, "cancelSitlDeploy")
    assert "jobCancelUrl(" in body, "the deploy Cancel posts somewhere else"
    assert "hidden = false" not in body, (
        "cancelSitlDeploy reveals a panel, so this control is no longer one "
        "click; the run's Cancel is the one that carries a confirmation"
    )

    # No confirmation element is this panel's.
    assert 'id="sitl-deploy-confirm"' not in served


# ---------------------------------------------------------------------------
# E12 -- the file's one consistency
# ---------------------------------------------------------------------------


def test_the_page_stays_es5_after_the_deploy_control():
    """**`E12`, and `F8`.** Held by nothing but convention until this test.

    `app.js` is pure ES5: not one `const`, not one `let`, not one arrow
    function, against several hundred `var` statements. **Preflight runs no
    JavaScript linter**, so a block written in modern JS would pass every gate
    in this repository and break the file's one consistency -- and this block
    adds roughly four hundred lines to it, which is the largest single
    opportunity that convention has had to break.

    The empty result is the passing result here, which is worth saying plainly
    because a search that finds nothing is exactly what a broken search looks
    like: the `var` count below is what makes the pin non-vacuous.
    """
    script = _script_text()

    assert not re.findall(r"^\s*(?:const|let)\s", script, re.M), (
        "app.js has gained a const or let declaration"
    )
    assert "=>" not in script, "app.js has gained an arrow function"
    assert len(re.findall(r"^\s*var\s", script, re.M)) > 380, (
        "the pin is vacuous: app.js barely uses var either"
    )


def test_this_block_coins_no_error_code_and_adds_no_storage_key():
    """**`E11`'s half that belongs beside the control it is about.**

    *"We did not touch it"* and *"it still holds"* are different claims
    (`0146` decision 5). All three addresses this control calls were declared
    and behind the token before it existed, the three `ERR_SITL_DEPLOY_`
    sentences have been in `ERROR_HELP` since `P16-F`, and the cancel route's
    two codes have been there far longer. Nothing here is asked to be
    remembered between sessions, so no browser-storage key joins the four --
    `0042` decision 6's rule is that a key must be a standing preference the
    operator was **asked** about, and nothing at this block's gate was.

    The exact counts live in `test_ui_generate.py`, where the names are about
    the census and the storage keys. What is asserted here is the narrower
    fact those two cannot state: that this block's own code is the reason they
    did not move.
    """
    script = _script_text()
    declared = set(app.openapi()["paths"])

    for url in ("/sitl/deploy", "/sitl/deploy/{job_id}/result", "/jobs/{job_id}/cancel"):
        assert url in declared, f"{url} is not a declared route"

    assert 'var SITL_DEPLOY_URL = "/sitl/deploy";' in script
    assert 'var SITL_DEPLOY_RESULT_URL = "/sitl/deploy/{job_id}/result";' in script
    assert 'var JOB_CANCEL_URL = "/jobs/{job_id}/cancel";' in script

    # No new ERROR_HELP key from this block's own code.
    for function_name in (
        "startSitlDeploy",
        "cancelSitlDeploy",
        "readSitlDeployRecord",
        "sitlDeployTick",
    ):
        body = _function_body(script, function_name)
        assert "ERROR_HELP" not in body, function_name

    # And no storage key: the four `automationai.` names are unchanged.
    keys = set(re.findall(r'"(automationai\.[a-z-]+)"', script))
    assert len(keys) == 4, sorted(keys)
    for function_name in ("startSitlDeploy", "cancelSitlDeploy"):
        assert "remember(" not in _function_body(script, function_name)


def test_the_poller_runs_the_deploy_stop_hook_on_every_exit():
    """**`P16M6-01`, with `P16M7-04` confirming its page half.**

    `pollJob` ends a journey on three paths and ran a journey hook on only one
    of them. The fatal 401/404 refusal and the `POLL_MAX_ERRORS` give-up each
    called `releaseButton` and returned without ever reaching `renderJob`,
    where `onProgress` is invoked -- so the deploy's Stop control survived
    those exits with its job id still set, and a press then posted a cancel
    that no poller was following. Five consecutive unreachable polls is a
    backend restart mid-run, which is the ordinary way to reach it.

    The hook's own contract already claimed the opposite in prose: it is
    reached on every tick "so a journey can also use it to retire a control the
    moment its job stops", and `DEPLOY_JOB` declares it for exactly that.
    The claim was true on one exit out of three.
    """
    script = _script_text()

    # The hook dispatches to the descriptor, and a journey without one is
    # unaffected -- the same optional shape `onProgress` has.
    hook = _code_only(_function_body(script, "stopJourney"))
    assert "journey.onStopped" in hook, (
        "stopJourney does not consult the descriptor, so no journey can "
        "retire anything from it"
    )

    poll = _code_only(_function_body(script, "pollJob"))

    # EVERY exit, not two of three: the terminal one as well, so the invariant
    # is one sentence rather than a list of cases.
    assert poll.count("stopJourney(journey)") == 3, (
        "pollJob has three exits -- the terminal state, the fatal refusal and "
        "the give-up -- and the stop hook does not run on all three"
    )

    # The two ERROR exits reach it BEFORE returning. This is the half that was
    # missing; asserting the count alone would pass on three calls in the
    # success arm.
    catch = poll[poll.index(".catch("):]
    assert catch.count("stopJourney(journey)") == 2, (
        "pollJob's error arm does not run the stop hook on both of its exits"
    )
    for arm in ("error.fatal", "consecutiveErrors + 1 >= POLL_MAX_ERRORS"):
        start = catch.index(arm)
        end = catch.index("return;", start)
        assert "stopJourney(journey)" in catch[start:end], (
            f"pollJob's {arm} exit returns without running the stop hook, so "
            "a dead poll leaves the deploy Stop on screen"
        )

    # The deploy declares the hook, and it lands on the SAME reset the tick
    # uses -- one place, so the two cannot drift apart.
    opening = re.search(r"var DEPLOY_JOB\s*=\s*\{", script)
    assert opening, "app.js declares no DEPLOY_JOB"
    body = _code_only(_balanced(script, opening.end()))
    assert "onStopped:" in body, (
        "DEPLOY_JOB declares no stop hook, so pollJob's exits have nothing "
        "to run for it"
    )
    assert "stopSitlDeployControls()" in body

    stop = _code_only(_function_body(script, "stopSitlDeployControls"))
    assert "showSitlDeployCancel(false)" in stop, (
        "the stop reset does not retire the Stop control"
    )



def test_a_tick_never_re_enables_a_deploy_stop_the_press_disabled():
    """**`P16M7-07`.** A tick must not undo the press.

    `showSitlDeployCancel(true)` set `button.disabled = false` unconditionally and every
    non-terminal tick calls it, so the disable the press had just set was
    undone about a second later: while the cancel was in flight the control
    read pressable again and a second press posted a second cancel. Both
    answers -- `ok` and 409 -- are silent, so the cost is a control that
    misstates its own state for the whole window between the press and the
    next checkpoint.

    The disable is restored deliberately by the cancel's refusal arm, which
    clears the flag first; that is the only path that should re-enable it.
    """
    script = _script_text()

    show = _code_only(_function_body(script, "showSitlDeployCancel"))
    assert "sitlDeployStopping" in show, (
        "showSitlDeployCancel re-enables the button without consulting the stopping "
        "flag, so the next tick undoes the disable the press set"
    )
    assert re.search(r"if \(on && !sitlDeployStopping\)", show), show

    # The press is what sets the flag and the disable together.
    press = _code_only(_function_body(script, "cancelSitlDeploy"))
    assert "button.disabled = true;" in press
    assert "sitlDeployStopping = true;" in press

    # ... and the refusal arm is what restores both, in that order.
    assert "sitlDeployStopping = false;" in press
    assert "button.disabled = false;" in press



def test_the_deploy_record_reader_tells_its_three_404s_apart_by_code():
    """**`P16M7-02`.** Three distinguishable answers, three sentences.

    `GET /sitl/deploy/{job_id}/result` answers 404 for three different things
    -- no such deploy job, no record written yet, and a record on disk that
    cannot be read -- and separates them BY CODE, which is `0032` decision 1's
    rule and the route's own docstring. The page tested the STATUS instead and
    returned on all three, so a succeeded deploy whose record was broken drew
    no record, wrote no sentence and never got its "Deployed" line. The cases
    reader and the replay reader already do this correctly; this is their
    shape, not a new one.

    Read through `_code_only` because the comment this block added to the same
    function quotes the old status test verbatim to explain why it went.
    """
    script = _script_text()
    body = _code_only(_function_body(script, "readSitlDeployRecord"))

    assert "result.status === 404" not in body, (
        "the reader still branches on the status, so the two 404s that are "
        "failures are swallowed together with the one that is a state"
    )

    # Two states and one failure. The page's literals are pinned to the
    # BACKEND's constants, so a rename in the route that missed this file
    # cannot leave the reader matching nothing.
    from backend.app.routes.sitl import (
        ERR_SITL_DEPLOY_JOB_NOT_FOUND,
        ERR_SITL_DEPLOY_RESULT_NOT_READY,
        ERR_SITL_DEPLOY_RESULT_UNREADABLE,
    )

    assert f'code === "{ERR_SITL_DEPLOY_RESULT_NOT_READY}"' in body
    assert f'code === "{ERR_SITL_DEPLOY_JOB_NOT_FOUND}"' in body

    # The unreadable record is the FALL-THROUGH and is deliberately not matched
    # by name: anything this address grows that the page has not been taught
    # then lands in the error box, which is the safe direction. Matching it by
    # name would put a fourth code back into silence.
    assert ERR_SITL_DEPLOY_RESULT_UNREADABLE not in body, (
        "the unreadable record is matched by name, so a code added to this "
        "route later would be swallowed instead of shown"
    )

    # Three sentences for three codes.
    assert "no record has been written for it yet" in body
    assert "This deploy is no longer on record" in body
    assert "The deploy record could not be read." in body

    # NOT_READY is silent for the MID-FLIGHT read -- the record exists only
    # from the end of staging, so a sentence there would make every ordinary
    # deploy look broken -- and speaks once the deploy is over, which is what
    # `doneText` distinguishes.
    #
    # READ INSIDE THE BRANCH, and that is load-bearing: `if (doneText)` also
    # guards the SUCCESS arm's status line, so asserting it over the whole
    # function passes on the wrong occurrence. `P16R-I`'s mutation drill caught
    # exactly that -- the guard was deleted from this branch and the pin stayed
    # green (M19, first run).
    start = body.index(f'code === "{ERR_SITL_DEPLOY_RESULT_NOT_READY}"')
    branch = body[start : body.index("return;", start)]
    assert "if (doneText)" in branch, (
        "NOT_READY is not held back for the mid-flight read, so the ordinary "
        "opening state draws a sentence"
    )
    assert "no record has been written for it yet" in branch

    # ... and the two that are failures speak unconditionally.
    gone = body.index(f'code === "{ERR_SITL_DEPLOY_JOB_NOT_FOUND}"')
    assert "if (doneText)" not in body[gone : body.index("return;", gone)]

    # The unreadable record is the only one that reaches the error box.
    assert "setJobError(" in body
