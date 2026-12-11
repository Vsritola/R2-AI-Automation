"""`P16-I4`: the pins for the telemetry-replay import panel and the folder editor.

What these can and cannot prove, on `test_ui_sitl_cases.py:1-11`'s pattern and for
the same reason. There is no JS runner anywhere in this repository and `0018`
constraint 3 forbids adding one, so **no test in this module proves anything the
page's script does at runtime**. Every assertion below is about the *text* of a
committed file or the *bytes* of a served response. A passing run is not a working
panel, and reading it as one is the most likely way this block misleads a later
session; the mutation drill in `docs/verification/evidence/
v2-p16i4-replay-import-panel.txt` is what covers the gap.

**Three of these carry real weight and the rest are hygiene. Two of the three are
safety-critical** under `run-block` section 5, and neither was decided by this
block: `0152` decisions 5 and 3 are the records that authorise them.

**`test_the_roots_save_is_inert_until_a_read_has_succeeded`** is the first, and it
guards a **path guard**. `POST /config/replay` replaces the registered-folder list
whole, so the plausible page bug is specific and it fails in the destructive
direction: a page that renders nothing because its read failed and then saves what is
on screen posts an empty list and **silently un-registers every folder** -- a
person's deliberate list destroyed by a page. The guard is inside the sender and not
only on the button's `disabled` attribute, because a `disabled` attribute is a
display property and can be cleared from a console. `0152` decision 5.

**`test_promote_inert_until_every_mapping_reads_confirmed`** is the second, and it is
the page half of a promise **the backend now holds too** (`0167`, `P16R-E`): the route
writes `model` onto every proposal the model makes, so `confirmed` can only name a
column a person sent on the request -- and the page still reads its OWN record of that
request rather than the payload's word, because a page property should not depend on
the payload for the one fact the page already holds. Until `P16R-E` the backend
enforced nothing about `how` and a reply could write the word (`P16M7-01`). If the
page rendered the table and promoted anyway, a model's guess about which CSV column is
which PLC variable could reach a set that drives a real controller, and `0149`
decision 2's central sentence would be a claim nothing in the product holds up --
which is the state the product was in until this block. `0152` decision 3.

**`test_the_typed_path_box_is_the_only_input_and_the_page_does_not_gate_on_it`** is
the third, and it asserts an **absence** in both directions. The page must take a
typed absolute path, because `log_path` is absolute and no browser can produce one
(`0152` decision 6); and it must NOT pre-check that path against the registered
folders it renders beside the box, because `resolve_replay_log` reads the list fresh
on every call and refuses default-deny, and a page that checked too would be a second
guard able to disagree with the first. The page shows; it does not gate.
"""

import re
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.routes.sitl import SitlReplayRequest
from backend.app.sitl.cases import CASE_ID_FORMAT, SITL_CASES_SOURCE_PREFIX
from backend.app.sitl.replay import REPLAY_SOURCE_PREFIX, ReplayMapping, SitlReplayResult
from backend.app.sitl.replay_store import ReplayConfigRequest, ReplayConfigView

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
UI_DIR = REPO_ROOT / "backend" / "app" / "ui"
APP_JS = UI_DIR / "app.js"
BACKEND_APP = REPO_ROOT / "backend" / "app"

#: `test_ui_generate.py`'s census patterns, copied rather than shared for the
#: reason every UI module carries its own copies of its scanners: `conftest.py`
#: is not the home of a text helper only these files use.
CODE_LITERAL = re.compile(r'"(ERR_[A-Z_]+)"')
TABLE_KEY = re.compile(r'"(ERR_[A-Z_]+)"\s*:')

#: The renderers that draw one import's answer, named together so the field
#: census can look in all of them. A field drawn inside a helper is drawn, and
#: requiring every one to appear in a single top-level body would force the view
#: into one unreadable function to satisfy a test.
RESULT_RENDERERS = (
    "renderSitlReplayResult",
    "renderSitlReplayWarnings",
    "renderSitlReplayMapping",
    "appendSitlReplayMappingRow",
    "renderSitlReplayUnmapped",
    "renderSitlReplayCases",
)

#: The registered-folder editor, end to end.
ROOTS_FUNCTIONS = (
    "renderSitlRootsConfig",
    "forgetSitlRootsConfig",
    "loadSitlRoots",
    "postSitlRoots",
    "showSitlRootsConfirm",
    "sitlRootsSaveConfirmed",
    "readSitlRootsEditor",
    "addSitlRoot",
)

#: Every element the import journey serves, and every element the folder editor
#: serves. Kept apart because `0155` decision 3 keeps their PREFIXES apart, and
#: the reason is in `test_ui_sitl.py`: `sitl-replay` joins that module's
#: exclusion list and `sitl-roots` must not.
REPLAY_ELEMENTS = (
    "sitl-replay-path",
    "sitl-replay-time-unit",
    "sitl-replay-window-start",
    "sitl-replay-window-end",
    "sitl-replay-import",
    "sitl-replay-cancel",
    "sitl-replay-roots",
    "sitl-replay-progress-track",
    "sitl-replay-progress-bar",
    "sitl-replay-status",
    "sitl-replay-error",
    "sitl-replay-warnings",
    "sitl-replay-mapping",
    "sitl-replay-mapping-body",
    "sitl-replay-mapping-empty",
    "sitl-replay-unmapped",
    "sitl-replay-unmapped-body",
    "sitl-replay-unmapped-empty",
    "sitl-replay-confirm",
    "sitl-replay-promote",
    "sitl-replay-source",
    "sitl-replay-cases",
)

ROOTS_ELEMENTS = (
    "sitl-roots-panel",
    "sitl-roots-load",
    "sitl-roots-save",
    "sitl-roots-status",
    "sitl-roots-error",
    "sitl-roots-registered",
    "sitl-roots-registered-body",
    "sitl-roots-registered-empty",
    "sitl-roots-editor",
    "sitl-roots-editor-body",
    "sitl-roots-editor-empty",
    "sitl-roots-new",
    "sitl-roots-add",
    "sitl-roots-confirm",
    "sitl-roots-confirm-added",
    "sitl-roots-confirm-removed",
    "sitl-roots-confirm-yes",
    "sitl-roots-confirm-no",
)


def _script_text() -> str:
    return APP_JS.read_text(encoding="utf-8")


def _served_page() -> str:
    return client.get("/ui").text


def _balanced(script: str, start: int) -> str:
    """The text from `start` to the brace that closes the one before it.

    `test_ui_sitl_cases.py`'s helper, copied for the reason that one gives.
    Brace-matched rather than regex-terminated, and the scanner skips string
    literals, because a sentence is free to contain a brace.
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


def _code_only(text: str) -> str:
    """`text` with its JavaScript comments removed, string literals intact.

    **Load-bearing, and every module that has needed it learned so from a red
    run.** The censuses below search bodies for tokens that must be ABSENT --
    `type="file"`, `sitlRootsRegistered`, `sitlReplayPanelValues` -- and those
    bodies carry prose *about* those very tokens explaining why the code does
    not use them. A census corrupted by its own document's prose about the
    census is a trap this repository has sprung several times.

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


def _render_text(script: str, names: tuple[str, ...]) -> str:
    return _code_only("\n".join(_function_body(script, name) for name in names))


# ---------------------------------------------------------------------------
# E1, E12 -- where the two panels are served
# ---------------------------------------------------------------------------


