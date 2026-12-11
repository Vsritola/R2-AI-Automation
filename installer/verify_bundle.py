"""Execute the packaged backend and prove it can actually serve.

`DEF-43` (block `P6-A`, decision `0055` decision 6): every check that existed
passed on a bundle that could not start. `build_backend.py` exits 0 because
PyInstaller genuinely succeeds -- the bundle is built correctly, it is simply
incomplete -- and `0054`'s "outputs exist and are non-empty" assertion passes on
an 8.1 MB executable that dies at import. Preflight never reads `installer/**`
at all. Nothing anywhere ran the thing.

So this script does the one thing none of those do: it **starts the packaged
executable** and asserts against the running process. It is the only check in the
repository that can observe a missing `--add-data`, because a missing data
directory has no symptom until something imports or reads it.

The four assertions, and the specific failure each one is the only witness to:

1. **The process stays alive past import and binds a port.** `main.py:165` mounts
   `_DeterministicStaticFiles(directory=UI_DIR)`, and `StaticFiles` validates its
   directory in `__init__` -- at import, before the socket is bound. A missing
   `ui/` is therefore instant and total, not a 404 at request time.
2. **It emits the bootstrap handshake** (`bootstrap.py`, `emit_bootstrap_handshake`):
   one JSON object on stdout carrying `port`, `pid` and `api_version`. This is the
   contract the C# supervisor reads, so a bundle that cannot emit it cannot be
   launched by the product even if it would otherwise run.
3. **`GET /ui` returns 200 with non-empty HTML.** This is the witness for
   `--add-data` of `backend/app/ui/`. It is deliberately unauthenticated
   (`0028` decision 1: the token is header-only and a browser navigating to a URL
   sends no header).
4. **The prompt template resolves from inside the bundle.** This is the witness for
   `--add-data` of `backend/prompts/`, and it has no symptom at all until (1) is
   fixed -- which is why fixing only the first argument yields a backend that
   starts and then fails at the one thing the product exists to do.
5. **It is actually accepting connections before (3) and (4) are attempted.**
   `bootstrap.py` binds the socket and returns without ever calling `listen()`,
   and `main.py` emits the handshake before `server.run()` -- so the port is
   announced while nothing is accepting on it yet, and a request issued inside
   that window is *refused*, not timed out. This witness fires between (2) and
   (3). It exists so that a bundle which binds but never serves is reported as
   its own failure rather than libelling (3) and (4), which is exactly how run
   `32330158828` read: both HTTP assertions failed and neither was the fault.
   `DEF-53`.

Assertion 4 makes **no model call**. `POST /context/preview` renders
`render_generate_st_prompt()` off disk (`routes/context.py:105`) and prices a
context bundle locally; it never reaches a provider. So a failure there cannot be
"provider not configured" -- the distinction the block brief requires -- and the
response body is inspected for the template-read error text as well, so a failure
says which of the two it was. A filesystem assertion runs alongside it: the
filesystem check proves the file was **shipped**, the request proves the backend
can **resolve** it, and only the pair rules out a correct `--add-data` aimed at
the wrong destination.

Run from the repository root, after `build_backend.py`:

    python installer/verify_bundle.py

Exits 0 if every assertion holds, 1 otherwise, printing each result. Intended to
run in CI's `installer-manifest-build` job, immediately after the bundle is
built: that job already builds the bundle, so the check costs one process launch,
and no local gate reads `installer/**` or `.github/workflows/**`.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

# Generous enough for a cold start on a loaded CI runner, short enough that a
# hung bundle fails the job rather than burning the six-hour limit.
HANDSHAKE_TIMEOUT_SECONDS = 90
REQUEST_TIMEOUT_SECONDS = 30
SHUTDOWN_GRACE_SECONDS = 20

# How long to wait for the bound port to start accepting (`DEF-53`). Above the
# product's own 20s (`BackendSupervisor.HealthTimeout`) and the test suite's 10s
# (`test_bootstrap_port.py`), well under HANDSHAKE_TIMEOUT_SECONDS. The value is
# low-stakes on purpose: with the child-death early exit in `wait_until_serving`,
# this deadline is only ever *reached* when the process is alive and has never
# accepted -- a genuine hang. Every other failure leaves the wait immediately, so
# a dead bundle still fails fast and a healthy one never comes near the limit.
HEALTH_TIMEOUT_SECONDS = 30

# The backend fails closed without a token (`main.py`, TOKEN_ENV check before the
# socket is bound), so the check must supply one. This is a per-run literal for a
# process this script starts and stops itself, never a stored credential.
# `AUTOMATIONAI_DEV_NO_AUTH=1` is deliberately NOT used: `0055` decision 3
# refuses it, and a check that disables auth would stop exercising the real
# startup path.
VERIFY_TOKEN = "verify-bundle-local-check-token"

PROMPT_TEMPLATE_FILENAME = "generate_st.md"
UI_INDEX_FILENAME = "index.html"

# The verification engine `build_backend.py` stages into the bundle's `bin/`
# (`P14-B`, decision `0107` decision 4). It gets a shipped-file assertion and
# nothing more: this script must not execute it. The engine is not reached by any
# request the backend serves yet -- `P14-F` wires it -- so there is no process
# assertion that could witness it, and running a third-party binary here would be
# testing NuSMV rather than testing the bundle.
ENGINE_FILENAME = "NuSMV.exe"


class CheckFailure(Exception):
    """An assertion this script exists to make did not hold."""


def bundle_paths() -> tuple[Path, Path]:
    """Locate the bundle from `build_backend.py`, the one place it is defined."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import build_backend

    bundle_dir = build_backend.DIST_DIR / build_backend.BUNDLE_NAME
    return bundle_dir, bundle_dir / f"{build_backend.BUNDLE_NAME}.exe"


