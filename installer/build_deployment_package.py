"""Assemble the field deployment package, and verify what was assembled.

Record `0078`, block `P10-A`. This script **copies and hashes. It does not
generate prose.** Every word on the media is authored by hand and committed
under `docs/deployment/`; the only text written here is `PACKAGE-INFO.txt`,
which is machine-derived values, and `SHA256SUMS.txt`, which is digests.

**Why this is Python and not the PowerShell the brief named.** Two reasons, the
second discovered rather than planned. First, every other packaging tool in this
repository is Python under `installer/` -- `build_backend.py`,
`verify_bundle.py`, `check_publish_tree.py`, `generate_manifest.py` -- and
package assembly is the same concern as those. Second, the PowerShell form was
written and then became permanently unreadable: some process took an exclusive
handle on `scripts/build-deployment-package.ps1` and never released it, so the
file could not be read, renamed or deleted, while two probe scripts carrying its
suspect patterns were fine in the same directory. That was not worked around by
evading anything; the tool moved to where its siblings already live.

Moving to Python also retires the reason the PowerShell version needed a
self-inspecting ASCII assertion at all: `CLAUDE.md`'s BOM-and-backtick traps are
properties of `.ps1` decoding, and none of them applies here. The ASCII
discipline is kept for the two files this script writes, because those are read
by a tester on an unknown machine.

Usage, from the repository root:

    python installer/build_deployment_package.py --installer-ref v1.0.0
    python installer/build_deployment_package.py --verify dist/AutomationAI-v1.0-deployment

`--installer-ref` names the ref the bundled installer was compiled from, and is
**required** for assembly (record `0098` decision 2): the documents come from the
working tree's commit while the installer may come from a tag, and PACKAGE-INFO.txt
must name both or it names the wrong one. Required rather than optional because the
absence is the interesting case -- a forgotten optional flag would silently print
`main`'s SHA beside a tag-built installer.

Exit codes: 0 assembled and verified, 1 anything else.
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Source (repo-relative) -> destination (package-relative).
#
# A missing source is a hard failure. A package assembled around a missing input
# is the "check that goes green when its subject is absent" shape that
# check_publish_tree.py exists to refuse, and it is refused here for the same
# reason: the absence is the interesting case.
FILE_COPIES: list[tuple[str, str]] = [
    ("installer/Output/AutomationAI-Setup.exe", "setup/AutomationAI-Setup.exe"),
    ("installer/manifest.json", "setup/manifest.json"),
    ("docs/deployment/README.md", "README.md"),
    ("docs/deployment/OVERVIEW.md", "OVERVIEW.md"),
    ("docs/deployment/00-BEFORE-YOU-GO.md", "00-BEFORE-YOU-GO.md"),
    ("docs/deployment/01-INSTALL.md", "01-INSTALL.md"),
    ("docs/deployment/02-PROVIDER-SETUP.md", "02-PROVIDER-SETUP.md"),
    ("docs/deployment/03-TEST-PLAN.md", "03-TEST-PLAN.md"),
    ("docs/deployment/04-TROUBLESHOOTING.md", "04-TROUBLESHOOTING.md"),
    ("docs/deployment/05-UNINSTALL-AND-DATA.md", "05-UNINSTALL-AND-DATA.md"),
    ("docs/deployment/TEST-RESULTS-FORM.md", "TEST-RESULTS-FORM.md"),
    ("THIRD-PARTY-NOTICES", "THIRD-PARTY-NOTICES"),
    # The product's own documentation, copied verbatim and never restated
    # (0078 decision 3).
    ("README.md", "reference/README.md"),
    ("docs/getting-started.md", "reference/getting-started.md"),
    ("docs/runbooks/target-machine-setup.md", "reference/target-machine-setup.md"),
]

TREE_COPIES: list[tuple[str, str]] = [
    ("testdata/project/PlantLine", "sample-project/PlantLine"),
]

SUMS_RELATIVE = "setup/SHA256SUMS.txt"


def sha256(path: Path) -> str:
    """SHA-256 of a file's bytes, read in chunks."""
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        while chunk := handle.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()


def relative_files(root: Path) -> list[tuple[str, Path]]:
    """Every file under root as (posix-relative-path, absolute path), sorted."""
    found = [p for p in root.rglob("*") if p.is_file()]
    return sorted(((p.relative_to(root).as_posix(), p) for p in found), key=lambda x: x[0])


