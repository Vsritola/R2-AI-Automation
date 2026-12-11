"""`GET /ingest/{project}/findings` (`P9-G2`, decision `0075` decision 6).

The tap for a sink that had none. `append_warnings` has persisted every
`WARN_*` since `P8R-A`, and until this block nothing anywhere read one back --
`store.py` held one INSERT, two DELETEs and no SELECT, and no route, model or
page rendered a persisted warning. These tests drive the **real** ingest and
read its warnings back through the **real** route, because a test that indexed
rows by hand would prove the reader and not the seam, which is `DEF-43`'s
lesson in a different costume.

`testdata/malformed/` is the corpus, not `testdata/lossy/` as `P9-G2`'s brief
suggested: lossy parses cleanly at `structured` with zero warnings, measured
at this block, so a readback over it would assert nothing. malformed produces
four warnings over two files, `WARN_XML_MALFORMED` among them.
"""

from __future__ import annotations

import json
import os
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import jsonschema
import pytest
from fastapi.testclient import TestClient

from backend.app.graph.project_walk import (
    PROJECTS_DIR_ENV,
    WARN_WALK_PATH_UNREADABLE,
    ingest_project,
    resolve_project_dir,
)
from backend.app.graph.store import GraphStore
from backend.app.main import app
from backend.app.routes import findings as findings_route

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
OPENAPI_PATH = REPO_ROOT / "contracts" / "openapi.json"

HEADERS = {"Authorization": "Bearer test-token"}

#: The directory the ingest walks, and so `files.project` and the path
#: segment this route is keyed on.
WALKED = "malformed"

#: What `_derive_project` stamps for `testdata/malformed/**`: no `.plcproj`
#: or `.tsproj` ancestor before the repository's `.git`, so the parent
#: directory name is used. Equal to `WALKED` here by coincidence of layout,
#: which is why the collision itself is asserted in `test_store.py` against a
#: fixture where the two differ, and not here.
STAMPED = "malformed"

MALFORMED_XML_FILE = "testdata/malformed/Truncated.TcPOU"