def find_in_bundle(bundle_dir: Path, filename: str) -> list[Path]:
    """Every copy of `filename` anywhere under the bundle.

    Searched by name rather than at a predicted path on purpose. PyInstaller's
    `--add-data` destination is resolved relative to `_internal`, and asserting a
    path this script guessed would only prove the guess self-consistent. Reporting
    what was actually found makes a wrong destination legible instead of silent.
    """
    return sorted(bundle_dir.rglob(filename))


def read_handshake(process: subprocess.Popen[str], deadline: float) -> dict[str, Any]:
    """Read the single JSON bootstrap line from the child's stdout.

    A reader thread is used because there is no portable way to poll a pipe with
    a timeout on Windows, and a bundle that dies at import produces no line at
    all -- the exact case this check exists for, so it must not block forever.
    """
    captured: list[str] = []

    def reader() -> None:
        assert process.stdout is not None
        for line in process.stdout:
            captured.append(line)

    thread = threading.Thread(target=reader, daemon=True)
    thread.start()

    while time.monotonic() < deadline:
        for line in list(captured):
            stripped = line.strip()
            if not stripped.startswith("{"):
                continue
            try:
                payload = json.loads(stripped)
            except json.JSONDecodeError:
                continue
            if isinstance(payload, dict) and "port" in payload:
                return payload
        if process.poll() is not None:
            break
        time.sleep(0.2)

    exit_code = process.poll()
    raise CheckFailure(
        "no bootstrap handshake line was emitted"
        + (
            f"; the process had already exited with code {exit_code}"
            if exit_code is not None
            else f"; the process was still alive after {HANDSHAKE_TIMEOUT_SECONDS}s"
        )
        + f". stdout so far: {''.join(captured)!r}"
    )


def http_request(
    url: str,
    *,
    method: str = "GET",
    token: str | None = None,
    body: bytes | None = None,
) -> tuple[int, bytes]:
    """One request, returning `(status, body)` for error responses too.

    `urllib` from the standard library rather than `httpx` or `requests`: this
    script runs in CI's installer job, whose dependency set is the two hashed
    lock files, and a check that needs its own dependency is a check that can
    fail for reasons unrelated to the bundle.
    """
    request = urllib.request.Request(url, method=method, data=body)
    if token is not None:
        request.add_header("Authorization", f"Bearer {token}")
    if body is not None:
        request.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as res:
            return res.status, res.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def assert_handshake_shape(handshake: dict[str, Any]) -> None:
    missing = [key for key in ("port", "pid", "api_version") if key not in handshake]
    if missing:
        raise CheckFailure(
            f"handshake is missing required key(s) {missing}: {handshake!r}"
        )
    if not isinstance(handshake["port"], int) or handshake["port"] <= 0:
        raise CheckFailure(f"handshake port is not a bound port: {handshake!r}")


