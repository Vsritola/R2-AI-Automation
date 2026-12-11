"""P1-G: the pins for the served UI page (decision `0028`).

What these can and cannot prove, stated once here so the boundary is not
rediscovered later. There is no `package.json` and no JS runner anywhere in
this repository, and `0018` constraint 3 forbids adding one, so **no test
here proves anything about what the page's script does at runtime**. These
prove the page is served, that its bytes are the committed bytes, that it
reaches no network origin, that it carries no session token, and that each
committed fixture is a real `POST /graph/query` response body which validates
against the frozen schema. Whether the page *renders* is `0028` decision 3's
`OBSERVED:` artifact, not a gate.
"""

import hashlib
import json
import re
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.graph.runtime import get_graph_store
from backend.app.graph.store import GraphStore
from backend.app.main import app
from backend.app.parsers.st_parser import StructuredTextParser
from backend.tests.test_envelope_freeze import graph_result_validator
from backend.tests.test_ui_graphview import VENDORED_UI_FILES

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
UI_DIR = REPO_ROOT / "backend" / "app" / "ui"
FIXTURES_DIR = UI_DIR / "fixtures"

# Repository-relative and never resolved (decision 0013): `derive_node_id`
# folds the path string into every node id, so an absolute path would make
# the committed fixtures machine-dependent.
FB_PUMP = "testdata/st/FB_Pump.TcPOU"

# A value that appears nowhere in the repository, so asserting its absence
# from the served bytes cannot pass vacuously.
SENTINEL_TOKEN = "p1g-sentinel-token-must-not-leak"


def committed_ui_files() -> list[Path]:
    """Every committed file under `backend/app/ui/`, sorted.

    `0039` decision 3 widened both credential pins from the two URLs `P1-G`
    named to this whole directory, which is where a leak would actually live.
    """
    return sorted(path for path in UI_DIR.rglob("*") if path.is_file())


def served_ui_urls() -> list[str]:
    """The URL for each committed UI file, plus `/ui` itself.

    `/ui` is listed separately because it is the address a human opens: the
    explicit route serves `index.html` there, while the `StaticFiles` mount
    also serves it at `/ui/index.html`. Both are checked.
    """
    return ["/ui"] + [
        "/ui/" + path.relative_to(UI_DIR).as_posix() for path in committed_ui_files()
    ]


