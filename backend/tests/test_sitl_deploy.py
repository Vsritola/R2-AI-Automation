"""The staged deploy: the staging folder, the inventory scan, the watch over
the pre-flight, the routes, the registration and the structural absences
(`0138`; block `P16-F`).

Six groups, each the brief's exit criteria select by `-k`, and they partition
this module exactly (`test_hygiene_the_six_groups_partition_this_module`):

- ``staging`` (E1) -- the containers copied byte for byte into a per-job
  folder under their base names, the colliding pair taking the flat digest
  form for both, the record validating against its own schema and the
  checklist rendering pure ASCII with every placeholder filled. Nothing under
  the projects root changes.
- ``inventory`` (E2) -- the declaration grammar against a fixture carrying
  every section form the corpus and the language have, then against the 45
  real containers.
- ``watch`` (E3) -- the job against the live double: a stopped runtime driven
  to RUN over the wire, a target that goes away and comes back, a deadline it
  never meets, a cancel through the executor's own API, a target
  de-registered mid-watch, and the proof that the job sends no `Write` and no
  `WriteControl`.
- ``routes`` (E4) -- the deploy's four refusals in order and its `200`, the
  run route unchanged, and the deploy record's address by code.
- ``registration`` (E7) -- `sitl_deploy` on the registry, READ class, with its
  payload model, and the row the route submits.
- ``hygiene`` (E8, E10) -- the AST allowlists, the absences, the encodings and
  the group partition.

**The wiring, and why it is this wiring** (the brief's F31). This module keeps
the SESSION data directory `conftest.py` set and redirects
`AUTOMATIONAI_DATA_DIR` nowhere: `JobStore` latches its initialisation on
first use while its `db_path` re-resolves from the environment on every call,
so a per-test redirect under a running worker lands the deploy row in a
database that never got the queue's schema. The staging folder is isolated by
job id instead, the allowlist is written per test and restored on the way out
-- every other module shares that file -- and the graph store is per test and
monkeypatched onto **both** names the product reads: the route module's and
`deploy.py`'s.

These tests are **synchronous**: the double runs its asyncio loop on its own
thread, the app runs on the `TestClient`'s, and the one thing that has to
reach the app's loop -- `JobExecutor.request_cancel` -- goes through the
client's portal. `POST /jobs/{job_id}/cancel` is deliberately NOT used: it
writes the terminal state onto the row directly and never sets the flag a
running handler observes, so it cannot stop a watch. That is `DEF-66`, and
its fix is its own row.
"""

import ast
import hashlib
import json
import os
import socket
import sqlite3
import subprocess
import sys
import time
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path
from typing import Any

import jsonschema
import pytest
from fastapi.testclient import TestClient

from backend.app.executor import JobClass
from backend.app.graph.models import NodeKind
from backend.app.graph.project_walk import resolve_projects_root
from backend.app.graph.store import GraphQuery, GraphStore
from backend.app.jobs import job_store, resolve_data_dir
from backend.app.main import app, job_executor
from backend.app.parsers.st_parser import StructuredTextParser
from backend.app.requirements.formalize import code_identifiers
from backend.app.routes import sitl as sitl_route
from backend.app.sitl import ads_client, cases, deploy, replay, run, staging
from backend.app.sitl.ads_client import open_ads_connection
from backend.app.sitl.ams import (
    ADSSTATE_RUN,
    ADSSTATE_STOP,
    AmsHeader,
    ads_state_name,
)
from backend.app.sitl.interlock import (
    ERR_SITL_NO_TARGET_REGISTERED,
    ERR_SITL_TARGET_NOT_REGISTERED,
    SITL_CONFIG_FILENAME,
    AdsTarget,
    AllowlistedTarget,
    SitlConfigFile,
    require_simulation_target,
    write_sitl_config,
)
from backend.app.sitl.preflight import (
    SitlPreflightReport,
    SitlPreflightStep,
    StepName,
    StepStatus,
)
from backend.tools.ads_simulator.server import SimulatedAdsTarget
from backend.tools.ads_simulator.symbols import SymbolTable

REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_APP = REPO_ROOT / "backend" / "app"
SITL_PACKAGE = BACKEND_APP / "sitl"
STAGING_MODULE = SITL_PACKAGE / "staging.py"
DEPLOY_MODULE = SITL_PACKAGE / "deploy.py"
NEW_MODULES = (STAGING_MODULE, DEPLOY_MODULE)
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
SELF = Path(__file__).resolve()

TARGET_NET_ID = "127.0.0.1.1.1"
TARGET_ADS_PORT = 851

#: The canonical allowlist entry, `test_sitl_ads_client.py`'s (F19).
SIM: dict[str, Any] = {
    "transport": "ads",
    "id": "sim-1",
    "ams_net_id": TARGET_NET_ID,
    "port": TARGET_ADS_PORT,
    "host": "127.0.0.1",
}

HEADERS = {"Authorization": "Bearer test-token"}
DEPLOY_PATH = "/sitl/deploy"
RUN_PATH = "/sitl/run"

#: The corpus the staging and inventory groups use: one `.plcproj`, 45
#: containers, seven programs and five global lists (the brief's F26).
CORPUS_DIR = "testdata/project/PlantLine/PlantLine_PLC"
CORPUS_PROJECT = "PlantLine_PLC"
CORPUS_CONTAINERS = 45

#: The small synthetic project the watch and route groups stage, so a probe
#: is three symbol lookups rather than seventy-one.
SMALL_PROJECT = "SmallPLC"
SMALL_NAMES = ("MAIN.nCount", "MAIN.bRunning", "GVL_Small.bEnabled")

RUN_BODY: dict[str, Any] = {
    "target_id": "sim-1",
    "cases": [
        {
            "id": "CASE-001",
            "req_ids": ["REQ-001"],
            "setup": [{"var": "FB_Pump.bStart", "value": False}],
            "stimulus": [{"type": "write", "var": "FB_Pump.bStart", "value": True}],
            "expectations": [{"var": "FB_Pump.Run", "expected_value": True}],
        }
    ],
}

DEPLOY_RESULT_SCHEMA = json.loads(
    (SCHEMAS_DIR / "SitlDeployResult.schema.json").read_text(encoding="utf-8")
)

#: Shrunk for every test that runs a watch. A test patches these; product
#: code passes neither and nothing reads an environment variable for either
#: (`0138` decision 6, the brief's F28).
FAST_POLL_S = 0.05
FAST_DEADLINE_S = 30.0
SHORT_DEADLINE_S = 0.4

#: The bounded job poll, copied from `test_verify_route.py` rather than
#: imported: `backend/tests` is not a package.
POLL_ATTEMPTS = 400
POLL_INTERVAL_S = 0.05

#: How long a rebind of a fixed port is retried. A listener that has just
#: closed can leave the port briefly unavailable on Windows.
REBIND_ATTEMPTS = 40
REBIND_INTERVAL_S = 0.1


# --------------------------------------------------------------------------
# Helpers, copied rather than imported for the reason above
# --------------------------------------------------------------------------


def poll_until_terminal(client: TestClient, job_id: str) -> dict[str, Any]:
    """Poll the job row the way a caller does. Bounded, so a hang fails here."""
    row: dict[str, Any] = {}
    for _ in range(POLL_ATTEMPTS):
        row = client.get(f"/jobs/{job_id}", headers=HEADERS).json()
        if row["state"] in {"succeeded", "failed", "cancelled"}:
            return row
        time.sleep(POLL_INTERVAL_S)
    raise AssertionError(f"job {job_id} never reached a terminal state: {row}")


def poll_until_phase(client: TestClient, job_id: str, fragment: str) -> dict[str, Any]:
    """Poll until the row's step text carries `fragment`. Bounded the same way."""
    row: dict[str, Any] = {}
    for _ in range(POLL_ATTEMPTS):
        row = client.get(f"/jobs/{job_id}", headers=HEADERS).json()
        if fragment in (row.get("phase_text") or ""):
            return row
        if row["state"] in {"succeeded", "failed", "cancelled"}:
            raise AssertionError(f"job {job_id} finished before {fragment!r}: {row}")
        time.sleep(POLL_INTERVAL_S)
    raise AssertionError(f"job {job_id} never reported {fragment!r}: {row}")


def registered(entry: dict[str, Any]) -> AllowlistedTarget:
    """A capability obtained the only honest way: written to the allowlist
    and returned by the guard. Nothing here constructs one."""
    write_sitl_config(SitlConfigFile(targets=(AdsTarget(**entry),)))
    return require_simulation_target(entry["id"])


@contextmanager
def running(
    symbols: SymbolTable | None = None, tcp_port: int = 0
) -> Iterator[tuple[SimulatedAdsTarget, int]]:
    """A live double on a loopback port, stopped on the way out.

    A fixed `tcp_port` is retried, because a listener that has just closed
    can hold its port for a moment and the restart cases need the second
    double to answer exactly where the first did.
    """
    target = SimulatedAdsTarget(TARGET_NET_ID, TARGET_ADS_PORT, symbols=symbols)
    for attempt in range(REBIND_ATTEMPTS):
        try:
            with target.serve(tcp_port) as endpoint:
                yield target, endpoint.port
            return
        except OSError:
            if tcp_port == 0 or attempt == REBIND_ATTEMPTS - 1:
                raise
            time.sleep(REBIND_INTERVAL_S)


def closed_port() -> int:
    """A port nothing is listening on: bound, read back, closed."""
    with closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


def declared(*names: str) -> SymbolTable:
    """A symbol table declaring exactly the names a test wants resolved."""
    table = SymbolTable()
    for name in names:
        table.add(name, "BOOL")
    return table


@contextmanager
def recording(
    target: SimulatedAdsTarget, monkeypatch: pytest.MonkeyPatch
) -> Iterator[list[int]]:
    """Record the command id of every frame the double answers.

    `test_sitl_ads_client.py`'s form: the recorder lives on the TEST side, by
    wrapping the constructed instance's `respond` and unpacking the AMS
    header. The double keeps no log of its own and nothing under
    `backend/tools/` is touched.
    """
    seen: list[int] = []
    original = target.respond

    def wrapper(body: bytes) -> bytes:
        seen.append(AmsHeader.unpack(body[:32]).command_id)
        return original(body)

    monkeypatch.setattr(target, "respond", wrapper)
    yield seen


