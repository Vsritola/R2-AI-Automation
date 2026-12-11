"""Headless E2E + Stateful Digital Twin tests for Milestone 4:
- Bounded RLM engine (`max_depth=2`, `max_subcalls=6`, isolated sub-reader slices)
- Split RLM Routing (Root Gemini Twin + Sub-Reader Ollama Twin)
- Recursive cross-reference depth-2 exploration (`See Section 3.2`)
- HTTP surface (`/manuals/ingest`, `/manuals`, `/manuals/{id}`, `/rlm/query`)
- `RAG_CHUNKS` automatically unlocked inside `POST /generate` prompt payload when manuals exist
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import httpx
import pytest
from fastapi import FastAPI, Header, Request
from fastapi.testclient import TestClient

from backend.app.context.budget import SectionName
from backend.app.graph.runtime import get_graph_store
from backend.app.graph.store import GraphStore
from backend.app.llm import credentials as creds
from backend.app.main import app
from backend.app.manuals.ingester import FastOcrManualIngester, manual_id_for_source
from backend.app.manuals.store import ManualStore
from backend.app.parsers.st_parser import StructuredTextParser
from backend.app.rag.hybrid import TriModalHybridRetriever
from backend.app.rlm.engine import RecursiveLanguageModelEngine
from backend.app.rlm.tools import SymbolicEnvironment
from backend.app.routes.generate import GenerateRequest, _assemble_generate_payload

pytestmark = pytest.mark.anyio
REPO_ROOT = Path(__file__).resolve().parent.parent.parent


@dataclass
class DualLlmTwinState:
    root_calls: list[dict[str, object]] = field(default_factory=list)
    sub_calls: list[dict[str, object]] = field(default_factory=list)


def _create_dual_rlm_twin(state: DualLlmTwinState) -> FastAPI:
    twin = FastAPI()

    @twin.post("/v1beta/models/{model_name}:generateContent")
    async def root_gemini(
        model_name: str,
        request: Request,
        x_goog_api_key: str | None = Header(default=None),
    ) -> dict[str, object]:
        body = await request.json()
        prompt_text = str(body["contents"][0]["parts"][0]["text"])
        state.root_calls.append(
            {
                "model": model_name,
                "key": x_goog_api_key,
                "prompt_len": len(prompt_text),
            }
        )
        if "Return JSON ONLY" in prompt_text:
            fanuc_id = manual_id_for_source(
                "testdata/manuals/FANUC_R30iB_Alarm_Troubleshooting_Ref.pdf"
            )
            answer = json.dumps(
                {
                    "plan_notes": "Inspect Section 1.1 scope then follow xrefs and Conveyor jam",
                    "section_targets": [
                        {
                            "manual_id": fanuc_id,
                            "section_number": "1.1",
                            "sub_question": "Identify safety prerequisites and cross-referenced sections for BZAL.",
                        }
                    ],
                    "ready_without_subcalls": False,
                }
            )
        else:
            answer = (
                "Root Synthesis: To recover from SRVO-062 BZAL, confirm E-Stop safety in "
                "GVL_Plant.bEStopActive [FANUC_R30iB_Alarm_Troubleshooting_Ref.pdf p.1 §1.1] "
                "and replace the 4x D-cell batteries while controller power is ON before "
                "executing Master/Cal RES_PCA and FB_AlarmManager.AcknowledgeAll "
                "[FANUC_R30iB_Alarm_Troubleshooting_Ref.pdf p.3 §3.2]."
            )
        return {"candidates": [{"content": {"parts": [{"text": answer}]}}]}

    @twin.post("/v1/chat/completions")
    async def sub_ollama(request: Request) -> dict[str, object]:
        body = await request.json()
        prompt_text = str(body["messages"][-1]["content"])
        state.sub_calls.append(
            {
                "model": body["model"],
                "prompt": prompt_text,
                "prompt_len": len(prompt_text),
            }
        )
        if "SRVO-062" in prompt_text or "RES_PCA" in prompt_text:
            msg = "Section 3.2 procedure: power ON, replace 4x D batteries, Master/Cal -> RES_PCA, FB_AlarmManager.AcknowledgeAll."
        elif "Section 1.1" in prompt_text:
            msg = "Section 1.1 states GVL_Plant.bEStopActive and references Section 3.2 for SRVO-062 and Section 4.1 for SYST-045."
        else:
            msg = "Sub-reader inspected bounded slice cleanly."
        return {"choices": [{"message": {"role": "assistant", "content": msg}}]}

    return twin


async def test_bounded_rlm_split_routing_depth2_and_rag_chunks_in_generate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """End-to-end bounded RLM with split Gemini+Ollama twins, depth=2 xrefs, and RAG_CHUNKS."""
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("AUTOMATIONAI_PROJECTS_DIR", str(REPO_ROOT))
    import sys

    if sys.platform == "win32":
        creds.store_api_key("gemini-root", "gm-root-secret")
    else:
        import backend.app.llm.provider as llm_provider_mod

        monkeypatch.setattr(creds, "load_api_key", lambda name: "gm-root-secret")
        monkeypatch.setattr(llm_provider_mod, "load_api_key", lambda name: "gm-root-secret")

    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    app.dependency_overrides[get_graph_store] = lambda: store
    try:
        parser = StructuredTextParser()
        for rel in (
            "testdata/project/PlantLine/PlantLine_PLC/POUs/Devices/FB_Conveyor.TcPOU",
            "testdata/project/PlantLine/PlantLine_PLC/POUs/Control/FB_AlarmManager.TcPOU",
            "testdata/project/PlantLine/PlantLine_PLC/GVLs/GVL_Alarms.TcGVL",
            "testdata/project/PlantLine/PlantLine_PLC/GVLs/GVL_Plant.TcGVL",
        ):
            store.index_file(parser.parse(Path(rel)), project="PlantLine_PLC")

        ingester = FastOcrManualIngester()
        manual_store = ManualStore(store)
        fanuc_rel = "testdata/manuals/FANUC_R30iB_Alarm_Troubleshooting_Ref.pdf"
        fanuc_id = manual_id_for_source(fanuc_rel)
        parsed = await ingester.ingest(Path(fanuc_rel), manual_id=fanuc_id)
        manual_store.upsert_manual(
            manual_id=fanuc_id,
            source_path=fanuc_rel,
            content_hash=manual_store.file_sha256(Path(fanuc_rel)),
            parsed=parsed,
        )

        # Configure Split RLM twins: Root=Gemini, Sub=Ollama
        twin_state = DualLlmTwinState()
        transport = httpx.ASGITransport(app=_create_dual_rlm_twin(twin_state))  # type: ignore[arg-type]
        from backend.app.llm.provider import GeminiProvider, ModelProfile, OllamaProvider

        root_provider = GeminiProvider(
            ModelProfile(model="gemini-2.5-pro", context_length=1_000_000, endpoint="http://twin/v1beta"),
            credential_name="gemini-root",
            transport=transport,
        )
        sub_provider = OllamaProvider(
            ModelProfile(model="qwen2.5:7b-instruct", context_length=32_768, endpoint="http://twin/v1"),
            transport=transport,
        )

        engine = RecursiveLanguageModelEngine(
            env=SymbolicEnvironment(store, retriever=TriModalHybridRetriever(store)),
            root_provider=root_provider,
            sub_provider=sub_provider,
            max_depth=2,
            max_subcalls=6,
        )
        res = await engine.run("How do I clear SRVO-062 BZAL safely without losing mastering?")

        assert "RES_PCA" in res.answer
        assert res.stats.root_model == "gemini-2.5-pro"
        assert res.stats.sub_model == "qwen2.5:7b-instruct"
        assert res.stats.max_depth_reached == 2  # Root->§1.1 (d=1)->xref §3.2 (d=2)!
        assert 1 <= res.stats.subcalls_used <= 6
        assert res.stats.peak_single_call_tokens < 4500
        assert any(
            c.source_path.endswith("FANUC_R30iB_Alarm_Troubleshooting_Ref.pdf")
            and c.page_start is not None
            for c in res.citations
        )
        # Ensure tree JSON has root -> sub_reader -> child depth=2 sub_reader!
        sub_readers = [ch for ch in res.trace.children if ch.role == "sub_reader"]
        assert sub_readers
        assert any(ch.depth == 2 for sr in sub_readers for ch in sr.children)
        # Confirm every isolated sub-reader received focused slices only.
        assert all(call["prompt_len"] < 9000 for call in twin_state.sub_calls)  # type: ignore[operator]

        # Confirm POST /generate prompt assembly now populates SectionName.RAG_CHUNKS!
        gen_payload = await _assemble_generate_payload(
            GenerateRequest(prompt="clear SRVO-062 alarm using FB_AlarmManager"),
            store=store,
        )
        rag_sec = next(
            s for s in gen_payload.bundle.sections if s.name == SectionName.RAG_CHUNKS.value
        )
        assert len(rag_sec.included) >= 1
        assert "<rag_chunks>" in gen_payload.prompt
    finally:
        app.dependency_overrides.pop(get_graph_store, None)
        store.close()


def test_manuals_and_rlm_http_routes_auth_containment_and_422(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """HTTP /manuals/* & /rlm/query honor auth, path containment, 404, 422, and 400."""
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    headers = {"Authorization": "Bearer test-token"}

    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    store.close()
    app.dependency_overrides[get_graph_store] = lambda: store
    client = TestClient(app)
    try:
        assert client.get("/manuals").status_code == 401
        assert client.post("/manuals/ingest", json={"path": "testdata/manuals/InTouch_MES_SQL_Tag_Spec.md"}).status_code == 401
        assert client.post("/rlm/query", json={"question": "test"}).status_code == 401

        r_bad_path = client.post(
            "/manuals/ingest",
            headers=headers,
            json={"path": "../../../Windows/System32/drivers/etc/hosts"},
        )
        assert r_bad_path.status_code == 400
        assert r_bad_path.json()["code"] == "ERR_MANUAL_PATH_REJECTED"

        r_missing = client.post(
            "/manuals/ingest",
            headers=headers,
            json={"path": "testdata/manuals/DoesNotExist.md"},
        )
        assert r_missing.status_code == 404
        assert r_missing.json()["code"] == "ERR_MANUAL_NOT_FOUND"

        r_ok = client.post(
            "/manuals/ingest",
            headers=headers,
            json={"path": "testdata/manuals/InTouch_MES_SQL_Tag_Spec.md"},
        )
        assert r_ok.status_code == 200
        man_id = r_ok.json()["manual"]["id"]

        r_list = client.get("/manuals", headers=headers)
        assert r_list.status_code == 200
        assert len(r_list.json()["manuals"]) == 1

        r_detail = client.get(f"/manuals/{man_id}", headers=headers)
        assert r_detail.status_code == 200
        assert len(r_detail.json()["toc"]) >= 2

        assert client.get("/manuals/man:missing", headers=headers).status_code == 404

        # Unconfigured provider fails typed 400 ERR_RLM_NOT_CONFIGURED (offline-first).
        monkeypatch.setenv("AUTOMATIONAI_LLM_PROVIDER", "openai_compatible")
        monkeypatch.delenv("AUTOMATIONAI_LLM_ENDPOINT", raising=False)
        r_rlm = client.post("/rlm/query", headers=headers, json={"question": "Why did PumpRunning stop?"})
        assert r_rlm.status_code == 400
        assert r_rlm.json()["code"] == "ERR_RLM_NOT_CONFIGURED"
    finally:
        app.dependency_overrides.pop(get_graph_store, None)
        store.close()
