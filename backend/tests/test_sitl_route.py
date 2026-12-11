"""`POST /sitl/deploy`, `POST /sitl/run` and `GET /sitl/{job_id}/result`
through the live application (`0130`, executed by `0131`; block `P16-A`).

Three things meet here and are asserted rather than described:

- **`0130` decision 3** -- both write routes validate a TYPED body and then
  refuse with `400` + `ERR_SITL_NO_TARGET_REGISTERED`. Until `P16-B` that
  refusal was hardcoded; since `P16-B` (`0132`) it is what the Production
  Safety Interlock's real lookup answers for the EMPTY allowlist, which is
  the state this module's session-wide data directory is always in. The
  assertions below did not change when the guard arrived -- that is `0130`
  decision 3's promise verified mechanically. The registered and the
  unregistered cases are `test_sitl_interlock.py`'s.
- **`0130` decision 4 / `DEF-63`** -- a REFUSED `POST /sitl/run` creates NO
  job row. Until `P16-A` it wrote a row with `task_name` NULL that no worker
  could ever lease. The store is READ after the call, not inferred from the
  status code. **Corrected at `P16R-M` (`P16M4-12`)**: this line read *`POST
  /sitl/run` creates NO job row* without qualification, and that has been
  false since `P16-G` gave the run a real executor -- an ACCEPTED run now
  writes one leasable `sitl_run` row, which `test_sitl_deploy.py` asserts
  against a reachable, running target. What is pinned HERE is the refusal
  path, because this module's allowlist is always empty, so the guard
  answers `400` before the route reaches its store.
- **`0087` decision 3's check, reused** -- the result path is SERVED, not
  merely declared: it answers in the declared `ErrorEnvelope` with a code and
  a `correlation_id`, contrasted against FastAPI's default `404` for an
  address this repository does not serve. Both are `404`s; only one carries a
  `code`.

`POST /sitl/preflight` joined the prefix at `P16-D` (`0136` decision 4) and
answers the same empty-list refusal here, beside its siblings; what it
answers for a REGISTERED target -- the report at `200`, and the three
refusals both write routes draw after the guard -- is
`test_sitl_ads_client.py`'s, against a live double.

`AUTOMATIONAI_DATA_DIR` is not redirected here, for the reason
`test_verify_route.py` records: `JobStore` caches its initialisation, and
`conftest.py` already points the whole session at an isolated directory.
"""

import json
import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path
from typing import Any

import jsonschema
import pytest
from fastapi.testclient import TestClient

from backend.app.errors import ERR_REQUEST_VALIDATION
from backend.app.jobs import JobStore, job_store
from backend.app.main import app
from backend.app.routes import sitl as sitl_route
from backend.app.routes.sitl import (
    ERR_SITL_JOB_NOT_FOUND,
    ERR_SITL_RESULT_NOT_READY,
    SITL_RUN_TASK_NAME,
)
from backend.app.sitl.interlock import ERR_SITL_NO_TARGET_REGISTERED

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
ERROR_ENVELOPE_SCHEMA = json.loads(
    (SCHEMAS_DIR / "ErrorEnvelope.schema.json").read_text(encoding="utf-8")
)
HEADERS = {"Authorization": "Bearer test-token"}
RESULT_PATH = "/sitl/job-00000000/result"

DEPLOY_BODY: dict[str, Any] = {"project": "PlantLine", "target_id": "sim-1"}

#: One case populated in every optional field the parked
#: `SitlTestCase.schema.json` allows, so a field the model forgot to mirror
#: would refuse a valid body here rather than in the field.
RUN_BODY: dict[str, Any] = {
    "target_id": "sim-1",
    "cases": [
        {
            "id": "CASE-001",
            "req_ids": ["REQ-001"],
            "setup": [{"var": "FB_Pump.bStart", "value": False}],
            "stimulus": [
                {"type": "write", "var": "FB_Pump.bStart", "value": True},
                {"type": "wait", "cycles": 10},
                {"type": "wait", "ms": 250},
            ],
            "expectations": [
                {"var": "FB_Pump.Run", "expected_value": True, "within_ms": 500},
                {"var": "FB_Pump.rSetpoint", "expected_value": 50.0, "tolerance": 0.5},
            ],
        }
    ],
}


@pytest.fixture(autouse=True)
def session_token() -> Iterator[None]:
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        yield
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def _envelope(response: Any) -> dict[str, Any]:
    """The body, asserted to be the declared `ErrorEnvelope`."""
    body: dict[str, Any] = response.json()
    jsonschema.validate(instance=body, schema=ERROR_ENVELOPE_SCHEMA)
    assert body["correlation_id"]
    return body


def _rows(store: JobStore) -> set[tuple[str, str]]:
    """Every `(id, type)` in a store's jobs table, read from the file itself.

    A public lookup first, so the table exists on a store nothing has touched
    yet -- `JobStore` creates its schema lazily on first use.
    """
    assert store.get_job("job-00000000") is None
    with closing(sqlite3.connect(store.db_path)) as conn:
        return {(row[0], row[1]) for row in conn.execute("SELECT id, type FROM jobs")}


