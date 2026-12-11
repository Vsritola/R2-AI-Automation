"""The named MySQL connections -- the store and the route.

Pins `0177` decisions 6 and 7 and their determinations, on
`test_config_route.py`'s and `test_sitl_interlock.py`'s forms. One layer, so
there is no precedence to test: the file is the only source, an entry is
explicit and nothing is defaulted, a duplicate is refused on the wire and
reads as the empty list from the disk, and no credential value moves through
the surface.

`AUTOMATIONAI_DATA_DIR` is redirected per test rather than session-wide, for
the reason `test_config_route.py` gives.
"""

import json
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from backend.app import config_store
from backend.app.config_store import (
    MYSQL_CONFIG_FILENAME,
    MysqlConfigFile,
    MysqlConnection,
    read_mysql_config,
    write_mysql_config,
)
from backend.app.main import app
from backend.app.routes.config import MysqlConfigRequest

MYSQL_CONFIG_PATH = "/config/mysql"

PLANT = {
    "name": "plant-db",
    "host": "db.plant.internal",
    "port": 3306,
    "database": "mes",
    "user": "reader",
    "credential_name": "mes-reader",
}
HISTORIAN = {
    "name": "historian",
    "host": "10.0.0.7",
    "port": 3307,
    "database": "historian",
    "user": "ro",
    "credential_name": "historian-ro",
}


@pytest.fixture()
def data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """An isolated data directory."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    yield tmp_path


@pytest.fixture()
def client(data_dir: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    """An authenticated client against the isolated data directory."""
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    test_client = TestClient(app)
    test_client.headers.update({"Authorization": "Bearer test-token"})
    yield test_client


def _write_raw(data_dir: Path, contents: str) -> None:
    (data_dir / MYSQL_CONFIG_FILENAME).write_text(contents, encoding="utf-8")


# --------------------------------------------------------------------------
# The store -- 0087 decision 7's bound, and 0177 determination 5 on read
# --------------------------------------------------------------------------


def test_the_store_is_one_fixed_key_file_that_overwrites_itself(data_dir: Path) -> None:
    """0087 decision 7: it never accumulates, so it has nothing to clean up."""
    write_mysql_config(MysqlConfigFile.model_validate({"connections": [PLANT]}))
    write_mysql_config(MysqlConfigFile.model_validate({"connections": [HISTORIAN]}))

    files = sorted(p.name for p in data_dir.iterdir() if p.is_file())
    assert files == [MYSQL_CONFIG_FILENAME]
    assert [c.name for c in read_mysql_config().connections] == ["historian"]


def test_the_write_is_atomic_and_leaves_no_temporary_behind(data_dir: Path) -> None:
    """The one atomic write `config_store.py` has, reused unchanged."""
    write_mysql_config(MysqlConfigFile.model_validate({"connections": [PLANT]}))
    assert not (data_dir / (MYSQL_CONFIG_FILENAME + ".tmp")).exists()
    stored = json.loads((data_dir / MYSQL_CONFIG_FILENAME).read_text(encoding="utf-8"))
    assert stored == {"connections": [PLANT]}


def test_saving_the_mysql_file_touches_no_sibling_file(data_dir: Path) -> None:
    """The stores stay independent: one name written, nothing else created."""
    config_store.write_config(config_store.LlmConfigFile(model="llm"))
    before = (data_dir / config_store.CONFIG_FILENAME).read_bytes()

    write_mysql_config(MysqlConfigFile.model_validate({"connections": [PLANT]}))

    assert (data_dir / config_store.CONFIG_FILENAME).read_bytes() == before
    files = sorted(p.name for p in data_dir.iterdir() if p.is_file())
    assert files == [config_store.CONFIG_FILENAME, MYSQL_CONFIG_FILENAME]


def test_an_absent_store_reads_as_the_empty_list(data_dir: Path) -> None:
    """The state on every fresh install: no connection is registered."""
    assert not (data_dir / MYSQL_CONFIG_FILENAME).exists()
    assert read_mysql_config() == MysqlConfigFile()
    assert read_mysql_config().connections == ()


@pytest.mark.parametrize(
    "contents",
    [
        "{ not json at all",
        "[]",
        '"a string"',
        '{"connections": "not-a-list"}',
        '{"connections": [{"name": "half-an-entry"}]}',
        '{"connections": [' + json.dumps(dict(PLANT, port="3306")) + "]}",
        '{"connections": [' + json.dumps(dict(PLANT, password="hunter2")) + "]}",
    ],
    ids=[
        "not-json",
        "a-list",
        "a-string",
        "connections-not-a-list",
        "entry-missing-fields",
        "port-as-a-string",
        "unknown-key-inside-an-entry",
    ],
)
def test_a_corrupt_store_reads_as_the_empty_list(data_dir: Path, contents: str) -> None:
    """Fail-closed on every bad read, and nothing is deleted.

    An unknown key INSIDE an entry is refused by `MysqlConnection`'s
    `extra="forbid"`, so a password that somehow reached the file is not
    honoured and not echoed: the whole list reads as empty.
    """
    _write_raw(data_dir, contents)
    assert read_mysql_config() == MysqlConfigFile()
    assert (data_dir / MYSQL_CONFIG_FILENAME).exists(), "a bad read must not delete the file"


@pytest.mark.parametrize(
    "second",
    [
        dict(HISTORIAN, name=PLANT["name"]),
        dict(HISTORIAN, host=PLANT["host"], port=PLANT["port"], database=PLANT["database"]),
    ],
    ids=["duplicate-name-on-disk", "duplicate-address-on-disk"],
)
def test_a_duplicate_on_disk_reads_as_the_empty_list_not_first_wins(
    data_dir: Path, second: dict[str, object]
) -> None:
    """0177 determination 5, on 0132 decision 2's form: the file model runs the
    same uniqueness check the request does, so a duplicate that reached the
    disk by any other route is not first-wins and not last-wins."""
    _write_raw(data_dir, json.dumps({"connections": [PLANT, second]}))
    assert read_mysql_config().connections == ()


def test_an_unknown_top_level_key_in_the_file_keeps_the_good_entries(data_dir: Path) -> None:
    """`extra="ignore"` at the top level only: a newer build's key is skipped."""
    _write_raw(data_dir, json.dumps({"connections": [PLANT], "a_future_key": 1}))
    assert [c.name for c in read_mysql_config().connections] == ["plant-db"]


