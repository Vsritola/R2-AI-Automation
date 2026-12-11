"""Seams 3 and 4 of the Bit9 descope: external binaries and pinned assets.

`0017` bought the descope with fifteen migration seams binding on v1.0;
this module is seams 3 and 4, adopted as block `P9-A` by `0070` (`DEF-38`):

- `resolve_external_binary(name)` - one function for every subprocess'd
  tool. `0017:84`'s order, kept: bundled `bin/`, then the data-root cache,
  then PATH - with the cache step sharpened by `0070` decision 2 to require
  a SHA-256 match against a code-pinned `PINNED_ASSETS` entry, computed at
  resolve time.
- `ensure_asset(name, sha256, url)` - for anything downloaded (`0017:86`,
  shape settled by `0070` decision 4): writes only under the data root,
  verifies the pinned digest before an atomic replace, and has a bundled
  branch. No live caller in v1.0 - the product downloads nothing at
  runtime (seam 14); this is the required shape for the first asset.

This module resolves binaries; it never runs one. The only process starter
in the backend remains `_run_cli` in `backend/app/llm/provider.py`. Every
input to resolution - the name, the pin table, the search order - is a code
constant: nothing here reads caller input, request payloads, or ingested
project content (`0029` decision 3 as amended by `0070` decision 3).
"""

from __future__ import annotations

import hashlib
import os
import shutil
import sys
import tempfile
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import httpx

from backend.app.jobs import resolve_data_dir


class AssetUnavailableError(Exception):
    """No source - bundled, cache, or download - could supply the asset."""


class AssetVerificationError(Exception):
    """A download's SHA-256 did not match the digest pinned for it."""


@dataclass(frozen=True)
class PinnedAsset:
    """One entry in `PINNED_ASSETS`: the digest an asset must hash to, and
    the optional URL `ensure_asset` may fetch it from."""

    sha256: str
    url: str | None


# This table lives in code, not in writable state. An entry here is a change
# to what the product will execute and takes a decision record (`0070`
# decision 2) - it is not section 6.4 in-flight latitude. The CLI
# (`provider.py`'s `CLI_EXECUTABLE_NAME`) must never appear (`0070`
# decision 3); `backend/tests/test_external_assets.py` asserts that absence
# as a standing test.
#
# Empty from `P9-A` until `P14-B`, which added the one entry below under
# `0107` decision 4 - the record `0070` decision 2 requires. Until then both
# earlier steps of `resolve_external_binary` were provably vacuous for the
# only caller there was, so this is also the commit at which they start
# deciding anything.
#
# The key is the BARE name, never the filename. `_candidate_names` below
# adds the `.exe`; the pin belongs to the asset, not to the name a platform
# gives its file. The digest is the stored blob of `vendor/nusmv/NuSMV.exe`
# (`git show <ref>:vendor/nusmv/NuSMV.exe | sha256sum`), whose provenance and
# licence are recorded in `vendor/nusmv/README.md`.
#
# `url=None` is not an omission. It is `V1-DESCOPE-09` - `0017:47`, "never
# download, extract, or generate an engine binary at runtime" - enforced by
# the machine rather than promised by prose: with no URL, `ensure_asset`
# raises `AssetUnavailableError` instead of reaching the network. A test
# named for that property pins it, so no later session can add a URL here
# without deleting an assertion.
PINNED_ASSETS: Mapping[str, PinnedAsset] = {
    "NuSMV": PinnedAsset(
        sha256="a0aef81aabf1d686fbb07e0c32f93b23cd452bd49ca357f583ec7b51484b8c14",
        url=None,
    ),
}

_READ_CHUNK_BYTES = 1024 * 1024


def _bundled_root() -> Path | None:
    # Present only when running frozen: the read-only, hash-manifested
    # install payload's `bin/`. A dev checkout has no bundled payload, so
    # step 1 misses by absence (`0070` decision 2). This is the backend's
    # only frozen-detection site.
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent / "bin"
    return None


def _cache_root() -> Path:
    # Seam 1: all writable state derives from `resolve_data_dir()`
    # (`jobs.py:18`) - never a hand-derived %LOCALAPPDATA%.
    return resolve_data_dir() / "bin"