# --------------------------------------------------------------------------
# 0130 decision 3 -- typed bodies, and the refusal both write routes share
# --------------------------------------------------------------------------


def test_deploy_validates_its_typed_body_and_then_refuses() -> None:
    """E2 for `/sitl/deploy`: the body is typed, and the route is honest.

    Until this block `{"whatever": true}` answered `200`
    `{"status": "deployed", "target": "local-sim"}` -- a success that was
    never in the contract, for a deployment that never happened.
    """
    answered = client.post("/sitl/deploy", headers=HEADERS, json=DEPLOY_BODY)
    assert answered.status_code == 400
    body = _envelope(answered)
    assert body["code"] == ERR_SITL_NO_TARGET_REGISTERED
    assert body["detail"] is None

    # An unknown key, a missing field, an empty string and a non-object are
    # each refused BEFORE the route runs -- the `422` both routes have declared
    # since `0026`, now produced against a typed body rather than a free-form
    # one (`0130` decision 6).
    for bad in (
        {**DEPLOY_BODY, "whatever": True},
        {"project": "PlantLine"},
        {**DEPLOY_BODY, "target_id": ""},
        [1, 2],
    ):
        refused = client.post("/sitl/deploy", headers=HEADERS, json=bad)
        assert refused.status_code == 422, bad
        assert _envelope(refused)["code"] == ERR_REQUEST_VALIDATION


def test_run_validates_its_typed_body_at_every_level_and_then_refuses() -> None:
    """E2 for `/sitl/run`: the cases are carried inline and validated inline.

    `additionalProperties: false` holds at every level the parked schema
    declares it, so an unknown key INSIDE a case is refused exactly as one
    beside the cases is -- the round-trip pin in `test_envelope_freeze.py`
    holds the model to the file; this holds the live route to the model.
    """
    answered = client.post("/sitl/run", headers=HEADERS, json=RUN_BODY)
    assert answered.status_code == 400
    body = _envelope(answered)
    assert body["code"] == ERR_SITL_NO_TARGET_REGISTERED
    assert body["detail"] is None

    case = RUN_BODY["cases"][0]

    # `value` is typed `{}` in the parked file, so an explicit null THERE is
    # a valid body: it reaches the route and draws the refusal, not a 422.
    null_value = {
        **RUN_BODY,
        "cases": [
            {
                **case,
                "setup": [{"var": "FB_Pump.bStart", "value": None}],
                "stimulus": [{"type": "write", "var": "FB_Pump.bStart", "value": None}],
                "expectations": [{"var": "FB_Pump.Run", "expected_value": None}],
            }
        ],
    }
    accepted = client.post("/sitl/run", headers=HEADERS, json=null_value)
    assert accepted.status_code == 400
    assert _envelope(accepted)["code"] == ERR_SITL_NO_TARGET_REGISTERED

    # Every other optional field is typed `string`, `integer` or `number`
    # in the parked file with no null, so an explicit null and a numeric
    # string are refused exactly as the file refuses them -- the model is
    # the file's mirror on the file's own terms.
    for bad in (
        {**RUN_BODY, "unexpected": 1},
        {**RUN_BODY, "cases": []},
        {**RUN_BODY, "target_id": ""},
        {**RUN_BODY, "cases": [{**case, "unexpected": 1}]},
        {**RUN_BODY, "cases": [{**case, "stimulus": [{"type": "read"}]}]},
        {**RUN_BODY, "cases": [{**case, "setup": [{"var": "FB_Pump.bStart"}]}]},
        {**RUN_BODY, "cases": [{**case, "stimulus": [{"type": "wait", "ms": None}]}]},
        {**RUN_BODY, "cases": [{**case, "stimulus": [{"type": None}]}]},
        {**RUN_BODY, "cases": [{**case, "stimulus": [{"type": "wait", "cycles": "10"}]}]},
        {**RUN_BODY, "cases": [{**case, "stimulus": [{"type": "wait", "ms": "5"}]}]},
        {**RUN_BODY, "cases": [{**case, "stimulus": [{"type": "wait", "cycles": True}]}]},
        {
            **RUN_BODY,
            "cases": [
                {
                    **case,
                    "expectations": [
                        {"var": "x", "expected_value": 1, "within_ms": None}
                    ],
                }
            ],
        },
        {
            **RUN_BODY,
            "cases": [
                {
                    **case,
                    "expectations": [
                        {"var": "x", "expected_value": 1, "tolerance": -0.5}
                    ],
                }
            ],
        },
    ):
        refused = client.post("/sitl/run", headers=HEADERS, json=bad)
        assert refused.status_code == 422, bad
        assert _envelope(refused)["code"] == ERR_REQUEST_VALIDATION


