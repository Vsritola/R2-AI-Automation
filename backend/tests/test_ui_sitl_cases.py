"""`P16-I3`: the pins for the cases pane, the run and the results view (`0152`, `0153`).

What these can and cannot prove, on `test_ui_sitl_deploy.py:1-18`'s pattern and for
the same reason. There is no JS runner anywhere in this repository and `0018`
constraint 3 forbids adding one, so **no test in this module proves anything the
page's script does at runtime**. Every assertion below is about the *text* of a
committed file or the *bytes* of a served response. A passing run is not a working
pane, and reading it as one is the most likely way this block misleads a later
session; the mutation drill in `docs/verification/evidence/
v2-p16i3-cases-and-results.txt` is what covers the gap, exactly as `0102` decision 5
recorded for `P13-H`.

Four of these carry real weight and the rest are hygiene.

**`test_the_run_sends_stored_cases_and_never_the_editors_contents`** is the first.
`SitlRunRequest` carries the cases **inline**, and the executor compares every posted
case against the stored approved set by value down the whole tree (`0144` decision 2).
So a pane that posted the textarea would be accepted with a `202` and then refused
from *inside* the job as unapproved -- a failure that arrives after the run has been
started, which is the worst place for one. The cases must come from the store.

**`test_a_set_with_duplicate_ids_is_refused_on_both_write_paths`** is the second, and
it is `DEF-67`'s page side. Two cases sharing an id is not cosmetic: a run keeps one
recording per case id (`run.py:1084`) and hands both results the same reference
(`run.py:1012`), so a duplicate silently loses a recording while reporting both
outcomes. Nothing in the backend refuses it, which is the registered defect
`P16-M` owns. What this page can do is refuse to *create* the shape, and it does it on
**both** write paths -- a rule enforced on one of two buttons is a rule with a way
round it.

**`test_every_cancel_control_on_the_page_is_one_a_record_authorised`** is the third,
and it did not live here until `0153` decision 2 moved it. It used to be an exact set
of two asserted inside `test_ui_sitl_deploy.py` under a name about the *deploy*; the
run's Cancel made it three, and bumping the number under that name would have deleted
the claim while the test went on passing. It is a **page-wide** fact, so it lives in
the module of the row that changed it, each control named against the record that
authorised it. `0151` decision 5 item 3 is the precedent, and this is its second use.

**`test_the_run_cancel_is_confirmed_and_never_renders_cancelled_from_its_own_answer`**
is the fourth. It is `DEF-66` moved to the page, one journey over from where
`P16-I2` pinned it: a cancelled **running** job answers `running` with the flag set
and turns `cancelled` at its next checkpoint (`0151` decision 3), so the only honest
thing this page can render from the answer to its own request is *stopping*. It also
pins the difference `0152` decision 4 made on purpose -- this Stop is **confirmed**
and the deploy's is one click, because a stopped run leaves the controller holding
whatever the last completed case wrote and a stopped deploy leaves nothing at all.
"""

import re
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.routes.sitl import SitlCasesGenerateRequest, SitlRunRequest
from backend.app.sitl.cases import SitlCaseSet
from backend.app.sitl.run import SitlObservation, SitlResult, SitlRunResult

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
UI_DIR = REPO_ROOT / "backend" / "app" / "ui"
APP_JS = UI_DIR / "app.js"

#: The renderer that draws the results and the three helpers it draws through.
#: Named once so the field census below can look in all four: a field rendered
#: inside a helper is rendered, and requiring every one of them to appear in the
#: top-level function body would have forced the view into one unreadable
#: function to satisfy a test. `test_ui_sitl_deploy.py`'s shape exactly.
RESULT_RENDERERS = (
    "renderSitlRunResult",
    "appendSitlRunFact",
    "appendSitlResultCase",
    "appendSitlObservations",
)

#: The renderers that draw a stored case, read-only, beside the editor.
CASE_RENDERERS = (
    "renderSitlCases",
    "appendSitlCaseDetail",
    "sitlSetupLines",
    "sitlStimulusLines",
    "sitlExpectationLines",
)

#: EVERY Stop button the page serves, and the record that authorised it.
#:
#: `0153` decision 2 moved this claim here out of `test_ui_sitl_deploy.py`, where
#: it was an exact set of two filed under a name about the deploy panel. It is a
#: page-wide fact and belongs with the row that changed it.
#:
#: An exact set rather than a count, and each entry carries its record: a fourth
#: control added without one meets this wall, and a *renamed* one does not slip
#: past. It is also a pin with **no integer in it**, which is exactly why the
#: count sweep that produced this block's brief walked past its predecessor --
#: `0153` standing obligation 2.
AUTHORISED_CANCEL_CONTROLS = {
    "apply-cancel": (
        "0043 decision 1, property 4 -- the way out of the apply confirmation "
        "that writes nothing"
    ),
    "sitl-deploy-cancel": (
        "0151 decision 1 -- the page's first Stop, one click, because "
        "cancelling a deploy destroys nothing"
    ),
    "sitl-run-cancel": (
        "0152 decision 4 -- the run's Stop, CONFIRMED rather than one click, "
        "because a stopped run leaves the controller holding whatever the last "
        "completed case wrote"
    ),
    "sitl-replay-cancel": (
        "0155 decision 2 -- the telemetry import's Stop, ONE CLICK, because a "
        "cancelled import has written nothing to a controller, nothing to the "
        "stored cases and not even its own result file"
    ),
}


def _script_text() -> str:
    return APP_JS.read_text(encoding="utf-8")


def _served_page() -> str:
    return client.get("/ui").text


