"""P17-E3 (record 0186): the credential path -- SAFETY-CRITICAL (0184 D3).

`introspect.connect_named` is the one function that loads a MySQL password.
These pins hold it to: the credential loaded once, by NAME; the value handed
to the driver (proven by digest, S1-Q3) and unbound before the return; no
object left holding it; no log record, exception text, cause or context
carrying it at any stage; any load failure a `credential`-stage error naming
the credential name and never a value (S1-Q10).

Shape, by the operator's answer S1-Q9: the behaviour pins replace
`load_api_key` (as the package imports it) with a counting stand-in, and one
portable wiring pin asserts the package binds the REAL
`backend.app.llm.credentials.load_api_key`. The DPAPI round trip itself stays
pinned where the store lives (test_llm_provider.py). By S1-Q5 the pins over
the producer's nodes and warnings, a whole introspection's log records and the
command's two streams were added in session 2, beside the code they pin: a
whole introspection here is connect, the six queries, the producer and the
write to a tmp store, whose own files are read for the sentinel too.
"""

from __future__ import annotations

import ast
import dataclasses
import json
import logging
import traceback
import types
from pathlib import Path

import pytest

from backend.app.config_store import MysqlConnection
from backend.app.llm import credentials
from backend.app.llm.credentials import CredentialError, CredentialNotFoundError
from backend.app.mysql import introspect
from backend.app.mysql.driver import ConnectionParams
from backend.app.mysql.executor import (
    QUERIES,
    READ_ONLY_PREAMBLE,
    MysqlIntrospectionError,
    ReadOnlyExecutor,
)
from backend.app.parsers.base import ParserResult
from backend.tests.mysql_fake_driver import (
    SENTINEL_PASSWORD,
    FakeConnection,
    RecordingDriver,
    password_digest,
)

PLANT = MysqlConnection(
    name="PLANT",
    host="db.plant.local",
    port=3306,
    database="mes",
    user="reader",
    credential_name="plant-mysql",
)
PACKAGE_DIR = Path(introspect.__file__).resolve().parent


class CountingLoader:
    """Stands in for `load_api_key`: the sentinel for PLANT's credential NAME only."""

    def __init__(self, error: BaseException | None = None) -> None:
        self.asked: list[str] = []
        self._error = error

    def __call__(self, name: str) -> str:
        self.asked.append(name)
        if self._error is not None:
            raise self._error
        if name != PLANT.credential_name:
            raise CredentialNotFoundError(f"no credential named {name!r} is stored")
        return SENTINEL_PASSWORD


@pytest.fixture
def loader(monkeypatch: pytest.MonkeyPatch) -> CountingLoader:
    counting = CountingLoader()
    monkeypatch.setattr(introspect, "load_api_key", counting)
    return counting


def reachable_text(root: object) -> list[str | bytes]:
    """Every str and bytes reachable from `root` through attributes and containers."""
    seen: set[int] = set()
    found: list[str | bytes] = []
    stack: list[object] = [root]
    while stack:
        obj = stack.pop()
        if id(obj) in seen:
            continue
        seen.add(id(obj))
        if isinstance(obj, (str, bytes)):
            found.append(obj)
        elif isinstance(obj, dict):
            stack.extend(obj.keys())
            stack.extend(obj.values())
        elif isinstance(obj, (list, tuple, set, frozenset)):
            stack.extend(obj)
        elif isinstance(obj, (type, types.ModuleType, types.FunctionType, types.MethodType)):
            continue
        else:
            if dataclasses.is_dataclass(obj):
                stack.extend(getattr(obj, f.name) for f in dataclasses.fields(obj))
            attributes = getattr(obj, "__dict__", None)
            if isinstance(attributes, dict):
                stack.extend(attributes.values())
    return found


def holds_secret(root: object) -> bool:
    secret = SENTINEL_PASSWORD.encode("utf-8")
    return any(
        (SENTINEL_PASSWORD in item) if isinstance(item, str) else (secret in item)
        for item in reachable_text(root)
    )


def assert_error_is_clean(exc: MysqlIntrospectionError) -> None:
    assert SENTINEL_PASSWORD not in str(exc)
    assert SENTINEL_PASSWORD not in repr(exc)
    assert exc.__cause__ is None
    assert exc.__context__ is None
    assert SENTINEL_PASSWORD not in "".join(traceback.format_exception(exc))


def test_the_package_binds_the_real_credential_store() -> None:
    assert introspect.load_api_key is credentials.load_api_key


def test_load_api_key_is_called_once_and_only_inside_connect_named() -> None:
    callers: list[tuple[str, str]] = []
    for path in sorted(PACKAGE_DIR.glob("*.py")):
        tree = ast.parse(path.read_bytes().decode("utf-8"), filename=str(path))
        for function in ast.walk(tree):
            if not isinstance(function, ast.FunctionDef):
                continue
            for node in ast.walk(function):
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Name)
                    and node.func.id == "load_api_key"
                ):
                    callers.append((path.name, function.name))

    assert callers == [("introspect.py", "connect_named")]


