"""The Production Safety Interlock through the store, the guard and the live
routes (`0132`; block `P16-B`).

Four groups, each the brief's exit criteria select by `-k`:

- ``store`` (E7) -- the third fixed-key file fails CLOSED and accumulates
  nothing: garbage on disk, a duplicated `id` on disk and an unknown key
  inside an entry each read as the empty list, and the empty list refuses
  every write; a completed write leaves no `.tmp` sibling; a list posted,
  read back and posted again is byte-identical on disk.
- ``explicit`` (E8) -- an entry is explicit: every part typed, nothing
  implied, nothing defaulted, nothing silently overwritten. A missing part,
  an out-of-range or non-integer port (strict since `0136` decision 5), a
  malformed AMS Net ID, a `host` outside the IPv4 grammar (`0136` decision
  3), an id outside its pattern, a duplicate id, a duplicate address -- two
  hosts for one AMS identity included -- and an unknown key at either level
  are each a `422` from the live `POST`.
- the guard called directly, with no HTTP in the loop, and the structural
  pins over the tree (E4, E5): three call sites since `P16-D`, one per route
  that reaches a target; the capability's bare token only ever imported or
  annotated outside the unit; no controller auto-discovery anywhere in the
  package, the client and the pre-flight included.
- the live routes (E3) -- the guard's two refusals and, since `P16-D`, the
  pre-flight's first (both write routes pre-flight a registered target
  after the guard, `0136` decision 4; the full write-path table is
  `test_sitl_ads_client.py`'s, against a live double), one code per
  situation, each read from the declared `ErrorEnvelope`; both
  `/config/sitl` operations `401` without the token.

`AUTOMATIONAI_DATA_DIR` is redirected PER TEST, exactly as
`test_config_route.py`'s `data_dir` fixture does. That shape is proven; a
session-wide redirect is what latches `JobStore` and breaks later modules.
`test_sitl_route.py` keeps the session-wide directory and therefore always
sees the EMPTY allowlist -- its assertions did not change when the guard
arrived, which is `0130` decision 3's promise verified mechanically.
"""

import ast
import dataclasses
import inspect
import json
import re
import socket
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path
from typing import Any