def test_the_request_and_the_file_agree_on_what_a_duplicate_is() -> None:
    """One validator shared through one base, so the two cannot drift."""
    duplicated = {"connections": [PLANT, dict(HISTORIAN, name="plant-db")]}
    with pytest.raises(ValidationError):
        MysqlConfigRequest.model_validate(duplicated)
    with pytest.raises(ValidationError):
        MysqlConfigFile.model_validate(duplicated)


# --------------------------------------------------------------------------
# The route -- 0177 decisions 6 and 7
# --------------------------------------------------------------------------


def test_the_route_is_protected(data_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Both operations, not just the one a behavioural sample happens to hit."""
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    anonymous = TestClient(app)
    assert anonymous.get(MYSQL_CONFIG_PATH).status_code == 401
    assert anonymous.post(MYSQL_CONFIG_PATH, json={"connections": []}).status_code == 401


def test_a_fresh_store_reads_as_an_empty_list(client: TestClient) -> None:
    """0177 decision 7: the list starts empty, and the view is the list and nothing else."""
    body = client.get(MYSQL_CONFIG_PATH).json()
    assert body == {"connections": []}


def test_post_replaces_the_list_whole(client: TestClient) -> None:
    """No add-one or remove-one operation: removing a connection is posting the list without it."""
    two = client.post(MYSQL_CONFIG_PATH, json={"connections": [PLANT, HISTORIAN]}).json()
    assert [c["name"] for c in two["connections"]] == ["plant-db", "historian"]

    one = client.post(MYSQL_CONFIG_PATH, json={"connections": [HISTORIAN]}).json()
    assert one == {"connections": [HISTORIAN]}
    assert [c.name for c in read_mysql_config().connections] == ["historian"]

    none = client.post(MYSQL_CONFIG_PATH, json={"connections": []}).json()
    assert none == {"connections": []}
    assert read_mysql_config().connections == ()


def test_the_response_is_re_read_from_the_file_not_echoed(client: TestClient, data_dir: Path) -> None:
    """What introspection will consult is the file, and the caller is shown that."""
    _write_raw(data_dir, json.dumps({"connections": [HISTORIAN]}))
    assert client.get(MYSQL_CONFIG_PATH).json() == {"connections": [HISTORIAN]}


def test_an_explicit_duplicate_name_is_refused_never_overwritten(client: TestClient) -> None:
    """0177 determination 5: within one list `name` is unique."""
    response = client.post(
        MYSQL_CONFIG_PATH,
        json={"connections": [PLANT, dict(HISTORIAN, name="plant-db")]},
    )
    assert response.status_code == 422
    assert read_mysql_config().connections == ()


def test_an_explicit_duplicate_address_is_refused_never_overwritten(client: TestClient) -> None:
    """0177 determination 5: within one list `(host, port, database)` is unique.

    A different name and a different user do not make it a different
    connection; comparison is exact and case-sensitive.
    """
    same_address = dict(
        HISTORIAN, host=PLANT["host"], port=PLANT["port"], database=PLANT["database"]
    )
    response = client.post(MYSQL_CONFIG_PATH, json={"connections": [PLANT, same_address]})
    assert response.status_code == 422
    assert read_mysql_config().connections == ()

    # Exact comparison: a case difference IS a different address here, which
    # is what "no case-folding" means (0132 decision 2's words).
    different_case = dict(same_address, database="MES")
    assert client.post(MYSQL_CONFIG_PATH, json={"connections": [PLANT, different_case]}).status_code == 200


@pytest.mark.parametrize("missing", ["name", "host", "port", "database", "user", "credential_name"])
def test_every_field_is_required_and_none_is_defaulted(client: TestClient, missing: str) -> None:
    """0177 decision 7 on 0132 decision 2's form: 3306 is a form prefill, never a contract default."""
    entry = {key: value for key, value in PLANT.items() if key != missing}
    assert client.post(MYSQL_CONFIG_PATH, json={"connections": [entry]}).status_code == 422


@pytest.mark.parametrize("port", ["3306", 3306.0, True, 0, 65536, -1])
def test_a_port_that_is_not_a_json_integer_in_range_is_refused(
    client: TestClient, port: object
) -> None:
    """STRICT: a JSON integer only, 1-65535, never a numeric string and never coerced."""
    assert client.post(MYSQL_CONFIG_PATH, json={"connections": [dict(PLANT, port=port)]}).status_code == 422


@pytest.mark.parametrize("port", [1, 65535])
def test_the_port_bounds_are_inclusive(client: TestClient, port: int) -> None:
    assert client.post(MYSQL_CONFIG_PATH, json={"connections": [dict(PLANT, port=port)]}).status_code == 200


@pytest.mark.parametrize("name", ["", "-leading-dash", "a b", "x" * 65, "tab\tname"])
def test_a_name_outside_the_pattern_is_refused(client: TestClient, name: str) -> None:
    """The name pattern `AdsTarget.id` uses: a leading alphanumeric, then up to 63 of `[A-Za-z0-9_.-]`."""
    assert client.post(MYSQL_CONFIG_PATH, json={"connections": [dict(PLANT, name=name)]}).status_code == 422


@pytest.mark.parametrize("name", ["A", "a.b-c_d", "x" * 64, "7"])
def test_a_name_inside_the_pattern_is_accepted(client: TestClient, name: str) -> None:
    assert client.post(MYSQL_CONFIG_PATH, json={"connections": [dict(PLANT, name=name)]}).status_code == 200


@pytest.mark.parametrize("host", ["", "db host", " db.plant.internal", "db.plant.internal\t", "h" * 254])
def test_a_host_with_whitespace_or_outside_its_length_is_refused(client: TestClient, host: str) -> None:
    """1-253 characters and no whitespace anywhere; no other pattern (0177 determination 6)."""
    assert client.post(MYSQL_CONFIG_PATH, json={"connections": [dict(PLANT, host=host)]}).status_code == 422


@pytest.mark.parametrize("host", ["localhost", "10.0.0.7", "db.plant.internal", "::1", "h" * 253])
def test_a_host_name_or_ip_literal_is_accepted(client: TestClient, host: str) -> None:
    assert client.post(MYSQL_CONFIG_PATH, json={"connections": [dict(PLANT, host=host)]}).status_code == 200


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("database", ""),
        ("database", "d" * 65),
        ("user", ""),
        ("user", "u" * 33),
        ("credential_name", ""),
    ],
)
def test_the_length_limits_are_mysqls_own(client: TestClient, field: str, value: str) -> None:
    """64 for a database name and 32 for a user name (MySQL 8.4's manual), a
    credential name of at least one character; none of the three carries a
    character pattern, because MySQL permits quoted identifiers wider than
    any pattern this row could justify (0177 determination 6)."""
    assert client.post(MYSQL_CONFIG_PATH, json={"connections": [dict(PLANT, **{field: value})]}).status_code == 422


