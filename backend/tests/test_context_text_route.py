"""`POST /context/text` -- `P9-G4`, decision `0075` decision 4.

The address that lets an engineer see the exact code that will leave their
machine. `/context/preview` has been able to say *how much* fits since `P2-B`,
and the page has rendered that since `P8R-D`, but the text itself could not
cross that envelope: `ContextBundle` is `extra="forbid"` at both levels and
`0026` sealed it deliberately.

**The load-bearing test in this file is
`test_the_text_is_exactly_what_the_generation_would_send`.** A test that only
checked the response was well-formed would prove the envelope and not the
claim -- and the claim is the whole point of the block. So the comparison is
made against what a real generation *actually handed the provider*, captured
off the provider itself, rather than against a second call to the same
assembly function, which would only prove that function is deterministic.
"""

from __future__ import annotations

import json
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import jsonschema
import pytest
from fastapi.testclient import TestClient

from backend.app.context.budget import BUDGET_ENV
from backend.app.graph.runtime import get_graph_store
from backend.app.graph.store import GraphStore
from backend.app.llm.provider import LLMProvider, ModelProfile
from backend.app.main import app
from backend.app.parsers.st_parser import StructuredTextParser
from backend.app.routes import generate as generate_route
from backend.app.routes.context import ERR_PATH_REJECTED

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
FB_PUMP = "testdata/st/FB_Pump.TcPOU"
HEADERS = {"Authorization": "Bearer test-token"}

#: What `_derive_project` stamps for `testdata/st/**`, and so the only value
#: the selection will match.
PROJECT = "st"

#: `GeneratedCode` requires at least one edit, so this carries a real one
#: against the committed fixture rather than an empty list. The answer's
#: content is irrelevant to this file -- what is measured is what went OUT,
#: not what came back -- but it has to be an answer the validator accepts, or
#: the job fails and the generation path is only half exercised.
VALID_ANSWER = json.dumps(
    {
        "schema_version": 1,
        "summary": "Stop the pump reporting success unconditionally.",
        "edits": [
            {
                "member_path": "FB_Pump.Run",
                "block_kind": "implementation",
                "code": "Run := FALSE;\n",
                "rationale": "The method must not claim success before it runs.",
            }
        ],
        "warnings": [],
    }
)


class CapturingProvider(LLMProvider):
    """Records the two strings it is handed, then answers from a script.

    This is the measuring instrument for this file's central claim: whatever
    reaches `complete()` is, by definition, what leaves the machine.
    """

    def __init__(self) -> None:
        super().__init__(ModelProfile(model="fake", context_length=100_000))
        self.seen_prompt: str | None = None
        self.seen_system: str | None = None

    async def complete(self, prompt: str, *, system: str | None = None) -> str:
        self.seen_prompt = prompt
        self.seen_system = system
        return VALID_ANSWER


