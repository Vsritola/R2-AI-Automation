"""P9-H3: the pins for the ingest-findings line (`DEF-58`).

What these can and cannot prove, on `test_ui_workspace.py:1-18`'s pattern and
for the same reason: there is no JS runner anywhere in this repository and
`0018` constraint 3 forbids adding one, so **no test in this module proves
anything the page's script does at runtime**. Every assertion below is about
the *text* of a committed file or the *bytes* of a served response. They prove
the page ASKS for the findings and SAYS the answer; they never prove it SHOWS
it.

`DEF-58`'s gap was precisely that `GET /ingest/{project}/findings` had no
caller in the page, so the warning an ingest records -- and the stamped PLC
project names a generation will actually match -- were readable only by an API
client holding the session token. The fix is the asking: `DEF-52`'s surfacing
half again (`P8R-D`), and these pins are that module's pattern applied to
section 2.
"""

import re
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
UI_DIR = REPO_ROOT / "backend" / "app" / "ui"
APP_JS = UI_DIR / "app.js"
INDEX_HTML = UI_DIR / "index.html"
FINDINGS_ROUTE = REPO_ROOT / "backend" / "app" / "routes" / "findings.py"


def _script_text() -> str:
    return APP_JS.read_text(encoding="utf-8")


def _served_page() -> str:
    return client.get("/ui").text


def _balanced(script: str, start: int) -> str:
    """The text from `start` to the brace that closes the one before it.

    Brace-matched rather than regex-terminated, and the scanner skips over
    string literals, exactly as `test_ui_generate.py`'s copy does and for the
    same reason: a sentence is free to contain a brace, and a naive match
    would stop at it and silently see less than the file holds.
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
    assert opening, f"app.js declares no {name} descriptor"
    return _balanced(script, opening.end())


def test_the_findings_element_is_referenced_and_served() -> None:
    """Pins the new element against a stale or renamed page.

    The same shape as `#generate-context`'s pin: the element belongs to no
    journey, so the journey-element census cannot cover it, and without this
    pin the script could write to an id the page never serves while every
    other assertion stays green. `role="status"` because the line arrives
    asynchronously after the ingest finishes.
    """
    script = _script_text()
    served = _served_page()

    assert re.search(r'el\(\s*"ingest-findings"\s*\)', script), (
        "app.js never writes #ingest-findings"
    )
    assert re.search(
        r"""<p[^>]*\bid=["']ingest-findings["'][^>]*\brole=["']status["']""",
        served,
    ), "#ingest-findings is not served as a polite live region"

    claimed = re.findall(
        r'\b(?:statusId|errorId|trackId|barId|buttonId)\s*:\s*"([^"]+)"',
        script,
    )
    assert claimed, "no journey names any elements; this pin has gone vacuous"
    assert "ingest-findings" not in claimed, (
        "#ingest-findings is claimed by a journey descriptor; the findings "
        "line and the journey would overwrite each other"
    )


def test_the_ingest_success_path_asks_for_findings() -> None:
    """The asking is the fix, so the asking is what is pinned.

    `DEF-58` is closed by `INGEST_JOB.onSucceeded` calling the findings
    loader, and the loader deriving its path parameter from the job's own
    `result_ref` -- the value `ingest_task` returns, whose last segment is
    the directory name `warnings_for_project` keys on.
    """
    script = _script_text()

    loader = _function_body(script, "loadIngestFindings")
    ingest_job = _descriptor_body(script, "INGEST_JOB")

    assert "loadIngestFindings(" in ingest_job, (
        "INGEST_JOB.onSucceeded no longer asks for the ingest findings"
    )
    assert "result_ref" in loader, (
        "loadIngestFindings does not derive the project from job.result_ref"
    )
    assert '"/ingest/{project}/findings"' in loader, (
        "loadIngestFindings no longer carries the declared path verbatim"
    )
    assert re.search(
        r'\.replace\(\s*"\{project\}"\s*,\s*encodeURIComponent\(', loader
    ), "the project segment is not substituted URL-encoded"

    route = FINDINGS_ROUTE.read_text(encoding="utf-8")
    assert '"/ingest/{project}/findings"' in route, (
        "the backend route moved; the page's URL construction above is now "
        "aimed at a path the backend no longer serves"
    )


def test_the_findings_call_cannot_break_the_ingest_journey() -> None:
    """The design decision, made provable by reading -- `P8R-D`'s rule.

    The findings call is informational. Its handlers write #ingest-findings
    and nothing else: they never touch the ingest journey's status or error
    elements, never release its button, and never re-enter the poller, so a
    bug in an informational display cannot cost an ingest.
    """
    loader = _function_body(_script_text(), "loadIngestFindings")

    for forbidden in (
        "INGEST_JOB",
        "pollJob(",
        "releaseButton(",
        "setJobError(",
        "setStatus(",
        "loadGraph(",
    ):
        assert forbidden not in loader, (
            f"loadIngestFindings references {forbidden}; its handlers must "
            "write #ingest-findings and nothing else"
        )


def test_the_findings_message_names_the_wire_fields_it_renders() -> None:
    """The message renders the real wire shape, uncapped.

    The field names are asserted in both files so a rename on either side of
    the seam breaks this test rather than silently emptying the line. The
    no-`slice` assertion is the no-silent-caps rule: every warning the ingest
    recorded is rendered, because a capped list reads as "that is all there
    was" when it is not.
    """
    script = _script_text()
    message = _function_body(script, "ingestFindingsMessage")

    for field in ("stamped_projects", "warnings"):
        assert field in message, (
            f"ingestFindingsMessage never reads {field}"
        )
    for field in ("code", "file", "message"):
        assert re.search(rf"\.{field}\b", message), (
            f"ingestFindingsMessage never renders a warning's {field}"
        )
    assert ".slice(" not in message, (
        "ingestFindingsMessage caps the warning list; render all of them or "
        "say how many were withheld"
    )

    route = FINDINGS_ROUTE.read_text(encoding="utf-8")
    for field in ("stamped_projects", "warnings", "code", "message", "file"):
        assert re.search(rf"\b{field}\b", route), (
            f"the wire model no longer carries {field}; the page renders a "
            "field the backend does not send"
        )


def test_a_new_ingest_clears_the_stale_findings_line() -> None:
    """A findings line from the previous run must not outlive it.

    A stale "no warnings" sentence sitting beside a fresh failing ingest is a
    display that lies -- `DEF-34`'s shape -- so `startIngest` clears the
    element before it submits, alongside the error and progress resets it
    already performs.
    """
    body = _function_body(_script_text(), "startIngest")
    assert re.search(
        r'el\(\s*"ingest-findings"\s*\)\.textContent\s*=\s*""', body
    ), "startIngest does not clear #ingest-findings before submitting"
