"""P17-E3 (record 0186): the door -- `python -m backend.app.mysql` (Q1).

Two verbs on `credentials.py`'s no-`argparse` shape: `list` prints each named
connection's six non-secret fields and never opens a connection or reads the
credential store; `introspect <name>` introspects the one named connection and
prints its counts and file key. Anything else prints the usage with exit 2; an
unknown name exits 1 naming the known names; a `MysqlIntrospectionError` is
one `error:` line on stderr with exit 1. Driven through `main(argv, driver=)`
with the recording fake, and once as a real subprocess for the bare usage.
"""

from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

from backend.app.graph.schema import graph_db_path
from backend.app.mysql import __main__ as command
from backend.app.mysql import introspect
from backend.tests.mysql_fake_driver import SENTINEL_PASSWORD, RecordingDriver

REPO_ROOT = Path(__file__).resolve().parents[2]
PLANT = {
    "name": "PLANT",
    "host": "db.plant.local",
    "port": 3306,
    "database": "mes",
    "user": "reader",
    "credential_name": "plant-mysql",
}
HISTORIAN = {
    "name": "HISTORIAN",
    "host": "10.0.4.20",
    "port": 3307,
    "database": "history",
    "user": "viewer",
    "credential_name": "historian-mysql",
}
ROWS: dict[str, list[tuple[object, ...]]] = {
    "schema_exists": [("mes",)],
    "version": [("8.0.36",)],
    "tables": [("orders", "BASE TABLE"), ("recipes", "BASE TABLE"), ("v_open", "VIEW")],
    "views": [("v_open",)],
    "columns": [
        ("orders", "id", 1, "int", "NO"),
        ("orders", "status", 2, "varchar(16)", "YES"),
        ("recipes", "id", 1, "int", "NO"),
        ("v_open", "id", 1, "int", "NO"),
        ("v_open", "status", 2, "varchar(16)", "YES"),
    ],
    "routines": [("close_order", "PROCEDURE"), ("order_total", "FUNCTION")],
}
USAGE = (
    "usage: python -m backend.app.mysql introspect <name>\n"
    "       python -m backend.app.mysql list\n"
)


@pytest.fixture
def asked(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> list[str]:
    """A tmp data dir holding two connections, and a stand-in credential loader."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    (tmp_path / "mysql-config.json").write_text(
        json.dumps({"connections": [PLANT, HISTORIAN]}), encoding="utf-8"
    )
    names: list[str] = []

    def stand_in(name: str) -> str:
        names.append(name)
        return SENTINEL_PASSWORD

    monkeypatch.setattr(introspect, "load_api_key", stand_in)
    return names


def test_list_prints_each_connection_and_never_reads_a_credential(
    asked: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    assert command.main(["list"]) == 0

    out, err = capsys.readouterr()
    assert out.splitlines() == [
        "PLANT host=db.plant.local port=3306 database=mes user=reader credential=plant-mysql",
        "HISTORIAN host=10.0.4.20 port=3307 database=history user=viewer "
        "credential=historian-mysql",
    ]
    assert err == ""
    assert asked == []


def test_list_opens_no_connection(asked: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    driver = RecordingDriver(ROWS)

    assert command.main(["list"], driver=driver) == 0

    assert len(capsys.readouterr().out.splitlines()) == 2
    assert driver.connects == []
    assert asked == []


def test_list_with_no_connections_says_so(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))

    assert command.main(["list"]) == 0

    assert capsys.readouterr().out == "No MySQL connections are registered on /config/mysql\n"


def test_introspect_prints_the_counts_and_the_file_key_and_writes_the_store(
    asked: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    driver = RecordingDriver(ROWS)

    assert command.main(["introspect", "PLANT"], driver=driver) == 0

    out, err = capsys.readouterr()
    assert out == "tables=2 views=1 columns=5 routines=2 file=mysql://PLANT/mes\n"
    assert err == ""
    assert asked == ["plant-mysql"]
    assert len(driver.connects) == 1
    assert driver.connections[0].closed is True
    connection = sqlite3.connect(graph_db_path())
    try:
        (count,) = connection.execute(
            "SELECT COUNT(*) FROM nodes WHERE file = ? AND project = ?",
            ("mysql://PLANT/mes", "PLANT"),
        ).fetchone()
    finally:
        connection.close()
    assert count == 11


def test_an_unknown_name_exits_1_naming_the_known_names_and_connects_nothing(
    asked: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    driver = RecordingDriver(ROWS)

    assert command.main(["introspect", "plant-db"], driver=driver) == 1

    out, err = capsys.readouterr()
    assert out == ""
    assert err == "error: no MySQL connection named 'plant-db'; known: PLANT, HISTORIAN\n"
    assert driver.connects == []
    assert asked == []


def test_an_unknown_name_with_nothing_registered_says_none_are_known(
    asked: list[str], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "mysql-config.json").unlink()
    driver = RecordingDriver(ROWS)

    assert command.main(["introspect", "PLANT"], driver=driver) == 1

    out, err = capsys.readouterr()
    assert out == ""
    assert err == "error: no MySQL connection named 'PLANT'; known: (none)\n"
    assert driver.connects == []
    assert asked == []


def test_a_name_matches_exactly_so_another_case_is_unknown(
    asked: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    driver = RecordingDriver(ROWS)

    assert command.main(["introspect", "plant"], driver=driver) == 1

    out, err = capsys.readouterr()
    assert out == ""
    assert err == "error: no MySQL connection named 'plant'; known: PLANT, HISTORIAN\n"
    assert driver.connects == []
    assert asked == []


def test_an_introspection_error_is_one_error_line_on_stderr_and_exit_1(
    asked: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    driver = RecordingDriver(ROWS, raise_on="query:tables")

    assert command.main(["introspect", "PLANT"], driver=driver) == 1

    out, err = capsys.readouterr()
    assert out == ""
    assert err == (
        "error: query:tables failed for MySQL connection 'PLANT' "
        "(reader@db.plant.local:3306/mes, credential 'plant-mysql')\n"
    )
    assert driver.connections[0].closed is True
    assert not graph_db_path().exists()


@pytest.mark.parametrize(
    "argv",
    [[], ["help"], ["introspect"], ["introspect", "PLANT", "extra"], ["list", "PLANT"], ["set"]],
)
def test_anything_else_prints_the_usage_and_exits_2(
    asked: list[str], capsys: pytest.CaptureFixture[str], argv: list[str]
) -> None:
    driver = RecordingDriver(ROWS)

    assert command.main(argv, driver=driver) == 2

    out, err = capsys.readouterr()
    assert out == ""
    assert err == USAGE
    assert driver.connects == []
    assert asked == []


def test_the_real_module_prints_the_usage_line_as_a_subprocess(tmp_path: Path) -> None:
    completed = subprocess.run(
        [sys.executable, "-m", "backend.app.mysql"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        timeout=60,
        env={**_environment(), "AUTOMATIONAI_DATA_DIR": str(tmp_path)},
        check=False,
    )

    assert completed.returncode == 2
    assert completed.stdout == ""
    assert completed.stderr.replace("\r\n", "\n") == USAGE


def _environment() -> dict[str, str]:
    import os

    return dict(os.environ)
