"""P3-B: the pins for the browse pane (decision `0040`).

A new module rather than an append: `test_ui_skeleton.py` is `P1-G`'s record and
`test_ui_workspace.py` is `P3-A`'s.

The same boundary as those two applies and is worth restating, because this
block's unprovable surface is the largest yet. There is no `package.json` and no
JS runner anywhere in this repository and `0018` constraint 3 forbids adding
one, so **nothing here proves what the page does at runtime**. Whether the tree
expands, whether a click loads a window, whether the target line is visibly
highlighted — none of that is checkable here. It is the `OBSERVED:` half, and
`0040` says closure rests on the automated pins rather than on the observation.

What *is* checkable, and is what this module spends itself on, is the class of
defect that would otherwise fail silently in a browser with no gate anywhere
noticing:

* a constant the script carries that has drifted from the server's own value —
  a wrong window cap, a wrong edge kind, a wrong traversal direction. Each of
  those produces an empty tree or a rejected request and no error anywhere;
* a non-ASCII byte in a script served without a declared charset;
* `innerHTML` appearing in a file that renders arbitrary bytes out of the
  engineer's project.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import starlette.responses
from fastapi.testclient import TestClient

from backend.app.graph.models import EdgeKind
from backend.app.graph.store import (
    MAX_QUERY_LIMIT,
    MAX_TRAVERSAL_DEPTH,
    TraversalDirection,
)
from backend.app.main import app
from backend.app.routes.source import DEFAULT_WINDOW_SIDE, MAX_WINDOW_SIDE

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parents[2]
UI_DIR = REPO_ROOT / "backend" / "app" / "ui"
APP_JS = UI_DIR / "app.js"


def _script_text() -> str:
    return APP_JS.read_text(encoding="utf-8")


def _script_code() -> str:
    """The script with its `//` comments removed.

    Needed because the pin below scans for a forbidden identifier and the file
    *documents* that identifier as forbidden — the first run failed on the
    script's own header comment. That is the same trap `0039` recorded for the
    fetch-target pin, which reads comments as if they were calls, arriving from
    the opposite direction.

    Line comments only. This file has no block comments, and the one construct
    that would break a naive strip — a `//` inside a string literal — cannot
    appear here, because `test_ui_skeleton.py` forbids protocol-relative and
    absolute URLs in these bytes outright.
    """
    return "\n".join(
        re.sub(r"//.*$", "", line) for line in _script_text().splitlines()
    )


def _served_page() -> str:
    """The page's bytes with whitespace normalised.

    The claim these tests make is about what the page *says*, not about where
    its source happens to wrap. Asserting against raw bytes would make a reflow
    of the markup look like a lost warning — a pin failed that way at `P3-A`.
    """
    return " ".join(client.get("/ui").text.split())


def _js_number(name: str) -> int:
    declaration = re.search(rf"var\s+{name}\s*=\s*(\d+)\s*;", _script_text())
    assert declaration, f"the script declares no {name}"
    return int(declaration.group(1))


def _js_string(name: str) -> str:
    declaration = re.search(
        rf"""var\s+{name}\s*=\s*["']([^"']+)["']\s*;""", _script_text()
    )
    assert declaration, f"the script declares no {name}"
    return declaration.group(1)


# ---------------------------------------------------------------------------
# The encoding pin -- the finding that changed this block's implementation
# ---------------------------------------------------------------------------


def test_the_script_is_pure_ascii() -> None:
    """`/ui/app.js` is served with **no charset parameter**.

    Verified against the running app rather than assumed: `/ui` and
    `/ui/index.html` come back as `text/html; charset=utf-8`, but the script is
    `application/javascript` with nothing after it. A classic script with no
    declared charset is decoded by the browser's fallback rules, so a non-ASCII
    glyph in this file is decoded by convention rather than by declaration.

    `P3-B` wanted three such glyphs — a tree twisty, a breadcrumb separator, an
    en dash. All three are supplied by CSS in `index.html`, which *is* declared
    UTF-8, and this pin is what stops a later hand-edit putting one back. The
    repository has already paid for one encoding assumption (`CLAUDE.md`, the
    BOM-less `.ps1`); it does not need a second.
    """
    raw = APP_JS.read_bytes()
    offenders = sorted({byte for byte in raw if byte > 127})

    assert not offenders, (
        f"app.js carries non-ASCII bytes {offenders}, but it is served without "
        "a declared charset; put the glyph in index.html's stylesheet instead"
    )


def test_the_served_script_still_declares_no_charset() -> None:
    """The premise of the pin above, asserted so it cannot rot silently.

    If a later block gives the script a charset, the ASCII restriction stops
    being necessary and this test is the thing that says so out loud rather
    than leaving a rule in place whose reason nobody can reconstruct.
    """
    content_type = client.get("/ui/app.js").headers.get("content-type", "")
    assert "charset" not in content_type.lower(), content_type


def test_the_label_no_longer_depends_on_the_host_os(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`0053`'s pin: the Linux MIME answer, simulated, changes nothing.

    DEF-41: the pin above held only by registry accident. Windows answers
    `application/javascript` for `.js`; Linux answers `text/javascript`, and
    Starlette appends `; charset=utf-8` to every `text/*` type — so the suite's
    first Linux run failed here. The mount now pins the label itself. Simulate
    the Linux answer at the seam `FileResponse` actually reads —
    `starlette.responses.guess_type`, bound at import, so patching
    `mimetypes.guess_type` would miss it — and assert the served header is the
    pinned value exactly, charset-free on any host.
    """
    monkeypatch.setattr(
        starlette.responses,
        "guess_type",
        lambda *_args, **_kwargs: ("text/javascript", None),
    )
    content_type = client.get("/ui/app.js").headers.get("content-type", "")
    assert content_type == "application/javascript", content_type