def _balanced(script: str, start: int) -> str:
    """The text from `start` to the brace that closes the one before it.

    `test_ui_generate.py`'s helper, copied rather than shared for the reason
    every other UI module carries its own copy: `conftest.py` is not the home of
    a text-scanning helper only these files use. Brace-matched rather than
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


def _section_six(served: str) -> str:
    start = served.find('<section id="simulate">')
    assert start != -1, "the page serves no section 6"
    end = served.find("</section>", start)
    assert end != -1, "section 6 is not closed"
    return served[start:end]


def _code_only(text: str) -> str:
    """`text` with its JavaScript comments removed, string literals intact.

    **Load-bearing, and it cost a red run to learn it here too.** The censuses
    below search render bodies for tokens that must be absent -- `Number(`,
    `window.open`, `.href` -- and those bodies carry prose *about* those very
    tokens, explaining why the code does not use them. A census corrupted by its
    own document's prose about the census is a trap this repository has sprung
    several times: `_shared_boxed_error_rules` in `test_ui_generate.py` strips
    CSS comments for exactly this reason and says so.

    Stripping is the right repair rather than rewording the comment, because it
    makes the pin immune to prose a later block adds instead of merely tidy
    today. It also makes the field census below **stricter**: a field named only
    in a comment no longer counts as rendered.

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
# E1 -- the pane is served, where the records say it goes
# ---------------------------------------------------------------------------


def test_the_cases_pane_is_served_in_section_six_below_the_deploy():
    """**`E1`.** Where this pane sits was decided and is not re-decidable here.

    `0146` decision 2 put a **sixth** numbered section on the page and `0146`
    decision 1 split what goes in it across three rows, as re-narrowed by `0152`
    decision 1. This is the third of the three, and it goes inside
    `<section id="simulate">`, **below** the deploy control and **outside** the
    collapsed setup panel: the registered-target list is a setting that is
    configured once and then not looked at, and drafting, approving and running
    are the step itself.

    Everything is asserted to be inside section 6 rather than merely present on
    the page, because "present somewhere" would pass for markup that had landed
    in the wrong section entirely -- and section 5, where the requirements pane
    it is modelled on lives, is the one it would most plausibly have landed in.
    That is the mistake `0101` decision 7's convention exists to prevent.
    """
    served = _served_page()
    section = _section_six(served)

    for element_id in (
        # The cases half.
        "sitl-cases-draft",
        "sitl-cases-load",
        "sitl-cases-replace",
        "sitl-cases-status",
        "sitl-cases-error",
        "sitl-cases-progress-track",
        "sitl-cases-progress-bar",
        "sitl-cases-warnings",
        "sitl-cases-list",
        "sitl-cases-editor",
        "sitl-cases-save",
        "sitl-cases-approve",
        "sitl-cases-confirm",
        "sitl-cases-confirm-body",
        "sitl-cases-confirm-yes",
        "sitl-cases-confirm-no",
        # The run and the results.
        "sitl-run-target",
        "sitl-run-deploy-job",
        "sitl-run",
        "sitl-run-cancel",
        "sitl-run-status",
        "sitl-run-error",
        "sitl-run-progress-track",
        "sitl-run-progress-bar",
        "sitl-run-confirm",
        "sitl-run-confirm-yes",
        "sitl-run-confirm-no",
        "sitl-run-results",
    ):
        assert re.search(rf'\bid="{re.escape(element_id)}"', section), (
            f"#{element_id} is not served inside section 6"
        )

    # Below the deploy control, and outside the collapsed setup panel.
    details_end = section.find("</details>")
    assert details_end != -1, "section 6 no longer holds the setup panel"
    assert section.find('id="sitl-cases-draft"') > details_end, (
        "the cases pane is inside the collapsed setup panel"
    )
    assert section.find('id="sitl-cases-draft"') > section.find('id="sitl-deploy"'), (
        "the cases pane is served above the deploy control"
    )
    assert section.find('id="sitl-run"') > section.find('id="sitl-cases-approve"'), (
        "the run control is served above the approval it depends on"
    )

    # The sections themselves are unmoved, and NOTHING is renumbered. Asserted
    # here as well as in test_ui_generate.py because this block's whole surface
    # is inside the last one, and a block that added a seventh would pass every
    # other assertion in this module.
    assert re.findall(r'<section id="([a-z]+)">', served) == [
        "connect",
        "workspace",
        "browse",
        "generate",
        "review",
        "simulate",
    ]


def test_the_draft_sends_the_selection_the_page_has_already_made():
    """**`E1`'s other half**, and `0114` decision 3's rule inherited.

    The drafter is shown what the page has already selected -- the project from
    `resolveGraphProject`, the selection from section 3, the ordering from
    section 4's scope dropdown -- which is why `formalizeBody` is **called**
    rather than copied. A second scope control meaning nearly the same thing as
    the one above it is how a page starts telling small lies about what it
    actually sent.

    The parity is load-bearing rather than lucky: `SitlCasesGenerateRequest`
    forbids extras, so every key `formalizeBody` builds must be one it declares.
    Asserted against the model, so a field renamed there fails here instead of
    at the moment of a click.
    """
    script = _script_text()
    body = _function_body(script, "startSitlCasesDraft")

    assert "formalizeBody(" in body, (
        "the cases draft builds its own selection body instead of calling the "
        "one the formalizer already sends"
    )
    assert "SITL_CASES_GENERATE_URL" in body
    assert 'el("sitl-cases-replace").checked' in body, (
        "the draft does not read its own replace box; drafting over an "
        "approved set is refused by the backend unless it is ticked"
    )

    built = set(
        re.findall(r"^\s*(\w+):", _function_body(script, "formalizeBody"), re.M)
    )
    assert built, "formalizeBody builds no keys"
    permitted = set(SitlCasesGenerateRequest.model_fields)
    assert built <= permitted, (
        f"the draft would post {sorted(built - permitted)}, which "
        "SitlCasesGenerateRequest forbids: a 422 at the moment of the click"
    )

    # The seventh journey follows it, through the one poller.
    assert "pollJob(CASES_JOB," in body


