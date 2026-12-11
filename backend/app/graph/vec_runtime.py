"""Windows & cross-platform runtime loader for ``sqlite-vec``.

On Windows, PyPI ``sqlite-vec`` wheels link ``vec0.dll`` against MinGW's
``libgcc_s_seh-1.dll``. SQLite loads ``vec0.dll`` via Win32 ``LoadLibrary``,
which does not search directories added solely via ``os.add_dll_directory``.
Preloading ``libgcc_s_seh-1.dll`` into the process with ``ctypes.WinDLL`` makes
``sqlite_vec.load(conn)`` succeed reliably on every connection without
mutating ``os.environ["PATH"]``.
"""

from __future__ import annotations

import ctypes
import os
import sqlite3
import sys
from pathlib import Path

_MINGW_DLL_CANDIDATES: tuple[str, ...] = (
    "libgcc_s_seh-1.dll",
    "libwinpthread-1.dll",
    "libstdc++-6.dll",
)

_COMMON_WINDOWS_RUNTIME_DIRS: tuple[Path, ...] = (
    Path(r"C:\Program Files\Git\mingw64\bin"),
    Path(r"C:\msys64\mingw64\bin"),
    Path(r"C:\msys64\ucrt64\bin"),
    Path(r"C:\mingw64\bin"),
)

_PRELOADED_HANDLES: list[object] = []
_RUNTIME_READY: bool = False


def _candidate_runtime_dirs() -> list[Path]:
    dirs: list[Path] = []
    env_dir = os.environ.get("AUTOMATIONAI_SQLITE_VEC_RUNTIME_DIR")
    if env_dir:
        dirs.append(Path(env_dir))
    try:
        import sqlite_vec  # type: ignore[import-not-found]

        vec_dir = Path(sqlite_vec.loadable_path()).parent
        dirs.append(vec_dir)
    except Exception:
        pass
    dirs.extend(_COMMON_WINDOWS_RUNTIME_DIRS)
    for entry in os.environ.get("PATH", "").split(os.pathsep):
        if entry.strip():
            dirs.append(Path(entry))
    seen: set[Path] = set()
    unique: list[Path] = []
    for path in dirs:
        try:
            resolved = path.resolve()
            if resolved not in seen and resolved.is_dir():
                seen.add(resolved)
                unique.append(resolved)
        except OSError:
            continue
    return unique


def ensure_sqlite_vec_runtime() -> bool:
    """Ensure MinGW runtime DLL dependencies for ``sqlite-vec`` are loaded on Windows."""
    global _RUNTIME_READY
    if _RUNTIME_READY:
        return True
    if sys.platform != "win32":
        _RUNTIME_READY = True
        return True

    add_dir = getattr(os, "add_dll_directory", None)
    loaded_libgcc = False
    for directory in _candidate_runtime_dirs():
        try:
            libgcc = directory / "libgcc_s_seh-1.dll"
            if not libgcc.is_file():
                continue
        except OSError:
            continue
        if add_dir is not None:
            try:
                _PRELOADED_HANDLES.append(add_dir(str(directory)))
            except OSError:
                pass
        for dll_name in _MINGW_DLL_CANDIDATES:
            dll_path = directory / dll_name
            try:
                if dll_path.is_file():
                    _PRELOADED_HANDLES.append(ctypes.WinDLL(str(dll_path)))
                    if dll_name == "libgcc_s_seh-1.dll":
                        loaded_libgcc = True
            except OSError:
                continue
        if loaded_libgcc:
            break

    _RUNTIME_READY = True
    return loaded_libgcc


def load_sqlite_vec(conn: sqlite3.Connection) -> None:
    """Load the ``sqlite-vec`` extension onto an open SQLite connection."""
    ensure_sqlite_vec_runtime()
    import sqlite_vec  # type: ignore[import-not-found]

    conn.enable_load_extension(True)
    try:
        sqlite_vec.load(conn)
    finally:
        conn.enable_load_extension(False)