def test_the_script_never_uses_inner_html() -> None:
    """`app.js`'s own rule, and the source window makes it sharper.

    Node names, ids and file paths come from parsed source. The source window
    goes further and renders arbitrary bytes out of the engineer's project.
    There is no sanitiser on this page and there must not need to be one.

    Scanned against the code rather than the whole file: the script's own
    header comment names `innerHTML` in order to forbid it, and the first run
    of this test failed on exactly that sentence.
    """
    code = _script_code()

    assert "innerHTML" not in code
    assert "outerHTML" not in code
    assert "insertAdjacentHTML" not in code
    assert "document.write" not in code

    # Non-vacuity: the stripper must not have eaten the file, or the assertions
    # above pass over an empty haystack. Checked structurally rather than by a
    # count of `textContent` uses — every string this script renders goes
    # through one helper, so that count is a property of how tidy the file is
    # and would fail on a refactor that changed nothing about safety.
    assert "function textNode" in code
    assert "textContent" in code
    assert "function renderSource" in code


# ---------------------------------------------------------------------------
# Drift pins -- a wrong constant here is silent everywhere else
# ---------------------------------------------------------------------------


def test_the_scripts_window_cap_matches_the_server() -> None:
    """`0040` decision 3. A script cap above the server's would send requests
    the backend rejects; below it, the page would refuse windows the backend
    would happily serve. Neither shows up in any other gate."""
    assert _js_number("MAX_WINDOW_SIDE") == MAX_WINDOW_SIDE


def test_the_scripts_default_window_matches_the_server() -> None:
    """Cosmetic rather than safety-critical, but free to pin and it keeps the
    page and the contract telling the operator the same thing."""
    assert _js_number("DEFAULT_WINDOW_SIDE") == DEFAULT_WINDOW_SIDE


def test_the_window_size_control_declares_the_servers_bounds() -> None:
    """The control the operator actually touches, not just the constant.

    `0040` decision 3 makes the cap part of the published contract; a spinner
    that offers 500 when the server refuses above 200 is a page inviting a
    refusal.
    """
    field = re.search(
        r"""<input\b[^>]*\bid=["']window-size["'][^>]*>""", client.get("/ui").text
    )
    assert field, "the page has no window-size control"

    maximum = re.search(r"""\bmax=["'](\d+)["']""", field.group(0))
    minimum = re.search(r"""\bmin=["'](\d+)["']""", field.group(0))
    assert maximum and int(maximum.group(1)) == MAX_WINDOW_SIDE, field.group(0)
    assert minimum and int(minimum.group(1)) == 0, field.group(0)


def test_the_edge_kind_the_tree_is_built_from_is_a_real_edge_kind() -> None:
    """The tree comes from `declares` edges (`0027` decision 2 rules out
    `/graph/query`). A misspelled kind returns an empty edge list and renders a
    flat tree of files with nothing inside them — which looks like an ingest
    problem, not a typo."""
    assert _js_string("DECLARES_EDGE") == EdgeKind.DECLARES.value


def test_the_traversal_direction_the_script_sends_is_a_real_direction() -> None:
    """Same failure shape: an unknown direction is a `422` the operator sees as
    "the backend would not return the graph structure"."""
    script = _script_text()
    match = re.search(r"""direction:\s*["']([^"']+)["']""", script)
    assert match, "the script sends no traversal direction"
    assert match.group(1) == TraversalDirection.OUTBOUND.value


def test_the_tree_depth_is_within_the_stores_cap() -> None:
    """`SubgraphRequest.depth` is `le=MAX_TRAVERSAL_DEPTH`; above it the request
    is a `422` and the tree never loads."""
    depth = _js_number("TREE_DEPTH")
    assert 1 <= depth <= MAX_TRAVERSAL_DEPTH
    assert depth >= 2, (
        "the tree is file -> unit -> member, so depth 1 would never reach a "
        "method and the tree would stop one level short"
    )


