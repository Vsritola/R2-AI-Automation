"""Startup bootstrap logic for race-free dynamic ephemeral port allocation and IPC handshake."""

import json
import os
import socket
import sys

from backend.app.version import API_VERSION


def get_bound_socket_and_port(requested_port: int = 0) -> tuple[socket.socket, int]:
    """Bind a socket to 127.0.0.1 on requested_port (or ephemeral port 0) and hold the socket handle.

    Passing this socket directly to uvicorn prevents port-stealing race conditions.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    if sys.platform == "win32" and hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
        # On Windows, SO_REUSEADDR permits another local process to bind the
        # same address/port and steal or intercept the listener -- directly
        # under the bearer-token auth boundary. SO_EXCLUSIVEADDRUSE is the
        # correct Windows option to prevent local port hijacking.
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
    else:
        # POSIX behavior is unchanged: SO_REUSEADDR here only affects
        # TIME_WAIT reuse, not the hijack risk that exists on Windows.
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    sock.bind(("127.0.0.1", requested_port))
    actual_port = sock.getsockname()[1]
    return sock, actual_port


def emit_bootstrap_handshake(bound_port: int, api_version: str = API_VERSION) -> None:
    """Print single JSON bootstrap line to stdout for C# frontend process supervision."""
    handshake_data = {
        "port": bound_port,
        "pid": os.getpid(),
        "api_version": api_version,
    }
    sys.stdout.write(json.dumps(handshake_data) + "\n")
    sys.stdout.flush()
