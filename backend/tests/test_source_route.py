"""Route tests for `POST /source/window` — `P3-B`, decision `0040`.

This is the product's first surface that returns the engineer's own project
source over HTTP, so the guard tests here carry more weight than the happy
path. They run against a store holding **real** `StructuredTextParser` output
rather than a hand-built `ParserResult`: the `DEF-23` lesson, where fixtures
built by hand hid a defect from both sides of the seam.

The criterion-5 assertions below are the **route half**. The parser half —
proving `span.start_line` against the container's own text with no HTTP
involved — lives beside the golden-number pin it strengthens, in
`test_st_parser.py`.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path

import jsonschema
import pytest
from fastapi.testclient import TestClient

from backend.app.graph.runtime import get_graph_store
from backend.app.graph.store import GraphQuery, GraphStore
from backend.app.main import app
from backend.app.parsers.st_parser import StructuredTextParser
from backend.app.routes.source import (
    ERR_FILE_NOT_FOUND,
    ERR_FILE_NOT_INDEXED,
    ERR_LINE_OUT_OF_RANGE,
    ERR_PATH_REJECTED,
    MAX_WINDOW_SIDE,
)
from backend.tests.test_context_preview_route import repoint_every_node

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
FB_PUMP = "testdata/st/FB_Pump.TcPOU"

#: Committed, inside the configured projects root, and deliberately **not**
#: indexed by this module's fixture. Stored paths are relative to the process
#: working directory — the form `resolve_project_dir` returns — not to the
#: projects root, so the `testdata/` prefix is load-bearing.
UNINDEXED = "testdata/project/PlantLine/PlantLine_PLC/POUs/MAIN.TcPOU"

#: Contained and indexable, but absent from disk: what a row left behind by a
#: deleted or renamed file looks like.
STALE = "testdata/st/does-not-exist.TcPOU"

HEADERS = {"Authorization": "Bearer test-token"}

#: The container's own line count, derived from its bytes rather than trusted:
#: the file ends with a newline, so `split("\n")` yields 88 elements for 87
#: lines. `0040` decision 4 decides that a trailing newline terminates the last
#: line rather than starting a new one, and this constant is that decision made
#: checkable.
FB_PUMP_LINES = 87

client = TestClient(app)


@pytest.fixture
def source_store(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[GraphStore]:
    """A store holding real parser output, with a configured projects root.

    `AUTOMATIONAI_PROJECTS_DIR` must name a directory inside the process
    working directory (`0027` decision 7), so the chdir is load-bearing rather
    than tidiness.
    """
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv("AUTOMATIONAI_PROJECTS_DIR", "testdata")
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")

    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    store.index_file(StructuredTextParser().parse(Path(FB_PUMP)), project="P")

    app.dependency_overrides[get_graph_store] = lambda: store
    try:
        yield store
    finally:
        app.dependency_overrides.pop(get_graph_store, None)
        store.close()


def window(**body: object):
    """POST the source window with the session token."""
    return client.post("/source/window", headers=HEADERS, json=body)


def container_lines() -> list[str]:
    """The container's lines, read independently of the route under test.

    Deliberately not a call into `routes/source.py`: a test that derives its
    expectation from the code it is checking proves only self-consistency.
    """
    text = (REPO_ROOT / FB_PUMP).read_bytes().decode("utf-8")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return [line[:-1] if line.endswith("\r") else line for line in lines]


# --------------------------------------------------------------------------
# The window itself
# --------------------------------------------------------------------------


def test_the_window_shows_the_true_container_line(source_store) -> None:
    """The block's core claim, at its simplest.

    Line 63 of the container is `METHOD Run`'s declaration. The window's
    `target_line` must be that line and `lines` must actually contain its text.
    """
    response = window(file=FB_PUMP, line=63, before=2, after=2)
    assert response.status_code == 200, response.text
    payload = response.json()

    assert payload["target_line"] == 63
    assert payload["start_line"] == 61
    assert payload["end_line"] == 65
    assert len(payload["lines"]) == 5

    target = payload["lines"][63 - payload["start_line"]]
    assert "METHOD Run" in target, target


def test_the_window_is_clamped_at_the_start_of_the_file(source_store) -> None:
    """A request near the top must not produce a line 0 or a negative index."""
    response = window(file=FB_PUMP, line=4, before=25, after=3)
    assert response.status_code == 200, response.text
    payload = response.json()

    assert payload["start_line"] == 1
    assert payload["end_line"] == 7
    assert len(payload["lines"]) == 7
    assert "FUNCTION_BLOCK FB_Pump" in payload["lines"][3]


def test_the_window_is_clamped_at_the_end_of_the_file(source_store) -> None:
    """A request near the bottom must stop at the last line that exists."""
    response = window(file=FB_PUMP, line=FB_PUMP_LINES, before=3, after=25)
    assert response.status_code == 200, response.text
    payload = response.json()

    assert payload["end_line"] == FB_PUMP_LINES
    assert payload["start_line"] == FB_PUMP_LINES - 3
    assert len(payload["lines"]) == 4


def test_total_lines_counts_a_trailing_newline_as_terminating_the_last_line(
    source_store,
) -> None:
    """`0040` decision 4, the correction made at `99738fb`.

    `FB_Pump.TcPOU` ends with a newline, so `split("\\n")` yields 88 elements
    for a file every other tool calls 87 lines. Reporting 88 would put
    "line 76 of 88" on screen — a defensible number that reads as a defect,
    which is the failure this whole block exists to prevent.
    """
    response = window(file=FB_PUMP, line=1, before=0, after=0)
    assert response.status_code == 200, response.text

    assert response.json()["total_lines"] == FB_PUMP_LINES
    assert len(container_lines()) == FB_PUMP_LINES


def test_returned_lines_carry_no_trailing_carriage_return(source_store) -> None:
    """`FB_Pump.TcPOU` is CRLF, so this is not a hypothetical.

    Splitting on `"\\n"` — which the line map's own arithmetic requires — leaves
    a `\\r` on every line. Stripping it is display-only and never touches what
    is written anywhere, because nothing here writes.
    """
    response = window(file=FB_PUMP, line=40, before=10, after=10)
    assert response.status_code == 200, response.text

    lines = response.json()["lines"]
    assert lines, "the pin must not be vacuous: the window is empty"
    for line in lines:
        assert not line.endswith("\r"), repr(line)


def test_an_ascii_container_is_not_reported_lossy(source_store) -> None:
    """`0035` decision 4's flag, reused here. A clean file must say so."""
    response = window(file=FB_PUMP, line=63)
    assert response.status_code == 200, response.text
    assert response.json()["text_is_lossy"] is False


