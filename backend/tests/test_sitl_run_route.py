"""The live run route, the ninth registration, and the guard re-check the
executor makes at lease time (`0144`; block `P16-G`).

Split from `test_sitl_run.py` for the reason `test_sitl_deploy.py` records
against `test_sitl_ads_client.py`: everything here needs the **session** data
directory and the lifespan worker, because `JobStore` latches its
initialisation on first use while its `db_path` re-resolves on every call, so a
module that redirects `AUTOMATIONAI_DATA_DIR` per test and then leases a job
writes into a database that never got the queue's schema. `test_sitl_run.py`
takes the redirect and never touches the queue; this module takes the queue and
never touches the redirect. Every stored file it leaves behind is removed on
the way out, because the session directory is shared with every other module.

Two kinds of test live here, and the block's exit criterion runs the module
whole rather than by `-k`:

- ``route`` -- the two refusals the run keeps, the `202` and its leasable row,
  a whole run end to end, and the result address's three `404`s.
- ``registration`` -- `sitl_run` on the registry as the ninth task, READ, with
  its payload model; the reason its class is written where the class is
  chosen; and the executor asking the guard AGAIN at lease time, with the
  GUARD'S own code reaching the row rather than `ERR_JOB_FAILED`.
"""

from __future__ import annotations

import json
import shutil
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import jsonschema
import pytest
from fastapi.testclient import TestClient
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

from backend.app.executor import JobClass
from backend.app.jobs import job_store, resolve_data_dir
from backend.app.main import app, job_executor
from backend.app.routes import sitl as sitl_route
from backend.app.sitl import ads_client, case_store, run, run_store, staging
from backend.app.sitl.interlock import (
    ERR_SITL_NO_TARGET_REGISTERED,
    ERR_SITL_TARGET_NOT_REGISTERED,
    SITL_CONFIG_FILENAME,
    AdsTarget,
    SitlConfigFile,
    write_sitl_config,
)
from backend.tools.ads_simulator.server import SimulatedAdsTarget
from backend.tools.ads_simulator.symbols import SymbolTable

REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_APP = REPO_ROOT / "backend" / "app"
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
SELF = Path(__file__).resolve()

TARGET_NET_ID = "127.0.0.1.1.1"
TARGET_ADS_PORT = 851

SIM: dict[str, Any] = {
    "transport": "ads",
    "id": "sim-1",
    "ams_net_id": TARGET_NET_ID,
    "port": TARGET_ADS_PORT,
    "host": "127.0.0.1",
}
BENCH: dict[str, Any] = {**SIM, "id": "bench-1", "host": "127.0.0.2"}

HEADERS = {"Authorization": "Bearer test-token"}
RUN_PATH = "/sitl/run"

#: This module's own deploy job id, so its staging folder is removable by name
#: without disturbing another module's.
DEPLOY_JOB = "job-p16grouteslot"

VARIABLE = "MAIN.bStart"

RUN_BODY: dict[str, Any] = {
    "target_id": "sim-1",
    "cases": [
        {
            "id": "CASE-001",
            "req_ids": ["REQ-001"],
            "setup": [{"var": VARIABLE, "value": False}],
            "stimulus": [{"type": "write", "var": VARIABLE, "value": True}],
            "expectations": [{"var": VARIABLE, "expected_value": True}],
        }
    ],
}

POLL_ATTEMPTS = 400
POLL_INTERVAL_S = 0.05


def _registry() -> Registry:
    """Every contract schema, so a `$ref` to a sibling FILE resolves."""
    return Registry().with_resources(
        [
            (
                f"./{path.name}",
                Resource.from_contents(
                    json.loads(path.read_text(encoding="utf-8")),
                    default_specification=DRAFT7,
                ),
            )
            for path in sorted(SCHEMAS_DIR.glob("*.schema.json"))
        ]
    )


REGISTRY = _registry()
RUN_RESULT_SCHEMA = json.loads(
    (SCHEMAS_DIR / "SitlRunResult.schema.json").read_text(encoding="utf-8")
)


def envelope(response: Any) -> dict[str, Any]:
    """The `ErrorEnvelope` a refusal answers with. `test_sitl_deploy.py`'s
    form: the envelope is the whole body, not a member of it."""
    body: dict[str, Any] = response.json()
    assert body["correlation_id"]
    return body