@pytest.fixture
def text_store(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[GraphStore]:
    """A store holding real parser output, with a configured projects root.

    The chdir is load-bearing: `AUTOMATIONAI_PROJECTS_DIR` must resolve inside
    the process working directory (`0027` decision 7), and stored paths are
    relative to it.
    """
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv("AUTOMATIONAI_PROJECTS_DIR", "testdata")
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    monkeypatch.delenv(BUDGET_ENV, raising=False)
    for name in (
        generate_route.LLM_PROVIDER_ENV,
        generate_route.LLM_MODEL_ENV,
        generate_route.LLM_ENDPOINT_ENV,
        generate_route.LLM_CREDENTIAL_ENV,
        generate_route.LLM_CONTEXT_LENGTH_ENV,
    ):
        monkeypatch.delenv(name, raising=False)

    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    store.index_file(StructuredTextParser().parse(Path(FB_PUMP)), project=PROJECT)

    app.dependency_overrides[get_graph_store] = lambda: store
    monkeypatch.setattr(generate_route, "get_graph_store", lambda: store)
    try:
        yield store
    finally:
        app.dependency_overrides.pop(get_graph_store, None)
        store.close()


def _poll(client: TestClient, job_id: str) -> dict[str, Any]:
    for _ in range(200):
        row = client.get(f"/jobs/{job_id}", headers=HEADERS).json()
        if row["state"] in {"succeeded", "failed", "cancelled"}:
            return row
        time.sleep(0.05)
    raise AssertionError(f"job {job_id} never reached a terminal state")


# --------------------------------------------------------------------------
# The claim
# --------------------------------------------------------------------------


def test_the_text_is_exactly_what_the_generation_would_send(
    text_store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The block's whole point, asserted as an equality against reality.

    A real generation runs against a provider that records what it was handed.
    `/context/text` is then asked with the SAME body. The two must be
    byte-identical -- if they are not, the address is describing a bundle
    nobody will submit, which is the exact failure `0032` decision 3 exists to
    prevent and which `DEF-34` already produced once in a different costume.
    """
    provider = CapturingProvider()
    monkeypatch.setattr(generate_route, "resolve_provider", lambda: provider)

    body = {"project": PROJECT, "prompt": "add a start interlock"}

    with TestClient(app) as client:
        job_id = client.post("/generate", headers=HEADERS, json=body).json()["id"]
        row = _poll(client, job_id)
        assert row["state"] == "succeeded", row

        response = client.post("/context/text", headers=HEADERS, json=body)

    assert response.status_code == 200, response.text
    seen = response.json()

    assert provider.seen_prompt is not None, "the generation never reached the provider"
    assert seen["prompt"] == provider.seen_prompt
    assert seen["system"] == provider.seen_system
    assert seen["total_chars"] == len(seen["system"]) + len(seen["prompt"])


def test_the_text_is_not_vacuous_and_carries_the_engineers_code(
    text_store: GraphStore,
) -> None:
    """Guard against the equality above passing on two empty strings.

    An assertion that two things match is worth nothing if both are nothing,
    and an empty selection is a real state this route can legitimately return
    -- so the non-emptiness is pinned separately, against a body that really
    does select code.
    """
    with TestClient(app) as client:
        seen = client.post(
            "/context/text",
            headers=HEADERS,
            json={"project": PROJECT, "prompt": "add a start interlock"},
        ).json()

    assert seen["system"], "the agent instructions came back empty"
    assert seen["prompt"], "the prompt came back empty"
    assert "FB_Pump" in seen["prompt"], "the engineer's own code is not in the text"
    assert "add a start interlock" in seen["prompt"], "the user's question is missing"
    assert seen["total_chars"] > 0


def test_the_response_validates_against_its_frozen_schema(
    text_store: GraphStore,
) -> None:
    """Validated against the committed contract file, not the model it was
    generated from."""
    with TestClient(app) as client:
        body = client.post(
            "/context/text", headers=HEADERS, json={"project": PROJECT}
        ).json()

    with open(SCHEMAS_DIR / "ContextText.schema.json", encoding="utf-8") as fh:
        jsonschema.validate(instance=body, schema=json.load(fh))


def test_an_empty_body_is_answerable(text_store: GraphStore) -> None:
    """`/context/preview` accepts `{}` as a real question and so must this, or
    the two would not describe the same bundle for the same body."""
    with TestClient(app) as client:
        response = client.post("/context/text", headers=HEADERS, json={})

    assert response.status_code == 200, response.text


def test_an_unknown_field_is_rejected_rather_than_ignored(
    text_store: GraphStore,
) -> None:
    """It shares `ContextPreviewRequest`, so it inherits `extra="forbid"`: a
    caller's typo is a 422, not a silently different bundle."""
    with TestClient(app) as client:
        response = client.post(
            "/context/text", headers=HEADERS, json={"projekt": PROJECT}
        )

    assert response.status_code == 422


# --------------------------------------------------------------------------
# The token, and the read boundary
# --------------------------------------------------------------------------


def test_the_route_refuses_without_a_token(text_store: GraphStore) -> None:
    """This response body is the engineer's proprietary source code -- the
    single most sensitive thing the product returns. `test_auth_surface.py` is
    the structural pin that answers *which* routes are open; this is the
    behavioural sample for this one, and the brief makes allowlisting it a
    halt line rather than a shortcut."""
    with TestClient(app) as client:
        assert client.post("/context/text", json={}).status_code == 401
        assert (
            client.post(
                "/context/text",
                headers={"Authorization": "Bearer wrong-token"},
                json={},
            ).status_code
            == 401
        )


def test_the_read_boundary_refuses_an_out_of_root_path(
    text_store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0030` decision 1's guard, reached through this route.

    The route reuses `resolve_readable_source` and writes no second
    containment check (`0033` decision 6), so this is the SAME guard
    `/context/preview` answers with -- which is why this route declares the
    same 400 and why `test_envelope_freeze.py`'s pinned set gained it.
    """
    monkeypatch.setenv("AUTOMATIONAI_PROJECTS_DIR", "backend")

    with TestClient(app) as client:
        response = client.post(
            "/context/text",
            headers=HEADERS,
            json={"project": PROJECT, "prompt": "add a start interlock"},
        )

    assert response.status_code == 400, response.text
    assert response.json()["code"] == ERR_PATH_REJECTED