def write_ascii(path: Path, lines: list[str]) -> None:
    """Write CRLF-terminated ASCII, refusing anything that is not ASCII.

    The media is read on a machine whose editor and codepage are unknown. CRLF
    because that machine is Windows and Notepad is a real possibility.
    """
    text = "\r\n".join(lines) + "\r\n"
    try:
        data = text.encode("ascii")
    except UnicodeEncodeError as exc:
        raise SystemExit(f"Refusing to write {path}: non-ASCII content ({exc}).") from exc
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def git(*args: str) -> str:
    """Run a git command in the repository and return its stripped stdout."""
    result = subprocess.run(
        ["git", "-C", str(REPO_ROOT), *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def verify(root: Path) -> int:
    """Re-hash everything under root against the SHA256SUMS.txt it carries.

    Read back from disk, never asserted from values held in memory a moment
    earlier -- a verification that trusts the writer verifies nothing.
    """
    sums_path = root / SUMS_RELATIVE
    if not sums_path.is_file():
        print(f"FAIL: no {SUMS_RELATIVE} at {sums_path}")
        return 1

    expected: dict[str, str] = {}
    for line in sums_path.read_text(encoding="ascii").splitlines():
        if not line.strip():
            continue
        digest, _, name = line.partition(" *")
        if not name:
            print(f"FAIL: unparseable line in {SUMS_RELATIVE}: {line!r}")
            return 1
        expected[name] = digest.lower()

    if not expected:
        print(f"FAIL: {SUMS_RELATIVE} parsed to zero entries.")
        return 1

    checked = 0
    mismatched: list[str] = []
    missing: list[str] = []
    for name, digest in sorted(expected.items()):
        target = root / name
        if not target.is_file():
            missing.append(name)
            continue
        checked += 1
        if sha256(target) != digest:
            mismatched.append(name)

    # An unlisted file means the media carries something the manifest does not
    # describe. SHA256SUMS.txt cannot list itself and is excluded here rather
    # than allowlisted anywhere else.
    on_disk = {rel for rel, _ in relative_files(root)}
    unlisted = sorted(on_disk - set(expected) - {SUMS_RELATIVE})

    for name in missing:
        print(f"  MISSING:  {name}")
    for name in mismatched:
        print(f"  MISMATCH: {name}")
    for name in unlisted:
        print(f"  UNLISTED: {name}")

    print()
    print(f"listed:     {len(expected)}")
    print(f"checked:    {checked}")
    print(f"mismatched: {len(mismatched)}")
    print(f"missing:    {len(missing)}")
    print(f"unlisted:   {len(unlisted)}")

    if mismatched or missing or unlisted:
        print("VERIFY: FAIL")
        return 1
    print("VERIFY: PASS")
    return 0


def assemble(output_root: str, package_name: str, installer_ref: str) -> int:
    """Copy every declared input into a clean package directory and hash it."""
    # Resolve the installer's source ref before touching anything. The documents
    # are taken from HEAD; the installer may have been compiled from a tag
    # (record 0098 decision 1), and PACKAGE-INFO.txt must name both refs.
    try:
        installer_sha = git("rev-list", "-n", "1", installer_ref)
    except subprocess.CalledProcessError:
        print(f"FAIL: --installer-ref {installer_ref!r} does not resolve to a commit.")
        return 1

    missing: list[str] = []
    for source, _ in FILE_COPIES:
        if not (REPO_ROOT / source).is_file():
            missing.append(source)
    for source, _ in TREE_COPIES:
        if not (REPO_ROOT / source).is_dir():
            missing.append(source)

    if missing:
        print(f"FAIL: {len(missing)} declared input(s) are missing:")
        for name in missing:
            print(f"  {name}")
        print()
        print("The installer and manifest are build outputs and are not committed.")
        print("Build them first -- docs/plans/v1-slice/P10-A.md, Phase 1.")
        return 1

    package_root = REPO_ROOT / output_root / package_name
    if package_root.exists():
        print(f"  removing previous package at {package_root}")
        shutil.rmtree(package_root)
    package_root.mkdir(parents=True)

    for source, destination in FILE_COPIES:
        target = package_root / destination
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO_ROOT / source, target)

    for source, destination in TREE_COPIES:
        target = package_root / destination
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(REPO_ROOT / source, target)

    setup_exe = package_root / "setup/AutomationAI-Setup.exe"
    setup_digest = sha256(setup_exe)
    setup_bytes = setup_exe.stat().st_size

    porcelain = git("status", "--porcelain")
    dirty = [line for line in porcelain.splitlines() if line.strip()]
    tree_state = (
        "clean"
        if not dirty
        else f"DIRTY - {len(dirty)} path(s) modified or untracked at assembly time"
    )

    write_ascii(
        package_root / "setup/PACKAGE-INFO.txt",
        [
            "AutomationAI - field deployment package",
            "=======================================",
            "",
            f"Assembled (UTC)   : {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
            f"Repository commit : {git('rev-parse', 'HEAD')}",
            f"Commit (short)    : {git('rev-parse', '--short', 'HEAD')}",
            f"Commit date       : {git('log', '-1', '--format=%cI')}",
            f"Working tree      : {tree_state}",
            "",
            "Installer         : setup/AutomationAI-Setup.exe",
            f"Installer bytes   : {setup_bytes}",
            f"Installer SHA-256 : {setup_digest}",
            f"Installer source ref : {installer_ref}",
            f"Installer source SHA : {installer_sha}",
            "",
            "Assembled by installer/build_deployment_package.py under record 0078,",
            "block P10-A. The installer and the manifest are build outputs and are",
            "not tracked in the repository, so their digests are on-disk digests:",
            "reproducible only alongside the artifact itself. The documents are",
            "tracked, and the commit above is what they were taken from.",
            "",
            "This package is NOT installer publication. It is a locally built",
            "artifact carried by hand. Decision 0056 governs publication and is",
            "not reopened by this package existing.",
            "",
            "Verify this media from its root, in PowerShell:",
            "  Get-Content .\\setup\\SHA256SUMS.txt | ForEach-Object {",
            "    $h,$f = $_ -split ' \\*',2",
            "    $a = (Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash",
            "    if ($a -ne $h.ToUpper()) { 'MISMATCH: ' + $f }",
            "  }",
            "Silence means every file matches.",
        ],
    )

    placed = relative_files(package_root)
    write_ascii(
        package_root / SUMS_RELATIVE,
        [f"{sha256(path)} *{rel}" for rel, path in placed],
    )

    final = relative_files(package_root)
    total = sum(path.stat().st_size for _, path in final)

    print()
    print(f"Package assembled at: {package_root}")
    print()
    print(f"  files     : {len(final)}")
    print(f"  bytes     : {total}")
    print(f"  MB        : {total / (1024 * 1024):.1f}")
    print(f"  hashed    : {len(placed)}")
    print(f"  commit    : {git('rev-parse', '--short', 'HEAD')}")
    print(f"  installer : {setup_digest}")
    print()
    print("Verifying the assembled package by re-hashing it from disk:")
    return verify(package_root)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Assemble and verify the AutomationAI field deployment package."
    )
    parser.add_argument(
        "--output-root",
        default="dist",
        help="Repository-relative output root. Gitignored. Defaults to 'dist'.",
    )
    parser.add_argument(
        "--package-name",
        default="AutomationAI-v1.0-deployment",
        help="Package directory name under the output root.",
    )
    parser.add_argument(
        "--verify",
        default="",
        help="Verify an already-assembled package at this path and exit.",
    )
    parser.add_argument(
        "--installer-ref",
        default="",
        help=(
            "Ref the bundled installer was compiled from (e.g. v1.0.0). Required "
            "for assembly; PACKAGE-INFO.txt names it beside the repository commit."
        ),
    )
    args = parser.parse_args()

    if args.verify:
        root = Path(args.verify).resolve()
        print(f"Verifying package at {root}")
        print()
        return verify(root)

    if not args.installer_ref:
        print("FAIL: --installer-ref is required for assembly.")
        print()
        print("The installer in installer/Output/ may have been compiled from a")
        print("different ref than the documents (record 0098 decision 1), and")
        print("PACKAGE-INFO.txt must name both. Pass the ref the installer was")
        print("built from, e.g.:")
        print()
        print("  python installer/build_deployment_package.py --installer-ref v1.0.0")
        return 1

    return assemble(args.output_root, args.package_name, args.installer_ref)


if __name__ == "__main__":
    sys.exit(main())
