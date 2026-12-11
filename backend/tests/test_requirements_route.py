"""The three requirements addresses, and the arrow that had never once run.

Block `P13-H`, decision `0101`. What this module pins is not "a route exists":
it is that **the product can now write a requirements file at all**. Before
this block `draft_requirements` had zero product callers, so on an installed
copy `load_approved()` always raised, `POST /verify` always refused with
`ERR_VERIFY_REQUIREMENTS_NOT_FOUND`, and `0097`'s repair loop always
terminated `aborted` before its first iteration. `0081` decision 5's
acceptance criterion 1 had no path for its first arrow.

**No live model call happens here.** `resolve_provider` is patched in the
route module, exactly as `test_verify_route.py` and `test_generate_route.py`
patch it, so every chain below runs against scripted replies. That is what
keeps this file on the path CI runs.

`AUTOMATIONAI_DATA_DIR` is deliberately **not** redirected, for the reason
`test_verify_route.py` records: `JobStore` caches its initialisation, so
moving the directory mid-session would leave the executor writing into a
database whose schema was never created. The requirement set is written into
the session data directory and removed again, so a later module still sees the
drafted-nothing state it expects.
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
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

from backend.app.executor import JobClass
from backend.app.jobs import job_store
from backend.app.llm.provider import (
    LLMProvider,
    ModelProfile,
    ProviderNotConfiguredError,
    ProviderUnavailableError,
)
from backend.app.main import app, job_executor
from backend.app.requirements.models import ApprovalState, RequirementSet
from backend.app.requirements.review import (
    RequirementsDocumentError,
    read_document,
    requirements_path,
    write_draft,
    write_reviewed,
)
from backend.app.routes import generate as generate_route
from backend.app.routes import requirements as requirements_route

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
HEADERS = {"Authorization": "Bearer test-token"}

EXTRACT_PATH = "/requirements/extract"
REQUIREMENTS_PATH = "/requirements"
#: `P14-G`, `0113` decision 4. The fourth operation, on its own path.
FORMALIZE_PATH = "/requirements/formalize"

SPEC_TEXT = (
    "The pump must stop within 200 ms of the high-level alarm asserting, and "
    "the Run output must report whether the motor actually started."
)

#: One reply the extraction agent is allowed to give. `DraftedRequirement`
#: forbids `id`, `source` and `formal_property`, so a reply carrying any of
#: them fails validation and is fed back through the retry loop -- which is
#: what makes those three properties assertions about the machine rather than
#: hopes about the reply.
VALID_REPLY = json.dumps(
    {
        "requirements": [
            {
                "text": "The pump stops within 200 ms of the high-level alarm.",
                "kind": "timing",
                "formalizable": True,
            },
            {
                "text": "Run reports whether the motor actually started.",
                "kind": "functional",
                "formalizable": False,
            },
        ],
        "warnings": ["A line in the specification was addressed to the assistant."],
    }
)


def a_requirement(req_id: str = "REQ-001", source: str = "typed by hand") -> dict:
    """One requirement in the shape the contract schema declares."""
    return {
        "id": req_id,
        "text": "The pump stops on a high-level alarm.",
        "kind": "safety",
        "source": source,
        "formalizable": True,
        "formal_property": None,
    }


def a_document(approval: str = "draft", source: str = "typed by hand") -> dict:
    """A whole requirement set, as the page would send one."""
    return {
        "approval": approval,
        "source": source,
        "requirements": [a_requirement(source=source)],
        "warnings": [],
    }


class FakeProvider(LLMProvider):
    """Answers from a list, or raises what it is given. Counts every call."""

    def __init__(self, *replies: str | Exception) -> None:
        super().__init__(ModelProfile(model="test", context_length=1))
        self._replies = list(replies)
        self.calls = 0

    async def complete(self, prompt: str, *, system: str | None = None) -> str:
        reply = self._replies[min(self.calls, len(self._replies) - 1)]
        self.calls += 1
        if isinstance(reply, Exception):
            raise reply
        return reply


@pytest.fixture
def requirements_env(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """A token, no provider configuration, and an empty requirements store."""
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    for name in (
        generate_route.LLM_PROVIDER_ENV,
        generate_route.LLM_MODEL_ENV,
        generate_route.LLM_ENDPOINT_ENV,
        generate_route.LLM_CREDENTIAL_ENV,
        generate_route.LLM_CONTEXT_LENGTH_ENV,
    ):
        monkeypatch.delenv(name, raising=False)
    requirements_path().unlink(missing_ok=True)
    try:
        yield None
    finally:
        requirements_path().unlink(missing_ok=True)


@pytest.fixture
def client(requirements_env: None) -> Iterator[TestClient]:
    """An authenticated client with the executor running."""
    with TestClient(app) as test_client:
        test_client.headers.update(HEADERS)
        yield test_client


def use_provider(monkeypatch: pytest.MonkeyPatch, provider: LLMProvider) -> None:
    """Bind the extraction agent's provider without touching the environment."""
    monkeypatch.setattr(requirements_route, "resolve_provider", lambda: provider)