def test_preflight_validates_its_typed_body_and_then_refuses_with_the_empty_list_code() -> None:
    """`0136` decision 4: the pre-flight route's `400`s are the guard's two
    and no other, and with the session-wide EMPTY allowlist it answers the
    first of them -- the same code its two siblings answer above, read from
    the same `ErrorEnvelope`. Its typed body is refused the same four ways,
    and it is behind the token like the rest of the prefix."""
    answered = client.post("/sitl/preflight", headers=HEADERS, json={"target_id": "sim-1"})
    assert answered.status_code == 400
    body = _envelope(answered)
    assert body["code"] == ERR_SITL_NO_TARGET_REGISTERED
    assert body["detail"] is None

    for bad in (
        {"target_id": "sim-1", "whatever": True},
        {},
        {"target_id": ""},
        [1, 2],
    ):
        refused = client.post("/sitl/preflight", headers=HEADERS, json=bad)
        assert refused.status_code == 422, bad
        assert _envelope(refused)["code"] == ERR_REQUEST_VALIDATION

    assert client.post("/sitl/preflight", json={"target_id": "sim-1"}).status_code == 401


def test_both_write_routes_and_the_result_path_are_behind_the_token() -> None:
    """`P16-A`'s brief names this a halt condition: `main.py` mounts the
    router under `protected_dependency`, and the new path inherits that.
    `test_auth_surface.py` pins the whole surface structurally; this is the
    same fact read from the three live routes."""
    assert client.post("/sitl/deploy", json=DEPLOY_BODY).status_code == 401
    assert client.post("/sitl/run", json=RUN_BODY).status_code == 401
    assert client.get(RESULT_PATH).status_code == 401


# --------------------------------------------------------------------------
# 0130 decision 4 -- DEF-63: no orphan row, and the store is read to prove it
# --------------------------------------------------------------------------


def test_run_creates_no_orphan_job_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """E7: a REFUSED `POST /sitl/run` creates NO job row, and the jobs table says so.

    **Corrected at `P16R-M` (`P16M4-12`)**: this line said *`POST /sitl/run`
    creates NO job row*, which stopped being true at `P16-G`. The call below
    is refused with `400` before the route reaches a store, and THAT is what
    creates no row; an accepted run writes one.

    Two stores are read, because each answers a different question. The
    route module's `job_store` is pointed at a FRESH store, so the table it
    would have written into is provably EMPTY after the call -- the literal
    form of the exit criterion. The session's shared store is read before and
    after as well, so a row landing anywhere else is caught too. Until this
    block the call below left `('job-…', 'sitl_run', 'queued', None)` behind,
    measured live at `0130`'s Context.
    """
    fresh = JobStore(db_path=str(tmp_path / "jobs.db"))
    assert _rows(fresh) == set()
    monkeypatch.setattr(sitl_route, "job_store", fresh)
    shared_before = _rows(job_store)

    answered = client.post("/sitl/run", headers=HEADERS, json=RUN_BODY)
    assert answered.status_code == 400
    assert _envelope(answered)["code"] == ERR_SITL_NO_TARGET_REGISTERED

    assert _rows(fresh) == set(), "the route wrote a job row into its store"
    assert _rows(job_store) == shared_before, "a job row landed in the session store"


# --------------------------------------------------------------------------
# 0087 decision 3's check -- the result path is served, not merely declared
# --------------------------------------------------------------------------


def test_result_is_answered_by_this_repositorys_code_not_a_default_404() -> None:
    """E6: a served refusal and an unserved address are told apart by the BODY.

    Both are `404`s. The declared one carries the `ErrorEnvelope` with a
    `code` only this repository's code can produce and a `correlation_id`;
    FastAPI's default carries neither.
    """
    answered = client.get(RESULT_PATH, headers=HEADERS)
    assert answered.status_code == 404
    body = _envelope(answered)
    assert body["code"] == ERR_SITL_JOB_NOT_FOUND
    assert body["detail"] is None

    # The contrast: an address this repository does NOT serve. Same status,
    # and no envelope behind it.
    unserved = client.get("/sitl/job-00000000/no-such-thing", headers=HEADERS)
    assert unserved.status_code == 404
    assert unserved.json() == {"detail": "Not Found"}

    # The path declares GET and nothing else, and the machine agrees.
    assert client.post(RESULT_PATH, headers=HEADERS, json={}).status_code == 405


def test_result_tells_a_foreign_job_from_a_run_with_no_results_yet() -> None:
    """The two refusals are separated by CODE, not by status (`0032` decision 1).

    The `sitl_run` row below is created through the store's own API on
    purpose -- the exact thing the route no longer does -- because it is the
    only way to reach the second arm until `P16-G` gives the type a producer.
    Its id is stamped into the message so a reader knows which job answered.
    """
    other = job_store.create_job(job_type="dummy")
    foreign = client.get(f"/sitl/{other.id}/result", headers=HEADERS)
    assert foreign.status_code == 404
    assert _envelope(foreign)["code"] == ERR_SITL_JOB_NOT_FOUND

    run = job_store.create_job(job_type=SITL_RUN_TASK_NAME)
    not_ready = client.get(f"/sitl/{run.id}/result", headers=HEADERS)
    assert not_ready.status_code == 404
    body = _envelope(not_ready)
    assert body["code"] == ERR_SITL_RESULT_NOT_READY
    assert run.id in body["message"]
    assert run.state in body["message"]