def test_connect_named_unbinds_the_password_and_the_params_in_a_finally() -> None:
    tree = ast.parse(Path(introspect.__file__).read_bytes().decode("utf-8"))
    function = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == "connect_named"
    )
    finally_deletes = [
        {target.id for target in statement.targets if isinstance(target, ast.Name)}
        for node in ast.walk(function)
        if isinstance(node, ast.Try)
        for statement in node.finalbody
        if isinstance(statement, ast.Delete)
    ]

    assert {"password", "params"} in finally_deletes


def test_the_secret_is_loaded_once_by_name_and_reaches_the_driver(
    loader: CountingLoader,
) -> None:
    driver = RecordingDriver({})

    executor = introspect.connect_named(driver, PLANT)

    assert isinstance(executor, ReadOnlyExecutor)
    assert loader.asked == ["plant-mysql"]
    assert len(driver.connects) == 1
    record = driver.connects[0]
    assert record.password_sha256 == password_digest(SENTINEL_PASSWORD)
    assert (record.name, record.credential_name, record.host, record.port) == (
        "PLANT",
        "plant-mysql",
        "db.plant.local",
        3306,
    )
    assert (record.user, record.database, record.connect_timeout) == ("reader", "mes", 10)
    assert driver.calls == [(READ_ONLY_PREAMBLE, ())]


def test_the_census_sees_a_secret_where_one_is_held() -> None:
    """Positive control: a census that could not find the secret would pass everything."""
    params = ConnectionParams(
        name="PLANT",
        credential_name="plant-mysql",
        host="db.plant.local",
        port=3306,
        user="reader",
        password=SENTINEL_PASSWORD,
        database="mes",
    )

    assert holds_secret(params)
    assert holds_secret({"nested": [(b"x", SENTINEL_PASSWORD.encode("utf-8"))]})


def test_no_object_holds_the_secret_once_connect_named_returns(loader: CountingLoader) -> None:
    driver = RecordingDriver({query_id: [("x",)] for query_id in QUERIES})

    executor = introspect.connect_named(driver, PLANT)
    for query_id in QUERIES:
        executor.run(query_id, () if query_id == "version" else ("mes",))

    assert not holds_secret(executor)
    assert not holds_secret(driver)
    assert not holds_secret(driver.connections)
    executor.close()
    assert not holds_secret(executor)


