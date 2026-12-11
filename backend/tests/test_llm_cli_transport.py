"""The default CLI transport, exercised for real — `P2R-B`.

`test_llm_provider.py`'s module contract — "No test here makes a network
call, spawns a process, or needs a credential" — was `P2-A`'s exit-proof
posture and it stays. Its cost, named at the `P2R-A` promotion (decision
`0037` decision 3): `_run_cli` (`provider.py:342`), the runner every real
`AnthropicCliProvider` gets by default (`:428`), was exercised by no test at
all. This file is the deliberate exception. It spawns `sys.executable`
running a stub script that stands in for the installed CLI, and pins the
subprocess mechanics a hand-written runner cannot: encoding, pipe
round-trip, exit propagation, the kill-on-timeout, the minimal child
environment of `0029` decision 3, and the neutral working directory of
`DEF-36` (`0047`).

The CLI's *response envelope* stays pinned in `test_llm_provider.py`
(`CLI_SUCCESS_ENVELOPE`, captured from the installed tool); nothing here
re-states it.
"""

from __future__ import annotations

import json
import sys
import textwrap
from pathlib import Path

import pytest

from backend.app.llm.provider import ProviderUnavailableError, _run_cli

pytestmark = pytest.mark.anyio

#: Non-ASCII characters ride along deliberately: the prompt is fed to the
#: child as UTF-8 (`provider.py:371`) and an encoding regression would mangle
#: exactly the section-sign / degree-sign class of character ST sources use.
ROUND_TRIP_TEXT = 'system then user, one stdin blob § 25.5°C {"not": "argv"}'


@pytest.fixture(autouse=True)
def _data_dir_under_tmp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """`_run_cli` creates its neutral cwd under the data dir (`DEF-36`), so
    every spawn in this module is pointed at pytest's tmp tree first — the
    suite must never mkdir into the real per-user data directory."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path / "data"))


def _stub(tmp_path: Path, body: str) -> list[str]:
    """An argv running `body` as the stand-in CLI under `sys.executable`."""
    script = tmp_path / "stub_cli.py"
    script.write_text(textwrap.dedent(body), encoding="utf-8")
    return [sys.executable, str(script)]


async def test_stdin_stdout_and_returncode_round_trip(tmp_path: Path) -> None:
    """The prompt arrives intact as UTF-8 and stdout comes back verbatim."""
    argv = _stub(
        tmp_path,
        """
        import json, sys
        received = sys.stdin.buffer.read().decode("utf-8")
        sys.stdout.write(json.dumps({"echo": received}))
        """,
    )

    returncode, stdout, stderr = await _run_cli(argv, ROUND_TRIP_TEXT, 30.0)

    assert returncode == 0
    assert json.loads(stdout) == {"echo": ROUND_TRIP_TEXT}
    assert stderr == ""


async def test_a_nonzero_exit_propagates_with_stderr(tmp_path: Path) -> None:
    """Failure is reported, not raised: the caller owns the error mapping."""
    argv = _stub(
        tmp_path,
        """
        import sys
        sys.stdout.write("partial output")
        sys.stderr.write("stub exploded")
        raise SystemExit(3)
        """,
    )

    returncode, stdout, stderr = await _run_cli(argv, "ignored", 30.0)

    assert returncode == 3
    assert stdout == "partial output"
    assert "stub exploded" in stderr


async def test_timeout_kills_the_child_and_raises(tmp_path: Path) -> None:
    """The hard bound of `0029` decision 3: expiry terminates, then raises."""
    argv = _stub(
        tmp_path,
        """
        import time
        time.sleep(30)
        """,
    )

    with pytest.raises(ProviderUnavailableError, match="did not answer within"):
        await _run_cli(argv, "never answered", 1.0)


async def test_the_child_environment_is_minimal_and_carries_no_ipc_token(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0029` decision 3: the child never gets `AUTOMATIONAI_IPC_TOKEN`.

    The token is planted in the parent first, so a regression to an inherited
    environment fails the assertion rather than passing by absence.
    """
    sentinel = "p2rb-transport-sentinel-must-not-cross"
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", sentinel)
    argv = _stub(
        tmp_path,
        """
        import json, os, sys
        sys.stdout.write(json.dumps({
            "has_ipc_token": "AUTOMATIONAI_IPC_TOKEN" in os.environ,
            "has_path": "PATH" in os.environ,
        }))
        """,
    )

    returncode, stdout, stderr = await _run_cli(argv, "", 30.0)

    assert returncode == 0
    assert json.loads(stdout) == {"has_ipc_token": False, "has_path": True}
    assert sentinel not in stdout and sentinel not in stderr


async def test_the_child_runs_from_the_neutral_data_dir_cwd_not_the_backends(
    tmp_path: Path,
) -> None:
    """`DEF-36`: the delegated CLI must never inherit the backend's cwd.

    A backend started with no cwd override hands the child its own working
    directory; from a development checkout that is this repository, whose
    tracked `.claude/settings.json` carries a blocking Stop hook — it fired
    inside every delegated call and displaced the model's JSON answer from
    the CLI envelope's `result` field. The stub reports its own cwd: it must
    be the data directory's `llm/cwd`, created on demand, and never this
    test process's working directory.
    """
    argv = _stub(
        tmp_path,
        """
        import json, os, sys
        sys.stdout.write(json.dumps({"cwd": os.getcwd()}))
        """,
    )

    returncode, stdout, stderr = await _run_cli(argv, "", 30.0)

    assert returncode == 0
    reported = Path(json.loads(stdout)["cwd"])
    assert reported == (tmp_path / "data" / "llm" / "cwd").resolve()
    assert reported != Path.cwd()
    assert reported.is_dir()