def test_the_defaults_produce_a_window_without_being_asked(source_store) -> None:
    """`before`/`after` are optional; omitting them is a real request."""
    response = window(file=FB_PUMP, line=40)
    assert response.status_code == 200, response.text
    payload = response.json()

    assert payload["start_line"] < 40 < payload["end_line"]
    assert len(payload["lines"]) == payload["end_line"] - payload["start_line"] + 1


# --------------------------------------------------------------------------
# Criterion 5, route half -- every span lands where the container agrees
# --------------------------------------------------------------------------


def test_every_node_span_lands_on_the_line_the_container_actually_holds(
    source_store,
) -> None:
    """Acceptance criterion 5, proven end to end through the new route.

    For **every** node the parser produced — not a chosen few — the window
    fetched at `span.start_line` must return, at that line, the same text an
    independent read of the container finds there. This is what converts
    criterion 5 from "a golden number did not change" into "the number points
    at the right line of the real file".
    """
    nodes = source_store.query(GraphQuery(files=(FB_PUMP,))).nodes
    assert nodes, "the pin must not be vacuous: the store holds no nodes"

    expected = container_lines()

    for node in nodes:
        line = node.span.start_line
        response = window(file=node.file, line=line, before=0, after=0)
        assert response.status_code == 200, f"{node.id}: {response.text}"

        payload = response.json()
        assert payload["target_line"] == line, node.id
        assert payload["lines"] == [expected[line - 1]], node.id


def test_the_empty_declaration_lines_are_shown_beneath_their_owner(
    source_store,
) -> None:
    """Why the operator chose source over a line number (`0040` Context).

    `Speed.Get`'s span is line 76, an **empty**
    `<Declaration><![CDATA[]]></Declaration>`. That is the correct answer and it
    reads as a defect on its own. The window is what makes it legible: line 75
    directly above it is `<Get Name="Get" ...>`, which says whose empty
    declaration it is.
    """
    nodes = source_store.query(GraphQuery(files=(FB_PUMP,))).nodes
    getter = next(node for node in nodes if node.name.endswith("Get"))
    assert getter.span.start_line == 76, getter.span.start_line

    response = window(file=FB_PUMP, line=76, before=1, after=0)
    assert response.status_code == 200, response.text
    payload = response.json()

    assert payload["lines"][0].strip().startswith("<Get Name=")
    assert payload["lines"][1].strip() == "<Declaration><![CDATA[]]></Declaration>"


# --------------------------------------------------------------------------
# The guards -- decision 4
# --------------------------------------------------------------------------


def test_a_path_outside_the_projects_root_is_refused(source_store) -> None:
    """`resolve_readable_source` is the containment check and it says no.

    `store.py:311-325` refuses a leading `/`, a backslash and a drive letter and
    nothing else, so `../../secrets.txt` is a *relative* path that is not a
    *contained* one. That gap is exactly why the guard runs at the moment of
    opening.
    """
    response = window(file="../../secrets.txt", line=1)
    assert response.status_code == 400, response.text
    assert response.json()["code"] == ERR_PATH_REJECTED


