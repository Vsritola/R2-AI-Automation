"""`incremental.py` (W5, S2-10) — content-hash change detection, composed.

`test_store.py::test_changed_files_reasons` already proves the store's own
`changed_files` against hand-supplied `FileIndexState` values. This module
deliberately does **not** restate that. What it proves is the composition
`incremental.py` actually performs: hashing **real bytes off disk** through
`content_hash_file`, attaching a **real parser's** identity, and delegating the
comparison unchanged. The distinction matters — a composition bug (hashing
decoded text, or pinning a parser version at import time) passes every
store-level assertion and still returns the wrong ingest set.

The re-index/recompute test at the end proves decision `0016` Q6's *recomputes*
branch: `node_scores` is a query-seeded cache, a re-index drops it through the
schema's `ON DELETE CASCADE`, and a cache miss is not an error. `pagerank.py`
is out of scope here (`W5-H.b`, cut), so the cache is written through the
store's own frozen `write_scores` — the property under test is the cache
contract, not any scoring algorithm.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

import pytest

from backend.app.graph.incremental import files_needing_reparse, index_state_for
from backend.app.graph.models import Domain, GraphNode, NodeKind, Span
from backend.app.graph.store import FileChangeReason, GraphStore
from backend.app.parsers.base import (
    DegradationStage,
    ParserResult,
    content_hash_bytes,
    content_hash_file,
)

# --- Fixture builders -------------------------------------------------------


class _StubParser:
    """A `Parser` whose only live members are its identity.

    The Protocol is implemented in full so `incremental.py`'s `Parser`
    annotation type-checks structurally; `parse` is never reached, because this
    block tests composition rather than parsing.
    """

    def __init__(self, name: str = "st", version: str = "1.0.0") -> None:
        self._name = name
        self._version = version

    @property
    def name(self) -> str:
        return self._name

    @property
    def version(self) -> str:
        return self._version

    @property
    def suffixes(self) -> tuple[str, ...]:
        return (".st",)

    def can_parse(self, path: Path) -> bool:
        return path.suffix.lower() in self.suffixes

    def parse(self, path: Path) -> ParserResult:
        raise NotImplementedError(
            "identity-only stub: this block tests composition, not parsing"
        )


def node(node_id: str, *, file: str, project: str = "P") -> GraphNode:
    """A minimal, valid `GraphNode` keyed by `node_id`."""
    return GraphNode(
        id=node_id,
        kind=NodeKind.POU,
        name=node_id,
        domain=Domain.PLC,
        project=project,
        file=file,
        span=Span(start_line=1, start_col=0, end_line=1, end_col=5),
        attrs={},
    )


def write(root: Path, relative_path: str, data: bytes) -> Path:
    """Write `data` to `root/relative_path` as raw bytes, creating parents.

    Bytes rather than text so the line-ending test below controls the exact
    on-disk content it is asserting about.
    """
    target = root / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return target


def result_for(
    root: Path,
    relative_path: str,
    parser: _StubParser,
    *,
    nodes: list[GraphNode] | None = None,
) -> ParserResult:
    """A `ParserResult` carrying the file's **real** on-disk hash.

    Indexing with the true hash is what makes "unchanged" mean unchanged; a
    synthetic hash here would make every later comparison vacuous.
    """
    return ParserResult(
        source_file=relative_path,
        nodes=nodes if nodes is not None else [],
        edges=[],
        warnings=[],
        stage=DegradationStage.STRUCTURED,
        content_hash=content_hash_file(root / relative_path),
        parser_name=parser.name,
        parser_version=parser.version,
    )


@pytest.fixture()
def store(tmp_path: Path) -> Iterator[GraphStore]:
    """An opened, schema-applied `GraphStore`, kept outside the scanned root."""
    s = GraphStore(db_path=tmp_path / "graph.db")
    s.open()
    s.apply_schema()
    try:
        yield s
    finally:
        s.close()


@pytest.fixture()
def root(tmp_path: Path) -> Path:
    """The repository root the candidates are relative to.

    A sibling of the database file, never its parent, so no test ever hashes
    or walks a `.db`/`-wal`/`-shm` artifact.
    """
    repo = tmp_path / "repo"
    repo.mkdir()
    return repo


# --- Task 1.3: the five change-detection cases, composed off disk -----------


def test_never_indexed_file_is_new(store: GraphStore, root: Path) -> None:
    """A file present on disk with no `files` row is `NEW`."""
    parser = _StubParser()
    write(root, "plc/new.st", b"PROGRAM Main\nEND_PROGRAM\n")

    changes = files_needing_reparse(store, root, [("plc/new.st", parser)])

    assert [(c.path, c.reason) for c in changes] == [
        ("plc/new.st", FileChangeReason.NEW)
    ]


def test_content_edited_on_disk_is_content_changed(
    store: GraphStore, root: Path
) -> None:
    """Editing the bytes after indexing reports `CONTENT_CHANGED`."""
    parser = _StubParser()
    write(root, "plc/a.st", b"PROGRAM A\nEND_PROGRAM\n")
    store.index_file(result_for(root, "plc/a.st", parser), project="P")

    write(root, "plc/a.st", b"PROGRAM A\nVAR x : INT; END_VAR\nEND_PROGRAM\n")
    changes = files_needing_reparse(store, root, [("plc/a.st", parser)])

    assert [(c.path, c.reason) for c in changes] == [
        ("plc/a.st", FileChangeReason.CONTENT_CHANGED)
    ]


def test_parser_version_bump_with_identical_content_is_parser_changed(
    store: GraphStore, root: Path
) -> None:
    """Task 1.2: a version bump invalidates rows even when content is identical.

    The file is not rewritten between indexing and comparison — only the
    parser's `version` differs, and the identity must come from the parser
    object rather than from anything captured at index time.
    """
    write(root, "plc/b.st", b"PROGRAM B\nEND_PROGRAM\n")
    store.index_file(
        result_for(root, "plc/b.st", _StubParser(version="1.0.0")), project="P"
    )

    bumped = _StubParser(version="1.1.0")
    changes = files_needing_reparse(store, root, [("plc/b.st", bumped)])

    assert [(c.path, c.reason) for c in changes] == [
        ("plc/b.st", FileChangeReason.PARSER_CHANGED)
    ]


def test_content_and_parser_both_changed_reports_content_changed(
    store: GraphStore, root: Path
) -> None:
    """Decision `0015` Q13's precedence, seen through the composition.

    Content is compared first, so a file whose content *and* parser identity
    both changed is `CONTENT_CHANGED` — the store owns that ordering and this
    module must not re-derive or override it.
    """
    write(root, "plc/c.st", b"PROGRAM C\nEND_PROGRAM\n")
    store.index_file(
        result_for(root, "plc/c.st", _StubParser(version="1.0.0")), project="P"
    )

    write(root, "plc/c.st", b"PROGRAM C\nVAR y : BOOL; END_VAR\nEND_PROGRAM\n")
    changes = files_needing_reparse(
        store, root, [("plc/c.st", _StubParser(version="2.0.0"))]
    )

    assert [(c.path, c.reason) for c in changes] == [
        ("plc/c.st", FileChangeReason.CONTENT_CHANGED)
    ]


def test_unchanged_file_is_absent_from_the_result(
    store: GraphStore, root: Path
) -> None:
    """Unchanged in both content and parser identity means *no* `FileChange`.

    The omission is the signal — the result is the re-parse set, not a report
    on every candidate.
    """
    parser = _StubParser()
    write(root, "plc/d.st", b"PROGRAM D\nEND_PROGRAM\n")
    store.index_file(result_for(root, "plc/d.st", parser), project="P")

    assert files_needing_reparse(store, root, [("plc/d.st", parser)]) == []


# --- Composition properties the store-level test cannot reach ---------------


def test_line_ending_only_change_is_content_changed(
    store: GraphStore, root: Path
) -> None:
    """Hashing is over raw bytes, never decoded text.

    LF -> CRLF leaves the decoded text identical, so a hash over decoded text
    would call this file unchanged and keep the previous parse — including its
    now-wrong line map — forever.
    """
    parser = _StubParser()
    write(root, "plc/eol.st", b"PROGRAM E\nEND_PROGRAM\n")
    store.index_file(result_for(root, "plc/eol.st", parser), project="P")

    write(root, "plc/eol.st", b"PROGRAM E\r\nEND_PROGRAM\r\n")
    changes = files_needing_reparse(store, root, [("plc/eol.st", parser)])

    assert [c.reason for c in changes] == [FileChangeReason.CONTENT_CHANGED]


def test_index_state_echoes_the_callers_path_and_the_parsers_identity(
    root: Path,
) -> None:
    """`index_state_for` composes exactly three inputs and invents nothing."""
    parser = _StubParser(name="st", version="1.0.0")
    data = b"PROGRAM F\nEND_PROGRAM\n"
    write(root, "plc/f.st", data)

    state = index_state_for(root, "plc/f.st", parser)

    assert state.path == "plc/f.st"
    assert state.content_hash == content_hash_bytes(data)
    assert state.parser_name == "st"
    assert state.parser_version == "1.0.0"


def test_no_candidates_yields_no_changes(store: GraphStore, root: Path) -> None:
    """Nothing to compare is an empty re-parse set, not an error.

    The ingest caller reaches this whenever a scan finds no files it owns, so
    it must be an ordinary result rather than a special case.
    """
    assert files_needing_reparse(store, root, []) == []


# --- Decision `0016` Q6: the *recomputes* branch, proven not assumed --------


def test_reindex_drops_the_score_cache_and_a_recompute_restores_it(
    store: GraphStore, root: Path
) -> None:
    """`0016` Q6's recompute branch, driven by this module's re-parse decision.

    Scores are a cache of one query-seeded run, so re-indexing the scored
    node's file drops the cache row through `node_scores`' `ON DELETE CASCADE`
    and `top_scored_nodes` truthfully reports that it no longer covers the
    node. That miss is not an error and needs no `truncated`-style signal; the
    next seeded run recomputes. Scoring itself (`pagerank.py`) is cut at
    `W5-H.b`, so the cache is written through the store's frozen `write_scores`
    — the contract under test is the cache's, not any algorithm's.
    """
    parser = _StubParser()
    write(root, "plc/scored.st", b"PROGRAM S\nEND_PROGRAM\n")
    store.index_file(
        result_for(
            root,
            "plc/scored.st",
            parser,
            nodes=[node("scored_n1", file="plc/scored.st")],
        ),
        project="P",
    )

    store.write_scores({"scored_n1": 0.9}, seed="pump-fault")
    assert [n.id for n in store.top_scored_nodes(limit=10)] == ["scored_n1"]

    # The re-index is not assumed: this module decides the file needs it.
    write(root, "plc/scored.st", b"PROGRAM S\nVAR z : INT; END_VAR\nEND_PROGRAM\n")
    changes = files_needing_reparse(store, root, [("plc/scored.st", parser)])
    assert [c.reason for c in changes] == [FileChangeReason.CONTENT_CHANGED]

    store.index_file(
        result_for(
            root,
            "plc/scored.st",
            parser,
            nodes=[node("scored_n1", file="plc/scored.st")],
        ),
        project="P",
    )

    # The cascade cleared the cache; the node itself survived the re-index.
    assert store.top_scored_nodes(limit=10) == []
    assert files_needing_reparse(store, root, [("plc/scored.st", parser)]) == []

    store.write_scores({"scored_n1": 0.9}, seed="pump-fault")
    assert [n.id for n in store.top_scored_nodes(limit=10)] == ["scored_n1"]
