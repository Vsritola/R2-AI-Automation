"""`DEF-61` at the context read boundary -- `0140` decisions 2, 3 and 4.

A file edited after ingest used to be sliced by spans that no longer
described it, and the excerpt reached the page and the model as the node's
own source. The boundary now hashes the bytes it is about to slice, with the
function ingest hashed with, asks the store what it stored for that path
(`GraphStore.file_index_state`, `0140` decision 3), and leaves **every** unit
of a disagreeing file out: the ids ride in the code section's `excluded`,
followed by one parenthesized note per file naming the stored path and the
page's own remedy (`0140` decision 2). A file the index holds no row for is
stale too, because the store cannot vouch for what it never indexed (`0140`
decision 4).

Every fixture here COPIES the corpus under `tmp_path` and edits the copy.
Both reasons are load-bearing: a tracked file is never edited in place, so no
test can leave the working tree dirty or depend on what a checkout did to a
file (`DEF-65`); and `AUTOMATIONAI_PROJECTS_DIR` must resolve inside the
process working directory (`0027` decision 7), which is what makes the chdir
part of the fixture rather than tidiness.

The four `-k` groups this module is run in -- `boundary`, `route`,
`prompt_text` and `hygiene` -- partition it, and the last test below proves
that. The fourth group is `prompt_text` and not
`text` because pytest matches a keyword against every name in the item's
chain, this module's own filename included, and `test_context_staleness`
contains `text`.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

import jsonschema
import pytest
from fastapi.testclient import TestClient

from backend.app.context.budget import BUDGET_ENV, SectionName
from backend.app.context.sources import (
    STALE_NOTE_PREFIX,
    STALE_REMEDY,
    STORE_CAPPED_MARKER,
    CodeChunks,
    build_code_chunks,
    stale_note,
)
from backend.app.graph.models import (
    Domain,
    GraphNode,
    NodeKind,
    derive_node_id,
)
from backend.app.graph.project_walk import resolve_projects_root
from backend.app.graph.runtime import get_graph_store
from backend.app.graph.store import GraphStore
from backend.app.main import app
from backend.app.parsers.st_parser import StructuredTextParser

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
SELF = Path(__file__).resolve()
CORPUS = REPO_ROOT / "testdata" / "st" / "FB_Pump.TcPOU"
INDEXED_REL = "projects/P/FB_Pump.TcPOU"
UNINDEXED_REL = "projects/P/Other.TcPOU"
PROJECT = "P"
HEADERS = {"Authorization": "Bearer test-token"}

#: One line of `FB_Pump`'s implementation that no other unit's span covers.
#: Line 59, inside the POU's span (4-60) and outside every method's.
BODY_ONLY_LINE = "SUPER^.Init();"

client = TestClient(app)


class StaleRoot(NamedTuple):
    """The store, the indexed copy, and the projects root, for one test."""

    store: GraphStore
    copy: Path
    root: Path


@pytest.fixture
def stale_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[StaleRoot]:
    """A real parse of a COPY of the corpus, indexed, under a movable root.

    The movable-root form `big_store` in `test_context_preview_route.py`
    uses: chdir into `tmp_path` and point `AUTOMATIONAI_PROJECTS_DIR` at a
    `projects` directory inside it, so the copy is what the boundary opens
    and the copy is what a helper below edits.
    """
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AUTOMATIONAI_PROJECTS_DIR", "projects")
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    monkeypatch.delenv(BUDGET_ENV, raising=False)

    copy = tmp_path / INDEXED_REL
    copy.parent.mkdir(parents=True)
    shutil.copyfile(CORPUS, copy)

    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    store.index_file(
        StructuredTextParser().parse(Path(INDEXED_REL)), project=PROJECT
    )

    app.dependency_overrides[get_graph_store] = lambda: store
    try:
        yield StaleRoot(store, copy, resolve_projects_root())
    finally:
        app.dependency_overrides.pop(get_graph_store, None)
        store.close()


# --- helpers: every one edits the COPY's bytes -----------------------------


def insert_first_line(copy: Path) -> None:
    """Shift every span by one line, keeping the container parseable.

    The comment goes AFTER the XML declaration rather than before it: a
    declaration must be the first thing in the document, and the route group
    below re-indexes this same file to prove the note clears.
    """
    raw = copy.read_bytes()
    head, sep, tail = raw.partition(b"\n")
    assert sep, "the corpus is a single line"
    copy.write_bytes(head + sep + b"<!-- edited after ingest -->\n" + tail)


def truncate_below_spans(copy: Path) -> None:
    """Leave fewer lines than any node's span needs.

    Without a hash check `_node_text` clamps to `len(lines)` and returns a
    silently short chunk, which is the half of `DEF-61` a length check alone
    would miss.
    """
    kept = copy.read_bytes().split(b"\n")[:6]
    copy.write_bytes(b"\n".join(kept))


def rewrite_identical(copy: Path) -> None:
    """Write the same bytes back: a new mtime, an unchanged hash."""
    copy.write_bytes(copy.read_bytes())


def delete(copy: Path) -> None:
    copy.unlink()


def parse_unindexed(tmp_path: Path) -> list[GraphNode]:
    """A second copy of the same container, parsed and NOT indexed."""
    other = tmp_path / UNINDEXED_REL
    shutil.copyfile(CORPUS, other)
    result = StructuredTextParser().parse(Path(UNINDEXED_REL))
    return [n for n in result.nodes if n.kind is not NodeKind.FILE]


def pool_of(rel: str) -> list[GraphNode]:
    """The code nodes of one relative path, in parse order."""
    result = StructuredTextParser().parse(Path(rel))
    return [n for n in result.nodes if n.kind is not NodeKind.FILE]


def chunks_for(env: StaleRoot, nodes: list[GraphNode]) -> CodeChunks:
    return build_code_chunks(
        nodes, env.root, indexed=env.store.file_index_state
    )


def preview(**body: object):
    return client.post("/context/preview", headers=HEADERS, json=body)


def context_text(**body: object):
    return client.post("/context/text", headers=HEADERS, json=body)


def section_of(payload: dict, name: SectionName) -> dict:
    return next(s for s in payload["sections"] if s["name"] == name.value)


# --------------------------------------------------------------------------
# boundary -- E2, through `build_code_chunks` directly
# --------------------------------------------------------------------------


def test_boundary_a_fresh_file_yields_every_unit_sliced_as_before(
    stale_root: StaleRoot,
) -> None:
    """E2.1: the reader swap changes no chunk on the real container.

    The expected text is computed with the OLD reader -- `read_text` then
    `splitlines` -- so this is the equality F10 claims over ten synthetic
    byte shapes, held here on the container the product actually reads.
    """
    nodes = pool_of(INDEXED_REL)
    code = chunks_for(stale_root, nodes)

    assert code.stale == []
    assert code.notes == []
    assert code.unreadable == []
    assert [c.id for c in code.chunks] == [n.id for n in nodes]

    lines = stale_root.copy.read_text(
        encoding="utf-8", errors="replace"
    ).splitlines()
    for node, chunk in zip(nodes, code.chunks):
        start = max(1, node.span.start_line)
        end = min(len(lines), node.span.end_line)
        assert chunk.text == "\n".join(lines[start - 1 : end])


def test_boundary_an_inserted_line_makes_every_unit_stale(
    stale_root: StaleRoot,
) -> None:
    """E2.2: one note, naming the stored path and the page's remedy."""
    nodes = pool_of(INDEXED_REL)
    insert_first_line(stale_root.copy)
    code = chunks_for(stale_root, nodes)

    assert code.chunks == []
    assert code.unreadable == []
    assert code.stale == [n.id for n in nodes]
    assert code.notes == [stale_note(INDEXED_REL, indexed=True)]

    note = code.notes[0]
    assert note.startswith(STALE_NOTE_PREFIX)
    assert INDEXED_REL in note
    assert note.endswith(STALE_REMEDY + ")")
    assert "changed after it was indexed" in note