import jsonschema
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from backend.app.errors import ERR_REQUEST_VALIDATION, APIException
from backend.app.jobs import JobStore
from backend.app.main import app
from backend.app.routes import sitl as sitl_route
from backend.app.routes.sitl import (
    ERR_SITL_TARGET_NOT_RUNNING,
    ERR_SITL_TARGET_UNREACHABLE,
)
from backend.app.sitl import ads_client
from backend.app.sitl.interlock import (
    EMPTY_SITL_CONFIG,
    ERR_SITL_NO_TARGET_REGISTERED,
    ERR_SITL_TARGET_NOT_REGISTERED,
    SITL_CONFIG_FILENAME,
    AdsTarget,
    AllowlistedTarget,
    SitlConfigFile,
    SitlConfigRequest,
    read_sitl_config,
    require_simulation_target,
    write_sitl_config,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_APP = REPO_ROOT / "backend" / "app"
SITL_PACKAGE = BACKEND_APP / "sitl"
UNIT = SITL_PACKAGE / "interlock.py"
ROUTE_MODULE = BACKEND_APP / "routes" / "sitl.py"
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
ERROR_ENVELOPE_SCHEMA = json.loads(
    (SCHEMAS_DIR / "ErrorEnvelope.schema.json").read_text(encoding="utf-8")
)

CONFIG_PATH = "/config/sitl"
DEPLOY_PATH = "/sitl/deploy"
RUN_PATH = "/sitl/run"

#: The canonical example `0132` decision 2 names, and a second target at a
#: different address, so the address-uniqueness check has two of everything.
#: Both carry the `host` `0136` decision 3 added: the AMS router's address,
#: loopback for the local runtime or the double, the controller's own
#: address for a bench PLC reached without a local router.
SIM: dict[str, Any] = {
    "transport": "ads",
    "id": "sim-1",
    "ams_net_id": "127.0.0.1.1.1",
    "port": 851,
    "host": "127.0.0.1",
}
BENCH: dict[str, Any] = {
    "transport": "ads",
    "id": "bench-plc",
    "ams_net_id": "192.168.10.20.1.1",
    "port": 851,
    "host": "192.168.10.20",
}

DEPLOY_BODY: dict[str, Any] = {"project": "PlantLine", "target_id": "sim-1"}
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


@pytest.fixture()
def data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """An isolated data directory -- `test_config_route.py`'s proven shape."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    yield tmp_path


@pytest.fixture()
def client(data_dir: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    """An authenticated client against the isolated data directory."""
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    test_client = TestClient(app)
    test_client.headers.update({"Authorization": "Bearer test-token"})
    yield test_client


def _envelope(response: Any) -> dict[str, Any]:
    """The body, asserted to be the declared `ErrorEnvelope`."""
    body: dict[str, Any] = response.json()
    jsonschema.validate(instance=body, schema=ERROR_ENVELOPE_SCHEMA)
    assert body["correlation_id"]
    return body


def _refusal(client: TestClient, path: str, body: dict[str, Any]) -> dict[str, Any]:
    """Drive one write route and return its `400` envelope."""
    answered = client.post(path, json=body)
    assert answered.status_code == 400, (path, answered.json())
    return _envelope(answered)


def _with(body: dict[str, Any], target_id: str) -> dict[str, Any]:
    return {**body, "target_id": target_id}


def _write_targets(client: TestClient, targets: list[dict[str, Any]]) -> dict[str, Any]:
    answered = client.post(CONFIG_PATH, json={"targets": targets})
    assert answered.status_code == 200, answered.json()
    view: dict[str, Any] = answered.json()
    return view


def _stored(data_dir: Path) -> Path:
    return data_dir / SITL_CONFIG_FILENAME


def _closed_port() -> int:
    """A loopback port nothing listens on. Since `P16-D` a registered target
    is pre-flighted at `host:ROUTER_TCP_PORT` before the write route
    refuses; pointing the constant here makes the connect step fail at once
    and keeps this module independent of whatever this machine has on
    48898."""
    with closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


# --------------------------------------------------------------------------
# E7 -- the store: a third fixed-key file, read fail-closed
# --------------------------------------------------------------------------


def test_store_is_a_third_fixed_key_file_that_overwrites_itself(data_dir: Path) -> None:
    """0087 decision 7's bound, 0132 decision 3: two writes leave ONE file."""
    write_sitl_config(SitlConfigFile(targets=(AdsTarget(**SIM),)))
    write_sitl_config(SitlConfigFile(targets=(AdsTarget(**BENCH),)))

    files = sorted(p.name for p in data_dir.iterdir() if p.is_file())
    assert files == [SITL_CONFIG_FILENAME]
    assert [t.id for t in read_sitl_config().targets] == ["bench-plc"]


def test_store_write_is_atomic_and_leaves_no_temporary_behind(data_dir: Path) -> None:
    """The one atomic write, reused: no `.tmp` sibling survives a completed write."""
    write_sitl_config(SitlConfigFile(targets=(AdsTarget(**SIM),)))

    assert not (data_dir / (SITL_CONFIG_FILENAME + ".tmp")).exists()
    stored = json.loads(_stored(data_dir).read_text(encoding="utf-8"))
    assert stored == {"targets": [SIM]}
    # The entry's keys land in the model's order, which is what makes the
    # round trip below byte-identical rather than merely equal. `host` was
    # appended at `P16-D`, not reordered (`0136` decision 3).
    assert list(stored["targets"][0]) == ["transport", "id", "ams_net_id", "port", "host"]


def test_store_absent_reads_as_the_empty_list_which_is_default_deny(
    client: TestClient, data_dir: Path
) -> None:
    """The fresh-install state: no file, no target, every write refused."""
    assert not _stored(data_dir).exists()
    assert read_sitl_config() == EMPTY_SITL_CONFIG
    assert read_sitl_config().targets == ()

    assert _refusal(client, DEPLOY_PATH, DEPLOY_BODY)["code"] == ERR_SITL_NO_TARGET_REGISTERED
    assert _refusal(client, RUN_PATH, RUN_BODY)["code"] == ERR_SITL_NO_TARGET_REGISTERED


@pytest.mark.parametrize(
    "contents",
    [
        "{ not json at all",
        "[]",
        '"a string"',
        '{"targets": "not-a-list"}',
        '{"targets": [{"transport": "ads"}]}',
        '{"targets": [{"transport": "ads", "id": "sim-1", "ams_net_id": "127.0.0.1.1.1"}]}',
        '{"targets": [{"transport": "opcua", "id": "x", "ams_net_id": "127.0.0.1.1.1", "port": 851}]}',
        '{"targets": [{"transport": "ads", "id": "sim-1", "ams_net_id": "127.0.0.1.1.1", "port": 851}]}',
        '{"targets": [{"transport": "ads", "id": "sim-1", "ams_net_id": "127.0.0.1.1.1", "port": "851", "host": "127.0.0.1"}]}',
    ],
)
def test_store_garbage_reads_as_empty_and_both_write_routes_refuse(
    client: TestClient, data_dir: Path, contents: str
) -> None:
    """0132 decision 3: fail-closed is the read's ONLY failure mode.

    For the two sibling files a corrupt read is a forgiveness; for an
    allowlist it is default-deny. Nothing is deleted on a bad read -- the
    next `POST` overwrites it -- and no exception reaches the route.

    The last two cases are `P16-D`'s: a list saved before `host` existed
    reads as EMPTY until it is posted again with hosts (`0136`'s stated
    consequence -- the correct direction for a safety list, and stated
    rather than softened), and a numeric-string port on disk reads as empty
    now that the field is strict (`0136` decision 5).
    """
    _stored(data_dir).write_text(contents, encoding="utf-8")

    assert read_sitl_config() == EMPTY_SITL_CONFIG
    assert _refusal(client, DEPLOY_PATH, DEPLOY_BODY)["code"] == ERR_SITL_NO_TARGET_REGISTERED
    assert _refusal(client, RUN_PATH, RUN_BODY)["code"] == ERR_SITL_NO_TARGET_REGISTERED
    assert _stored(data_dir).exists(), "a bad read must not delete the file"
    assert client.get(CONFIG_PATH).json() == {"targets": []}


@pytest.mark.parametrize(
    "targets",
    [
        [SIM, {**SIM, "ams_net_id": "5.44.87.223.1.1"}],
        [SIM, {**SIM, "id": "sim-2"}],
    ],
    ids=["duplicate-id-on-disk", "duplicate-address-on-disk"],
)
def test_store_duplicate_on_disk_reads_as_empty_not_first_wins(
    client: TestClient, data_dir: Path, targets: list[dict[str, Any]]
) -> None:
    """0132 decisions 2 and 3: a duplicate that reached the disk by any route
    but the `POST` is a validation failure, and a validation failure reads as
    the empty list. Not first-wins, not last-wins, not a fourth guard
    outcome: both write routes answer the EMPTY-list code, even for the id
    that appears twice.
    """
    _stored(data_dir).write_text(json.dumps({"targets": targets}), encoding="utf-8")

    assert read_sitl_config() == EMPTY_SITL_CONFIG
    assert _refusal(client, DEPLOY_PATH, DEPLOY_BODY)["code"] == ERR_SITL_NO_TARGET_REGISTERED
    assert _refusal(client, RUN_PATH, RUN_BODY)["code"] == ERR_SITL_NO_TARGET_REGISTERED


def test_store_is_lenient_at_the_top_level_and_strict_per_entry(
    data_dir: Path,
) -> None:
    """0090 decision 4's read-versus-write distinction, with the asymmetry
    `0132` decision 2 fixes: an unknown key BESIDE the list is a newer
    build's key and is ignored; an unknown key INSIDE an entry is an entry
    the guard must not honour, and the whole file reads as empty.
    """
    _stored(data_dir).write_text(
        json.dumps({"targets": [SIM], "a_future_key": 1}), encoding="utf-8"
    )
    assert [t.id for t in read_sitl_config().targets] == ["sim-1"]

    _stored(data_dir).write_text(
        json.dumps({"targets": [{**SIM, "note": "a future per-entry key"}]}),
        encoding="utf-8",
    )
    assert read_sitl_config() == EMPTY_SITL_CONFIG


def test_store_round_trip_is_byte_identical_on_disk(client: TestClient, data_dir: Path) -> None:
    """A list posted, read back through `GET`, and posted again lands as the same bytes."""
    _write_targets(client, [SIM, BENCH])
    first = _stored(data_dir).read_bytes()

    read_back = client.get(CONFIG_PATH).json()
    assert read_back == {"targets": [SIM, BENCH]}
    _write_targets(client, read_back["targets"])
    second = _stored(data_dir).read_bytes()

    assert first == second
    assert first.endswith(b"\n")


# --------------------------------------------------------------------------
# E8 -- an entry is explicit
# --------------------------------------------------------------------------


def test_explicit_entry_posts_whole_and_reads_back_whole(client: TestClient) -> None:
    """The baseline the refusals below are measured against."""
    assert _write_targets(client, [SIM]) == {"targets": [SIM]}
    assert client.get(CONFIG_PATH).json() == {"targets": [SIM]}
    assert _write_targets(client, []) == {"targets": []}


def test_explicit_nothing_is_defaulted() -> None:
    """0132 decision 2: every part typed. Pinned on the MODEL, so a default
    added to any field fails here before any body is posted."""
    for name, field in AdsTarget.model_fields.items():
        assert field.is_required(), f"AdsTarget.{name} has a default; nothing may be implied"
    assert list(AdsTarget.model_fields) == ["transport", "id", "ams_net_id", "port", "host"]
    assert SitlConfigRequest.model_fields["targets"].is_required()


@pytest.mark.parametrize("missing", ["transport", "id", "ams_net_id", "port", "host"])
def test_explicit_missing_part_is_refused(client: TestClient, missing: str) -> None:
    """A request missing any part of the address is a `422`, port included."""
    entry = {k: v for k, v in SIM.items() if k != missing}
    refused = client.post(CONFIG_PATH, json={"targets": [entry]})
    assert refused.status_code == 422, missing
    assert _envelope(refused)["code"] == ERR_REQUEST_VALIDATION
    assert client.get(CONFIG_PATH).json() == {"targets": []}, "nothing was written"


@pytest.mark.parametrize(
    "port", [0, 65536, -1, 851.5, "eight-five-one", "", None, [851], {"port": 851}]
)
def test_explicit_port_out_of_range_or_non_numeric_is_refused(
    client: TestClient, port: Any
) -> None:
    """1 to 65535: out of range, a fraction, a non-numeric or empty string,
    null, a list and an object are each a `422`. The three forms lax mode
    used to read as an integer are pinned by name in the test below as
    refusals, since `0136` decision 5 made the field strict."""
    refused = client.post(CONFIG_PATH, json={"targets": [{**SIM, "port": port}]})
    assert refused.status_code == 422, port
    assert _envelope(refused)["code"] == ERR_REQUEST_VALIDATION


@pytest.mark.parametrize(
    "sent",
    ["851", 851.0, True, False],
    ids=["numeric-string", "integral-float", "json-true", "json-false"],
)
def test_explicit_port_is_strict_so_a_numeric_string_a_float_and_a_boolean_are_each_refused(
    client: TestClient, data_dir: Path, sent: Any
) -> None:
    """`0136` decision 5, closing the question `0133` left open. `0132` had
    fixed `port` as an integer without `strict`, the siblings' lax
    convention, so Pydantic read `"851"` and `851.0` as the integer and JSON
    `true` as `1` -- the one coercion no engineer means. `0133` pinned those
    three acceptances by name so that the record adding `strict` would fail
    a test rather than a memory; this is that record's test, re-aimed: the
    same three forms are now each a `422`, `false` with them (refused by
    type now, not merely by `ge=1` catching the `0` it became), and nothing
    is written. An integer still round-trips as an integer.
    """
    refused = client.post(CONFIG_PATH, json={"targets": [{**SIM, "port": sent}]})
    assert refused.status_code == 422, repr(sent)
    assert _envelope(refused)["code"] == ERR_REQUEST_VALIDATION
    assert not _stored(data_dir).exists(), "nothing was written"

    view = _write_targets(client, [SIM])
    on_disk = json.loads(_stored(data_dir).read_text(encoding="utf-8"))["targets"][0]["port"]
    assert view["targets"][0]["port"] == on_disk == 851
    assert isinstance(on_disk, int) and not isinstance(on_disk, bool)


@pytest.mark.parametrize("port", [1, 65535])
def test_explicit_port_bounds_are_inclusive(client: TestClient, port: int) -> None:
    assert _write_targets(client, [{**SIM, "port": port}])["targets"][0]["port"] == port


@pytest.mark.parametrize(
    "ams_net_id",
    [
        "127.0.0.1",
        "127.0.0.1.1",
        "127.0.0.1.1.1.1",
        "256.0.0.1.1.1",
        "127.0.0.1.1.-1",
        "a.b.c.d.e.f",
        "",
        "01.0.0.1.1.1",
        "127.0.0.1.1.1 ",
        " 127.0.0.1.1.1",
        "127.0.0.1.1.1\n",
        "127,0,0,1,1,1",
        "127.0.0.1.1.1000",
    ],
)
def test_explicit_ams_net_id_grammar_is_validated_not_merely_typed(
    client: TestClient, ams_net_id: str
) -> None:
    """Six dot-separated decimal octets, each 0-255, one spelling per address."""
    refused = client.post(CONFIG_PATH, json={"targets": [{**SIM, "ams_net_id": ams_net_id}]})
    assert refused.status_code == 422, repr(ams_net_id)
    assert _envelope(refused)["code"] == ERR_REQUEST_VALIDATION


@pytest.mark.parametrize(
    "ams_net_id", ["0.0.0.0.0.0", "255.255.255.255.255.255", "5.44.87.223.1.1", "127.0.0.1.1.1"]
)
def test_explicit_ams_net_id_canonical_forms_are_accepted(
    client: TestClient, ams_net_id: str
) -> None:
    view = _write_targets(client, [{**SIM, "ams_net_id": ams_net_id}])
    assert view["targets"][0]["ams_net_id"] == ams_net_id


@pytest.mark.parametrize(
    "host",
    [
        "127.0.0.01",
        "1.2.3",
        "1.2.3.4.5",
        "127.0.0.1.1.1",
        "localhost",
        "plc.example.test",
        "",
        "127.0.0.1\n",
        " 127.0.0.1",
        "127.0.0.1 ",
        "256.0.0.1",
        "127.0.0.-1",
        "127,0,0,1",
        "::1",
        "0x7f.0.0.1",
    ],
)
def test_explicit_host_outside_the_ipv4_grammar_is_refused(client: TestClient, host: str) -> None:
    """`0136` decision 3: an IPv4 literal in the Net ID's own canonical
    octet grammar -- one spelling per address, no host name, no IPv6, no
    DNS -- so nothing can resolve elsewhere tomorrow and no lookup can hang
    the pre-flight. Validated by the model; the schema declares `string`."""
    refused = client.post(CONFIG_PATH, json={"targets": [{**SIM, "host": host}]})
    assert refused.status_code == 422, repr(host)
    assert _envelope(refused)["code"] == ERR_REQUEST_VALIDATION
    assert client.get(CONFIG_PATH).json() == {"targets": []}, "nothing was written"


@pytest.mark.parametrize("host", ["127.0.0.1", "192.168.10.20", "10.0.0.1", "255.255.255.255"])
def test_explicit_host_canonical_ipv4_forms_are_accepted(client: TestClient, host: str) -> None:
    view = _write_targets(client, [{**SIM, "host": host}])
    assert view["targets"][0]["host"] == host


def test_explicit_two_hosts_for_one_identity_is_refused_and_the_key_is_unchanged(
    client: TestClient,
) -> None:
    """`host` is how a target is REACHED, not what it is (`0136` decision
    3): two entries naming one AMS identity through two routers are still
    one controller and a `422`, so the uniqueness key stayed
    `(transport, ams_net_id, port)` and `id`; a different port with a
    different host is a different address, as before."""
    _write_targets(client, [SIM])
    refused = client.post(
        CONFIG_PATH, json={"targets": [SIM, {**SIM, "id": "sim-2", "host": "10.0.0.5"}]}
    )
    assert refused.status_code == 422
    assert _envelope(refused)["code"] == ERR_REQUEST_VALIDATION
    assert client.get(CONFIG_PATH).json() == {"targets": [SIM]}

    two = _write_targets(client, [SIM, {**SIM, "id": "sim-2", "port": 852, "host": "10.0.0.5"}])
    assert len(two["targets"]) == 2


@pytest.mark.parametrize(
    "target_id", ["", "-leading-dash", "has space", "x" * 65, "ünicode", "sim/1", "sim-1\n"]
)
def test_explicit_id_outside_its_pattern_is_refused(client: TestClient, target_id: str) -> None:
    refused = client.post(CONFIG_PATH, json={"targets": [{**SIM, "id": target_id}]})
    assert refused.status_code == 422, repr(target_id)


@pytest.mark.parametrize("target_id", ["A", "a.b-c_d", "x" * 64, "7"])
def test_explicit_id_inside_its_pattern_is_accepted(client: TestClient, target_id: str) -> None:
    assert _write_targets(client, [{**SIM, "id": target_id}])["targets"][0]["id"] == target_id


def test_explicit_duplicate_id_is_refused_never_overwritten(client: TestClient) -> None:
    """0132 decision 2: within one list `id` is unique; a duplicate is a `422`
    at the moment it is posted, and the list on disk is untouched."""
    _write_targets(client, [SIM])

    refused = client.post(
        CONFIG_PATH, json={"targets": [SIM, {**SIM, "ams_net_id": "5.44.87.223.1.1"}]}
    )
    assert refused.status_code == 422
    assert _envelope(refused)["code"] == ERR_REQUEST_VALIDATION
    assert client.get(CONFIG_PATH).json() == {"targets": [SIM]}


def test_explicit_duplicate_address_is_refused_never_overwritten(client: TestClient) -> None:
    """`(transport, ams_net_id, port)` is unique too: two names for one PLC
    is a `422`, so the list never holds one controller twice."""
    _write_targets(client, [SIM])

    refused = client.post(CONFIG_PATH, json={"targets": [SIM, {**SIM, "id": "sim-2"}]})
    assert refused.status_code == 422
    assert client.get(CONFIG_PATH).json() == {"targets": [SIM]}

    # Comparison is exact: a different port IS a different address.
    assert len(_write_targets(client, [SIM, {**SIM, "id": "sim-2", "port": 852}])["targets"]) == 2


@pytest.mark.parametrize(
    "body",
    [
        {"targets": [SIM], "enabled": True},
        {"targets": [{**SIM, "enabled": True}]},
        {"targets": [{**SIM, "description": "the bench"}]},
        {"targets": [{**SIM, "simulation": True}]},
        {"targets": [{**SIM, "transport": "opcua"}]},
        {"targets": [{**SIM, "transport": "ADS"}]},
        {"targets": SIM},
        {},
        [SIM],
    ],
)
def test_explicit_unknown_key_at_either_level_is_refused(
    client: TestClient, body: Any
) -> None:
    """`additionalProperties: false` at both levels, and the transport seam
    admits exactly its one member today -- `enabled`, `description` and a
    `simulation` acknowledgement are each an ADDITION a later record may
    make, and none exists (0132 decision 2)."""
    refused = client.post(CONFIG_PATH, json=body)
    assert refused.status_code == 422, body
    assert _envelope(refused)["code"] == ERR_REQUEST_VALIDATION


# --------------------------------------------------------------------------
# E4, E5 -- the guard called directly, and the structural pins over the tree
# --------------------------------------------------------------------------


def test_the_guard_refuses_and_allows_identically_with_no_http_in_the_loop(
    data_dir: Path,
) -> None:
    """Blueprint section 10: enforced in the service layer. The three
    outcomes of `0132` decision 4's table, read from the function itself."""
    with pytest.raises(APIException) as empty:
        require_simulation_target("sim-1")
    assert empty.value.code == ERR_SITL_NO_TARGET_REGISTERED
    assert empty.value.status_code == 400
    assert empty.value.detail is None

    write_sitl_config(SitlConfigFile(targets=(AdsTarget(**SIM), AdsTarget(**BENCH))))

    with pytest.raises(APIException) as unknown:
        require_simulation_target("nope")
    assert unknown.value.code == ERR_SITL_TARGET_NOT_REGISTERED
    assert unknown.value.status_code == 400
    assert "'nope'" in unknown.value.message

    allowed = require_simulation_target("bench-plc")
    assert isinstance(allowed, AllowlistedTarget)
    assert allowed.entry == AdsTarget(**BENCH)
    assert allowed.entry.port == 851
    assert allowed.entry.host == "192.168.10.20"


def test_the_guard_has_no_http_in_its_signature() -> None:
    """A plain function of one string: the routes call it, a worker calls it
    again at lease time (0132 standing obligation 3), and nothing about a
    request is needed to ask it."""
    signature = inspect.signature(require_simulation_target)
    assert list(signature.parameters) == ["target_id"]
    assert signature.parameters["target_id"].annotation is str
    assert signature.return_annotation is AllowlistedTarget


def test_the_guard_reads_the_file_on_every_call_never_at_import(data_dir: Path) -> None:
    """A list change takes effect on the next write with no restart."""
    write_sitl_config(SitlConfigFile(targets=(AdsTarget(**SIM),)))
    assert require_simulation_target("sim-1").entry.id == "sim-1"

    write_sitl_config(SitlConfigFile(targets=()))
    with pytest.raises(APIException) as emptied:
        require_simulation_target("sim-1")
    assert emptied.value.code == ERR_SITL_NO_TARGET_REGISTERED

    _stored(data_dir).write_text("{ garbage", encoding="utf-8")
    with pytest.raises(APIException) as corrupt:
        require_simulation_target("sim-1")
    assert corrupt.value.code == ERR_SITL_NO_TARGET_REGISTERED


def test_the_capability_is_a_frozen_slotted_dataclass_and_not_a_model(
    data_dir: Path,
) -> None:
    """0132 decision 4: a capability, not a lookup result. No Pydantic
    minting API, no mutable field, no `__dict__` to poke."""
    write_sitl_config(SitlConfigFile(targets=(AdsTarget(**SIM),)))
    allowed = require_simulation_target("sim-1")

    assert dataclasses.is_dataclass(AllowlistedTarget)
    assert [f.name for f in dataclasses.fields(AllowlistedTarget)] == ["entry"]
    assert getattr(AllowlistedTarget, "__slots__", None) == ("entry",)
    assert not hasattr(allowed, "__dict__")
    for minting_path in ("model_validate", "model_construct", "model_copy"):
        assert not hasattr(AllowlistedTarget, minting_path), minting_path
    # `setattr` rather than an assignment: the assignment is what mypy
    # refuses on a frozen dataclass, and this block's diff may carry no
    # checker-suppression comment (E11). Frozen is proven by the refusal.
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(allowed, "entry", AdsTarget(**BENCH))


def test_the_transport_seam_is_a_union_of_one_on_the_model(data_dir: Path) -> None:
    """0128 decision 1, 0132 decision 2: the discriminator is on every entry
    from the first commit. The generated FILES are pinned in
    `test_envelope_freeze.py`; this is the same fact read from the model."""
    items = SitlConfigRequest.model_json_schema()["properties"]["targets"]["items"]
    assert len(items["oneOf"]) == 1, "5.0.0's OPC-UA record amends this to two"
    assert items["discriminator"]["propertyName"] == "transport"

    with pytest.raises(ValidationError):
        SitlConfigFile.model_validate({"targets": [{**SIM, "transport": "opcua"}]})


def _calls_to(tree: ast.AST, name: str) -> list[ast.Call]:
    return [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == name
    ]


def test_the_guard_is_wired_at_exactly_three_call_sites_one_per_route_that_reaches_a_target() -> None:
    """0128 decision 2's insistence, made a fact the suite checks: the call
    site ships with the check. Counted twice -- textually, the form the
    brief's E4 proof greps, and by AST, so a call moved into a helper that
    one route forgot to use fails here by name.

    **Amended at `P16-D` from two to three, not weakened** (`0136` decision
    4): `POST /sitl/preflight` reaches a target too -- read-only, but over
    the network -- so it calls the guard before it pre-flights anything,
    and this pin fired naming it before the count moved.
    """
    source = ROUTE_MODULE.read_text(encoding="utf-8")
    assert source.count("require_simulation_target(") == 3

    tree = ast.parse(source)
    enclosing: dict[str, int] = {}
    for function in ast.walk(tree):
        if isinstance(function, ast.AsyncFunctionDef | ast.FunctionDef):
            enclosing[function.name] = len(_calls_to(function, "require_simulation_target"))
    assert {name: n for name, n in enclosing.items() if n} == {
        "preflight_sitl": 1,
        "deploy_sitl": 1,
        "run_sitl": 1,
    }


TOKEN = "AllowlistedTarget"
TOKEN_RE = re.compile(r"\bAllowlistedTarget\b")
Position = tuple[int, int]


def _token_positions(tree: ast.AST) -> tuple[set[Position], set[Position]]:
    """Every AST node that IS the token, and the subset in a permitted position.

    NODE granularity, not line granularity. The first form of this pin
    permitted whole LINES, so a forged construction sharing a line with a
    permitted annotation -- `t: AllowlistedTarget = AllowlistedTarget(...)`,
    the very shape both call sites use -- passed with zero offences; the
    read-only review found it (`P16-B`, `0133`). A permitted node is a
    `Name` (or a quoted forward reference) inside a function argument,
    return or `AnnAssign` annotation, or an unaliased `ImportFrom` alias;
    every other node that is the token is an offence, whatever shares its
    line.
    """
    every: set[Position] = set()
    permitted: set[Position] = set()

    def is_token(node: ast.AST) -> bool:
        return (isinstance(node, ast.Name) and node.id == TOKEN) or (
            isinstance(node, ast.Constant) and node.value == TOKEN
        )

    def permit(node: ast.AST | None) -> None:
        if node is None:
            return
        for inner in ast.walk(node):
            if is_token(inner):
                permitted.add((inner.lineno, inner.col_offset))

    for node in ast.walk(tree):
        if is_token(node):
            every.add((node.lineno, node.col_offset))
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name == TOKEN:
                    every.add((alias.lineno, alias.col_offset))
                    if alias.asname is None:
                        permitted.add((alias.lineno, alias.col_offset))
        elif isinstance(node, ast.AsyncFunctionDef | ast.FunctionDef):
            permit(node.returns)
            for arg in node.args.args + node.args.posonlyargs + node.args.kwonlyargs:
                permit(arg.annotation)
            if node.args.vararg is not None:
                permit(node.args.vararg.annotation)
            if node.args.kwarg is not None:
                permit(node.args.kwarg.annotation)
        elif isinstance(node, ast.AnnAssign):
            permit(node.annotation)
    return every, permitted


def _offending_occurrences(source: str) -> list[str]:
    """Every occurrence of the token that is not an import or an annotation.

    Two passes: every token NODE outside a permitted position (an alias, a
    subclass base, a call, a bare name, a string literal outside an
    annotation), and every TEXTUAL occurrence with no node behind it at all
    -- a comment or a docstring -- found by counting the token per line
    against the nodes on that line.
    """
    tree = ast.parse(source)
    every, permitted = _token_positions(tree)
    lines = source.splitlines()
    nodes_per_line: dict[int, int] = {}
    for lineno, _ in every:
        nodes_per_line[lineno] = nodes_per_line.get(lineno, 0) + 1

    offending = [
        f"{lineno}:{col}: {lines[lineno - 1].strip()}" for lineno, col in sorted(every - permitted)
    ]
    for number, line in enumerate(lines, start=1):
        if len(TOKEN_RE.findall(line)) > nodes_per_line.get(number, 0):
            offending.append(f"{number}:text: {line.strip()}")
    return offending


def test_the_capability_token_is_only_ever_imported_or_annotated_outside_the_unit() -> None:
    """0132 decision 4's pin over the BARE token: every occurrence of
    `AllowlistedTarget` under `backend/app/` outside `sitl/interlock.py` is
    an unaliased import or a type annotation, and anything else -- an alias,
    a subclass, a call, a bare name, a string, a mention in a comment or
    docstring, whatever else shares its line -- fails here by node.
    A tripwire, not a proof: `dataclasses.replace` on a legitimately obtained
    capability names no token, a name assembled at runtime names none
    either, and the review is the second control.
    """
    offending: list[str] = []
    seen_permitted = 0
    for module in sorted(BACKEND_APP.rglob("*.py")):
        if module == UNIT:
            continue
        source = module.read_text(encoding="utf-8")
        if not TOKEN_RE.search(source):
            continue
        _, permitted = _token_positions(ast.parse(source))
        seen_permitted += len(permitted)
        offending.extend(
            f"{module.relative_to(REPO_ROOT)}:{found}" for found in _offending_occurrences(source)
        )

    assert offending == [], "\n".join(offending)
    assert seen_permitted >= 3, "the pin is vacuous: the route module neither imports nor annotates"


_IMPORT = "from backend.app.sitl.interlock import AllowlistedTarget\n"


@pytest.mark.parametrize(
    ("source", "offends"),
    [
        (_IMPORT + "def f(t: AllowlistedTarget) -> AllowlistedTarget:\n    return t\n", False),
        (
            "from backend.app.sitl.interlock import (\n    AllowlistedTarget,\n)\n"
            "x: AllowlistedTarget\n",
            False,
        ),
        ("def f(t: 'AllowlistedTarget') -> 'AllowlistedTarget':\n    return t\n", False),
        (_IMPORT + "t: AllowlistedTarget = AllowlistedTarget(entry=None)\n", True),
        (_IMPORT + "def f() -> AllowlistedTarget: return AllowlistedTarget(entry=None)\n", True),
        (
            _IMPORT + "def f(x: AllowlistedTarget = AllowlistedTarget(entry=None)) -> None: pass\n",
            True,
        ),
        ("from backend.app.sitl.interlock import AllowlistedTarget as Cap\n", True),
        (_IMPORT + "_Cap = AllowlistedTarget\n", True),
        (_IMPORT + "class Sub(AllowlistedTarget):\n    pass\n", True),
        (_IMPORT + "mint = lambda e: AllowlistedTarget(entry=e)\n", True),
        ("# an AllowlistedTarget is minted elsewhere\n", True),
        ('"""Takes an AllowlistedTarget."""\n', True),
        ("name = 'AllowlistedTarget'\n", True),
    ],
    ids=[
        "annotations-only",
        "parenthesised-import",
        "quoted-forward-reference",
        "same-line-mint",
        "one-line-def-mint",
        "default-value-mint",
        "aliased-import",
        "alias-assignment",
        "subclass",
        "lambda-call",
        "comment",
        "docstring",
        "string-literal",
    ],
)
def test_the_token_pin_classifies_by_node_and_not_by_line(source: str, offends: bool) -> None:
    """The pin's own capability, pinned: each permitted form passes and each
    forbidden form -- the same-line mint the review found included -- fails.
    """
    assert bool(_offending_occurrences(source)) is offends, _offending_occurrences(source)


def test_no_controller_auto_discovery_anywhere_in_the_package() -> None:
    """0128 decision 2, 0132 decision 4: the absence IS the requirement. One
    alternation over CODE-SHAPED forms -- the token, an optional suffix, an
    opening parenthesis -- so the unit's own prose about the absence cannot
    match its own criterion; and `/config/sitl` declares `get` and `post`
    and nothing else."""
    discovery = re.compile(r"(add_route_to_plc|broadcast|discover|scan)[a-z_]*\(")
    hits = [
        f"{module.relative_to(REPO_ROOT)}:{number}"
        for module in sorted(SITL_PACKAGE.rglob("*.py"))
        for number, line in enumerate(module.read_text(encoding="utf-8").splitlines(), 1)
        if discovery.search(line)
    ]
    assert hits == []

    contract = json.loads((REPO_ROOT / "contracts" / "openapi.json").read_text(encoding="utf-8"))
    assert list(contract["paths"][CONFIG_PATH]) == ["get", "post"]


# --------------------------------------------------------------------------
# E3 -- the live routes: three refusals, one code per situation
# --------------------------------------------------------------------------


def test_both_config_sitl_operations_are_behind_the_token(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`main.py` is forbidden to this block; the router it mounts under the
    token check is the one these two operations joined, and
    `test_auth_surface.py` enumerates the whole surface. This is the same
    fact read from the two live operations."""
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    anonymous = TestClient(app)
    assert anonymous.get(CONFIG_PATH).status_code == 401
    assert anonymous.post(CONFIG_PATH, json={"targets": []}).status_code == 401


def test_live_routes_refuse_one_code_per_situation_the_guards_two_then_the_pre_flights_first(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0132 decisions 4 and 5, driven end to end: register through `POST
    /config/sitl`, then drive both write routes with a known id, an unknown
    id, and an emptied list, reading each code from the `ErrorEnvelope`.

    The codes are pinned as LITERALS first. Compared only through the
    constants, a constant quietly given another's value passed this test
    while only the census and the orphaned-sentence pins fired (`P16-B`'s
    drill, M17); pinned as literals, one code per situation is what the
    wire carries and not what the module happens to call it.

    **Amended at `P16-D` (`0136` decision 4).** The third refusal `P16-B`
    coined is retired: a known id now passes the guard and is PRE-FLIGHTED,
    and the first of the pre-flight's three refusals -- the target could
    not be reached, the report in `detail` -- is what a registered target
    with nothing listening draws. The router port is pointed at a closed
    loopback port so that outcome does not depend on this machine; the
    other two pre-flight refusals need a live double and are pinned in
    `test_sitl_ads_client.py`. Five literals now, in the order the write
    path refuses.

    **Amended again at `P16-F` (`0138` decision 4), not weakened.** The two
    write paths stopped refusing alike. `POST /sitl/deploy` gained a project
    check BETWEEN the guard and the pre-flight -- a deploy that names a
    project with no ingested code cannot work, and refusing it before the
    network is touched is what stops a doomed deploy costing a connection --
    so the deploy leg's first refusal after the guard is now
    `ERR_SITL_PROJECT_NOT_INDEXED`, and `ERR_SITL_TARGET_UNREACHABLE` is
    asserted on the run leg. **The guard's own two refusals are asserted
    below exactly as before, on BOTH routes**, which is what this test is
    for; only the route's third step moved, and it moved under a record.
    The deploy's own four-refusal order is pinned end to end in
    `test_sitl_deploy.py`.

    **Amended again at `P16-G` (`0144` decision 8 row 1), not weakened.**
    Five literals became FOUR: the run route's last refusal was that the
    target was fine and this version had nothing to hand it to, and the run
    executor is what it was waiting for. The code is retired, so the tuple
    that held the order it refused in holds one fewer -- and the four that
    remain are asserted in the same order, which is the whole point of
    spelling them twice.
    """
    assert (
        ERR_SITL_NO_TARGET_REGISTERED,
        ERR_SITL_TARGET_NOT_REGISTERED,
        ERR_SITL_TARGET_UNREACHABLE,
        ERR_SITL_TARGET_NOT_RUNNING,
    ) == (
        "ERR_SITL_NO_TARGET_REGISTERED",
        "ERR_SITL_TARGET_NOT_REGISTERED",
        "ERR_SITL_TARGET_UNREACHABLE",
        "ERR_SITL_TARGET_NOT_RUNNING",
    )
    monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", _closed_port())
    _write_targets(client, [SIM, BENCH])

    known = _refusal(client, RUN_PATH, _with(RUN_BODY, "sim-1"))
    assert known["code"] == ERR_SITL_TARGET_UNREACHABLE
    assert "'sim-1'" in known["message"]
    assert known["detail"]["target_id"] == "sim-1"
    assert known["detail"]["reachable"] is False
    assert [step["name"] for step in known["detail"]["steps"]] == ["connect"]

    # The deploy's own first refusal after the guard, with the router port
    # still pointed at a closed one: it answers WITHOUT a connection, which
    # is why the check sits ahead of the pre-flight (`0138` decision 4).
    unindexed = _refusal(client, DEPLOY_PATH, _with(DEPLOY_BODY, "sim-1"))
    assert unindexed["code"] == "ERR_SITL_PROJECT_NOT_INDEXED"
    assert unindexed["detail"] is None

    # The guard's second refusal, unchanged, on BOTH routes: an unregistered
    # id never reaches the project check or the pre-flight.
    for path, body in ((DEPLOY_PATH, DEPLOY_BODY), (RUN_PATH, RUN_BODY)):
        unknown = _refusal(client, path, _with(body, "plant-plc"))
        assert unknown["code"] == ERR_SITL_TARGET_NOT_REGISTERED, path
        assert "'plant-plc'" in unknown["message"]
        assert unknown["detail"] is None

    assert _write_targets(client, []) == {"targets": []}
    for path, body in ((DEPLOY_PATH, DEPLOY_BODY), (RUN_PATH, RUN_BODY)):
        emptied = _refusal(client, path, _with(body, "sim-1"))
        assert emptied["code"] == ERR_SITL_NO_TARGET_REGISTERED, path
        assert emptied["detail"] is None


def test_the_registered_refusal_writes_nothing_and_creates_no_job_row(
    client: TestClient, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A registered id passes the guard, is pre-flighted, and is refused by
    the route -- here because nothing listens at its host -- so nothing is
    written anywhere, and `DEF-63`'s shape -- a queued run nothing will
    lease -- does not come back through the pre-flight's refusals. The
    route module's store is pointed at a FRESH store and its jobs table is
    read after the calls, `test_sitl_route.py`'s form.

    **Amended at `P16-F` (`0138` decision 4), not weakened.** The deploy is
    still refused after the guard and still writes nothing -- by its new
    project check rather than by the pre-flight, because it now checks that
    the project has ingested code before it opens a socket.

    **The file listing below is narrowed in the same change, and this says
    so rather than letting it read as untouched.** The project check reads
    the graph store, and `get_graph_store()` creates the product's own
    `graph.db` lazily on first use in the process -- so whether that file
    appears in this directory depends on which test in the run reached the
    graph store first, and the sidecars sqlite keeps beside a database come
    and go with its own checkpoints. Comparing the raw listing made this
    test pass or fail on suite ORDER, which is worse than the coverage it
    bought: it failed one way run alone (a `graph.db` appeared) and another
    way run in the suite (the `jobs.db` sidecars had gone). The stores'
    own files are therefore excluded by name and everything else is still
    compared, exactly as the sibling pin in `test_sitl_ads_client.py`
    already excludes them and for the same reason. What the exclusion could
    hide is covered twice over instead: the jobs table is counted, the
    allowlist is compared BYTE for byte (new here), and a staged deploy
    folder -- the one artefact this release could newly leave behind -- is
    asserted absent by name.
    """
    fresh = JobStore(db_path=str(data_dir / "jobs.db"))
    assert fresh.get_job("job-00000000") is None
    monkeypatch.setattr(sitl_route, "job_store", fresh)
    monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", _closed_port())
    _write_targets(client, [SIM])

    def _written() -> list[str]:
        # The two stores' own files: the jobs database this test points at a
        # fresh path, the graph database the project check opens, and the
        # sidecars sqlite keeps beside each. None of them is something a
        # route wrote in the sense this test means, and their presence
        # depends on suite order rather than on the calls below.
        stores = {
            "jobs.db",
            "jobs.db-wal",
            "jobs.db-shm",
            "graph.db",
            "graph.db-wal",
            "graph.db-shm",
        }
        return sorted(p.name for p in data_dir.iterdir() if p.name not in stores)

    before = _written()
    config_before = (data_dir / SITL_CONFIG_FILENAME).read_bytes()

    assert _refusal(client, DEPLOY_PATH, DEPLOY_BODY)["code"] == "ERR_SITL_PROJECT_NOT_INDEXED"
    assert _refusal(client, RUN_PATH, RUN_BODY)["code"] == ERR_SITL_TARGET_UNREACHABLE

    with closing(sqlite3.connect(fresh.db_path)) as conn:
        assert conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] == 0
    assert _written() == before == [SITL_CONFIG_FILENAME]
    assert (data_dir / SITL_CONFIG_FILENAME).read_bytes() == config_before
    # The two artefacts this release could newly leave behind: the staged
    # deploy folder (`0138` D8) and, from `P16-G`, a run's results
    # (`0144` D5). Neither refusal above reaches a producer, and a store
    # that created its parent directory eagerly would fail here.
    assert not (data_dir / "sitl-staging").exists()
    assert not (data_dir / "sitl-runs").exists()


def test_get_reads_fresh_and_post_answers_with_the_list_on_disk(
    client: TestClient, data_dir: Path
) -> None:
    """The response is RE-READ from the file rather than echoed (0090's
    reason): what the caller sees is what the guard will consult."""
    assert client.get(CONFIG_PATH).json() == {"targets": []}

    assert _write_targets(client, [SIM, BENCH]) == {"targets": [SIM, BENCH]}
    assert client.get(CONFIG_PATH).json() == {"targets": [SIM, BENCH]}
    assert json.loads(_stored(data_dir).read_text(encoding="utf-8")) == {
        "targets": [SIM, BENCH]
    }

    # Removing a target is posting the list without it (0132 decision 1).
    assert _write_targets(client, [BENCH]) == {"targets": [BENCH]}
    assert client.get(CONFIG_PATH).json() == {"targets": [BENCH]}
