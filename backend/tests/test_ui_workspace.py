"""P3-A: the pins for the workspace controls (decision `0039`).

What these can and cannot prove, stated here rather than left to be
rediscovered. There is no `package.json` and no JS runner anywhere in this
repository and `0018` constraint 3 forbids adding one, so **no test in this
module proves anything the page's script does at runtime**. Every assertion
below is about the *text* of a committed file or the *bytes* of a served
response.

That boundary bites harder here than it did at `P1-G`. `P1-G`'s unprovable
surface was "does a list render". This block's is "does the page authenticate,
submit, poll, stop at the right moment, and explain a refusal". The two pins
that carry real weight are the fetch-target resolution test -- a typo'd path is
the most likely defect in this block and the only one a static check can
actually catch -- and the terminal-state equality test, which pins the *list*
the script carries and never the loop that reads it. `0039` decision 2 and the
evidence file both say so in as many words.
"""

import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from starlette.routing import Mount

from backend.app.llm.provider import DEFAULT_TIMEOUT_SECONDS
from backend.app.llm.structured import STRUCTURED_MAX_ATTEMPTS
from backend.app.main import app
from backend.app.routes.jobs import TERMINAL_STATES as SHIPPED_TERMINAL_STATES

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
UI_DIR = REPO_ROOT / "backend" / "app" / "ui"
APP_JS = UI_DIR / "app.js"

# Any quoted, root-relative string literal in the script is a candidate URL.
# Deliberately broader than "arguments to fetch()": a target assembled into a
# variable first would slip past a narrower pattern, and an unused literal that
# resolves costs nothing.
URL_LITERAL = re.compile(r"""(["'])(/[^"'\s]*)\1""")


def _script_text() -> str:
    return APP_JS.read_text(encoding="utf-8")


def _declared_paths() -> tuple[set[str], set[str]]:
    """Every path the application serves, split into exact paths and mounts.

    `app.openapi()["paths"]` alone is not enough: `GET /ui` is registered with
    `include_in_schema=False` (`0028` decision 4) and the rest of the directory
    is a `StaticFiles` mount, so neither appears there. Walking `app.routes`
    picks up both.
    """
    exact = set(app.openapi()["paths"])
    mounts: set[str] = set()

    for route in app.routes:
        path = getattr(route, "path", None)
        if not isinstance(path, str):
            continue
        if isinstance(route, Mount):
            mounts.add(path)
        else:
            exact.add(path)

    return exact, mounts


def _resolve(literal: str, exact: set[str], mounts: set[str]) -> str | None:
    """Return what `literal` resolves to, or `None` if nothing serves it."""
    if literal in exact:
        return f"declared route {literal}"

    for mount in sorted(mounts):
        if literal.startswith(mount + "/"):
            return f"static mount {mount}"

    # The constant prefix of a templated path: the script holds "/jobs/" and
    # appends the id itself, so the literal never equals "/jobs/{job_id}".
    for declared in sorted(exact):
        if "{" in declared and literal == declared.split("{", 1)[0]:
            return f"prefix of templated route {declared}"

    return None


def test_every_fetch_target_resolves_to_a_served_route():
    """Exit criterion 3, and `0039`'s in-flight table, row 1.

    The highest-value pin available to this block. A misspelled path is the
    most likely defect here and would fail silently in a browser; nothing else
    in this repository would catch it.

    **Extended at `P3-B`** (`0040`, in-flight table): the browse pane added
    three calls, and `/source/window` is a path that did not exist in the
    frozen envelope until that record. The named-literal list below is what
    stops this pin passing vacuously after a refactor drops one of them — the
    resolution loop alone would be satisfied by a script that called nothing.

    Note for anyone extending this again: the pattern scans the script's
    **text**, so a quoted root-relative path written inside a comment is
    checked exactly as though the script called it.
    """
    literals = sorted({match.group(2) for match in URL_LITERAL.finditer(_script_text())})

    assert literals, "the pin must not be vacuous: the script holds no URL literal"
    for required in ("/ingest", "/graph/query", "/graph/subgraph", "/source/window"):
        assert required in literals, (
            f"the script no longer references {required}, so this pin is not "
            "watching a call the page exists to make"
        )

    exact, mounts = _declared_paths()

    unresolved = [
        literal for literal in literals if _resolve(literal, exact, mounts) is None
    ]
    assert not unresolved, (
        f"the script references URLs the application does not serve: {unresolved}"
    )


def test_terminal_states_match_the_backend():
    """Exit criterion 2's second half, and `0039`'s in-flight table, row 2.

    Pins the *list*, never the loop. A polling loop that stops on the wrong set
    either spins forever or reports a running job as finished; no gate here can
    watch it do either, which is exactly why the list is pinned instead.
    """
    declaration = re.search(
        r"var\s+TERMINAL_STATES\s*=\s*\[(?P<body>[^\]]*)\]", _script_text()
    )
    assert declaration, "the script declares no TERMINAL_STATES list"

    in_script = {
        match.group(2)
        for match in re.finditer(r"""(["'])([^"']+)\1""", declaration.group("body"))
    }

    assert in_script == set(SHIPPED_TERMINAL_STATES), (
        "the script's terminal-state list has drifted from "
        "backend/app/routes/jobs.py"
    )


