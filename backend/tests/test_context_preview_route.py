"""Route tests for `POST /context/preview` — `P2-B`, decision `0030`.

These run against a store holding **real** `StructuredTextParser` output, not
a hand-built `ParserResult`: that is the `DEF-23` lesson, where fixtures that
hand-built hid a defect from both sides of the seam. The route was a 14-line
hardcoded literal before this block, so every assertion below was previously
either vacuous or impossible.
"""

from __future__ import annotations

import json
import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import jsonschema
import pytest
from fastapi.testclient import TestClient

from backend.app.context.budget import BUDGET_ENV, DEFERRED_SECTIONS, SectionName
from backend.app.context.sources import STORE_CAPPED_MARKER
from backend.app.graph.runtime import get_graph_store
from backend.app.graph.store import GraphQuery, GraphStore
from backend.app.rule_reader import generate_st_system_prompt
from backend.app.main import app
from backend.app.parsers.st_parser import StructuredTextParser
from backend.app.routes.context import ERR_PATH_REJECTED

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
FB_PUMP = "testdata/st/FB_Pump.TcPOU"
HEADERS = {"Authorization": "Bearer test-token"}

client = TestClient(app)


@pytest.fixture
def preview_store(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[GraphStore]:
    """A store holding real parser output, with a configured projects root.

    `AUTOMATIONAI_PROJECTS_DIR` must name a directory inside the process
    working directory (`0027` decision 7), so the chdir is load-bearing rather
    than tidiness.
    """
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv("AUTOMATIONAI_PROJECTS_DIR", "testdata")
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    monkeypatch.delenv(BUDGET_ENV, raising=False)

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


def repoint_every_node(store: GraphStore, new_file: str) -> None:
    """Plant `new_file` on every node row, bypassing the route entirely.

    `contextlib.closing` rather than `with sqlite3.connect(...)`: the context
    manager form manages the *transaction* and never closes the handle, and on
    Windows the surviving lock breaks `tmp_path` teardown.
    """
    with closing(sqlite3.connect(str(store.db_path))) as conn:
        conn.execute("UPDATE nodes SET file = ?", (new_file,))
        conn.commit()


def preview(**body: object):
    """POST the preview with the session token."""
    return client.post("/context/preview", headers=HEADERS, json=body)


def section_of(payload: dict, name: SectionName) -> dict:
    return next(s for s in payload["sections"] if s["name"] == name.value)


# --------------------------------------------------------------------------
# The route is store-backed -- exit criterion 2
# --------------------------------------------------------------------------


def test_preview_returns_a_store_backed_non_empty_bundle(preview_store) -> None:
    """`sections` is no longer `[]`, and `included` carries node ids.

    Node ids rather than file paths is `0026`'s own stated vocabulary for this
    field (`test_envelope_freeze.py:420-425` pins `"included":
    ["plc:pou:fb_pump"]`), and it is the only existing statement of intent.
    """
    response = preview()
    assert response.status_code == 200
    payload = response.json()

    code = section_of(payload, SectionName.GRAPH_SELECTED_CODE)
    assert code["included"], "the real corpus must produce a non-empty preview"
    assert payload["total_tokens"] > 0
    assert all(node_id.startswith("plc:") for node_id in code["included"])

    stored = {node.id for node in preview_store.query(GraphQuery()).nodes}
    assert set(code["included"]) <= stored


def test_preview_response_validates_against_the_frozen_envelope(preview_store) -> None:
    """0026 decision 8: the success envelope is frozen and additionalProperties:false."""
    payload = preview(prompt="why does the pump fault?").json()
    schema = json.loads(
        (SCHEMAS_DIR / "ContextBundle.schema.json").read_text(encoding="utf-8")
    )
    jsonschema.validate(instance=payload, schema=schema)


def test_all_six_sections_ship_with_three_structurally_empty(preview_store) -> None:
    """0030 decision 5, on the wire.

    An empty section here means "not built in this version", never "nothing
    matched" — the distinction the decision undertook to keep visible.
    """
    payload = preview().json()
    assert [s["name"] for s in payload["sections"]] == [
        SectionName.AGENT_INSTRUCTIONS.value,
        SectionName.VERIFICATION_FEEDBACK.value,
        SectionName.RAG_CHUNKS.value,
        SectionName.HISTORY.value,
        SectionName.GRAPH_SELECTED_CODE.value,
        SectionName.USER_PROMPT.value,
    ]
    for name in DEFERRED_SECTIONS:
        section = section_of(payload, name)
        assert section["token_count"] == 0
        assert section["included"] == []
        assert section["budget"] == 0
    assert all(s["masked"] == [] for s in payload["sections"])


# --------------------------------------------------------------------------
# Criterion 4 -- "respects a configured token budget", end to end
# --------------------------------------------------------------------------


def test_a_small_and_a_large_budget_return_different_splits(preview_store) -> None:
    """MILESTONE_2_MASTER_OUTLINE.md:359 criterion 4, through the live route.

    This is the acceptance criterion itself: a request naming a small budget
    and one naming a large budget produce different included/excluded splits,
    and `total_tokens` never exceeds the active `budget`.
    """
    large = preview(budget=8000).json()
    small = preview(budget=120).json()

    large_code = section_of(large, SectionName.GRAPH_SELECTED_CODE)
    small_code = section_of(small, SectionName.GRAPH_SELECTED_CODE)

    assert large_code["included"] != small_code["included"]
    assert small_code["excluded"] != []
    assert large["budget"] == 8000 and small["budget"] == 120
    assert large["total_tokens"] <= 8000
    assert small["total_tokens"] <= 120


def test_the_environment_supplies_the_budget_when_the_request_omits_it(
    preview_store, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0030 decision 4: the manual configuration point, through the route."""
    monkeypatch.setenv(BUDGET_ENV, "1234")
    assert preview().json()["budget"] == 1234
    assert preview(budget=555).json()["budget"] == 555


# --------------------------------------------------------------------------
# The read boundary -- 0030 decision 1, SAFETY-CRITICAL
# --------------------------------------------------------------------------


def test_a_dotdot_path_planted_in_the_database_is_refused(preview_store) -> None:
    """0030 decision 1, and the exact failure `0027` decision 5 predicted.

    The `..` is planted **directly in the database**, bypassing every route,
    because that is the state the store's own write-time check permits:
    `store.py:311-325` refuses a leading `/`, a backslash and a drive letter,
    and `"../../secrets.txt"` passes it. Refused, not clamped to the root and
    not silently dropped from the results.
    """
    repoint_every_node(preview_store, "../../secrets.txt")

    response = preview()
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == ERR_PATH_REJECTED == "ERR_CONTEXT_PATH_REJECTED"

    error_schema = json.loads(
        (SCHEMAS_DIR / "ErrorEnvelope.schema.json").read_text(encoding="utf-8")
    )
    jsonschema.validate(instance=body, schema=error_schema)


def test_the_refusal_is_a_400_and_never_a_404(preview_store) -> None:
    """0027:188-190: a 404 would leak whether an out-of-root path exists.

    The message names the stored relative path, which came from the caller's
    own project, and never the resolved absolute target — so a refusal cannot
    be used to learn where the root sits.
    """
    repoint_every_node(preview_store, "../../../Windows/System32/drivers/etc/hosts")

    response = preview()
    assert response.status_code == 400
    message = response.json()["message"]
    assert "Windows" not in message.replace(
        "../../../Windows/System32/drivers/etc/hosts", ""
    )
    assert str(REPO_ROOT) not in message
    assert "exist" not in message.lower()


def test_a_path_that_starts_inside_the_root_and_climbs_out_is_refused(
    preview_store,
) -> None:
    """The realistic escape, and the one a prefix check would miss.

    `testdata/../backend/app/main.py` begins with the configured root and
    still lands outside it. Comparing the unresolved strings would accept it;
    `resolve()`ing both sides before comparison is what catches it, which is
    why decision 1 specifies resolution rather than a `startswith` test.
    """
    repoint_every_node(preview_store, "testdata/../backend/app/main.py")
    assert preview().status_code == 400


def test_an_absolute_planted_path_is_refused(preview_store) -> None:
    """The other two forms the store's write-time check does catch, re-checked here.

    Re-checking at the read boundary rather than trusting the write-time
    invariant is the whole of decision 1: a row can reach the table by a route
    that check never ran on.
    """
    repoint_every_node(preview_store, "/etc/passwd")
    assert preview().status_code == 400


def test_a_contained_but_missing_file_excludes_the_node_rather_than_refusing(
    preview_store,
) -> None:
    """A stale row is not an escape, and the two must not be conflated.

    Containment was already settled; the file simply is not there. Refusing
    the whole request because one file was deleted would be wrong, and
    silently dropping it would be dishonest, so it lands in `excluded` — the
    only channel the frozen envelope has.
    """
    repoint_every_node(preview_store, "testdata/st/no-such-file.TcPOU")

    response = preview()
    assert response.status_code == 200
    code = section_of(response.json(), SectionName.GRAPH_SELECTED_CODE)
    assert code["included"] == []
    assert code["excluded"] != []


# --------------------------------------------------------------------------
# The request contract -- 0030 decisions 2 and 3
# --------------------------------------------------------------------------


def test_an_empty_body_is_a_real_question(preview_store) -> None:
    """0030 decision 2: every field optional, so `{}` previews a default.

    `backend/tests/test_contracts.py:115` asserts this against the
    process-wide store as well, and stayed **unchanged** through this block.
    """
    assert preview().status_code == 200


def test_an_unknown_key_is_rejected_rather_than_ignored(preview_store) -> None:
    """`extra="forbid"`, following GraphQuery: a client's typo is a 422.

    Silently ignoring it would mean a caller who misspells `budget` gets a
    preview against the default and never learns why.
    """
    response = client.post(
        "/context/preview", headers=HEADERS, json={"budgetz": 100}
    )
    assert response.status_code == 422


def test_the_two_strategies_order_the_same_pool_differently(preview_store) -> None:
    """0030 decision 3: both ship, switchable, and neither writes anything."""
    connected = section_of(
        preview(strategy="connected").json(), SectionName.GRAPH_SELECTED_CODE
    )["included"]
    selected = section_of(
        preview(strategy="selected").json(), SectionName.GRAPH_SELECTED_CODE
    )["included"]

    assert sorted(connected) == sorted(selected)
    assert connected != selected, "the two strategies must not be the same sort"


def test_connected_is_what_an_omitted_strategy_resolves_to(preview_store) -> None:
    """The default the operator chose at the Q3 follow-up."""
    omitted = section_of(preview().json(), SectionName.GRAPH_SELECTED_CODE)
    explicit = section_of(
        preview(strategy="connected").json(), SectionName.GRAPH_SELECTED_CODE
    )
    assert omitted == explicit


def test_a_selection_narrows_the_pool_to_itself_and_its_neighbours(
    preview_store,
) -> None:
    """0030 decision 3: the selection determines the candidate pool."""
    everything = section_of(
        preview().json(), SectionName.GRAPH_SELECTED_CODE
    )["included"]
    assert len(everything) > 1

    one = everything[0]
    narrowed = section_of(
        preview(node_ids=[one]).json(), SectionName.GRAPH_SELECTED_CODE
    )["included"]

    assert one in narrowed
    assert set(narrowed) <= set(everything)


def test_two_identical_requests_return_byte_identical_bundles(preview_store) -> None:
    """BLUEPRINT_V2_4.md:101's stable-prefix requirement, at the wire.

    Nothing in the bundle may carry a timestamp, a session id or a correlation
    id, or a local endpoint's KV cache is invalidated on every call.
    """
    first = preview(prompt="why?", instructions="You are an ST engineer.")
    second = preview(prompt="why?", instructions="You are an ST engineer.")
    assert first.json() == second.json()


def test_the_preview_answers_without_any_llm_configuration(preview_store) -> None:
    """The offline-first property, asserted rather than assumed.

    `LLMProvider.count_tokens` needs a model profile, not an endpoint or a
    credential (`0029`; this block's brief, fact 13), so a preview must answer
    with nothing configured at all. If this ever starts failing, the counting
    seam has grown a network or credential dependency.
    """
    for var in ("AUTOMATIONAI_LLM_ENDPOINT", "AUTOMATIONAI_LLM_MODEL"):
        assert var not in os.environ or not os.environ[var]
    assert preview(prompt="offline?").status_code == 200


def test_empty_instructions_price_the_template_generate_actually_sends(
    preview_store,
) -> None:
    """`DEF-34`: the preview passed `""` where `/generate` passes the
    product's own system prompt, understating every send by the whole
    agent-instructions section -- and, second-order, computing different
    per-section budgets from the same request, so a chunk could preview as
    `included` that the real call would exclude. Empty now means "what the
    server will actually send": a preview with no instructions must be
    byte-identical to one priced with the real prompt, and the section
    must be visibly non-zero (`0045` decision 5).

    **From `P17-S` that prompt carries the active rule pages** (the reader's
    `generate_st_system_prompt`, resolving the saved selection exactly as
    `/generate` does), so the preview still prices the real bundle rather
    than a smaller one -- which is the whole content of `0032` decision 3.
    """
    implicit = preview(prompt="why?")
    explicit = preview(prompt="why?", instructions=generate_st_system_prompt())

    assert implicit.status_code == 200
    assert implicit.json() == explicit.json()

    section = section_of(implicit.json(), SectionName.AGENT_INSTRUCTIONS)
    assert section["token_count"] > 0


# --------------------------------------------------------------------------
# The pool admits its cap -- P15D-05, `0125` decision 3
# --------------------------------------------------------------------------


@pytest.fixture
def big_store(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[GraphStore]:
    """A store holding a project larger than the store's old default read.

    Real parser output, like `preview_store`: 250 trivial functions in one
    plain-ST file, which the old `DEFAULT_QUERY_LIMIT`-sized pool read (200
    rows over `ORDER BY id`) could never see whole (P15D-05). The chdir is
    load-bearing exactly as in `preview_store`: the projects root must sit
    inside the process working directory, and every `node.file` is stored
    relative to that directory.
    """
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AUTOMATIONAI_PROJECTS_DIR", "projects")
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    monkeypatch.delenv(BUDGET_ENV, raising=False)

    source_dir = tmp_path / "projects" / "BIG"
    source_dir.mkdir(parents=True)
    functions = "\n".join(
        f"FUNCTION F_Auto{i:03d} : INT\n"
        "VAR_INPUT\n"
        "END_VAR\n"
        f"F_Auto{i:03d} := {i};\n"
        "END_FUNCTION"
        for i in range(250)
    )
    (source_dir / "big.st").write_text(functions, encoding="utf-8")

    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    store.index_file(
        StructuredTextParser().parse(Path("projects/BIG/big.st")),
        project="BIG",
    )

    app.dependency_overrides[get_graph_store] = lambda: store
    try:
        yield store
    finally:
        app.dependency_overrides.pop(get_graph_store, None)
        store.close()


def test_a_project_beyond_the_old_default_read_previews_whole(big_store) -> None:
    """P15D-05's first half: the pool read runs at the store's real bound.

    Before `P15R-D`, `select_pool` built its no-selection query with no
    limit argument, so `DEFAULT_QUERY_LIMIT = 200` applied over `ORDER BY
    id` and every node beyond it was invisible to the bundle -- in neither
    `included` nor `excluded`. All 250 functions must be accounted for now,
    and no cap marker appears: the store's real bound was not reached.
    """
    response = preview(prompt="show me everything")
    assert response.status_code == 200
    code = section_of(response.json(), SectionName.GRAPH_SELECTED_CODE)

    accounted = len(code["included"]) + len(code["excluded"])
    assert accounted >= 250, (
        f"only {accounted} of 250 nodes are accounted for; the pool read is "
        "capped below the project size again"
    )
    assert STORE_CAPPED_MARKER not in code["excluded"]


def test_a_store_capped_read_is_reported_in_excluded(
    big_store, monkeypatch: pytest.MonkeyPatch
) -> None:
    """P15D-05's second half: the fact of a cap is on the face of the bundle.

    The store's real bound is `MAX_QUERY_LIMIT` = 5000; building 5001 real
    nodes would pin the same seam slower, so the bound *as imported by
    `sources`* is lowered instead and the seam under test -- `truncated`
    riding back from the store and becoming the marker -- is the real one
    end to end. `ContextBundle`'s docstring claims exactly this mechanism,
    and before `P15R-D` no mechanism existed.
    """
    monkeypatch.setattr("backend.app.context.sources.MAX_QUERY_LIMIT", 5)

    response = preview(prompt="show me everything")
    assert response.status_code == 200
    code = section_of(response.json(), SectionName.GRAPH_SELECTED_CODE)

    assert STORE_CAPPED_MARKER in code["excluded"]
    assert code["excluded"][-1] == STORE_CAPPED_MARKER, (
        "the marker rides last, after real exclusions, so it cannot be "
        "mistaken for a node id in pool order"
    )
    assert not STORE_CAPPED_MARKER.startswith("plc:")
