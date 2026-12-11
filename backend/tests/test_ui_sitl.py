"""`P16-I`: the pins for section 6 — the simulator setup panel (record `0146`).

What these can and cannot prove, on `test_ui_generate.py:1-18`'s pattern and for
the same reason. There is no JS runner anywhere in this repository and `0018`
constraint 3 forbids adding one, so **no test in this module proves anything the
page's script does at runtime**. Every assertion below is about the *text* of a
committed file or the *bytes* of a served response. A passing run is not a
working panel, and reading it as one is the most likely way this block misleads
a later session; the mutation drill in this block's evidence is what covers the
gap, exactly as `0102` decision 5 recorded for `P13-H`.

Two of these carry real weight and the rest are hygiene.

**`test_save_needs_a_read_before_it_can_send_anything`** is the one that
matters. This block puts the page's first write control on the **Production
Safety Interlock** — the registered-target list `require_simulation_target`
consults before any route may write to a controller. `POST /config/sitl`
replaces that list **whole** (`0132` decision 1), so the plausible page bug is:
the read fails, the editor renders nothing, the engineer presses Save, and an
**empty list** silently revokes every registered target. `0146` decision 3 fixes
the property rather than leaving it to judgement, and this test is where it is
held.

**`test_the_preflight_report_reaches_the_page_whole_and_is_never_an_error_box`**
is the second. `POST /sitl/preflight` answers `200` **whatever it met** — a
target that could not be reached is the report's content, not a refusal of the
request (`routes/sitl.py:717`). A panel that routed a `reachable: false` report
into an error box would hide the one thing the engineer needs: which of the four
steps failed and what to do about it.

Both field censuses below are taken from the Pydantic models themselves rather
than from a hand-written list. A hand-kept list shrinks silently — that is
`test_no_new_view_uses_inner_html`'s known shape and `P16-G`'s AST allowlist's —
and a field the render function never mentions is a field the engineer never
sees, which `0114` finding C already cost this project once.
"""

import re
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.sitl.interlock import AdsTarget
from backend.app.sitl.preflight import SitlPreflightReport, SitlPreflightStep

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
UI_DIR = REPO_ROOT / "backend" / "app" / "ui"
APP_JS = UI_DIR / "app.js"

#: The ids this block's code reaches for. Anything the script names and the page
#: does not serve is a write into nothing, and no other gate here would see it.
SITL_ELEMENT = re.compile(r'\bel\("(sitl-[a-z-]+)"\)')


def _script_text() -> str:
    return APP_JS.read_text(encoding="utf-8")


def _served_page() -> str:
    return client.get("/ui").text


