"""P3-C2: the pins for the diff view and Apply (decision `0043`).

What these can and cannot prove, on `test_ui_workspace.py:1-18`'s pattern and
for the same reason. There is no JS runner anywhere in this repository and
`0018` constraint 3 forbids adding one, so **no test in this module proves
anything the page's script does at runtime**. Every assertion below is about
the *text* of a committed file or the *bytes* of a served response. What the
page actually does is proven by driving it, and that evidence is
`m2-p3c2-apply.txt` under the `OBSERVED:` designation the brief conferred.

**`test_the_page_ships_the_apply_and_diff_affordance` is the replacement pin.**
`test_ui_generate.py::test_this_block_ships_no_apply_or_diff_affordance`
asserted the exact opposite -- that no served id contained `apply` or `diff`
and that the script called neither path -- because its whole subject was that
`P3-C` shipped no such affordance one block early. This block ships it, so that
test's subject ceased to exist. It was deleted and this is what replaced it.
The order was red-first and deliberate: the pin below was written and watched
fail against a page that had no Apply *before* the negative one was removed,
so no window existed in which neither test said anything. `0043` decision 3 is
the record, because moving a pin and weakening a gate look identical in a diff.
"""

import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
UI_DIR = REPO_ROOT / "backend" / "app" / "ui"
APP_JS = UI_DIR / "app.js"

#: Both templated paths, held whole. `test_ui_workspace.py:70-85`'s `_resolve`
#: checks `literal in exact` first and `app.openapi()["paths"]` carries these
#: two verbatim, so each resolves as a whole literal. Assembling one from a
#: prefix and a trailing segment would put a quoted root-relative fragment in
#: the script that names nothing the application serves, and that pin would
#: fail on it correctly.
DIFF_URL = "/generate/{job_id}/diff"
APPLY_URL = "/generate/{job_id}/apply"


#: An element id the script reaches, either directly through `el(...)` or
#: through `showBox(...)`, which takes an id rather than a journey.
REACHED_ID = re.compile(r"""\b(?:el|showBox)\(\s*"([a-z0-9-]+)"\s*""")


def _script_text() -> str:
    return APP_JS.read_text(encoding="utf-8")


def _served_page() -> str:
    return client.get("/ui").text