def test_the_import_panel_is_served_in_section_six_above_the_cases_pane():
    """**`E1`.** Where each of these two controls sits was decided, not chosen here.

    `0155` decision 3 put the folder editor **inside the collapsed setup panel**
    of section 6, beside the interlock's target editor, and `0152` decision 1 put
    the import panel in section 6 below the deploy and **above the cases pane it
    feeds** -- the promote appends into the editor that pane draws, so an import
    control below it would read backwards.

    Everything is asserted to be inside section 6 rather than merely present on
    the page, because "present somewhere" would pass for markup that landed in
    the wrong section entirely, and section 5 is the one it would most plausibly
    have landed in. That is the mistake `0101` decision 7's convention exists to
    prevent.

    **The two allowlists are kept in two panels**, which mirrors the backend
    keeping them on two paths and in two files. `routes/config.py` says why in
    its own words: `sitl-config.json` holds the allowlist of controllers this
    product may WRITE to, and folding the log folders in as a field would mean an
    engineer editing where fault logs are read from posting a body that also
    decides which PLCs may be written to.
    """
    served = _served_page()
    section = _section_six(served)

    for element_id in REPLAY_ELEMENTS + ROOTS_ELEMENTS:
        assert re.search(rf'\bid="{re.escape(element_id)}"', section), (
            f"#{element_id} is not served inside section 6"
        )

    # The folder editor is inside a collapsed panel; the import is not.
    panel_start = section.find('<details id="sitl-roots-panel">')
    assert panel_start != -1, "the folder editor is not served in a <details>"
    panel_end = section.find("</details>", panel_start)
    assert panel_end != -1, "the folder editor's panel is not closed"
    panel = section[panel_start:panel_end]
    for element_id in ROOTS_ELEMENTS[1:]:
        assert f'id="{element_id}"' in panel, (
            f"#{element_id} is a folder-editor element served outside its panel"
        )

    assert section.find('id="sitl-replay-import"') > panel_end, (
        "the import panel is inside the collapsed folder editor"
    )
    assert section.find('id="sitl-replay-import"') > section.find('id="sitl-deploy"'), (
        "the import panel is served above the deploy control"
    )
    assert section.find('id="sitl-cases-draft"') > section.find(
        'id="sitl-replay-import"'
    ), "the import panel is served below the cases pane it feeds"

    # The sections themselves are unmoved and nothing is renumbered. This block
    # adds no section, because `0146` decision 2 decided the sixth and it is not
    # re-decided here.
    assert re.findall(r'<section id="([a-z]+)">', served) == [
        "connect",
        "workspace",
        "browse",
        "generate",
        "review",
        "simulate",
    ]


def test_every_element_these_two_panels_name_is_actually_served_once():
    """A write into an id the page does not serve is a silent no-op.

    `el(id)` answers `null` for an id that is not there, and the write throws
    deep inside a handler at click time -- which nothing in this repository can
    see, because there is no renderer (`0018` constraint 3). The page-wide
    version of this pin lives in `test_ui_apply.py` and covers both directions;
    this one is the narrower claim that every id **these two panels** name is
    served exactly once, so a duplicate cannot bind a handler to whichever
    element happens to come first.
    """
    script = _script_text()
    served = _served_page()

    named = set(re.findall(r'el\("(sitl-(?:replay|roots)-[a-z-]+)"\)', script))
    assert len(named) >= 20, f"the pin must not be vacuous: found {sorted(named)}"

    for element_id in sorted(named):
        count = len(re.findall(rf'\bid="{re.escape(element_id)}"', served))
        assert count == 1, (
            f"the script writes to #{element_id}, which the page serves {count} "
            "times; exactly one is required"
        )


# ---------------------------------------------------------------------------
# E3 -- the folder editor, SAFETY-CRITICAL (0152 decision 5)
# ---------------------------------------------------------------------------


def test_the_roots_editor_edits_the_whole_list_and_sends_from_one_place():
    """**`E3`'s first half** (`0152` decision 5, SAFETY-CRITICAL).

    `POST /config/replay` replaces the registered list **whole**: there is no
    add-one and no remove-one, so removing a folder is saving the list without
    it, and an empty list is a valid body meaning no log may be imported at all.
    A one-folder Add was offered at the gate and declined precisely because it
    would fake a shape the contract does not have.

    So the editor holds the whole list, the body is built from what is on screen,
    and **exactly one function sends**. Save opens the confirmation and only the
    confirmation's Yes reaches that function -- the same two-step separation the
    apply path and the interlock editor use.

    The confirmation names what is being **added** and **removed** and there is
    no third list: a root is a bare string, so it cannot be re-pointed the way an
    ADS target can, and a "changed" list here would be a heading with nothing
    that could ever go under it.
    """
    script = _script_text()
    served = _served_page()

    # The address, and the body shape the contract declares.
    assert 'var CONFIG_REPLAY_URL = "/config/replay";' in script
    assert "/config/replay" in set(app.openapi()["paths"])
    assert set(ReplayConfigRequest.model_fields) == {"roots"}
    assert set(ReplayConfigView.model_fields) == {"roots"}

    senders = [
        name
        for name in re.findall(r"function\s+([A-Za-z_$][\w$]*)\s*\(", script)
        if "postJson(CONFIG_REPLAY_URL" in _code_only(_function_body(script, name))
    ]
    assert senders == ["postSitlRoots"], (
        f"the folder list is written from {senders}; exactly one function may "
        "post to it, and it is the one the confirmation gates"
    )
    assert "postJson(CONFIG_REPLAY_URL, token, { roots: roots })" in _function_body(
        script, "postSitlRoots"
    ), "the body is not the whole list under the one key the contract declares"

    # Save opens the confirmation; only the confirmation's Yes reaches the sender.
    start_body = _function_body(script, "start")
    for element_id, handler in (
        ("sitl-roots-save", "showSitlRootsConfirm"),
        ("sitl-roots-confirm-yes", "sitlRootsSaveConfirmed"),
        ("sitl-roots-load", "loadSitlRoots"),
        ("sitl-roots-add", "addSitlRoot"),
    ):
        wiring = re.search(
            rf'el\("{element_id}"\);.*?addEventListener\("click", (\w+)\)',
            start_body,
            re.S,
        )
        assert wiring and wiring.group(1) == handler, (
            f"#{element_id} is not wired to {handler}"
        )
    assert "postSitlRoots(" not in _code_only(
        _function_body(script, "showSitlRootsConfirm")
    ), "Save reaches the sender directly, so the confirmation is decoration"

    # Added and removed, and no third list anywhere -- in the script or the page.
    confirm = _code_only(_function_body(script, "showSitlRootsConfirm"))
    assert 'appendSitlChanges("sitl-roots-confirm-added", added)' in confirm
    assert 'appendSitlChanges("sitl-roots-confirm-removed", removed)' in confirm
    assert "sitl-roots-confirm-changed" not in script, (
        "a root is a bare string and cannot be re-pointed; a changed list here "
        "would be a heading nothing could ever go under"
    )
    assert 'id="sitl-roots-confirm-changed"' not in served

    # The editor is read from the DOM, so a row the engineer deleted is simply
    # absent from the body -- absence IS the removal when the post replaces the
    # list whole.
    reader = _code_only(_function_body(script, "readSitlRootsEditor"))
    assert 'el("sitl-roots-editor-body")' in reader
    assert "getElementsByTagName" in reader