def retire(job_id: str) -> None:
    """Drive a planted `sitl_run` row terminal before the test returns.

    Since `P16R-A` (`0161` decision 9) `POST /sitl/cases` refuses to replace
    the stored set while ANY `sitl_run` row in the job store is queued or
    running, and this module shares the session store with every module that
    runs after it. A row planted here as a fixture -- created through the
    store directly, never leased, and left `queued` -- would otherwise refuse
    every later module's post. `cancelled` is terminal, so the row stays
    readable for the assertions above it and invisible to the refusal.
    """
    job_store.update_job(job_id, state="cancelled")


def poll_until_terminal(client: TestClient, job_id: str) -> dict[str, Any]:
    """Poll the job row the way a caller does. Bounded, so a hang fails here."""
    row: dict[str, Any] = {}
    for _ in range(POLL_ATTEMPTS):
        row = client.get(f"/jobs/{job_id}", headers=HEADERS).json()
        if row["state"] in {"succeeded", "failed", "cancelled"}:
            return row
        time.sleep(POLL_INTERVAL_S)
    raise AssertionError(f"job {job_id} never reached a terminal state: {row}")


@contextmanager
def running(symbols: SymbolTable) -> Iterator[tuple[SimulatedAdsTarget, int]]:
    double = SimulatedAdsTarget(
        TARGET_NET_ID, TARGET_ADS_PORT, symbols=symbols, cycle_time_ms=1
    )
    with double.serve(0) as endpoint:
        yield double, endpoint.port


def declared() -> SymbolTable:
    table = SymbolTable()
    table.add(VARIABLE, "BOOL", False)
    return table


@pytest.fixture()
def token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")


@pytest.fixture()
def allowlist() -> Iterator[Path]:
    """The session allowlist file, restored exactly as it was found."""
    path = resolve_data_dir() / SITL_CONFIG_FILENAME
    previous = path.read_bytes() if path.exists() else None
    try:
        yield path
    finally:
        if previous is None:
            path.unlink(missing_ok=True)
        else:
            path.write_bytes(previous)


@pytest.fixture()
def stored_files() -> Iterator[None]:
    """The three stored things this module writes into the SESSION directory,
    put back as they were found. `test_sitl_cases_route.py`'s discipline: the
    directory is shared, so a module that leaves an approved case set behind
    changes what another module's test reads."""
    cases = case_store.cases_path()
    previous = cases.read_bytes() if cases.exists() else None
    try:
        yield
    finally:
        if previous is None:
            cases.unlink(missing_ok=True)
        else:
            cases.write_bytes(previous)
        shutil.rmtree(staging.staging_dir(DEPLOY_JOB), ignore_errors=True)
        shutil.rmtree(run_store.runs_dir(), ignore_errors=True)


def approve_one_case() -> None:
    """The approved set this module's body was drafted against."""
    case_store.write_reviewed(
        sitl_route.SitlCaseSet.model_validate(
            {
                "approval": "approved",
                "source": "sitl-cases-generate:job-p16groutecases",
                "cases": RUN_BODY["cases"],
            }
        )
    )


def store_a_verified_deploy() -> None:
    """A deploy record naming this module's one variable as resolved."""
    staging.write_manifest(
        DEPLOY_JOB,
        sitl_route.SitlDeployResult.model_validate(
            {
                "job_id": DEPLOY_JOB,
                "project": "SmallPLC",
                "target_id": "sim-1",
                "ams_net_id": TARGET_NET_ID,
                "port": TARGET_ADS_PORT,
                "host": "127.0.0.1",
                "staging_dir": str(staging.staging_dir(DEPLOY_JOB)),
                "files": [],
                "inventory": [
                    {
                        "name": VARIABLE,
                        "type": "BOOL",
                        "scope": "program",
                        "file": "POUs/MAIN.TcPOU",
                    }
                ],
                "checklist": [{"number": 1, "text": "Activate the configuration."}],
                "status": "verified",
                "observations": [],
                "resolved": [VARIABLE],
                "missing": [],
                "device_name": "Simulated",
                "device_version": "1.0.0",
                "deadline_s": 900.0,
                "verified_after_s": 1.0,
            }
        ),
    )


# --------------------------------------------------------------------------
# route (E7)
# --------------------------------------------------------------------------