def drive(capability: AllowlistedTarget, port: int, state: int) -> None:
    """Put the double into `state` over the wire, as an activation would."""
    with open_ads_connection(capability, router_port=port) as connection:
        connection.write_control(state)


def digests_under(root: Path) -> dict[str, str]:
    """Every file under `root`, by relative path, with its SHA-256."""
    return {
        path.relative_to(root).as_posix(): hashlib.sha256(
            path.read_bytes()
        ).hexdigest()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def store_holding(db_path: Path, files: list[str], project: str) -> GraphStore:
    """A store holding real parser output, `test_apply_bridge.py`'s form.

    `project` is what `index_file` is given; what a node CARRIES is what the
    parser stamped from the nearest ancestor `.plcproj` (sense 3, `CONTEXT.md`),
    which is why every synthetic fixture here writes one. The two agree in
    every fixture in this module, and `staged_containers` finding the files
    at all is what proves it.
    """
    store = GraphStore(db_path=db_path)
    store.open()
    store.apply_schema()
    parser = StructuredTextParser()
    for file in files:
        store.index_file(parser.parse(Path(file)), project=project)
    return store


def container_files(root: Path) -> list[str]:
    """Every PLC container under `root`, as a path relative to the cwd."""
    return sorted(
        path.as_posix()
        for path in root.rglob("*")
        if path.suffix in (".TcPOU", ".TcDUT", ".TcGVL")
    )


def jobs_rows(job_id: str) -> list[sqlite3.Row]:
    """The queue's own row for one job, read out of the session database."""
    with closing(sqlite3.connect(str(resolve_data_dir() / "jobs.db"))) as conn:
        conn.row_factory = sqlite3.Row
        return list(conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)))


SMALL_MAIN = """<?xml version="1.0" encoding="utf-8"?>
<TcPlcObject Version="1.1.0.1" ProductVersion="3.1.4024.0">
  <POU Name="MAIN" Id="{00000000-0000-0000-0000-000000000001}" SpecialFunc="None">
    <Declaration><![CDATA[PROGRAM MAIN
\tVAR
\tnCount : INT;
\tbRunning : BOOL;
END_VAR
]]></Declaration>
    <Implementation><![CDATA[nCount := nCount + 1;
]]></Implementation>
  </POU>
</TcPlcObject>
"""

SMALL_GVL = """<?xml version="1.0" encoding="utf-8"?>
<TcPlcObject Version="1.1.0.1" ProductVersion="3.1.4024.0">
  <GVL Name="GVL_Small" Id="{00000000-0000-0000-0000-000000000002}">
    <Declaration>VAR_GLOBAL
\tbEnabled : BOOL;
END_VAR
</Declaration>
  </GVL>
</TcPlcObject>
"""


# --------------------------------------------------------------------------
# Fixtures
# --------------------------------------------------------------------------


@pytest.fixture()
def allowlist() -> Iterator[Path]:
    """The session allowlist file, restored exactly as it was found.

    This module writes into the SESSION data directory (F31), which every
    other module shares, so it puts back what it found rather than leaving a
    registered target behind for a test that expects an empty list.
    """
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
def token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")