def test_no_log_record_at_debug_carries_the_secret(
    loader: CountingLoader, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    logging.getLogger("backend.app.mysql").debug("capture-control")

    executor = introspect.connect_named(RecordingDriver({"tables": [("orders", "BASE TABLE")]}), PLANT)
    executor.run("tables", ("mes",))
    executor.close()
    for stage in ("connect", "preamble", "query:tables"):
        with pytest.raises(MysqlIntrospectionError):
            failing = introspect.connect_named(RecordingDriver({}, raise_on=stage), PLANT)
            failing.run("tables", ("mes",))

    assert "capture-control" in caplog.text
    assert SENTINEL_PASSWORD not in caplog.text
    for record in caplog.records:
        assert SENTINEL_PASSWORD not in record.getMessage()
        assert SENTINEL_PASSWORD not in repr(record.args)


@pytest.mark.parametrize(
    "stage", ["connect", "preamble", *(f"query:{query_id}" for query_id in QUERIES)]
)
def test_an_error_at_every_stage_carries_no_secret(loader: CountingLoader, stage: str) -> None:
    driver = RecordingDriver({}, raise_on=stage)

    with pytest.raises(MysqlIntrospectionError) as excinfo:
        executor = introspect.connect_named(driver, PLANT)
        query_id = stage.split(":", 1)[1]
        executor.run(query_id, () if query_id == "version" else ("mes",))

    assert excinfo.value.stage == stage
    assert_error_is_clean(excinfo.value)


def test_a_driver_error_that_carries_the_whole_password_is_dropped(
    loader: CountingLoader,
) -> None:
    """PyMySQL encodes the password latin-1; a failure raises UnicodeEncodeError
    whose `.object` is the whole password. None of it may ride on the error."""

    class EncodingFailure(RecordingDriver):
        def connect(self, params: ConnectionParams) -> FakeConnection:
            raise UnicodeEncodeError("latin-1", params.password, 0, 1, "ordinal not in range(256)")

    with pytest.raises(MysqlIntrospectionError) as excinfo:
        introspect.connect_named(EncodingFailure({}), PLANT)

    assert excinfo.value.stage == "connect"
    assert_error_is_clean(excinfo.value)


def test_a_missing_credential_is_a_credential_stage_error_naming_the_name(
    loader: CountingLoader,
) -> None:
    absent = PLANT.model_copy(update={"credential_name": "absent-mysql"})
    driver = RecordingDriver({})

    with pytest.raises(MysqlIntrospectionError) as excinfo:
        introspect.connect_named(driver, absent)

    assert excinfo.value.stage == "credential"
    assert "absent-mysql" in str(excinfo.value)
    assert loader.asked == ["absent-mysql"]
    assert driver.connects == []
    assert_error_is_clean(excinfo.value)


@pytest.mark.parametrize(
    "failure",
    [
        pytest.param(CredentialNotFoundError("no credential named 'plant-mysql'"), id="not-found"),
        pytest.param(CredentialError("the store could not be read"), id="store-error"),
        pytest.param(
            UnicodeDecodeError(
                "utf-8", SENTINEL_PASSWORD.encode("utf-8"), 0, 1, "invalid start byte"
            ),
            id="decoded-bytes",
        ),
        pytest.param(OSError("DPAPI refused"), id="os-error"),
    ],
)
def test_any_load_failure_is_a_clean_credential_stage_error(
    monkeypatch: pytest.MonkeyPatch, failure: BaseException
) -> None:
    monkeypatch.setattr(introspect, "load_api_key", CountingLoader(error=failure))
    driver = RecordingDriver({})

    with pytest.raises(MysqlIntrospectionError) as excinfo:
        introspect.connect_named(driver, PLANT)

    assert excinfo.value.stage == "credential"
    assert "plant-mysql" in str(excinfo.value)
    assert driver.connects == []
    assert_error_is_clean(excinfo.value)


ORPHANED_ROWS: dict[str, list[tuple[object, ...]]] = {
    "schema_exists": [("mes",)],
    "version": [("8.0.36",)],
    "tables": [("orders", "BASE TABLE")],
    "views": [],
    "columns": [("orders", "id", 1, "int", "NO"), ("gone_table", "id", 1, "int", "NO")],
    "routines": [("close_order", "PROCEDURE")],
}


def whole_introspection(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ParserResult:
    """Connect, the six queries, the producer, the write to a tmp store: the result."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    executor = introspect.connect_named(RecordingDriver(ORPHANED_ROWS), PLANT)
    try:
        result = introspect.introspect(executor, PLANT)
    finally:
        executor.close()
    introspect.write_introspection(result, PLANT.name)
    return result


def test_no_node_attr_and_no_warning_message_carries_the_secret(
    loader: CountingLoader, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    result = whole_introspection(tmp_path, monkeypatch)

    assert result.warnings, "the orphan column must give the census a message to read"
    for node in result.nodes:
        assert SENTINEL_PASSWORD not in json.dumps(node.attrs)
        assert SENTINEL_PASSWORD not in node.name
    for warning in result.warnings:
        assert SENTINEL_PASSWORD not in warning.message
    assert loader.asked == [PLANT.credential_name]


def test_no_object_in_the_result_and_no_store_file_holds_the_secret(
    loader: CountingLoader, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    result = whole_introspection(tmp_path, monkeypatch)

    assert not holds_secret(result)
    written = sorted(tmp_path.glob("graph.db*"))
    assert written, "the store must have written a file for this census to read"
    for path in written:
        assert SENTINEL_PASSWORD.encode("utf-8") not in path.read_bytes(), path.name


def test_no_log_record_at_debug_over_a_whole_introspection_carries_the_secret(
    loader: CountingLoader,
    caplog: pytest.LogCaptureFixture,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    caplog.set_level(logging.DEBUG)
    logging.getLogger("backend.app.mysql").debug("capture-control")

    whole_introspection(tmp_path, monkeypatch)

    assert "capture-control" in caplog.text
    assert SENTINEL_PASSWORD not in caplog.text
    for record in caplog.records:
        assert SENTINEL_PASSWORD not in record.getMessage()
        assert SENTINEL_PASSWORD not in repr(record.args)


@pytest.mark.parametrize("raise_on", [None, "connect", "preamble", "query:tables"])
def test_neither_stream_of_the_command_carries_the_secret(
    loader: CountingLoader,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    raise_on: str | None,
) -> None:
    from backend.app.mysql import __main__ as command

    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    (tmp_path / "mysql-config.json").write_text(
        json.dumps({"connections": [PLANT.model_dump()]}), encoding="utf-8"
    )

    code = command.main(
        ["introspect", PLANT.name], driver=RecordingDriver(ORPHANED_ROWS, raise_on=raise_on)
    )

    out, err = capsys.readouterr()
    assert code == (0 if raise_on is None else 1)
    assert (out if raise_on is None else err), "the census needs a stream that was written"
    assert SENTINEL_PASSWORD not in out
    assert SENTINEL_PASSWORD not in err
    assert loader.asked == [PLANT.credential_name]