def test_the_roots_save_is_inert_until_a_read_has_succeeded():
    """**`E3`'s second half, and the safety property** (`0152` decision 5).

    The plausible page bug is specific and it fails in the destructive
    direction: the post replaces the list whole, so a page that rendered nothing
    because its read failed and then saved what is on screen would post an empty
    list and **silently un-register every folder**. That is a person's deliberate
    list destroyed by a page, and it is why `sitlRootsRegistered` starts as
    `null` rather than as an empty array -- `[]` means *nothing is registered*
    and `null` means *this page does not know*, and only the first may be saved.

    **The guard is inside the sender**, not only on the button's `disabled`
    attribute, for the reason `postSitlTargets` gives about itself one allowlist
    over: a `disabled` attribute is a display property, it can be cleared from a
    console, and a later refactor that re-enabled the button early would silently
    re-open the hole. Both the send and the confirmation carry it, because a rule
    enforced on one of two paths is a rule with a way round it.

    And a read that failed, was refused or never ran returns Save to inert and
    **leaves** it there: all three failure paths of the read call
    `forgetSitlRootsConfig`, which is the assertion that stops a page from
    remembering a list it no longer knows.
    """
    script = _script_text()
    served = _served_page()

    # Inert in the served bytes, before any script runs.
    assert re.search(r'<button id="sitl-roots-save"[^>]*\sdisabled', served), (
        "Save is served enabled, so a page whose read never ran could save"
    )

    # And enabled only by a successful read.
    render = _code_only(_function_body(script, "renderSitlRootsConfig"))
    assert "sitlRootsRegistered = roots;" in render
    assert "save.disabled = false;" in render

    forget = _code_only(_function_body(script, "forgetSitlRootsConfig"))
    assert "sitlRootsRegistered = null;" in forget, (
        "the page forgets by writing an empty list, which is a list it could "
        "then save; null is the state that means it does not know"
    )
    assert "save.disabled = true;" in forget

    # THE GUARD IS IN THE SENDER, and on the confirmation as well.
    for name in ("postSitlRoots", "showSitlRootsConfirm"):
        body = _code_only(_function_body(script, name))
        assert "sitlRootsRegistered === null" in body, (
            f"{name} does not refuse when no read has succeeded; the disabled "
            "attribute is a display property and cannot be the guard"
        )

    sender = _code_only(_function_body(script, "postSitlRoots"))
    guard_at = sender.find("sitlRootsRegistered === null")
    post_at = sender.find("postJson(")
    assert 0 <= guard_at < post_at, (
        "the guard does not run before the send, so it guards nothing"
    )

    # Every failure path of the read returns Save to inert.
    load = _code_only(_function_body(script, "loadSitlRoots"))
    assert load.count("forgetSitlRootsConfig()") == 3, (
        "the read has a failure path that leaves Save enabled: no token, a "
        "refusal and an unreachable backend are three, and all three must "
        "forget what the page thought was registered"
    )