# ---------------------------------------------------------------------------
# E3 -- the ordinary opening state is not an error
# ---------------------------------------------------------------------------


def test_nothing_drafted_yet_is_the_ordinary_opening_state_and_not_an_error():
    """**`E3`**, and `0143`'s rule, which is `0035` decision 5's one pane over.

    `GET /sitl/cases` answers `404` on a fresh install and that is the state
    every reader meets first. Its sibling refusal -- the file is there and is
    not a case set -- is **also** a `404` and IS something a person must act on.
    The two are separated by CODE and not by status (`0032` decision 1), so a
    page that branched on the status would report the ordinary opening state as
    a failure and make every fresh install look broken.
    """
    body = _function_body(_script_text(), "loadSitlCases")

    assert "ERR_SITL_CASES_NOT_FOUND" in body, (
        "the pane cannot tell 'nothing drafted yet' from 'the file will not "
        "parse'; both are 404s and only the code separates them"
    )

    # The ordinary state reaches the STATUS line and the error box is not
    # touched on that branch. Located by slicing at the code test, because what
    # matters is which of the two branches the writes are in.
    split = body.index("ERR_SITL_CASES_NOT_FOUND")
    ordinary = body[split : body.index("setStatus(CASES_JOB, \"Not loaded.\")")]
    assert "setJobError" not in ordinary, (
        "the ordinary opening state writes the journey's error box"
    )
    assert "No cases are stored yet" in ordinary
    assert "renderSitlCases(emptySitlCaseSet())" in ordinary, (
        "a fresh install is left with no shape in the editor to fill in"
    )

    # And the OTHER 404 does reach the box, with the table's own sentence.
    assert "refusalMessage(" in body[body.index('setStatus(CASES_JOB, "Not loaded.")'):]

    # The seed document is a real one: SitlCaseSet.source is required with a
    # minimum length of one, so an empty string here would be a 422 the first
    # time anyone pressed Save on an untouched page.
    seed = _function_body(_script_text(), "emptySitlCaseSet")
    for field in ("approval", "source", "cases"):
        assert field in seed, f"the seeded document omits {field}"
    assert "source" in SitlCaseSet.model_fields
    assert SitlCaseSet.model_fields["source"].is_required()


# ---------------------------------------------------------------------------
# E4 -- approval is a field on a document, not an operation on a resource
# ---------------------------------------------------------------------------


def test_saving_stores_a_draft_and_approval_shows_the_whole_document_first():
    """**`E4`**, `0101` decision 3's shape and the requirements pane's precedent.

    Three properties, and the third is the one an edit is most likely to get
    wrong:

    - **A save always stores a draft**, whatever the editor says. The backend
      would accept an approved document on this path -- it is the one operation
      in the product that may store one -- which is exactly why the save path
      refuses to send one.
    - **Approve shows the WHOLE set** as it will be stored, not a summary.
    - **What is posted is what was SHOWN.** The pending document is held in a
      variable, so an edit made while the confirmation is open cannot be
      approved without ever having been seen. A re-read of the editor at the
      moment of the Yes press would pass a presence-only check and break that.
    """
    script = _script_text()

    save_body = _function_body(script, "saveSitlCases")
    assert 'doc.approval = "draft"' in save_body, (
        "the save path can send an approved document"
    )

    confirm_body = _function_body(script, "showSitlCasesConfirm")
    assert 'doc.approval = "approved"' in confirm_body
    assert "pendingCaseApproval = doc" in confirm_body
    assert "JSON.stringify(doc, null, 2)" in confirm_body, (
        "the confirmation shows something other than the whole document"
    )

    yes_body = _function_body(script, "sitlCasesApproveConfirmed")
    assert "pendingCaseApproval" in yes_body
    assert "readEditedSitlCases" not in yes_body, (
        "the approve press re-reads the editor, so an edit made while the "
        "confirmation was open would be approved without being shown"
    )

    # The editor holds the DOCUMENT, not a rendering of it -- which is what
    # makes the property above a fact about the page rather than a claim about
    # its internals.
    assert 'el("sitl-cases-editor").value = JSON.stringify(doc, null, 2)' in (
        _function_body(script, "renderSitlCases")
    )


def test_the_page_declares_no_approve_route_and_reaches_no_such_address():
    """**`E4`'s other half**, `0146` standing obligation 2, **due here**.

    There is no approve route and none is owed (`0101` decision 3): approval is
    a field on a document a person composed, posted through the replace path,
    which is the only operation in the product that may store an approved set.
    `case_store.write_reviewed` keeps its single caller, and this page must not
    grow a second address that looks like an operation on a resource.

    Asserted from BOTH sides -- what the application declares and what this
    script reaches for -- because either alone would pass while the other was
    wrong.
    """
    script = _script_text()
    declared = set(app.openapi()["paths"])

    for url in ("/sitl/cases", "/sitl/cases/generate", "/sitl/run", "/sitl/{job_id}/result"):
        assert url in declared, f"{url} is not a declared route"

    assert not [path for path in declared if "approve" in path], (
        "the application now declares an approve address; approval is a field "
        "on the document, not an operation on a resource"
    )

    assert 'var SITL_CASES_URL = "/sitl/cases";' in script
    assert 'var SITL_CASES_GENERATE_URL = "/sitl/cases/generate";' in script
    assert 'var SITL_RUN_URL = "/sitl/run";' in script
    assert 'var SITL_RUN_RESULT_URL = "/sitl/{job_id}/result";' in script

    # Exactly two addresses under the cases prefix, and neither is an approve.
    cases_urls = set(re.findall(r'"(/sitl/cases[^"]*)"', script))
    assert cases_urls == {"/sitl/cases", "/sitl/cases/generate"}, sorted(cases_urls)

    # And both write paths post to the replace address rather than anywhere
    # else, which is what keeps write_reviewed's single caller single.
    assert "postJson(SITL_CASES_URL, token, doc)" in _function_body(
        script, "postSitlCases"
    )
    for name in ("saveSitlCases", "sitlCasesApproveConfirmed"):
        assert "postSitlCases(" in _function_body(script, name), name