def test_route_keeps_two_refusals_and_then_answers_a_leasable_row(
    allowlist: Path, stored_files: None, token: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The guard, then the pre-flight's two, then the `202`.

    A run still refuses a stopped runtime where a deploy accepts one, because
    a run drives a program that has to be executing; and the row it writes
    carries a `task_name` a worker can lease, which is `DEF-63`'s shape
    inverted.
    """
    write_sitl_config(SitlConfigFile(targets=()))
    client = TestClient(app)
    client.headers.update(HEADERS)
    assert envelope(client.post(RUN_PATH, json=RUN_BODY))["code"] == (
        ERR_SITL_NO_TARGET_REGISTERED
    )

    write_sitl_config(SitlConfigFile(targets=(AdsTarget(**SIM),)))
    from backend.app.sitl.ads_client import open_ads_connection
    from backend.app.sitl.ams import ADSSTATE_RUN, ADSSTATE_STOP
    from backend.app.sitl.interlock import require_simulation_target

    capability = require_simulation_target("sim-1")

    with running(declared()) as (_double, port):
        monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", port)
        with open_ads_connection(capability, router_port=port) as connection:
            connection.write_control(ADSSTATE_STOP)
        stopped = envelope(client.post(RUN_PATH, json=RUN_BODY))
        assert stopped["code"] == "ERR_SITL_TARGET_NOT_RUNNING"
        assert stopped["detail"]["reachable"] is True

        with open_ads_connection(capability, router_port=port) as connection:
            connection.write_control(ADSSTATE_RUN)
        with TestClient(app) as live:
            live.headers.update(HEADERS)
            accepted = live.post(RUN_PATH, headers=HEADERS, json=RUN_BODY)
            assert accepted.status_code == 202, accepted.text
            row = accepted.json()
            assert row["type"] == "sitl_run"
            assert row["state"] in {"queued", "running", "succeeded", "failed"}
            poll_until_terminal(live, row["id"])


def test_route_runs_a_whole_batch_and_serves_what_it_produced(
    allowlist: Path, stored_files: None, token: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The one end-to-end pass this block owns: approved cases, a verified
    deploy, a running target, and a result address that answers what the run
    stored -- validated against the frozen schema rather than against a copy
    of it."""
    write_sitl_config(SitlConfigFile(targets=(AdsTarget(**SIM),)))
    approve_one_case()
    store_a_verified_deploy()

    with running(declared()) as (double, port):
        monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", port)
        with TestClient(app) as live:
            live.headers.update(HEADERS)
            accepted = live.post(RUN_PATH, headers=HEADERS, json=RUN_BODY)
            assert accepted.status_code == 202, accepted.text
            job_id = accepted.json()["id"]
            finished = poll_until_terminal(live, job_id)
            assert finished["state"] == "succeeded", finished
            assert finished["result_ref"] == f"ref://sitl-run/{job_id}"

            served = live.get(f"/sitl/{job_id}/result", headers=HEADERS)
            assert served.status_code == 200, served.text
            body = served.json()

    jsonschema.Draft7Validator(RUN_RESULT_SCHEMA, registry=REGISTRY).validate(body)
    assert body["job_id"] == job_id and body["target_id"] == "sim-1"
    assert [(r["case_id"], r["status"]) for r in body["results"]] == [
        ("CASE-001", "pass")
    ]
    assert body["results"][0]["timeline_ref"] == (
        f"ref://sitl-run/{job_id}/CASE-001"
    )
    # The values the run wrote are still on the controller (`0144` decision 7).
    assert double.symbols.read(VARIABLE) is True
    # The served body is the results ALONE: the timelines stay in the file.
    assert sorted(body) == ["job_id", "results", "target_id"]
    assert sorted(run_store.read_run(job_id)) == ["result", "timelines"]


def test_route_the_result_address_answers_by_code(
    allowlist: Path, stored_files: None, token: None
) -> None:
    """Three `404`s separated by code, and the token in front of all of them.

    The third -- a stored file that cannot be read -- arrived with the
    producer, and is worth telling apart from the second for the reason the
    deploy record's address already gives: one is a job that has not got
    there, the other is a file that is there and broken.
    """
    client = TestClient(app)
    client.headers.update(HEADERS)

    unknown = client.get("/sitl/job-nosuchjob/result")
    assert unknown.status_code == 404
    assert envelope(unknown)["code"] == "ERR_SITL_JOB_NOT_FOUND"

    anonymous = TestClient(app)
    assert anonymous.get("/sitl/job-nosuchjob/result").status_code == 401

    # A real `sitl_run` row with nothing stored for it. Written directly
    # rather than through the route: this is the state a run that failed or
    # has not finished leaves, and it needs no worker to produce.
    pending = job_store.create_job(sitl_route.SITL_RUN_TASK_NAME)
    not_ready = client.get(f"/sitl/{pending.id}/result")
    assert not_ready.status_code == 404
    assert envelope(not_ready)["code"] == "ERR_SITL_RESULT_NOT_READY"

    run_store.run_path(pending.id).parent.mkdir(parents=True, exist_ok=True)
    run_store.run_path(pending.id).write_text("{not json", encoding="utf-8")
    torn = client.get(f"/sitl/{pending.id}/result")
    assert torn.status_code == 404
    assert envelope(torn)["code"] == "ERR_SITL_RESULT_UNREADABLE"
    retire(pending.id)

    # And a row of another type is not a run job, whatever is stored for it.
    other = job_store.create_job(sitl_route.SITL_DEPLOY_TASK_NAME)
    assert envelope(client.get(f"/sitl/{other.id}/result"))["code"] == (
        "ERR_SITL_JOB_NOT_FOUND"
    )


#: `P16R-F` (`P16M4-13`). The four ways a stored result file can be broken,
#: with the fragment each refusal must carry.
#: `test_verify_route.py:1005-1019` is the template and its three ids are
#: reproduced verbatim; the fourth is the non-UTF-8 case `P16M4-13` names, and
#: it is why the parameter is BYTES -- a file beginning `\xff\xfe` cannot be
#: written through `write_text`, which is exactly why no test wrote one before.
BROKEN_RESULT_SHAPES: tuple[tuple[bytes, str], ...] = (
    (b'{"result": {"job_id": "j", "target_id": "sim-1", "results": [',
     "not readable JSON"),
    (b"[]", "not a JSON object"),
    (b"{}", "did not validate"),
    (b"\xff\xfe{}", "not readable JSON"),
)

BROKEN_RESULT_IDS = (
    "truncated-mid-write",
    "json-but-not-an-object",
    "object-but-not-a-result",
    "not-utf-8",
)


@pytest.mark.parametrize(
    ("torn", "fragment"), BROKEN_RESULT_SHAPES, ids=BROKEN_RESULT_IDS
)
def test_route_a_broken_result_file_is_refused_by_name_and_not_by_500(
    allowlist: Path,
    stored_files: None,
    token: None,
    torn: bytes,
    fragment: str,
) -> None:
    """**`P16R-F`**, closing `P16M1-07`, `P16M4-01` and intake C9.

    The test above writes `{not json` -- the ONE broken shape that already
    drew the declared code. Each of these four answered `500` with the message
    withheld: `read_run`'s `read_text` sat above its own `try`, so a file that
    is not UTF-8 escaped as `UnicodeDecodeError` -- a `ValueError` the
    `except` one line below would have caught -- and the route's
    `model_validate` sat outside any `try`, so a document with no `result`
    object reached the caller as the code for a failure the product did not
    see coming.

    `verify.py`'s `P15R-G` shape, copied one route over rather than
    re-invented: the store names the unreadable bytes and the route names the
    object that is not a result, both with the address's own `404` code.
    """
    client = TestClient(app)
    client.headers.update(HEADERS)

    pending = job_store.create_job(sitl_route.SITL_RUN_TASK_NAME)
    path = run_store.run_path(pending.id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(torn)

    response = client.get(f"/sitl/{pending.id}/result")
    retire(pending.id)

    assert response.status_code == 404
    body = envelope(response)
    assert body["code"] == "ERR_SITL_RESULT_UNREADABLE"
    assert fragment in body["message"], body["message"]


def test_route_the_retired_refusal_is_gone_from_the_whole_backend() -> None:
    """The code the run route refused with until this block is retired: not
    re-aimed, not left defined for a caller that no longer exists.

    Read as an ABSENCE over every module under `backend/app/`, and the token
    is assembled here rather than written out, so this assertion cannot be the
    match that makes the evidence sweep's `zero matches, exit 1` false.
    """
    retired = "ERR_SITL_NO" + "_EXECUTOR"
    hits = [
        f"{module.relative_to(REPO_ROOT)}"
        for module in sorted(BACKEND_APP.rglob("*.py"))
        if retired in module.read_text(encoding="utf-8")
    ]
    assert hits == [], hits

    script = (BACKEND_APP / "ui" / "app.js").read_text(encoding="utf-8")
    assert retired not in script, "its sentence outlived the code"
    contract = (REPO_ROOT / "contracts" / "openapi.json").read_text(encoding="utf-8")
    assert retired not in contract, "the document still declares it"


# --------------------------------------------------------------------------
# registration (E7)
# --------------------------------------------------------------------------


def test_registration_sitl_run_is_the_ninth_task_and_reads() -> None:
    """`0144` decision 8 row 2. READ, and the reason is written where the
    class is chosen: it reads two fixed-key files and one manifest and writes
    one file that is not the graph store. What stops two runs driving one PLC
    is the per-target refusal, NOT the class -- `main.py`'s comment carries
    that consequence, because the deploy's does not.

    **Amended at `P16-H` (`0149` decision 8, `0150` decision 3), not
    weakened: nine to ten, and `names[-1]` becomes `names[8]`.** The
    telemetry replay importer registers after this one, so
    position-from-the-end silently stopped meaning "the run" -- the same
    falsification `P16-G` fixed one module over, arriving here one block
    later because this assertion was written the old way. An index says
    which task this is; the end of a growing list does not. **This one test,
    and nothing else in this module.**

    **FLAGGED FOR `P16-M`, the 4.0.0 full-era review on Fable 5.1**, at the
    operator's explicit request when this pin was amended: FOUR separate
    modules carry a census that the NEXT block to add a task or a prompt
    falsifies, three of them in files a block is routinely told not to
    touch. Each amendment has been correct and each has cost a session the
    time to find it. Whether that is the right shape -- one census per
    module, or one census in one place that the others defer to -- is a
    review question and not an in-flight change (`0150` standing
    obligation 3).
    """
    names = job_executor.registry.names()
    assert len(names) == 10
    assert names[8] == "sitl_run"
    spec = job_executor.registry.get("sitl_run")
    assert spec.job_class is JobClass.READ
    assert spec.payload_model is sitl_route.SitlRunRequest
    assert spec.handler is run.sitl_run_task
    assert sitl_route.SITL_RUN_TASK_NAME == "sitl_run"


def test_registration_the_class_comment_carries_the_consequence_not_only_the_reason() -> None:
    """`0144` decision 12, and the shape of the mistake it exists to stop.

    `JobClass.READ`'s REASON transfers from the deploy; its recorded
    consequence does not, because a deploy reads the controller and a run
    writes it. A reader who inherits the deploy's sentence -- *two deploys can
    run at once, recorded rather than prevented* -- would conclude the same is
    acceptable for runs. So the run's own registration says what actually
    stops it, and this is what holds that sentence there.
    """
    main = (BACKEND_APP / "main.py").read_text(encoding="utf-8")
    ninth = main[main.index("The NINTH task") : main.index("sitl.register_executor")]
    assert "ERR_SITL_RUN_ALREADY_RUNNING" in ninth
    assert "NOT" in ninth and "job class" in ninth


def test_registration_the_executor_re_checks_the_guard_and_keeps_its_code(
    allowlist: Path, stored_files: None, token: None
) -> None:
    """**`0132` standing obligation 3, and `0144` decision 8 row 3's correction
    to how it is wrapped.**

    The route's guard answers a capability this request holds and cannot hand
    to a job, so the task asks the guard AGAIN at lease time. The situation is
    produced deterministically rather than raced: the job is submitted through
    the executor directly, for a target the allowlist does not name -- which
    is exactly the state a target de-registered between submit and lease
    leaves, and the route itself could not be used to reach it, because its
    own guard refuses first.

    **What the assertion reads is the CODE on the row.**
    `require_simulation_target` raises `APIException`, which is not an
    `ExecutorError`, so a wrapper of this block's own failure class would
    still lose the guard's code to the executor's blanket `ERR_JOB_FAILED`.
    `deploy.DeployRefused` exists for this and carries the guard's own code
    through; `ERR_JOB_FAILED` here means the wrapper went back to being the
    naive one.
    """
    write_sitl_config(SitlConfigFile(targets=(AdsTarget(**BENCH),)))
    payload = sitl_route.SitlRunRequest.model_validate(RUN_BODY)

    with TestClient(app) as live:
        live.headers.update(HEADERS)
        assert live.portal is not None
        job_id = live.portal.call(
            job_executor.submit, sitl_route.SITL_RUN_TASK_NAME, payload
        )
        row = poll_until_terminal(live, job_id)

    assert row["state"] == "failed", row
    assert row["error"]["code"] == ERR_SITL_TARGET_NOT_REGISTERED, row["error"]
    assert row["error"]["code"] != "ERR_JOB_FAILED"
    assert "'sim-1'" in row["error"]["message"]