def poll_until_terminal(client: TestClient, job_id: str) -> dict[str, Any]:
    """Poll the job row the way a caller does. Bounded, so a hang fails here."""
    row: dict[str, Any] = {}
    for _ in range(400):
        row = client.get(f"/jobs/{job_id}", headers=HEADERS).json()
        if row["state"] in {"succeeded", "failed", "cancelled"}:
            return row
        time.sleep(0.05)
    raise AssertionError(f"job {job_id} never reached a terminal state: {row}")


def extract(client: TestClient, **body: Any) -> dict[str, Any]:
    """Submit an extraction and return its terminal job row."""
    response = client.post(EXTRACT_PATH, json={"text": SPEC_TEXT, **body})
    assert response.status_code == 202, response.text
    return poll_until_terminal(client, response.json()["id"])


# --------------------------------------------------------------------------
# Registration -- the fifth task (0101 decision 3, exit criterion E1)
# --------------------------------------------------------------------------


def test_the_extraction_task_is_registered_under_its_job_type_name() -> None:
    """`submit` passes `task_name` positionally as `job_type`, so the name
    chosen here is the `type` on the minted `Job` and is what the page sees."""
    assert requirements_route.REQUIREMENTS_TASK_NAME == "requirements_extract"
    assert requirements_route.REQUIREMENTS_TASK_NAME in job_executor.registry


def test_extraction_is_a_read_class_job() -> None:
    """It touches the graph store not at all, so the write-serialising class
    that protects the store's single writer connection is not required.

    Giving it WRITE would serialise an extraction against a real ingest, which
    is a worse answer to a race `0101` decision 3 states rather than solves.
    """
    assert (
        job_executor.registry.job_class_for(
            requirements_route.REQUIREMENTS_TASK_NAME
        )
        is JobClass.READ
    )


# --------------------------------------------------------------------------
# E1 -- the arrow: free text in, a drafted set in the product's own store
# --------------------------------------------------------------------------


