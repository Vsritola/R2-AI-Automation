"""DEF-33's symptom at the bundle seam — `P4-D`.

`build_code_chunks` (`backend/app/context/sources.py:248`) slices a node's
chunk straight from its span, and the chunk is what the model sees. The
recorded defect: `FB_AlarmManager.AcknowledgeAll`'s span covered its
`<Declaration>` block alone, so the one line its body actually writes —
`GVL_Alarms.bGlobalAck := TRUE;` — never entered the bundle, and a real
model either refused the task or guessed an identifier
(`MILESTONE_2_MASTER_OUTLINE.md` §1.3, `DEF-33`).

Pinned through `build_code_chunks` rather than `_node_text` directly so the
assertion holds the whole path from parsed node to chunk text, containment
check included.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from backend.app.context.sources import build_code_chunks
from backend.app.graph.store import FileIndexState
from backend.app.parsers.st_parser import StructuredTextParser

REPO_ROOT = Path(__file__).resolve().parents[2]
ALARM_MANAGER = Path(
    "testdata/project/PlantLine/PlantLine_PLC/POUs/Control/FB_AlarmManager.TcPOU"
)


@pytest.fixture(autouse=True)
def _run_from_repo_root(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(REPO_ROOT)


def test_acknowledge_all_chunk_contains_the_identifier_its_body_writes() -> None:
    result = StructuredTextParser().parse(ALARM_MANAGER)
    node = next(n for n in result.nodes if n.name == "AcknowledgeAll")

    # The lookup answers with the parse this test already holds, so the
    # DEF-61 staleness check passes and DEF-33's assertion is unchanged
    # (`0140` decision 3 -- the boundary takes a lookup, not a store).
    code = build_code_chunks(
        [node],
        (REPO_ROOT / "testdata").resolve(),
        indexed=lambda _: FileIndexState(
            path=node.file,
            content_hash=result.content_hash,
            parser_name=result.parser_name,
            parser_version=result.parser_version,
        ),
    )
    chunks, unreadable = code.chunks, code.unreadable

    assert unreadable == []
    assert code.stale == []
    assert len(chunks) == 1
    assert "GVL_Alarms.bGlobalAck" in chunks[0].text