# ---------------------------------------------------------------------------
# E5 -- 0152 decision 2's refusal, and DEF-67's page side
# ---------------------------------------------------------------------------


def test_a_set_with_duplicate_ids_is_refused_on_both_write_paths():
    """**`E5`**, `0152` decision 2's half that lands here, and `DEF-67`'s page side.

    A run keeps ONE recording per case id -- `run.py:1084` assigns
    `timelines[case.id]` -- and `run.py:1012` hands both results the same
    reference, so two cases sharing an id silently lose a recording while
    reporting both outcomes. Nothing in the backend refuses it: `write_reviewed`
    says in its own docstring that it makes no refusal of its own, and the
    approval gate compares by value down the tree and never by id. That is
    `DEF-67`, registered at this row's gate and **owned by `P16-M`**; this page
    cannot fix it and does not try.

    What it does is refuse to **create** the shape. With no import panel yet the
    one producer of a duplicate is a hand-edit of the editor, which is exactly
    why the refusal belongs here while `0152` decision 2's append and renumber
    land in `P16-I4` with the importer that drives them -- shipping a renumber
    helper here would be a function with no caller.

    **On BOTH write paths.** Save and Approve are two buttons but one operation
    as far as the store is concerned, so a refusal on one of them is a rule with
    a way round it. And the refusal NAMES the repeated id: a refusal that will
    not say which id it means sends the reader back to re-read a document they
    have already read once.
    """
    script = _script_text()

    checker = _function_body(script, "repeatedCaseId")
    assert "Object.prototype.hasOwnProperty.call(seen, id)" in checker, (
        "the duplicate check tests a plain object for truthiness, so a case "
        "whose id is `constructor` collides with Object.prototype and is "
        "refused as a duplicate of nothing"
    )
    assert "return id;" in checker, "the check does not return the repeated id"

    for name in ("saveSitlCases", "showSitlCasesConfirm"):
        body = _function_body(script, name)
        assert "repeatedCaseId(" in body, (
            f"{name} stores a set without checking that its ids are distinct; "
            "one of the two write paths would be a way round the rule"
        )
        assert body.index("repeatedCaseId(") < body.index("doc.approval"), (
            f"{name} checks for duplicates after deciding the approval state"
        )
        assert "sitlCasesDuplicateRefusal(" in body

    refusal = _function_body(script, "sitlCasesDuplicateRefusal")
    assert "+ id +" in refusal, "the refusal does not name the repeated id"
    assert "setJobError(" in refusal


# ---------------------------------------------------------------------------
# E6 -- the run sends what the store holds
# ---------------------------------------------------------------------------


def test_the_run_sends_stored_cases_and_never_the_editors_contents():
    """**`E6`**, and `0144` decision 2 read from the page's side.

    `SitlRunRequest` carries the cases **inline** and the executor compares
    every posted case against the stored approved set by value down the whole
    tree. So a pane that posted the textarea would get a `202` and then be
    refused from inside the job as unapproved -- a refusal that arrives after
    the run has already been accepted, which is the worst possible place for
    one, and one that no route test in this repository could catch because both
    bodies are perfectly valid requests.

    Three assertions, and the third is the one that makes the first two hold:
    the run reads the stored set, it does not read the editor, and the variable
    holding the stored set is **only ever assigned the payload of a read or of a
    write**. Both of those payloads ARE the stored document; anything else
    assigned there would quietly make the first two assertions vacuous.
    """
    script = _script_text()
    body = _function_body(script, "startSitlRun")

    assert "sitlStoredCases" in body
    assert 'sitlStoredCases.approval !== "approved"' in body, (
        "the run does not require the store to say approved, so it would send "
        "a draft and be refused after the job was accepted"
    )
    for forbidden in ("readEditedSitlCases", "sitl-cases-editor"):
        assert forbidden not in body, (
            f"startSitlRun reads {forbidden}; the run must send what the store "
            "holds, not what the textarea holds"
        )

    assignments = re.findall(r"sitlStoredCases = ([^;]+);", script)
    assert assignments, "nothing ever assigns the stored set"
    assert set(assignments) <= {"result.payload", "null"}, (
        f"the stored set is assigned from {sorted(set(assignments))}; only a "
        "read's or a write's payload IS the stored document"
    )

    # The body is exactly what the request model declares, and the optional key
    # is LEFT OUT rather than sent as null: extras are forbidden and so is a
    # null there (0144 decision 10).
    run_body = _function_body(script, "sitlRunBody")
    assert set(SitlRunRequest.model_fields) == {"target_id", "cases", "deploy_job_id"}
    assert "target_id: targetId" in run_body
    assert "cases: cases" in run_body
    assert "if (deployJob) {" in run_body, (
        "an empty deploy box would post deploy_job_id anyway"
    )
    assert "null" not in run_body

    assert "pollJob(RUN_JOB," in body


# ---------------------------------------------------------------------------
# E7 -- every field of the result reaches the page
# ---------------------------------------------------------------------------