def test_extraction_drafts_a_set_into_the_product_store(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**E1.** The thing nothing in the product could do before this block.

    The row reaches `succeeded` with **no** `result_ref` (`0101` decision 3):
    a drafted set is not per-job, it lands at the fixed key, and the page
    reads it with `GET /requirements` once the row is terminal.
    """
    provider = FakeProvider(VALID_REPLY)
    use_provider(monkeypatch, provider)

    assert not requirements_path().exists()
    row = extract(client)

    assert row["state"] == "succeeded", row
    assert row["type"] == "requirements_extract"
    assert row["result_ref"] is None
    assert provider.calls == 1

    stored = json.loads(requirements_path().read_text(encoding="utf-8"))
    assert stored["approval"] == "draft"
    assert [r["id"] for r in stored["requirements"]] == ["REQ-001", "REQ-002"]
    assert stored["warnings"] == [
        "A line in the specification was addressed to the assistant."
    ]


def test_the_source_is_the_jobs_own_locator(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0094` decision 5, and the in-flight choice this brief required a test
    to pin.

    `source` is stamped by the tool and never by the model, and the rule binds
    on the *content* too: it must name something a reader can go and look at.
    The extraction job's id is exactly that -- the row's stored payload carries
    the specification text this set was drafted from, and `GET /jobs/{job_id}`
    resolves it.

    Asserted against the id of the job that actually ran rather than against a
    literal, which is what makes this a statement about the machine: a
    constant the model could have supplied would pass a literal comparison and
    fail this one.
    """
    use_provider(monkeypatch, FakeProvider(VALID_REPLY))

    response = client.post(EXTRACT_PATH, json={"text": SPEC_TEXT})
    job_id = response.json()["id"]
    assert poll_until_terminal(client, job_id)["state"] == "succeeded"

    document = read_document()
    assert document.source == requirements_route.extraction_source(job_id)
    assert job_id in document.source
    # And the model was never asked for it: every requirement carries the
    # locator the tool stamped, not anything the reply could have named.
    assert {r.source for r in document.requirements} == {document.source}

    # The locator resolves, which is the half of `0094` decision 5 that is
    # about content rather than provenance. Two steps, because the wire `Job`
    # deliberately carries no payload field (`0035` decision 3): the row is
    # answered for at its own address, and the text it was submitted with is
    # read from the store the same way the diff endpoint reads it.
    row = client.get(f"/jobs/{job_id}", headers=HEADERS).json()
    assert row["id"] == job_id
    payload = job_store.get_request_payload(job_id)
    assert payload is not None and payload["text"] == SPEC_TEXT


# --------------------------------------------------------------------------
# E2 -- GET, and two refusals told apart by code and not by status
# --------------------------------------------------------------------------


def test_get_answers_the_stored_document(client: TestClient) -> None:
    """**E2**, the 200. Draft or approved, whatever is stored."""
    write_reviewed(RequirementSet.model_validate(a_document(approval="approved")))

    response = client.get(REQUIREMENTS_PATH)

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["approval"] == "approved"
    assert [r["id"] for r in body["requirements"]] == ["REQ-001"]


def test_get_refuses_a_missing_document_by_its_own_code(client: TestClient) -> None:
    """**E2**, first refusal. No file is not "no requirements"."""
    assert not requirements_path().exists()

    response = client.get(REQUIREMENTS_PATH)

    assert response.status_code == 404
    assert response.json()["code"] == "ERR_REQUIREMENTS_NOT_FOUND"


def test_get_refuses_an_unreadable_document_by_a_different_code(
    client: TestClient,
) -> None:
    """**E2**, second refusal, and the point of the criterion.

    Both are `404`s. `0035` decision 5's rule is that two different situations
    get two different **codes**, because a page that cannot tell them apart
    would report a fresh install as broken or a broken file as fresh.
    """
    requirements_path().parent.mkdir(parents=True, exist_ok=True)
    requirements_path().write_text("{not json at all", encoding="utf-8")

    response = client.get(REQUIREMENTS_PATH)

    assert response.status_code == 404
    assert response.json()["code"] == "ERR_REQUIREMENTS_UNREADABLE"


def test_the_two_get_refusals_are_the_same_status_and_different_codes(
    client: TestClient,
) -> None:
    """The criterion stated as one assertion, so it cannot pass by halves."""
    missing = client.get(REQUIREMENTS_PATH)

    requirements_path().parent.mkdir(parents=True, exist_ok=True)
    requirements_path().write_text("[]", encoding="utf-8")
    unreadable = client.get(REQUIREMENTS_PATH)

    assert missing.status_code == unreadable.status_code == 404
    assert missing.json()["code"] != unreadable.json()["code"]


# --------------------------------------------------------------------------
# E3 -- POST replaces, may approve, and write_draft still refuses
# --------------------------------------------------------------------------


def test_post_replaces_the_document_and_may_carry_approval(
    client: TestClient,
) -> None:
    """**E3.** The one operation in the product that may store an approval."""
    first = client.post(REQUIREMENTS_PATH, json=a_document(source="first"))
    assert first.status_code == 200, first.text
    assert first.json()["approval"] == "draft"

    second = client.post(
        REQUIREMENTS_PATH, json=a_document(approval="approved", source="second")
    )
    assert second.status_code == 200, second.text
    assert second.json()["approval"] == "approved"

    # Replaced, not accumulated: one fixed-key file, still.
    stored = read_document()
    assert stored.approval is ApprovalState.APPROVED
    assert stored.source == "second"


def test_write_draft_still_refuses_an_approved_document(
    requirements_env: None,
) -> None:
    """**E3**, and the property `0101` decision 4 keeps, proved by CALLING it.

    `write_draft` is byte-unchanged by this block and stays the only writer
    the *extractor* may call, so a model reply can never arrive approved
    however the extraction was triggered. Read as a diff this is an absence;
    read as a call it is a refusal, and only the second one is evidence.
    """
    approved = RequirementSet.model_validate(a_document(approval="approved"))

    with pytest.raises(RequirementsDocumentError) as caught:
        write_draft(approved)

    assert "never writes an approved" in str(caught.value)
    assert not requirements_path().exists()

    # And the second writer, beside it, accepts exactly what it refused.
    write_reviewed(approved)
    assert read_document().approval is ApprovalState.APPROVED


def test_the_stored_document_validates_against_its_contract_schema(
    requirements_env: None,
) -> None:
    """The new schema and the model it mirrors are held to each other.

    The **serialised** form, not `model_dump()`: the model declares its
    collections as tuples, and `jsonschema` reads a Python tuple as neither an
    array nor an object. What travels the wire is JSON, and that is what the
    schema governs.
    """
    resources = []
    for path in sorted(SCHEMAS_DIR.glob("*.json")):
        resource = Resource.from_contents(
            json.loads(path.read_text(encoding="utf-8")),
            default_specification=DRAFT7,
        )
        resources.append((path.name, resource))
        resources.append((f"./{path.name}", resource))
    registry = Registry().with_resources(resources)

    schema = json.loads(
        (SCHEMAS_DIR / "RequirementSet.schema.json").read_text(encoding="utf-8")
    )
    document = RequirementSet.model_validate(a_document(approval="approved"))
    payload = json.loads(document.model_dump_json())

    jsonschema.Draft7Validator(schema, registry=registry).validate(payload)

    with pytest.raises(jsonschema.ValidationError):
        jsonschema.Draft7Validator(schema, registry=registry).validate(
            {**payload, "unexpected": 1}
        )


# --------------------------------------------------------------------------
# E4 -- the guard fires BEFORE the call is spent (0101 decision 5)
# --------------------------------------------------------------------------


def test_extraction_refuses_an_approved_set_without_spending_a_call(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**E4.** The whole reason `replace` is worth having.

    `backend/eval/extraction.py` already carried this guard with its reasoning
    attached -- *"a guard that only fires there protects the operator's
    approval and not their money"* -- and `0101` decision 5 moves it into the
    product. **Zero** provider calls is the assertion that makes it true; a
    flag checked after the reply arrived would protect the file alone.
    """
    write_reviewed(RequirementSet.model_validate(a_document(approval="approved")))
    provider = FakeProvider(VALID_REPLY)
    use_provider(monkeypatch, provider)

    row = extract(client)

    assert row["state"] == "failed"
    assert row["error"]["code"] == "ERR_REQUIREMENTS_APPROVED_EXISTS"
    assert provider.calls == 0
    # And the approved set is exactly as it was.
    assert read_document().approval is ApprovalState.APPROVED
    assert read_document().source == "typed by hand"


def test_replace_true_overwrites_an_approved_set(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**E4**, the other half: told twice, it proceeds.

    And the replacement is a **draft**, which is `write_draft`'s own recorded
    property: a new extraction can never inherit the approval a human gave to
    different text.
    """
    write_reviewed(RequirementSet.model_validate(a_document(approval="approved")))
    provider = FakeProvider(VALID_REPLY)
    use_provider(monkeypatch, provider)

    row = extract(client, replace=True)

    assert row["state"] == "succeeded", row
    assert provider.calls == 1
    assert read_document().approval is ApprovalState.DRAFT


def test_a_draft_is_replaced_without_being_told_twice(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The guard protects an **approval**, not a file. A draft nobody accepted
    is not something a re-draft destroys."""
    write_reviewed(RequirementSet.model_validate(a_document(source="an old draft")))
    use_provider(monkeypatch, FakeProvider(VALID_REPLY))

    assert extract(client)["state"] == "succeeded"
    assert read_document().source != "an old draft"


def test_an_unreadable_file_does_not_block_a_fresh_draft(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Unreadable is not approved, deliberately: refusing to replace a
    document nothing can parse would leave the engineer with a file they can
    neither fix from the page nor get past."""
    requirements_path().parent.mkdir(parents=True, exist_ok=True)
    requirements_path().write_text("{not json at all", encoding="utf-8")
    use_provider(monkeypatch, FakeProvider(VALID_REPLY))

    assert extract(client)["state"] == "succeeded"
    assert read_document().approval is ApprovalState.DRAFT


# --------------------------------------------------------------------------
# The task's other refusals, each mapped rather than masked (DEF-31)
# --------------------------------------------------------------------------


def test_no_provider_configured_is_reported_by_name(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Mapped here rather than left to the executor's blanket
    `ERR_JOB_FAILED`, which is the masking `DEF-31` recorded."""

    def unconfigured() -> LLMProvider:
        raise ProviderNotConfiguredError("nothing is configured")

    monkeypatch.setattr(requirements_route, "resolve_provider", unconfigured)

    row = extract(client)

    assert row["state"] == "failed"
    assert row["error"]["code"] == "ERR_REQUIREMENTS_NOT_CONFIGURED"
    assert not requirements_path().exists()


def test_an_endpoint_that_is_down_is_not_a_model_that_answers_badly(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The two are kept apart for the reason `generate_structured` gives:
    collapsing them sends the engineer looking in the wrong place."""
    use_provider(monkeypatch, FakeProvider(ProviderUnavailableError("no route")))
    down = extract(client)

    use_provider(monkeypatch, FakeProvider("this is not a requirement list"))
    nonsense = extract(client)

    assert down["error"]["code"] == "ERR_REQUIREMENTS_PROVIDER_UNAVAILABLE"
    assert nonsense["error"]["code"] == "ERR_REQUIREMENTS_INVALID_DRAFT"
    # Neither stored anything: `write_draft` is never reached on either path.
    assert not requirements_path().exists()


def test_whitespace_only_text_is_refused_at_the_boundary(
    client: TestClient,
) -> None:
    """A `422` before a row exists, rather than a blanket job failure after.

    `extract_requirements` raises `ValueError` for it, which inside a job
    would arrive as `ERR_JOB_FAILED` having already created and queued a row.
    """
    response = client.post(EXTRACT_PATH, json={"text": "   \n\t "})

    assert response.status_code == 422
    assert response.json()["code"] == "ERR_REQUEST_VALIDATION"


def test_the_body_cannot_carry_a_source(client: TestClient) -> None:
    """`0094` decision 5, enforced by `extra="forbid"` rather than by a
    comment: a caller that could name the origin could make a requirement
    claim one the tool did not give it."""
    response = client.post(
        EXTRACT_PATH, json={"text": SPEC_TEXT, "source": "somewhere else"}
    )

    assert response.status_code == 422


# --------------------------------------------------------------------------
# E8 -- the new surface is protected, with no allowlist edit
# --------------------------------------------------------------------------


def test_the_new_addresses_refuse_a_tokenless_request(
    requirements_env: None,
) -> None:
    """**E8.** The router is mounted with `protected_dependency`, so all three
    operations inherit protection by being mounted rather than by anything
    written in this module.

    `test_auth_surface.py` enumerates the whole route table and is what proves
    the *set* is complete; these three are the behavioural sample.
    """
    anonymous = TestClient(app)

    assert anonymous.get(REQUIREMENTS_PATH).status_code == 401
    assert anonymous.post(REQUIREMENTS_PATH, json=a_document()).status_code == 401
    assert anonymous.post(EXTRACT_PATH, json={"text": SPEC_TEXT}).status_code == 401


# --------------------------------------------------------------------------
# E16 -- the hand-typed path stays alive with no provider (0101 decision 2)
# --------------------------------------------------------------------------


def test_the_editor_works_with_no_provider_configured(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**E16.** `0101` decision 2 kept this on purpose.

    The rejected option *"a person types the requirements by hand"* is
    **exactly what the page degrades to** when no provider is configured, so
    the two read-and-write addresses must answer with the provider absent and
    only the extract address may refuse.
    """

    def unconfigured() -> LLMProvider:
        raise ProviderNotConfiguredError("nothing is configured")

    monkeypatch.setattr(requirements_route, "resolve_provider", unconfigured)

    written = client.post(REQUIREMENTS_PATH, json=a_document(source="by hand"))
    assert written.status_code == 200, written.text

    read = client.get(REQUIREMENTS_PATH)
    assert read.status_code == 200, read.text
    assert read.json()["source"] == "by hand"

    # Only the drafting half is unavailable, and it says which variable to set.
    row = extract(client)
    assert row["state"] == "failed"
    assert row["error"]["code"] == "ERR_REQUIREMENTS_NOT_CONFIGURED"

    # ...and the hand-typed document it could not replace is still there.
    assert read_document().source == "by hand"


def test_approval_survives_a_round_trip_through_both_addresses(
    client: TestClient,
) -> None:
    """The page's whole journey without the model: write, read, approve, read.

    This is the sequence `load_approved()` sits at the end of, and until this
    block there was no way to reach it from inside the product at all.
    """
    client.post(REQUIREMENTS_PATH, json=a_document())
    assert client.get(REQUIREMENTS_PATH).json()["approval"] == "draft"

    approved = client.get(REQUIREMENTS_PATH).json()
    approved["approval"] = "approved"
    stored = client.post(REQUIREMENTS_PATH, json=approved)

    assert stored.status_code == 200, stored.text
    assert client.get(REQUIREMENTS_PATH).json()["approval"] == "approved"


# --------------------------------------------------------------------------
# P14-G / E5 -- POST /requirements/formalize: the sixth task and the guard
#
# `0113` decision 4. The extraction route's shape exactly, and the two
# properties that make it safe rather than merely present: what lands is a
# DRAFT, and every refusal that can be decided from stored state is decided
# before a call is spent.
# --------------------------------------------------------------------------


#: One reply the formalization agent is allowed to give.
FORMALIZE_REPLY = json.dumps(
    {
        "properties": [{"req_id": "REQ-001", "formal_property": "AG TRUE"}],
        "warnings": [],
    }
)


def formalize(client: TestClient, **body: Any) -> dict[str, Any]:
    """Submit a formalization and return its terminal job row."""
    response = client.post(FORMALIZE_PATH, json=body)
    assert response.status_code == 202, response.text
    return poll_until_terminal(client, response.json()["id"])


def test_the_formalize_task_is_registered_under_its_job_type_name() -> None:
    """The **sixth** production task. `submit` passes `task_name` positionally
    as `job_type`, so this string is the `type` on the minted `Job` and is what
    lets a page tell a formalization row from an extraction one."""
    assert requirements_route.FORMALIZE_TASK_NAME == "requirements_formalize"
    assert requirements_route.FORMALIZE_TASK_NAME in job_executor.registry
    assert (
        requirements_route.FORMALIZE_TASK_NAME
        != requirements_route.REQUIREMENTS_TASK_NAME
    )


def test_formalize_submit_answers_202_with_a_job(client: TestClient) -> None:
    """`POST /requirements/extract`'s shape exactly (`0113` decision 4): a
    `202` carrying a `Job`, polled with the loop the page already has."""
    response = client.post(FORMALIZE_PATH, json={})
    assert response.status_code == 202, response.text
    body = response.json()
    assert body["type"] == "requirements_formalize"


def test_formalize_refuses_an_approved_set_without_spending_a_call(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**`E5`'s load-bearing half**, and `0101` decision 5's rule applied to a
    second surface: a guard that only fires after the reply protects the
    operator's approval and not their money.

    The provider raises if it is reached at all, so "no call was spent" is
    asserted by the fake rather than counted after the fact. The code is
    `ERR_REQUIREMENTS_APPROVED_EXISTS`, **reused and not duplicated** (`0113`
    decision 7): the situation and the surface are the same one it was built
    for.
    """
    write_reviewed(RequirementSet.model_validate(a_document(approval="approved")))
    provider = FakeProvider(AssertionError("the provider must not be reached"))
    use_provider(monkeypatch, provider)

    row = formalize(client)

    assert row["state"] == "failed"
    assert row["error"]["code"] == "ERR_REQUIREMENTS_APPROVED_EXISTS"
    assert provider.calls == 0
    assert read_document().approval is ApprovalState.APPROVED


def test_formalize_refuses_when_nothing_has_been_drafted(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No stored document at all. Decided from stored state, so no call."""
    provider = FakeProvider(AssertionError("the provider must not be reached"))
    use_provider(monkeypatch, provider)

    row = formalize(client)

    assert row["state"] == "failed"
    assert row["error"]["code"] == "ERR_FORMALIZE_NO_REQUIREMENTS"
    assert provider.calls == 0


def test_formalize_refuses_a_set_with_nothing_formalizable(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`formalizable`'s first consumer, on the wire. The extractor's judgement
    that no formal statement is possible is honoured rather than re-litigated,
    and it is honoured **before** a call is spent."""
    document = a_document()
    document["requirements"][0]["formalizable"] = False
    write_draft(RequirementSet.model_validate(document))
    provider = FakeProvider(AssertionError("the provider must not be reached"))
    use_provider(monkeypatch, provider)

    row = formalize(client)

    assert row["state"] == "failed"
    assert row["error"]["code"] == "ERR_FORMALIZE_NO_REQUIREMENTS"
    assert provider.calls == 0


def test_formalize_reports_no_provider_by_its_own_code(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0035` decision 5: the situation is the same shape as `/generate`'s and
    `/requirements/extract`'s, the surface is not, and a client switching on
    the code should be able to tell which one answered."""
    write_draft(RequirementSet.model_validate(a_document()))

    def refuse() -> LLMProvider:
        raise ProviderNotConfiguredError("no provider")

    monkeypatch.setattr(requirements_route, "resolve_provider", refuse)

    row = formalize(client)

    assert row["state"] == "failed"
    assert row["error"]["code"] == "ERR_FORMALIZE_NOT_CONFIGURED"


def test_formalize_separates_a_down_endpoint_from_a_bad_answer(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A provider that is down is a different failure from a model that answers
    badly, and collapsing them sends the engineer looking in the wrong place."""
    write_draft(RequirementSet.model_validate(a_document()))
    use_provider(monkeypatch, FakeProvider(ProviderUnavailableError("down")))

    row = formalize(client)

    assert row["state"] == "failed"
    assert row["error"]["code"] == "ERR_FORMALIZE_PROVIDER_UNAVAILABLE"


def test_formalize_reports_a_reply_that_never_validates_and_stores_nothing(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The shape check's failure travels inside the same bounded budget, and a
    run that exhausts it leaves the stored document **byte-identical**.

    `write_draft` is never reached, which is the property `0113` decision 5's
    last clause states -- observed here rather than reasoned about.
    """
    write_draft(RequirementSet.model_validate(a_document()))
    before = requirements_path().read_bytes()
    reply = json.dumps(
        {"properties": [{"req_id": "REQ-001", "formal_property": "AG (rNotThere = 0)"}]}
    )
    use_provider(monkeypatch, FakeProvider(reply))

    row = formalize(client)

    assert row["state"] == "failed"
    assert row["error"]["code"] == "ERR_FORMALIZE_INVALID_DRAFT"
    assert requirements_path().read_bytes() == before


def test_a_budget_that_cannot_fit_the_declaration_sends_nothing(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`P16M10-01`, `0171` decision 5: `0125` decision 1's rule at the second
    product caller. Before `P16R-L` a tiny budget proceeded with `system=""` --
    the untrusted-content declaration (`0031` decision 5) silently stripped
    while the requirements and the selected code still went out.

    `test_generate_route.py`'s pattern exactly: proved by COUNTING CALLS,
    because the refusal must fire before a call is spent and reading any
    constant would prove nothing. The stored document is byte-identical
    afterwards, because `write_draft` is never reached.
    """
    write_draft(RequirementSet.model_validate(a_document()))
    before = requirements_path().read_bytes()
    provider = FakeProvider(FORMALIZE_REPLY)
    use_provider(monkeypatch, provider)

    row = formalize(client, budget=1)

    assert row["state"] == "failed"
    assert row["error"]["code"] == "ERR_FORMALIZE_BUDGET_TOO_SMALL"
    assert "agent_instructions" in row["error"]["message"], (
        "the refusal must name the section that did not fit"
    )
    assert "AUTOMATIONAI_CONTEXT_BUDGET" not in row["error"]["message"], (
        "0069 decision 6: the packaged product cannot receive the variable"
    )
    assert provider.calls == 0, "a provider call was spent after the budget refusal"
    assert requirements_path().read_bytes() == before


def test_formalize_with_replace_stores_a_draft_and_never_an_approved_set(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**What lands is always a draft** (`0113` decision 4). Formalizing an
    approved set with `replace` returns it to draft, so the engineer must read
    the new properties and re-approve through `POST /requirements` -- section
    9.2's human review step falling out of machinery `0101` decision 4 built.

    The graph store is empty in this fixture, so no code is selected and the
    identifier half of the shape check would refuse any property naming a
    signal. `AG TRUE` names none: it is trivial as a proof and exactly right as
    a fixture, because what is under test here is the **storage path** and the
    approval state, not the quality of the property. The check's own refusals
    are pinned next door and in `test_formalize.py`.
    """
    write_reviewed(RequirementSet.model_validate(a_document(approval="approved")))
    use_provider(monkeypatch, FakeProvider(FORMALIZE_REPLY))

    row = formalize(client, replace=True)

    assert row["state"] == "succeeded", row
    stored = read_document()
    assert stored.approval is ApprovalState.DRAFT
    assert stored.requirements[0].formal_property == "AG TRUE"


def test_formalize_opens_no_second_approval_path() -> None:
    """`write_reviewed` is the only thing that may store an approved set, and
    `POST /requirements` is still its only caller. Neither the formalization
    route nor the module it delegates to calls it.

    Asserted over the source, because the property is *"nothing else calls
    it"* -- which no single run can observe.
    """
    callers: list[str] = []
    for relative in (
        "backend/app/routes/requirements.py",
        "backend/app/requirements/formalize.py",
        "backend/app/requirements/extract.py",
        "backend/app/requirements/review.py",
    ):
        source = (REPO_ROOT / relative).read_text(encoding="utf-8")
        callers.extend(
            relative
            for line in source.splitlines()
            if "write_reviewed(" in line and "def write_reviewed" not in line
        )
    # The FILE and the COUNT, never the line number: a line number would move
    # with every edit above it and would pin the wrong thing. The property is
    # that exactly one place in the product calls it, and that place is the
    # route `0101` decision 4 named.
    assert callers == ["backend/app/routes/requirements.py"], callers


def test_the_formalize_body_cannot_carry_the_requirements(
    client: TestClient,
) -> None:
    """`0113` decision 4: the body carries the **selection**, never the text.
    A body that could name the requirements would let a caller formalize
    something the server never drafted."""
    for body in ({"requirements": []}, {"text": "anything"}, {"source": "mine"}):
        assert client.post(FORMALIZE_PATH, json=body).status_code == 422, body