def test_boundary_rewriting_the_same_bytes_is_not_stale(
    stale_root: StaleRoot,
) -> None:
    """E2.3: the check is over content, never over a timestamp."""
    nodes = pool_of(INDEXED_REL)
    rewrite_identical(stale_root.copy)
    code = chunks_for(stale_root, nodes)

    assert code.stale == []
    assert code.notes == []
    assert len(code.chunks) == len(nodes)


def test_boundary_a_truncated_file_is_stale_not_a_short_chunk(
    stale_root: StaleRoot,
) -> None:
    """E2.4: the half a length check would miss (F2)."""
    nodes = pool_of(INDEXED_REL)
    truncate_below_spans(stale_root.copy)
    code = chunks_for(stale_root, nodes)

    assert code.chunks == []
    assert code.stale == [n.id for n in nodes]
    assert code.notes == [stale_note(INDEXED_REL, indexed=True)]


def test_boundary_a_deleted_file_is_unreadable_and_not_stale(
    stale_root: StaleRoot,
) -> None:
    """E2.5: an unopenable path keeps its own channel and gains no note.

    `resolve_readable_source` does not assert existence -- a contained path
    that is gone is a stale ROW, which the boundary has always reported as
    `unreadable`. Nothing about that answer changes here, and a note would
    misdescribe it: the index is not out of date, the file is missing.
    """
    nodes = pool_of(INDEXED_REL)
    delete(stale_root.copy)
    code = chunks_for(stale_root, nodes)

    assert code.unreadable == [n.id for n in nodes]
    assert code.stale == []
    assert code.notes == []
    assert code.chunks == []