def test_every_field_of_the_run_result_reaches_the_results_view():
    """**`E7`.** Taken from the Pydantic models rather than a hand-written list.

    A hand-kept list shrinks silently -- that is `test_no_new_view_uses_inner_
    html`'s known shape and `P16-G`'s AST allowlist's -- and a field the render
    functions never mention is a field the engineer never sees, which `0114`
    finding C already cost this project once.
    """
    drawn = _render_text(_script_text(), RESULT_RENDERERS)

    for model in (SitlRunResult, SitlResult, SitlObservation):
        for field in model.model_fields:
            assert re.search(rf"\.{field}\b", drawn), (
                f"the results view never reads {model.__name__}.{field}"
            )

    # The status is not merely read, it is DISTINGUISHED: pass, fail and error
    # are three different outcomes and drawing them identically would make the
    # view a list of case ids.
    classes = _function_body(_script_text(), "sitlResultClass")
    for status in ("pass", "fail"):
        assert f'"{status}"' in classes


def test_the_results_view_never_coerces_a_value_or_resolves_a_timeline():
    """**`E7`'s two refusals**, `0145` and `0144` decision 10.

    **`value` is rendered as text.** `SitlObservation.value` is typed `Any` and
    may be the *string* `"NaN"`, `"Infinity"` or `"-Infinity"`: `run.py:828-831`
    converts a non-finite float to one of those three because JSON carries none
    of them as a number. `Number()` anywhere on that path would turn all three
    into something no controller ever reported.

    **`timeline_ref` is a path to show, never a URL to fetch.** Nothing in the
    product resolves it -- there is no read address for a timeline at all -- so
    an anchor here would be a link the browser silently refuses, which `0026`'s
    rule says is worse than a path plainly printed. Same shape as the deploy
    panel's staging folder, one control up.

    **And `error` says what it can mean.** `SitlResult` carries `pass`, `fail`
    or `error` and no message field, and the difference between a failed
    expectation and a tool that gave up on a timing deadline lives only in that
    unreadable timeline. Printing one word and letting the reader assume the
    wrong one is the failure this asserts against.
    """
    script = _script_text()
    drawn = _render_text(script, RESULT_RENDERERS)

    assert "Number(" not in drawn, (
        "the results view coerces a value; the strings NaN, Infinity and "
        "-Infinity are legal on that field and would not survive it"
    )
    for forbidden in ('createElement("a")', "file://", ".href", "window.open", "fetch("):
        assert forbidden not in drawn, (
            f"the results view builds {forbidden}; timeline_ref has no read "
            "address and must not be dressed as something clickable"
        )

    observed = _function_body(script, "sitlObservedValue")
    assert "String(value)" in observed
    assert "Number" not in observed

    assert 'result.status === "error"' in _function_body(script, "appendSitlResultCase")
    assert "SITL_RESULT_ERROR_TEXT" in _function_body(script, "appendSitlResultCase")
    # The WHOLE declaration, not its first fragment: the sentence is built by
    # concatenation across three lines and a pattern anchored on one quoted run
    # would read only the first of them and report the rest as absent.
    error_text = re.search(r"var SITL_RESULT_ERROR_TEXT =(.*?);", script, re.S)
    assert error_text and "timing deadline" in error_text.group(1), (
        "the error row does not say that `error` can mean a deadline rather "
        "than a failed expectation"
    )

    # And the whole view is textContent, like everything else on this page.
    assert "innerHTML" not in drawn
    assert "innerHTML" not in _render_text(script, CASE_RENDERERS)


# ---------------------------------------------------------------------------
# E8, E16, E17 -- the run's Cancel
# ---------------------------------------------------------------------------


def test_the_run_cancel_is_confirmed_and_never_renders_cancelled_from_its_own_answer():
    """**`E8`**, `0152` decision 4, and `DEF-66` one journey over.

    Two properties and both are decisions rather than taste.

    **It is confirmed, and the deploy's is not.** `0151` recorded that
    cancelling a deploy destroys nothing. Cancelling a run destroys nothing
    either **but it leaves something**: the executor's checkpoint sits at the
    top of the per-case loop, so a cancel takes effect *between* cases and the
    controller keeps whatever the last completed case wrote. The confirmation
    says that in words, and one click with no confirmation was offered on the
    deploy's precedent and declined on exactly that ground.

    **It never renders `cancelled` from the answer to its own request.** A
    cancelled *running* job answers `running` with the flag set and turns
    `cancelled` at its next checkpoint (`0151` decision 3), so the page holds
    *stopping* itself and keeps polling. Rendering the response's state as the
    outcome would rebuild on the page the exact lie the backend stopped telling
    at `P16-I2`.
    """
    script = _script_text()
    served = _served_page()
    section = _section_six(served)

    # The button opens the panel. ONLY the panel's Yes reaches the sender.
    opener = re.search(
        r'el\("sitl-run-cancel"\);\s*if\s*\([^)]*\)\s*\{\s*'
        r'\w+\.addEventListener\("click",\s*(\w+)\)',
        script,
    )
    assert opener, "nothing wires the run's Stop button"
    assert opener.group(1) == "showSitlRunConfirm", (
        f"the run's Stop is wired to {opener.group(1)}, which would send "
        "without the confirmation 0152 decision 4 required"
    )
    sender = re.search(
        r'el\("sitl-run-confirm-yes"\);\s*if\s*\([^)]*\)\s*\{\s*'
        r'\w+\.addEventListener\("click",\s*(\w+)\)',
        script,
    )
    assert sender and sender.group(1) == "cancelSitlRunConfirmed"

    # The confirmation says what a stopped run leaves behind. That sentence is
    # the decision, so it is pinned rather than left to a later tidy-up.
    assert "between cases" in section
    assert "keeps whatever the last completed case wrote" in section

    body = _function_body(script, "cancelSitlRunConfirmed")
    assert "jobCancelUrl(" in body, "the run's Cancel posts somewhere else"
    assert "sitlRunStopping = true" in body
    assert "SITL_RUN_STOPPING_TEXT" in body
    assert '"cancelled"' not in body, (
        "the cancel path names the terminal state; a running job answers "
        "`running` with the flag set and only the poller may say otherwise"
    )
    # Stronger than the literal above, and it is the assertion that actually
    # holds the property: the ONLY status this path may write is the page's own
    # STOPPING sentence. A cancel that reported any outcome from the answer to
    # its own request would be DEF-66 rebuilt here, whatever words it chose --
    # and the literal check alone would pass for every phrasing that did not
    # happen to be the bare token.
    statuses = re.findall(r"setStatus\(\s*RUN_JOB,\s*([^)]+)\)", body)
    assert statuses == ["SITL_RUN_STOPPING_TEXT"], (
        f"the cancel path writes {statuses}. The only honest thing it can say "
        "from its own request's answer is that a stop was asked for: the row "
        "still reads `running` and the poller is what may say otherwise "
        "(0151 decision 3)"
    )
    assert "result.status === 409" in body, (
        "a run that finished between the press and the ask is reported as a "
        "failure of something"
    )

    stopping = re.search(r'var SITL_RUN_STOPPING_TEXT =\s*\n?\s*"([^"]+)', script)
    assert stopping and "Stopping" in stopping.group(1), stopping


