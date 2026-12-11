"""Occupied-port drill: proves the backend never hardcodes a port and always
serves on the ephemeral port it actually bound, even while another port is
held open by an unrelated process. Demonstrates blueprint acceptance
criterion 5 (Milestone 1)."""

import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx

from backend.app.bootstrap import get_bound_socket_and_port
from backend.app.version import API_VERSION

REPO_ROOT = Path(__file__).resolve().parent.parent.parent



def test_get_bound_socket_and_port_avoids_occupied_port():
    """Unit level: an unrelated held-open port does not collide with an ephemeral request."""
    holder = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    holder.bind(("127.0.0.1", 0))
    occupied_port = holder.getsockname()[1]

    sock = None
    try:
        sock, actual_port = get_bound_socket_and_port(0)
        assert actual_port > 0
        assert actual_port != occupied_port
    finally:
        holder.close()
        if sock is not None:
            sock.close()


def test_real_backend_process_binds_different_port_than_occupied():
    """Cross process level: spawn the real backend with PORT=0 while a port is
    held open, and prove the reported port differs and the backend actually
    serves /health on it."""
    holder = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    holder.bind(("127.0.0.1", 0))
    occupied_port = holder.getsockname()[1]

    process = None
    try:
        env = {
            **os.environ,
            "PORT": "0",
            "AUTOMATIONAI_IPC_TOKEN": "occupied-port-drill-token",
        }
        process = subprocess.Popen(
            [sys.executable, "-m", "backend.app.main"],
            cwd=str(REPO_ROOT),
            env=env,
            stdout=subprocess.PIPE,
            text=True,
        )

        assert process.stdout is not None
        deadline = time.monotonic() + 30
        line = ""
        while time.monotonic() < deadline:
            line = process.stdout.readline()
            if line:
                break
            time.sleep(0.1)

        assert line, "Backend produced no stdout handshake line within 30 seconds."

        handshake = json.loads(line)
        assert "port" in handshake
        assert "pid" in handshake
        assert "api_version" in handshake

        reported_port = handshake["port"]
        assert reported_port != occupied_port

        # The bootstrap handshake is emitted as soon as the socket is bound,
        # but the socket only starts listen()-ing once uvicorn.Server.run()
        # actually starts up, which happens after the handshake line is
        # printed. Poll with a bounded retry to avoid a race against that
        # narrow startup window, matching the same pattern BackendSupervisor
        # already uses in the C# client (VerifyBackendReadiness).
        health_deadline = time.monotonic() + 10
        response = None
        last_error: Exception | None = None
        while time.monotonic() < health_deadline:
            try:
                response = httpx.get(f"http://127.0.0.1:{reported_port}/health", timeout=2)
                break
            except httpx.ConnectError as exc:
                last_error = exc
                time.sleep(0.2)

        assert response is not None, f"Backend never became reachable on /health: {last_error}"
        assert response.status_code == 200

    finally:
        holder.close()
        if process is not None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)


def test_bound_socket_sets_correct_option_for_current_platform():
    """Verify the socket option set by get_bound_socket_and_port matches the
    current platform: SO_EXCLUSIVEADDRUSE on Windows (prevents local port
    hijacking under the auth boundary), SO_REUSEADDR elsewhere (unchanged
    POSIX behavior)."""
    sock, _ = get_bound_socket_and_port(0)
    try:
        if sys.platform == "win32" and hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            value = sock.getsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE)
            assert value != 0
        else:
            value = sock.getsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR)
            assert value != 0
    finally:
        sock.close()


def test_bootstrap_handshake_default_api_version_matches_contract_constant():
    """Verify emit_bootstrap_handshake's default api_version equals the
    single-sourced API_VERSION constant, not a hardcoded literal."""
    from backend.app.bootstrap import emit_bootstrap_handshake
    import inspect

    signature = inspect.signature(emit_bootstrap_handshake)
    default_api_version = signature.parameters["api_version"].default
    assert default_api_version == API_VERSION


def test_backend_process_exits_nonzero_without_session_token():
    """Cross-process proof of the fail-closed startup guard: launching the
    real backend with a scrubbed environment (no AUTOMATIONAI_IPC_TOKEN, no
    AUTOMATIONAI_DEV_NO_AUTH opt-in) must exit non-zero before binding any
    socket, rather than silently serving an unauthenticated API."""
    scrubbed_env = {
        key: value
        for key, value in os.environ.items()
        if key not in ("AUTOMATIONAI_IPC_TOKEN", "AUTOMATIONAI_DEV_NO_AUTH")
    }
    # PATH (and on Windows, SYSTEMROOT) must survive so the interpreter and
    # its DLL dependencies can actually launch.
    if "PATH" not in scrubbed_env and "PATH" in os.environ:
        scrubbed_env["PATH"] = os.environ["PATH"]
    if sys.platform == "win32" and "SYSTEMROOT" in os.environ:
        scrubbed_env["SYSTEMROOT"] = os.environ["SYSTEMROOT"]

    result = subprocess.run(
        [sys.executable, "-m", "backend.app.main"],
        cwd=str(REPO_ROOT),
        env=scrubbed_env,
        capture_output=True,
        text=True,
        timeout=15,
    )

    assert result.returncode != 0
    assert "AUTOMATIONAI_IPC_TOKEN" in result.stderr