def test_the_roots_editor_cannot_render_as_an_empty_box():
    """The trap `0111` decision 4 named, for this panel's own paragraphs.

    `index.html` hides boxed error elements through three explicit id-selector
    lists. An element added to the markup and omitted from them has **no**
    `display: none` rule at all and renders as an empty bordered box on every
    page load, forever -- and no test here can see it, because there is no
    renderer (`0018` constraint 3).

    This panel is not a journey, so nothing here reaches `showBox` and nothing
    toggles `.shown`. Its two paragraphs follow `#provider-error`'s plain
    `textContent` idiom, which means they must be **absent** from those lists and
    **present** in the stylesheet under their own rules. Absence alone would pass
    for an element with no styling whatsoever, which is why both directions are
    asserted together -- a one-sided version is worth nothing.

    The import journey's own boxes are the opposite case and are pinned the
    opposite way, in `test_ui_generate.py`: `#sitl-replay-error` is
    `REPLAY_JOB.errorId`, so it has no choice of idiom and must join all three.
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

    for element_id in ("sitl-roots-status", "sitl-roots-error"):
        for selector_list in lists:
            assert f"#{element_id}" not in selector_list, (
                f"#{element_id} joined a boxed-error list. It must follow "
                "#provider-error's plain-textContent idiom instead"
            )

    for rule in (
        "#sitl-roots-panel {",
        "#sitl-roots-panel > summary {",
        "#sitl-roots-status {",
        "#sitl-roots-error {",
    ):
        assert rule in served, f"the panel has no {rule!r} rule of its own"

    for setter in ("setSitlRootsStatus", "setSitlRootsError"):
        body = _function_body(script, setter)
        assert "node.textContent = text;" in body, setter
        assert "shown" not in body, setter

    # And the import journey's boxes take the opposite idiom, which is not a
    # choice: the id is a descriptor's, so it reaches setJobError -> showBox.
    assert "#sitl-replay-error" in lists[0]
    assert "#sitl-replay-error.shown" in lists[1]


def test_the_two_prefixes_stay_distinct_so_the_setup_panel_pin_keeps_its_teeth():
    """**`E12`'s mechanical half, and `0155` standing obligation 2.**

    `test_ui_sitl.py` derives the setup panel's element set as every `sitl-`
    element the script reaches for that does **not** begin with a journey's
    prefix, and asserts that not one of them is claimed by a journey descriptor.
    `0155` decision 3 turns on which prefix each of this block's two surfaces
    takes: `sitl-replay` joins that exclusion because the import IS a journey,
    and `sitl-roots` must not, because the folder editor is not one and belongs
    inside the covered set.

    **That obligation says in as many words that the pin passes either way**, so
    a convention is not enough to hold it: a later row could rename either prefix
    and leave that test green while it quietly covered less. This is the wall
    instead, and it reads the exclusion list out of that module rather than
    keeping a copy, so the two cannot drift apart.

    It also asserts the direction `E12` states: the derived set is **larger**
    than the twenty-two measured at this block's `F6`, not smaller. A pin that
    shrinks while staying green is what this repository calls weakening.
    """
    script = _script_text()
    sibling = (Path(__file__).resolve().parent / "test_ui_sitl.py").read_text(
        encoding="utf-8"
    )

    excluded = set(re.findall(r'element\.startswith\("(sitl-[a-z-]+)"\)', sibling))
    assert "sitl-replay" in excluded, (
        "the import journey's prefix is not excluded, so its elements are being "
        "asserted to belong to no journey -- which is the opposite of true"
    )
    assert "sitl-roots" not in excluded, (
        "the folder editor's prefix joined the exclusion list, so the setup "
        "panel pin now passes while covering less than it did before"
    )

    reached = set(re.findall(r'el\("(sitl-[a-z-]+)"\)', script))
    panel = {
        element
        for element in reached
        if not any(element.startswith(prefix) for prefix in excluded)
    }
    assert len(panel) > 22, (
        f"the derived setup-panel set is {len(panel)}, which is not larger than "
        "the 22 measured before this block; it must grow, not shrink"
    )

    for element_id in ROOTS_ELEMENTS:
        if element_id in reached:
            assert element_id in panel, (
                f"#{element_id} is a folder-editor element the setup panel pin "
                "no longer covers"
            )
    for element_id in REPLAY_ELEMENTS:
        if element_id in reached:
            assert element_id not in panel, (
                f"#{element_id} belongs to the import journey and has been left "
                "in the set that is asserted to belong to no journey"
            )


# ---------------------------------------------------------------------------
# E4 -- the typed path, and the page that shows without gating
# ---------------------------------------------------------------------------


def test_the_typed_path_box_is_the_only_input_and_the_page_does_not_gate_on_it():
    """**`E4`** (`0152` decision 6, and `0149` decision 1's guard).

    `0149` described this control twice and neither wording is buildable: a
    *file picker* and a *drag-and-drop panel* both yield a name without a path,
    because `log_path` is ABSOLUTE and every route into a browser strips the
    directory -- a file input gives a basename behind a fabricated prefix, a drop
    event gives the same, and the File System Access API gives a handle with a
    name and no path. So the box takes a whole typed path on `#project-path`'s
    precedent, and the registered folders are rendered beside it to copy from,
    read from the same `GET /config/replay` the editor uses.

    **The absence is the other half and it is asserted as one.** Nothing here
    compares the typed path against the rendered folders and nothing disables
    Import on one: `resolve_replay_log` reads the registered list fresh on every
    call and refuses default-deny, and a page that pre-checked would be a second
    guard able to disagree with the first. The page shows; it does not gate.

    Uploading the file's bytes instead of naming it is refused outright rather
    than costed, because it would bypass the path guard `0149` decision 1 made
    safety-critical -- which is the whole point of naming a path.
    """
    script = _script_text()
    served = _served_page()

    assert re.search(
        r'<input id="sitl-replay-path" type="text"', served
    ), "the log path is not a typed text box"

    # No route into a browser file, anywhere on the page or in the script.
    for token in (
        'type="file"',
        "webkitdirectory",
        "showOpenFilePicker",
        "showDirectoryPicker",
        "FileReader",
        "DataTransfer",
        '"drop"',
        "ondrop",
    ):
        assert token not in served, f"the page declares {token}"
        assert token not in _code_only(script), f"the script reaches for {token}"

    # The roots beside the box come from the SAME read as the editor's.
    render = _code_only(_function_body(script, "renderSitlRootsConfig"))
    assert "renderSitlReplayRoots(roots)" in render, (
        "the list beside the path box is filled from a second read, which could "
        "disagree with the one the editor shows"
    )

    # AND THE PAGE DOES NOT GATE. The submit path never consults what is
    # registered, and the roots renderer never disables the Import control.
    starter = _code_only(_function_body(script, "startSitlReplay"))
    for token in ("sitlRootsRegistered", "sitl-replay-roots", "indexOf("):
        assert token not in starter, (
            f"startSitlReplay consults {token}; the page would then be a second "
            "path guard, able to refuse a log resolve_replay_log would allow"
        )

    beside = _code_only(_function_body(script, "renderSitlReplayRoots"))
    assert "disabled" not in beside, (
        "the list beside the box disables something, so the page gates on what "
        "it has rendered rather than showing it"
    )


# ---------------------------------------------------------------------------
# E5 -- the request body: the window and the unit go, the deadband does not
# ---------------------------------------------------------------------------


def _submitted_keys(script: str) -> set[str]:
    body = _code_only(_function_body(script, "sitlReplayBody"))
    return set(re.findall(r"^\s{4}(\w+):", body, re.M)) | set(
        re.findall(r"body\.(\w+) =", body)
    )


def test_the_request_body_carries_the_window_and_the_unit_and_no_deadband():
    """**`E5`** (`0155` decision 1). The three knobs that go on and the one that does not.

    `SitlReplayRequest` is frozen with `extra` forbidden, so **every key this
    page sends has to be one the model declares** -- a key that is not is a 422
    rather than a silent drop, and this asserts the membership from the model
    rather than from a list kept in step by hand.

    **`time_unit`, `window_start_ms` and `window_end_ms` go on the panel** because
    they are the smallest set that makes every refusal the backend can produce
    recoverable inside the product. Two refusal sentences instruct the engineer
    to import a window and one names the millisecond figure to type; and when the
    log's own header does not name a unit, this field decides how every bare
    number in the time column is read, which is a silent factor of a thousand on
    the one axis the feature exists to get right.

    **`deadband` stays off, and that is a cost accepted rather than a dismissal.**
    It is the only non-lossy cure for a step-count refusal -- narrowing the window
    drops coverage, a deadband drops noise -- but it is keyed by CSV column
    header, and an engineer does not learn a single column header until an import
    has already succeeded. There is no honest place on this panel to type one, and
    posting an empty object would be a claim to have asked.

    **An empty window box is LEFT OUT rather than sent as null**: both fields are
    optional with a null default, so absence means the whole log, and a null would
    be a value the engineer never typed.
    """
    script = _script_text()
    declared = set(SitlReplayRequest.model_fields)
    sent = _submitted_keys(script)

    assert sent <= declared, (
        f"the page sends {sorted(sent - declared)}, which SitlReplayRequest does "
        "not declare; `extra` is forbidden, so this is a 422 at the click"
    )
    assert {"time_unit", "window_start_ms", "window_end_ms"} <= sent, (
        f"the panel does not send all three knobs 0155 decision 1 put on it: {sorted(sent)}"
    )
    assert {"log_path", "project", "node_ids", "strategy"} <= sent

    # The deadband is not sent, and is not anywhere in the page at all.
    assert "deadband" not in sent
    assert "deadband" not in script, (
        "the page reaches for the deadband; 0155 decision 1 leaves it off "
        "because it is keyed by a CSV column header nobody knows yet"
    )
    assert "deadband" in declared, (
        "the field this test asserts the absence of no longer exists, so the "
        "absence has stopped meaning anything"
    )

    # And the two fields the draft sends that an import must not.
    for absent in ("replace", "prompt"):
        assert absent not in sent, (
            f"the import sends {absent}, which SitlReplayRequest does not declare"
        )

    # An empty box is absence, not null.
    body = _code_only(_function_body(script, "sitlReplayBody"))
    assert body.count("!== null") == 2, (
        "an empty window box is not left out of the body; sending null would be "
        "a value nobody typed"
    )
    window = _code_only(_function_body(script, "sitlReplayWindow"))
    assert "return null;" in window
    assert "Number(text)" in window
    assert "text === String(value)" in window, (
        "a box holding something that is not a plain number is corrected here "
        "rather than sent as typed and refused by the backend"
    )


# ---------------------------------------------------------------------------
# E6, E7 -- the mapping is confirmed whole, and nothing else may be promoted.
# SAFETY-CRITICAL (0149 decision 2, 0152 decision 3).
# ---------------------------------------------------------------------------


def test_the_engineer_can_confirm_whole_and_the_re_import_carries_the_same_window():
    """**`E6`** (`0152` decision 3, SAFETY-CRITICAL; `0155` standing obligation 1).

    Confirming is **one action over the whole table**, not one per column: a
    forty-column TwinCAT Scope import is one button, not forty. It re-submits
    `POST /sitl/replay` with the whole mapping on `SitlReplayRequest.mapping`,
    which is the only way `how: "confirmed"` can be produced -- `match_columns`
    stamps it on every column that arrives on the request.

    **The re-submission carries the same log path, window and time unit as the
    pass that produced the table**, which is `0155` standing obligation 1 held in
    code rather than in a convention. It is built by copying the previous request
    rather than by re-reading the boxes, and that difference is the point: an
    engineer may well type a different window while reading the table, and
    confirming mappings against the columns of one window and then building cases
    from another is exactly the failure the obligation exists to stop.

    The pass costs no model call and no money, which is measured from the backend
    rather than hoped: a fully confirmed table leaves no residual, and the whole
    model half -- the summaries, the prompt, the reply and `resolve_provider`
    itself -- is gated behind one.
    """
    script = _script_text()

    assert 'var SITL_REPLAY_URL = "/sitl/replay";' in script
    assert "/sitl/replay" in set(app.openapi()["paths"])
    assert "mapping" in SitlReplayRequest.model_fields
    assert set(ReplayMapping.model_fields) == {"column", "var", "how"}

    confirm = _code_only(_function_body(script, "confirmSitlReplayMapping"))
    assert "sitlReplayConfirmBody(sitlReplayResult.request, mapping)" in confirm, (
        "the confirmation does not re-submit the request that produced the "
        "table on screen"
    )
    assert "sitlReplayPanelValues(" not in confirm, (
        "the confirmation re-reads the boxes, so an engineer who retyped the "
        "window while reading the table would confirm against one window and "
        "build cases from another (0155 standing obligation 1)"
    )
    assert "postJson(SITL_REPLAY_URL, token, body)" in confirm

    # The copy is whole, key for key, and only `mapping` is added.
    copier = _code_only(_function_body(script, "sitlReplayConfirmBody"))
    assert "Object.keys(request)" in copier
    assert "body[keys[i]] = request[keys[i]];" in copier
    assert "body.mapping = mapping;" in copier

    # The whole table is read: both the bound rows and the unbound ones, so an
    # engineer can bind a column the tool left alone.
    reader = _code_only(_function_body(script, "readSitlReplayMapping"))
    assert '"sitl-replay-mapping-body"' in reader
    assert '"sitl-replay-unmapped-body"' in reader
    assert '"var": name' in reader
    assert 'how: "confirmed"' in reader
    assert "if (!name) {" in reader, (
        "a row whose variable box is empty is sent with an empty name, which "
        "check_mappings refuses -- turning a column left alone into a refusal "
        "of the whole import"
    )

    # The confirm control exists and reaches exactly that function.
    start_body = _function_body(script, "start")
    wiring = re.search(
        r'el\("sitl-replay-confirm"\);.*?addEventListener\("click", (\w+)\)',
        start_body,
        re.S,
    )
    assert wiring and wiring.group(1) == "confirmSitlReplayMapping"


def test_promote_inert_until_every_mapping_reads_confirmed():
    """**`E7`** (`0152` decision 3 step 4, SAFETY-CRITICAL).

    `ReplayMapping.how` is carried so this page can show which mappings a person
    still has to look at. **Since `P16R-E` (`0167`) the backend holds the word
    too** -- the model's reply is re-stamped `model` at the route -- and this
    gate reads the page's OWN record of what it confirmed rather than the
    payload's word alone (the sibling test below). So a result carrying one
    `exact`, `normalized` or `model` binding cannot be promoted, and until
    `P16-I4` nothing in the product held that line.

    **A result with no mappings at all is not promotable either**, and that is a
    separate refusal rather than a consequence: an import that bound no column
    builds a case that asserts nothing about the machine and drives nothing on
    it.

    **The guard is in the function that acts**, not only on the button's
    `disabled` attribute, for the reason `postSitlTargets` gives about itself: a
    `disabled` attribute is a display property and can be cleared from a console.
    Both are present -- the attribute so the control reads honestly, the refusal
    so it means something.
    """
    script = _script_text()
    served = _served_page()

    assert re.search(r'<button id="sitl-replay-promote"[^>]*\sdisabled', served), (
        "the promote control is served enabled, so a page whose result is not "
        "confirmed reads as though it could be promoted"
    )

    check = _code_only(_function_body(script, "everySitlMappingConfirmed"))
    assert "if (!mappings.length) {" in check and "return false;" in check, (
        "a result with no mappings at all is promotable, and such a case "
        "asserts nothing about the machine"
    )
    assert 'String(mappings[i].how) !== "confirmed"' in check

    promote = _code_only(_function_body(script, "promoteSitlReplayCases"))
    assert "everySitlMappingConfirmed(sitlReplayResult)" in promote, (
        "the promote does not check the mappings itself; the disabled attribute "
        "is a display property and cannot be the guard"
    )
    guard_at = promote.find("everySitlMappingConfirmed")
    edit_at = promote.find("readEditedSitlCases")
    assert 0 <= guard_at < edit_at, (
        "the guard does not run before the document is touched"
    )

    display = _code_only(_function_body(script, "syncSitlReplayPromote"))
    assert "button.disabled = !everySitlMappingConfirmed(" in display


def test_promote_reads_the_confirmation_the_page_sent_and_never_the_payloads_word_alone():
    """**`P16M7-01`** (`0167` decision 3; `0149` decision 2 and `0152` decision 3
    step 4, SAFETY-CRITICAL). The word `confirmed` is a person's word.

    The sibling above pinned that Promote reads `how`; it did not pin where
    `how` came from, and `P16M4-08` proved the payload carried the model's
    word verbatim -- so a reply that wrote `confirmed` on its own column guess
    unlocked Promote on the FIRST pass. The fact that catches it was on the
    page and unread: `readSitlReplayResult` keeps the served result BESIDE the
    request the page itself posted, and only a confirm pass posts a `mapping`.

    So the gate now takes that record, not the payload, and answers true only
    when the page sent a mapping, every served row's column is one the person
    confirmed, its `var` is the person's own answer coming back -- as typed,
    or filled in with a program prefix, which is the one rewrite the tool makes
    to a confirmed binding (`0164`) -- and the row reads `confirmed`. A served
    result whose every row reads `confirmed` leaves Promote locked until the
    person confirms; the same rows after the confirm pass unlock it.

    What this can prove is the SHAPE (the module docstring: no JS runner). The
    runtime drive -- the forged first pass locked, the confirm pass unlocked,
    a filled-in `var` unlocked, a row the page never confirmed locked -- is
    under `node` in `P16R-E`'s evidence.
    """
    script = _script_text()

    # The gate takes the page's own record -- result AND request -- never the
    # payload alone.
    assert re.search(r"function\s+everySitlMappingConfirmed\s*\(entry\)\s*\{", script), (
        "the gate still takes the served result alone"
    )
    check = _code_only(_function_body(script, "everySitlMappingConfirmed"))
    assert "var result = entry ? entry.result : null;" in check
    assert "var request = entry ? entry.request : null;" in check
    assert "var confirmed = (request && request.mapping) || [];" in check
    assert "if (!confirmed.length) {" in check, (
        "a first pass sends no mapping and must leave Promote locked whatever "
        "the served rows say"
    )
    assert "Object.prototype.hasOwnProperty.call(typed, column)" in check, (
        "a served row for a column the page never confirmed must lock Promote"
    )
    assert 'sitlVarCameBack(typed[column], String(mappings[i]["var"]))' in check, (
        "the served var is not held against the one the person typed"
    )
    assert 'String(mappings[i].how) !== "confirmed"' in check
    assert check.count("return false;") >= 5, (
        "one of the refusals -- no rows, no confirmation, an unconfirmed "
        "column, a var that is not the person's, a row not reading confirmed "
        "-- has gone"
    )

    # The var rule: as typed, or filled in with a program prefix, and nothing
    # else -- `xnCount` is not `nCount` filled in. ES5 throughout.
    came_back = _code_only(_function_body(script, "sitlVarCameBack"))
    assert "if (served === typed) {" in came_back
    assert 'var suffix = "." + typed;' in came_back
    assert "served.length > suffix.length" in came_back
    assert "served.slice(served.length - suffix.length) === suffix" in came_back
    assert "endsWith" not in came_back

    # The record the gate reads is the one readSitlReplayResult keeps -- the
    # served result beside the request the page itself posted -- and the
    # status line reads the same record, not the payload.
    reader = _code_only(_function_body(script, "readSitlReplayResult"))
    assert "result: result.payload," in reader
    assert "request: sitlReplaySubmitted" in reader
    assert "sitlReplayDoneText(sitlReplayResult)" in reader
    assert "sitlReplayDoneText(result.payload)" not in reader

    # Every caller passes the record; none reaches past it to `.result`.
    for name in ("syncSitlReplayPromote", "promoteSitlReplayCases"):
        body = _code_only(_function_body(script, name))
        assert "everySitlMappingConfirmed(sitlReplayResult)" in body, name
        assert "everySitlMappingConfirmed(sitlReplayResult.result)" not in body, name
    done = _code_only(_function_body(script, "sitlReplayDoneText"))
    assert "everySitlMappingConfirmed(entry)" in done

    # What makes `request.mapping` the page's own fact: a first pass sends no
    # mapping and a confirm pass sends the whole table.
    assert "mapping" not in _submitted_keys(script)
    copier = _code_only(_function_body(script, "sitlReplayConfirmBody"))
    assert "body.mapping = mapping;" in copier


# ---------------------------------------------------------------------------
# E8 -- the Stop, one click, and never `cancelled` from its own answer
# ---------------------------------------------------------------------------


def test_the_import_stop_is_one_click_and_never_renders_cancelled_from_its_own_answer():
    """**`E8`** (`0155` decision 2, answering `0153` standing obligation 1).

    **One click and no confirmation**, and the ground is `0151` decision 1's own
    test rather than a preference. `sitl_replay_task` writes nothing to a
    controller, nothing to the approved case store, and its own result file only
    at the last of its five checkpoints -- so a cancel before then leaves no file
    at all. Nothing is left behind, so there is nothing for a confirmation to
    say, and adding one anyway would blur what the run's confirmation means by
    making a confirmation the page's habit rather than its warning.

    **And it never renders `cancelled` from the answer to its own request.** That
    is `DEF-66` moved to the page and `0151` decision 3 refuses it: cancelling a
    RUNNING job sets a flag the handler reads at its next checkpoint, so the row
    truthfully still answers `running` and the only honest thing this page can
    say from its own request is *stopping*. It keeps polling until the row
    itself reaches a terminal state.

    The button is absent while nothing is running, and it is retired the moment
    the job stops **however it stops** -- which is why the ninth descriptor
    declares `onProgress`: `finishJob` calls `onSucceeded` on `succeeded` alone,
    so a control retired from there would survive a failed or cancelled import
    forever, on screen and answering 409 on every press.
    """
    script = _script_text()
    served = _served_page()

    # One click: the button reaches the function that sends, with nothing between.
    start_body = _function_body(script, "start")
    wiring = re.search(
        r'el\("sitl-replay-cancel"\);\s*if\s*\([^)]*\)\s*\{\s*'
        r'\w+\.addEventListener\("click", (\w+)\)',
        start_body,
        re.S,
    )
    assert wiring and wiring.group(1) == "cancelSitlReplay", (
        "the Stop is not wired straight to the function that sends"
    )

    body = _code_only(_function_body(script, "cancelSitlReplay"))
    assert "jobCancelUrl(" in body, "the Stop posts somewhere else"
    assert "postJson(jobCancelUrl(jobId), token, {})" in body
    assert ".hidden = false" not in body, (
        "cancelSitlReplay reveals a panel, so this control is no longer one click"
    )

    # It never reads its own answer for a state.
    for forbidden in ("result.payload.state", "job.state", '"cancelled"'):
        assert forbidden not in body, (
            f"cancelSitlReplay references {forbidden}; the row decides when this "
            "import has stopped, not the answer to the cancel"
        )
    assert "pollJob(" not in body, (
        "the cancel restarts the poller, which would follow the job twice"
    )
    assert "sitlReplayStopping = true;" in body
    assert "SITL_REPLAY_STOPPING_TEXT" in body

    # Retired the moment the job stops, however it stops.
    # AMENDED AT `P16R-I`, not weakened. The terminal reset moved out of the
    # tick and into `stopSitlReplayControls` so pollJob's two error exits can
    # reach the same reset (`P16M6-01`).
    tick = _code_only(_function_body(script, "sitlReplayTick"))
    assert "TERMINAL_STATES.indexOf(job.state) !== -1" in tick
    assert "stopSitlReplayControls()" in tick, (
        "the tick's terminal branch no longer reaches the stop reset"
    )
    stop = _code_only(_function_body(script, "stopSitlReplayControls"))
    assert "showSitlReplayCancel(false)" in stop, (
        "nothing retires the Stop when the job reaches a terminal state, so it "
        "would stay on screen answering 409 on every press"
    )
    assert "sitlReplayJobId = null;" in stop
    assert "sitlReplayStopping = false;" in stop
    assert "showSitlReplayCancel(true)" in tick
    assert "sitlReplayStopping" in tick

    # Hidden in the served bytes, with its OWN display rule: appending to either
    # sibling's would have destroyed a literal another module asserts (0153 D2).
    assert re.search(r'<button id="sitl-replay-cancel"[^>]*\shidden', served), (
        "the Stop is served visible with no import running"
    )
    assert "#sitl-replay-cancel[hidden] { display: none; }" in served
    assert "#sitl-deploy-cancel[hidden] { display: none; }" in served
    assert "#sitl-run-cancel[hidden] { display: none; }" in served, (
        "a sibling's own display rule was edited; 0153 decision 2 required this "
        "block to take a rule of its own precisely so it would not be"
    )


# ---------------------------------------------------------------------------
# E9 -- the append, the renumber and the composed source (0152 decision 2)
# ---------------------------------------------------------------------------


def test_promote_appends_and_renumbers_to_the_next_free_case_id():
    """**`E9`'s first half** (`0152` decision 2, rules 1 and 2).

    `P16-I3` built rule 3 -- the refusal -- and **deliberately left the append and
    the renumber here**, with the importer that drives them: shipping a renumber
    helper a row early would have put a function with no caller into `app.js`.

    **Append, because `POST /sitl/cases` replaces the stored set whole.** An
    import adds its case to the document the editor is already holding; an
    engineer who wants the import alone clears the editor first.

    **Renumber, because both cases are `CASE-001` when they arrive** -- `replay.py`
    builds one case numbered from 1 and a drafted set's first case is numbered
    from 1 too -- and nothing in the backend refuses the collision. A run keeps
    one recording per case id, so a set carrying the same id twice reports both
    results while losing one recording. That is `DEF-67`, owned by `P16-M`; this
    page does not create the shape.

    The id's shape is asserted **against `CASE_ID_FORMAT` itself** rather than
    against a literal kept in step by hand, which is the difference between a pin
    on the product's own constant and a pin on a copy of it.

    **"Next" means after the highest already used, not the lowest gap**, and that
    was decided in flight under master plan 6.4: both readings are collision-free,
    and this one is the reading `0152` decision 2's own stated purpose picks --
    *so a set stays sorted the way it reads*. An appended case goes at the END of
    the document, so a number filling an earlier gap would leave it reading 001,
    003, 002. A hand-typed id contributes no number but is still taken, so a
    literal `CASE-004` in the editor cannot be handed out twice.
    """
    script = _script_text()

    prefix, _, tail = CASE_ID_FORMAT.partition("{")
    width = int(re.search(r"0(\d+)d", tail).group(1))

    minter = _code_only(_function_body(script, "sitlCaseId"))
    assert f'return "{prefix}" + text;' in minter, (
        f"the page mints an id that does not carry {CASE_ID_FORMAT}'s prefix"
    )
    assert f"while (text.length < {width}) {{" in minter, (
        f"the page pads to a width that is not {CASE_ID_FORMAT}'s"
    )
    assert 'text = "0" + text;' in minter

    nxt = _code_only(_function_body(script, "nextSitlCaseIndex"))
    assert f"/^{prefix}(\\d+)$/" in nxt, "the scan does not read the stored shape"
    assert "if (index > highest) {" in nxt, (
        "the next id is not taken after the highest already used, so an "
        "appended case can be numbered below one already in the document"
    )
    assert "return highest + 1;" in nxt

    appender = _code_only(_function_body(script, "appendSitlReplayCases"))
    assert "((doc && doc.cases) || []).slice()" in appender, (
        "the promote replaces the document's cases instead of appending to them"
    )
    assert "cases.push(copy);" in appender
    assert "copy.id = id;" in appender
    assert "Object.prototype.hasOwnProperty.call(taken, id)" in appender, (
        "an id already in the document can be handed out a second time"
    )

    # A shallow copy, so renumbering does not rewrite the id still on screen.
    copier = _code_only(_function_body(script, "copySitlCase"))
    assert "Object.keys(item)" in copier

    # It posts through the ONE sender P16-I3 drew, so it inherits that row's
    # duplicate refusal rather than writing a second one.
    promote = _code_only(_function_body(script, "promoteSitlReplayCases"))
    assert "saveSitlCases();" in promote
    assert "postSitlCases(" not in promote, (
        "the promote posts directly, so it bypasses the duplicate-id refusal "
        "and the rule that a save always stores a draft"
    )
    save = _code_only(_function_body(script, "saveSitlCases"))
    assert "repeatedCaseId(doc)" in save
    assert 'doc.approval = "draft";' in save

    # AND THE PROMOTE'S STATUS CLAIMS THE ACT, NOT THE OUTCOME. saveSitlCases is
    # asynchronous and can refuse -- cases already in the editor may share an id
    # with each other, which the renumber cannot prevent because it renumbers
    # only what this import appends -- and that refusal lands in the CASES
    # journey's error box. A status here announcing a completed store would be a
    # second panel reporting success beside the panel reporting the refusal,
    # which is DEF-34's display that lies. The outcome sentence belongs to the
    # one function that knows it.
    assert '"Saved as a draft."' in save, (
        "the success sentence has moved out of the function that learns the "
        "outcome, so this pin no longer separates the act from the outcome"
    )
    # The LAST status the promote writes is the one on the path that reaches
    # saveSitlCases; the earlier ones are its refusals, which return.
    written = re.findall(
        r"setStatus\(\s*REPLAY_JOB,\s*((?:\s*\"[^\"]*\"\s*\+?)+)\s*\);", promote
    )
    assert written, "the promote writes no status line at all"
    assert "sent to be stored" in written[-1], (
        "the promote does not say that the store was SENT rather than done"
    )
    assert "Saved as a draft" not in written[-1], (
        "the promote announces a completed store before saveSitlCases has "
        "answered, so a refused save leaves two panels disagreeing on screen"
    )


def test_the_composed_source_carries_both_halves_and_is_not_shredded():
    """**`E9`'s second half** (`0152` decision 2, and `0094` decision 5).

    `SitlCaseSet.source` is stamped by the caller and must name something a
    reader can go and look at. A set holding a drafted case and an imported one
    has **two** such things, so it carries both joined: `GET /jobs/{job_id}`
    resolves either half. Keeping whichever was there first would make the field
    lie about the other half's cases, which is the exact failure `0094` decision
    5 exists to prevent.

    **The separator is not cosmetic.** A job reference carries no space, but the
    default source of a set typed into the box on this page is an English
    sentence that does. Split on a bare space, that sentence would be shredded
    into words and its repeated ones dropped by the de-duplication -- a field
    silently rewritten into something nobody wrote. A whole part is the unit, and
    the split and the join have to agree on that.
    """
    script = _script_text()

    compose = _code_only(_function_body(script, "composeSitlCaseSource"))
    assert 'split("; ")' in compose and 'kept.join("; ")' in compose, (
        "the split and the join disagree, or the separator is one that appears "
        "inside a source this page already writes"
    )
    assert "kept.indexOf(parts[i]) === -1" in compose, (
        "promoting the same import twice grows the field without adding a "
        "reference anyone could follow"
    )

    promote = _code_only(_function_body(script, "promoteSitlReplayCases"))
    assert (
        "doc.source = composeSitlCaseSource(doc.source, sitlReplayResult.result.source)"
        in promote
    ), "the promote does not compose the source, so the field names one half only"

    # Both halves are stamped by the backend, and neither prefix is written down
    # on this page: a page that minted one would be inventing a reference.
    assert SITL_CASES_SOURCE_PREFIX not in script
    assert REPLAY_SOURCE_PREFIX not in script


# ---------------------------------------------------------------------------
# E10, E11 -- the result view and the ordinary opening state
# ---------------------------------------------------------------------------


def test_the_result_view_renders_every_field_the_import_answered_with():
    """**`E10`.** Every field of `SitlReplayResult`, derived from the model.

    The field list is taken from the model rather than written out here, so a
    field added to the contract makes this fail rather than being quietly
    dropped from the view. `ReplayMapping`'s three are asserted the same way,
    because `how` is the field the whole safety property turns on -- a table
    rendered without it is a table nobody can act on.

    **The warnings are not decoration.** The first says how the time axis was
    settled, and one of them says in as many words that an imported case
    **asserts nothing** and that expectations must be added before it is run --
    which is the sentence that stops a person reading a replay case as a test.
    So they are rendered whole, and the backend still owns their wording.

    Every string here reaches a DOM text node and none of it is sanitised
    anywhere: a column header came out of a file the product did not write and
    the variable beside it was proposed by a MODEL. `innerHTML` is pinned absent
    from all six renderers by `test_no_new_view_uses_inner_html` one module over,
    which is where the whole page's tuple lives.
    """
    script = _script_text()
    rendered = _render_text(script, RESULT_RENDERERS)

    # The field has to be READ OFF THE PAYLOAD, not merely mentioned. A bare
    # `field in rendered` would pass on the element ids alone -- "unmapped"
    # occurs in `sitl-replay-unmapped-body` -- so the pin would be satisfied by
    # a view that rendered nothing at all. Measured, not assumed: that is what
    # the first draft of this test did.
    for field in sorted(SitlReplayResult.model_fields):
        assert f"result.{field}" in rendered, (
            f"SitlReplayResult.{field} is never read off the answer; the import "
            "reported it and the engineer cannot see it"
        )
    for field in sorted(ReplayMapping.model_fields):
        assert f"item.{field}" in rendered, (
            f"ReplayMapping.{field} is never read off a mapping row"
        )

    # The warnings are shown, and the page composes none of its own.
    warnings = _code_only(_function_body(script, "renderSitlReplayWarnings"))
    assert "String(warnings[i])" in warnings
    assert "list.hidden = warnings.length === 0;" in warnings

    # `how` is drawn for every row, which is what makes an unconfirmed binding
    # visible rather than merely present in a variable.
    row = _code_only(_function_body(script, "appendSitlReplayMappingRow"))
    assert "String(item.how)" in row


def test_the_ordinary_opening_state_is_never_drawn_as_an_error():
    """**`E11`** (`0143`'s rule, and `0032` decision 1's separation).

    A fresh install has **no folder registered**, and that is the ordinary state
    of one rather than a failure: `read_replay_config` answers the empty list for
    an absent file and for an unreadable one alike, and deliberately does not tell
    them apart. Drawing either as an error would make every first run look broken,
    so the sentence beside the list says what the state means instead.

    The result address answers `404` for **three** distinguishable situations and
    separates them by CODE and not by status. Two of the three are states rather
    than failures -- the row has gone, or the file is not written yet -- and the
    third means the stored result cannot be read, which is a real failure and
    belongs in the error box. A page that switched on the status could not tell
    any of them apart, which is the mistake `0032` decision 1 exists to prevent.
    """
    script = _script_text()

    # Nothing registered is a sentence, not an error box.
    beside = _code_only(_function_body(script, "renderSitlReplayRoots"))
    assert "if (!roots.length) {" in beside
    for setter in ("setJobError(", "setSitlRootsError("):
        assert setter not in beside, (
            f"an empty registered list reaches {setter}; a fresh install is not "
            "a failure and must not look like one"
        )

    registered = _code_only(_function_body(script, "renderSitlRootsRegistered"))
    assert "empty.hidden = roots.length !== 0;" in registered
    assert "setSitlRootsError(" not in registered

    # The three 404s, told apart by code.
    reader = _code_only(_function_body(script, "readSitlReplayResult"))
    ordinary = ('"ERR_REPLAY_RESULT_NOT_READY"', '"ERR_REPLAY_JOB_NOT_FOUND"')
    for code in ordinary:
        assert f"code === {code}" in reader, (
            f"{code} is not told apart from the unreadable case; both are 404s "
            "and only the code separates them"
        )
    assert "result.status === 404" not in reader, (
        "the page switches on the status, which cannot tell the three apart"
    )
    assert "setJobError(" in reader, (
        "no refusal reaches the error box, so an unreadable stored result is "
        "silent"
    )

    # And the ordinary branches return before the error box is written.
    error_at = reader.find("setJobError(")
    for code in ordinary:
        assert reader.find(f"code === {code}") < error_at, (
            f"{code} falls through to the error box"
        )


# ---------------------------------------------------------------------------
# E13 -- this block opens no route, coins no code, and the file stays ES5
# ---------------------------------------------------------------------------


def test_this_block_coins_no_error_help_sentence_and_opens_no_route():
    """**`E13`** (`F1`, `F16`). *"We did not touch it"* and *"it still holds"*.

    Those are different claims (`0146` decision 5), and this asserts the second.
    The three addresses this panel drives were declared, served and behind the
    token from `P16-H` onward, and this block opens none of its own: what it
    closes is a **producerless surface**, which is the fifth time this page has
    closed one.

    **The `ERROR_HELP` census does not move**, and it is asserted rather than
    left implied. `P16-H` coined all twenty `ERR_REPLAY_*` sentences itself, so
    none is owed here -- a row that coined one would have to move the census, and
    saying the number out loud is what makes that visible.

    **Amended at `P16R-A` from 114 to 115, not weakened**: the cases route's
    replacement refusal (`0161` decision 9) is a `sitl` code, not a replay one,
    so the replay sub-census below stays at twenty.
    **Amended at `P16R-F` from 113 to 114, not weakened.** That is exactly the
    mechanism this paragraph describes doing its job: `P16R-F` coined
    `ERR_GENERATE_RESULT_UNREADABLE` at the generate result address, so it had
    to move BOTH exact censuses -- this one and `test_ui_generate.py:377` --
    and the twenty-replay-sentence assertion below is untouched, which is what
    says the move was somebody else's code and not a replay sentence going
    missing.
    **Amended at `P16R-D` from 115 to 117, not weakened** (`0165` decision 8,
    closing `DEF-67`): two `sitl` codes, one at `POST /sitl/cases` and one in
    the run executor, so both exact censuses moved by the same +2 and the
    replay sub-census below is again untouched.
    **Amended at `P16R-G` from 117 to 118, not weakened** (`0168` decision 2,
    `P16M5-01`): one `job` code, `ERR_JOB_REEXECUTION_REFUSED`, minted in
    `executor.py` for the second attempt of a one-execution task, so both
    exact censuses moved by the same +1 and the replay sub-census below is
    again untouched.
    **Amended at `P16R-L` from 118 to 119, not weakened** (`0171` decision 5,
    `P16M10-01`): one `formalize` code, `ERR_FORMALIZE_BUDGET_TOO_SMALL`,
    minted in `routes/requirements.py` for a budget that cannot fit the
    declaration, so both exact censuses moved by the same +1 and the replay
    sub-census below is again untouched.

    Three path templates carry **four** operations, and the miscount to avoid is
    counting them as four paths: `GET` and `POST /config/replay` are one address
    and two operations. OpenAPI keys `paths` by template, not by operation.
    """
    script = _script_text()

    for url in ("/config/replay", "/sitl/replay", "/sitl/replay/{job_id}/result"):
        assert url in set(app.openapi()["paths"]), f"{url} is not a declared route"

    declared = [
        (route.path, method)
        for route in app.routes
        if isinstance(getattr(route, "path", None), str) and "replay" in route.path
        for method in sorted(getattr(route, "methods", ()) or ())
        if method in ("GET", "POST")
    ]
    assert len({path for path, _ in declared}) == 3, declared
    assert len(declared) == 4, declared

    # The census, both directions, exactly as test_ui_generate.py takes it.
    opening = re.search(r"var\s+ERROR_HELP\s*=\s*\{", script)
    assert opening, "app.js declares no ERROR_HELP table"
    keys = set(TABLE_KEY.findall(_balanced(script, opening.end())))

    backend_codes: set[str] = set()
    for module in sorted(BACKEND_APP.rglob("*.py")):
        backend_codes.update(CODE_LITERAL.findall(module.read_text(encoding="utf-8")))

    assert len(keys) == 123, f"the ERROR_HELP census moved to {len(keys)}"
    assert keys == backend_codes, sorted(keys ^ backend_codes)
    assert len({code for code in keys if code.startswith("ERR_REPLAY_")}) == 20, (
        "the twenty replay sentences P16-H coined are no longer all present"
    )


def test_the_page_stays_es5_after_the_import_panel():
    """**`E13`'s other half**, and `F19`. Held by nothing but convention.

    `app.js` is pure ES5: not one `const`, not one `let`, not one arrow function,
    against several hundred `var` statements. **Preflight runs no JavaScript
    linter**, so a block written in modern JS would pass every gate in this
    repository and break the file's one consistency -- and this block adds around
    fourteen hundred lines to it.

    The empty result is the passing result here, which is worth saying plainly
    because a search that finds nothing is exactly what a broken search looks
    like: the `var` count below is what makes the pin non-vacuous.
    """
    script = _script_text()

    assert not re.findall(r"^\s*(?:const|let)\s", script, re.M), (
        "app.js is pure ES5 and has gained a const or a let"
    )
    assert "=>" not in script, "app.js is pure ES5 and has gained an arrow function"
    assert len(re.findall(r"^\s*var\s", script, re.M)) > 400, (
        "the pin must not be vacuous: app.js declares almost no var"
    )

    # Pure ASCII, which the file's own header claims and which matters because it
    # is served as application/javascript with NO charset parameter, so its bytes
    # are decoded by the browser's fallback rules. Checkout-independent: a CR is
    # below 128 either way, so this asserts nothing about line endings (`DEF-65`
    # -- a test may not assert what a checkout does to a file).
    for path in (APP_JS, UI_DIR / "index.html"):
        raw = path.read_bytes()
        assert not [byte for byte in raw if byte > 127], f"{path.name} is no longer ASCII"


def test_the_poller_runs_the_import_stop_hook_on_every_exit():
    """**`P16M6-01`, with `P16M7-04` confirming its page half.**

    `pollJob` ends a journey on three paths and ran a journey hook on only one
    of them. The fatal 401/404 refusal and the `POLL_MAX_ERRORS` give-up each
    called `releaseButton` and returned without ever reaching `renderJob`,
    where `onProgress` is invoked -- so the import's Stop control survived
    those exits with its job id still set, and a press then posted a cancel
    that no poller was following. Five consecutive unreachable polls is a
    backend restart mid-run, which is the ordinary way to reach it.

    The hook's own contract already claimed the opposite in prose: it is
    reached on every tick "so a journey can also use it to retire a control the
    moment its job stops", and `REPLAY_JOB` declares it for exactly that.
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
            "a dead poll leaves the import Stop on screen"
        )

    # The import declares the hook, and it lands on the SAME reset the tick
    # uses -- one place, so the two cannot drift apart.
    opening = re.search(r"var REPLAY_JOB\s*=\s*\{", script)
    assert opening, "app.js declares no REPLAY_JOB"
    body = _code_only(_balanced(script, opening.end()))
    assert "onStopped:" in body, (
        "REPLAY_JOB declares no stop hook, so pollJob's exits have nothing "
        "to run for it"
    )
    assert "stopSitlReplayControls()" in body

    stop = _code_only(_function_body(script, "stopSitlReplayControls"))
    assert "showSitlReplayCancel(false)" in stop, (
        "the stop reset does not retire the Stop control"
    )