@pytest.mark.parametrize(
    ("field", "value"),
    [("database", "d" * 64), ("user", "u" * 32), ("database", "my schema"), ("user", "web app")],
)
def test_the_length_limits_are_inclusive_and_carry_no_pattern(
    client: TestClient, field: str, value: str
) -> None:
    assert client.post(MYSQL_CONFIG_PATH, json={"connections": [dict(PLANT, **{field: value})]}).status_code == 200


@pytest.mark.parametrize(
    "payload",
    [{"nope": 1}, {"connections": [PLANT], "mode": "read-only"}, {"connections": [dict(PLANT, read_only=True)]}],
)
def test_a_body_the_model_forbids_is_refused(client: TestClient, payload: dict[str, object]) -> None:
    """0027 decision 3 and the 422 the contract declares.

    A `mode` or a `read_only` flag is an unknown key: read-only by
    construction holds by what the shape leaves out, and enforcing a
    read-only session is `P17-E`'s (0177 determination 7).
    """
    assert client.post(MYSQL_CONFIG_PATH, json=payload).status_code == 422


# --------------------------------------------------------------------------
# The credential boundary -- 0029 decision 1, 0090 decision 5
# --------------------------------------------------------------------------


def test_no_credential_value_can_be_posted_at_all(client: TestClient) -> None:
    """The name moves, the value does not: every spelling of a password field is a 422."""
    for key in ("password", "api_key", "credential_value", "secret", "token"):
        entry = dict(PLANT, **{key: "hunter2-not-a-real-password"})
        response = client.post(MYSQL_CONFIG_PATH, json={"connections": [entry]})
        assert response.status_code == 422, key
        assert "hunter2" not in read_mysql_config().model_dump_json()
        assert not (client.get(MYSQL_CONFIG_PATH).text.count("hunter2"))


def test_the_entry_carries_a_credential_name_and_never_a_value() -> None:
    """Structural: the entry's fields are exactly the six the record fixes."""
    assert list(MysqlConnection.model_fields) == [
        "name",
        "host",
        "port",
        "database",
        "user",
        "credential_name",
    ]
