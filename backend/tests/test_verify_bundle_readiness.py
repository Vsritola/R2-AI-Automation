"""The readiness wait in `installer/verify_bundle.py` -- `DEF-53`, block `P8R-E`.

`verify_bundle.py` issued its first HTTP request the instant the bootstrap
handshake named a port. But `bootstrap.py` binds that socket and returns without
calling `listen()`, and `main.py` publishes the port before `server.run()` hands
the socket to uvicorn -- so a `connect()` in that window is *refused*, not timed
out. CI run `32330158828` lost that race 27ms after the handshake with
`WinError 10061`, the first red run in this repository's ledger.

The wait added for it must fail *loudly*, because the failure mode of a fix like
this is worse than the bug: a retry loop with a generous timeout and a swallowed
error turns a genuinely broken bundle into a slow pass, which is `DEF-43` ("a
packaging check which does not *execute* the artifact proves nothing") over
again. Case 1 below is the one that pins that, and it is the reason this file
exists.

None of these tests build or run a bundle. A bound-but-not-listening socket
reproduces the exact `DEF-53` condition in three lines of stdlib, and a threaded
`http.server` stands in for a live backend -- spawning the real one would re-run
the very race this block removes and make the test as slow as the thing it
tests.
"""

import importlib.util
import socket
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
VERIFY_BUNDLE_PATH = REPO_ROOT / "installer" / "verify_bundle.py"


