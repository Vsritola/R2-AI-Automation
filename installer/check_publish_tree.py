r"""Fail the build when the .NET publish tree carries its own backend/ directory.

`DEF-46` (block `P6-F`, record `0058` decision 8): `installer.iss` has two
`[Files]` lines. Line 21 installs the publish tree into `{app}` with
`recursesubdirs`; line 22 installs the real PyInstaller bundle into
`{app}\backend`. A stale hand-copied `backend/` left inside the publish tree by an
earlier session therefore reaches the *same destination* as line 22, and which
copy survives is decided by nothing but the order the two lines appear in.

`dotnet publish` does not clean its output directory, so once such a directory
exists it persists across builds. `build_backend.py` already `rmtree`s its own
`dist`/`build` before each run (`:94-97`); nothing did the equivalent for the
publish tree, and that asymmetry is the whole defect.

Block `P6-F` removes the ambiguity at the source by adding `Excludes: "backend\*"`
to line 21, so `{app}\backend` is sourced only from line 22. This script is the
guard that stops the condition coming back silently: a contaminated tree is now a
build failure with a message naming the exact directory to delete, rather than a
correct-by-luck install nobody notices.

**Why this cannot be a check that only runs in CI and is believed.** `DEF-46` is
invisible to a clean runner by construction -- a fresh checkout cannot grow the
leftover -- so a check added to CI passes whether or not it works. That is the
same pass-either-way shape that produced `DEF-43`, `DEF-44` and `DEF-45`. This
script is therefore runnable on its own against an arbitrary directory, precisely
so it can be *observed failing* against a genuinely contaminated tree before it is
trusted. See the red/green pair in `docs/verification/evidence/`.

A missing publish tree is a failure, not a pass. A check that goes green because
its subject is absent is the defect this block exists to remove.

Usage:
    python installer/check_publish_tree.py [publish-dir]

Exit codes: 0 clean, 1 contaminated or unverifiable.
"""

from __future__ import annotations

import sys
from pathlib import Path

DEFAULT_PUBLISH_DIR = Path(
    "frontend/AutomationAI/bin/Release/net8.0-windows/win-x64/publish"
)

# installer.iss:22 installs the real bundle here, relative to {app}.
FORBIDDEN_TOP_LEVEL_DIR = "backend"


def find_contamination(publish_dir: Path) -> Path | None:
    """Return the offending top-level directory, or None if the tree is clean.

    Matched case-insensitively: the destination collision is decided by the
    Windows filesystem, which does not distinguish `backend` from `Backend`.
    """
    for entry in sorted(publish_dir.iterdir()):
        if entry.is_dir() and entry.name.lower() == FORBIDDEN_TOP_LEVEL_DIR:
            return entry
    return None


def main() -> int:
    raw = sys.argv[1] if len(sys.argv) > 1 else str(DEFAULT_PUBLISH_DIR)
    publish_dir = Path(raw)

    if not publish_dir.is_dir():
        print(f"FAIL: publish tree not found at {publish_dir}")
        print()
        print("This check cannot verify a tree that does not exist, and passing")
        print("would make it a check that goes green when its subject is absent.")
        print("Run 'dotnet publish' first, or pass the correct directory.")
        return 1

    offender = find_contamination(publish_dir)
    if offender is None:
        print(f"OK: no '{FORBIDDEN_TOP_LEVEL_DIR}' directory in {publish_dir}")
        return 0

    file_count = sum(1 for p in offender.rglob("*") if p.is_file())
    print(f"FAIL: the publish tree contains its own '{FORBIDDEN_TOP_LEVEL_DIR}' directory.")
    print()
    print(f"  {offender.resolve()}")
    print(f"  ({file_count} file(s))")
    print()
    print("installer.iss installs the publish tree into {app} and the real")
    print("PyInstaller bundle into {app}\\backend. This directory targets the same")
    print("destination as the real bundle, so the installed backend would be")
    print("decided by [Files] ordering rather than by intent (DEF-46).")
    print()
    print("'dotnet publish' does not clean its output, so this will persist until")
    print("it is removed. Delete the directory above and re-run the publish:")
    print()
    print(f"  Remove-Item -Recurse -Force '{offender.resolve()}'")
    print()
    return 1


if __name__ == "__main__":
    sys.exit(main())
