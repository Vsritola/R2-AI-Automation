"""Block `P9-A`: seams 3 and 4 - `resolve_external_binary` and `ensure_asset`.

Every contract this file pins is **restated by hand** rather than read back
out of the module under test (the `test_llm_provider.py:3-7` posture): each
test is a second, independent statement of the ruling it pins, and every
ruling here was settled at the operator's gate in `0070` - nothing in this
file was decided by the session that wrote it, except where a test's own
docstring says so and names the in-flight bar it passed under.

No test here makes a network call, spawns a process, or touches the real
data directory: the download branch is exercised through `httpx.MockTransport`
(the idiom `test_llm_provider.py` already uses), the module under test
resolves binaries but never runs one, and both search roots are monkeypatched
to `tmp_path` directories.
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

import httpx
import pytest

from backend.app import external_assets
from backend.app.external_assets import (
    PINNED_ASSETS,
    AssetUnavailableError,
    AssetVerificationError,
    PinnedAsset,
    ensure_asset,
    resolve_external_binary,
)
from backend.app.llm.provider import CLI_EXECUTABLE_NAME

#: The tool name every test resolves. Not a real binary anywhere; the tests
#: never execute what they resolve, so the file contents are arbitrary bytes.
TOOL = "p9a-faketool"

#: What the patched `shutil.which` answers when a test wants the PATH step to
#: hit. A distinctive string, not a real path - `resolve_external_binary`
#: mirrors `shutil.which` and returns its answer verbatim.
PATH_RESULT = "PATH-RESULT-p9a-sentinel"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _write(path: Path, data: bytes) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


@pytest.fixture()
def roots(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[Path, Path]:
    """Isolated bundled and cache roots, an empty pin table, an empty PATH.

    Each test states its own positive facts on top of this all-miss
    baseline, so a hit in any test is a hit that test constructed.
    """
    bundled = tmp_path / "bundled" / "bin"
    cache = tmp_path / "data" / "bin"
    monkeypatch.setattr(external_assets, "_bundled_root", lambda: bundled)
    monkeypatch.setattr(external_assets, "_cache_root", lambda: cache)
    monkeypatch.setattr(external_assets, "PINNED_ASSETS", {})
    monkeypatch.setattr(
        external_assets.shutil, "which", lambda _name: None
    )
    return bundled, cache


# --- seam 3: resolve_external_binary -----------------------------------


def test_bundled_beats_cache_beats_path(
    roots: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0017:84`'s order, kept by `0070` decision 2: bundled, cache, PATH."""
    bundled, cache = roots
    bundled_tool = _write(bundled / TOOL, b"bundled bytes")
    cache_bytes = b"cache bytes"
    cached_tool = _write(cache / TOOL, cache_bytes)
    monkeypatch.setattr(
        external_assets,
        "PINNED_ASSETS",
        {TOOL: PinnedAsset(sha256=_sha256(cache_bytes), url=None)},
    )
    monkeypatch.setattr(
        external_assets.shutil, "which", lambda _name: PATH_RESULT
    )

    assert resolve_external_binary(TOOL) == str(bundled_tool)

    bundled_tool.unlink()
    assert resolve_external_binary(TOOL) == str(cached_tool)

    cached_tool.unlink()
    assert resolve_external_binary(TOOL) == PATH_RESULT