def test_the_run_cancel_is_retired_the_moment_the_job_stops():
    """**`E8`'s second half and `E17`'s**, decided in flight at `0153` decision 4.

    The control must be absent while no run is running, and that has to hold for
    a run that **failed** or was **cancelled** as much as one that succeeded.
    `finishJob` calls `onSucceeded` on `succeeded` alone and writes the error box
    otherwise, so a Cancel retired from `onSucceeded` would stay on screen
    forever after any other ending -- answering `409` on every press.

    `onProgress` is the only hook that fires there: `pollJob` invokes it at
    `renderJob`'s call site, which is reached on **every** tick including
    terminal ones. That is what the hook was built for at `0151` decision 4, and
    this journey is its second use. The brief predicted neither new journey
    would need it; `0153` decision 4 records the correction.
    """
    script = _script_text()
    served = _served_page()

    # AMENDED AT `P16R-I`, not weakened. The terminal reset moved out of the
    # tick and into `stopSitlRunControls` so pollJob's two error exits can
    # reach the same reset (`P16M6-01`). Every property this pin asserted is
    # still asserted, now through the function that performs it.
    tick = _code_only(_function_body(script, "sitlRunTick"))
    assert "TERMINAL_STATES.indexOf(job.state) !== -1" in tick
    assert "stopSitlRunControls()" in tick, (
        "the tick's terminal branch no longer reaches the stop reset"
    )
    stop = _code_only(_function_body(script, "stopSitlRunControls"))
    assert "showSitlRunCancel(false)" in stop, (
        "nothing retires the Stop button when the job reaches a terminal "
        "state, so it would stay on screen answering 409 on every press"
    )
    assert "hideSitlRunConfirm()" in stop, (
        "a confirmation left open over a job that has already stopped would "
        "offer to stop nothing"
    )
    assert "sitlRunJobId = null;" in stop
    assert "sitlRunStopping = false;" in stop
    assert "showSitlRunCancel(true)" in tick
    assert "sitlRunStopping" in tick

    # Hidden in the served bytes, and given an explicit display rule rather than
    # relying on which of the user-agent's and this sheet's wins. Its OWN rule:
    # appending to the deploy's would have destroyed a literal that file asserts
    # (0153 decision 2).
    assert re.search(r'<button id="sitl-run-cancel"[^>]*\shidden', served), (
        "the Stop button is served visible with no run running"
    )
    assert "#sitl-run-cancel[hidden] { display: none; }" in served
    assert "#sitl-deploy-cancel[hidden] { display: none; }" in served, (
        "the deploy's own display rule was edited; 0153 decision 2 required "
        "this block to take a rule of its own precisely so it would not be"
    )


def test_the_run_journey_declares_the_hook_and_the_cases_draft_does_not():
    """**`E17`.** The hook is taken where it is needed and nowhere else.

    A descriptor key is additive and optional (`0151` decision 4), so a journey
    that does not need it omits it. The cases draft is one model call reporting
    itself through the ordinary tick and declares none; the run needs to retire
    a control on a terminal state and declares one. The set is asserted exactly,
    so a journey that takes the hook without a reason meets this line.

    **Amended at `P16-I4`** (`0155` decision 4, pins 4 and 5). `REPLAY_JOB`
    joins the hook set, and it moves ONLY because `0155` decision 2 gave the
    import a Stop: the reason is the eighth descriptor's reason exactly, which
    is that `finishJob` calls `onSucceeded` on `succeeded` alone, so a control
    retired from there would survive a failed or cancelled job forever. This
    test's NAME stays true and is not renamed -- the run does declare the hook
    and the cases draft still does not -- and what moves is the set and the
    count, neither of which is in the name.

    Both halves are page-wide facts asserted inside a module named for one
    panel, which is `0153` standing obligation 3 holding for a fourth time.
    They stay here rather than moving because this is where `0153` decision 2
    put them, and `P16-I4` opens exactly these two lines and the cancel set
    below rather than the module.
    """
    script = _script_text()

    assert "onProgress" in _descriptor_body(script, "RUN_JOB")
    assert "onProgress" not in _descriptor_body(script, "CASES_JOB"), (
        "the cases draft declares a hook it has no use for"
    )

    descriptors = re.findall(r"var\s+(\w+_JOB)\s*=\s*\{", script)
    with_hook = [
        name for name in descriptors if "onProgress" in _descriptor_body(script, name)
    ]
    assert sorted(with_hook) == ["DEPLOY_JOB", "REPLAY_JOB", "RUN_JOB"], with_hook

    # One poller, nine journeys, still no second polling loop.
    assert len(re.findall(r"^function pollJob\(", script, re.M)) == 1
    assert len(descriptors) == 9, descriptors