def test_the_script_calls_the_three_endpoints_the_pane_needs() -> None:
    """That each *resolves* is `test_ui_workspace.py`'s fetch-target pin. This
    asserts they are referenced at all, so that pin cannot pass vacuously after
    a refactor drops one."""
    script = _script_text()
    for url in ("/graph/query", "/graph/subgraph", "/source/window"):
        assert f'"{url}"' in script, url


def test_the_graph_seed_queries_send_the_envelope_maximum() -> None:
    """DEF-50 / `0071` decision 6: both seed queries name their limit.

    Without an explicit `limit`, the tree and the whole-project diagram take
    `DEFAULT_QUERY_LIMIT` (200) and the 2000-node diagram ceiling can never
    be the binding constraint on a large project — measured firing for the
    first time at `P9-D` (200 rows, truncated, on a 250-container corpus).
    The page declares the envelope's maximum and sends it on both calls;
    holding the declared value equal to the store's own constant keeps the
    two from drifting apart.
    """
    assert _js_number("GRAPH_SEED_LIMIT") == MAX_QUERY_LIMIT

    code = " ".join(_script_code().split())
    calls = code.count(
        'postJson(GRAPH_QUERY_URL, token, '
        '{ kinds: ["file"], limit: GRAPH_SEED_LIMIT })'
    )
    assert calls == 2, (
        "expected both seed call sites (tree and whole-project diagram) to "
        f"send limit: GRAPH_SEED_LIMIT; found {calls}"
    )


# ---------------------------------------------------------------------------
# What the page says before anything is clicked
# ---------------------------------------------------------------------------


def test_the_page_carries_the_browse_pane() -> None:
    """The structural elements the script writes into. A renamed id would leave
    the script writing to nothing, silently."""
    html = client.get("/ui").text
    for element_id in (
        "browse",
        "tree",
        "inspector",
        "load-graph",
        "window-size",
        "browse-summary",
        "browse-error",
        "browse-banner",
    ):
        assert re.search(rf"""\bid=["']{element_id}["']""", html), element_id


def test_the_inspector_can_show_a_containment_breadcrumb() -> None:
    """`0040` decision 6 and the in-flight table: pin the *presence* of the
    breadcrumb mechanism, never the separator glyph.

    This is the direct mitigation for the finding the block was shaped by. An
    empty property-accessor declaration is a correct line that reads as a
    defect until the page names whose declaration it is, and the breadcrumb is
    what names it. The script builds one element per step and CSS draws the
    separator between them, so both halves are checked here.
    """
    assert "crumb-part" in _script_text(), (
        "the script builds no breadcrumb steps, so a member node cannot name "
        "the unit that contains it"
    )
    assert "breadcrumbFor" in _script_text()

    served = _served_page()
    assert ".crumb-part + .crumb-part::before" in served, (
        "nothing draws a separator between breadcrumb steps"
    )


@pytest.mark.parametrize(
    "phrase",
    [
        "Expand a file to see the program organisation units",
        "the line in the XML container itself",
        "Context lines",
    ],
)
def test_the_page_explains_the_pane_before_it_is_used(phrase) -> None:
    """`0028` Consequences' discipline, applied to this pane: say it up front
    rather than after the operator is confused. The `.TcPOU` sentence is the
    one that matters — it is what stops a container line number being read as
    a line number in the extracted code."""
    assert phrase in _served_page()


def test_file_rows_carry_the_directory_that_distinguishes_them() -> None:
    """The defect the observation caught, and the reason the designation exists.

    A `file` node's `name` is its **basename**. Driving the page against the
    committed corpus put two rows reading `FB_Pump.TcPOU` in the same tree —
    one from `testdata/st`, one from
    `testdata/project/PlantLine/PlantLine_PLC/POUs/Devices` — with nothing on
    screen to tell them apart. Both rows were correct and the ids underneath
    them differed; only the display was ambiguous.

    No gate in this repository could have found that: the nodes are distinct,
    every response was right, and the parser has no opinion about rendering. It
    took a human-shaped look at a real tree. This pin is what stops the fix
    being undone by a later tidy-up that decides the directory is clutter.
    """
    code = _script_code()

    assert "tree-where" in code, (
        "file rows no longer carry a directory, so two files with the same "
        "basename render identically"
    )
    assert 'node.kind === "file"' in code, (
        "the directory hint is no longer conditioned on the node being a file"
    )
    # The stylesheet has to be able to show it.
    assert ".tree-where" in _served_page()


def test_the_page_no_longer_renders_the_committed_fixtures() -> None:
    """`0040`, fact 14: the fixture *files* stay committed and stay pinned as
    real response bodies (`test_ui_skeleton.py`), but the page reads the live
    endpoints now. A page still rendering a fixture would look identical while
    proving nothing about the backend."""
    script = _script_text()
    assert "graph_query.json" not in script
    assert "graph_query_truncated.json" not in script

    # ...and the files really are still there, so this test cannot be read as
    # licence to delete them.
    assert (UI_DIR / "fixtures" / "graph_query.json").is_file()
    assert (UI_DIR / "fixtures" / "graph_query_truncated.json").is_file()