@pytest.mark.parametrize(
    "rejected",
    ["/etc/passwd", "C:/Windows/win.ini", "testdata\\st\\FB_Pump.TcPOU", ""],
)
def test_absolute_and_backslashed_paths_are_refused(source_store, rejected) -> None:
    """Every form the stored-path guard names, checked at the route."""
    response = window(file=rejected, line=1)
    assert response.status_code == 400, response.text
    assert response.json()["code"] == ERR_PATH_REJECTED


def test_the_refusal_never_names_a_resolved_absolute_path(source_store) -> None:
    """`0027:188-190`: a refusal must not reveal where the root sits.

    The message names the caller's own relative input, which they already have,
    and never the absolute target it resolved to.
    """
    response = window(file="../../secrets.txt", line=1)
    assert response.status_code == 400

    body = response.json()
    message = body["message"] + json.dumps(body.get("detail"))
    assert str(REPO_ROOT) not in message, message
    assert str(REPO_ROOT / "testdata") not in message, message


def test_no_configured_projects_root_is_a_refusal_not_a_read(
    source_store, monkeypatch
) -> None:
    """Fails closed, matching `/context/preview`'s behaviour under `0030`."""
    monkeypatch.delenv("AUTOMATIONAI_PROJECTS_DIR", raising=False)

    response = window(file=FB_PUMP, line=63)
    assert response.status_code == 400, response.text
    assert response.json()["code"] == ERR_PATH_REJECTED


def test_a_contained_file_this_tool_has_not_indexed_is_refused(source_store) -> None:
    """`0040` decision 4's scope restriction, and the reason it exists.

    `testdata/project/` is committed, is inside the configured root, and would
    therefore pass containment. Without this restriction the endpoint would turn
    the whole projects root into a readable filesystem over HTTP; with it, the
    endpoint serves only what the tool has already indexed and already shows
    you.

    A `404` and not a `400`: the path is legitimate, it is simply not something
    this endpoint offers. Reporting it as a containment refusal would muddy the
    guard's signal.
    """
    assert (REPO_ROOT / UNINDEXED).is_file(), "fixture moved"

    response = window(file=UNINDEXED, line=1)
    assert response.status_code == 404, response.text
    assert response.json()["code"] == ERR_FILE_NOT_INDEXED


def test_an_indexed_file_missing_from_disk_is_reported_as_stale(
    source_store, monkeypatch
) -> None:
    """A stale row, not an attack: containment already said yes.

    The store is repointed at a contained path that does not exist, which is
    what a row left behind by a deleted or renamed file looks like.
    """
    repoint_every_node(source_store, STALE)

    response = window(file=STALE, line=1)
    assert response.status_code == 404, response.text
    assert response.json()["code"] == ERR_FILE_NOT_FOUND


def test_a_line_past_the_end_of_the_file_is_refused(source_store) -> None:
    """The message names the real line count, because a stale index is the
    overwhelmingly likely cause and the caller can act on that."""
    response = window(file=FB_PUMP, line=FB_PUMP_LINES + 1)
    assert response.status_code == 404, response.text

    body = response.json()
    assert body["code"] == ERR_LINE_OUT_OF_RANGE
    assert str(FB_PUMP_LINES) in body["message"], body["message"]


# --------------------------------------------------------------------------
# The cap -- decision 3
# --------------------------------------------------------------------------


@pytest.mark.parametrize("field", ["before", "after"])
def test_a_window_wider_than_the_server_cap_is_rejected(source_store, field) -> None:
    """`0040` decision 3: the server enforces the cap, and it **rejects**.

    A clamp would show the engineer less than they asked for without saying so,
    which is the dishonest-partial-answer failure `0027` decision 1 created
    `truncated` to prevent. The bound is declared on the request model, so it is
    part of the published contract rather than a server-side surprise.
    """
    response = window(**{"file": FB_PUMP, "line": 40, field: MAX_WINDOW_SIDE + 1})
    assert response.status_code == 422, response.text


@pytest.mark.parametrize("field", ["before", "after"])
def test_the_cap_itself_is_accepted(source_store, field) -> None:
    """The boundary is inclusive: a request *at* the cap is legal.

    Without this, the test above would pass just as well against a cap set one
    lower than the contract declares.
    """
    response = window(**{"file": FB_PUMP, "line": 40, field: MAX_WINDOW_SIDE})
    assert response.status_code == 200, response.text