def test_every_cancel_control_on_the_page_is_one_a_record_authorised():
    """**`E16`**, and `0153` decision 2 is why it lives here.

    This claim used to be an exact set of two asserted inside
    `test_ui_sitl_deploy.py`, under a name saying the deploy was the only
    journey with a cancel control. `0152` decision 4 made that false on purpose,
    and bumping the number under that name would have deleted the claim while
    the test went on passing -- the failure this repository calls weakening. So
    the claim **moved** to the module of the row that changed it, which is
    `0151` decision 5 item 3's own precedent used a second time.

    Written as an exact set rather than a count, and each control carries the
    record that authorised it: a fourth added without one meets this wall, and a
    *renamed* one does not slip past. Retrofitting Stop to the remaining four
    journeys is still a candidate row and not this block's diff.

    Note for whoever adds the ninth journey: this pin holds an exact claim with
    **no integer in it**, which is precisely why a sweep for moved counts walked
    past its predecessor and this block halted. `0153` standing obligation 2.

    **The ninth journey arrived at `P16-I4` and the note did its job** (`0155`
    decisions 2 and 4, pin 6). `0155` standing obligation 1 in `0153` -- whether
    the import gets a Stop -- was put at that row's gate rather than answered in
    flight, the answer was yes and one click, and the set goes to four with the
    fourth entry naming `0155` by number. **It was not bumped blind**, which is
    the property `0153` decision 2 built this set to have: an entry cannot join
    without a record beside it, and a renamed control does not slip past.

    Retrofitting a Stop to the remaining four journeys is still `0151` standing
    obligation 3's candidate row, now minus the run and minus the import. Four
    is the number this file records, not a direction of travel.
    """
    served = _served_page()

    controls = set(re.findall(r'<button id="([a-z-]*cancel[a-z-]*)"', served))
    assert controls == set(AUTHORISED_CANCEL_CONTROLS), (
        "the page's cancel controls have changed: "
        f"{sorted(controls)}. Every one of them needs a record, and the "
        "reasons the four authorised ones exist are written beside them at "
        "the top of this module"
    )


# ---------------------------------------------------------------------------
# E11, E12 -- the file's consistencies, asserted rather than assumed
# ---------------------------------------------------------------------------


def test_the_page_stays_es5_after_the_cases_pane():
    """**`E12`**, and `F17`. Held by nothing but convention until `P16-I2`.

    `app.js` is pure ES5: not one `const`, not one `let`, not one arrow
    function, against several hundred `var` statements. **Preflight runs no
    JavaScript linter**, so a block written in modern JS would pass every gate in
    this repository and break the file's one consistency -- and this block adds
    roughly a thousand lines to it, the largest single opportunity that
    convention has ever had to break.

    The empty result is the passing result here, which is worth saying plainly
    because a search that finds nothing is exactly what a broken search looks
    like: the `var` count below is what makes the pin non-vacuous.
    """
    script = _script_text()

    assert not re.findall(r"^\s*(?:const|let)\s", script, re.M), (
        "app.js has gained a const or let declaration"
    )
    assert "=>" not in script, "app.js has gained an arrow function"
    assert len(re.findall(r"^\s*var\s", script, re.M)) > 440, (
        "the pin is vacuous: app.js barely uses var either"
    )

    # Pure ASCII, which the file's own header claims and which matters because
    # it is served as application/javascript with NO charset parameter, so its
    # bytes are decoded by the browser's fallback rules. Checkout-independent: a
    # CR is below 128 either way, so this asserts nothing about line endings
    # (`DEF-65` -- a test may not assert what a checkout does to a file).
    assert not [byte for byte in APP_JS.read_bytes() if byte > 127], (
        "app.js is no longer ASCII"
    )


def test_this_block_coins_no_error_code_and_adds_no_storage_key():
    """**`E11`'s half that belongs beside the pane it is about.**

    *"We did not touch it"* and *"it still holds"* are different claims (`0146`
    decision 5). All four addresses this pane calls were declared and behind the
    token before it existed, every code they can raise already carries a
    sentence -- nineteen `ERR_SITL_CASES_` and `ERR_SITL_RUN_` between them plus
    the three the result address needs, all in place since `P16-E` and `P16-G` --
    and nothing here is asked to be remembered between sessions, so no
    browser-storage key joins the four. `0042` decision 6's rule is that a key
    must be a standing preference the operator was **asked** about, and nothing
    at this block's gate was.

    The exact counts live in `test_ui_generate.py`, where the names are about
    the census and the storage keys. What is asserted here is the narrower fact
    those two cannot state: that this block's own code is the reason they did
    not move.
    """
    script = _script_text()

    for function_name in (
        "startSitlCasesDraft",
        "loadSitlCases",
        "postSitlCases",
        "saveSitlCases",
        "showSitlCasesConfirm",
        "sitlCasesApproveConfirmed",
        "startSitlRun",
        "cancelSitlRunConfirmed",
        "readSitlRunResult",
        "sitlRunTick",
    ):
        assert "ERROR_HELP" not in _function_body(script, function_name), function_name

    keys = set(re.findall(r'"(automationai\.[a-z-]+)"', script))
    assert len(keys) == 4, sorted(keys)
    for function_name in ("startSitlCasesDraft", "startSitlRun", "saveSitlCases"):
        assert "remember(" not in _function_body(script, function_name)

    # The two panes write into their OWN journey's boxes and never each
    # other's. The collision check in test_ui_generate.py proves no two
    # descriptors share an element; this proves the functions obey it.
    for name, journey in (
        ("loadSitlCases", "CASES_JOB"),
        ("postSitlCases", "CASES_JOB"),
        ("startSitlCasesDraft", "CASES_JOB"),
        ("startSitlRun", "RUN_JOB"),
        ("cancelSitlRunConfirmed", "RUN_JOB"),
        ("readSitlRunResult", "RUN_JOB"),
    ):
        body = _function_body(script, name)
        other = "RUN_JOB" if journey == "CASES_JOB" else "CASES_JOB"
        assert other not in body, f"{name} writes into {other}'s boxes"


