"""The unified-diff producer (`P2-F`, decision `0035`).

Responsibility: turn the containers `apply.py` has already produced and proven
into a before-and-after listing a human can judge, and nothing else.

Both sides of the diff already exist in memory on every apply call --
`PreparedContainer.original` is the source bytes and `PreparedContainer.result.
content` is the produced bytes (`apply.py:128-141`) -- so this module obtains
nothing, opens nothing and writes nothing. It formats.

Three things worth knowing before changing anything here:

* **The diff is of the whole container, not of the changed code** (`0035`
  decision 1). What it does not show is the point: if only the changed code
  appears and every GUID and untouched line stays put, that is the proof the
  product exists to give. A code-only view would be cleaner and could not make
  that claim.
* **The decode is best-effort and for display only** (`0035` decision 4).
  `unwrap` decodes down a `utf-8-sig`/`cp1252`/lossy ladder and `UnwrapResult`
  carries no codec (`twincat_unwrap.py:84-98`), so the original encoding is not
  recoverable here. It cannot manufacture a false difference: the same decode
  is applied to both sides, and outside the serializer's substitutions the
  bytes are proven identical, so identical input decodes to identical output.
  Nothing decoded is ever written -- the bytes that would be applied are
  `RewrapResult.content`, which no decode touches.
* **Asking `unwrap` to report the codec it decoded with is an edit inside the
  serialization gate and is a halt**, not an in-flight decision (`0035`
  decision 4, `run-block` §5). It is deliberately not done here.
"""

from __future__ import annotations

import difflib

from pydantic import BaseModel, ConfigDict

from backend.app.apply import ApplyResult, PreparedContainer

#: Lines of unchanged context either side of a change. `n=0` is what
#: `test_apply_bridge.py:337-372` used for its one-hunk assertion; a payload
#: meant for human review wants surrounding lines, and under `0035` decision 1
#: those lines are the container's own markup -- which is exactly what the
#: engineer should see their code sitting inside (`0035`, in-flight item 3).
DIFF_CONTEXT_LINES = 3


def decode_for_display(raw: bytes) -> tuple[str, bool]:
    """Text for a diff, and whether characters had to be replaced to get it.

    Strict where the container is valid UTF-8, which is the overwhelmingly
    common case and is exact. Lossy otherwise, rather than refusing: refusing
    would leave the product unable to *review* a container class it can
    correctly *rewrite* (`0035` decision 4).
    """
    try:
        return raw.decode("utf-8"), False
    except UnicodeDecodeError:
        return raw.decode("utf-8", errors="replace"), True


class ContainerDiff(BaseModel):
    """The before-and-after listing for one container file."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The container's path as the index stores it, relative to the project
    #: root. The same string the generated answer's edits resolved to.
    file: str

    #: A unified diff of the whole container, before against after. Empty when
    #: the two are identical.
    diff: str

    #: Lines the change adds.
    lines_added: int

    #: Lines the change removes.
    lines_removed: int

    #: True when this file could not be read exactly as text and some
    #: characters are shown as placeholders. The diff is a view only: whatever
    #: is eventually written is the produced bytes, which this never touches.
    text_is_lossy: bool


class GeneratedDiff(BaseModel):
    """What a generated answer would do to the engineer's files, as a diff.

    Returned by GET /generate/{job_id}/diff. Every container the answer touches
    has already been produced and proven to re-open losslessly before this is
    assembled, so it describes a verified result rather than a proposal.
    Nothing in the engineer's own project has been written.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The generation job whose answer this describes.
    job_id: str

    #: The ingested project the answer's edits were resolved against.
    project: str

    #: One entry per container the answer touches, in stored-path order.
    containers: tuple[ContainerDiff, ...]


def diff_container(
    container: PreparedContainer, *, context_lines: int = DIFF_CONTEXT_LINES
) -> ContainerDiff:
    """The unified diff of one prepared container, before against after."""
    before, before_lossy = decode_for_display(container.original)
    after, after_lossy = decode_for_display(container.result.content)

    lines = list(
        difflib.unified_diff(
            before.splitlines(keepends=True),
            after.splitlines(keepends=True),
            fromfile=f"a/{container.file}",
            tofile=f"b/{container.file}",
            n=context_lines,
        )
    )

    # `unified_diff` emits the two `---`/`+++` headers or nothing at all, so
    # slicing them off counts exactly rather than guessing from the prefix --
    # a removed line whose own text begins with `--` would defeat a prefix
    # test.
    body = lines[2:]
    return ContainerDiff(
        file=container.file,
        diff="".join(lines),
        lines_added=sum(1 for line in body if line.startswith("+")),
        lines_removed=sum(1 for line in body if line.startswith("-")),
        text_is_lossy=before_lossy or after_lossy,
    )


def diff_apply_result(
    result: ApplyResult, *, job_id: str, project: str
) -> GeneratedDiff:
    """Every container one answer produced, as a reviewable diff."""
    return GeneratedDiff(
        job_id=job_id,
        project=project,
        containers=tuple(diff_container(item) for item in result.containers),
    )
