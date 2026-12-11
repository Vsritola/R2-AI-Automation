"""The measuring tool's census accepts a collected ending that is not a container.

Record `0180` (`P17-D`), discharging `0179`'s forward F7: before `P17-D`,
`backend/tools/measure_project.py` indexed its per-ending census by the three
container endings and raised `KeyError` on the first collected file with any
other ending. `P17-D` is the first row to collect one (`.csv`). No test pinned
the tool's corpus fields before this one.

`P17-E` (record `0184`) adds the second case: a `.sql` file beside a
container is reported on its own line too. `P17-E`'s row had carried the
`KeyError` clause forward from `0179` F7 after `P17-D` had already removed the
cause; the case is the mechanical proof that no fix was owed. `P17-F` (record
`0188`) adds the third, for a `.cpp` file, for the same reason: its row had
carried the same stale clause. `P17-G` (record `0190`) adds the fourth, for a
`.cs` file, for the same reason again.

`measure()` changes the working directory and the projects root itself, so
both are set through `monkeypatch` first and restored after.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from backend.app.graph.project_walk import PROJECTS_DIR_ENV, SOURCE_SUFFIXES
from backend.tools.measure_project import Report, measure

REPO_ROOT = Path(__file__).resolve().parents[2]


def fields(report: Report) -> list[tuple[str, str]]:
    """Every `label: value` line, the label with its padding removed."""
    pairs = []
    for line in report.lines:
        label, separator, value = line.partition(": ")
        if separator:
            pairs.append((label.rstrip(), value))
    return pairs


def test_the_census_counts_one_container_and_reports_the_csv_on_its_own_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv(PROJECTS_DIR_ENV, ".")
    plant = tmp_path / "plant"
    plant.mkdir()
    shutil.copyfile(REPO_ROOT / "testdata" / "st" / "FB_Pump.TcPOU", plant / "FB_Pump.TcPOU")
    shutil.copyfile(
        REPO_ROOT / "testdata" / "intouch" / "TagExport.csv", plant / "TagExport.csv"
    )

    report = Report()
    measure(plant, report)
    pairs = fields(report)
    labels = [label for label, _value in pairs]
    value = dict(pairs)

    assert value["FILES_UNDER_ROOT"] == "2"
    assert value["CONTAINERS_FOUND"] == "1"
    assert value["FILES_NOT_CONTAINERS"] == "1"

    first = labels.index("  " + SOURCE_SUFFIXES[0])
    assert pairs[first : first + 4] == [
        ("  .TcPOU", "1"),
        ("  .TcDUT", "0"),
        ("  .TcGVL", "0"),
        ("  .csv (collected, not a container)", "1"),
    ]
    assert labels[first + 4] == "FILES_NOT_CONTAINERS"

    decoded = sum(
        int(value[label])
        for label in ("DECODE_UTF8_SIG_OK", "DECODE_FELL_BACK_CP1252", "DECODE_LOSSY")
    )
    assert decoded == 1
    assert value["FILES_COLLECTED"] == "2"
    assert value["FILES_INDEXED"] == "2"


def test_the_census_reports_a_sql_file_on_its_own_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv(PROJECTS_DIR_ENV, ".")
    plant = tmp_path / "plant"
    plant.mkdir()
    shutil.copyfile(REPO_ROOT / "testdata" / "st" / "FB_Pump.TcPOU", plant / "FB_Pump.TcPOU")
    shutil.copyfile(REPO_ROOT / "testdata" / "sql" / "schema.sql", plant / "schema.sql")

    report = Report()
    measure(plant, report)
    pairs = fields(report)
    labels = [label for label, _value in pairs]
    value = dict(pairs)

    assert value["FILES_UNDER_ROOT"] == "2"
    assert value["CONTAINERS_FOUND"] == "1"
    assert value["FILES_NOT_CONTAINERS"] == "1"

    first = labels.index("  " + SOURCE_SUFFIXES[0])
    assert pairs[first : first + 4] == [
        ("  .TcPOU", "1"),
        ("  .TcDUT", "0"),
        ("  .TcGVL", "0"),
        ("  .sql (collected, not a container)", "1"),
    ]
    assert labels[first + 4] == "FILES_NOT_CONTAINERS"
    assert value["FILES_COLLECTED"] == "2"
    assert value["FILES_INDEXED"] == "2"


def test_the_census_reports_a_cpp_file_on_its_own_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`P17-F` (record `0188`): a `.cpp` beside a container is reported on its
    own line -- the mechanical proof that the row's `KeyError` clause was stale."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv(PROJECTS_DIR_ENV, ".")
    plant = tmp_path / "plant"
    plant.mkdir()
    shutil.copyfile(REPO_ROOT / "testdata" / "st" / "FB_Pump.TcPOU", plant / "FB_Pump.TcPOU")
    shutil.copyfile(REPO_ROOT / "testdata" / "cpp" / "plant.cpp", plant / "plant.cpp")

    report = Report()
    measure(plant, report)
    pairs = fields(report)
    labels = [label for label, _value in pairs]
    value = dict(pairs)

    assert value["FILES_UNDER_ROOT"] == "2"
    assert value["CONTAINERS_FOUND"] == "1"
    assert value["FILES_NOT_CONTAINERS"] == "1"

    first = labels.index("  " + SOURCE_SUFFIXES[0])
    assert pairs[first : first + 4] == [
        ("  .TcPOU", "1"),
        ("  .TcDUT", "0"),
        ("  .TcGVL", "0"),
        ("  .cpp (collected, not a container)", "1"),
    ]
    assert labels[first + 4] == "FILES_NOT_CONTAINERS"
    assert value["FILES_COLLECTED"] == "2"
    assert value["FILES_INDEXED"] == "2"


def test_the_census_reports_a_cs_file_on_its_own_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`P17-G` (record `0190`): a `.cs` beside a container is reported on its
    own line -- the mechanical proof that the row's `KeyError` clause was stale."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv(PROJECTS_DIR_ENV, ".")
    plant = tmp_path / "plant"
    plant.mkdir()
    shutil.copyfile(REPO_ROOT / "testdata" / "st" / "FB_Pump.TcPOU", plant / "FB_Pump.TcPOU")
    shutil.copyfile(REPO_ROOT / "testdata" / "csharp" / "Conveyor.cs", plant / "Conveyor.cs")

    report = Report()
    measure(plant, report)
    pairs = fields(report)
    labels = [label for label, _value in pairs]
    value = dict(pairs)

    assert value["FILES_UNDER_ROOT"] == "2"
    assert value["CONTAINERS_FOUND"] == "1"
    assert value["FILES_NOT_CONTAINERS"] == "1"

    first = labels.index("  " + SOURCE_SUFFIXES[0])
    assert pairs[first : first + 4] == [
        ("  .TcPOU", "1"),
        ("  .TcDUT", "0"),
        ("  .TcGVL", "0"),
        ("  .cs (collected, not a container)", "1"),
    ]
    assert labels[first + 4] == "FILES_NOT_CONTAINERS"
    assert value["FILES_COLLECTED"] == "2"
    assert value["FILES_INDEXED"] == "2"