def test_the_script_sends_the_token_as_a_bearer_header():
    """`0039` decision 1: the credential goes in the header, nowhere else.

    Names the header, which `0039` decision 3 is what makes sayable at all --
    the pin it replaced banned this exact string from this exact file.
    """
    script = _script_text()

    assert re.search(r'"Authorization"\s*:\s*"Bearer "\s*\+', script), (
        "the script does not construct an Authorization bearer header"
    )
    # The credential must never be reachable as a URL parameter, where it would
    # land in server logs and browser history.
    assert "token=" not in script, "the script puts the token in a query string"


def test_the_polling_loop_declares_a_give_up_condition():
    """`0039`'s in-flight table row 3, re-scoped by `0116` decision 4.

    A page that polls an unknown id forever is a hang with no error, so a
    give-up condition is required rather than optional. Since `P14-I` the
    condition is `POLL_MAX_ERRORS` -- consecutive failed polls -- and the
    attempt count no longer gates a running job at all (`0115` decision 2):
    a slow job is waited out, a dead backend still gets a give-up.
    `POLL_MAX_ATTEMPTS` stays declared without being read by the loop,
    kept because the test below holds it above the server's own worst case.
    This pins that the constants exist and are sane; that the loop *honours*
    them is script behaviour and is unprovable here.
    """
    script = _script_text()

    for name in ("POLL_INTERVAL_MS", "POLL_MAX_ATTEMPTS", "POLL_MAX_ERRORS"):
        declaration = re.search(rf"var\s+{name}\s*=\s*(\d+)\s*;", script)
        assert declaration, f"the script declares no {name}"
        assert int(declaration.group(1)) > 0, f"{name} must be positive"


def test_the_page_waits_out_the_servers_own_worst_case():
    """`DEF-32` x `DEF-35` -- the composition that lost a paid-for answer.

    The server's worst case for one generation is `STRUCTURED_MAX_ATTEMPTS`
    model calls, each with its own provider deadline. The page's declared
    ceiling once sat *under* that (600 s against a real generation's 617 s
    success), and the reload it then advised discarded the only copy of the
    job id, so the user paid for a change they could never see. Since
    `P14-I` the attempt count gates nothing at runtime (`0116` decision 4)
    -- the declaration is what remains, and this pins its relationship to
    the server anyway, importing both constants, so that a ceiling wired
    back in can never return sitting under the server's own worst case
    (`0045` decision 6).
    """
    script = _script_text()

    interval = re.search(r"var\s+POLL_INTERVAL_MS\s*=\s*(\d+)\s*;", script)
    attempts = re.search(r"var\s+POLL_MAX_ATTEMPTS\s*=\s*(\d+)\s*;", script)
    assert interval and attempts, "the polling constants are gone"

    page_ceiling_seconds = int(attempts.group(1)) * int(interval.group(1)) / 1000
    server_worst_seconds = STRUCTURED_MAX_ATTEMPTS * DEFAULT_TIMEOUT_SECONDS
    assert page_ceiling_seconds > server_worst_seconds, (
        f"the page's declared ceiling is {page_ceiling_seconds:.0f}s while "
        f"the server can legitimately take {server_worst_seconds:.0f}s"
    )


@pytest.mark.parametrize(
    "phrase",
    [
        "AUTOMATIONAI_PROJECTS_DIR",
        "relative to",
        "forward slashes",
        "never absolute",
        "AUTOMATIONAI_PROJECTS_DIR=testdata",
    ],
)
def test_the_page_states_the_path_rules_before_the_operator_types(phrase):
    """Exit criterion 4's first half, and `0039`'s in-flight table, rows 4-5.

    `0028` Consequences obliges this block to surface the path refusal as a
    configuration problem. Telling the operator *after* they have been refused
    is the weaker half of that; the page says it up front, which is what these
    phrases pin. Enabled by `0039` decision 3 -- the string
    `AUTOMATIONAI_PROJECTS_DIR` was banned from every file in this directory
    until that record.

    Whitespace is normalised before matching. The claim is about what the page
    *says*, not about where its source happens to wrap; asserting against the
    raw bytes would make a reflow of the markup look like a lost warning.
    """
    served = " ".join(client.get("/ui").text.split())

    assert phrase in served


def test_the_worked_example_obeys_the_rules_it_illustrates():
    """An example that would itself be refused is worse than no example.

    `project_walk.py:127-138` refuses a backslash in any position, a leading
    `/`, and a drive letter. The default value of the project-path field is
    checked against all three.
    """
    html = client.get("/ui").text

    field = re.search(
        r"""<input\b[^>]*\bid=["']project-path["'][^>]*>""", html
    )
    assert field, "the page has no project-path field"

    value = re.search(r"""\bvalue=["']([^"']*)["']""", field.group(0))
    assert value, "the project-path field carries no worked example"

    example = value.group(1)
    assert example, "the worked example is empty"
    assert "\\" not in example, example
    assert not example.startswith("/"), example
    assert not re.match(r"^[A-Za-z]:", example), example


def test_the_page_offers_a_field_for_the_token():
    """`0039` decision 1: the page asks the human, rather than being handed one.

    `type="password"` so the value is not shouldered-read off the screen. That
    the field's contents are *sent* is script behaviour and unprovable here;
    this pins only that the operator is asked.
    """
    html = client.get("/ui").text

    field = re.search(r"""<input\b[^>]*\bid=["']token["'][^>]*>""", html)
    assert field, "the page has no token field"
    assert re.search(r"""\btype=["']password["']""", field.group(0)), field.group(0)