def wait_until_serving(
    base_url: str, process: subprocess.Popen[str], deadline: float
) -> None:
    """Block until the packaged backend actually accepts and answers `/health`.

    `DEF-53`. The handshake announces the port as soon as it is *bound*:
    `bootstrap.py` calls `sock.bind()` and `sock.getsockname()` and returns
    without ever calling `listen()`, `main.py` publishes that port, and only
    then does `server.run(sockets=[sock])` hand the socket to uvicorn, which
    listens inside it. A `connect()` against a bound-but-not-listening socket is
    *refused* -- `WSAECONNREFUSED`, surfacing on Windows as `WinError 10061`. So
    the window is structural and exists on every run; the check had simply won
    that race eleven times before run `32330158828` lost it, 27ms after the
    handshake.

    The bind-before-handshake ordering is deliberate and correct -- it is what
    prevents port stealing, and the C# supervisor must read the handshake to
    *learn* the port before it can poll anything at all -- so the gap is the
    price of a sound design and the fix belongs entirely on this, the client,
    side.

    Deliberately the same shape as the two waits this repository already has:
    `backend/tests/test_bootstrap_port.py`, which carries the diagnosis in a
    comment, and `BackendSupervisor.VerifyBackendReadiness` in the C# client.
    `/health` is what both of those poll, and `main.py` includes it as the only
    router without the bearer-token dependency, commented "unprotected for
    ping/readiness checks" -- so polling it is using the intended contract
    rather than inventing one. `http_request` is reused unchanged, which keeps
    the standard-library-only property this file's docstring defends.

    `deadline` is an absolute `time.monotonic()` value rather than a duration
    read from HEALTH_TIMEOUT_SECONDS in here, matching `read_handshake`. The
    constant is applied once, at the call site. That is what lets the
    falsification test drive the failure path in a second instead of thirty.

    This raises rather than returning a flag, keeps the last error, and exits
    early when the child dies -- a swallowed error or an unbounded retry here
    would convert a genuine packaging break into a slow pass, which is `DEF-43`
    ("a packaging check which does not *execute* the artifact proves nothing")
    wearing new clothes.
    """
    started = time.monotonic()
    last_error: Exception | None = None

    while time.monotonic() < deadline:
        exit_code = process.poll()
        if exit_code is not None:
            raise CheckFailure(
                f"the packaged backend exited with code {exit_code} after "
                f"{time.monotonic() - started:.1f}s, while waiting for it to serve "
                f"{base_url}/health. Last error: {last_error!r}"
            )
        try:
            status_code, body = http_request(f"{base_url}/health")
        except OSError as exc:
            last_error = exc
        else:
            if status_code == 200:
                return
            last_error = CheckFailure(
                f"GET /health returned {status_code}, expected 200. "
                f"body: {body[:200]!r}"
            )
        time.sleep(0.2)

    raise CheckFailure(
        f"the packaged backend never served {base_url}/health within "
        f"{time.monotonic() - started:.1f}s. The process is still running, so the "
        f"port was bound but never accepted. Last error: {last_error!r}"
    )


def assert_ui_served(base_url: str) -> None:
    status_code, body = http_request(f"{base_url}/ui")
    if status_code != 200:
        raise CheckFailure(
            f"GET /ui returned {status_code}, expected 200. "
            f"body: {body[:400]!r}. This is the witness for --add-data of "
            "backend/app/ui/."
        )
    if not body.strip():
        raise CheckFailure("GET /ui returned 200 with an empty body")
    if b"<" not in body:
        raise CheckFailure(f"GET /ui returned 200 but no HTML: {body[:200]!r}")


def assert_prompt_template_resolves(base_url: str) -> None:
    """Prove the running backend can read its prompt template off disk.

    `POST /context/preview` renders `render_generate_st_prompt()` and never calls
    a provider, so this cannot fail for want of an API key.
    """
    status_code, body = http_request(
        f"{base_url}/context/preview",
        method="POST",
        token=VERIFY_TOKEN,
        body=b"{}",
    )
    text = body.decode("utf-8", errors="replace")
    if status_code == 200:
        return
    lowered = text.lower()
    if "prompt template" in lowered or PROMPT_TEMPLATE_FILENAME in lowered:
        raise CheckFailure(
            "the packaged backend cannot read its prompt template -- this is the "
            f"witness for --add-data of backend/prompts/. Response {status_code}: "
            f"{text[:600]}"
        )
    raise CheckFailure(
        f"POST /context/preview returned {status_code}, expected 200, and the "
        f"body does not name a prompt-template failure: {text[:600]}"
    )


