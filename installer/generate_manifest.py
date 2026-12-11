"""Manifest generation script for Bit9/Carbon Black compliance.

Blueprint Section 2: each release emits a manifest of SHA-256 hashes for every
shipped file, so IT can whitelist by hash (or, once signed, by publisher
certificate per the Authenticode work deferred to Milestone 5).

Accepts one or more label=path targets, one per shipped payload directory
(for example the frontend Release build output and the backend PyInstaller
onedir bundle), and writes a single merged manifest keyed by label, with each
label's value being a mapping of relative file path to SHA-256 hex digest.
"""

import argparse
import hashlib
import json
from pathlib import Path


def calculate_sha256(filepath: Path) -> str:
    """Calculate SHA-256 checksum of a file."""
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()


def hash_directory(target_dir: Path) -> dict[str, str]:
    """Return a mapping of relative file path to SHA-256 digest for every file in target_dir."""
    section: dict[str, str] = {}
    for file in sorted(target_dir.rglob("*")):
        if file.is_file():
            rel_path = file.relative_to(target_dir).as_posix()
            section[rel_path] = calculate_sha256(file)
    return section


def find_label_overlaps(manifest: dict[str, object]) -> list[tuple[str, str, list[str]]]:
    """Return (owning_label, shadowing_label, paths) for every cross-label destination clash.

    Two labels clash when one describes files that install *inside* the other's
    destination. `installer.iss` puts the `frontend` label at `{app}` and the
    `backend` label at `{app}\\backend`, so a `frontend` entry named `backend/X`
    and a `backend` entry named `X` are the same installed file described twice.
    That is `DEF-46`: the publish tree carried its own `backend/` and the manifest
    hashed those 164 files under both labels.

    The test is deliberately PATH-based and not DIGEST-based. Measured on this
    repository's own payloads, a digest comparison returns a false positive on a
    legitimately clean build: the Microsoft Visual C++ runtime ships in both,
    as `vcruntime140_cor3.dll` from the self-contained .NET publish and as
    `_internal/VCRUNTIME140.dll` from the PyInstaller bundle. Same bytes, two
    different files, two different destinations, no defect. A digest assertion
    would have failed every clean build from the day it shipped, and the only
    ways out would have been an allowlist or deleting the check -- both of them
    the "weaken the gate" move `CLAUDE.md` forbids. Shared bytes are not the
    invariant; a shared install destination is.
    """
    overlaps: list[tuple[str, str, list[str]]] = []
    labels = [k for k, v in manifest.items() if isinstance(v, dict) and "_missing" not in v]

    for owner in labels:
        prefix = owner + "/"
        for other in labels:
            if other == owner:
                continue
            section = manifest[other]
            assert isinstance(section, dict)
            clashing = sorted(p for p in section if p.startswith(prefix))
            if clashing:
                overlaps.append((owner, other, clashing))
    return overlaps


def parse_target(raw_target: str) -> tuple[str, Path]:
    """Parse a label=path CLI argument into (label, Path). If no '=' is present, the label defaults to the directory name."""
    label, separator, path_str = raw_target.partition("=")
    if not separator:
        path_str = label
        label = Path(path_str).name
    return label, Path(path_str)


def generate_manifest(targets: list[str], output_file: Path) -> None:
    """Generate a merged SHA-256 manifest across all provided targets and write it to output_file."""
    manifest: dict[str, object] = {}

    for raw_target in targets:
        label, target_dir = parse_target(raw_target)
        if not target_dir.exists():
            print(f"WARNING: target directory {target_dir} does not exist, recording as missing.")
            manifest[label] = {"_missing": True, "_path": str(target_dir)}
            continue

        section = hash_directory(target_dir)
        manifest[label] = section
        print(f"Hashed {len(section)} file(s) under label '{label}' ({target_dir}).")

    overlaps = find_label_overlaps(manifest)
    if overlaps:
        print()
        print("FAIL: the manifest would describe the same installed file under two labels.")
        for owner, other, clashing in overlaps:
            print()
            print(
                f"  {len(clashing)} entr(y/ies) under label '{other}' install inside "
                f"label '{owner}' and are already described by it:"
            )
            for path in clashing[:5]:
                print(f"    {path}")
            if len(clashing) > 5:
                print(f"    ... and {len(clashing) - 5} more")
        print()
        print("The manifest is what IT whitelists by hash, so it must not depend on")
        print("which machine ran the build (DEF-46). No manifest has been written.")
        print("Fix the payload, not this check: run installer/check_publish_tree.py")
        print("to locate a stray directory in the publish tree.")
        raise SystemExit(1)

    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"Manifest written to {output_file}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a SHA-256 manifest for one or more shipped payload directories."
    )
    parser.add_argument(
        "targets",
        nargs="*",
        default=["backend=backend/dist/AutomationAIBackend"],
        help="One or more label=path targets to hash. Defaults to the backend PyInstaller bundle if none given.",
    )
    parser.add_argument(
        "--output",
        default="installer/manifest.json",
        help="Output manifest file path. Defaults to installer/manifest.json.",
    )
    args = parser.parse_args()

    generate_manifest(args.targets, Path(args.output))


if __name__ == "__main__":
    main()