def test_a_tick_never_re_enables_an_import_stop_the_press_disabled():
    """**`P16M7-07`.** A tick must not undo the press.

    `showSitlReplayCancel(true)` set `button.disabled = false` unconditionally and every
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

    show = _code_only(_function_body(script, "showSitlReplayCancel"))
    assert "sitlReplayStopping" in show, (
        "showSitlReplayCancel re-enables the button without consulting the stopping "
        "flag, so the next tick undoes the disable the press set"
    )
    assert re.search(r"if \(on && !sitlReplayStopping\)", show), show

    # The press is what sets the flag and the disable together.
    press = _code_only(_function_body(script, "cancelSitlReplay"))
    assert "button.disabled = true;" in press
    assert "sitlReplayStopping = true;" in press

    # ... and the refusal arm is what restores both, in that order.
    assert "sitlReplayStopping = false;" in press
    assert "button.disabled = false;" in press



def test_a_refused_confirm_pass_keeps_the_table_and_the_typing():
    """**`P16M7-03`.** A refusal must leave the engineer something to correct.

    `confirmSitlReplayMapping` cleared the mapping tables and nulled
    `sitlReplayResult` BEFORE it posted, so a refused pass -- a mistyped
    variable that `check_mappings` rejects, which this panel names as an
    expected answer -- left the error box beside an empty panel. The table and
    every answer the engineer had typed were gone, the button then said "There
    is no imported mapping on screen to confirm", and the only way back was a
    fresh import: a new job and another model call.

    The page states this rule for itself in the setup editor -- a refused save
    must leave the engineer's typing on screen to correct -- and this is that
    rule applied where it was missing.
    """
    script = _script_text()
    body = _code_only(_function_body(script, "confirmSitlReplayMapping"))

    assert "clearSitlReplayResult()" in body, (
        "the confirm pass never clears the old table, so the previous "
        "import's rows sit under the new job"
    )

    # The clear happens INSIDE the arm that ran because the job was accepted,
    # so nothing on screen is destroyed until there is a job to replace it.
    post = body.index("postJson(")
    accepted = body.index("sitlReplayJobId = result.payload.id;")
    cleared = body.index("clearSitlReplayResult()")
    assert post < cleared < accepted, (
        "clearSitlReplayResult does not sit between the post and the accepted "
        "job id, so a refused pass still discards the table and the typing"
    )

    # The body is built from the result the table was rendered from, and that
    # read still happens before the post.
    assert body.index("sitlReplayConfirmBody(") < post

    # The refusal arm writes the box and restores the button, and it must not
    # be the thing that empties the panel.
    catch = body[body.index(".catch("):]
    assert "clearSitlReplayResult()" not in catch, (
        "the refusal arm empties the panel it just wrote an error into"
    )
    assert "setJobError(REPLAY_JOB, error.message);" in catch