def test_boundary_a_file_with_no_index_row_is_stale(
    stale_root: StaleRoot, tmp_path: Path
) -> None:
    """E2.6, `0140` decision 4: no row means the store cannot vouch for it."""
    nodes = parse_unindexed(tmp_path)
    code = chunks_for(stale_root, nodes)

    assert code.chunks == []
    assert code.stale == [n.id for n in nodes]
    assert code.notes == [stale_note(UNINDEXED_REL, indexed=False)]
    assert "is not in the index" in code.notes[0]


def test_boundary_one_stale_file_does_not_take_a_fresh_one_with_it(
    stale_root: StaleRoot, tmp_path: Path
) -> None:
    """E2.7: the exclusion is per file, and pool order survives it."""
    fresh = pool_of(INDEXED_REL)
    stale = parse_unindexed(tmp_path)
    mixed = [fresh[0], stale[0], fresh[1], stale[1]]

    code = chunks_for(stale_root, mixed)

    assert code.stale == [stale[0].id, stale[1].id]
    assert code.notes == [stale_note(UNINDEXED_REL, indexed=False)]
    assert [c.id for c in code.chunks] == [fresh[0].id, fresh[1].id]
    assert all(c.text for c in code.chunks)


# --------------------------------------------------------------------------
# route -- E3, through POST /context/preview
# --------------------------------------------------------------------------


def test_route_a_stale_file_is_excluded_and_named_on_the_wire(
    stale_root: StaleRoot,
) -> None:
    """E3: ids then the note in `excluded`, none of them in `included`."""
    fresh_payload = preview(prompt="why does the pump fault?").json()
    fresh_code = section_of(fresh_payload, SectionName.GRAPH_SELECTED_CODE)
    assert fresh_code["included"], "the fresh preview must not be empty"

    insert_first_line(stale_root.copy)

    response = preview(prompt="why does the pump fault?")
    assert response.status_code == 200
    payload = response.json()
    code = section_of(payload, SectionName.GRAPH_SELECTED_CODE)

    note = stale_note(INDEXED_REL, indexed=True)
    assert code["included"] == []
    assert note in code["excluded"]
    assert code["excluded"][-1] == note
    assert set(fresh_code["included"]) <= set(code["excluded"])
    assert note not in code["included"]
    assert payload["total_tokens"] < fresh_payload["total_tokens"]