def test_the_poller_runs_the_run_stop_hook_on_every_exit():
    """**`P16M6-01`, with `P16M7-04` confirming its page half.**

    `pollJob` ends a journey on three paths and ran a journey hook on only one
    of them. The fatal 401/404 refusal and the `POLL_MAX_ERRORS` give-up each
    called `releaseButton` and returned without ever reaching `renderJob`,
    where `onProgress` is invoked -- so the run's Stop control survived
    those exits with its job id still set, and a press then posted a cancel
    that no poller was following. Five consecutive unreachable polls is a
    backend restart mid-run, which is the ordinary way to reach it.

    The hook's own contract already claimed the opposite in prose: it is
    reached on every tick "so a journey can also use it to retire a control the
    moment its job stops", and `RUN_JOB` declares it for exactly that.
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
            "a dead poll leaves the run Stop on screen"
        )

    # The run declares the hook, and it lands on the SAME reset the tick
    # uses -- one place, so the two cannot drift apart.
    opening = re.search(r"var RUN_JOB\s*=\s*\{", script)
    assert opening, "app.js declares no RUN_JOB"
    body = _code_only(_balanced(script, opening.end()))
    assert "onStopped:" in body, (
        "RUN_JOB declares no stop hook, so pollJob's exits have nothing "
        "to run for it"
    )
    assert "stopSitlRunControls()" in body

    stop = _code_only(_function_body(script, "stopSitlRunControls"))
    assert "showSitlRunCancel(false)" in stop, (
        "the stop reset does not retire the Stop control"
    )
    assert "hideSitlRunConfirm()" in stop, (
        "the confirmation survives a dead poll, offering to stop a run "
        "nothing is following"
    )



def test_a_tick_never_re_enables_a_run_stop_the_press_disabled():
    """**`P16M7-07`.** A tick must not undo the press.

    `showSitlRunCancel(true)` set `button.disabled = false` unconditionally and every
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

    show = _code_only(_function_body(script, "showSitlRunCancel"))
    assert "sitlRunStopping" in show, (
        "showSitlRunCancel re-enables the button without consulting the stopping "
        "flag, so the next tick undoes the disable the press set"
    )
    assert re.search(r"if \(on && !sitlRunStopping\)", show), show

    # The press is what sets the flag and the disable together.
    press = _code_only(_function_body(script, "cancelSitlRunConfirmed"))
    assert "button.disabled = true;" in press
    assert "sitlRunStopping = true;" in press

    # ... and the refusal arm is what restores both, in that order.
    assert "sitlRunStopping = false;" in press
    assert "button.disabled = false;" in press

    # The run's second half: its confirmation panel asked only whether a job
    # was running, so a second press re-opened it over a run already stopping.
    confirm = _code_only(_function_body(script, "showSitlRunConfirm"))
    assert "sitlRunStopping" in confirm, (
        "the confirmation opens over a run that is already stopping, and the "
        "second cancel it offers answers ok or 409 with nothing to show"
    )



def test_the_cases_editor_refuses_a_json_primitive_with_a_sentence():
    """**`P16M7-06`, `P16M6-02`'s twin.** A JSON primitive gets a sentence, not a `TypeError`.

    `JSON.parse` returns a PRIMITIVE for `5`, `"abc"` and `true`, and every one
    of those is TRUTHY -- so the callers' `if (!doc)` let it straight through
    and the assignment that follows threw `TypeError` under the file's
    `"use strict"`. The press did nothing visible at all: no sentence, no
    stored document, nothing in the error box.

    `0`, `""` and `false` are falsy and already reached a sentence, which is
    why this reads as working until someone types a number that is not zero.

    An array is refused with them: it survives the assignment, serialises back
    to `[]` and is refused on the wire instead -- a silent wrong answer rather
    than a loud one. So the guard is "a JSON object or nothing", and it lives
    in the READER so every caller inherits it rather than repeating it.
    """
    script = _script_text()

    # The premise: without strict mode the assignment would silently no-op
    # instead of throwing, and this pin would be about nothing.
    assert '"use strict";' in script

    reader = _code_only(_function_body(script, "readEditedSitlCases"))
    assert 'typeof parsed !== "object"' in reader, (
        "the reader returns whatever JSON.parse gave it, so a primitive still "
        "reaches an assignment that throws"
    )
    assert "parsed === null" in reader
    assert "Array.isArray(parsed)" in reader
    assert reader.count("return null;") == 2, (
        "the reader should refuse on exactly two paths -- the parse threw, or "
        "what it returned is not an object"
    )

    # Every caller inherits the guard and routes the refusal to the page's own
    # sentence. This is what makes the fix one guard rather than 3.
    for name in ("saveSitlCases", "showSitlCasesConfirm", "promoteSitlReplayCases",):
        caller = _code_only(_function_body(script, name))
        assert "readEditedSitlCases()" in caller, name
        assert "sitlCasesEditorRefusal()" in caller, (
            f"{name} does not show the editor refusal, so a refused document "
            "leaves the press doing nothing visible"
        )

    sentence = _code_only(_function_body(script, "sitlCasesEditorRefusal"))
    assert "not valid JSON" in sentence
    assert "sitl-cases-editor" in script
