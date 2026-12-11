"""P3-B2: the pins for the graph view and its vendored library (decision `0041`).

A new module rather than an append: `test_ui_skeleton.py` is `P1-G`'s record,
`test_ui_workspace.py` is `P3-A`'s and `test_ui_browse.py` is `P3-B`'s. `0040`'s
in-flight table set that precedent explicitly.

The same boundary as those three applies. There is no `package.json` and no JS
runner anywhere in this repository and `0018` constraint 3 forbids adding one,
so **nothing here proves what the page does at runtime**. Whether the diagram
renders, whether a click expands it, whether the toggle survives a reload --
none of that is checkable here. That is the `OBSERVED:` half, conferred by this
block's brief, and `0041` says closure rests on these pins rather than on the
observation.

What *is* checkable, and what this module spends itself on, is the class of
defect that a browser would show silently and no gate would notice:

* the vendored bytes drifting from the ones a human reviewed and a record names;
* the vendored library turning out to be able to reach the network;
* the page's own stylesheet acquiring the one style that would make it able to;
* a decoding assumption rotting because the document stopped declaring UTF-8;
* the view preference growing into somewhere a credential could be written.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.graph.models import EdgeKind
from backend.app.graph.store import MAX_SUBGRAPH_NODES, MAX_TRAVERSAL_DEPTH
from backend.app.main import app

# `P3-B`'s comment stripper, reused rather than reimplemented. Its docstring
# records the trap it exists for -- a file that *documents* a forbidden
# identifier fails a scan for that identifier -- and this module walked into
# exactly the same wall from a third direction. Two copies of one stripper is
# two things to keep in step, and one of them would rot.
from backend.tests.test_ui_browse import _script_code

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parents[2]
UI_DIR = REPO_ROOT / "backend" / "app" / "ui"
VENDOR_DIR = UI_DIR / "vendor"
APP_JS = UI_DIR / "app.js"
INDEX_HTML = UI_DIR / "index.html"

# ---------------------------------------------------------------------------
# The third-party registry -- 0041 decisions 1 and 3
# ---------------------------------------------------------------------------

# Every third-party file under `backend/app/ui/`, keyed by its path relative to
# that directory, valued by the SHA-256 of the exact bytes `0041` decision 1
# names. `THIRD-PARTY-NOTICES` carries the same digests and so does
# `docs/verification/evidence/m2-p3b2-graphview.txt`; all three must agree.
#
# **This mapping is the classification**, and `test_ui_skeleton.py` imports it
# to decide which offline-first proof a served file gets. The default is the
# strict textual scan: a file absent from here is treated as hand-authored, so
# forgetting to register a new file fails safe rather than excusing it. A file
# cannot be registered without pinning its bytes, so the two halves cannot drift
# apart.
VENDORED_UI_FILES: dict[str, str] = {
    "vendor/cytoscape.min.js": (
        "5141892eb19898946e5af8300e14cec15a63a22186a4ca56d76819a91e2a3fe6"
    ),
    "vendor/cytoscape-LICENSE.txt": (
        "eb319c6e6f233607f71e8e2f450391751883cfc0eeb3ca7ef574c13d1d9c2203"
    ),
}


def vendored_paths() -> list[Path]:
    """The registry's keys as real paths, in registry order."""
    return [UI_DIR / relative for relative in VENDORED_UI_FILES]


def read_app_js() -> str:
    return APP_JS.read_text(encoding="utf-8")


def read_index_html() -> str:
    return INDEX_HTML.read_text(encoding="utf-8")


def normalise(text: str) -> str:
    """Whitespace-normalised text, per `0040`'s precedent for notice wording."""
    return " ".join(text.split())


# ---------------------------------------------------------------------------
# The vendored artifact -- exit criteria 2 and 3
# ---------------------------------------------------------------------------


def test_the_vendor_directory_holds_exactly_the_registered_files() -> None:
    """Exit criterion 2.

    The npm package ships 210 files and this repository takes two. A third file
    appearing here means an extraction ran in place rather than a copy, which is
    also how `.gitignore`'s `dist/` and `lib/` rules get a chance to swallow the
    library silently (`0041` decision 2).
    """
    present = sorted(
        path.relative_to(UI_DIR).as_posix()
        for path in VENDOR_DIR.rglob("*")
        if path.is_file()
    )
    assert present == sorted(VENDORED_UI_FILES), present