def test_route_the_stale_bundle_still_validates_against_the_envelope(
    stale_root: StaleRoot,
) -> None:
    """E3, `0026` decision 8: a note in `excluded` moves no schema."""
    insert_first_line(stale_root.copy)
    payload = preview(prompt="why does the pump fault?").json()

    schema = json.loads(
        (SCHEMAS_DIR / "ContextBundle.schema.json").read_text(encoding="utf-8")
    )
    jsonschema.validate(instance=payload, schema=schema)


def test_route_indexing_the_file_again_clears_the_note(
    stale_root: StaleRoot,
) -> None:
    """E3: the remedy the note names is the remedy that works.

    The page tells the engineer to ingest the project again (`0043` Q3) and
    the note repeats it, so the pin is that doing so really does restore the
    excerpts rather than that the sentence is well phrased.
    """
    insert_first_line(stale_root.copy)
    stale_code = section_of(
        preview().json(), SectionName.GRAPH_SELECTED_CODE
    )
    assert stale_note(INDEXED_REL, indexed=True) in stale_code["excluded"]

    stale_root.store.index_file(
        StructuredTextParser().parse(Path(INDEXED_REL)), project=PROJECT
    )

    code = section_of(preview().json(), SectionName.GRAPH_SELECTED_CODE)
    assert code["included"]
    assert not [e for e in code["excluded"] if e.startswith(STALE_NOTE_PREFIX)]


def test_route_the_capped_marker_still_rides_last_behind_the_note(
    stale_root: StaleRoot, monkeypatch: pytest.MonkeyPatch
) -> None:
    """E3, `0125` decision 3: the note goes in BEFORE the capped marker.

    The bound as imported by `sources` is lowered exactly as
    `test_a_store_capped_read_is_reported_in_excluded` lowers it, so the
    seam under test is the real one: `truncated` riding back from the store
    and becoming the marker, with this block's note already in the list.
    """
    monkeypatch.setattr("backend.app.context.sources.MAX_QUERY_LIMIT", 3)
    insert_first_line(stale_root.copy)

    code = section_of(preview().json(), SectionName.GRAPH_SELECTED_CODE)
    note = stale_note(INDEXED_REL, indexed=True)

    assert STORE_CAPPED_MARKER in code["excluded"]
    assert code["excluded"][-1] == STORE_CAPPED_MARKER
    assert note in code["excluded"]
    assert code["excluded"].index(note) < code["excluded"].index(
        STORE_CAPPED_MARKER
    )


# --------------------------------------------------------------------------
# prompt_text -- E4, through POST /context/text
# --------------------------------------------------------------------------


def test_prompt_text_omits_what_a_stale_slice_would_have_sent(
    stale_root: StaleRoot,
) -> None:
    """E4: the omission is visible in the text that would leave the machine.

    `/generate` shares `build_prompt_payload` with this route by
    construction (`0032` decision 3), so pinning the text here pins what the
    model would have been sent; a second pin on the generate route would
    only re-assert the same call.
    """
    fresh = context_text(project=PROJECT, prompt="add a start interlock")
    assert fresh.status_code == 200, fresh.text
    assert BODY_ONLY_LINE in fresh.json()["prompt"]

    insert_first_line(stale_root.copy)

    stale = context_text(project=PROJECT, prompt="add a start interlock")
    assert stale.status_code == 200, stale.text
    body = stale.json()
    assert BODY_ONLY_LINE not in body["prompt"]
    assert "add a start interlock" in body["prompt"]


# --------------------------------------------------------------------------
# hygiene -- E6
# --------------------------------------------------------------------------

SOURCES = REPO_ROOT / "backend" / "app" / "context" / "sources.py"


def test_hygiene_the_reader_reads_bytes_and_hashes_them_once() -> None:
    """E6: one read, one hash, and the hash is ingest's own function.

    A second `read_bytes` would reopen the door `DEF-61` came through: the
    file could change between the read that was hashed and the read that was
    sliced, and the check would pass on text nobody verified.
    """
    source = SOURCES.read_text(encoding="utf-8")

    assert "read_text" not in source
    assert source.count("read_bytes(") == 1
    assert "from backend.app.parsers.base import content_hash_bytes" in source
    assert "import hashlib" not in source


