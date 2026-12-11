"""Build the Python backend into a static, pre-compiled PyInstaller onedir bundle.

Bit9 / Carbon Black compliance (blueprint Section 2, Decision D3): the backend
ships as a static onedir folder rather than a PyInstaller --onefile executable,
since --onefile extracts itself into %TEMP% at runtime and would be immediately
blocked and killed under default-deny application whitelisting. --onedir produces
a folder of pre-compiled files with no runtime extraction step.

This script must be run from the repository root. It invokes PyInstaller as a
subprocess against backend/app/main.py, adding the repository root to the
PyInstaller analysis path so the backend.app.* absolute imports used throughout
the codebase resolve correctly during static analysis.

Output layout: backend/dist/AutomationAIBackend/AutomationAIBackend.exe plus
its dependency DLLs, pre-compiled Python bytecode and the runtime data
directories declared in DATA_DIRS below, all in one folder that IT can
whitelist by directory hash once per release.

A successful exit from this script does NOT mean the bundle can run --
PyInstaller succeeds on an incomplete bundle. `installer/verify_bundle.py`
starts the executable and is the only check that can tell the difference.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_ENTRYPOINT = REPO_ROOT / "backend" / "app" / "main.py"
DIST_DIR = REPO_ROOT / "backend" / "dist"
BUILD_DIR = REPO_ROOT / "backend" / "build"
SPEC_DIR = REPO_ROOT / "backend" / "build"
BUNDLE_NAME = "AutomationAIBackend"

# uvicorn and its optional "standard" extras use dynamic imports that
# PyInstaller's static analysis cannot always follow automatically.
# These are declared explicitly so the frozen bundle does not fail at
# runtime with a missing-module error the first time an uncommon code
# path (for example WebSocket upgrade or an alternate event loop) runs.
HIDDEN_IMPORTS = [
    "uvicorn.logging",
    "uvicorn.loops",
    "uvicorn.loops.auto",
    "uvicorn.protocols",
    "uvicorn.protocols.http",
    "uvicorn.protocols.http.auto",
    "uvicorn.protocols.websockets",
    "uvicorn.protocols.websockets.auto",
    "uvicorn.lifespan",
    "uvicorn.lifespan.on",
]

# PyInstaller collects imported *modules*. It does not collect data files that
# are only ever opened at runtime, and nothing here declared any -- so two
# directories the backend reads were absent from every bundle ever built, and
# the exe died at import (`DEF-43`, block `P6-A`, decision `0055` decision 6).
#
# Each destination below is the path the *frozen* code computes, not a tidy
# layout chosen here. That distinction is the whole trap: a correct --add-data
# aimed at the wrong destination ships the file and the bundle still fails, with
# the file sitting right there in the tree.
#
#   backend/app/ui  ->  "ui"
#       `main.py:126` sets UI_DIR = Path(__file__).resolve().parent / "ui".
#       The frozen entrypoint's __file__ sits directly under _internal, so
#       UI_DIR resolves to _internal/ui. `main.py:165` hands that to
#       StaticFiles, which validates the directory in __init__ -- at import,
#       before a port is bound -- so a miss is instant and total rather than a
#       404 at request time.
#
#   backend/prompts ->  "backend/prompts"
#       `structured.py:45` sets PROMPTS_DIR =
#       Path(__file__).resolve().parents[2] / "prompts". PyInstaller gives a
#       frozen module a __file__ under _internal mirroring its dotted name, so
#       backend.app.llm.structured resolves to
#       _internal/backend/app/llm/structured.pyc and parents[2] is
#       _internal/backend. This one has no symptom until the ui/ miss above is
#       fixed, which is why both had to be found at once.
#
# The separator is os.pathsep -- ";" on Windows, ":" on POSIX. A hardcoded ":"
# is not rejected on Windows; it is mis-parsed into a differently shaped bundle,
# so the value is taken from the platform rather than written out. Verified by
# `installer/verify_bundle.py`, which starts the exe -- no static check can see
# any of this, because the build succeeds either way.
DATA_DIRS = [
    (REPO_ROOT / "backend" / "app" / "ui", "ui"),
    (REPO_ROOT / "backend" / "prompts", "backend/prompts"),
]


# The formal-verification engine, and the licence it is redistributed under.
# `P14-B`, authorised by decision `0107` decision 4.
#
# Staged by COPY after PyInstaller returns, NOT through --add-data, and the
# distinction is the same one DATA_DIRS above is written around. --add-data
# destinations resolve relative to `_internal/`, but the code that looks for
# these files -- `_bundled_root()` in backend/app/external_assets.py -- computes
# `Path(sys.executable).parent / "bin"`, which is the bundle ROOT's `bin/`, one
# level ABOVE `_internal/`. An --add-data entry would ship the engine into a
# folder nothing looks in, and the build would still exit 0. That is the trap
# DATA_DIRS names: a correct declaration aimed at the wrong destination.
#
# It is a build step rather than something a human runs because
# clean_previous_build() below rmtrees backend/dist at the head of EVERY build.
# An engine copied in by hand survives until the next rebuild and then silently
# does not -- and 'silently' is the whole problem: the bundle still builds, the
# installer still compiles, and the product simply cannot find its engine.
#
# Nothing downstream needs changing to carry these along. installer.iss already
# installs ..\backend\dist\AutomationAIBackend\* into {app}\backend with
# recursesubdirs, so they land at {app}\backend\bin\ with no [Files] line added,
# and generate_manifest.py hashes the whole tree under the `backend` label, so
# the engine appears in manifest.json as bin/NuSMV.exe -- inside the SHA-256
# manifest, which is V1-DESCOPE-09's confinement half.
#
# The licence travels WITH the binary rather than staying behind in the
# repository. The upstream archive carries no licence text in any of its 485
# entries, so vendor/nusmv/LGPL-2.1.txt is the only copy there is, and an
# installed product without it would be redistributing an LGPL v2.1 binary bare.
VENDOR_BINARIES = [
    (REPO_ROOT / "vendor" / "nusmv" / "NuSMV.exe", "bin/NuSMV.exe"),
    (REPO_ROOT / "vendor" / "nusmv" / "LGPL-2.1.txt", "bin/LGPL-2.1.txt"),
]


def clean_previous_build() -> None:
    """Remove any prior build/dist output so each build starts from a known state."""
    for stale_dir in (DIST_DIR, BUILD_DIR):
        if stale_dir.exists():
            shutil.rmtree(stale_dir)


def run_pyinstaller() -> None:
    """Invoke PyInstaller in onedir mode against the backend entrypoint."""
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--onedir",
        "--noconfirm",
        "--clean",
        "--name",
        BUNDLE_NAME,
        "--distpath",
        str(DIST_DIR),
        "--workpath",
        str(BUILD_DIR),
        "--specpath",
        str(SPEC_DIR),
        "--paths",
        str(REPO_ROOT),
    ]
    for hidden_import in HIDDEN_IMPORTS:
        command.extend(["--hidden-import", hidden_import])
    for source_dir, destination in DATA_DIRS:
        if not source_dir.is_dir():
            raise SystemExit(
                f"Expected data directory not found: {source_dir}. The bundle "
                "would build successfully without it and die at runtime, so the "
                "build stops here instead."
            )
        command.extend(["--add-data", f"{source_dir}{os.pathsep}{destination}"])
    command.append(str(BACKEND_ENTRYPOINT))

    print("Running PyInstaller:")
    print(" ".join(command))
    result = subprocess.run(command, cwd=REPO_ROOT, check=False)
    if result.returncode != 0:
        raise SystemExit(
            f"PyInstaller build failed with exit code {result.returncode}."
        )


def stage_vendor_binaries() -> None:
    """Copy VENDOR_BINARIES into the built bundle, at the paths the code reads.

    Runs after PyInstaller and before the bundle is declared good. A missing
    source is fatal rather than skipped: the alternative is an installer that
    compiles cleanly and ships a product whose engine is simply absent, which is
    the failure shape `DEF-43` cost a milestone to find.
    """
    bundle_dir = DIST_DIR / BUNDLE_NAME
    if not bundle_dir.is_dir():
        raise SystemExit(
            f"Expected PyInstaller output directory not found: {bundle_dir}. "
            "Nothing can be staged into it."
        )
    for source, relative in VENDOR_BINARIES:
        if not source.is_file():
            raise SystemExit(
                f"Vendored payload not found: {source}. The bundle would build "
                "successfully without it and the product would find no engine "
                "at runtime, so the build stops here instead."
            )
        destination = bundle_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        print(f"Staged {source} -> {destination}")


def verify_bundle_exists() -> Path:
    """Confirm the expected executable was produced and return its path."""
    bundle_dir = DIST_DIR / BUNDLE_NAME
    exe_path = bundle_dir / f"{BUNDLE_NAME}.exe"
    if not exe_path.exists():
        raise SystemExit(
            f"Expected PyInstaller output not found at {exe_path}. "
            "Build reported success but the executable is missing."
        )
    print(f"Backend bundle built successfully: {exe_path}")
    return exe_path


def main() -> None:
    clean_previous_build()
    run_pyinstaller()
    stage_vendor_binaries()
    verify_bundle_exists()


if __name__ == "__main__":
    main()