def _candidate_names(name: str) -> tuple[str, ...]:
    # Windows resolves `name` or `name + ".exe"`; `shutil.which` handles
    # PATHEXT itself in step 3. The tuple is deliberately not gated on
    # sys.platform so the Linux CI leg exercises the same candidate path.
    if name.lower().endswith(".exe"):
        return (name,)
    return (name, name + ".exe")


def _sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(_READ_CHUNK_BYTES)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def resolve_external_binary(name: str) -> str | None:
    """Absolute path to `name` - bundled, then cache, then PATH - or None.

    Mirrors `shutil.which`'s miss-is-None shape; the caller owns the
    error. The data-root cache is writable by design, so a cache candidate
    resolves only if `name` has a `PINNED_ASSETS` entry and the file's
    SHA-256, computed at resolve time, matches it - a swap after
    `ensure_asset` ran must not win (`0070` decision 2).
    """
    bundled = _bundled_root()
    if bundled is not None:
        for candidate in _candidate_names(name):
            found = bundled / candidate
            if found.is_file():
                return str(found)

    pinned = PINNED_ASSETS.get(name)
    if pinned is not None:
        cache = _cache_root()
        for candidate in _candidate_names(name):
            found = cache / candidate
            if found.is_file() and _sha256_of(found) == pinned.sha256.lower():
                return str(found)

    return shutil.which(name)


def ensure_asset(
    name: str,
    sha256: str,
    url: str | None,
    *,
    transport: httpx.BaseTransport | None = None,
) -> Path:
    """Path to a copy of `name` whose SHA-256 is `sha256`, fetching if needed.

    Branch order per `0070` decision 4: bundled first (digest-verified even
    though the payload is manifest-checked - cheap, and it makes the
    promise unconditional), then the data-root cache, then a download
    through the runtime-pinned httpx. A digest mismatch in the bundled or
    cache branch is treated as absent - no branch ever returns a
    mismatched file. Writes land only under `resolve_data_dir()` (seam 4).

    Raises `AssetUnavailableError` when no source can supply the asset and
    `AssetVerificationError` when a download hashes to the wrong digest.
    Synchronous on purpose: nothing calls this from async code in v1.0 and
    it must not pretend otherwise. The `transport` parameter is the test
    seam `OpenAICompatibleProvider` already established - injected so no
    test makes a network call.
    """
    expected = sha256.lower()

    bundled = _bundled_root()
    if bundled is not None:
        found = bundled / name
        if found.is_file() and _sha256_of(found) == expected:
            return found

    destination = _cache_root() / name
    if destination.is_file() and _sha256_of(destination) == expected:
        return destination

    if url is None:
        raise AssetUnavailableError(
            f"{name!r} is not bundled, has no verified copy in the cache, "
            "and no download URL was given for it"
        )

    return _download_and_verify(name, expected, url, destination, transport)


def _download_and_verify(
    name: str,
    expected_sha256: str,
    url: str,
    destination: Path,
    transport: httpx.BaseTransport | None,
) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    # The temp file lives beside the destination - same volume - or
    # `os.replace` loses its atomicity.
    handle = tempfile.NamedTemporaryFile(
        delete=False, dir=destination.parent, prefix=name + ".", suffix=".part"
    )
    temp_path = Path(handle.name)
    try:
        try:
            with httpx.Client(transport=transport) as client:
                with client.stream("GET", url) as response:
                    response.raise_for_status()
                    for chunk in response.iter_bytes():
                        handle.write(chunk)
        except httpx.HTTPError as exc:
            raise AssetUnavailableError(
                f"downloading {name!r} failed: {exc}"
            ) from exc
        finally:
            handle.close()

        actual = _sha256_of(temp_path)
        if actual != expected_sha256:
            raise AssetVerificationError(
                f"the download for {name!r} hashed to {actual}, not the "
                f"pinned {expected_sha256}; nothing was written to "
                f"{destination}"
            )
        # Verification precedes the rename: the destination either keeps
        # its old contents or atomically gains verified ones.
        os.replace(temp_path, destination)
        return destination
    finally:
        temp_path.unlink(missing_ok=True)


__all__ = [
    "PINNED_ASSETS",
    "AssetUnavailableError",
    "AssetVerificationError",
    "PinnedAsset",
    "ensure_asset",
    "resolve_external_binary",
]