def test_the_vendored_bytes_are_protected_from_line_ending_translation() -> None:
    """Exit criterion 3's unstated prerequisite, found at execution.

    `core.autocrlf` is `true` on the machine that vendored these files, and
    `cytoscape.min.js` carries 31 LF bytes. Without a `-text` attribute git
    checks it out with CRLF on a fresh Windows clone: 435 534 bytes instead of
    435 503, a different SHA-256, and the digest pin below fails for everyone
    except the machine that happened to write the file.

    That is the same shape as the `.gitignore` trap `0041` decision 2 records --
    a defect invisible where it was introduced and fatal on a clean clone, which
    `P4-A` rehearses twice. `.gitattributes` already carries exactly this rule
    for `testdata/**` and the parser fixtures, and for exactly this reason.
    """
    attributes = (REPO_ROOT / ".gitattributes").read_text(encoding="utf-8")

    assert "backend/app/ui/vendor/** -text" in attributes, (
        "the vendored bytes must be exempt from line-ending translation, or "
        "their pinned digests hold only on the machine that vendored them"
    )

    # Non-vacuity: the rule has to actually reach the files.
    result = subprocess.run(
        ["git", "check-attr", "text", "--", "backend/app/ui/vendor/cytoscape.min.js"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip().endswith(": text: unset"), result.stdout


def test_the_vendored_files_match_their_pinned_digests() -> None:
    """Exit criterion 3.

    The whole supply-chain posture rests on this one assertion: the bytes served
    to a browser are the bytes a human checked against the registry's published
    integrity. There is no lockfile and no auto-update path by design, so a
    change to the library is a change to this test, to `0041`, to the evidence
    and to `THIRD-PARTY-NOTICES`, together and deliberately.
    """
    for relative, expected in VENDORED_UI_FILES.items():
        path = UI_DIR / relative
        assert path.is_file(), relative
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        assert actual == expected, f"{relative}: {actual} != {expected}"


# ---------------------------------------------------------------------------
# Offline-first for a third-party bundle -- 0041 decision 3
# ---------------------------------------------------------------------------

# The tokens by which JavaScript can actually reach the network. This is the
# census that replaces the textual origin scan for hash-pinned files, because a
# rendering library legitimately carries documentation URLs in licence banners
# -- measured: four `http://` occurrences, none of them a fetch target.
ABSENT_NETWORK_TOKENS = (
    "XMLHttpRequest",
    "fetch(",
    "WebSocket",
    "EventSource",
    "sendBeacon",
    "importScripts",
    ".src =",
    # Censused for diligence and also absent; recorded in `0041`.
    "Worker(",
    "import(",
    "document.write",
    "navigator.",
    "location.href",
)


def test_the_vendored_library_carries_no_reachable_network_call_site() -> None:
    """Exit criterion 5, the absent half.

    Zero counts are asserted rather than assumed. `0041` decision 3 records the
    same list with its measured counts, so this test and that record fail
    together if either is edited alone.
    """
    source = (VENDOR_DIR / "cytoscape.min.js").read_text(encoding="utf-8")

    for token in ABSENT_NETWORK_TOKENS:
        assert token not in source, token


def test_the_image_cache_is_the_only_network_capable_site_and_is_guarded() -> None:
    """Exit criterion 5, the present half -- explained, not excused.

    The census finds exactly two hits, `new Image` and `.src=`, and both are in
    `getCachedImage`. That function has exactly two references in the whole
    bundle -- its own definition and one call site -- and the call site is
    guarded by a `background-image` style value that is neither null nor the
    string `"none"`. The library's default is `"none"`.

    So the loader cannot execute unless a stylesheet asks for an image, which is
    what the next test forbids. Pinning the counts means a future version that
    adds a second image path fails here rather than passing quietly.
    """
    source = (VENDOR_DIR / "cytoscape.min.js").read_text(encoding="utf-8")

    assert source.count("new Image") == 1
    assert source.count(".src=") == 1
    assert source.count("getCachedImage") == 2

    definition = source.index("getCachedImage:function")
    window = source[definition : definition + 600]
    assert "new Image" in window, "the image loader moved out of getCachedImage"
    assert ".src=" in window, "the src assignment moved out of getCachedImage"


def test_the_page_never_asks_the_library_for_an_image() -> None:
    """The invariant the explanation above depends on (`0041` decision 3).

    Without this, "the page never sets `background-image`" is a claim a reader
    has to trust. With it, the claim is enforced: a block that wants a node
    background image fails here and has to come back to `0041` rather than
    quietly making the offline-first argument untrue.

    Scanned against the code rather than the raw files, for the reason
    `_script_code`'s docstring gives: both files *document* the forbidden
    property in order to explain why it is forbidden, and the first run of this
    test failed on exactly those comments.
    """
    html_code = re.sub(r"<!--.*?-->", "", read_index_html(), flags=re.S)

    for name, body in (("app.js", _script_code()), ("index.html", html_code)):
        assert "background-image" not in body, name

    # Non-vacuity: the strippers must not have eaten the files.
    assert "cytoscape(" in _script_code()
    assert 'id="graph"' in html_code


# ---------------------------------------------------------------------------
# The charset resolution -- 0041 decision 5, the brief's fact 8
# ---------------------------------------------------------------------------

# Measured at P3-B2 against the committed bytes: 21 non-ASCII bytes in 7
# three-byte UTF-8 sequences. Four are inert, inside the MIT banner comment.
# Three are runtime-reachable, all in `Zc.getLabelText`: a zero-width space used
# to join characters for label wrapping, and an ellipsis used twice for label
# truncation.
EXPECTED_NON_ASCII_BYTES = 21
EXPECTED_CODE_POINTS = {0x200B: 1, 0x2026: 2, 0x201C: 2, 0x201D: 2}


def test_the_vendored_script_is_valid_utf8_with_the_recorded_code_points() -> None:
    """`0041` decision 5.

    `test_the_script_is_pure_ascii` in `test_ui_browse.py` covers `app.js` and is
    deliberately **not** extended here: `app.js` stays pure ASCII, and the
    vendored file is allowed its non-ASCII bytes because they were measured and
    the decode was verified in a real browser. What this pins is that they are
    still exactly those bytes and still valid UTF-8.
    """
    raw = (VENDOR_DIR / "cytoscape.min.js").read_bytes()

    assert sum(1 for byte in raw if byte > 127) == EXPECTED_NON_ASCII_BYTES
    assert not raw.startswith(b"\xef\xbb\xbf"), "the vendored file gained a BOM"

    # Decodes, or this raises -- which is the assertion.
    text = raw.decode("utf-8")

    counts = {point: text.count(chr(point)) for point in EXPECTED_CODE_POINTS}
    assert counts == EXPECTED_CODE_POINTS, counts


def test_the_page_still_declares_utf8() -> None:
    """The premise the decode rests on, asserted so it cannot rot silently.

    A classic external script with no `charset` attribute, served without a
    charset parameter, is decoded using the document's encoding. `0041` decision
    5 verified in a browser that this file therefore decodes as UTF-8 -- but the
    verification is only as durable as the declaration it depends on. Removing
    `<meta charset="utf-8">` from `index.html` would silently corrupt a
    third-party file's string literals, including the ellipsis the diagram uses
    to truncate node labels. This is the test that makes that loud.
    """
    html = read_index_html()
    assert re.search(r'<meta\s+charset=["\']?utf-8["\']?\s*/?>', html, re.I), (
        "index.html must declare UTF-8: the vendored library's decode depends on it"
    )

    served = client.get("/ui/vendor/cytoscape.min.js")
    assert served.status_code == 200
    assert "charset" not in served.headers.get("content-type", "").lower()


# ---------------------------------------------------------------------------
# The page wiring -- exit criteria 7, 8 and 9
# ---------------------------------------------------------------------------


def test_the_library_loads_before_the_page_script() -> None:
    """Order matters: `app.js` calls `cytoscape(...)` at DOM-ready.

    Both sources must also be root-relative under `/ui/`, which
    `test_no_served_asset_reaches_a_network_origin` checks from the other side.
    """
    html = read_index_html()
    sources = re.findall(r"""<script[^>]*\ssrc=["']([^"']+)["']""", html)

    assert "/ui/vendor/cytoscape.min.js" in sources, sources
    assert "/ui/app.js" in sources, sources
    assert sources.index("/ui/vendor/cytoscape.min.js") < sources.index("/ui/app.js")


def test_the_toggle_and_the_diagram_container_exist() -> None:
    """The control and the surface it governs, both reachable by id."""
    html = read_index_html()

    assert re.search(r'id="graph-view"', html), "the view toggle is missing"
    assert re.search(r'id="graph"', html), "the diagram container is missing"
    assert re.search(r'id="graph-whole-project"', html), "the zoom-out is missing"
    assert re.search(r'id="graph-banner"', html), "the truncation notice is missing"


def test_a_fresh_page_shows_the_tree() -> None:
    """Exit criterion 7.

    `P3-B`'s tree stays the default. The diagram's container ships hidden and
    the toggle ships unchecked, so a first visit -- and a visit with storage
    disabled -- gets the tree.
    """
    html = read_index_html()

    assert not re.search(r'id="graph-view"[^>]*\bchecked\b', html), (
        "the toggle must not ship checked: the tree is the default view"
    )
    container = re.search(r'<div[^>]*id="graph"[^>]*>', html)
    assert container is not None
    assert "hidden" in container.group(0), (
        "the diagram container must ship hidden so a fresh page shows the tree"
    )


# ---------------------------------------------------------------------------
# The stored preference -- Q3, 0041's Consequences
# ---------------------------------------------------------------------------

VIEW_STORAGE_KEY = "automationai.graph-view"
VIEW_ON = "on"
VIEW_OFF = "off"

#: The second standing preference to ride `localStorage` (`P13-H2`, `0102`
#: decision 3 as `0103` decision 2 stores it). Same two-literal shape as the
#: view preference above, and the pins below cover both.
AUTO_CHECK_STORAGE_KEY = "automationai.auto-check"
AUTO_CHECK_ON = "on"
AUTO_CHECK_OFF = "off"


def test_the_preference_uses_local_storage_under_exactly_one_key() -> None:
    """Q3's answer, and the bound that keeps it safe.

    `localStorage` is used for display and spending preferences and for nothing
    else. The session token stays in `sessionStorage` (`0039` decision 2) and
    that is unchanged; `0041`'s Consequences records why the two differ
    deliberately.

    **Amended at `P13-H2` from one key to two, not weakened** (`0102`
    decision 3, stored where `0103` decision 2 puts it). The auto-check
    preference is the second standing preference the operator was asked about
    by name and chose to have survive a browser restart -- the same exchange
    this block's own note records for the graph view. The bound is still a
    CLOSED SET checked exactly, so the next key added meets the same wall, and
    the property that makes `localStorage` safe here is unchanged and is
    asserted key by key below.
    """
    script = read_app_js()

    keys = set(re.findall(r'localStorage\.\w+\(\s*([A-Z_]+)', script))
    assert keys <= {"GRAPH_VIEW_STORAGE_KEY", "AUTO_CHECK_STORAGE_KEY"}, keys

    assert f'var GRAPH_VIEW_STORAGE_KEY = "{VIEW_STORAGE_KEY}";' in script
    assert f'var AUTO_CHECK_STORAGE_KEY = "{AUTO_CHECK_STORAGE_KEY}";' in script


def test_the_preference_can_only_ever_hold_two_literals() -> None:
    """Constraint 1 of Q3: no project data, no path, no node id, no token.

    The value written is one of two literals, so the key physically cannot come
    to hold a credential. That is what lets a non-sensitive preference sit in
    `localStorage` beside a token that must never go there.

    **Amended at `P13-H2` from one write to two, not weakened** (`0103`
    decision 2). The property is unchanged and is now asserted **per write**
    rather than once: every `localStorage` write must name a key from the
    closed set, and every identifier in its value expression must come from
    that key's own three-name vocabulary. A write introducing any other name
    fails here, which is the same wall the single-write form was.
    """
    script = read_app_js()

    #: Each key with the exact vocabulary its write expression may use. A name
    #: absent from a key's own tuple cannot appear in its value, which is what
    #: makes "physically cannot hold a credential" an assertion rather than a
    #: hope -- there is no identifier available to carry one.
    permitted = {
        "GRAPH_VIEW_STORAGE_KEY": {
            "GRAPH_VIEW_STORAGE_KEY",
            "GRAPH_VIEW_ON",
            "GRAPH_VIEW_OFF",
            "on",
        },
        "AUTO_CHECK_STORAGE_KEY": {
            "AUTO_CHECK_STORAGE_KEY",
            "AUTO_CHECK_ON",
            "AUTO_CHECK_OFF",
            "on",
        },
    }

    calls = re.findall(r"localStorage\.setItem\((.*?)\);", script, re.S)
    assert len(calls) == len(permitted), (
        f"{len(calls)} localStorage writes, {len(permitted)} keys accounted "
        "for here. A new write needs its own vocabulary entry above"
    )

    seen = set()
    for call in calls:
        arguments = normalise(call)
        key = arguments.split(",")[0].strip()
        assert key in permitted, arguments
        seen.add(key)

        # Every identifier in the write expression, so nothing carrying
        # project data or a credential can be smuggled into the stored value.
        identifiers = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", arguments))
        assert identifiers <= permitted[key], (key, identifiers)

    assert seen == set(permitted), seen

    assert f'var GRAPH_VIEW_ON = "{VIEW_ON}";' in script
    assert f'var GRAPH_VIEW_OFF = "{VIEW_OFF}";' in script
    assert f'var AUTO_CHECK_ON = "{AUTO_CHECK_ON}";' in script
    assert f'var AUTO_CHECK_OFF = "{AUTO_CHECK_OFF}";' in script


def test_no_credential_is_written_to_local_storage() -> None:
    """The credential rule, applied to the storage this block introduces.

    `0039` decision 2 and the two credential pins in `test_ui_skeleton.py` exist
    because the token is the one value this page must not persist beyond the
    tab. This asserts the token's own key never reaches `localStorage`.
    """
    script = read_app_js()

    for match in re.finditer(r"localStorage\.\w+\(([^)]*)\)", script):
        assert "TOKEN" not in match.group(1).upper(), match.group(0)


def test_storage_failure_falls_back_to_the_tree() -> None:
    """Constraint 2 of Q3: absence and garbage both mean "off".

    Private mode and disabled storage make `localStorage` throw on access. The
    page must not fail to load because a preference could not be read, so the
    read is wrapped and anything that is not the "on" literal means off.
    """
    script = read_app_js()

    reader = re.search(
        r"function recallView\(\) \{(.+?)\n\}", script, re.S
    )
    assert reader is not None, "recallView() is the guarded read; it is missing"
    body = reader.group(1)

    assert "try {" in body and "catch" in body, "the read must not be able to throw"
    assert "=== GRAPH_VIEW_ON" in body or "GRAPH_VIEW_ON ===" in body, (
        "the read must compare against the on-literal so garbage means off"
    )


# ---------------------------------------------------------------------------
# The two views -- Q2, exit criterion 9
# ---------------------------------------------------------------------------


"""The four kinds the diagram draws, named against the server's enum rather
than transcribed as strings, so a rename on either side fails here."""
DIAGRAM_EDGE_KINDS = {
    EdgeKind.CALLS.value,
    EdgeKind.DECLARES.value,
    EdgeKind.READS.value,
    EdgeKind.WRITES.value,
}


def test_the_focused_view_asks_for_the_four_code_edge_kinds() -> None:
    """Q2's default mode.

    The tree is built from `declares` alone (`P3-B`). The diagram is the view
    where `calls`, `reads` and `writes` finally become visible.

    **Four, not all of them.** `P3-B2`'s brief, fact 3, states that `EdgeKind`
    *"has exactly four values ... There is no fifth"*. Measured at execution,
    that is wrong: `EdgeKind` (`graph/models.py:65-74`) has **seven** --
    `sql_touches`, `tag_bind` and `network_exchange` follow the four. The
    brief's cited line range, `:65-71`, stops exactly after `WRITES`, which is
    how the error arose.

    Nothing about this block changes as a result: the four Q2 chose all exist,
    and the other three are cross-domain edges this slice's Structured Text
    parser does not produce. The subset is asserted to be a strict one so the
    distinction stays visible rather than looking like an oversight.
    """
    script = read_app_js()

    match = re.search(r"var GRAPH_EDGE_KINDS = \[([^\]]*)\];", script)
    assert match is not None, "GRAPH_EDGE_KINDS is missing"

    declared = set(re.findall(r'"([^"]+)"', match.group(1)))
    assert declared == DIAGRAM_EDGE_KINDS, declared
    assert declared < {kind.value for kind in EdgeKind}, (
        "the four code edge kinds are a strict subset of EdgeKind; if that "
        "stopped being true, the brief's fact 3 would need revisiting"
    )


def test_the_whole_project_view_uses_the_server_caps_verbatim() -> None:
    """Q2's zoom-out.

    A page that guesses these numbers sends a request the server rejects with a
    `422` and shows the engineer nothing useful. `test_ui_browse.py` pins the
    window cap the same way and for the same reason.
    """
    script = read_app_js()

    assert f"var GRAPH_WHOLE_DEPTH = {MAX_TRAVERSAL_DEPTH};" in script
    assert f"var GRAPH_WHOLE_MAX_NODES = {MAX_SUBGRAPH_NODES};" in script


def test_the_truncation_notice_tells_the_truth_in_words() -> None:
    """Exit criterion 9's second half, and Q2's explicit requirement.

    `GraphResult.truncated` exists so a partial answer can be honest. A
    big-picture view that is silently incomplete is worse than no big-picture
    view, because the engineer draws conclusions from a shape that is not the
    shape of their project. Matched whitespace-normalised, per `0040`.
    """
    # Tags stripped before normalising: the notice follows `#browse-banner`'s
    # precedent and opens with a `<strong>` lead-in, which is presentation.
    text = normalise(re.sub(r"<[^>]+>", " ", read_index_html()))
    script = read_app_js()

    assert (
        "Partial picture. This diagram was capped before the whole graph was "
        "returned, so some nodes and links are missing from it." in text
    )
    # The notice is shown from the `truncated` flag and from nothing else.
    assert 'payload.truncated === true' in script
    assert 'el("graph-banner")' in script


def test_the_diagram_takes_labels_through_the_data_api() -> None:
    """Fact 14, in the form that is specific to the diagram.

    The blanket rule -- no `innerHTML`, `outerHTML`, `insertAdjacentHTML` or
    `document.write` anywhere in `app.js` -- is `P3-B`'s pin
    (`test_ui_browse.py::test_the_script_never_uses_inner_html`), which strips
    comments before scanning and already covers every line this block adds.
    **It is deliberately not duplicated here**: two copies of one rule is two
    places to update and one of them will rot.

    What is specific to the diagram, and is what this pins, is that node labels
    reach the renderer as *data* rather than as markup. Cytoscape maps a label
    from the element's data via a `data(...)` style mapper; a styling feature
    that interpolated a label into markup would not use one.
    """
    script = read_app_js()

    assert '"label": "data(label)"' in script, (
        "node labels must come from a data(...) mapper, not from interpolated markup"
    )
    # The label value itself is assigned into element data, never concatenated
    # into a string that a style or a template would parse.
    assert re.search(r"data:\s*\{[^}]*label:", script), (
        "diagram elements must carry their label in element data"
    )
# ---------------------------------------------------------------------------
# The legend, and the tree beside the diagram -- P8-C
# ---------------------------------------------------------------------------

# Everything below reads both sides out of the source rather than transcribing
# either. A legend is a claim about what the diagram draws, so a legend test
# that hardcodes "calls" or "#9ece6a" is weaker than the drift it exists to
# catch: it would still pass after a rename or a recolour, which is the only
# way this half can go wrong silently.

_COLOUR = r'"%s":\s*"(#[0-9a-fA-F]{6})"'
_NODE_SELECTOR = r"selector: 'node\[kind = \"([^\"]+)\"\]'"


def _style_block(script: str, selector: str) -> str:
    """The style object of one `diagramStyle()` entry, keyed by its selector.

    `selector` is the literal as it appears in the source, quotes included,
    because the array mixes double-quoted (`"edge"`) and single-quoted
    (`'edge[kind = "calls"]'`) forms.
    """
    pattern = r"selector: %s,\s*style:\s*\{([^}]*)\}" % re.escape(selector)
    match = re.search(pattern, script, re.S)
    assert match is not None, f"diagramStyle() has no entry for {selector}"
    return match.group(1)


def _colour(block: str, prop: str) -> str:
    match = re.search(_COLOUR % re.escape(prop), block)
    assert match is not None, f"{prop} is not set in {block!r}"
    return match.group(1).lower()


def diagram_colours() -> dict[str, str]:
    """The six colours the diagram draws, keyed the way the legend keys them.

    `declares` is the one with no rule of its own -- it takes the base `edge`
    colour by falling through -- so it is derived here the same way the page
    derives it rather than being listed.
    """
    script = read_app_js()
    base_edge = _colour(_style_block(script, '"edge"'), "line-color")

    colours = {"edge-declares": base_edge}
    for kind in ("calls", "reads", "writes"):
        block = _style_block(script, "'edge[kind = \"%s\"]'" % kind)
        colours["edge-" + kind] = _colour(block, "line-color")
    for kind in ("file", "pou"):
        block = _style_block(script, "'node[kind = \"%s\"]'" % kind)
        colours["node-" + kind] = _colour(block, "background-color")
    return colours


def legend_entries() -> list[str]:
    """The legend's keys, in the order the markup lists them."""
    block = re.search(r'<div id="graph-legend".*?</div>', read_index_html(), re.S)
    assert block is not None, "the legend markup is missing"
    return re.findall(r'data-legend="([^"]+)"', block.group(0))


def legend_colours() -> dict[str, str]:
    """The legend's swatch colours, read out of the page's own stylesheet."""
    return {
        match.group(1): match.group(2).lower()
        for match in re.finditer(
            r'#graph-legend \[data-legend="([^"]+)"\]\s*\{\s*'
            r"background:\s*(#[0-9a-fA-F]{6});",
            read_index_html(),
        )
    }


def test_the_legend_covers_exactly_the_edge_kinds_the_diagram_asks_for() -> None:
    """The coupling is the point.

    A legend that describes a kind the diagram never fetches, or omits one it
    draws, is worse than no legend: the reader trusts it. Both sides are read
    out of the source here, so the two cannot drift apart.
    """
    script = read_app_js()
    match = re.search(r"var GRAPH_EDGE_KINDS = \[([^\]]*)\];", script)
    assert match is not None, "GRAPH_EDGE_KINDS is missing"
    fetched = set(re.findall(r'"([^"]+)"', match.group(1)))

    described = {
        name[len("edge-") :] for name in legend_entries() if name.startswith("edge-")
    }

    assert described == fetched, (described, fetched)
    assert described == DIAGRAM_EDGE_KINDS, described


def test_the_legend_names_the_two_node_kinds_the_page_styles() -> None:
    """Six entries, not seven.

    `method`, `class` and `function` nodes have no rule of their own and take
    the base `node` colour, so a legend entry for any of them would claim a
    distinction the page does not draw. The set is derived from the selectors
    that exist, so adding a seventh style without a seventh entry fails here.
    """
    styled = set(re.findall(_NODE_SELECTOR, read_app_js()))
    described = {
        name[len("node-") :] for name in legend_entries() if name.startswith("node-")
    }

    assert described == styled, (described, styled)
    assert described == {"file", "pou"}, described


def test_every_legend_swatch_carries_the_colour_the_diagram_draws() -> None:
    """A swatch hardcoded to a colour the diagram no longer uses is the exact
    failure the legend exists to prevent, one level up."""
    drawn = diagram_colours()

    assert len(drawn) == 6, drawn
    assert legend_colours() == drawn
    assert set(legend_entries()) == set(drawn), legend_entries()


def test_the_legend_gives_declares_the_base_edge_colour() -> None:
    """The entry that is easy to get wrong.

    `declares` has no `edge[kind = "declares"]` rule; it is drawn in the base
    edge colour by falling through. A legend built by reading the three kinded
    selectors alone would either omit it or invent a colour for it.
    """
    script = read_app_js()

    assert not re.search(r"selector: 'edge\[kind = \"declares\"\]'", script), (
        "declares gained a rule of its own; the legend's fall-through no "
        "longer describes how it is drawn"
    )
    base = _colour(_style_block(script, '"edge"'), "line-color")
    assert legend_colours()["edge-declares"] == base


def test_the_legend_ships_hidden_and_appears_with_the_diagram() -> None:
    """It describes the diagram, so it appears with the diagram and not before.

    Same shape as `#graph` itself: hidden in the shipped markup, revealed by
    the one toggle handler.
    """
    assert re.search(
        r'<div id="graph-legend"[^>]*\shidden\b', read_index_html()
    ), "the legend must ship hidden: the tree is the default view"
    assert 'el("graph-legend").hidden = !on;' in _script_code(), (
        "the legend must follow the diagram toggle"
    )


def test_the_view_toggle_no_longer_hides_the_tree() -> None:
    """Half 2, as an absence.

    `setDiagramView` used to run `el("tree").hidden = on;`, which is why
    re-seeding the diagram from another file cost toggle-off, select,
    toggle-on. The statement is gone -- from the handler and from the whole
    script -- and `selectNode()` already re-seeds while the diagram is up.

    Empty output is the passing result for the two `not in` assertions; the
    non-vacuity checks below are what prove the haystack was really searched.
    """
    code = _script_code()
    handler = re.search(r"function setDiagramView\(on\) \{(.+?)\n\}", code, re.S)
    assert handler is not None, "setDiagramView() is missing"

    assert 'el("tree").hidden' not in handler.group(1), handler.group(1)
    assert 'el("tree").hidden' not in code, "the tree is hidden somewhere else now"

    # Non-vacuity: the handler still governs the diagram, and the selection
    # still reaches it -- which is what makes the visible tree useful.
    assert 'el("graph").hidden = !on;' in handler.group(1)
    assert "seedDiagram(id);" in code


def _diagram_grid_declarations() -> list[tuple[int, str]]:
    """Every `.panes.diagram` column declaration, with its source offset."""
    return [
        (match.start(), match.group(1).strip())
        for match in re.finditer(
            r"\.panes\.diagram\s*\{[^}]*?grid-template-columns:\s*([^;]+);",
            read_index_html(),
        )
    ]


def test_the_diagram_layout_gives_the_tree_a_column_of_its_own() -> None:
    """Half 2's other side: three tracks, tree and diagram and inspector.

    A source-regex test can pin that the rule exists and how many tracks it
    declares. It cannot pin that the result looks right -- that is a runtime
    claim, and this block's brief does not confer `OBSERVED:`.
    """
    declarations = _diagram_grid_declarations()
    assert len(declarations) == 2, declarations

    (wide_at, wide), (narrow_at, narrow) = declarations
    assert wide.count("minmax(") == 3, wide
    assert narrow.count("minmax(") == 1, narrow

    # A media query adds no specificity, so the narrow rule only wins if it is
    # declared after the three-track one. Order is the whole mechanism here.
    openers = [
        match.start()
        for match in re.finditer(r"@media \(max-width: 60rem\)", read_index_html())
    ]
    assert any(wide_at < opener < narrow_at for opener in openers), openers


def test_the_narrow_window_still_collapses_to_a_single_column() -> None:
    """The regression guard the layout change is allowed under.

    Three columns on a phone-width window would be worse than the state being
    replaced, so the sheet's original 60rem rule has to survive intact.
    """
    assert re.search(
        r"@media \(max-width: 60rem\) \{\s*"
        r"\.panes \{ grid-template-columns: minmax\(0, 1fr\); \}",
        read_index_html(),
    ), "the 60rem single-column rule for .panes is gone"
