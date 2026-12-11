"""P17-E3 (record 0186): the read-only executor -- SAFETY-CRITICAL.

Pins E5 and the operator's answers S1-Q2 (the driver's error is dropped, not
chained), S1-Q7 (the error names the connection's six non-secret fields and
the stage) and S1-Q8 (a failed preamble closes and refuses; `run` on an
executor that is not open raises before the driver; `close` drops a driver
error). Every test runs against the recording fake; nothing reaches a network.
"""

from __future__ import annotations

import traceback
from pathlib import Path
from types import MappingProxyType

import pytest

from backend.app.mysql import executor as executor_module
from backend.app.mysql.driver import ConnectionParams
from backend.app.mysql.executor import (
    QUERIES,
    READ_ONLY_PREAMBLE,
    MysqlIntrospectionError,
    ReadOnlyExecutor,
    _check_queries,
)
from backend.tests.mysql_fake_driver import SENTINEL_PASSWORD, RecordingDriver

EXPECTED_QUERIES = {
    "tables": (
        "SELECT TABLE_NAME, TABLE_TYPE FROM information_schema.TABLES "
        "WHERE TABLE_SCHEMA = %s ORDER BY TABLE_NAME"
    ),
    "columns": (
        "SELECT TABLE_NAME, COLUMN_NAME, ORDINAL_POSITION, COLUMN_TYPE, IS_NULLABLE "
        "FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = %s "
        "ORDER BY TABLE_NAME, ORDINAL_POSITION"
    ),
    "routines": (
        "SELECT ROUTINE_NAME, ROUTINE_TYPE FROM information_schema.ROUTINES "
        "WHERE ROUTINE_SCHEMA = %s ORDER BY ROUTINE_NAME"
    ),
    "views": (
        "SELECT TABLE_NAME FROM information_schema.VIEWS WHERE TABLE_SCHEMA = %s "
        "ORDER BY TABLE_NAME"
    ),
    "schema_exists": (
        "SELECT SCHEMA_NAME FROM information_schema.SCHEMATA WHERE SCHEMA_NAME = %s"
    ),
    "version": "SELECT VERSION()",
}

TABLE_ROWS = [("orders", "BASE TABLE"), ("v_orders", "VIEW")]


def make_params() -> ConnectionParams:
    return ConnectionParams(
        name="PLANT",
        credential_name="plant-mysql",
        host="db.plant.local",
        port=3306,
        user="reader",
        password=SENTINEL_PASSWORD,
        database="mes",
    )


def opened(driver: RecordingDriver) -> ReadOnlyExecutor:
    executor = ReadOnlyExecutor(driver)
    executor.open(make_params())
    return executor


def test_the_six_ids_and_their_texts_verbatim() -> None:
    assert dict(QUERIES) == EXPECTED_QUERIES
    assert isinstance(QUERIES, MappingProxyType)


def test_the_preamble_text_verbatim() -> None:
    assert READ_ONLY_PREAMBLE == "SET SESSION TRANSACTION READ ONLY"


def test_the_census_passes_the_shipped_queries() -> None:
    _check_queries(QUERIES)


@pytest.mark.parametrize(
    "bad_text",
    [
        pytest.param(
            "DELETE FROM information_schema.TABLES WHERE TABLE_SCHEMA = %s", id="not-a-select"
        ),
        pytest.param("SELECT User FROM mysql.user WHERE User = %s", id="not-information-schema"),
        pytest.param(
            "SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA = %s; "
            "DROP TABLE orders",
            id="semicolon",
        ),
        pytest.param(
            "SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_NAME LIKE 'o%'",
            id="stray-percent",
        ),
    ],
)
def test_the_census_refuses_each_of_its_four_cases(bad_text: str) -> None:
    queries = dict(EXPECTED_QUERIES)
    queries["tables"] = bad_text

    with pytest.raises(ValueError, match="tables"):
        _check_queries(queries)


def test_the_census_refuses_a_seventh_query() -> None:
    queries = dict(EXPECTED_QUERIES)
    queries["grants"] = "SELECT GRANTEE FROM information_schema.USER_PRIVILEGES"

    with pytest.raises(ValueError, match="six"):
        _check_queries(queries)


def test_the_version_text_is_excepted_from_information_schema_by_name_only() -> None:
    queries = dict(EXPECTED_QUERIES)
    queries["views"] = "SELECT VERSION()"

    with pytest.raises(ValueError, match="views"):
        _check_queries(queries)


