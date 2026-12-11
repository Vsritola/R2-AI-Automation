"""Block `P14-B`: the pinned verification engine, and the module that finds it.

The posture is `test_external_assets.py`'s, kept deliberately: every ruling is
**restated by hand** rather than read back out of the module under test, so each
assertion is a second, independent statement of the rule and not a mirror of the
implementation. Nothing here spawns a process -- the module under test resolves
binaries and never runs one, which is itself one of the assertions below.

Three of these tests read the real `vendor/nusmv/NuSMV.exe` and the real
`PINNED_ASSETS`, on `test_ui_graphview.py`'s precedent for the other vendored
asset. That is the point: a test that monkeypatched the pin would prove the
resolver self-consistent and would say nothing about whether the bytes this
repository actually ships are the bytes it claims to ship.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path

import pytest

from backend.app import external_assets
from backend.app.external_assets import PINNED_ASSETS
from backend.app.verification import engine_binary
from backend.app.verification.engine_binary import (
    ENGINE_PIN_NAME,
    resolve_engine_binary,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
VENDOR_DIR = REPO_ROOT / "vendor" / "nusmv"

#: The engine's SHA-256, restated by hand. `0107` decision 4 authorised the pin;
#: `P13-K` measured this number before the file was ever tracked, and
#: `vendor/nusmv/README.md` records how to reproduce it from a commit.
ENGINE_SHA256 = "a0aef81aabf1d686fbb07e0c32f93b23cd452bd49ca357f583ec7b51484b8c14"

#: The LGPL v2.1 text shipped beside the binary. The archive carries no licence
#: file of its own, so this copy is the whole of the compliance obligation.
LICENCE_SHA256 = "20e50fe7aae3e56378ebf0417d9de904f55a0e61e4df315333e632a4d3555d95"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# --- what ships ---------------------------------------------------------


def test_the_vendored_engine_matches_the_pin() -> None:
    """The bytes in the tree and the digest in the code are one number.

    This is the assertion the whole arrangement rests on. `resolve_external_binary`
    refuses a cached engine whose digest is not the pin, so a vendored file and a
    pin that drift apart do not fail loudly -- they make the engine unresolvable
    from the cache and silently fall through to `PATH`. Replacing the engine is
    therefore a change to the binary, to `PINNED_ASSETS`, to `vendor/nusmv/README.md`
    and to this test, together and deliberately.
    """
    engine = VENDOR_DIR / "NuSMV.exe"
    assert engine.is_file(), engine

    assert _sha256(engine) == ENGINE_SHA256
    assert PINNED_ASSETS[ENGINE_PIN_NAME].sha256 == ENGINE_SHA256


def test_the_licence_text_ships_with_the_binary() -> None:
    """LGPL v2.1 compliance is a file in the tree, not a promise in a document.

    The upstream archive contains no licence text in any of its 485 entries and
    the binary carries no licence string, so this repository is the first thing
    in the chain that redistributes NuSMV *with* its licence. If this file goes
    missing, the product ships a copyleft binary bare.
    """
    licence = VENDOR_DIR / "LGPL-2.1.txt"
    assert licence.is_file(), licence

    assert _sha256(licence) == LICENCE_SHA256

    text = licence.read_text(encoding="utf-8")
    assert "GNU LESSER GENERAL PUBLIC LICENSE" in text
    assert "Version 2.1, February 1999" in text


def test_the_vendored_directory_is_exempt_from_line_ending_translation() -> None:
    """`core.autocrlf` is true here; the pin holds only if the bytes do.

    `backend/app/ui/vendor/**`'s rule (`0041`) at the next scale up. Asserted in
    two parts because the first alone is vacuous: the rule must be *written*, and
    it must actually *reach* the files -- a rule that matches nothing reads
    exactly like a rule that works.
    """
    attributes = (REPO_ROOT / ".gitattributes").read_text(encoding="utf-8")
    assert "vendor/nusmv/** -text" in attributes

    for relative in ("NuSMV.exe", "LGPL-2.1.txt", "README.md"):
        result = subprocess.run(
            ["git", "check-attr", "text", "--", f"vendor/nusmv/{relative}"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip().endswith(": text: unset"), result.stdout


# --- the module's shape -------------------------------------------------


def test_the_pin_name_is_the_bare_asset_name() -> None:
    """`_candidate_names` adds the `.exe`; the pin never carries it.

    A constant spelled `"NuSMV.exe"` would still resolve a *bundled* file and
    would silently skip the digest-checked cache step, because the pin lookup is
    keyed on the name as given. The near-miss has no symptom, which is why it is
    pinned here rather than left to review.
    """
    assert ENGINE_PIN_NAME == "NuSMV"
    assert not ENGINE_PIN_NAME.lower().endswith(".exe")
    assert ENGINE_PIN_NAME in PINNED_ASSETS


def test_the_module_resolves_and_never_runs() -> None:
    """It imports no process starter, and it has no way to acquire one.

    `_run_cli` in `backend/app/llm/provider.py` is the only place the backend
    starts a child process, and it stays that way until `P14-F`. Asserted against
    the module's namespace *and* its source text: a lazy import inside a function
    body would leave the namespace clean and still start processes.

    The source scan is **anchored on import statements**, not on a bare token,
    and that is not a refinement -- it is the fix for a real failure. The first
    form of this test searched for the word itself and failed on the module's own
    docstring, which was busy promising not to import it. A check that a
    file's prose can break is a check that says nothing about its code.
    """
    for forbidden in ("subprocess", "os", "shutil"):
        assert not hasattr(engine_binary, forbidden), forbidden

    source = Path(engine_binary.__file__).read_text(encoding="utf-8")
    offenders = re.findall(
        r"^[ \t]*(?:import|from)[ \t]+(subprocess|os|shutil|multiprocessing)\b",
        source,
        re.MULTILINE,
    )
    assert offenders == [], offenders
    assert "Popen" not in source


# --- resolution order ---------------------------------------------------


def test_the_bundled_payload_wins_over_a_digest_valid_cache_copy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """(a) Frozen, the executable's `bin` sibling decides -- first, and without a
    digest check.

    A genuine ordering proof rather than an absence one: the cache root here is
    the real `vendor/nusmv/`, so the cache candidate is present *and* hashes to
    the pin, and the bundled file is junk that could not pass a digest check. The
    junk still wins, which is the documented order (`0017:84`, kept by `0070`
    decision 2) and the reason the bundled payload leans on the installer's
    SHA-256 manifest instead.
    """
    app_dir = tmp_path / "app"
    bundled = app_dir / "bin" / "NuSMV.exe"
    bundled.parent.mkdir(parents=True)
    bundled.write_bytes(b"not the engine, and not the pinned digest either")

    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(app_dir / "AutomationAIBackend.exe"))
    monkeypatch.setattr(external_assets, "_cache_root", lambda: VENDOR_DIR)
    monkeypatch.setattr(external_assets.shutil, "which", lambda _name: None)

    assert resolve_engine_binary() == str(bundled)


def test_a_cache_copy_whose_digest_is_not_the_pin_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """(b) The data root is writable, so a file sitting there proves nothing.

    `0070` decision 2's whole point: the digest is computed **at resolve time**,
    so a swap performed after the file was cached does not win. The refusal is a
    fall-through, not an exception -- resolution continues to `PATH`, which is
    empty here, so the answer is `None`.
    """
    cache = tmp_path / "data" / "bin"
    cache.mkdir(parents=True)
    (cache / "NuSMV.exe").write_bytes(b"an impostor with the right file name")

    monkeypatch.setattr(external_assets, "_bundled_root", lambda: None)
    monkeypatch.setattr(external_assets, "_cache_root", lambda: cache)
    monkeypatch.setattr(external_assets.shutil, "which", lambda _name: None)

    assert resolve_engine_binary() is None


def test_a_cache_copy_whose_digest_is_the_pin_resolves(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """(c) The same step, with the real engine, against the real pin.

    The mirror of the test above, and the pair is what makes either meaningful:
    without this one, `None` could mean "the digest gate works" or "the cache
    step is dead code", and nothing would tell them apart.
    """
    monkeypatch.setattr(external_assets, "_bundled_root", lambda: None)
    monkeypatch.setattr(external_assets, "_cache_root", lambda: VENDOR_DIR)
    monkeypatch.setattr(external_assets.shutil, "which", lambda _name: None)

    assert resolve_engine_binary() == str(VENDOR_DIR / "NuSMV.exe")


def test_a_miss_everywhere_returns_none(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The caller owns the error, exactly as the seam does.

    Nothing here raises `AssetUnavailableError`: that belongs to `ensure_asset`,
    which this block deliberately ships no caller for.
    """
    monkeypatch.setattr(external_assets, "_bundled_root", lambda: None)
    monkeypatch.setattr(external_assets, "_cache_root", lambda: tmp_path / "empty")
    monkeypatch.setattr(external_assets.shutil, "which", lambda _name: None)

    assert resolve_engine_binary() is None