@pytest.fixture
def ingested(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[GraphStore]:
    """A store holding a real walk of `testdata/malformed`.

    Schema applied and the handle closed again immediately, `runtime.py`'s
    own discipline: `ingest_project` persists inside a worker thread and
    SQLite refuses a connection created on another one.
    """
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv(PROJECTS_DIR_ENV, "testdata")
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")

    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    store.close()

    monkeypatch.setattr(findings_route, "get_graph_store", lambda: store)
    try:
        yield store
    finally:
        store.close()


async def _walk(store: GraphStore) -> None:
    await ingest_project(store, resolve_project_dir(WALKED))


def _findings(client: TestClient, project: str = WALKED) -> dict[str, Any]:
    response = client.get(f"/ingest/{project}/findings", headers=HEADERS)
    assert response.status_code == 200, response.text
    body: dict[str, Any] = response.json()
    return body


@pytest.mark.anyio
async def test_a_real_ingests_warnings_come_back_through_the_route(
    ingested: GraphStore,
) -> None:
    """The block's central claim, end to end: warn, persist, read back.

    Before `P9-G2` this request had no route to reach and the rows had no
    reader, so every assertion below was unaskable.
    """
    await _walk(ingested)

    with TestClient(app) as client:
        body = _findings(client)

    codes = {w["code"] for w in body["warnings"]}
    assert "WARN_XML_MALFORMED" in codes, body
    assert body["warnings"], "the ingest's warnings did not survive the round trip"
    assert any(w["file"] == MALFORMED_XML_FILE for w in body["warnings"])
    assert all(w["stage"] for w in body["warnings"])


@pytest.mark.anyio
async def test_the_response_validates_against_its_frozen_schema(
    ingested: GraphStore,
) -> None:
    """Validated against the committed contract file, not against the model
    it was generated from -- the distinction `test_diff_route.py` records."""
    await _walk(ingested)

    with TestClient(app) as client:
        body = _findings(client)

    with open(SCHEMAS_DIR / "IngestFindings.schema.json", encoding="utf-8") as fh:
        jsonschema.validate(instance=body, schema=json.load(fh))


@pytest.mark.anyio
async def test_the_route_reports_the_stamped_project_names(
    ingested: GraphStore,
) -> None:
    """`0075` decision 6's second limb, handed over from `P9-G`. These are the
    values `/generate` and `/graph/query` match; the path segment is not."""
    await _walk(ingested)

    with TestClient(app) as client:
        body = _findings(client)

    assert body["stamped_projects"] == [STAMPED]
    assert body["project"] == WALKED


@pytest.mark.anyio
async def test_a_project_that_was_never_ingested_is_not_an_error(
    ingested: GraphStore,
) -> None:
    """A report, not a gate. `P9-G`'s refusal is what tells a caller their
    project name is wrong; this address answers "nothing under that name"."""
    with TestClient(app) as client:
        body = _findings(client, project="NeverIngested")

    assert body == {
        "project": "NeverIngested",
        "stamped_projects": [],
        "warnings": [],
    }


@pytest.mark.anyio
async def test_an_unreadable_root_reaches_the_route_with_no_files_row(
    ingested: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`P15R-A` exit criterion X1: the read path needs no `files` match.

    A project whose root cannot be scanned persists one
    `WARN_WALK_PATH_UNREADABLE` row and indexes zero files, so the old
    inner-`JOIN`-only reader returned both lists empty -- the same wire
    shape as a project never ingested, the exact "quieter face" the
    docstring of `_persist_walk_only` says it closes. Driven through the
    real ingest and the real route, per this module's own rule.
    """
    project_dir = resolve_project_dir(WALKED)
    real_scandir = os.scandir

    def fake_scandir(path: Any = ".") -> Any:
        text = os.fspath(path)
        if text.replace("\\", "/").endswith("/" + WALKED):
            raise FileNotFoundError(2, "No such file or directory", text)
        return real_scandir(path)

    monkeypatch.setattr(os, "scandir", fake_scandir)

    summary = await ingest_project(ingested, project_dir)
    assert summary.files_collected == 0, "the poisoned root must not walk"
    assert summary.warnings == 1

    with TestClient(app) as client:
        body = _findings(client)

    assert [w["code"] for w in body["warnings"]] == [
        WARN_WALK_PATH_UNREADABLE
    ]
    assert body["warnings"][0]["file"].endswith(WALKED)
    assert body["warnings"][0]["stage"], "stage still reaches the wire"
    assert body["stamped_projects"] == [], "nothing was indexed"
    assert body["project"] == WALKED


def test_the_route_is_protected(
    ingested: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A behavioural sample; `test_auth_surface.py` is the structural pin that
    answers *which* routes are open. This address reports the contents of the
    engineer's own project, so it is not allowlist material."""
    with TestClient(app) as client:
        assert client.get(f"/ingest/{WALKED}/findings").status_code == 401
        assert (
            client.get(
                f"/ingest/{WALKED}/findings",
                headers={"Authorization": "Bearer wrong-token"},
            ).status_code
            == 401
        )


def test_the_openapi_document_declares_the_new_surface() -> None:
    """A route the document does not declare is a route no caller can find,
    and `0026` decision 8's "the error half is owed" applies to the whole
    declaration: the two error codes it can really produce are declared too."""
    doc = json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))
    operation = doc["paths"]["/ingest/{project}/findings"]["get"]

    assert set(operation["responses"]) == {"200", "401", "500"}
    assert operation["responses"]["200"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/IngestFindings"
    }
    assert doc["components"]["schemas"]["IngestFindings"] == {
        "$ref": "./schemas/IngestFindings.schema.json"
    }
    # No 422: the route takes no request body, and `test_envelope_freeze.py`
    # pins that a declared 422 implies one.
    assert "422" not in operation["responses"]
