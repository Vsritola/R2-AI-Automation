"""Incremental re-indexing via content-hash change detection.

Responsibility: detect which files require re-indexing via content-hash
comparison; note that a parser-version bump invalidates that parser's rows
even when the underlying file content is unchanged.

Blueprint anchor: §6.

Wave / deliverable: W5 / S2-10.

Frozen symbols this module must consume, never redefine: ``changed_files``,
``FileChange``, ``FileChangeReason``, ``FileIndexState``, all from
``graph/store.py``; ``content_hash_bytes``, ``content_hash_file``, both from
``parsers/base.py``.

This module composes those two frozen surfaces and decides nothing itself. The
comparison belongs to the store and is never re-derived here — including
decision ``0015`` Q13's precedence, under which a file whose content *and*
parser identity both changed reports ``CONTENT_CHANGED`` rather than
``PARSER_CHANGED``, because a content change requires re-parsing regardless of
parser version. The output feeds the builder's ingest set ``C``
(decision ``0016`` Q4).

It has **no** role in scoring invalidation. Decision ``0016`` Q6 established
that ``node_scores`` is a cache of one query-seeded scoring run rather than a
durable per-node attribute, so there is nothing here to invalidate; a re-index
drops stale cache rows through the schema's ``ON DELETE CASCADE`` and the next
seeded run recomputes them.

Three things are deliberately the caller's, and none of them is this module's
to assume:

* **Parser dispatch.** ``parsers/base.py`` defers a parser registry to Wave 6,
  "once more than one parser exists to register", so the caller names the
  parser that claims each file rather than this module guessing one.
* **Repository-relative paths.** Paths pass through to ``changed_files``,
  which canonicalizes separators but does not refuse an absolute path; an
  absolute path therefore matches no indexed row and reports ``NEW``, costing
  a needless re-parse rather than a wrong graph (decision ``0016`` Q4 keeps
  re-parsing everything as the correctness floor). ``index_file`` already
  verifies and refuses at the write seam. A second refusal here would be a new
  path guard, which ``CLAUDE.md`` makes a halt-and-record surface, so it is
  named and left to the ingest caller rather than improvised in this block.
* **Deleted files.** A path that no longer exists on disk raises
  ``FileNotFoundError`` from ``content_hash_file``. Dropping an index row is
  ``remove_file``'s job; it is not a re-parse decision.
"""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

from backend.app.graph.store import FileChange, FileIndexState, GraphStore
from backend.app.parsers.base import Parser, content_hash_file

__all__ = ["files_needing_reparse", "index_state_for"]


def index_state_for(
    root: Path, relative_path: str, parser: Parser
) -> FileIndexState:
    """The on-disk identity of one file, in the shape ``changed_files`` takes.

    ``relative_path`` is repository-relative and is echoed into the
    ``FileIndexState`` verbatim; ``root`` only locates the bytes to hash, so
    the caller's path is what the comparison keys on (review finding F-02's
    rule, applied on the producing side).

    ``content_hash_file`` hashes raw bytes rather than decoded text, so a
    line-ending or encoding change registers as a content change here exactly
    as it does at the write seam.
    """
    return FileIndexState(
        path=relative_path,
        content_hash=content_hash_file(root / relative_path),
        parser_name=parser.name,
        parser_version=parser.version,
    )


def files_needing_reparse(
    store: GraphStore,
    root: Path,
    entries: Iterable[tuple[str, Parser]],
) -> list[FileChange]:
    """Which of ``entries`` need re-parsing, and why.

    ``entries`` pairs each repository-relative path with the parser that
    claims it. Files that are unchanged in both content and parser identity
    are **absent** from the result: ``changed_files`` reports only what must be
    re-parsed, and that omission is the signal.

    An empty ``entries`` yields an empty result through the same path as any
    other input. An early return was tried and removed: it was indistinguishable
    from delegating an empty candidate list, so no test could pin it, and
    ``V1_SLICE_MASTER_PLAN.md`` §6.4 admits an in-flight choice only when a test
    does.
    """
    candidates = [
        index_state_for(root, relative_path, parser)
        for relative_path, parser in entries
    ]
    return store.changed_files(candidates)
