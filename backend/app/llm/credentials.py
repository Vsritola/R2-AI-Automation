"""DPAPI-protected storage for outbound provider credentials (decision `0029`).

Decision `0029` decision 1 is safety-critical and binding on this module:

- A provider API key is **never** read from an environment variable and never
  written anywhere in plaintext. `BLUEPRINT_V2_4.md:55` promised "secrets
  encrypted with Windows DPAPI - never plaintext" and `0017` seam 13 kept the
  promise; before this module nothing implemented it.
- There is **no** environment-variable fallback. A fallback would silently
  reintroduce the plaintext path this module exists to close, and would do it
  on exactly the machine where the store failed to open.
- The setup command never echoes the key and never accepts it as a
  command-line argument, where it would land in shell history and in the
  process table. It is read from a no-echo prompt or from stdin when piped.

The store lives under `resolve_data_dir()` - the directory
`frontend/AutomationAI/Services/BackendSupervisor.cs:102` already forwards -
so this module adds **no** new environment variable. `frontend/**` is frozen
(`0018`) and could not have forwarded a new one.

Run the setup command as::

    python -m backend.app.llm.credentials set openai
    python -m backend.app.llm.credentials list
    python -m backend.app.llm.credentials delete openai
"""

from __future__ import annotations

import ctypes
import sys
from ctypes import wintypes
from pathlib import Path

from backend.app.jobs import resolve_data_dir

#: Subdirectory of the data dir holding one ciphertext file per credential.
CREDENTIALS_DIRNAME = "credentials"

#: Extension used for a DPAPI ciphertext blob. Deliberately not `.key` or
#: `.pem`: those read as "plaintext secret" to anyone auditing the data dir,
#: and this file is not one.
CREDENTIAL_SUFFIX = ".dpapi"

#: Additional entropy mixed into every protect/unprotect call. This is not a
#: secret - it is in this file - and it is not meant to be one. It scopes the
#: ciphertext to this application, so a DPAPI blob produced by some other
#: program running as the same user cannot be dropped into the store and
#: decrypted as if it were ours.
_ENTROPY = b"AutomationAI/llm-provider-credential/v1"

#: Never show a UI. Without this a DPAPI call can block on a prompt when the
#: backend runs with no interactive desktop, which is how it runs under the
#: WPF supervisor.
_CRYPTPROTECT_UI_FORBIDDEN = 0x1


class CredentialError(Exception):
    """The credential store could not satisfy a request.

    Carries no credential value and no ciphertext, on purpose: this exception
    reaches log lines and error envelopes, and `0029` decision 1 forbids a
    credential appearing in either.
    """


class CredentialNotFoundError(CredentialError):
    """No credential is stored under the requested name.

    Distinct from `CredentialError` so a caller can tell "nothing configured
    yet" - the normal state under `0029` decision 4 - from "the store is
    present but broken".
    """


class _DataBlob(ctypes.Structure):
    _fields_ = (
        ("cbData", wintypes.DWORD),
        ("pbData", ctypes.POINTER(ctypes.c_char)),
    )

    @classmethod
    def from_bytes(cls, data: bytes) -> _DataBlob:
        buffer = ctypes.create_string_buffer(data, len(data))
        return cls(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char)))

    def to_bytes(self) -> bytes:
        return ctypes.string_at(self.pbData, self.cbData)


def _require_windows() -> None:
    if sys.platform != "win32":
        raise CredentialError(
            "DPAPI credential storage requires Windows; this backend targets "
            "Windows (decision 0018). No plaintext fallback exists by design "
            "(decision 0029 decision 1)."
        )


def _win32_last_error() -> int:
    """The calling thread's last Win32 error code, behind a platform guard.

    `ctypes.get_last_error` exists only on Windows in typeshed, so a bare
    call fails the Linux mypy leg that CI runs and the Windows-only local
    gate never can (DEF-39). The guard lets each leg check only the branch
    its platform can reach - nothing is silenced on either (decision
    `0051`). The non-Windows branch is unreachable in practice: every
    caller sits behind `_require_windows()`.
    """
    if sys.platform == "win32":
        return ctypes.get_last_error()
    raise CredentialError("win32 last-error codes exist only on Windows")


def _crypt32() -> ctypes.WinDLL:  # type: ignore[name-defined]
    return ctypes.WinDLL("crypt32", use_last_error=True)  # type: ignore[attr-defined]


def _kernel32() -> ctypes.WinDLL:  # type: ignore[name-defined]
    return ctypes.WinDLL("kernel32", use_last_error=True)  # type: ignore[attr-defined]


def _protect(plaintext: bytes) -> bytes:
    """Encrypt `plaintext` to the current user with DPAPI.

    Current-user scope, not machine scope: `CRYPTPROTECT_LOCAL_MACHINE` is
    deliberately not set, so the ciphertext is useless if copied to another
    machine or read by another account on this one.
    """
    _require_windows()
    blob_in = _DataBlob.from_bytes(plaintext)
    entropy = _DataBlob.from_bytes(_ENTROPY)
    blob_out = _DataBlob()

    ok = _crypt32().CryptProtectData(
        ctypes.byref(blob_in),
        None,
        ctypes.byref(entropy),
        None,
        None,
        _CRYPTPROTECT_UI_FORBIDDEN,
        ctypes.byref(blob_out),
    )
    if not ok:
        raise CredentialError(
            f"CryptProtectData failed (win32 error {_win32_last_error()})"
        )
    try:
        return blob_out.to_bytes()
    finally:
        _kernel32().LocalFree(blob_out.pbData)


