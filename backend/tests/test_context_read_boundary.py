"""The symlink-escape branch of the context read boundary — `P2R-B`.

`resolve_readable_source` (`backend/app/context/sources.py:91`) `resolve()`s
both sides before its containment comparison, which is what collapses `..`
and follows reparse points to their real target (`0030` decision 1). The
`..` and absolute forms have been pinned through the route since `P2-B`
(`test_context_preview_route.py:183-246`); the reparse-point form was pinned
nowhere — carried since the `P2-D` handoff, promoted at `P2R-A`, closed here
(decision `0037` decision 2).

Pinned at the function seam rather than through `POST /context/preview`
because the route fixture's projects root is the tracked `testdata/` tree
(`0027` decision 7 requires the root inside the process working directory)
and a reparse point cannot live in a tracked tree, while the route's
`ProjectPathRejectedError` -> 400 mapping is already pinned four ways and
needs no fifth.

On Windows the escape is a directory *junction* — creatable without
privilege, and the reparse shape the `P2R-A` security review named. There is
deliberately no skip path: a machine that cannot create the reparse point
fails loudly rather than passing vacuously.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

from backend.app.context.sources import resolve_readable_source
from backend.app.graph.project_walk import ProjectPathRejectedError

if sys.platform == "win32":
    import _winapi


def _plant_directory_reparse_point(target: Path, link: Path) -> None:
    """A junction on Windows, a symlink elsewhere. No fallback chain."""
    if sys.platform == "win32":
        _winapi.CreateJunction(str(target), str(link))
    else:
        os.symlink(target, link, target_is_directory=True)


def test_a_reparse_point_inside_the_root_that_lands_outside_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Textually contained, physically outside: refused at open.

    The stored path carries no `..`, no backslash and no drive letter, so
    every write-time check and every already-pinned read-time branch passes
    it. Only `resolve()` following the reparse point catches it.
    """
    root = tmp_path / "projects_root"
    outside = tmp_path / "outside"
    root.mkdir()
    outside.mkdir()
    (outside / "secret.txt").write_text("out-of-root", encoding="utf-8")
    _plant_directory_reparse_point(outside, root / "jx")
    monkeypatch.chdir(tmp_path)

    with pytest.raises(ProjectPathRejectedError) as refusal:
        resolve_readable_source("projects_root/jx/secret.txt", root.resolve())

    # 0027:188-190 — the refusal names the stored relative path, which came
    # from the caller's own project, and never the resolved target.
    assert "projects_root/jx/secret.txt" in str(refusal.value)
    assert str(outside) not in str(refusal.value)


def test_the_same_shape_without_the_reparse_point_is_contained(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The control: same root, same cwd, one directory level, no reparse.

    Passing here is what attributes the refusal above to the reparse point
    rather than to anything else in the fixture.
    """
    root = tmp_path / "projects_root"
    (root / "real").mkdir(parents=True)
    contained = root / "real" / "ok.txt"
    contained.write_text("in-root", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    resolved = resolve_readable_source("projects_root/real/ok.txt", root.resolve())

    assert resolved == contained.resolve()
