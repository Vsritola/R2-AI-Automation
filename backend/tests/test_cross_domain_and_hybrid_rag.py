"""Headless E2E tests for Milestone 3:
- Cross-domain graph edges (`tag_bind`, `sql_touches`, `manual_mentions`)
- Personalized PageRank (`backend/app/graph/pagerank.py` consuming `write_scores` & `top_scored_nodes`)
- Tri-Modal Hybrid RRF Retrieval (`sqlite-vec` + `FTS5` BM25 + `PageRank`, plus offline fallback)
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

import httpx
import pytest
from fastapi import FastAPI, Request

from backend.app.graph.cross_domain import link_cross_domain_edges
from backend.app.graph.models import EdgeKind
from backend.app.graph.pagerank import compute_personalized_pagerank, score_and_top_nodes
from backend.app.graph.project_walk import ingest_project
from backend.app.graph.store import GraphQuery, GraphStore
from backend.app.llm.embeddings import EmbeddingClient
from backend.app.manuals.ingester import FastOcrManualIngester, manual_id_for_source
from backend.app.manuals.store import ManualStore
from backend.app.rag.hybrid import TriModalHybridRetriever

pytestmark = pytest.mark.anyio
REPO_ROOT = Path(__file__).resolve().parent.parent.parent


@dataclass
class EmbedTwinState:
    requests: list[list[str]] = field(default_factory=list)


def _hashed_embed(text: str, dim: int = 8) -> list[float]:
    """Deterministic keyword-aware bag-of-trigrams vector so twin tests rank semantically."""
    vec = [0.0] * dim
    for token in text.lower().replace("_", " ").split():
        idx = int(hashlib.sha256(token.encode("utf-8")).hexdigest(), 16) % dim
        vec[idx] += 1.0
    norm = sum(x * x for x in vec) ** 0.5 or 1.0
    return [x / norm for x in vec]


def _create_embedding_twin(state: EmbedTwinState) -> FastAPI:
    app = FastAPI()

    @app.post("/v1/embeddings")
    async def embeddings(request: Request) -> dict[str, object]:
        body = await request.json()
        texts = [str(t) for t in body["input"]]
        state.requests.append(texts)
        return {
            "data": [
                {"index": idx, "embedding": _hashed_embed(txt)}
                for idx, txt in enumerate(texts)
            ]
        }

    return app


def _build_multi_domain_workspace(root: Path) -> None:
    """Create a realistic PlantLine workspace mixing TwinCAT PLC, InTouch HMI, C#, and SQL."""
    plc_dir = root / "PlantLine_PLC"
    plc_dir.mkdir(parents=True)
    (plc_dir / "PlantLine_PLC.plcproj").write_text("<Project/>", encoding="utf-8")
    (plc_dir / "FB_Conveyor.TcPOU").write_text(
        (REPO_ROOT / "testdata/project/PlantLine/PlantLine_PLC/POUs/Devices/FB_Conveyor.TcPOU").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (plc_dir / "FB_Vfd.TcPOU").write_text(
        (REPO_ROOT / "testdata/project/PlantLine/PlantLine_PLC/POUs/Devices/FB_Vfd.TcPOU").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (plc_dir / "FB_Interlock.TcPOU").write_text(
        (REPO_ROOT / "testdata/project/PlantLine/PlantLine_PLC/POUs/Control/FB_Interlock.TcPOU").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (plc_dir / "FB_Sensor_Discrete.TcPOU").write_text(
        (REPO_ROOT / "testdata/project/PlantLine/PlantLine_PLC/POUs/Devices/FB_Sensor_Discrete.TcPOU").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (plc_dir / "FB_AlarmManager.TcPOU").write_text(
        (REPO_ROOT / "testdata/project/PlantLine/PlantLine_PLC/POUs/Control/FB_AlarmManager.TcPOU").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (plc_dir / "GVL_Alarms.TcGVL").write_text(
        (REPO_ROOT / "testdata/project/PlantLine/PlantLine_PLC/GVLs/GVL_Alarms.TcGVL").read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    hmi_dir = root / "HMI"
    hmi_dir.mkdir()
    (hmi_dir / "PlantTags.csv").write_text(
        ":mode=ask\n"
        ":IODisc,Comment,AccessName,ItemName\n"
        "ConveyorJamTag,Conveyor jam alarm,PLC1,FB_Conveyor\n"
        "AlarmAckTag,Global ack,PLC1,GVL_Alarms.bGlobalAck\n",
        encoding="utf-8",
    )

    app_dir = root / "SupervisorApp"
    app_dir.mkdir()
    (app_dir / "AlarmSync.cs").write_text(
        """
namespace Plant.Supervisor {
    public class AlarmSync {
        public void RecordFault() {
            var q = "INSERT INTO alarm_log (code, message) VALUES (45, 'SYST-045')";
        }
    }
}
""",
        encoding="utf-8",
    )

    sql_dir = root / "Database"
    sql_dir.mkdir()
    (sql_dir / "schema.sql").write_text(
        (REPO_ROOT / "testdata/sql/schema.sql").read_text(encoding="utf-8"),
        encoding="utf-8",
    )


async def test_cross_domain_links_pagerank_and_trimodal_hybrid_rrf(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify tag_bind + sql_touches + manual_mentions + PPR + Tri-Modal & Offline RRF."""
    ws = tmp_path / "ws"
    _build_multi_domain_workspace(ws)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AUTOMATIONAI_PROJECTS_ROOT", str(tmp_path))

    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    store.close()
    await ingest_project(store, Path("ws"))

    store.open()
    try:
        # Ingest our FANUC & InTouch manuals so manual_mentions also resolve against ws.
        ingester = FastOcrManualIngester()
        manual_store = ManualStore(store)
        for rel in (
            "testdata/manuals/FANUC_R30iB_Alarm_Troubleshooting_Ref.pdf",
            "testdata/manuals/InTouch_MES_SQL_Tag_Spec.md",
        ):
            p = REPO_ROOT / rel
            mid = manual_id_for_source(rel)
            parsed = await ingester.ingest(p, manual_id=mid)
            manual_store.upsert_manual(
                manual_id=mid,
                source_path=rel,
                content_hash=manual_store.file_sha256(p),
                parsed=parsed,
            )

        counts = link_cross_domain_edges(store)
        assert counts["tag_bind"] >= 1
        assert counts["sql_touches"] >= 1
        assert counts["manual_mentions"] >= 2

        with store._reader_connection() as conn:
            edge_kinds = {
                str(r[0])
                for r in conn.execute("SELECT DISTINCT kind FROM edges").fetchall()
            }
        assert EdgeKind.TAG_BIND.value in edge_kinds
        assert EdgeKind.SQL_TOUCHES.value in edge_kinds

        # Verify Personalized PageRank writes scores & top_scored_nodes returns conveyor neighborhood.
        conv_nodes = store.query(GraphQuery(name="FB_Conveyor"))
        assert len(conv_nodes.nodes) == 1
        conv_id = conv_nodes.nodes[0].id
        top_nodes = score_and_top_nodes(
            store, [conv_id], limit=10, seed_label="conv_fault"
        )
        top_names = {n.name for n in top_nodes}
        assert "FB_Conveyor" in top_names
        assert any(name in top_names for name in ("FB_Vfd", "FB_Interlock", "ConveyorJamTag"))

        node_ppr, chunk_ppr = compute_personalized_pagerank(
            store, [conv_id], include_manual_links=True, persist=False
        )
        assert node_ppr[conv_id] > 0.0
        assert chunk_ppr  # linked manual chunks receive PPR mass!

        # 1) Offline BM25 + PageRank RRF (no EmbeddingClient configured)
        offline_retriever = TriModalHybridRetriever(store, embedding_client=None)
        offline_res = await offline_retriever.search(
            "SRVO-062 FB_Conveyor jam alarm_log",
            limit=8,
            seed_node_ids=[conv_id],
        )
        assert offline_res.used_vector is False
        assert offline_res.used_fts is True
        assert offline_res.used_pagerank is True
        assert len(offline_res.hits) >= 4
        assert any(h.item_type == "manual_chunk" for h in offline_res.hits)
        assert any(h.item_type == "code" for h in offline_res.hits)

        # 2) Full Tri-Modal (sqlite-vec + FTS5 + Personalized PageRank) via Embedding Twin
        twin_state = EmbedTwinState()
        embed_client = EmbeddingClient(
            provider="ollama",
            model="nomic-embed-text",
            endpoint="http://twin/v1",
            transport=httpx.ASGITransport(app=_create_embedding_twin(twin_state)),  # type: ignore[arg-type]
        )
        tri_retriever = TriModalHybridRetriever(store, embedding_client=embed_client)
        indexed_nodes, indexed_chunks = await tri_retriever.index_missing_vectors()
        assert indexed_nodes >= 4
        assert indexed_chunks >= 4
        assert len(twin_state.requests) >= 2

        tri_res = await tri_retriever.search(
            "SRVO-062 BZAL pulse coder alarm FB_Conveyor",
            limit=8,
            seed_node_ids=[conv_id],
        )
        assert tri_res.used_vector is True
        assert tri_res.used_fts is True
        assert tri_res.used_pagerank is True
        assert any("vec" in h.modalities for h in tri_res.hits)
        assert any("fts" in h.modalities for h in tri_res.hits)
        assert any("ppr" in h.modalities for h in tri_res.hits)
    finally:
        store.close()