def stop_backend(process: subprocess.Popen[str], base_url: str) -> None:
    """Ask the backend to exit the way the product does, then make sure it did."""
    try:
        http_request(f"{base_url}/shutdown", method="POST", token=VERIFY_TOKEN)
    except OSError:
        pass
    try:
        process.wait(timeout=SHUTDOWN_GRACE_SECONDS)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=SHUTDOWN_GRACE_SECONDS)


def main() -> int:
    bundle_dir, exe_path = bundle_paths()
    print(f"Bundle:     {bundle_dir}")
    print(f"Executable: {exe_path}")

    if not exe_path.exists():
        print(f"FAIL: no bundle at {exe_path}. Run installer/build_backend.py first.")
        return 1

    failures: list[str] = []
    results: list[tuple[str, str]] = []

    def record(name: str, error: Exception | None) -> None:
        if error is None:
            results.append((name, "PASS"))
        else:
            results.append((name, f"FAIL: {error}"))
            failures.append(name)

    # Shipped-file assertions first: they cost nothing, and when the process
    # assertions below fail they say whether the cause is a file that never
    # made it into the bundle or one that is present at an unreachable path.
    for label, filename in (
        ("ui/ shipped in bundle", UI_INDEX_FILENAME),
        ("prompts/ shipped in bundle", PROMPT_TEMPLATE_FILENAME),
        ("NuSMV engine shipped in bundle", ENGINE_FILENAME),
    ):
        found = find_in_bundle(bundle_dir, filename)
        if found:
            relative = [str(p.relative_to(bundle_dir)) for p in found]
            print(f"  found {filename}: {relative}")
            record(label, None)
        else:
            record(label, CheckFailure(f"no {filename} anywhere under {bundle_dir}"))

    with tempfile.TemporaryDirectory(prefix="verify-bundle-") as workdir:
        environment = dict(os.environ)
        environment["AUTOMATIONAI_IPC_TOKEN"] = VERIFY_TOKEN
        environment["AUTOMATIONAI_DATA_DIR"] = workdir
        environment["PORT"] = "0"
        environment.pop("AUTOMATIONAI_DEV_NO_AUTH", None)

        process = subprocess.Popen(
            [str(exe_path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=environment,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        base_url = ""
        try:
            handshake = read_handshake(
                process, time.monotonic() + HANDSHAKE_TIMEOUT_SECONDS
            )
            assert_handshake_shape(handshake)
            base_url = f"http://127.0.0.1:{handshake['port']}"
            print(f"  handshake: {handshake}")
            record("process starts and emits handshake", None)
        except CheckFailure as exc:
            record("process starts and emits handshake", exc)
            assert process.stderr is not None
            stderr_text = process.stderr.read() if process.poll() is not None else ""
            if stderr_text:
                print("--- child stderr ---")
                print(stderr_text.strip()[-2000:])
                print("--- end child stderr ---")

        if base_url:
            # Its own rung, above the two request assertions and never folded
            # into either of them: "bound but never served" is a distinct
            # failure, and recording it as `GET /ui` would libel an assertion
            # that is in fact fine. The two below still run even when this one
            # fails -- they will fail too, and this rung now says why.
            try:
                wait_until_serving(
                    base_url, process, time.monotonic() + HEALTH_TIMEOUT_SECONDS
                )
                record("backend accepts connections and serves /health", None)
            except (CheckFailure, OSError) as exc:
                record("backend accepts connections and serves /health", exc)

            try:
                assert_ui_served(base_url)
                record("GET /ui serves the packaged page", None)
            except (CheckFailure, OSError) as exc:
                record("GET /ui serves the packaged page", exc)

            try:
                assert_prompt_template_resolves(base_url)
                record("prompt template resolves inside the bundle", None)
            except (CheckFailure, OSError) as exc:
                record("prompt template resolves inside the bundle", exc)

            stop_backend(process, base_url)
        else:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=SHUTDOWN_GRACE_SECONDS)

    print()
    print("=== verify_bundle results ===")
    for name, outcome in results:
        print(f"[{outcome.split(':')[0]}] {name}")
        if outcome.startswith("FAIL"):
            print(f"        {outcome[6:]}")

    if failures:
        print()
        print(f"FAILED: {len(failures)} of {len(results)} assertions -- {failures}")
        return 1
    print()
    print(f"OK: all {len(results)} assertions hold against the running bundle.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