def test_the_preamble_is_the_first_call_on_every_connection() -> None:
    driver = RecordingDriver({"tables": TABLE_ROWS})

    first = opened(driver)
    assert driver.calls == [(READ_ONLY_PREAMBLE, ())]
    first.run("tables", ("mes",))
    opened(driver)

    assert driver.calls == [
        (READ_ONLY_PREAMBLE, ()),
        (EXPECTED_QUERIES["tables"], ("mes",)),
        (READ_ONLY_PREAMBLE, ()),
    ]
    assert len(driver.connections) == 2


def test_a_parameter_reaches_the_driver_as_a_tuple_beside_the_unchanged_text() -> None:
    driver = RecordingDriver({"tables": TABLE_ROWS})

    rows = opened(driver).run("tables", ("mes",))

    sql, params = driver.calls[-1]
    assert sql == EXPECTED_QUERIES["tables"]
    assert type(params) is tuple
    assert params == ("mes",)
    assert rows == TABLE_ROWS


def test_version_runs_with_no_parameter() -> None:
    driver = RecordingDriver({"version": [("8.0.36",)]})

    assert opened(driver).run("version") == [("8.0.36",)]
    assert driver.calls[-1] == ("SELECT VERSION()", ())


def test_an_unknown_id_raises_before_any_driver_call() -> None:
    driver = RecordingDriver({})

    with pytest.raises(MysqlIntrospectionError) as excinfo:
        ReadOnlyExecutor(driver).run("SELECT 1")
    assert excinfo.value.stage == "query"
    assert driver.calls == []
    assert driver.connects == []

    executor = opened(driver)
    with pytest.raises(MysqlIntrospectionError):
        executor.run("SELECT 1")
    assert driver.calls == [(READ_ONLY_PREAMBLE, ())]


def test_run_on_an_executor_that_is_not_open_raises_before_the_driver() -> None:
    driver = RecordingDriver({"tables": TABLE_ROWS})

    with pytest.raises(MysqlIntrospectionError) as excinfo:
        ReadOnlyExecutor(driver).run("tables", ("mes",))

    assert excinfo.value.stage == "query:tables"
    assert driver.calls == []


def test_a_failed_preamble_closes_the_connection_and_refuses_every_query() -> None:
    driver = RecordingDriver({"tables": TABLE_ROWS}, raise_on="preamble")
    executor = ReadOnlyExecutor(driver)

    with pytest.raises(MysqlIntrospectionError) as excinfo:
        executor.open(make_params())
    assert excinfo.value.stage == "preamble"
    assert driver.connections[0].closed is True

    with pytest.raises(MysqlIntrospectionError) as again:
        executor.run("tables", ("mes",))
    assert again.value.stage == "query:tables"
    assert driver.calls == [(READ_ONLY_PREAMBLE, ())]


def test_close_drops_a_driver_error_and_is_idempotent(monkeypatch: pytest.MonkeyPatch) -> None:
    driver = RecordingDriver({})
    executor = opened(driver)

    def refusing_close() -> None:
        raise RuntimeError(f"close failed: password={SENTINEL_PASSWORD}")

    monkeypatch.setattr(driver.connections[0], "close", refusing_close)
    executor.close()
    executor.close()

    with pytest.raises(MysqlIntrospectionError):
        executor.run("version")


@pytest.mark.parametrize("stage", ["connect", "preamble", "query:tables"])
def test_the_error_names_six_fields_and_the_stage_and_nothing_from_the_driver(
    stage: str,
) -> None:
    driver = RecordingDriver({"tables": TABLE_ROWS}, raise_on=stage)
    executor = ReadOnlyExecutor(driver)

    with pytest.raises(MysqlIntrospectionError) as excinfo:
        executor.open(make_params())
        executor.run("tables", ("mes",))

    exc = excinfo.value
    message = str(exc)
    for field in ("PLANT", "db.plant.local", "3306", "mes", "reader", "plant-mysql", stage):
        assert field in message
    assert (exc.name, exc.host, exc.port, exc.database, exc.user, exc.credential_name) == (
        "PLANT",
        "db.plant.local",
        3306,
        "mes",
        "reader",
        "plant-mysql",
    )
    assert exc.stage == stage
    assert SENTINEL_PASSWORD not in message
    assert "fake driver" not in message
    assert exc.__cause__ is None
    assert exc.__context__ is None
    assert SENTINEL_PASSWORD not in "".join(traceback.format_exception(exc))


def test_the_executor_has_no_method_that_takes_sql_text() -> None:
    public = {name for name in vars(ReadOnlyExecutor) if not name.startswith("_")}

    assert public == {"open", "run", "close"}


def test_the_executor_never_touches_the_credential_store() -> None:
    source = Path(executor_module.__file__).read_bytes().decode("utf-8")

    assert "llm.credentials" not in source
    assert "load_api_key" not in source