@pytest.fixture()
def graph_backed_store(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[GraphStore]:
    """A store holding real parser output, bound to the live `/graph/*` routes.

    Mirrors `test_contracts.py`'s fixture of the same name: real
    `StructuredTextParser` output, never a hand-built `ParserResult` -- the
    DEF-23 lesson, and the reason the committed fixtures below are generated
    rather than written.
    """
    monkeypatch.chdir(REPO_ROOT)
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


# ---------------------------------------------------------------------------
# Decision 1 -- the page is reachable without a session token
# ---------------------------------------------------------------------------


def test_ui_page_is_served_without_a_session_token(monkeypatch):
    """0028 decision 1, and exit criterion 1.

    No `Authorization` header is sent, which is the whole point: the token is
    header-only (`auth.py:20`) and a browser navigating to a URL sends none.
    `follow_redirects=False` because the explicit route exists precisely so
    that `/ui` answers directly instead of redirecting to `/ui/` -- the page's
    asset paths are root-relative on that basis.
    """
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", SENTINEL_TOKEN)
    monkeypatch.delenv("AUTOMATIONAI_DEV_NO_AUTH", raising=False)

    response = client.get("/ui", follow_redirects=False)

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert response.content == (UI_DIR / "index.html").read_bytes()


def test_ui_assets_are_served_and_are_the_committed_bytes(monkeypatch):
    """The script and both fixtures are served, unauthenticated, unmodified.

    Asserting equality with the committed file is what makes this a pin on
    *content* rather than merely on a route existing -- a placeholder would
    pass a status-code-only check.
    """
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", SENTINEL_TOKEN)
    monkeypatch.delenv("AUTOMATIONAI_DEV_NO_AUTH", raising=False)

    for url, path in (
        ("/ui/app.js", UI_DIR / "app.js"),
        ("/ui/fixtures/graph_query.json", FIXTURES_DIR / "graph_query.json"),
        (
            "/ui/fixtures/graph_query_truncated.json",
            FIXTURES_DIR / "graph_query_truncated.json",
        ),
    ):
        response = client.get(url)
        assert response.status_code == 200, url
        assert response.content == path.read_bytes(), url


def test_unlocking_the_page_did_not_unlock_the_api(monkeypatch):
    """0028 decision 1: the unauthenticated surface is enumerated, not a hole.

    Without this, `test_ui_page_is_served_without_a_session_token` would pass
    just as happily if the whole auth scheme had been removed. `401`
    semantics are untouched by this block and this is what says so.
    """
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", SENTINEL_TOKEN)
    monkeypatch.delenv("AUTOMATIONAI_DEV_NO_AUTH", raising=False)

    assert client.post("/graph/query", json={}).status_code == 401
    assert client.get("/settings").status_code == 401
    assert client.post("/ingest", json={}).status_code == 401


# ---------------------------------------------------------------------------
# Decision 2 -- the served bytes carry no credential
# ---------------------------------------------------------------------------


def test_served_page_and_script_carry_no_session_token(monkeypatch):
    """0028 decision 2, re-expressed and widened by `0039` decision 3.

    The token is set in the environment while the request is made, so the
    assertion is about what the response *contains* rather than about there
    being no token to leak. **This is the credential pin that carries real
    force**: the realistic leak is a server templating the secret into a
    response, and it is now checked on every served byte of this directory
    rather than on the two URLs `P1-G` named.

    The two *name* bans this test used to carry -- on `Authorization` and on
    `AUTOMATIONAI_IPC_TOKEN` -- were removed by `0039` decision 3 after the
    operator answered `P3-A`'s Q2. `0028` decision 2's rule was always about
    the secret's **value**; a header's name and an environment variable's name
    are not secrets, and `0039` states on its face why. `P3-A` needs both
    strings: the page sends a bearer header, and it tells the operator which
    variable holds the token.
    """
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", SENTINEL_TOKEN)

    urls = served_ui_urls()
    assert urls, "the pin must not be vacuous: no UI file was found to fetch"

    for url in urls:
        response = client.get(url)
        assert response.status_code == 200, url
        assert SENTINEL_TOKEN not in response.text, url


def test_no_committed_ui_file_contains_a_credential():
    """The same value rule applied to the files themselves (`0039` decision 3).

    Before `0039` this test carried **only** the two name bans and no value
    rule at all, so the assertion below is a new check rather than a moved one.

    Stated plainly so it is not misread later as equivalent coverage: this is
    the **weaker** of the two credential pins. A committed file is static and a
    real token's value is unknown at commit time, so what this catches is a
    sentinel or a pasted literal, not an unknown future secret. The
    response-level test above is the non-vacuous one, because the environment
    genuinely holds the value while the request is made.
    """
    files = committed_ui_files()
    assert files, "the pin must not be vacuous: the UI directory is empty"

    for path in files:
        assert SENTINEL_TOKEN not in path.read_text(encoding="utf-8"), path


# ---------------------------------------------------------------------------
# Offline-first -- exit criterion 4 (0018 constraint 2; 0017 did not descope it)
# ---------------------------------------------------------------------------


def test_no_served_asset_reaches_a_network_origin():
    """Exit criterion 4, widened at `P3-B2` to every served file (`0041` d3).

    Checked against the served bytes rather than the files on disk, because
    what the browser receives is what can make a request. `0018` constraint 3
    forbids a bundler, so there is no build step that could introduce a remote
    reference later -- but nothing stops a hand-edit, which is what this pins.

    **Two proofs, and which one a file gets is derived rather than listed.**
    Until `P3-B2` this checked `index.html` and `app.js` by name; it now covers
    everything `served_ui_urls()` returns. The strict textual scan below is
    correct for files this project writes and cannot be pointed at a minified
    third-party bundle: measured, `cytoscape.min.js` carries four `http://`
    occurrences and every one is a documentation link inside a licence banner,
    an identifier rather than a fetch target.

    So a file registered in `VENDORED_UI_FILES` is proven a different way --
    by its bytes, plus the network-call-site census in `test_ui_graphview.py` --
    and **it is not skipped here**: it must match its pinned digest to be
    treated as third-party at all. A file absent from that registry is
    hand-authored by definition and gets the strict scan, so a new file cannot
    opt itself out by being forgotten.

    **Widened at `P17-E4` (record `0187`, Q3).** Until then the strict branch
    refused `http://`, `https://` and a quote followed by `//`, and nothing
    else, so any other scheme passed it. It now also refuses the separator
    itself, `://`, in every file it scans strictly. That makes three earlier
    sentences which said the guard refused any scheme true for every scheme
    written with the separator and every file scanned strictly, rather than
    edited: `0186` line 799, `P17-E3`'s F14, and the provider panel's comment
    in `index.html`. A scheme written without it, and the two vendored files
    proven by digest, are still outside it (`0187`, Findings). It could not
    fail before a served byte spelled one, so its watched failure is `0187`'s
    drill 6.
    """
    checked_strictly = 0
    checked_by_digest = 0

    for url in served_ui_urls():
        relative = url[len("/ui/") :] if url.startswith("/ui/") else ""
        pinned = VENDORED_UI_FILES.get(relative)

        if pinned is not None:
            # Earn the classification rather than assert it. A registry entry
            # whose bytes have drifted is not a third-party file this test may
            # pass over; it is a failure here and in `test_ui_graphview.py`.
            served = client.get(url)
            assert served.status_code == 200, url
            assert hashlib.sha256(served.content).hexdigest() == pinned, url
            checked_by_digest += 1
            continue

        body = client.get(url).text
        assert "http://" not in body, url
        assert "https://" not in body, url
        # Protocol-relative sources (`//host/x`) inherit the page's scheme and
        # are a network origin without ever spelling one.
        assert '"//' not in body, url
        assert "'//" not in body, url
        assert "://" not in body, url
        checked_strictly += 1

    assert checked_strictly, "the pin must not be vacuous: nothing was scanned"
    assert checked_by_digest == len(VENDORED_UI_FILES), (
        "every registered third-party file must be served and digest-checked"
    )

    html = client.get("/ui").text

    # Every script source must resolve inside backend/app/ui/, which is what
    # `/ui/` maps to. A protocol-relative or bare-host src would fail the
    # scheme checks above; this catches a same-origin src pointing elsewhere.
    sources = re.findall(r"""<script[^>]*\ssrc=["']([^"']+)["']""", html)
    assert sources, "no script source found: the page would not run"
    for src in sources:
        assert src.startswith("/ui/"), src


# ---------------------------------------------------------------------------
# The fixtures -- exit criteria 2 and 3
# ---------------------------------------------------------------------------


def test_committed_fixtures_validate_against_the_frozen_schema():
    """Exit criterion 2.

    Through `graph_result_validator()` rather than a bare
    `jsonschema.validate`: `GraphResult.schema.json` is the one schema with
    cross-file `$ref`s, and a plain validate call will not resolve them.
    """
    validator = graph_result_validator()

    full = json.loads((FIXTURES_DIR / "graph_query.json").read_text(encoding="utf-8"))
    validator.validate(full)
    assert full["nodes"], "the pin must not be vacuous: fixture has no nodes"
    assert full["truncated"] is False

    capped = json.loads(
        (FIXTURES_DIR / "graph_query_truncated.json").read_text(encoding="utf-8")
    )
    validator.validate(capped)
    assert capped["nodes"], "the pin must not be vacuous: fixture has no nodes"
    assert capped["truncated"] is True


def test_committed_fixtures_are_real_response_bodies(graph_backed_store, monkeypatch):
    """Exit criterion 3 -- the brief's *preferred* pin, not its fallback.

    Each fixture is compared to the live `POST /graph/query` response for the
    request that produced it. Exact equality is stable because
    `GraphStore.query` orders by node id (`store.py:1124`) and ids are
    repository-relative (decision 0013).

    This is what stops the page being built against a shape nobody produces --
    the DEF-23 failure, where a hand-built fixture hid a defect from both
    sides of the seam.
    """
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", SENTINEL_TOKEN)
    headers = {"Authorization": f"Bearer {SENTINEL_TOKEN}"}

    for name, body in (
        ("graph_query.json", {"files": [FB_PUMP]}),
        ("graph_query_truncated.json", {"files": [FB_PUMP], "limit": 2}),
    ):
        response = client.post("/graph/query", headers=headers, json=body)
        assert response.status_code == 200, name

        committed = json.loads((FIXTURES_DIR / name).read_text(encoding="utf-8"))
        assert committed == response.json(), (
            f"{name} has drifted from the response it was generated from"
        )


def test_the_capped_fixture_really_is_capped(graph_backed_store, monkeypatch):
    """`truncated` is only meaningful if something is actually missing.

    Decision `0027` decision 1 made the field required so a partial answer can
    never be mistaken for a complete one. A fixture claiming `truncated: true`
    while carrying every node would make the page's banner a lie.
    """
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", SENTINEL_TOKEN)
    headers = {"Authorization": f"Bearer {SENTINEL_TOKEN}"}

    full = json.loads((FIXTURES_DIR / "graph_query.json").read_text(encoding="utf-8"))
    capped = json.loads(
        (FIXTURES_DIR / "graph_query_truncated.json").read_text(encoding="utf-8")
    )

    assert len(capped["nodes"]) < len(full["nodes"])

    # And the full one is genuinely the whole answer, not merely a larger cap.
    response = client.post("/graph/query", headers=headers, json={"files": [FB_PUMP]})
    assert response.json()["truncated"] is False


# ---------------------------------------------------------------------------
# Decision 4 -- /ui stays out of the contract document
# ---------------------------------------------------------------------------


def test_ui_is_absent_from_the_generated_schema():
    """0028 decision 4.

    `contracts/openapi.json` is a committed document and nothing regenerates
    it from the app, so the pin that matters is on the application's own
    schema: `include_in_schema=False` is what keeps the two agreeing. Without
    this, a later hand-edit of the route would silently reopen the question.
    """
    assert "/ui" not in app.openapi()["paths"]