def _balanced(script: str, start: int) -> str:
    """The text from `start` to the brace that closes the one before it.

    `test_ui_generate.py`'s helper, copied rather than shared for the reason
    `test_ui_apply.py` and `test_ui_ingest_findings.py` each carry their own
    copy: `conftest.py` is not the home of a text-scanning helper that only the
    UI modules use. Brace-matched rather than regex-terminated, and the scanner
    skips string literals, because a sentence is free to contain a brace.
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


def _section_six(served: str) -> str:
    start = served.find('<section id="simulate">')
    assert start != -1, "the page serves no section 6"
    end = served.find("</section>", start)
    assert end != -1, "section 6 is not closed"
    return served[start:end]


def _prose(raw: str) -> str:
    """Whitespace-normalised, because the markup is line-wrapped in the file."""
    return " ".join(raw.split())


# ---------------------------------------------------------------------------
# E1 -- the sixth section
# ---------------------------------------------------------------------------


def test_the_sixth_section_is_served_and_nothing_above_it_moved():
    """**E1**, and `0146` decision 2 — the reversal, drawn.

    `0101` decision 7's convention is *a new pane goes inside an existing step
    and nothing is renumbered*, and its argument was **entirely about order**: a
    pane acted on before the step it sits after teaches the journey backwards.
    Running an applied change against a simulator is genuinely **later** than
    reviewing and applying it, so the same reasoning that produced the
    convention produces this exception. `0146` decision 2 owns it; the sibling
    assertion in `test_ui_generate.py` carries the same reversal, and standing
    obligation 3 of that record is that neither is renamed back without arguing
    against it.

    *Nothing is renumbered* is asserted as a property, not assumed: the five
    existing ids are checked in their existing order and the sixth is checked to
    be last.
    """
    served = _served_page()

    assert re.findall(r'<section id="([a-z]+)">', served) == [
        "connect",
        "workspace",
        "browse",
        "generate",
        "review",
        "simulate",
    ]

    section = _section_six(served)
    assert "<h2>6 &mdash; Run it against a simulator</h2>" in section, (
        "the sixth section does not read as step 6"
    )

    # An intro that says what the step is for, and specifically what a
    # simulation target IS -- the term every control below it uses.
    intro = _prose(section[: section.find("<details")])
    assert "simulation target" in intro, intro
    assert "refuses to touch any controller that is not on the list" in intro

    # The panel is a collapsed <details>, on #provider-panel's and
    # #verification-settings' precedent: it is set once and then not looked at.
    panel = section.find('<details id="sitl-targets">')
    assert panel != -1, "the registered-target panel is not inside section 6"
    element = section[panel : section.find(">", panel) + 1]
    assert " open" not in element, element


# ---------------------------------------------------------------------------
# E2 -- what is registered, and the empty case
# ---------------------------------------------------------------------------


def test_the_panel_renders_the_list_and_an_empty_one_says_what_empty_means():
    """**E2**. Every field of every entry, and the default-deny sentence.

    The field list is `AdsTarget.model_fields` rather than a tuple written here.
    A hand-kept list is invisible to the thing it is meant to watch — a fifth
    field added to the entry would join the wire, join the store and never reach
    the screen, with every test in this repository still green. That is
    `0114` finding C's shape exactly.

    The empty case is the half that is easy to get wrong. An empty allowlist is
    the **ordinary** state of a fresh install *and* the fail-closed answer to a
    bad read, and `read_sitl_config` deliberately does not tell the two apart.
    Drawing either as an error would make every first run look broken, so the
    panel says what empty **means** instead: nothing is registered, so nothing
    can be written to.
    """
    script = _script_text()
    served = _served_page()
    body = _function_body(script, "renderSitlRegistered")

    for field in AdsTarget.model_fields:
        assert re.search(rf"\.{field}\b", body), (
            f"renderSitlRegistered never mentions AdsTarget.{field}, so an "
            "engineer never sees it"
        )

    # Text nodes, never markup. An id is a string an engineer typed and the rest
    # came back off disk; there is no sanitiser on this page (`0043`).
    assert body.count("textNode(") >= len(AdsTarget.model_fields), body
    assert "innerHTML" not in body

    # Both directions of the empty case, in the script and in the markup.
    assert "targets.length === 0" in body and "targets.length !== 0" in body, (
        "the panel does not switch between the table and the sentence"
    )
    sentence = _prose(_section_six(served))
    assert "Nothing is registered, so nothing can be written to." in sentence
    assert 'id="sitl-registered-empty"' in served
    assert 'id="sitl-registered-body"' in served


# ---------------------------------------------------------------------------
# E3 -- the second deliberate act
# ---------------------------------------------------------------------------


def test_a_confirmed_save_names_what_changes_and_cancelling_sends_nothing():
    """**E3**, and `0146` decision 3's two-step.

    The list is replaced **whole** (`0132` decision 1), so a row the engineer
    deleted is simply **absent** from the body rather than flagged, and the
    confirmation is the only place that says so in words. It names what changes
    **by id**, against the list the backend last confirmed.

    **A third list is asserted here and `0146` decision 3 names only two.** It is
    added under master plan §6.4 as a strict addition to the floor that record
    set: an entry whose id stays while its address moves is neither an addition
    nor a removal, and re-pointing a registered name at a **plant PLC** is
    precisely the direction `0132` names as the dangerous one. It weakens
    nothing, adds no contract and is reversible. This assertion is the pin §6.4
    requires to be named.

    Cancelling is pinned through `pendingSitlTargets` rather than through the
    inline handler: the property that matters is that the array the panel showed
    is **dropped**, so the one function that sends has nothing left to send.
    """
    script = _script_text()
    served = _served_page()
    confirm = _function_body(script, "showSitlConfirm")

    for list_id in ("sitl-confirm-added", "sitl-confirm-removed", "sitl-confirm-changed"):
        assert f'"{list_id}"' in confirm, f"{list_id} is never filled"
        assert f'id="{list_id}"' in served, f"{list_id} is not served"

    # By id, and against what the backend confirmed -- not against the editor's
    # own previous contents, which nothing has verified.
    assert "sitlRegistered" in confirm
    assert "readSitlEditor()" in confirm

    # The body is built from what is on screen; a deleted row is absent from it.
    reader = _function_body(script, "readSitlEditor")
    assert "getElementsByTagName" in reader, reader
    assert "sitl-editor-body" in reader

    # Only the confirmed path sends, and it sends what was SHOWN.
    confirmed = _function_body(script, "sitlSaveConfirmed")
    assert "pendingSitlTargets" in confirmed
    assert "postSitlTargets(targets)" in confirmed
    assert confirmed.index("hideSitlConfirm()") < confirmed.index("postSitlTargets"), (
        "the confirmation outlives the request it authorised"
    )

    # Cancelling drops the pending list, so nothing can be sent afterwards.
    hide = _function_body(script, "hideSitlConfirm")
    assert "pendingSitlTargets = null" in hide
    assert "postJson" not in hide and "postSitlTargets" not in hide
    assert 'el("sitl-confirm-no")' in script, "the cancel control is not wired"

    # And the panel is hidden in the served bytes: a confirmation visible before
    # Save is pressed is not a second deliberate act.
    assert '<div id="sitl-confirm" hidden>' in served


# ---------------------------------------------------------------------------
# E4 -- THE SAFETY PROPERTY
# ---------------------------------------------------------------------------


def test_save_needs_a_read_before_it_can_send_anything():
    """**E4**, `0146` decision 3's second half. The one that matters.

    `POST /config/sitl` replaces the registered list **whole**. So a page that
    rendered nothing because its read failed, and then saved what was on screen,
    would post an **empty list** and silently revoke every registered target.
    That direction is fail-safe in the sense `0146` decision 3 argues — it denies
    writes rather than permitting them — but it is still an interlock change
    nobody asked for, and *"the page quietly forgot your targets"* is not a
    failure an engineer would attribute to the right cause.

    **The guard is asserted inside the function that sends, not on the button.**
    A `disabled` attribute is a display property: it can be cleared from a
    console, and a later refactor that enables the button early would re-open
    exactly this hole with every other assertion in this module still green.
    `sitlRegistered` is `null` until a read succeeds — which is also what holds
    *"the list is empty"* and *"we do not know what the list is"* apart, since an
    empty allowlist is a legitimate value.

    All three ways a read can fail to populate the editor are pinned: it was
    refused, it could not be reached, or it never ran because no token was
    pasted.
    """
    script = _script_text()
    served = _served_page()

    # 1. It starts inert in the served bytes: a read has never run.
    assert '<button id="sitl-save" type="button" disabled>' in served

    # 2. The guard is in the one place that sends, and it is the FIRST thing
    #    there -- before the token check, before the fetch.
    sender = _function_body(script, "postSitlTargets")
    assert "sitlRegistered === null" in sender, (
        "the only function that writes the interlock does not check that the "
        "list was ever read"
    )
    assert sender.index("sitlRegistered === null") < sender.index("postJson"), (
        "the send is reachable before the guard"
    )
    assert "Nothing has been sent." in sender, (
        "a refused save does not say that nothing was sent"
    )

    # 3. And on the way in, so the confirmation cannot even be opened.
    assert "sitlRegistered === null" in _function_body(script, "showSitlConfirm")

    # 4. A read that failed puts it back, and disables the button with it.
    forget = _function_body(script, "forgetSitlConfig")
    assert "sitlRegistered = null" in forget
    assert "disabled = true" in forget

    loader = _function_body(script, "loadSitlTargets")
    assert loader.count("forgetSitlConfig()") == 3, (
        "a refused read, an unreachable backend and a missing token must all "
        "leave Save inert; one of the three does not"
    )

    # 5. Only a successful read enables it, and only from the response body.
    render = _function_body(script, "renderSitlConfig")
    assert "sitlRegistered = targets" in render
    assert "disabled = false" in render
    assert "disabled = false" not in loader, (
        "the loader enables Save somewhere other than on a successful render"
    )


# ---------------------------------------------------------------------------
# E5 -- prefills are markup, not constants
# ---------------------------------------------------------------------------


def test_the_port_and_host_prefills_are_markup_and_never_page_constants():
    """**E5**, and `0132` / `0133` / `0136` decision 3's distinction.

    A **prefilled** value the engineer leaves alone is a value the engineer
    accepted. A **defaulted** value is one nobody chose, and a safety list holds
    nothing nobody chose. `AdsTarget.port` and `AdsTarget.host` are both required
    with no default and a body missing either is a `422`, so the contract carries
    no number the list fills in for you.

    The teeth here are the **negative** half. Both values appear in the served
    markup as form values and **neither appears anywhere in `app.js`** — not as a
    constant, not in a fallback, and not in a comment, because a number written
    into prose beside the code that uses it is the same constant in two places
    with no gate between them. `add` therefore copies the boxes verbatim and
    clears only the two fields that name one target, since restoring the other
    two would need a copy of them here.
    """
    script = _script_text()
    served = _served_page()

    assert 'id="sitl-new-port"' in served and 'value="851"' in served
    assert 'id="sitl-new-host"' in served and 'value="127.0.0.1"' in served

    assert "851" not in script, "app.js holds a copy of the ADS port prefill"
    assert "127.0.0.1" not in script, "app.js holds a copy of the host prefill"

    # Verbatim: what is typed is what is posted. A cleared box is posted
    # cleared and refused as a 422, never silently refilled.
    adder = _function_body(script, "addSitlTarget")
    for field in ("sitl-new-id", "sitl-new-ams", "sitl-new-port", "sitl-new-host"):
        assert f'sitlText("{field}")' in adder, field

    port = _function_body(script, "sitlPort")
    assert "Number(raw)" in port and "raw" in port, port
    assert "null" not in port, (
        "a cleared port is sent as a value this page invented rather than as "
        "what is on screen"
    )


# ---------------------------------------------------------------------------
# E6 -- the report, whatever it says
# ---------------------------------------------------------------------------


def test_the_preflight_report_reaches_the_page_whole_and_is_never_an_error_box():
    """**E6**, and `0146` decision 5's trap.

    `POST /sitl/preflight` answers `200` **whatever it met**: *a target that
    could not be reached is the report's content, not a refusal of the request*
    (`routes/sitl.py:717`). `reachable`, `ok` and `guidance` are **fields**. Its
    only `400`s are the interlock guard's two, and both already have a sentence
    in `ERROR_HELP` — this block coins no code.

    The routing property is asserted the strong way round: `startSitlPreflight`
    **never mentions `reachable` at all**. It cannot branch on a field it does
    not read, so a report can only reach the error box by way of an HTTP refusal,
    which is the whole rule. Asserting the branch instead would pass just as
    happily for a page that read the field and then ignored it in one of two
    places.

    Both field censuses come from the models. A field the render function never
    mentions is a field the engineer never sees, and the report exists precisely
    to say *which of the four steps failed*.
    """
    script = _script_text()
    report = _function_body(script, "renderSitlReport")

    for field in SitlPreflightReport.model_fields:
        assert re.search(rf"\.{field}\b", report), (
            f"renderSitlReport never mentions SitlPreflightReport.{field}"
        )
    for field in SitlPreflightStep.model_fields:
        assert re.search(rf"\bstep\.{field}\b", report), (
            f"renderSitlReport never mentions SitlPreflightStep.{field}"
        )
    assert "innerHTML" not in report

    caller = _function_body(script, "startSitlPreflight")
    assert "SITL_PREFLIGHT_URL" in caller
    assert "{ target_id: targetId }" in caller, (
        "the body is not the one field the route declares"
    )
    assert "reachable" not in caller, (
        "the connection test reads `reachable` on the way in; a report can "
        "then be routed into the error box, which hides which step failed"
    )
    assert "renderSitlReport(result.payload)" in caller
    assert "refusalMessage(result" in caller, (
        "the guard's two refusals do not reach the ERROR_HELP sentences"
    )

    # The steps table is built from what came BACK. A step after a failure is
    # absent from the report, and drawing a row for it would invent an outcome
    # for something that never ran.
    assert "report.steps || []" in report


# ---------------------------------------------------------------------------
# Hygiene -- the pins that hold the file's one consistency
# ---------------------------------------------------------------------------


def test_the_page_script_is_still_es5_after_this_block():
    """**E10**, and `F10` — a house style held by nothing but convention.

    Pre-flight runs **no JavaScript linter**: its gates are the .NET SDK band,
    the venv, the interpreter, the hashed deps, ruff, mypy, pytest, .NET format,
    .NET build, .NET tests and the close-tooling tests. So a block that wrote one
    arrow function would pass every gate in this repository and break the one
    consistency `app.js` has kept for fourteen blocks.

    The counts are asserted here in Python rather than through a shell, on
    `test_ui_generate.py`'s module-docstring reasoning: PowerShell 5.1 mangles an
    embedded double quote in a native command's argument and returns a silent
    zero, which is byte-identical to the passing result. The `var` count is the
    non-vacuity guard — zero of everything also passes an empty file.
    """
    script = _script_text()

    assert not re.findall(r"^\s*(?:const|let)\s", script, re.M), (
        "app.js is pure ES5 and has gained a const or a let"
    )
    assert "=>" not in script, "app.js is pure ES5 and has gained an arrow function"
    assert len(re.findall(r"^\s*var\s", script, re.M)) > 300, (
        "the pin must not be vacuous: app.js declares almost no var"
    )

    # Pure ASCII, which the file's own header claims and which matters because
    # it is served as application/javascript with NO charset parameter, so its
    # bytes are decoded by the browser's fallback rules. Checkout-independent:
    # a CR is below 128 either way, so this asserts nothing about line endings
    # (`DEF-65` -- a test may not assert what a checkout does to a file).
    raw = APP_JS.read_bytes()
    assert not [byte for byte in raw if byte > 127], "app.js is no longer ASCII"


def test_every_element_the_setup_panel_names_is_actually_served():
    """A write into an id the page does not serve is a silent no-op.

    `test_each_of_the_nine_journeys_names_elements_the_page_actually_serves`
    cannot cover any of these: it walks the `*_JOB` descriptors, and this block
    adds none — the pre-flight is synchronous. So the same failure it guards
    against is unguarded for every element here unless it is pinned separately,
    which is the reason `test_the_context_accounting_element_is_referenced_and
    _served` exists one block-family over.
    """
    script = _script_text()
    served = _served_page()

    ids = sorted(set(SITL_ELEMENT.findall(script)))
    assert len(ids) >= 12, f"the pin must not be vacuous: found {ids}"
    for element in ids:
        assert re.search(rf'\bid="{re.escape(element)}"', served), (
            f"app.js writes to #{element}, which the page does not serve"
        )


def test_the_setup_panel_opens_no_route_coins_no_code_and_adds_no_journey():
    """**E8's half that lives here**, asserted rather than assumed.

    *"We did not touch it"* and *"it still holds"* are different claims
    (`0146` decision 5). The two addresses this block calls were already served
    and behind the token; the pre-flight is **synchronous**, so no journey
    descriptor is added and `pollJob` is untouched; and no `ERR_` key joins
    `ERROR_HELP`, because the ten sentences the guard and the pre-flight need
    have been in place since `P16-B` and `P16-D`.

    The exact-set pins for the journeys, the census and the storage keys live in
    `test_ui_generate.py` and were **run unchanged** by `P16-I`'s evidence.
    What is asserted here is the narrower fact those three cannot state: that
    this block's own code is the reason they did not move.

    **Amended at `P16-I2`, and it is the sibling row that moved, not this
    panel** (`0151` decision 5, item 3). `P16-I2` draws the deploy control
    below this panel and adds the page's sixth journey descriptor, so the
    journeys pin in `test_ui_generate.py` legitimately went from five to six.
    The line here that happened to count the same thing did **not** get bumped
    with it -- see the comment on it below for why a bump would have deleted
    this test's claim while leaving it green. Everything else here is
    untouched, and every sentence above is still true of the setup panel: it
    still opens no route, coins no code, and follows no job.
    """
    script = _script_text()

    assert 'var CONFIG_SITL_URL = "/config/sitl";' in script
    assert 'var SITL_PREFLIGHT_URL = "/sitl/preflight";' in script

    declared = set(app.openapi()["paths"])
    for url in ("/config/sitl", "/sitl/preflight"):
        assert url in declared, f"{url} is not a declared route"

    # NO JOURNEY IS THIS PANEL'S -- amended at `P16-I2`, and the shape of the
    # amendment is `0151` decision 5 item 3.
    #
    # This line used to read `... == 5`: a GLOBAL count of journey descriptors,
    # asserted inside a test whose name is about the SETUP PANEL. `P16-I2` adds
    # the sixth descriptor and falsifies the number -- and bumping it to six
    # would have been the wrong repair, because the enclosing name stays true
    # and a number that merely tracks the page's total says nothing whatever
    # about this panel. The claim would have been deleted while the test went
    # on passing, which is the failure mode this repository calls weakening.
    #
    # What replaces it asserts the panel's own subject directly: not one of
    # this panel's elements is claimed by any journey descriptor. The exact-set
    # count lives in `test_ui_generate.py`, where the name is about journeys
    # and the number belongs.
    #
    # The panel's elements are DERIVED, not hand-listed: `P16-I2` namespaced
    # the deploy control's ids under `sitl-deploy-`, so everything else the
    # script reaches for by a `sitl-` literal is this panel's. A hand-written
    # tuple would shrink silently, which is the hole `test_no_new_view_uses_
    # inner_html` documents one file over.
    #
    # **The exclusion grows at `P16-I3`, exactly as `P16-I2` taught it to**
    # (this block's `E10`, `F4`). Two more namespaces join it: `sitl-cases-`
    # for the cases pane and `sitl-run-` for the run and its results, both of
    # which DO belong to journeys and would otherwise trip an assertion whose
    # whole subject is that this panel's elements do not. The vacuity floor
    # below is checked against the REDUCED set for that reason -- 22 elements
    # survive the three exclusions, so it is not near it.
    #
    # This derivation is why `F4` calls it the pin the count sweep almost
    # missed: it holds an exact claim with **no integer in it**, so a search
    # for moved counts passes straight over it. `0153` standing obligation 2
    # names a second shape of the same blind spot.
    #
    # **The exclusion grows a third time at `P16-I4`, and WHICH prefix joins it
    # is the decision** (`0155` decisions 3 and 4, pin 7). That row draws two
    # things into section 6: the telemetry import, which is a journey, and the
    # registered-folder editor, which is not. `sitl-replay` joins this list
    # because the import journey's elements ARE journey-claimed and would
    # otherwise trip the assertion below. `sitl-roots` deliberately does NOT,
    # so the folder editor joins the derived set and is covered by the same
    # assertion that covers the interlock editor.
    #
    # Getting that the other way round would have been the quiet failure: a
    # shared prefix would have excluded the folder editor too, and this pin
    # would have gone on passing while covering LESS than it did before, which
    # is what this repository calls weakening. `0155` standing obligation 2 is
    # what a later row wanting to rename either prefix has to argue against.
    claimed_by_journeys = set(
        re.findall(
            r'\b(?:statusId|errorId|trackId|barId|buttonId)\s*:\s*"([^"]+)"',
            script,
        )
    )
    assert claimed_by_journeys, "no journey descriptor names any element"

    panel_elements = {
        element
        for element in SITL_ELEMENT.findall(script)
        if not element.startswith("sitl-deploy")
        and not element.startswith("sitl-cases")
        and not element.startswith("sitl-run")
        and not element.startswith("sitl-replay")
    }
    assert len(panel_elements) >= 12, (
        f"the pin must not be vacuous: found {sorted(panel_elements)}"
    )
    for element in sorted(panel_elements):
        assert element not in claimed_by_journeys, (
            f"#{element} is a setup-panel element and a journey descriptor has "
            "claimed it. The pre-flight is synchronous and this panel follows "
            "no job; a journey here would put its status, error and progress "
            "through `pollJob` and `releaseButton` and this test would be "
            "asserting the opposite of its own name"
        )

    # And no journey helper is reached from this block's code, which is what
    # would make one necessary.
    for name in ("loadSitlTargets", "postSitlTargets", "startSitlPreflight"):
        body = _function_body(script, name)
        for helper in ("setStatus(", "setJobError(", "setProgress(", "pollJob("):
            assert helper not in body, f"{name} calls {helper}"

    # The transport is written by the page and never typed, and it is the one
    # member `AdsTarget` declares. Asserted against the model so a second
    # transport at 5.0.0 fails here rather than being silently mislabelled.
    literal = re.search(r'var SITL_TRANSPORT = "([a-z_]+)";', script)
    assert literal, "app.js declares no transport literal"
    assert literal.group(1) in AdsTarget.model_fields["transport"].annotation.__args__


def test_the_setup_panel_cannot_render_as_an_empty_box():
    """The trap `P14-F2` recorded and `0111` decision 4 named.

    `index.html` hides boxed error elements through three explicit id selector
    lists. An element added to the markup and omitted from them has **no**
    `display: none` rule at all and renders as an empty bordered box on every
    page load, forever — and no test here can see it, because there is no
    renderer (`0018` constraint 3).

    Nothing in this block is a journey, so no id reaches `showBox` and nothing
    toggles `.shown`. All four paragraphs follow `#provider-error`'s plain
    `textContent` idiom, which means they must be **absent** from those lists and
    **present** in the stylesheet under their own rules. Absence alone would pass
    for an element with no styling whatsoever, which is why both directions are
    asserted in one test — a one-sided version is worth nothing.
    """
    served = _served_page()
    script = _script_text()

    lists = []
    for match in re.finditer(r"^\s*#browse-error", served, re.M):
        start = match.start()
        end = served.find("}", start)
        assert end != -1, "an unterminated CSS rule follows #browse-error"
        lists.append(served[start : end + 1])
    assert len(lists) == 3, f"expected three boxed-error lists, found {len(lists)}"

    for element_id in (
        "sitl-status",
        "sitl-error",
        "sitl-preflight-status",
        "sitl-preflight-error",
    ):
        for selector_list in lists:
            assert f"#{element_id}" not in selector_list, (
                f"#{element_id} joined a boxed-error list. It must follow "
                "#provider-error's plain-textContent idiom instead"
            )

    for rule in (
        "#sitl-targets {",
        "#sitl-targets > summary {",
        "#sitl-status, #sitl-preflight-status {",
        "#sitl-error {",
        "#sitl-preflight-error {",
        "#sitl-report {",
    ):
        assert rule in served, f"the panel has no {rule!r} rule of its own"

    for setter in (
        "setSitlStatus",
        "setSitlError",
        "setSitlPreflightStatus",
        "setSitlPreflightError",
    ):
        body = _function_body(script, setter)
        assert "node.textContent = text;" in body, setter
        assert "shown" not in body, setter

    # And the two error rules are kept apart from each other on purpose: one
    # selector naming both would be counted as a FOURTH shared boxed-error rule
    # by `test_every_journey_error_box_joins_all_three_boxed_error_rules`, which
    # asserts there are exactly three.
    assert "#sitl-error, #sitl-preflight-error" not in served