@pytest.fixture()
def corpus(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[GraphStore]:
    """`testdata/project`'s `PlantLine_PLC`, indexed file by file (F26).

    The chdir is load-bearing twice over: stored paths are relative to the
    process working directory, and `resolve_projects_root` refuses a root
    outside it.
    """
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv("AUTOMATIONAI_PROJECTS_DIR", "testdata")
    store = store_holding(
        tmp_path / "graph.db", container_files(Path(CORPUS_DIR)), CORPUS_PROJECT
    )
    monkeypatch.setattr(sitl_route, "get_graph_store", lambda: store)
    monkeypatch.setattr(deploy, "get_graph_store", lambda: store)
    try:
        yield store
    finally:
        store.close()


@pytest.fixture()
def small(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[GraphStore]:
    """A two-container synthetic project, so a probe is three lookups."""
    root = tmp_path / "plant" / "SmallPLC"
    (root / "POUs").mkdir(parents=True)
    (root / "GVLs").mkdir(parents=True)
    (root / "SmallPLC.plcproj").write_text("<Project/>", encoding="utf-8")
    (root / "POUs" / "MAIN.TcPOU").write_text(SMALL_MAIN, encoding="utf-8")
    (root / "GVLs" / "GVL_Small.TcGVL").write_text(SMALL_GVL, encoding="utf-8")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AUTOMATIONAI_PROJECTS_DIR", "plant")
    store = store_holding(
        tmp_path / "graph.db",
        container_files(Path("plant") / "SmallPLC"),
        SMALL_PROJECT,
    )
    monkeypatch.setattr(sitl_route, "get_graph_store", lambda: store)
    monkeypatch.setattr(deploy, "get_graph_store", lambda: store)
    try:
        yield store
    finally:
        store.close()


@pytest.fixture()
def fast(monkeypatch: pytest.MonkeyPatch) -> None:
    """Shrink the watch. A test patches these; nothing else can."""
    monkeypatch.setattr(deploy, "ACTIVATION_POLL_S", FAST_POLL_S)
    monkeypatch.setattr(deploy, "ACTIVATION_DEADLINE_S", FAST_DEADLINE_S)


# --------------------------------------------------------------------------
# staging (E1)
# --------------------------------------------------------------------------


def test_staging_copies_every_container_byte_for_byte(corpus: GraphStore) -> None:
    """E1: 45 containers, each copied under its base name, digests equal, and
    nothing under the projects root written."""
    files = staging.staged_containers(corpus, CORPUS_PROJECT)
    assert len(files) == CORPUS_CONTAINERS

    nodes = corpus.query(
        GraphQuery(projects=(CORPUS_PROJECT,), kinds=(NodeKind.FILE,), limit=5000)
    )
    assert not nodes.truncated
    assert list(files) == sorted(
        node.file
        for node in nodes.nodes
        if node.file.endswith((".TcPOU", ".TcDUT", ".TcGVL"))
    )

    before = digests_under(Path("testdata/project"))
    staged = staging.copy_containers(
        "job-e1-copy", files, (REPO_ROOT / "testdata").resolve()
    )
    assert digests_under(Path("testdata/project")) == before, "the root was written to"

    folder = staging.containers_dir("job-e1-copy")
    assert sorted(p.name for p in folder.iterdir()) == sorted(one.name for one in staged)
    assert len(staged) == CORPUS_CONTAINERS
    for one in staged:
        assert one.name == Path(one.file).name, "no collision in this corpus"
        source = (REPO_ROOT / one.file).read_bytes()
        assert (folder / one.name).read_bytes() == source
        assert one.sha256 == hashlib.sha256(source).hexdigest()
        assert one.size_bytes == len(source)
    assert not list(folder.glob("*.tmp"))


#: `P16R-F`. A record with every required field, built by hand rather than
#: staged: these tests are about the WRITE, not about what is written.
DEBRIS_RECORD: dict[str, Any] = {
    "job_id": "job-debris",
    "project": "SmallPLC",
    "target_id": "sim-1",
    "ams_net_id": TARGET_NET_ID,
    "port": TARGET_ADS_PORT,
    "host": "127.0.0.1",
    "staging_dir": "staging",
    "files": [],
    "inventory": [],
    "checklist": [{"number": 1, "text": "Activate the configuration."}],
    "status": "staged",
    "observations": [],
    "resolved": [],
    "missing": [],
    "device_name": None,
    "device_version": None,
    "deadline_s": 900.0,
    "verified_after_s": None,
}


def _refusing_replace(
    src: str | os.PathLike[str], dst: str | os.PathLike[str]
) -> None:
    """`os.replace`, forced to fail the way a full disk fails."""
    raise OSError("no space left on device")


def test_staging_write_manifest_leaves_no_temporary_file_when_replace_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """**`P16R-F`**, closing `P16M3-12` and intake C29.

    A failed write or replace stranded `MANIFEST.json.tmp` beside the record,
    in a folder no retention rule will ever sweep. The `finally` closes it,
    and the failure is forced rather than waited for.
    """
    monkeypatch.setattr(staging.os, "replace", _refusing_replace)
    record = deploy.SitlDeployResult.model_validate(DEBRIS_RECORD)

    with pytest.raises(OSError):
        staging.write_manifest("job-debris-manifest", record)

    folder = staging.staging_dir("job-debris-manifest")
    assert sorted(p.name for p in folder.iterdir()) == []
    folder.rmdir()


def test_staging_write_checklist_leaves_no_temporary_file_when_replace_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """**`P16R-F`**, closing `P16M3-12` and intake C29.

    `ACTIVATE.md.tmp` beside the checklist an engineer is told to open, for
    the same reason and closed the same way.
    """
    monkeypatch.setattr(staging.os, "replace", _refusing_replace)
    record = deploy.SitlDeployResult.model_validate(DEBRIS_RECORD)

    with pytest.raises(OSError):
        staging.write_checklist("job-debris-checklist", record)

    folder = staging.staging_dir("job-debris-checklist")
    assert sorted(p.name for p in folder.iterdir()) == []
    folder.rmdir()


def test_staging_copy_containers_leaves_no_temporary_file_when_replace_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**`P16R-F`**, closing `P16M3-12` and intake C29 -- the fifth site, and
    the one a single grep could not see, because it spells the sibling
    `destination.with_name(...)` where the other four spell it
    `path.with_name(...)`.

    Its `except OSError` re-raised as `StagingFailure` and unlinked nothing,
    so a failed copy left `<name>.tmp` INSIDE `containers/` -- the folder step
    2 of the checklist tells the engineer to add to the PLC project. The
    `finally` runs before that re-raise reaches the caller.
    """
    root = tmp_path / "plant" / "DebrisPLC"
    root.mkdir(parents=True)
    (root / "MAIN.TcPOU").write_text(SMALL_MAIN, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(staging.os, "replace", _refusing_replace)

    with pytest.raises(staging.StagingFailure):
        staging.copy_containers(
            "job-debris-containers",
            ("plant/DebrisPLC/MAIN.TcPOU",),
            (tmp_path / "plant").resolve(),
        )

    containers = staging.containers_dir("job-debris-containers")
    assert sorted(p.name for p in containers.iterdir()) == []
    containers.rmdir()
    staging.staging_dir("job-debris-containers").rmdir()


def test_staging_a_colliding_base_name_takes_the_flat_form_for_both(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """E1: no stamped project in the corpus holds two containers of one base
    name, so the collision is synthesised -- two folders under ONE `.plcproj`,
    parsed and indexed the same way. Both take the flat digest form, not just
    the second, so a copy's name does not depend on arrival order.
    """
    root = tmp_path / "plant" / "CollPLC"
    for folder in ("A", "B"):
        (root / folder).mkdir(parents=True)
        (root / folder / "Same.TcPOU").write_text(
            SMALL_MAIN.replace('Name="MAIN"', f'Name="MAIN_{folder}"'), encoding="utf-8"
        )
    (root / "CollPLC.plcproj").write_text("<Project/>", encoding="utf-8")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AUTOMATIONAI_PROJECTS_DIR", "plant")
    store = store_holding(
        tmp_path / "graph.db", container_files(Path("plant") / "CollPLC"), "CollPLC"
    )
    try:
        files = staging.staged_containers(store, "CollPLC")
        assert len(files) == 2
        assert len({Path(one).name for one in files}) == 1, "the base names collide"
        staged = staging.copy_containers(
            "job-e1-collide", files, (tmp_path / "plant").resolve()
        )
    finally:
        store.close()

    assert len({one.name for one in staged}) == 2, "the copies share a name"
    for one in staged:
        assert one.name != "Same.TcPOU", "the flat form applies to BOTH members"
        assert one.name.endswith(".TcPOU")
        assert one.file in files, "the stored path is carried beside the copy"
        assert (staging.containers_dir("job-e1-collide") / one.name).read_bytes() == (
            tmp_path / one.file
        ).read_bytes()


def test_staging_writes_a_valid_record_and_a_filled_ascii_checklist(
    corpus: GraphStore, allowlist: Path
) -> None:
    """E1: `MANIFEST.json` validates against its own schema at `staged`, and
    `ACTIVATE.md` is pure ASCII with every placeholder substituted."""
    target = registered(SIM)
    record = deploy._stage("job-e1-record", CORPUS_PROJECT, target)

    assert record.status == "staged"
    assert record.job_id == "job-e1-record"
    assert record.target_id == "sim-1"
    assert (record.ams_net_id, record.port, record.host) == (
        TARGET_NET_ID,
        TARGET_ADS_PORT,
        "127.0.0.1",
    )
    assert len(record.files) == CORPUS_CONTAINERS
    assert record.inventory and record.resolved == () and record.missing == ()
    assert record.deadline_s == deploy.ACTIVATION_DEADLINE_S
    assert record.verified_after_s is None

    document = json.loads(
        staging.manifest_path("job-e1-record").read_text(encoding="utf-8")
    )
    jsonschema.validate(instance=document, schema=DEPLOY_RESULT_SCHEMA)
    assert document["status"] == "staged"

    checklist = staging.checklist_path("job-e1-record").read_text(encoding="utf-8")
    assert checklist.isascii(), "the checklist is prose the product writes to a file"
    assert [step.number for step in record.checklist] == [1, 2, 3, 4, 5, 6]
    for step in record.checklist:
        assert "{" not in step.text and "}" not in step.text, step.text
        assert step.text in checklist
    assert TARGET_NET_ID in checklist
    assert str(CORPUS_CONTAINERS) in checklist
    assert "15 minutes" in checklist
    assert staging.CONTAINERS_DIRNAME in checklist
    assert str(len(record.inventory)) in checklist


def test_staging_refuses_a_project_with_no_indexed_container(
    corpus: GraphStore, allowlist: Path
) -> None:
    """E1: an empty set is a typed failure, not an empty deploy."""
    target = registered(SIM)
    with pytest.raises(staging.StagingFailure) as raised:
        deploy._stage("job-e1-empty", "NoSuchProject", target)
    assert raised.value.code == "ERR_SITL_STAGING_FAILED"
    assert "NoSuchProject" in str(raised.value)
    assert not staging.manifest_path("job-e1-empty").exists()


def test_staging_names_the_stored_path_and_not_the_resolved_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """E1, `0027:188-190`: a refusal names the caller's own stored path and
    never the absolute target, which would say where the root sits."""
    root = tmp_path / "plant" / "GonePLC"
    (root / "POUs").mkdir(parents=True)
    (root / "GonePLC.plcproj").write_text("<Project/>", encoding="utf-8")
    container = root / "POUs" / "MAIN.TcPOU"
    container.write_text(SMALL_MAIN, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AUTOMATIONAI_PROJECTS_DIR", "plant")
    store = store_holding(
        tmp_path / "graph.db", container_files(Path("plant") / "GonePLC"), "GonePLC"
    )
    try:
        files = staging.staged_containers(store, "GonePLC")
    finally:
        store.close()
    container.unlink()

    with pytest.raises(staging.StagingFailure) as raised:
        staging.copy_containers("job-e1-gone", files, (tmp_path / "plant").resolve())
    message = str(raised.value)
    assert files[0] in message
    assert str(tmp_path) not in message, "the resolved absolute path leaked"
    assert str(root) not in message


# --------------------------------------------------------------------------
# inventory (E2)
# --------------------------------------------------------------------------

FIXTURE_ID = "{00000000-0000-0000-0000-00000000000a}"

FIXTURE_POU = """<?xml version="1.0" encoding="utf-8"?>
<TcPlcObject Version="1.1.0.1">
  <POU Name="PRG_Fixture" Id="{0}" SpecialFunc="None">
    <Declaration><![CDATA[PROGRAM PRG_Fixture
VAR
\t(* a comment holding nDecoy : INT; and a brace {{ *)
\tsLiteral : STRING(80) := 'nOther : INT; }}';
\t{{attribute 'TcLinkTo' := 'TIID^Device 1^EL1008'}}
\tnBridgeWord AT %I* : UINT;
\tnFirst, nSecond, nThird : DINT;
\taValues : ARRAY[1..10] OF REAL;
\tstStation : ST_Station;
\tfbPump : FB_Pump;
END_VAR
VAR_INPUT
\tbEnableIn : BOOL := TRUE;
END_VAR
VAR_OUTPUT
\tbDoneOut : BOOL;
END_VAR
VAR_IN_OUT
\trSetpointIo : LREAL;
END_VAR
VAR_TEMP
\tnScratch : INT;
END_VAR
VAR RETAIN
\tnRetained : UDINT;
END_VAR
VAR CONSTANT
\tnLimit : INT := 42;
END_VAR
]]></Declaration>
    <Implementation><![CDATA[;
]]></Implementation>
  </POU>
</TcPlcObject>
"""

FIXTURE_GVL = """<?xml version="1.0" encoding="utf-8"?>
<TcPlcObject Version="1.1.0.1">
  <GVL Name="GVL_Fixture" Id="{0}">
    <Declaration>VAR_GLOBAL
\tbFirstGlobal : BOOL;
END_VAR
VAR_GLOBAL PERSISTENT
\tnSecondGlobal AT %MW10 : WORD;
END_VAR
</Declaration>
  </GVL>
</TcPlcObject>
"""

FIXTURE_FB = """<?xml version="1.0" encoding="utf-8"?>
<TcPlcObject Version="1.1.0.1">
  <POU Name="FB_Fixture" Id="{0}" SpecialFunc="None">
    <Declaration><![CDATA[FUNCTION_BLOCK FB_Fixture
VAR
\tnInsideBlock : INT;
END_VAR
]]></Declaration>
  </POU>
</TcPlcObject>
"""

FIXTURE_FUN = """<?xml version="1.0" encoding="utf-8"?>
<TcPlcObject Version="1.1.0.1">
  <POU Name="F_Fixture" Id="{0}" SpecialFunc="None">
    <Declaration><![CDATA[FUNCTION F_Fixture : INT
VAR_INPUT
\tnArgument : INT;
END_VAR
]]></Declaration>
  </POU>
</TcPlcObject>
"""

FIXTURE_DUT = """<?xml version="1.0" encoding="utf-8"?>
<TcPlcObject Version="1.1.0.1">
  <DUT Name="ST_Fixture" Id="{0}">
    <Declaration><![CDATA[TYPE ST_Fixture :
STRUCT
\tnMember : INT;
END_STRUCT
END_TYPE
]]></Declaration>
  </DUT>
</TcPlcObject>
"""


def staged_fixture(
    job_id: str, sources: dict[str, str]
) -> tuple[deploy.SitlDeployStagedFile, ...]:
    """Write fixture containers into a job's folder as staged copies."""
    folder = staging.containers_dir(job_id)
    folder.mkdir(parents=True, exist_ok=True)
    records: list[deploy.SitlDeployStagedFile] = []
    for name, text in sources.items():
        content = text.format(FIXTURE_ID).encode("utf-8")
        (folder / name).write_bytes(content)
        records.append(
            deploy.SitlDeployStagedFile(
                name=name,
                file=f"fixtures/{name}",
                sha256=hashlib.sha256(content).hexdigest(),
                size_bytes=len(content),
            )
        )
    return tuple(records)


def test_inventory_reads_every_section_form_the_grammar_admits() -> None:
    """E2: the declaration grammar, on a fixture carrying every shape the
    corpus and the language have -- including the pragma on its own line
    inside `VAR` immediately before an `AT` declaration, which the corpus
    carries and which would otherwise be read as part of the next name."""
    # Every file name DIFFERS from the `Name` its element carries, so the
    # rule that a prefix comes from the attribute and never from the file
    # name is actually under test here (`0138` decision 5).
    staged = staged_fixture(
        "job-e2-grammar",
        {
            "Program.TcPOU": FIXTURE_POU,
            "Globals.TcGVL": FIXTURE_GVL,
            "Block.TcPOU": FIXTURE_FB,
            "Function.TcPOU": FIXTURE_FUN,
            "Type.TcDUT": FIXTURE_DUT,
        },
    )
    found = staging.inventory_from_staged("job-e2-grammar", staged)
    by_name = {one.name: one for one in found}

    assert sorted(by_name) == [
        "GVL_Fixture.bFirstGlobal",
        "GVL_Fixture.nSecondGlobal",
        "PRG_Fixture.aValues",
        "PRG_Fixture.bDoneOut",
        "PRG_Fixture.bEnableIn",
        "PRG_Fixture.fbPump",
        "PRG_Fixture.nBridgeWord",
        "PRG_Fixture.nFirst",
        "PRG_Fixture.nLimit",
        "PRG_Fixture.nRetained",
        "PRG_Fixture.nSecond",
        "PRG_Fixture.nThird",
        "PRG_Fixture.rSetpointIo",
        "PRG_Fixture.sLiteral",
        "PRG_Fixture.stStation",
    ]

    # The declared type as written, whitespace collapsed, with any `AT`
    # address appended in parentheses.
    assert by_name["PRG_Fixture.nBridgeWord"].type == "UINT (AT %I*)"
    assert by_name["GVL_Fixture.nSecondGlobal"].type == "WORD (AT %MW10)"
    assert by_name["PRG_Fixture.aValues"].type == "ARRAY[1..10] OF REAL"
    assert by_name["PRG_Fixture.sLiteral"].type == "STRING(80)"
    assert by_name["PRG_Fixture.stStation"].type == "ST_Station"
    assert by_name["PRG_Fixture.fbPump"].type == "FB_Pump"
    assert by_name["PRG_Fixture.nLimit"].type == "INT"
    for name in ("nFirst", "nSecond", "nThird"):
        assert by_name[f"PRG_Fixture.{name}"].type == "DINT"

    assert {one.scope for one in found if one.name.startswith("PRG_")} == {"program"}
    assert {one.scope for one in found if one.name.startswith("GVL_")} == {"global"}
    assert by_name["PRG_Fixture.nFirst"].file == "fixtures/Program.TcPOU"
    assert not [one for one in by_name if one.startswith(("Program.", "Globals."))]

    # What contributes nothing: a temporary, a masked comment, a string
    # literal shaped like a declaration, the pragma, a function block, a
    # function and a type.
    for absent in (
        "PRG_Fixture.nScratch",
        "PRG_Fixture.nDecoy",
        "PRG_Fixture.nOther",
        "PRG_Fixture.TcLinkTo",
        "FB_Fixture.nInsideBlock",
        "F_Fixture.nArgument",
        "ST_Fixture.nMember",
    ):
        assert absent not in by_name, absent
    assert not [one for one in found if "attribute" in one.type]


def test_inventory_over_the_corpus_yields_programs_and_globals_only(
    corpus: GraphStore,
) -> None:
    """E2: the same grammar over the 45 real containers."""
    files = staging.staged_containers(corpus, CORPUS_PROJECT)
    staged = staging.copy_containers(
        "job-e2-corpus", files, (REPO_ROOT / "testdata").resolve()
    )
    found = staging.inventory_from_staged("job-e2-corpus", staged)
    assert found

    assert {one.name.split(".")[0] for one in found} == {
        "GVL_Alarms",
        "GVL_Cip",
        "GVL_Io",
        "GVL_Plant",
        "GVL_Recipe",
        "MAIN",
        "PRG_Capper",
        "PRG_Cip",
        "PRG_Filler",
        "PRG_Infeed",
        "PRG_Labeller",
        "PRG_Palletizer",
    }
    for one in found:
        head, _, tail = one.name.partition(".")
        assert head.isidentifier() and tail.isidentifier(), one.name
        assert one.type and one.type.strip() == one.type
        assert one.scope == ("global" if head.startswith("GVL_") else "program")
        assert one.file in files
    # Every `.TcDUT` is staged and none is scanned: a type declares nothing
    # addressable, and the copy is there so the project compiles.
    assert [one for one in staged if one.name.endswith(".TcDUT")]
    assert not [one for one in found if one.file.endswith(".TcDUT")]


def test_inventory_is_one_grammar_so_a_drafted_and_an_imported_case_pass_check_names(
    small: GraphStore, tmp_path: Path
) -> None:
    """**The seam `DEF-69` failed across, as one assertion** (`P16M3-16`; `0164`
    decision 7). The review's probe A8 was this test's shape and it failed at
    `0157`: a replay case built from bare columns and a drafted case naming bare
    variables were both refused by `check_names` against the inventory the very
    same project deployed. Now both pass, through the product's own functions
    in the product's own order -- the identifier check first, the
    qualification second, the build or the promotion third, `check_names`
    last. And `inventory_from_project` -- what the import and the draft qualify
    against (`0164` decision 1) -- names exactly the set `inventory_from_staged`
    names for the same project: one grammar, two moments of reading.
    """
    projects_root = resolve_projects_root()
    files = staging.staged_containers(small, SMALL_PROJECT)
    staged = staging.copy_containers("job-seam-c", files, projects_root)
    deployed = staging.inventory_from_staged("job-seam-c", staged)
    scanned = staging.inventory_from_project(small, SMALL_PROJECT, projects_root)
    names = tuple(variable.name for variable in deployed)
    assert sorted(names) == sorted(SMALL_NAMES)
    assert sorted(variable.name for variable in scanned) == sorted(names)
    assert {(v.name, v.type, v.scope) for v in scanned} == {
        (v.name, v.type, v.scope) for v in deployed
    }

    record = deploy.SitlDeployResult(
        job_id="job-seam-c",
        project=SMALL_PROJECT,
        target_id="sim-1",
        ams_net_id=TARGET_NET_ID,
        port=TARGET_ADS_PORT,
        host="127.0.0.1",
        staging_dir=str(staging.staging_dir("job-seam-c")),
        files=staged,
        inventory=deployed,
        checklist=(),
        status="verified",
        observations=(),
        resolved=names,
        missing=(),
        device_name=None,
        device_version=None,
        deadline_s=900.0,
        verified_after_s=1.0,
    )
    scope = f"project {SMALL_PROJECT!r}"
    # What a selection of MAIN shows the model, as `identifiers_for` and
    # `generate_cases` derive it: the code's names, minus the keywords.
    identifiers = cases.drop_reserved_words(
        code_identifiers(
            "PROGRAM MAIN\nVAR\n\tnCount : INT;\n\tbRunning : BOOL;\nEND_VAR\n"
            "nCount := nCount + 1;\n"
        )
    )

    # The import path: bare columns, the way a Historian export names them.
    log_path = tmp_path / "fault.csv"
    log_path.write_text("time_ms,nCount,bRunning\n0,1,FALSE\n100,2,TRUE\n", encoding="utf-8")
    log = replay.read_log(log_path, request_time_unit="ms")
    matched, residual = replay.match_columns(log.columns, identifiers)
    assert residual == () and [m.var for m in matched] == ["nCount", "bRunning"]
    replay.check_mappings(matched, identifiers=identifiers, columns=log.columns)
    qualified, _notes = replay.qualify_mappings(matched, inventory=names, project_text=scope)
    imported, _warnings = replay.build_case(log, qualified)

    # The draft path: bare names, the way a program's own code spells them.
    from backend.app.sitl.cases import _check_reply

    reply = cases.CasesReply(
        cases=(
            cases.DraftedCase(
                req_ids=("REQ-001",),
                setup=(cases.SitlSetupWrite(var="nCount", value=0),),
                stimulus=(cases.SitlStimulusStep(type="write", var="bRunning", value=True),),
                expectations=(cases.SitlExpectation(var="nCount", expected_value=1),),
            ),
        )
    )
    _check_reply(reply, known_ids=frozenset({"REQ-001"}), identifiers=identifiers)
    drafted = cases.promote(
        cases.qualify_reply(reply, inventory=names, project_text=scope),
        source="sitl-cases-generate:job-seam0001",
        requirements_digest=None,
        asked=frozenset({"REQ-001"}),
    )

    # The seam, one assertion: both pass against the inventory the same
    # project deployed. Before `0164` this raised at 'nCount'.
    run.check_names((imported, *drafted.cases), record)

    assert [w.var for w in imported.setup] == ["MAIN.nCount", "MAIN.bRunning"]
    assert [m.var for m in qualified] == ["MAIN.nCount", "MAIN.bRunning"]
    assert [w.var for w in drafted.cases[0].setup] == ["MAIN.nCount"]
    assert [s.var for s in drafted.cases[0].stimulus] == ["MAIN.bRunning"]
    assert [e.var for e in drafted.cases[0].expectations] == ["MAIN.nCount"]


# --------------------------------------------------------------------------
# watch (E3)
# --------------------------------------------------------------------------


def submit(client: TestClient, project: str) -> str:
    answered = client.post(
        DEPLOY_PATH, headers=HEADERS, json={"project": project, "target_id": "sim-1"}
    )
    assert answered.status_code == 200, answered.text
    body = answered.json()
    assert body["type"] == "sitl_deploy"
    return str(body["id"])


def read_record(client: TestClient, job_id: str) -> dict[str, Any]:
    answered = client.get(f"/sitl/deploy/{job_id}/result", headers=HEADERS)
    assert answered.status_code == 200, answered.text
    document: dict[str, Any] = answered.json()
    jsonschema.validate(instance=document, schema=DEPLOY_RESULT_SCHEMA)
    return document


def one_step(name: StepName, outcome: StepStatus) -> SitlPreflightStep:
    """One step of a report. Typed through the module's own aliases, so the
    literals below are checked rather than silenced."""
    return SitlPreflightStep(name=name, status=outcome, detail="")


def report_after(
    step: StepName, status: StepStatus, state: int | None
) -> SitlPreflightReport:
    """A pre-flight report as `run_preflight` would have returned it."""
    names: tuple[StepName, ...] = ("connect", "register", "device_info", "state")
    steps = tuple(
        one_step(one, "ok" if one != step else status)
        for one in names[: names.index(step) + 1]
    )
    reachable = status == "ok"
    return SitlPreflightReport(
        target_id="sim-1",
        ams_net_id=TARGET_NET_ID,
        port=TARGET_ADS_PORT,
        host="127.0.0.1",
        tcp_port=48898,
        source_ams_net_id=None,
        source_port=None,
        steps=steps,
        device_name=None,
        device_version=None,
        ads_state=state,
        ads_state_name=None if state is None else ads_state_name(state),
        reachable=reachable,
        ok=reachable and state == ADSSTATE_RUN,
        guidance="what to do about it",
    )


def test_watch_classify_maps_every_step_name_and_every_state() -> None:
    """E3: exactly four step names exist and `classify` maps every one.

    The `state` step failing is *loading* and not a hard failure: the device
    answered `ReadDeviceInfo` and refused `ReadState`, which is a runtime
    still on its way up. That arm has no end-to-end case -- the double never
    produces it -- so it is pinned here, where it can be.
    """
    assert set(deploy.PHASE_PROGRESS) == {"router", "loading", "stopped", "running"}

    router_steps: tuple[StepName, ...] = ("connect", "register")
    for step in router_steps:
        phase, sentence = deploy.classify(report_after(step, "failed", None))
        assert phase == "router", step
        assert "what to do about it" in sentence

    loading_steps: tuple[StepName, ...] = ("device_info", "state")
    for step in loading_steps:
        phase, sentence = deploy.classify(report_after(step, "failed", None))
        assert phase == "loading", step
        assert "not loaded yet" in sentence

    stopped, sentence = deploy.classify(report_after("state", "ok", ADSSTATE_STOP))
    assert stopped == "stopped"
    assert "STOP" in sentence and "not RUN" in sentence

    running_phase, sentence = deploy.classify(report_after("state", "ok", ADSSTATE_RUN))
    assert running_phase == "running"
    assert "in RUN" in sentence

    # A sentence per phase, and no two alike -- the observation list records
    # CHANGES, so two phases that read the same would be invisible.
    sentences = {
        deploy.classify(report)[1]
        for report in (
            report_after("connect", "failed", None),
            report_after("device_info", "failed", None),
            report_after("state", "ok", ADSSTATE_STOP),
            report_after("state", "ok", ADSSTATE_RUN),
        )
    }
    assert len(sentences) == 4


def test_watch_a_stopped_target_is_reported_then_verified_when_it_runs(
    small: GraphStore,
    allowlist: Path,
    token: None,
    fast: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """E3: the whole job, end to end, against a double driven over the wire."""
    capability = registered(SIM)
    with running(symbols=declared(SMALL_NAMES[0], SMALL_NAMES[2])) as (_double, port):
        monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", port)
        drive(capability, port, ADSSTATE_STOP)
        with TestClient(app) as client:
            client.headers.update(HEADERS)
            job_id = submit(client, SMALL_PROJECT)

            waiting = poll_until_phase(client, job_id, "not RUN")
            assert waiting["state"] == "running"
            staged = read_record(client, job_id)
            assert staged["status"] == "staged", "readable while the job runs"
            assert len(staged["files"]) == 2
            assert sorted(one["name"] for one in staged["inventory"]) == sorted(
                SMALL_NAMES
            )

            # Held in STOP for ten more polls before it is driven to RUN.
            # Without this the observation count is a race the "one per
            # change, not one per poll" rule can win by accident: the drive
            # can land inside the very first poll interval, and a watch that
            # recorded EVERY poll would still have recorded two.
            time.sleep(FAST_POLL_S * 10)
            drive(capability, port, ADSSTATE_RUN)
            row = poll_until_terminal(client, job_id)
            assert row["state"] == "succeeded", row
            assert row["result_ref"] == f"ref://sitl-deploy/{job_id}"
            assert row["progress"] == 1.0
            done = read_record(client, job_id)

    assert done["status"] == "verified"
    assert sorted(done["resolved"]) == sorted([SMALL_NAMES[0], SMALL_NAMES[2]])
    assert done["missing"] == [SMALL_NAMES[1]]
    assert done["device_name"] and done["device_version"]
    assert done["verified_after_s"] is not None
    # One observation per CHANGE, not per poll: stopped, then running.
    details = [one["detail"] for one in done["observations"]]
    assert len(details) == 2, details
    assert "not RUN" in details[0] and "in RUN" in details[1]
    assert all(one != two for one, two in zip(details, details[1:])), details
    assert done["observations"][0]["ads_state_name"] == "STOP"
    assert done["observations"][1]["ads_state_name"] == "RUN"


def test_watch_tolerates_a_target_that_goes_away_and_comes_back(
    small: GraphStore,
    allowlist: Path,
    token: None,
    fast: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """E3: a restart mid-activation is unreachable, then verified.

    TwinCAT restarts its system to activate a configuration, so the router
    the watch is talking to disappears and comes back. The port is fixed so
    the second double answers exactly where the first did.
    """
    capability = registered(SIM)
    port = closed_port()
    monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", port)

    with TestClient(app) as client:
        client.headers.update(HEADERS)
        with running(tcp_port=port):
            drive(capability, port, ADSSTATE_STOP)
            job_id = submit(client, SMALL_PROJECT)
            poll_until_phase(client, job_id, "not RUN")
        poll_until_phase(client, job_id, "Waiting for the AMS router")
        with running(symbols=declared(*SMALL_NAMES), tcp_port=port):
            row = poll_until_terminal(client, job_id)
            assert row["state"] == "succeeded", row
            done = read_record(client, job_id)

    assert done["status"] == "verified"
    assert sorted(done["resolved"]) == sorted(SMALL_NAMES)
    seen = [one["reachable"] for one in done["observations"]]
    assert seen[0] is True and False in seen and seen[-1] is True, done["observations"]


def test_watch_fails_typed_when_the_deadline_passes(
    small: GraphStore,
    allowlist: Path,
    token: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """E3: the deadline is the job's own failure, and the record says so."""
    monkeypatch.setattr(deploy, "ACTIVATION_POLL_S", FAST_POLL_S)
    monkeypatch.setattr(deploy, "ACTIVATION_DEADLINE_S", SHORT_DEADLINE_S)
    capability = registered(SIM)
    with running() as (_double, port):
        monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", port)
        drive(capability, port, ADSSTATE_STOP)
        with TestClient(app) as client:
            client.headers.update(HEADERS)
            job_id = submit(client, SMALL_PROJECT)
            row = poll_until_terminal(client, job_id)
            assert row["state"] == "failed", row
            assert row["error"]["code"] == "ERR_SITL_ACTIVATION_TIMEOUT"
            assert "not RUN" in row["error"]["message"]
            timed_out = read_record(client, job_id)

    assert timed_out["status"] == "timed_out"
    assert timed_out["resolved"] == [] and timed_out["missing"] == []
    assert timed_out["verified_after_s"] is None
    assert timed_out["deadline_s"] == SHORT_DEADLINE_S
    assert timed_out["observations"], "the last state seen is the record's point"


def test_watch_a_cancel_through_the_executor_lands_within_one_poll(
    small: GraphStore,
    allowlist: Path,
    token: None,
    fast: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """E3, F30, `DEF-66`: cancellation reaches a running watch ONLY through
    `JobExecutor.request_cancel`. `POST /jobs/{job_id}/cancel` writes the
    terminal state onto the row and never sets the flag `checkpoint()` reads,
    so it cannot stop this handler; that defect is registered and owned by
    its own row, and this test drives the executor's own API instead
    (`test_executor_queue.py`'s form).
    """
    capability = registered(SIM)
    with running() as (_double, port):
        monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", port)
        drive(capability, port, ADSSTATE_STOP)
        with TestClient(app) as client:
            client.headers.update(HEADERS)
            job_id = submit(client, SMALL_PROJECT)
            poll_until_phase(client, job_id, "not RUN")
            assert client.portal is not None
            client.portal.call(job_executor.request_cancel, job_id)
            row = poll_until_terminal(client, job_id)
            assert row["state"] == "cancelled", row
            still_staged = read_record(client, job_id)

    assert still_staged["status"] == "staged", "a cancel leaves the record where it was"
    assert still_staged["resolved"] == [] and still_staged["verified_after_s"] is None


def test_watch_a_deregistered_target_is_refused_with_the_guards_own_code(
    small: GraphStore,
    allowlist: Path,
    token: None,
    fast: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """E3, `0132` standing obligation 3: the guard is asked again immediately
    before the one connection the job opens, so an allowlist change during
    the engineer's activation takes effect AT the connection. The refusal
    carries the guard's own code; no new literal is minted for it."""
    capability = registered(SIM)
    with running(symbols=declared(*SMALL_NAMES)) as (_double, port):
        monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", port)
        drive(capability, port, ADSSTATE_STOP)
        with TestClient(app) as client:
            client.headers.update(HEADERS)
            job_id = submit(client, SMALL_PROJECT)
            poll_until_phase(client, job_id, "not RUN")
            write_sitl_config(SitlConfigFile(targets=()))
            drive(capability, port, ADSSTATE_RUN)
            row = poll_until_terminal(client, job_id)
            assert row["state"] == "failed", row
            assert row["error"]["code"] == ERR_SITL_NO_TARGET_REGISTERED
            assert read_record(client, job_id)["status"] == "staged"


def test_watch_sends_no_write_and_no_write_control_to_the_target(
    small: GraphStore,
    allowlist: Path,
    token: None,
    fast: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """E3: the job READS the controller. The recorder is installed AFTER the
    test's own STOP -> RUN drive, so every frame it sees is the job's."""
    capability = registered(SIM)
    with running(symbols=declared(*SMALL_NAMES)) as (double, port):
        monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", port)
        drive(capability, port, ADSSTATE_STOP)
        drive(capability, port, ADSSTATE_RUN)
        with recording(double, monkeypatch) as seen:
            with TestClient(app) as client:
                client.headers.update(HEADERS)
                job_id = submit(client, SMALL_PROJECT)
                row = poll_until_terminal(client, job_id)
                assert row["state"] == "succeeded", row
        # 0x0001 ReadDeviceInfo, 0x0004 ReadState, 0x0009 ReadWrite (which is
        # how a symbol is looked up by name). 0x0003 Write and 0x0005
        # WriteControl are absent.
        assert seen, "the recorder saw nothing"
        assert set(seen) <= {0x0001, 0x0004, 0x0009}, sorted(set(seen))
        assert 0x0003 not in seen and 0x0005 not in seen
        assert double.ads_state == ADSSTATE_RUN


# --------------------------------------------------------------------------
# routes (E4)
# --------------------------------------------------------------------------


def envelope(response: Any) -> dict[str, Any]:
    body: dict[str, Any] = response.json()
    assert body["correlation_id"]
    return body


def test_routes_the_deploy_refuses_in_order_and_the_project_check_opens_no_socket(
    small: GraphStore, allowlist: Path, token: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """E4: guard, project check, pre-flight -- and no fourth refusal."""
    client = TestClient(app)
    client.headers.update(HEADERS)
    body = {"project": SMALL_PROJECT, "target_id": "sim-1"}

    write_sitl_config(SitlConfigFile(targets=()))
    monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", closed_port())
    empty = client.post(DEPLOY_PATH, json=body)
    assert empty.status_code == 400
    assert envelope(empty)["code"] == ERR_SITL_NO_TARGET_REGISTERED

    registered(SIM)
    unknown = client.post(DEPLOY_PATH, json={**body, "target_id": "plant-plc"})
    assert unknown.status_code == 400
    assert envelope(unknown)["code"] == ERR_SITL_TARGET_NOT_REGISTERED

    # The project check, with the router port CLOSED: it answers without a
    # connection, which is the whole point of running it before the pre-flight.
    unindexed = client.post(DEPLOY_PATH, json={**body, "project": "NoSuchProject"})
    assert unindexed.status_code == 400
    refusal = envelope(unindexed)
    assert refusal["code"] == "ERR_SITL_PROJECT_NOT_INDEXED"
    assert "NoSuchProject" in refusal["message"]
    assert refusal["detail"] is None

    unreachable = client.post(DEPLOY_PATH, json=body)
    assert unreachable.status_code == 400
    reported = envelope(unreachable)
    assert reported["code"] == "ERR_SITL_TARGET_UNREACHABLE"
    assert reported["detail"]["reachable"] is False

    for bad in (
        {**body, "whatever": True},
        {"project": SMALL_PROJECT},
        {**body, "target_id": ""},
        [1, 2],
    ):
        assert client.post(DEPLOY_PATH, json=bad).status_code == 422, bad

    anonymous = TestClient(app)
    assert anonymous.post(DEPLOY_PATH, json=body).status_code == 401


def test_routes_a_reachable_stopped_target_is_accepted_at_200(
    small: GraphStore,
    allowlist: Path,
    token: None,
    fast: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """E4, `0138` decision 4: `NOT_RUNNING` and `NO_EXECUTOR` left the deploy.

    A stopped runtime is precisely what the job waits for, so the route
    accepts it -- and the `200`, declared since `0026` and unreachable until
    now, is answered with a real `sitl_deploy` row.
    """
    capability = registered(SIM)
    with running() as (_double, port):
        monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", port)
        drive(capability, port, ADSSTATE_STOP)
        with TestClient(app) as client:
            client.headers.update(HEADERS)
            answered = client.post(
                DEPLOY_PATH,
                headers=HEADERS,
                json={"project": SMALL_PROJECT, "target_id": "sim-1"},
            )
            assert answered.status_code == 200, answered.text
            row = answered.json()
            assert row["type"] == "sitl_deploy"
            assert row["state"] in {"queued", "running"}
            assert client.portal is not None
            client.portal.call(job_executor.request_cancel, row["id"])
            poll_until_terminal(client, row["id"])


def test_routes_the_run_path_refuses_two_ways_and_then_writes_one_row(
    small: GraphStore, allowlist: Path, token: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """E4, and the one test in this module `P16-G` had to REWRITE rather than
    re-count (`0144`, found by the read-only review of that block's drafts).

    It read *still refuses three ways and writes no row*, and every word of
    that is now false: the third refusal retired with the arrival of the run
    executor, and the route submits. The two the run KEEPS are asserted
    below in `0136` decision 4's order -- unreachable, then not in RUN,
    which a run still refuses because it drives a program that has to be
    executing -- and the row the route now writes is counted where the
    absence used to be, so the assertion that caught `DEF-63` is inverted
    rather than dropped.

    The run itself is not driven here: the cases in `RUN_BODY` were never
    approved, so the JOB refuses them in front of its first write, which is
    the point of the approval gate and is pinned in `test_sitl_run.py`.
    What this test owns is the ROUTE: a reachable, running target answers
    `202` with a leasable row.
    """
    client = TestClient(app)
    client.headers.update(HEADERS)

    write_sitl_config(SitlConfigFile(targets=()))
    monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", closed_port())
    assert envelope(client.post(RUN_PATH, json=RUN_BODY))["code"] == (
        ERR_SITL_NO_TARGET_REGISTERED
    )
    capability = registered(SIM)
    assert envelope(client.post(RUN_PATH, json=RUN_BODY))["code"] == (
        "ERR_SITL_TARGET_UNREACHABLE"
    )

    with running() as (_double, port):
        monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", port)
        drive(capability, port, ADSSTATE_STOP)
        stopped = envelope(client.post(RUN_PATH, json=RUN_BODY))
        assert stopped["code"] == "ERR_SITL_TARGET_NOT_RUNNING"

        drive(capability, port, ADSSTATE_RUN)
        accepted = client.post(RUN_PATH, headers=HEADERS, json=RUN_BODY)
        assert accepted.status_code == 202, accepted.text
        row = accepted.json()
        assert row["type"] == "sitl_run"

    with closing(sqlite3.connect(str(resolve_data_dir() / "jobs.db"))) as conn:
        rows = conn.execute(
            "SELECT COUNT(*) FROM jobs WHERE id = ?", (row["id"],)
        ).fetchone()[0]
        leasable = conn.execute(
            "SELECT task_name FROM jobs WHERE id = ?", (row["id"],)
        ).fetchone()[0]
    assert rows == 1, "the run route wrote no job row"
    assert leasable == "sitl_run", "DEF-63: a row no worker can lease"

    # C38 (`P16M1-12` + `P16M3-14`): everything above is this test's subject
    # and is unchanged. What follows is cleanup, and it is necessary rather
    # than tidy. The client above is a BARE `TestClient(app)` -- never
    # entered, so no lifespan runs and no executor ever leases what the route
    # just wrote -- and this module deliberately shares the session `jobs.db`
    # (`:28-37`). The row therefore outlived its own test as a `queued` row
    # with a non-null `task_name`, which is exactly the pair the executor
    # leases on (`executor.py:566-570`), left in a database later tests read.
    # `queued -> cancelled` is a legal transition with no lease to interrupt
    # (`executor.py`'s transition table), and it is taken through the store
    # rather than through `POST /jobs/{job_id}/cancel` for the reason this
    # module records at `:41-42`.
    cancelled = job_store.update_job(row["id"], state="cancelled")
    assert cancelled is not None, "the row the route wrote is no longer there"
    assert cancelled.state == "cancelled", cancelled.state

    with closing(sqlite3.connect(str(resolve_data_dir() / "jobs.db"))) as conn:
        still_leasable = conn.execute(
            "SELECT COUNT(*) FROM jobs WHERE id = ? AND state = ? AND task_name IS NOT NULL",
            (row["id"], "queued"),
        ).fetchone()[0]
    assert still_leasable == 0, "this test left a leasable row behind"


def test_routes_the_deploy_record_address_answers_by_code(
    small: GraphStore,
    allowlist: Path,
    token: None,
    fast: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """E4: three `404`s separated by code, and the token in front of all of them."""
    registered(SIM)
    client = TestClient(app)
    client.headers.update(HEADERS)

    unknown = client.get("/sitl/deploy/job-nosuchjob/result")
    assert unknown.status_code == 404
    assert envelope(unknown)["code"] == "ERR_SITL_DEPLOY_JOB_NOT_FOUND"

    anonymous = TestClient(app)
    assert anonymous.get("/sitl/deploy/job-nosuchjob/result").status_code == 401

    with running(symbols=declared(*SMALL_NAMES)) as (_double, port):
        monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", port)
        with TestClient(app) as live:
            live.headers.update(HEADERS)
            job_id = submit(live, SMALL_PROJECT)
            row = poll_until_terminal(live, job_id)
            assert row["state"] == "succeeded", row
            assert read_record(live, job_id)["status"] == "verified"

            # A run job's id is not a deploy job's, and neither address will
            # answer for the other's. The run direction is driven with the
            # deploy's real id; the deploy direction needs a `sitl_run` row,
            # which the PRODUCT cannot make -- `/sitl/run` creates none and
            # no task is registered under that name -- so the row is written
            # here directly. It is a fixture, not `DEF-63`'s shape coming
            # back: nothing leases it and nothing claims it will.
            run_row = live.get(f"/sitl/{job_id}/result", headers=HEADERS)
            assert run_row.status_code == 404
            assert envelope(run_row)["code"] == "ERR_SITL_JOB_NOT_FOUND"

            foreign = job_store.create_job(sitl_route.SITL_RUN_TASK_NAME)
            wrong_type = live.get(f"/sitl/deploy/{foreign.id}/result", headers=HEADERS)
            assert wrong_type.status_code == 404
            assert envelope(wrong_type)["code"] == "ERR_SITL_DEPLOY_JOB_NOT_FOUND"
            # Driven terminal before the test returns (`P16R-A`, `0161`
            # decision 9): `POST /sitl/cases` now refuses to replace the set
            # while ANY `sitl_run` row is queued or running, this row is
            # never leased and would sit `queued` in the shared session store
            # forever, and `test_sitl_replay_route.py` posts an approved set
            # through that route two modules later. Measured, not reasoned:
            # that post answered 422 naming this row before this line.
            job_store.update_job(foreign.id, state="cancelled")

            # A record on disk that cannot be read is distinguishable from
            # one that was never written.
            staging.manifest_path(job_id).write_text("{not json", encoding="utf-8")
            torn = live.get(f"/sitl/deploy/{job_id}/result", headers=HEADERS)
            assert torn.status_code == 404
            assert envelope(torn)["code"] == "ERR_SITL_DEPLOY_RESULT_UNREADABLE"

            staging.manifest_path(job_id).unlink()
            gone = live.get(f"/sitl/deploy/{job_id}/result", headers=HEADERS)
            assert gone.status_code == 404
            assert envelope(gone)["code"] == "ERR_SITL_DEPLOY_RESULT_NOT_READY"


#: `P16R-F` (`P16M4-13`), `test_verify_route.py:1005-1019`'s template.
#: BYTES, because the fourth shape is a file that is not UTF-8.
BROKEN_RECORD_SHAPES: tuple[tuple[bytes, str], ...] = (
    (b'{"job_id": "j", "project": "SmallPLC", "files": [', "not readable JSON"),
    (b"[]", "not a JSON object"),
    (b"{}", "did not validate"),
    (b"\xff\xfe{}", "not readable JSON"),
)

BROKEN_RECORD_IDS = (
    "truncated-mid-write",
    "json-but-not-an-object",
    "object-but-not-a-record",
    "not-utf-8",
)


@pytest.mark.parametrize(
    ("torn", "fragment"), BROKEN_RECORD_SHAPES, ids=BROKEN_RECORD_IDS
)
def test_routes_a_broken_deploy_record_is_refused_by_name_and_not_by_500(
    token: None, torn: bytes, fragment: str
) -> None:
    """**`P16R-F`**, closing `P16M3-11`, `P16M4-01` and intake C9.

    The record-address test above writes `{not json` -- the one broken shape
    that already drew the declared code. These four answered `500`:
    `read_manifest`'s `read_text` sat above its own `try`, and
    `SitlDeployResult.model_validate(document)` sat outside any `try`.

    Driven from a job ROW and a written file rather than through the
    simulator: the address's refusals are decided before any of staging runs,
    and a live deploy would make this test about something else.
    """
    client = TestClient(app)
    client.headers.update(HEADERS)

    row = job_store.create_job(sitl_route.SITL_DEPLOY_TASK_NAME)
    path = staging.manifest_path(row.id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(torn)
    try:
        response = client.get(f"/sitl/deploy/{row.id}/result")
    finally:
        path.unlink()
        staging.staging_dir(row.id).rmdir()

    assert response.status_code == 404
    body = envelope(response)
    assert body["code"] == "ERR_SITL_DEPLOY_RESULT_UNREADABLE"
    assert fragment in body["message"], body["message"]


# --------------------------------------------------------------------------
# registration (E7)
# --------------------------------------------------------------------------


def test_registration_sitl_deploy_is_a_read_task_beside_the_case_drafter(
    small: GraphStore,
) -> None:
    """E7: on the registry, READ class, with its payload model.

    `P16-E` added the eighth registration (`0142` decision 8), `P16-G`
    the ninth (`0144` decision 8 row 2) and `P16-H` the tenth (`0149`
    decision 8); this pin counts, it does not own the order.

    **Amended at `P16-H`, not weakened: nine to ten.** The telemetry replay
    importer is `READ` like the eight before it, and for the plainest reason
    on the page -- it reaches no controller at all, so `0144` decision 12's
    warning about two runs driving one PLC does not transfer to it. Ten of
    ten registrations are `READ` but for ingest, which remains the only
    `WRITE`. **This one test, and nothing else in this module.**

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
    assert "sitl_deploy" in names
    assert len(names) == 10
    spec = job_executor.registry.get("sitl_deploy")
    assert spec.job_class is JobClass.READ
    assert spec.payload_model is sitl_route.SitlDeployRequest
    assert spec.handler is deploy.sitl_deploy_task
    assert deploy.SITL_DEPLOY_TASK_NAME == "sitl_deploy"


def test_registration_the_route_writes_one_row_carrying_its_task_name(
    small: GraphStore,
    allowlist: Path,
    token: None,
    fast: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """E7: the deploy enters the queue through `submit`, so the row carries a
    `task_name` and the validated payload -- `DEF-63`'s shape inverted."""
    capability = registered(SIM)
    with running() as (_double, port):
        monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", port)
        drive(capability, port, ADSSTATE_STOP)
        with TestClient(app) as client:
            client.headers.update(HEADERS)
            job_id = submit(client, SMALL_PROJECT)
            rows = jobs_rows(job_id)
            assert len(rows) == 1
            assert rows[0]["task_name"] == "sitl_deploy"
            assert rows[0]["type"] == "sitl_deploy"
            assert json.loads(rows[0]["payload_json"]) == {
                "project": SMALL_PROJECT,
                "target_id": "sim-1",
            }
            assert client.portal is not None
            client.portal.call(job_executor.request_cancel, job_id)
            poll_until_terminal(client, job_id)


# --------------------------------------------------------------------------
# hygiene (E8, E10)
# --------------------------------------------------------------------------


def tree_of(path: Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"))


def _is_connection(annotation: ast.expr | None) -> bool:
    """Whether an annotation names the connection type -- bare, as a string,
    or dotted through its module (`ads_client.AdsConnection`), which the
    first form of this pin did not read and which was one of the intake's
    six aliasing bypasses (C34)."""
    if isinstance(annotation, ast.Name):
        return annotation.id == "AdsConnection"
    if isinstance(annotation, ast.Attribute):
        return annotation.attr == "AdsConnection"
    if isinstance(annotation, ast.Constant):
        return isinstance(annotation.value, str) and (
            annotation.value.split(".")[-1] == "AdsConnection"
        )
    return False


def _opens_a_connection(node: ast.AST) -> bool:
    """A call to `open_ads_connection`, spelled bare or through its module."""
    if not isinstance(node, ast.Call):
        return False
    func = node.func
    if isinstance(func, ast.Name):
        return func.id == "open_ads_connection"
    return isinstance(func, ast.Attribute) and func.attr == "open_ads_connection"


#: The one forwarding call the run module makes: `run_in_threadpool(f, *args)`
#: calls `f(*args)` on a worker thread, so the escape check reads it as that
#: call and judges the argument against `f`'s own parameters.
FORWARDER = "run_in_threadpool"


def _connection_names(tree: ast.Module) -> tuple[set[str], int]:
    """Every name that IS a connection in this module, and how many are opened.

    A name qualifies three ways: bound by `with open_ads_connection(...) as x`,
    annotated as the connection type in an assignment, or a parameter so
    annotated. The third is what makes the pin reach the helpers, which is
    where the writes actually happen. `_connection_escapes` is the other
    half: a bound name may be USED only where this pin can follow it.
    """
    bound: set[str] = set()
    opens = 0
    for node in ast.walk(tree):
        if _opens_a_connection(node):
            opens += 1
        if isinstance(node, ast.With | ast.AsyncWith):
            for item in node.items:
                if _opens_a_connection(item.context_expr):
                    assert isinstance(item.optional_vars, ast.Name), ast.dump(node)
                    bound.add(item.optional_vars.id)
        if isinstance(node, ast.AnnAssign) and _is_connection(node.annotation):
            assert isinstance(node.target, ast.Name), ast.dump(node)
            bound.add(node.target.id)
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            arguments = node.args
            for argument in (
                *arguments.posonlyargs,
                *arguments.args,
                *arguments.kwonlyargs,
            ):
                if _is_connection(argument.annotation):
                    bound.add(argument.arg)
    return bound, opens


def _connection_escapes(tree: ast.Module, bound: set[str]) -> list[str]:
    """Every use of a bound name that the allowlist could not follow.

    A connection may appear in exactly two positions: as the receiver of an
    attribute, which the allowlist checks by method name, or as an argument
    handed to a function DEFINED in this module at a parameter annotated as
    the connection type, which makes that parameter a bound name in turn.
    The forwarding call `run_in_threadpool(f, *args)` is read as `f(*args)`.
    Everything else -- an alias, a `getattr`, a tuple or a list holding it, a
    helper taking it unannotated, an attribute or a subscript stash -- is an
    escape, listed with its line (`P16R-B`, closing intake C34, `P16M1-04`:
    the intake's eight-form drill re-run against this helper leaves the
    unmutated module standing and catches the other seven).
    """
    functions = {
        node.name: node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
    }
    parents: dict[ast.AST, ast.AST] = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[child] = parent

    def lands_on_a_connection_parameter(call: ast.Call, name: ast.Name) -> bool:
        func = call.func
        args = list(call.args)
        if isinstance(func, ast.Name) and func.id == FORWARDER and args:
            func, args = args[0], args[1:]
        if not isinstance(func, ast.Name) or func.id not in functions:
            return False
        arguments = functions[func.id].args
        positional = [*arguments.posonlyargs, *arguments.args]
        for index, argument in enumerate(args):
            if argument is name:
                return index < len(positional) and _is_connection(
                    positional[index].annotation
                )
        for keyword in call.keywords:
            if keyword.value is name:
                return any(
                    parameter.arg == keyword.arg and _is_connection(parameter.annotation)
                    for parameter in (*positional, *arguments.kwonlyargs)
                )
        return False

    escapes: list[str] = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)):
            continue
        if node.id not in bound:
            continue
        parent = parents[node]
        if isinstance(parent, ast.Attribute) and parent.value is node:
            continue
        if isinstance(parent, ast.Call) and (
            any(argument is node for argument in parent.args)
            or any(keyword.value is node for keyword in parent.keywords)
        ):
            if isinstance(parent.func, ast.Name) and parent.func.id == "getattr":
                escapes.append(f"line {node.lineno}: getattr on {node.id}")
                continue
            if lands_on_a_connection_parameter(parent, node):
                continue
        escapes.append(f"line {node.lineno}: {node.id} used as {type(parent).__name__}")
    return escapes


def test_hygiene_symbol_info_is_the_only_method_called_on_a_connection() -> None:
    """E8, F7: an ALLOWLIST and not a denylist.

    `read_symbol` and `release_handle` each send a `Write` on their way, and
    `request` and `read_write` can carry anything, so forbidding four
    write-named methods would not hold the no-controller-write claim. What
    holds it is naming the ONE method this package may call -- on every
    name a connection travels under. The first form of this test bound a
    name by `with open_ads_connection(...) as x` alone and read attributes
    on that name alone, so an alias, a `getattr`, a helper taking the
    connection as a parameter or a call spelled through the module was
    invisible to it (the review's `P16M3-15`, intake C34's shape). The
    helpers above are `test_sitl_run.py`'s, applied here in the same commit
    (`P16R-B`); the eight-form drill in that block's evidence runs against
    both copies.
    """
    called: set[str] = set()
    opens = 0
    for module in NEW_MODULES:
        tree = tree_of(module)
        bound, opened = _connection_names(tree)
        opens += opened
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Name)
                and node.value.id in bound
            ):
                called.add(node.attr)
        assert _connection_escapes(tree, bound) == [], module.name
    assert opens == 1, "the deploy package opens exactly one connection"
    assert called == {"symbol_info"}, called


def test_hygiene_only_the_client_opener_and_the_error_names_are_imported() -> None:
    """E8: nothing from `ads_client` but the opener, nothing from `ams` but
    error classes and constants, no alias anywhere -- and no plain `import`
    of a module under the package, which the `ImportFrom` walk below could
    not see (the review's `P16M3-15`): `import backend.app.sitl.ads_client`
    would put `ads_client.open_ads_connection(...)` past the names this pin
    reads."""
    allowed_ams = {
        "ADS_ERR_SYMBOL_NOT_FOUND",
        "ADSSTATE_RUN",
        "AdsClientError",
        "AdsError",
    }
    for module in NEW_MODULES:
        for node in ast.walk(tree_of(module)):
            if isinstance(node, ast.Import):
                for plain in node.names:
                    assert not plain.name.startswith("backend.app.sitl"), (module.name, plain.name)
                continue
            if not isinstance(node, ast.ImportFrom):
                continue
            names = {alias.name for alias in node.names}
            assert all(alias.asname is None for alias in node.names), module.name
            if node.module == "backend.app.sitl.ads_client":
                assert names == {"open_ads_connection"}, names
            if node.module == "backend.app.sitl.ams":
                assert names <= allowed_ams, names


def test_hygiene_no_product_call_passes_the_router_port_seam() -> None:
    """E8: `router_port` is the test seam; nothing in the product passes it."""
    offenders: list[str] = []
    for module in sorted(BACKEND_APP.rglob("*.py")):
        for node in ast.walk(tree_of(module)):
            if not isinstance(node, ast.Call):
                continue
            name = node.func.id if isinstance(node.func, ast.Name) else None
            if name not in ("open_ads_connection", "run_preflight"):
                continue
            for keyword in node.keywords:
                if keyword.arg == "router_port":
                    offenders.append(f"{module.relative_to(REPO_ROOT)}:{node.lineno}")
    assert offenders == [], offenders


def test_hygiene_no_stored_path_is_ever_a_path_component() -> None:
    """E8, `0033` decisions 2.1 and 6: the only names joined are base names,
    the flat form and this module's own constants.

    An ALLOWLIST over the right-hand side of every `/`, which is what makes
    traversal unrepresentable rather than checked. The one arithmetic
    division in the module is named here too, so the pin cannot be satisfied
    by an accident of parsing.
    """
    permitted = {
        "STAGING_DIRNAME",
        "CONTAINERS_DIRNAME",
        "MANIFEST_FILENAME",
        "CHECKLIST_FILENAME",
        "_SECONDS_PER_MINUTE",
        "job_id",
        "name",
    }
    source = STAGING_MODULE.read_text(encoding="utf-8")
    assert "os.path.join" not in source and "os.sep" not in source
    joined: set[str] = set()
    for node in ast.walk(tree_of(STAGING_MODULE)):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            right = node.right
            assert isinstance(right, ast.Name | ast.Attribute), ast.dump(node)
            joined.add(right.id if isinstance(right, ast.Name) else right.attr)
    assert joined <= permitted, joined
    assert "file" not in joined, "a stored path was used as a path component"


def test_hygiene_the_capability_is_named_only_in_an_import_or_an_annotation() -> None:
    """E8, F1: the interlock's own node-granular pin, applied here to the two
    modules this block adds, so a docstring that spells the class name fails
    in this block's own suite as well as in the guard's."""
    token = "AllowlistedTarget"
    for module in NEW_MODULES:
        source = module.read_text(encoding="utf-8")
        tree = ast.parse(source)
        every: set[tuple[int, int]] = set()
        permitted: set[tuple[int, int]] = set()

        def is_token(node: ast.AST) -> bool:
            return (isinstance(node, ast.Name) and node.id == token) or (
                isinstance(node, ast.Constant) and node.value == token
            )

        def permit(node: ast.AST | None, into: set[tuple[int, int]]) -> None:
            if node is None:
                return
            for inner in ast.walk(node):
                if is_token(inner):
                    into.add((inner.lineno, inner.col_offset))

        for node in ast.walk(tree):
            if is_token(node):
                every.add((node.lineno, node.col_offset))
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    if alias.name == token:
                        every.add((alias.lineno, alias.col_offset))
                        assert alias.asname is None, module.name
                        permitted.add((alias.lineno, alias.col_offset))
            elif isinstance(node, ast.AsyncFunctionDef | ast.FunctionDef):
                permit(node.returns, permitted)
                for argument in (
                    node.args.args + node.args.posonlyargs + node.args.kwonlyargs
                ):
                    permit(argument.annotation, permitted)
            elif isinstance(node, ast.AnnAssign):
                permit(node.annotation, permitted)

        assert every - permitted == set(), f"{module.name}: {sorted(every - permitted)}"
        per_line: dict[int, int] = {}
        for lineno, _ in every:
            per_line[lineno] = per_line.get(lineno, 0) + 1
        for number, line in enumerate(source.splitlines(), start=1):
            assert line.count(token) <= per_line.get(number, 0), (
                f"{module.name}:{number}: the capability is named in prose"
            )


def test_hygiene_no_discovery_form_and_no_knob_under_the_two_modules() -> None:
    """E8, F28, F29: the vocabulary is stage, inventory, watch, probe,
    classify -- and no environment name, configuration key or request field
    names the folder, the deadline or the poll."""
    forbidden = (
        "SOCK_DGRAM",
        "48899",
        "AUTOMATIONAI_ADS",
        "AUTOMATIONAI_SITL",
        "0.0.0.0",
        # The two ways a module reads the environment. Spelled with their
        # module so the check does not fire on the word "environment" in a
        # docstring, which is prose and not a knob.
        "os.environ",
        "os.getenv",
    )
    for module in NEW_MODULES:
        source = module.read_text(encoding="utf-8")
        for word in forbidden:
            assert word not in source, f"{module.name}: {word}"
        for node in ast.walk(tree_of(module)):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                assert not node.name.lstrip("_").startswith(
                    ("scan", "discover", "broadcast", "add_route_to_plc")
                ), node.name
    assert deploy.ACTIVATION_DEADLINE_S == 900.0
    assert deploy.ACTIVATION_POLL_S == 2.0


def test_hygiene_every_container_is_read_through_the_one_resolver() -> None:
    """E8, `0030` decision 1: `resolve_readable_source` is where the
    containment check lives, so a container reached any OTHER way is a read
    that never passed it. `read_bytes` is called ONCE in the staging module,
    and on the value that function returned."""
    reads = 0
    resolved: set[str] = set()
    tree = tree_of(STAGING_MODULE)
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Assign)
            and isinstance(node.value, ast.Call)
            and isinstance(node.value.func, ast.Name)
            and node.value.func.id == "resolve_readable_source"
        ):
            for target in node.targets:
                assert isinstance(target, ast.Name), ast.dump(node)
                resolved.add(target.id)
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr in ("read_bytes", "open"):
            reads += 1
            assert isinstance(node.value, ast.Name), ast.dump(node)
            assert node.value.id in resolved, node.value.id
    assert reads == 1, "one read, through the one resolver"
    assert resolved, "nothing is resolved, so the pin is vacuous"


def test_hygiene_the_new_files_are_ascii_and_stored_lf() -> None:
    """E8, F21, `DEF-65`: a test may not assert what a CHECKOUT does to a file.

    The first form of this test counted CR bytes in the WORKING COPY and
    demanded zero. That is a property of the checkout and not of the
    repository: `core.autocrlf` is true on the Windows CI runner, so every
    one of these files arrives there CRLF and the assertion failed on
    `windows-latest` while passing on `ubuntu-latest` and on the authoring
    machine, which is where pre-flight runs. `DEF-65` is exactly that
    shape, met at `P16-D` and met again here -- the brief names it in so
    many words as F21, and this test was written against the warning
    anyway. Recorded in `0139` rather than quietly corrected.

    What IS a repository property is the index, and `git ls-files --eol`
    reports it: `i/lf` is the stored form and is the same answer on every
    machine. ASCII is checkout-independent -- a CR is below 128 either
    way -- so that half is unchanged and still reads the bytes on disk.
    """
    created = (*NEW_MODULES, SELF, SCHEMAS_DIR / "SitlDeployResult.schema.json")
    for path in created:
        raw = path.read_bytes()
        assert not [byte for byte in raw if byte > 127], f"{path.name} is not ASCII"
        assert raw.count(b"\n") > 0
    for text in staging.CHECKLIST_TEMPLATE:
        assert text.isascii(), text

    # DERIVED from the same tuple the ASCII half reads, and then held to
    # the four names in writing. A hand-kept second list was the first
    # form and it was drilled and MISSED: dropping a file from it shrank
    # what the pin checked AND the count it compared against, so the pin
    # went on passing while covering less than it claimed.
    stored = tuple(path.relative_to(REPO_ROOT).as_posix() for path in created)
    assert stored == (
        "backend/app/sitl/staging.py",
        "backend/app/sitl/deploy.py",
        "backend/tests/test_sitl_deploy.py",
        "contracts/schemas/SitlDeployResult.schema.json",
    ), stored

    listing = subprocess.run(
        ["git", "ls-files", "--eol", "--", *stored],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
    )
    assert listing.returncode == 0, listing.stderr
    rows = [row for row in listing.stdout.splitlines() if row.strip()]
    assert len(rows) == len(stored), rows
    for row in rows:
        assert row.split()[0] == "i/lf", row


def test_hygiene_the_two_new_modules_import_in_either_order() -> None:
    """E8: the two modules reference each other, and the module-object form is
    what makes that safe. A `from ... import <name>` in either direction fails
    whenever the OTHER module is imported first, and only one of the two
    orders happens in the running product -- so the failure would stay
    invisible until something imported the staging half on its own.
    """
    for first in ("backend.app.sitl.staging", "backend.app.sitl.deploy"):
        proof = subprocess.run(
            [sys.executable, "-c", f"import {first}"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            env={**os.environ, "PYTHONPATH": str(REPO_ROOT)},
        )
        assert proof.returncode == 0, f"{first} first: {proof.stderr}"


def test_hygiene_the_six_groups_partition_this_module() -> None:
    """E10: every test in this module is in exactly one `-k` group, and no
    group is empty -- which is what makes the exit criteria mean anything."""
    groups = ("staging", "inventory", "watch", "routes", "registration", "hygiene")
    names = [
        node.name
        for node in ast.parse(SELF.read_text(encoding="utf-8")).body
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
    ]
    assert names
    for name in names:
        matched = [group for group in groups if group in name]
        assert len(matched) == 1, f"{name} is in {matched}"
    for group in groups:
        assert [name for name in names if group in name], group