def _unprotect(ciphertext: bytes) -> bytes:
    """Decrypt a blob produced by `_protect` for the current user."""
    _require_windows()
    blob_in = _DataBlob.from_bytes(ciphertext)
    entropy = _DataBlob.from_bytes(_ENTROPY)
    blob_out = _DataBlob()

    ok = _crypt32().CryptUnprotectData(
        ctypes.byref(blob_in),
        None,
        ctypes.byref(entropy),
        None,
        None,
        _CRYPTPROTECT_UI_FORBIDDEN,
        ctypes.byref(blob_out),
    )
    if not ok:
        raise CredentialError(
            "CryptUnprotectData failed (win32 error "
            f"{_win32_last_error()}); the stored credential was written "
            "by a different user or on a different machine"
        )
    try:
        return blob_out.to_bytes()
    finally:
        _kernel32().LocalFree(blob_out.pbData)


def credentials_dir() -> Path:
    """The directory holding credential ciphertext, resolved not cached.

    Resolved on every call rather than at import: `backend/tests/conftest.py`
    sets `AUTOMATIONAI_DATA_DIR` at import time, so a module-level constant
    would bind whatever the variable happened to be first
    (`backend/app/graph/runtime.py:21-51` records the same hazard).
    """
    return resolve_data_dir() / CREDENTIALS_DIRNAME


def _credential_path(name: str) -> Path:
    """Path for `name`, refusing anything that is not a bare identifier.

    The name reaches this function from a command line and could later reach
    it from a request payload. Rejecting separators here means a caller can
    never steer a write outside `credentials_dir()`.
    """
    if not name or not all(ch.isalnum() or ch in "-_" for ch in name):
        raise CredentialError(
            "credential name must be non-empty and contain only letters, "
            f"digits, hyphen or underscore; got {name!r}"
        )
    return credentials_dir() / f"{name}{CREDENTIAL_SUFFIX}"


def store_api_key(name: str, api_key: str) -> Path:
    """Encrypt `api_key` under `name` and return where the ciphertext landed.

    Overwrites an existing credential of the same name - rotation is the
    common case and refusing it would push users toward deleting by hand.
    """
    if not api_key:
        raise CredentialError("refusing to store an empty credential")

    path = _credential_path(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(_protect(api_key.encode("utf-8")))
    return path


def load_api_key(name: str) -> str:
    """Decrypt and return the credential stored under `name`.

    Raises:
        CredentialNotFoundError: if nothing is stored under that name. This is
            the normal state on a machine that has never been configured, and
            `0029` decision 4 makes it a per-call error rather than a startup
            failure.
        CredentialError: if the store exists but cannot be read.
    """
    path = _credential_path(name)
    if not path.is_file():
        raise CredentialNotFoundError(
            f"no credential named {name!r} is stored; run "
            f"'python -m backend.app.llm.credentials set {name}' to store one"
        )
    return _unprotect(path.read_bytes()).decode("utf-8")


def has_api_key(name: str) -> bool:
    """Whether a credential is stored under `name`, without decrypting it."""
    return _credential_path(name).is_file()


def list_credential_names() -> list[str]:
    """Stored credential names, sorted. Never touches a ciphertext."""
    directory = credentials_dir()
    if not directory.is_dir():
        return []
    return sorted(
        path.stem
        for path in directory.iterdir()
        if path.is_file() and path.suffix == CREDENTIAL_SUFFIX
    )


def delete_api_key(name: str) -> bool:
    """Remove the credential stored under `name`. True if one was removed."""
    path = _credential_path(name)
    if not path.is_file():
        return False
    path.unlink()
    return True


def _read_secret_interactively() -> str:
    """Read a key without echoing it, or from stdin when piped.

    `getpass` is imported here rather than at module scope so importing this
    module for `load_api_key` never pulls in terminal machinery.
    """
    if not sys.stdin.isatty():
        return sys.stdin.readline().strip()

    import getpass

    return getpass.getpass("API key (input hidden): ").strip()


def main(argv: list[str] | None = None) -> int:
    """The one-time setup command from `0029` decision 1.

    Deliberately not `argparse`: three verbs and one positional argument do
    not need it, and the key must never be accepted as an argument, which is
    the one thing an argument parser would invite.
    """
    args = list(sys.argv[1:] if argv is None else argv)
    verb = args[0] if args else "help"

    if verb == "list":
        names = list_credential_names()
        if not names:
            print(f"No credentials stored under {credentials_dir()}")
        for name in names:
            print(name)
        return 0

    if verb in {"set", "delete"} and len(args) == 2:
        name = args[1]
        try:
            if verb == "delete":
                removed = delete_api_key(name)
                print(f"{'Deleted' if removed else 'No such credential:'} {name}")
                return 0 if removed else 1

            key = _read_secret_interactively()
            if not key:
                print("No key supplied; nothing stored.", file=sys.stderr)
                return 1
            path = store_api_key(name, key)
            # The path, never the key. Decision 0029 decision 1.
            print(f"Stored credential {name!r} (encrypted) at {path}")
            return 0
        except CredentialError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1

    print(
        "usage: python -m backend.app.llm.credentials {set|delete} <name>\n"
        "       python -m backend.app.llm.credentials list",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":  # pragma: no cover - exercised as a subprocess
    raise SystemExit(main())


__all__ = [
    "CREDENTIALS_DIRNAME",
    "CREDENTIAL_SUFFIX",
    "CredentialError",
    "CredentialNotFoundError",
    "credentials_dir",
    "delete_api_key",
    "has_api_key",
    "list_credential_names",
    "load_api_key",
    "main",
    "store_api_key",
]