def test_a_line_below_one_is_rejected(source_store) -> None:
    """Lines are 1-based everywhere in this product (`Span`, `ge=1`)."""
    assert window(file=FB_PUMP, line=0).status_code == 422


def test_an_unknown_field_is_rejected(source_store) -> None:
    """`extra="forbid"`, following `GraphQuery`: a typo is a 422, not a window
    that quietly ignored half the request."""
    assert window(file=FB_PUMP, line=40, context=5).status_code == 422


# --------------------------------------------------------------------------
# The envelope -- decisions 2 and 4
# --------------------------------------------------------------------------


def test_the_route_is_behind_the_session_token(source_store) -> None:
    """`0040` decision 4: the new path does not widen the unauthenticated
    surface `0028` decision 1 enumerated."""
    response = client.post("/source/window", json={"file": FB_PUMP, "line": 63})
    assert response.status_code == 401, response.text


def test_the_response_validates_against_its_frozen_schema(source_store) -> None:
    """The committed schema is the contract; the model must satisfy it."""
    schema = json.loads(
        (SCHEMAS_DIR / "SourceWindow.schema.json").read_text(encoding="utf-8")
    )
    response = window(file=FB_PUMP, line=63, before=4, after=4)
    assert response.status_code == 200, response.text

    jsonschema.validate(response.json(), schema)


def test_a_refusal_validates_against_the_frozen_error_envelope(source_store) -> None:
    """Every failure this route can produce is an `ErrorEnvelope`, not a bespoke
    body. `0026` decision 8's error half is what this checks."""
    schema = json.loads(
        (SCHEMAS_DIR / "ErrorEnvelope.schema.json").read_text(encoding="utf-8")
    )
    for response in (
        window(file="../../secrets.txt", line=1),
        window(file=UNINDEXED, line=1),
        window(file=FB_PUMP, line=FB_PUMP_LINES + 1),
    ):
        assert response.status_code in (400, 404), response.text
        jsonschema.validate(response.json(), schema)


# --------------------------------------------------------------------------
# P8-D -- the flag observed on a real file, not a byte literal
# --------------------------------------------------------------------------

#: A `cp1252` container, committed for exactly this observation. Every other
#: container in this repository is clean UTF-8 -- censused at `e69c56d`, 52
#: containers, 0 display-lossy -- so before this fixture existed
#: `text_is_lossy` was pinned only by byte literals constructed inside
#: `test_diff_route.py`, and `P3-C2` had to report its exit criterion 5 as
#: *pinned by test but not observed*. It lives beside the corpus rather than
#: inside it, for the reason `test_ingest_route.py` records at its own
#: `ambiguous` fixture: `_corpus_count` derives from `PlantLine` at run time.
LOSSY = "testdata/lossy/FB_Foerderband.TcPOU"

#: The container's own line count, derived the same way `FB_PUMP_LINES` is.
LOSSY_LINES = 20


@pytest.fixture
def lossy_store(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[GraphStore]:
    """`source_store`'s shape, holding the `cp1252` container instead.

    A separate fixture rather than a parameter on the existing one: every
    other test in this module reads `FB_PUMP`'s line numbers, and widening
    that fixture would make each of them depend on a file they do not use.
    """
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv("AUTOMATIONAI_PROJECTS_DIR", "testdata")
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")

    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    store.index_file(StructuredTextParser().parse(Path(LOSSY)), project="lossy")

    app.dependency_overrides[get_graph_store] = lambda: store
    try:
        yield store
    finally:
        app.dependency_overrides.pop(get_graph_store, None)
        store.close()


def test_a_cp1252_container_is_reported_lossy(lossy_store) -> None:
    """The assertion this whole block exists for.

    `test_an_ascii_container_is_not_reported_lossy` above is its mirror and
    was, until this fixture landed, the only thing `/source/window` could say
    about the flag: no file on disk could make it `True`. The bytes come off
    the disk and through `decode_for_display` (`routes/source.py:189`) rather
    than being handed to it, which is the difference between the flag being
    pinned and the flag being observed.
    """
    response = window(file=LOSSY, line=1)
    assert response.status_code == 200, response.text
    payload = response.json()

    assert payload["text_is_lossy"] is True
    assert payload["total_lines"] == LOSSY_LINES


def test_the_lossy_window_still_returns_readable_text(lossy_store) -> None:
    """Best-effort, not refusal -- `0035` decision 4 made real.

    The undecodable byte becomes U+FFFD and every other character survives, so
    the engineer still gets the line. The route is a view: nothing decoded
    here is ever written anywhere, which is why degrading beats refusing.
    """
    response = window(file=LOSSY, line=12, before=1, after=1)
    assert response.status_code == 200, response.text
    payload = response.json()

    joined = "\n".join(payload["lines"])
    assert "�" in joined, joined
    assert "Motorst" in joined, joined