def _balanced(script: str, start: int) -> str:
    """The text from `start` to the brace that closes the one before it.

    `test_ui_generate.py:60-87`'s scanner, and the same reasoning: a sentence
    is free to contain a brace -- both of this block's paths carry one -- and
    a regex-terminated match would stop at it and silently see less than the
    file holds.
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


def _between(served: str, start_id: str, end_id: str) -> str:
    """The served markup from one element's id attribute to another's.

    Bounded by two ids rather than by brace or tag matching, because HTML tag
    matching in a regex is the wrong tool and the only questions asked of this
    slice are about what a region does NOT contain.
    """
    start = served.find(f'id="{start_id}"')
    assert start != -1, f"the served page has no #{start_id}"
    end = served.find(f'id="{end_id}"', start)
    assert end != -1, f"the served page has no #{end_id} after #{start_id}"
    return served[start:end]


def test_the_page_ships_the_apply_and_diff_affordance():
    """The replacement for `P3-C`'s boundary pin. `0043` decision 3.

    Three assertions, mirroring the three the deleted test made and inverting
    each: the ids exist, a control is labelled Apply, and the script holds both
    templated paths whole.
    """
    served = _served_page()
    script = _script_text()

    ids = set(re.findall(r"""\bid=["']([^"']+)["']""", served))
    for required in ("diff-run", "diff", "apply-run", "apply-confirm", "apply-go"):
        assert required in ids, (
            f"the served page has no #{required}; the review-and-apply "
            "affordance this block exists to ship is not there"
        )

    labels = [
        re.sub(r"<[^>]+>", "", label).strip().lower()
        for label in re.findall(r"<button\b[^>]*>(.*?)</button>", served, re.S)
    ]
    assert any("apply" in label for label in labels), (
        f"no button on the page is labelled Apply; labels are {labels}"
    )

    for path in (DIFF_URL, APPLY_URL):
        assert path in script, (
            f"the script does not hold {path} whole. Both are declared in the "
            "frozen contract and must be substituted at call time, never "
            "assembled from a prefix and a trailing segment"
        )


def test_every_id_the_script_reaches_exists_exactly_once():
    """`0043`'s in-flight table, row 1.

    `el(id)` returns `document.getElementById`, which answers `null` for an id
    that is not there and the *first* match for an id that is there twice. Both
    are silent: the first throws deep inside a handler at click time, the
    second wires the button to whichever element happens to come first in the
    document. Nothing else in this repository can see either, and `P3-C`
    already hit the duplicate-id trap -- which is why the Generate control is
    `#generate-run` and not `#generate`.

    **Two populations, and the distinction is the pin's whole content.** Most
    ids are declared in the served markup. Three are not: `P3-B`'s inspector
    builds `#source`, `#source-caption` and `#source-lines` at runtime and
    reads them back, so they are legitimately absent from the document this
    test can see. Those are allowed *only* if the script itself assigns them,
    which is the thing that makes them real. An id in neither population is a
    typo that throws on a click, and this test is the only place it is visible.
    """
    script = _script_text()
    served = _served_page()

    reached = sorted(set(REACHED_ID.findall(script)))
    built = set(re.findall(r"""\.id = "([a-z0-9-]+)";""", script))

    assert reached, "the pin must not be vacuous: the script reaches no id"

    for element_id in reached:
        count = len(re.findall(rf"""\bid=["']{re.escape(element_id)}["']""", served))
        if element_id in built:
            assert count == 0, (
                f"#{element_id} is both served and built by the script, so a "
                "reader cannot tell which one el() returns"
            )
            continue
        assert count == 1, (
            f"the script reaches #{element_id}, which the served page carries "
            f"{count} times and the script never builds. Exactly one is "
            "required: zero throws at click time, two silently binds to "
            "whichever comes first"
        )

    # Non-vacuity for this block specifically: the loop above is satisfied by a
    # script that reaches nothing new.
    for element_id in ("diff-run", "diff", "diff-status", "diff-error",
                       "apply-run", "apply-bar", "apply-confirm",
                       "apply-confirm-files", "apply-go", "apply-cancel",
                       "apply-error", "applied"):
        assert element_id in reached, (
            f"the script no longer reaches #{element_id}, so this pin is not "
            "watching the section it was written for"
        )


def test_no_user_can_name_a_job_id_or_a_file_to_write():
    """`0043` decision 8, and the brief's fact 8.

    An id typed by hand would let someone apply an answer they never reviewed,
    which is the one thing the confirmation exists to prevent -- reached by a
    side door rather than through the gate. The same reasoning covers a typed
    file path: `ApplyRequest.files` may only ever hold strings the diff
    response gave this page.

    Section 5 therefore contains **no input of any kind**. That is a stronger
    assertion than "no input named job id" and it is the one worth making,
    because the defect is a field existing at all, not what it is called.

    **Amended at `P14-F2` (`0112` decision 1), not weakened.** `0111`
    decision 4 puts the two verification settings in section 5, beside the
    check they change, and they are the first typed fields ever to live here.
    The exception is exactly **one element wide** and is taken by id --
    `#verification-settings` is excised from the slice by name, never by tag,
    class or heuristic -- so a second panel added later inherits nothing and
    an input smuggled in under a different id still fails.

    **Amended again at `P16-I` (`0148` decision 1), not weakened.** The
    slice above used to run to the end of the document, which meant
    "section 5" only while `review` was the last section. `0146` decision 2
    authorised a sixth section after it, so the slice began sweeping in
    markup this pin was never written about and the setup panel's form
    fields tripped a check about the apply gate. Bounding it at `review`'s
    own closing tag makes the code check exactly what this docstring already
    says it checks. The teeth are unchanged and demonstrated below on the
    bounded form; what the bound stops watching -- section 6's five typed
    fields -- reaches `POST /config/sitl` and `POST /sitl/preflight` and
    nothing else, and the page-wide half is held by
    `test_the_apply_path_reads_no_typed_field_anywhere_on_the_page`, which
    `0148` decision 2 added in the same change for exactly this reason: a
    seventh section would otherwise be watched by nothing on this axis.

    The guarantee `0043` decision 8 recorded is untouched, and that was
    derived rather than assumed: `fetchDiff` and `applyConfirmed` read the
    `.value` of nothing at all, which
    `test_the_two_calls_are_keyed_by_the_remembered_job_id` below pins from
    the other side. Both new fields carry integers to a config path and go
    nowhere near a job id or a file list.

    And the pin's force is **demonstrated** rather than asserted in prose,
    because this module's own docstring is where the lesson that "moving a pin
    and weakening a gate look identical in a diff" is written down.
    """
    served = _served_page()

    start = served.find('<section id="review">')
    assert start != -1, "the served page has no review section"

    # Section 5 ends at its OWN closing tag. Until `P16-I` this slice ran to
    # the END of the document, which was the same thing only for as long as
    # `review` was the last section on the page -- true from `P1-G` until
    # `0146` decision 2 authorised a sixth. `0148` decision 1 bounds it.
    end = served.find("</section>", start)
    assert end != -1, "the review section is not closed"
    section_five = served[start : end + len("</section>")]

    # The bound is only correct while `review` nests no section of its own:
    # a nested `<section>` would make the find above stop at the INNER close
    # and silently shrink what this pin watches. A narrowed slice and a
    # weakened gate look identical in a diff, so the bound is pinned too.
    assert section_five.count("<section") == 1, (
        "the review section now nests a section of its own, so this pin is "
        "watching a slice that stops at the inner closing tag"
    )

    panel_start = section_five.find('<details id="verification-settings">')
    assert panel_start != -1, (
        "the verification settings panel is not in section 5, so this pin is "
        "carrying an exception for something that is not there"
    )
    panel_end = section_five.find("</details>", panel_start)
    assert panel_end != -1, "the verification settings panel is not closed"
    panel = section_five[panel_start : panel_end + len("</details>")]

    outside_the_panel = section_five.replace(panel, "")
    for tag in ("<input", "<textarea", "<select"):
        assert tag not in outside_the_panel, (
            f"section 5 carries a {tag} element outside the verification "
            "settings panel. Nothing a user types may reach a job id or the "
            "file list an apply is confirmed against"
        )

    # The exception is one element wide, and the two fields inside it are
    # named. A field added to the panel under a new id fails here until a
    # record widens this list, which is what keeps the door from becoming a
    # doorway.
    assert sorted(re.findall(r'<input id="([a-z0-9-]+)"', panel)) == [
        "verification-scan-time",
        "verification-timeout",
    ]

    # The pin still has teeth outside the panel, shown on a COPY of the
    # section rather than argued for. Nothing on disk moves; the point is the
    # check, not the page.
    smuggled = section_five.replace(
        '<button id="verify-run"', '<input id="job-id"><button id="verify-run"'
    )
    assert smuggled != section_five, "the probe did not modify the copy"
    assert "<input" in smuggled.replace(panel, ""), (
        "an input added to section 5 outside the panel is no longer visible "
        "to this pin"
    )


def test_the_two_calls_are_keyed_by_the_remembered_job_id():
    """`0043` decision 8's other half.

    The id is remembered where the answer is fetched and cleared when a
    generation starts. If either call read an id from anywhere else, the pin
    above would still pass while the guarantee it protects would be gone.
    """
    script = _script_text()

    assert re.search(r"^var reviewJobId = null;$", script, re.M), (
        "app.js declares no reviewJobId; the job id is page state and is "
        "declared once at module level"
    )

    for fetcher in ("fetchDiff", "applyConfirmed"):
        body = _function_body(script, fetcher)
        assert "reviewJobId" in body, f"{fetcher} is not keyed by reviewJobId"

    assert "reviewJobId = jobId" in _function_body(script, "readGeneratedCode"), (
        "the job id is not remembered where the answer is fetched"
    )
    assert "resetReview(" in _function_body(script, "startGenerate"), (
        "a new generation does not reset section 5, so a stale file list can "
        "outlive the answer it came from"
    )
    assert "reviewJobId = null" in _function_body(script, "resetReview")


def test_a_refused_generate_click_destroys_nothing():
    """`P15G-01` -- the page refuses before it destroys.

    What `startGenerate` clears is re-fetchable by nothing once it is gone:
    section 5's reset nulls the remembered job id, no element holds one
    (`0043` decision 8 forbids a typed id by design), and the answer, report,
    trace and diff are all keyed by it. So a click the page itself refuses --
    an empty prompt, a cleared token, no resolvable project, a scope with
    nothing selected -- must return before any of that is touched, or a
    mis-click prices the whole on-screen answer at one paid generation.

    There is no JS runner here (`0018` constraint 3), so the press is pinned
    the only way it can be: every refusal's own text sits before the first
    destroying call in the function body, and the refusals demonstrably exit,
    counted as `return;` statements above the first destroy. The pin above
    checks only that the reset is *present*; this one is what holds its
    *position*.
    """
    body = _function_body(_script_text(), "startGenerate")

    guards = (
        "Paste your session token",
        "Type what you want changed",
        "resolved.error",
        "This scope needs something selected",
    )
    destroys = (
        "resetAnswer(",
        "resetReview(",
        'el("generate-context").textContent = ""',
    )
    for guard in guards:
        assert guard in body, f"startGenerate no longer refuses on: {guard}"
    for destroy in destroys:
        assert destroy in body, f"startGenerate no longer clears: {destroy}"
        for guard in guards:
            assert body.index(guard) < body.index(destroy), (
                f"the refusal {guard!r} sits after {destroy!r}; a refused "
                "click destroys the on-screen answer again (P15G-01)"
            )
    assert body[: body.index("resetAnswer(")].count("return;") >= 4, (
        "the refusals no longer exit before the first destroying call"
    )


def test_the_apply_path_reads_no_typed_field_anywhere_on_the_page():
    """`0148` decision 2 -- the page-wide half of `0043` decision 8.

    `test_no_user_can_name_a_job_id_or_a_file_to_write` is STRUCTURAL and
    is bounded to section 5. That bound is correct -- it is what the pin was
    always about -- but it leaves a gap the unbounded slice had been closing
    by accident: a SEVENTH section added later could carry a field that
    reaches a job id or the file list, and no pin would see it.

    This one closes the gap from the other direction and does not care where
    on the page a field lives. `ApplyRequest.files` may only ever hold
    strings the diff response gave this page, and the job id may only ever
    be the one remembered where the answer was fetched. Both hold if the
    four functions on that path read no field value AT ALL -- which is what
    the sibling pin's docstring has claimed in prose since `P3-C2` while
    nothing asserted it.

    `resetReview` and `readGeneratedCode` are in the list because they are
    where the two pieces of state are SET; a read smuggled into either would
    poison what the other two then send, and checking only the senders would
    miss it.

    It sits here rather than beside the two pins it belongs with because
    both of their docstrings say "the pin above", and an insertion between
    them would silently re-point that phrase at this test.
    """
    script = _script_text()

    for fetcher in ("fetchDiff", "applyConfirmed", "readGeneratedCode",
                    "resetReview"):
        body = _function_body(script, fetcher)
        assert body, f"{fetcher} is not in app.js, so this pin watches nothing"
        assert ".value" not in body, (
            f"{fetcher} reads a field value. Nothing a user types may reach "
            "a job id or the file list an apply is confirmed against, and "
            "that holds wherever on the page the field was added"
        )


def test_the_comparison_renders_everything_a_container_carries():
    """`0043`'s in-flight table, row 3.

    Every field of `ContainerDiff` is read. `lines_added` and `lines_removed`
    are the only summary a reader gets before scrolling a long diff, `file` is
    what the confirmation will name, and `text_is_lossy` is Q4's whole subject.
    """
    body = _function_body(_script_text(), "renderContainer")

    for field in ("file", "lines_added", "lines_removed", "text_is_lossy", "diff"):
        assert re.search(rf"\.{field}\b", body), (
            f"renderContainer never reads {field}; the comparison is incomplete"
        )

    # As everywhere else on this page, and here most of all: a unified diff is
    # arbitrary bytes out of the engineer's own project.
    assert "innerHTML" not in body


def test_a_lossy_container_is_warned_about_and_stays_appliable():
    """Q4, `0043` decision 7. Exit criterion 5's machine half.

    Two halves, and the second is the one a later edit is likely to get wrong.
    The warning must exist *and* nothing may use `text_is_lossy` to withhold
    the file from the apply: `text_is_lossy` is a limit on reading the file for
    display, while the bytes to be written were proven to re-open losslessly
    before the response was assembled (`diff.py:80-83`, `0035` decision 4).
    """
    script = _script_text()
    body = _function_body(script, "renderContainer")

    guard = re.search(r"if\s*\(\s*container\.text_is_lossy\s*\)\s*\{", body)
    assert guard, "renderContainer does not branch on text_is_lossy"

    warning = _balanced(body, guard.end())
    assert "container-lossy" in warning, (
        "the lossy branch does not emit the warning element the stylesheet "
        "sets apart; a warning that reads as ordinary text is a footnote"
    )
    assert "still be applied" in warning, (
        "the lossy warning does not say the file can still be applied, which "
        "is the half of Q4's answer a reader needs"
    )

    # The second half. Anything that filtered on this field would silently
    # produce a files list the server did not compute -- an automatic
    # ERR_APPLY_CONFIRMATION_MISMATCH, blamed on the project having changed.
    for fetcher in ("renderDiff", "applyBody", "applyConfirmed", "showConfirm"):
        assert "text_is_lossy" not in _function_body(script, fetcher), (
            f"{fetcher} reads text_is_lossy. A display limit may not decide "
            "what is applied (0043 decision 7)"
        )


def test_the_confirmation_echoes_the_response_untouched():
    """Exit criterion 2, `0038` decision 1, `0043` decision 1 property 2.

    The highest-value pin in this module. `generate.py:603-614` recomputes the
    file list and refuses anything that is not exactly it, order included, so
    the page must carry the response's own array through to the request body
    without reordering, filtering or rebuilding it. A `.sort()` here would look
    tidy and would turn the safety check into a refusal on every multi-file
    apply.
    """
    script = _script_text()

    stored = re.search(
        r"reviewFiles = containers\.map\(function \(container\) \{\s*"
        r"return container\.file;\s*\}\);",
        script,
    )
    assert stored, (
        "renderDiff does not store the response's file array verbatim. It is "
        "containers.map(c => c.file) and nothing else -- not sorted, not "
        "filtered, not deduplicated"
    )

    body = _function_body(script, "applyBody")
    assert re.search(r"return \{ files: reviewFiles \};", body), (
        "the apply body is not the stored array as it stands. Anything "
        "between the two is a files list the diff response did not give"
    )

    for forbidden in (".sort(", ".filter(", ".reverse(", ".concat("):
        assert forbidden not in _function_body(script, "renderDiff"), (
            f"renderDiff calls {forbidden}, which would change the order or "
            "membership the server checks against"
        )

    # The confirm step renders the same array, so screen and body agree.
    assert "reviewFiles.forEach" in _function_body(script, "showConfirm"), (
        "the confirm step is not built from the stored file array"
    )


def test_the_confirm_step_offers_no_per_file_choice():
    """`0043` decision 2, and the brief's fact 3.

    A partial apply is not representable: the server refuses any list that is
    not the whole computed list. A checkbox beside each file would therefore
    produce a refusal every time it was used -- and that refusal is the one
    whose entire job is to mean "the project changed under you". Manufacturing
    false alarms in that channel is worse than the dead affordance `0042`
    decision 1 refused.
    """
    served = _served_page()
    confirm = _between(served, "apply-confirm", "apply-error")

    assert "checkbox" not in confirm, (
        "the confirm step carries a checkbox. There is no partial apply to "
        "select (generate.py:603-614)"
    )
    assert "<input" not in confirm

    normalised = " ".join(confirm.split()).lower()
    assert "whole or not at all" in normalised, (
        "the confirm step does not tell the reader the change is applied "
        "whole or not at all"
    )


def test_the_confirm_step_has_a_way_out_that_writes_nothing():
    """`0043` decision 1, property 4."""
    served = _served_page()
    confirm = _between(served, "apply-confirm", "apply-error")

    assert 'id="apply-cancel"' in confirm
    assert "cancel" in confirm.lower()

    handler = re.search(
        r"""el\("apply-cancel"\)""", _function_body(_script_text(), "start")
    )
    assert handler, "nothing wires the cancel control"


@pytest.mark.parametrize(
    ("phrase", "why"),
    [
        ("AUTOMATIONAI_DATA_DIR", "the backups sentence names no variable"),
        ("backups folder", "the backups sentence does not name the folder"),
        ("out of date", "nothing says the tool's picture of the project is stale"),
        ("section 2", "nothing tells the reader where to re-ingest"),
    ],
)
def test_the_after_write_report_says_all_three_things(phrase: str, why: str):
    """Q3, `0043` decisions 5 and 6. Exit criterion 4's machine half.

    Three sentences: the files, the backups, the stale index. The third earns
    its place because without it the refusal a second apply produces reads as
    a bug rather than as the tool protecting the engineer.
    """
    body = _function_body(_script_text(), "renderApplied")

    assert phrase in body, f"{why} (renderApplied, 0043 Q3)"


def test_the_report_promises_neither_a_path_nor_a_filename():
    """`0043` decision 6 -- the honesty rule, stated as a prohibition.

    The page cannot know where the data directory is: `AUTOMATIONAI_DATA_DIR`
    is server-side and `/settings` is a stub that persists nothing. And the
    backup filenames are digest-derived rather than recognisable
    (`apply.py`, `0038` decision 2). A sentence that implied either would send
    an engineer looking for something that is not there, in the one moment
    they are looking because they want a change undone.
    """
    body = _function_body(_script_text(), "renderApplied")

    assert "under generated names" in body, (
        "the report does not say the copies are stored under generated names, "
        "so a reader will look for the original filename"
    )
    for claim in ("C:\\\\", "/var/", "%APPDATA%", "~/"):
        assert claim not in body, (
            f"the report contains {claim!r}, which claims to know a live path"
        )


def test_both_controls_stand_down_after_a_successful_apply():
    """`0043` decision 5, and the in-flight table's row 5.

    The index goes stale the instant the write succeeds, so the pipeline both
    controls re-run raises `StaleLineMapError` and both would refuse. Compare's
    own sentence -- ask for a smaller change -- is good advice for the case it
    was written for and misleading here, and a control that can only produce a
    misleading refusal is worth disabling. They come back on a new generation.
    """
    script = _script_text()
    applied = _function_body(script, "applyConfirmed")

    for control in ("diff-run", "apply-run"):
        assert re.search(rf"""el\("{control}"\)\.disabled = true""", applied), (
            f"#{control} is not disabled after a successful apply"
        )

    reset = _function_body(script, "resetReview")
    for control in ("diff-run", "apply-run"):
        assert re.search(rf"""el\("{control}"\)\.disabled = false""", reset), (
            f"#{control} is never re-enabled, so one apply disables the page "
            "for every generation after it"
        )


def test_the_page_adds_no_new_browser_storage_key():
    """`0043` decision 8, mirroring `test_ui_generate.py`'s pin.

    Restated in this module rather than relied upon from that one, because the
    remembered job id is exactly the kind of state a later edit would decide to
    persist. It must not be: the two storages are already awaiting
    reconciliation under an open candidate row, and a fourth key makes that
    record harder to write, not easier.

    **Amended at `P13-H2` from three keys to four, not weakened** (`0102`
    decision 3, stored where `0103` decision 2 puts it). The sibling pin in
    `test_ui_generate.py` carries the full reasoning; what matters *here* is
    the thing this copy exists to guard, and it is **untouched**: the new key
    holds one of exactly two literals and the remembered job id still lives in
    page state alone. `test_the_two_calls_are_keyed_by_the_remembered_job_id`
    above is the assertion that would fail if that ever changed, and it did
    not move.
    """
    keys = set(re.findall(r'"(automationai\.[a-z-]+)"', _script_text()))

    assert keys == {
        "automationai.session-token",
        "automationai.window-size",
        "automationai.graph-view",
        "automationai.auto-check",
    }, keys


def test_the_generation_names_the_project_the_parser_stamped():
    """`0043` decision 9. The defect this block found by driving the page.

    `test_ui_generate.py::test_every_generation_names_a_project` pins that the
    field is *present*. It cannot pin that the value *resolves*, and `P3-C` had
    no comparison pane that could have noticed: a generation carrying section
    2's path field answers perfectly well and is then permanently
    un-comparable and un-appliable, because the diff and apply routes filter
    `nodes.project` -- which the parser stamps from the PLC project a file
    belongs to and which `apply.py:425-427` states is **not** the argument the
    ingest was called with. For the bundled corpus the two are `project` and
    `PlantLine_PLC`.

    So this pins the source of the value, which is the half that was wrong.
    """
    script = _script_text()
    body = _function_body(script, "startGenerate")

    assert "resolveGraphProject()" in body, (
        "startGenerate does not resolve the project from the code graph"
    )
    assert "project-path" not in body, (
        "startGenerate still reads section 2's path field for the project. "
        "That is the directory the ingest walked, not the PLC project a "
        "change resolves against (0043 decision 9)"
    )

    resolver = _function_body(script, "resolveGraphProject")
    assert "selectedId" in resolver and "node.project" in resolver, (
        "resolveGraphProject does not prefer the selected node's project"
    )


def test_an_ambiguous_project_is_refused_by_name():
    """`0043` decision 9's second half -- the operator's answer at the gate.

    A TwinCAT solution routinely holds several PLC projects. With nothing
    selected there is no honest way to choose between them, and choosing
    wrongly means overwriting files in the wrong PLC project. The bundled
    corpus has exactly one, so **this case cannot be observed here** and the
    test is the only thing watching it.
    """
    resolver = _function_body(_script_text(), "resolveGraphProject")

    guard = re.search(r"if\s*\(\s*found\.length > 1\s*\)\s*\{", resolver)
    assert guard, (
        "resolveGraphProject does not branch on more than one PLC project "
        "being present"
    )

    refusal = _balanced(resolver, guard.end())
    assert "error:" in refusal, "the ambiguous case does not refuse"
    assert "found.join(" in refusal, (
        "the refusal does not name the projects it found, so the reader is "
        "told no and not told what to pick between"
    )

    # The safe direction, stated as a prohibition: no branch may pick one.
    assert "found[0]" not in refusal, (
        "the ambiguous branch selects a project. Guessing here overwrites "
        "files in a PLC project the engineer did not choose"
    )


def test_nothing_writes_before_the_confirmation():
    """The order the brief required, expressed as a pin.

    Only one function may post to the apply path, and only the confirm step's
    own control may reach it. If `apply-run` called it directly, the confirm
    step would be decoration.
    """
    script = _script_text()

    callers = [
        name
        for name in re.findall(r"function\s+([A-Za-z_$][\w$]*)\s*\(", script)
        if "GENERATE_APPLY_URL" in _function_body(script, name)
    ]
    assert callers == ["applyConfirmed"], (
        f"the apply path is reached from {callers}; exactly one function may "
        "post to it, and it is the one the confirmation gates"
    )

    start_body = _function_body(script, "start")
    wiring = re.search(
        r"""el\("apply-run"\);.*?addEventListener\("click", (\w+)\)""",
        start_body,
        re.S,
    )
    assert wiring and wiring.group(1) == "showConfirm", (
        "the Apply control does not open the confirmation step; it must not "
        "reach the apply call directly"
    )
