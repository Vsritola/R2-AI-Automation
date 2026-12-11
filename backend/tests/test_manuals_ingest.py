"""Tests for Milestone 2: Multimodal PDF/Markdown ingestion, OCR, Tier-3 Vision, & ToC links."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import httpx
import pymupdf  # type: ignore[import-not-found]
import pytest
from fastapi import FastAPI, Request
from PIL import Image, ImageDraw

from backend.app.graph.store import GraphStore
from backend.app.llm.provider import GeminiProvider, ModelProfile
from backend.app.llm import credentials as creds
from backend.app.manuals.ingester import (
    DoclingManualIngester,
    FastOcrManualIngester,
    manual_id_for_source,
)
from backend.app.manuals.store import ManualStore
from backend.app.parsers.st_parser import StructuredTextParser

pytestmark = pytest.mark.anyio
REPO_ROOT = Path(__file__).resolve().parent.parent.parent


@dataclass
class VisionTwinState:
    calls: list[dict[str, object]] = field(default_factory=list)


def _create_vision_twin(state: VisionTwinState) -> FastAPI:
    app = FastAPI()

    @app.post("/v1beta/models/{model_name}:generateContent")
    async def gemini_vision(model_name: str, request: Request) -> dict[str, object]:
        body = await request.json()
        state.calls.append({"model": model_name, "body": body})
        return {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "text": (
                                    "# 3.1 Optical Safety Chain Diagram\n"
                                    "Schematic links `GVL_Plant.bEStopActive` -> "
                                    "`FB_Interlock` -> `FB_Conveyor` -> `FB_Vfd` fault 0x7300."
                                )
                            }
                        ]
                    }
                }
            ]
        }

    return app


async def test_ingest_four_manual_reference_pack_and_cross_links(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ingest all 4 testdata/manuals files with ToC, cross-refs, FTS5, vectors, and PLC links."""
    monkeypatch.chdir(REPO_ROOT)
    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    try:
        # Index PLC code first so manual_mentions resolves real graph nodes.
        parser = StructuredTextParser()
        for rel in (
            "testdata/project/PlantLine/PlantLine_PLC/POUs/Devices/FB_Conveyor.TcPOU",
            "testdata/project/PlantLine/PlantLine_PLC/POUs/Devices/FB_Pump.TcPOU",
            "testdata/project/PlantLine/PlantLine_PLC/POUs/Control/FB_AlarmManager.TcPOU",
            "testdata/project/PlantLine/PlantLine_PLC/GVLs/GVL_Alarms.TcGVL",
            "testdata/project/PlantLine/PlantLine_PLC/GVLs/GVL_Plant.TcGVL",
        ):
            store.index_file(parser.parse(Path(rel)), project="PlantLine_PLC")

        ingester = FastOcrManualIngester()
        manual_store = ManualStore(store)

        pack_files = [
            "testdata/manuals/FANUC_R30iB_Alarm_Troubleshooting_Ref.pdf",
            "testdata/manuals/PlantLine_Conveyor_Functional_Spec.pdf",
            "testdata/manuals/Beckhoff_TwinCAT3_ADS_Drive_Manual.pdf",
            "testdata/manuals/InTouch_MES_SQL_Tag_Spec.md",
        ]
        total_links = 0
        for rel_path in pack_files:
            path = Path(rel_path)
            man_id = manual_id_for_source(rel_path)
            parsed = await ingester.ingest(path, manual_id=man_id)
            record, links = manual_store.upsert_manual(
                manual_id=man_id,
                source_path=rel_path,
                content_hash=manual_store.file_sha256(path),
                parsed=parsed,
            )
            total_links += links
            assert record.section_count >= 2
            assert record.chunk_count >= 2

        manuals = manual_store.list_manuals()
        assert len(manuals) == 4
        assert total_links >= 4

        fanuc_id = manual_id_for_source(
            "testdata/manuals/FANUC_R30iB_Alarm_Troubleshooting_Ref.pdf"
        )
        toc = manual_store.get_manual_toc(fanuc_id)
        assert any("SRVO-062" in s.title or "Encoder Recovery" in s.title for s in toc)

        # Verify "See Section 3.2" cross-ref resolves to Section 3.2.
        sec_1_chunks = manual_store.get_section_chunks(fanuc_id, "1.1")
        assert sec_1_chunks
        xref_targets = manual_store.resolve_cross_references(sec_1_chunks[0].id)
        assert any(s.section_number.startswith("3.2") for s in xref_targets)

        # Verify FTS5 full-text search + vec0 chunk KNN search work seamlessly.
        with store._reader_connection() as conn:
            fts_hits = conn.execute(
                "SELECT chunk_id, section_title FROM manual_chunks_fts "
                "WHERE manual_chunks_fts MATCH 'SRVO*'"
            ).fetchall()
        assert fts_hits

        first_chunk_id = sec_1_chunks[0].id
        written = manual_store.upsert_chunk_vectors(
            [(first_chunk_id, [1.0, 0.25, 0.5, 0.0])]
        )
        assert written == 1
        knn = manual_store.query_similar_chunks([1.0, 0.2, 0.5, 0.0], limit=1)
        assert knn and knn[0][0] == first_chunk_id
    finally:
        store.close()


async def test_tier3_vision_fallback_triggers_on_low_yield_pdf_page(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When PDF text + RapidOCR yield too few chars, Tier-3 Vision LLM transcribes PNG bytes."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    import sys

    if sys.platform == "win32":
        creds.store_api_key("vision-twin", "gm-vis-secret")
    else:
        import backend.app.llm.provider as llm_provider_mod

        monkeypatch.setattr(creds, "load_api_key", lambda name: "gm-vis-secret")
        monkeypatch.setattr(llm_provider_mod, "load_api_key", lambda name: "gm-vis-secret")

    # Build a synthetic blank/diagram-only PDF page that yields 0 text without Vision.
    pdf_path = tmp_path / "schematic_only.pdf"
    doc = pymupdf.open()
    page = doc.new_page(width=400, height=300)
    img = Image.new("RGB", (320, 200), "white")
    draw = ImageDraw.Draw(img)
    draw.rectangle([20, 20, 120, 100], outline="black", width=3)
    draw.rectangle([180, 20, 280, 100], outline="black", width=3)
    draw.line([(120, 60), (180, 60)], fill="black", width=3)
    import io

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    page.insert_image(pymupdf.Rect(20, 20, 340, 220), stream=buf.getvalue())
    doc.save(str(pdf_path))
    doc.close()

    state = VisionTwinState()
    vision_provider = GeminiProvider(
        ModelProfile(
            model="gemini-2.5-flash",
            context_length=1000000,
            endpoint="http://twin/v1beta",
        ),
        credential_name="vision-twin",
        transport=httpx.ASGITransport(app=_create_vision_twin(state)),  # type: ignore[arg-type]
    )

    ingester = FastOcrManualIngester(min_page_chars=40)
    parsed = await ingester.ingest(
        pdf_path,
        manual_id="man:vision-test",
        title="Optical Diagram",
        vision_provider=vision_provider,
    )
    assert parsed.vision_pages_used == 1
    assert len(state.calls) == 1
    assert any(chk.extraction_tier == "vision_llm" for chk in parsed.chunks)
    assert any("FB_Interlock" in chk.text for chk in parsed.chunks)


def test_docling_adapter_reports_optional_availability() -> None:
    """DoclingManualIngester exposes a clean optional-dependency check without crashing."""
    available = DoclingManualIngester.is_available()
    assert isinstance(available, bool)