def test_a_cache_file_with_a_wrong_digest_is_skipped(
    roots: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The fingerprint ruling, `0070` decision 2.

    A right-named file in the writable cache resolves only while its
    SHA-256, computed at resolve time, matches its `PINNED_ASSETS` entry.
    The corruption below is measured, not assumed: the test asserts the
    corrupted digest differs before asserting the resolver skips it, so
    the red case is demonstrably red.
    """
    _bundled, cache = roots
    good_bytes = b"the pinned cache payload"
    good_digest = _sha256(good_bytes)
    cached_tool = _write(cache / TOOL, good_bytes)
    monkeypatch.setattr(
        external_assets,
        "PINNED_ASSETS",
        {TOOL: PinnedAsset(sha256=good_digest, url=None)},
    )
    monkeypatch.setattr(
        external_assets.shutil, "which", lambda _name: PATH_RESULT
    )

    # Control: with the digest intact the cache step is the one that answers.
    assert resolve_external_binary(TOOL) == str(cached_tool)

    corrupted = good_bytes[:-1] + bytes([good_bytes[-1] ^ 0x01])
    assert _sha256(corrupted) != good_digest
    cached_tool.write_bytes(corrupted)

    # A swap after the fact must not win: re-verification is at resolve time.
    assert resolve_external_binary(TOOL) == PATH_RESULT


def test_a_right_named_cache_file_without_an_entry_never_resolves(
    roots: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    """No `PINNED_ASSETS` entry, no cache resolve - digest notwithstanding.

    The pin table is the allowlist; a file merely bearing the right name in
    the writable cache is ignored (`0070` decision 2).
    """
    _bundled, cache = roots
    _write(cache / TOOL, b"never asked for")
    monkeypatch.setattr(
        external_assets.shutil, "which", lambda _name: PATH_RESULT
    )

    assert resolve_external_binary(TOOL) == PATH_RESULT


def test_a_miss_everywhere_returns_none(roots: tuple[Path, Path]) -> None:
    """The function mirrors `shutil.which`; the caller owns the error."""
    assert resolve_external_binary(TOOL) is None


def test_the_cli_is_never_pinned() -> None:
    """`0070` decision 3's standing guard, asserted against the real table.

    The CLI routes through seam 3 with its earlier steps provably vacuous:
    never bundled, never pinned, so PATH still decides in practice and
    `0029` decision 3's safety property survives the amendment. Adding the
    CLI to `PINNED_ASSETS` takes a decision record; this test is what makes
    that constraint outlive the session that wrote it.
    """
    assert CLI_EXECUTABLE_NAME not in PINNED_ASSETS


def test_the_exe_suffix_resolves_in_the_bundled_step(
    roots: tuple[Path, Path],
) -> None:
    """Windows candidates: `name`, then `name + ".exe"` (pinned, not assumed).

    Deliberately unconditional on platform, so the Linux CI leg exercises
    the same candidate path Windows uses.
    """
    bundled, _cache = roots
    exe_tool = _write(bundled / (TOOL + ".exe"), b"bundled exe bytes")

    assert resolve_external_binary(TOOL) == str(exe_tool)


def test_the_exe_suffix_resolves_in_the_cache_step(
    roots: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The cache step's candidates match the bundled step's, digest and all.

    The `PINNED_ASSETS` key stays the bare `name` - the pin belongs to the
    asset, not to the file name a platform gives it.
    """
    _bundled, cache = roots
    exe_bytes = b"cached exe bytes"
    exe_tool = _write(cache / (TOOL + ".exe"), exe_bytes)
    monkeypatch.setattr(
        external_assets,
        "PINNED_ASSETS",
        {TOOL: PinnedAsset(sha256=_sha256(exe_bytes), url=None)},
    )

    assert resolve_external_binary(TOOL) == str(exe_tool)


# --- the frozen/dev split ----------------------------------------------


def test_frozen_resolves_the_executables_bin_sibling(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Frozen, the bundled root is `<Path(sys.executable).parent>/bin/`."""
    app_dir = tmp_path / "app"
    bundled_tool = _write(app_dir / "bin" / TOOL, b"frozen payload")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(app_dir / "prog.exe"))
    monkeypatch.setattr(
        external_assets, "_cache_root", lambda: tmp_path / "data" / "bin"
    )
    monkeypatch.setattr(external_assets, "PINNED_ASSETS", {})
    monkeypatch.setattr(
        external_assets.shutil, "which", lambda _name: None
    )

    assert resolve_external_binary(TOOL) == str(bundled_tool)


def test_dev_has_no_bundled_dir(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Without `sys.frozen` the bundled step misses by absence.

    The gate is the frozen marker, not file adjacency: the same on-disk
    layout that resolves in the frozen test above must NOT resolve here.
    """
    app_dir = tmp_path / "app"
    _write(app_dir / "bin" / TOOL, b"frozen payload")
    monkeypatch.delattr(sys, "frozen", raising=False)
    monkeypatch.setattr(sys, "executable", str(app_dir / "prog.exe"))
    monkeypatch.setattr(
        external_assets, "_cache_root", lambda: tmp_path / "data" / "bin"
    )
    monkeypatch.setattr(external_assets, "PINNED_ASSETS", {})
    monkeypatch.setattr(
        external_assets.shutil, "which", lambda _name: None
    )

    assert resolve_external_binary(TOOL) is None


# --- seam 4: ensure_asset ----------------------------------------------


def test_ensure_asset_returns_a_verified_bundled_hit(
    roots: tuple[Path, Path],
) -> None:
    """The bundled branch verifies its digest even though the install
    payload is manifest-checked - cheap, and it makes the function's
    promise unconditional (`0070` decision 4)."""
    bundled, _cache = roots
    payload = b"bundled asset payload"
    bundled_tool = _write(bundled / TOOL, payload)

    assert ensure_asset(TOOL, _sha256(payload), None) == bundled_tool


def test_ensure_asset_returns_a_verified_cache_hit(
    roots: tuple[Path, Path],
) -> None:
    _bundled, cache = roots
    payload = b"cached asset payload"
    cached_tool = _write(cache / TOOL, payload)

    assert ensure_asset(TOOL, _sha256(payload), None) == cached_tool


def test_a_mismatched_bundled_file_is_treated_as_absent(
    roots: tuple[Path, Path],
) -> None:
    """Decided in flight under master plan section 6.4 and pinned here.

    `0070` decision 4 names the bundled branch "digest-verified" without
    naming the mismatch behaviour. This test pins the choice: a mismatch
    is treated as absent - the rule decision 2 sets for the cache - so the
    remaining branches can still satisfy the digest promise, and no branch
    ever returns a mismatched file. Reversible, module-local, no public
    contract; recorded in this block's evidence.
    """
    bundled, cache = roots
    payload = b"the real asset payload"
    _write(bundled / TOOL, b"not the real asset payload")
    cached_tool = _write(cache / TOOL, payload)

    assert ensure_asset(TOOL, _sha256(payload), None) == cached_tool


def test_ensure_asset_downloads_verifies_and_replaces_atomically(
    roots: tuple[Path, Path],
) -> None:
    """The download branch: fetch to a temp path under the data root,
    verify the digest, then one atomic `os.replace` (`0070` decision 4).

    `httpx.MockTransport` is the seam - no test makes a network call
    (`test_llm_provider.py`'s idiom).
    """
    _bundled, cache = roots
    payload = b"downloaded asset payload"
    transport = httpx.MockTransport(
        lambda request: httpx.Response(200, content=payload)
    )

    result = ensure_asset(
        TOOL,
        _sha256(payload),
        "https://pinned.invalid/" + TOOL,
        transport=transport,
    )

    assert result == cache / TOOL
    assert result.read_bytes() == payload


def test_a_mismatched_cache_file_is_replaced_by_a_verified_download(
    roots: tuple[Path, Path],
) -> None:
    """A cache mismatch is treated as absent, never returned
    (`0070` decision 4) - and the verified download then replaces it."""
    _bundled, cache = roots
    payload = b"the payload the pin names"
    stale = _write(cache / TOOL, b"a swap the pin does not name")
    transport = httpx.MockTransport(
        lambda request: httpx.Response(200, content=payload)
    )

    result = ensure_asset(
        TOOL,
        _sha256(payload),
        "https://pinned.invalid/" + TOOL,
        transport=transport,
    )

    assert result == stale
    assert result.read_bytes() == payload


def test_a_download_digest_mismatch_errors_and_leaves_nothing(
    roots: tuple[Path, Path],
) -> None:
    """Verification happens before the replace: on mismatch the error is
    raised, the destination does not exist, and no temp file is left
    under the cache root (`0070` decision 4)."""
    _bundled, cache = roots
    expected = _sha256(b"what the pin says the bytes are")
    transport = httpx.MockTransport(
        lambda request: httpx.Response(200, content=b"what arrived instead")
    )

    with pytest.raises(AssetVerificationError):
        ensure_asset(
            TOOL,
            expected,
            "https://pinned.invalid/" + TOOL,
            transport=transport,
        )

    assert not (cache / TOOL).exists()
    assert list(cache.glob("*")) == []


def test_no_url_and_nothing_found_is_an_error(
    roots: tuple[Path, Path],
) -> None:
    """Nothing bundled, nothing verified in the cache, nothing to fetch:
    `ensure_asset` raises rather than answering with a guess."""
    with pytest.raises(AssetUnavailableError):
        ensure_asset(TOOL, _sha256(b"anything"), None)


# --- the real pin table -- P14-B, under 0107 decision 4 -----------------
#
# Everything above states a rule about the *mechanism* with a monkeypatched
# table. These state facts about the table this repository actually ships, and
# they are the reason `test_the_cli_is_never_pinned` above stopped passing
# vacuously: from `P9-A` until `P14-B` that assertion held because
# `PINNED_ASSETS` was `{}` and every membership test was true by emptiness.


def test_the_pin_table_holds_exactly_the_engine() -> None:
    """One entry, keyed by the bare asset name (`0107` decision 4's wording).

    Asserted as an exact key set rather than as a membership test on purpose.
    An entry here is a change to what the product is permitted to execute and
    takes a decision record (`0070` decision 2); a test that only checked
    NuSMV's presence would let a second engine, a helper tool, or the CLI
    arrive with nothing to stop it.

    `ltl2smv.exe` is deliberately not a second entry: `NuSMV.exe` alone in an
    otherwise empty directory returns correct LTL and BMC counterexamples,
    because `ltl2smv`'s translation is compiled into the executable. That was
    measured at `P14-B`'s gate rather than assumed.
    """
    assert set(PINNED_ASSETS) == {"NuSMV"}
    assert not "NuSMV".lower().endswith(".exe")


def test_the_engine_pin_carries_no_download_url() -> None:
    """`V1-DESCOPE-09`, enforced by the machine instead of promised by prose.

    `0017:47`: *"never download, extract, or generate an engine binary at
    runtime."* `url=None` is what makes that structural -- `ensure_asset`
    raises `AssetUnavailableError` on a `None` URL rather than reaching the
    network, so the clause cannot be violated by a caller that simply forgets.

    This test exists so the constraint outlives the session that wrote it: a
    later session cannot add a URL here without deleting a named assertion,
    and deleting one is a `CLAUDE.md` never-weaken-a-gate violation rather
    than an edit.
    """
    assert PINNED_ASSETS["NuSMV"].url is None

    for name, pinned in PINNED_ASSETS.items():
        assert pinned.url is None, f"{name} acquired a download URL"


def test_no_module_under_backend_app_calls_ensure_asset() -> None:
    """The other half of the same clause, and the half a pin cannot hold.

    `url=None` stops a *download*; it does not stop a caller from appearing.
    `P14-B` ships a resolver and no `ensure_asset` caller at all (`0107`
    decision 4), so seam 4 keeps the shape `0070` decision 4 settled and stays
    without a live caller. If `P14-F` or a later block needs one, this test is
    where that decision becomes visible.

    Note for whoever changes that: `ensure_asset` does **not** expand `.exe`
    where `resolve_external_binary` does -- it uses `bundled / name` and
    `_cache_root() / name` verbatim -- so `ensure_asset("NuSMV", ...)` would
    look for an extension-less file and miss the shipped `NuSMV.exe` entirely.
    Recorded at `P14-B` so it is not rediscovered as a defect.
    """
    app_root = Path(external_assets.__file__).resolve().parent
    callers = []
    for module in sorted(app_root.rglob("*.py")):
        if module.name == "external_assets.py":
            continue
        text = module.read_text(encoding="utf-8")
        if re.search(r"\bensure_asset\s*\(", text):
            callers.append(str(module.relative_to(app_root)))

    assert callers == [], callers