def _load_verify_bundle() -> Any:
    """Load `installer/verify_bundle.py` by path, not by import.

    `installer/` has no `__init__.py` and is not a package. Deliberately not
    `sys.path.insert` + `import verify_bundle`: preflight runs `mypy backend/`,
    which would follow that import into a file it has never type-checked;
    `mypy.ini` sets no `mypy_path` on purpose, so the remedy would be a new
    per-module override -- a change to a gate's configuration to accommodate a
    test. `spec_from_file_location` follows nothing and types as `Any`, leaving
    `mypy.ini` untouched.

    Importing the module starts nothing: its body is constants, a class and
    function definitions, `main()` is guarded by `if __name__ == "__main__"`,
    and the one `sys.path` mutation lives inside `bundle_paths()`, which runs
    only when called.
    """
    spec = importlib.util.spec_from_file_location(
        "verify_bundle_under_test", VERIFY_BUNDLE_PATH
    )
    assert spec is not None and spec.loader is not None, (
        f"could not load {VERIFY_BUNDLE_PATH}"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


verify_bundle = _load_verify_bundle()


class _HealthHandler(BaseHTTPRequestHandler):
    """Answers 200 on `/health` and nothing else. Stands in for a live backend."""

    def do_GET(self) -> None:
        if self.path != "/health":
            self.send_error(404)
            return
        payload = b'{"status": "ok", "service": "AutomationAI Backend"}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format: str, *args: Any) -> None:
        """Silence the per-request stderr line; it is noise in test output."""


def _bound_but_not_listening() -> tuple[socket.socket, int]:
    """The exact `DEF-53` condition: a port that is bound and refuses connects.

    `listen()` is never called -- that omission is the whole point, and it is
    what `bootstrap.py` does before the handshake is emitted.
    """
    holder = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    holder.bind(("127.0.0.1", 0))
    return holder, holder.getsockname()[1]


def _long_lived_process() -> subprocess.Popen[str]:
    """A child that stays alive, so `poll()` is None and the wait keeps polling."""
    return subprocess.Popen(
        [sys.executable, "-c", "import time; time.sleep(120)"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )


def test_wait_until_serving_fails_loudly_at_its_deadline() -> None:
    """Red case: nothing ever accepts, so the wait must raise -- not pass slowly.

    This is the falsification test. If it ever stops raising, the readiness wait
    has become unfalsifiable and a dead bundle can report success.
    """
    holder, port = _bound_but_not_listening()
    process = _long_lived_process()
    try:
        started = time.monotonic()
        with pytest.raises(verify_bundle.CheckFailure) as excinfo:
            verify_bundle.wait_until_serving(
                f"http://127.0.0.1:{port}", process, time.monotonic() + 1.0
            )
        elapsed = time.monotonic() - started
        message = str(excinfo.value)

        assert str(port) in message, message
        assert "never served" in message, message
        # The cause has to survive into the message. A bare "timed out" with the
        # underlying refusal swallowed is what makes a readiness failure
        # unreadable -- and unreadability is what made run 32330158828 hard.
        assert "Last error" in message, message
        assert "Last error: None" not in message, message
        # It retried rather than failing on the first refusal...
        assert elapsed >= 0.5, elapsed
        # ...and it stopped at the deadline it was given, not at the module
        # constant. That is what keeps this test one second instead of thirty.
        assert elapsed < 10, elapsed
    finally:
        process.kill()
        process.wait(timeout=30)
        holder.close()


def test_wait_until_serving_returns_once_health_answers() -> None:
    """Green case: a server answering 200 on `/health` is detected promptly."""
    server = HTTPServer(("127.0.0.1", 0), _HealthHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    process = _long_lived_process()
    try:
        started = time.monotonic()
        verify_bundle.wait_until_serving(
            f"http://127.0.0.1:{server.server_port}",
            process,
            time.monotonic() + 30.0,
        )
        assert time.monotonic() - started < 10
    finally:
        process.kill()
        process.wait(timeout=30)
        server.shutdown()
        server.server_close()
        thread.join(timeout=30)


def test_wait_until_serving_exits_early_when_the_child_died() -> None:
    """A dead bundle fails *fast*, naming the exit code -- not after the deadline.

    This is the case the whole deadline argument rests on: because every failure
    except a genuine hang leaves the wait immediately, the size of
    `HEALTH_TIMEOUT_SECONDS` is low-stakes. The deadline here is 300s and the
    wait must raise in a fraction of that.
    """
    holder, port = _bound_but_not_listening()
    process = subprocess.Popen(
        [sys.executable, "-c", "raise SystemExit(3)"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    process.wait(timeout=60)
    try:
        started = time.monotonic()
        with pytest.raises(verify_bundle.CheckFailure) as excinfo:
            verify_bundle.wait_until_serving(
                f"http://127.0.0.1:{port}", process, time.monotonic() + 300.0
            )
        elapsed = time.monotonic() - started
        message = str(excinfo.value)

        assert "exited with code 3" in message, message
        assert elapsed < 10, elapsed
    finally:
        holder.close()


def test_main_records_six_results_and_keeps_the_five_that_existed() -> None:
    """The readiness rung is an addition, never a substitution.

    Exit criterion 3: `main()` records 6 results and all 5 pre-existing ones
    survive unmodified. Read off the source rather than by running `main()`,
    which needs a built bundle. A regex proves the file *says* these things; the
    bundle is exercised only by CI's `installer-manifest-build` job.
    """
    source = VERIFY_BUNDLE_PATH.read_text(encoding="utf-8")

    for label in (
        "ui/ shipped in bundle",
        "prompts/ shipped in bundle",
        "process starts and emits handshake",
        "GET /ui serves the packaged page",
        "prompt template resolves inside the bundle",
        "backend accepts connections and serves /health",
    ):
        assert label in source, f"missing result label: {label}"

    # The wait runs before the first assertion request, inside `if base_url:` --
    # not inside `http_request`, which is shared with `/shutdown` and would
    # retry a legitimate 4xx, and not inside `assert_ui_served`, which would
    # report a readiness failure under the wrong assertion's name. Anchored
    # inside that block: searching the whole file would match the `def` instead
    # of the call and pass no matter where the call actually sits.
    main_block = source[source.index("        if base_url:") :]
    assert main_block.index("wait_until_serving(") < main_block.index(
        "assert_ui_served(base_url)"
    ), "the readiness wait must run before the first assertion request"

    # Standard library only -- the property `http_request`'s docstring defends,
    # and the one a session copying `test_bootstrap_port.py` verbatim breaks.
    # Matched on the import statements, not the bare names: that docstring
    # discusses `httpx` and `requests` by name, so a naive substring search here
    # would fail against the file's own prose.
    assert "import httpx" not in source
    assert "import requests" not in source
    assert "def http_request(" in source