def test_hygiene_a_note_is_told_from_a_unit_by_its_first_character() -> None:
    """E6, F18: every note opens with `(` and no node id ever can."""
    notes = (
        stale_note("projects/P/A.TcPOU", indexed=True),
        stale_note("projects/P/A.TcPOU", indexed=False),
        STORE_CAPPED_MARKER,
    )
    for note in notes:
        assert note[0] == "("
        assert note.isascii(), note

    for domain in Domain:
        for kind in NodeKind:
            node_id = derive_node_id(
                kind=kind,
                domain=domain,
                project=PROJECT,
                file=INDEXED_REL,
                qualified_name="FB_Pump.Run",
            )
            assert node_id[0] != "("
            assert node_id.startswith(domain.value)


def test_hygiene_decoding_bytes_matches_the_reader_that_was_replaced() -> None:
    """E6, F10: the reader swap is byte-neutral over ten byte shapes.

    LF, CRLF, CR, mixed, a BOM, a form feed, an invalid byte, empty, no
    trailing newline, a trailing CR. If any of these decoded differently the
    swap would silently change a chunk's text, which is the one thing this
    block promised not to do.
    """
    shapes = (
        b"a\nb\nc\n",
        b"a\r\nb\r\nc\r\n",
        b"a\rb\rc\r",
        b"a\r\nb\nc\rd",
        b"\xef\xbb\xbfa\r\nb\n",
        b"a\x0cb\nc",
        b"a\xffb\r\nc",
        b"",
        b"only",
        b"a\nb\r",
    )
    scratch = Path(tempfile.mkdtemp())
    try:
        for index, raw in enumerate(shapes):
            target = scratch / str(index)
            target.write_bytes(raw)
            assert target.read_text(
                encoding="utf-8", errors="replace"
            ).splitlines() == raw.decode("utf-8", "replace").splitlines()
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def test_hygiene_this_module_is_ascii_and_stored_lf() -> None:
    """E6, `DEF-65`: a test may not assert what a CHECKOUT does to a file.

    The working copy's CR count is a property of `core.autocrlf` on the
    machine that checked the file out, and it differs between this machine
    and `windows-latest`. What IS a repository property is the index, and
    `git ls-files --eol` reports it: `i/lf` is the stored form and reads the
    same everywhere. ASCII is checkout-independent -- a CR is below 128
    either way -- so that half reads the bytes on disk.

    `git ls-files` lists INDEX entries, so this is red until the module is
    staged. That is the intended order: `git add` it before the first run.
    """
    created = (SELF,)
    for path in created:
        raw = path.read_bytes()
        assert not [byte for byte in raw if byte > 127], f"{path.name} is not ASCII"
        assert raw.count(b"\n") > 0

    # DERIVED from the same tuple the ASCII half reads, then held to the
    # name in writing -- a hand-kept second list shrinks both what the pin
    # checks and what it compares against, and goes on passing (`P16-D`).
    stored = tuple(path.relative_to(REPO_ROOT).as_posix() for path in created)
    assert stored == ("backend/tests/test_context_staleness.py",), stored

    listing = subprocess.run(
        ["git", "ls-files", "--eol", "--", *stored],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
    )
    assert listing.returncode == 0, listing.stderr
    rows = [row for row in listing.stdout.splitlines() if row.strip()]
    assert len(rows) == len(stored), rows
    for row in rows:
        assert row.split()[0] == "i/lf", row


def test_hygiene_the_four_k_groups_partition_this_module() -> None:
    """E6: every test is in exactly one `-k` group, and none in two.

    The evidence runs this module four times, once per group. A test in no
    group would never run and the evidence would not notice; a test in two
    would be counted twice.
    """
    groups = ("boundary", "route", "prompt_text", "hygiene")
    names = [
        name
        for name in vars(sys.modules[__name__])
        if name.startswith("test_")
    ]
    assert len(names) >= 14, names
    for name in names:
        matched = [group for group in groups if group in name]
        assert len(matched) == 1, (name, matched)
