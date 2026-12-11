"""Headless E2E + Stateful Digital Twin tests for Milestone 1:
- Windows sqlite-vec KNN vector persistence & retrieval in GraphStore
- 5-Provider LLM + Multimodal Vision + Embedding Hub (Ollama, Gemini, Anthropic HTTP, OpenAI, DeepSeek)
- Split RLM Routing config surface (/config/rlm) & DPAPI credential boundary
"""

from __future__ import annotations

import base64
from dataclasses import dataclass, field
from pathlib import Path

import httpx
import pytest
from fastapi import FastAPI, Header, Request
from fastapi.testclient import TestClient

from backend.app.config_store import (
    RLM_MAX_DEPTH_ENV,
    RLM_SUB_MODEL_ENV,
    RLM_SUB_PROVIDER_ENV,
    resolve_rlm_settings,
)
from backend.app.graph.models import Domain, GraphNode, NodeKind, Span
from backend.app.graph.store import GraphStore
from backend.app.llm import credentials as creds
from backend.app.llm.embeddings import EmbeddingClient
from backend.app.llm.provider import (
    AnthropicHttpProvider,
    DeepSeekProvider,
    GeminiProvider,
    ModelProfile,
    OllamaProvider,
    OpenAIProvider,
    ProviderNotConfiguredError,
    VisionImage,
    build_provider,
)
from backend.app.main import app

pytestmark = pytest.mark.anyio


@dataclass
class TwinState:
    """Per-test stateful FastAPI digital twin journal."""

    journal: list[dict[str, object]] = field(default_factory=list)


def _create_provider_twin(state: TwinState) -> FastAPI:
    """Create a stateful multi-provider API digital twin in memory."""
    twin = FastAPI()

    @twin.post("/v1/chat/completions")
    async def openai_compat_chat(
        request: Request,
        authorization: str | None = Header(default=None),
    ) -> dict[str, object]:
        body = await request.json()
        state.journal.append(
            {
                "route": "/v1/chat/completions",
                "authorization": authorization,
                "body": body,
            }
        )
        last_msg = body["messages"][-1]["content"]
        has_img = isinstance(last_msg, list) and any(
            p.get("type") == "image_url" for p in last_msg if isinstance(p, dict)
        )
        return {
            "id": "chatcmpl-twin",
            "choices": [
                {
                    "message": {
                        "role": "assistant",
                        "content": (
                            f"openai:{body['model']}:vision={has_img}:call={len(state.journal)}"
                        ),
                    }
                }
            ],
        }

    @twin.post("/v1/embeddings")
    async def openai_compat_embeddings(
        request: Request,
        authorization: str | None = Header(default=None),
    ) -> dict[str, object]:
        body = await request.json()
        inputs = body["input"]
        state.journal.append(
            {
                "route": "/v1/embeddings",
                "authorization": authorization,
                "count": len(inputs),
                "model": body["model"],
            }
        )
        return {
            "data": [
                {"index": idx, "embedding": [float(idx + 1), 0.5, 0.25, 0.0]}
                for idx, _ in enumerate(inputs)
            ]
        }

    @twin.post("/v1/messages")
    async def anthropic_messages(
        request: Request,
        x_api_key: str | None = Header(default=None),
        anthropic_version: str | None = Header(default=None),
    ) -> dict[str, object]:
        body = await request.json()
        state.journal.append(
            {
                "route": "/v1/messages",
                "x_api_key": x_api_key,
                "anthropic_version": anthropic_version,
                "body": body,
            }
        )
        content = body["messages"][0]["content"]
        has_img = isinstance(content, list) and any(
            b.get("type") == "image" for b in content if isinstance(b, dict)
        )
        return {
            "id": "msg-twin",
            "content": [
                {
                    "type": "text",
                    "text": f"anthropic:{body['model']}:vision={has_img}:calls={len(state.journal)}",
                }
            ],
        }

    @twin.post("/v1beta/models/{model_name}:generateContent")
    async def gemini_generate(
        model_name: str,
        request: Request,
        x_goog_api_key: str | None = Header(default=None),
    ) -> dict[str, object]:
        body = await request.json()
        state.journal.append(
            {
                "route": f"/v1beta/models/{model_name}:generateContent",
                "x_goog_api_key": x_goog_api_key,
                "body": body,
            }
        )
        parts = body["contents"][0]["parts"]
        has_img = any("inlineData" in p for p in parts if isinstance(p, dict))
        return {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {"text": f"gemini:{model_name}:vision={has_img}:n={len(state.journal)}"}
                        ]
                    }
                }
            ]
        }

    @twin.post("/v1beta/models/{model_name}:batchEmbedContents")
    async def gemini_embed(
        model_name: str,
        request: Request,
        x_goog_api_key: str | None = Header(default=None),
    ) -> dict[str, object]:
        body = await request.json()
        reqs = body["requests"]
        state.journal.append(
            {
                "route": f"/v1beta/models/{model_name}:batchEmbedContents",
                "x_goog_api_key": x_goog_api_key,
                "count": len(reqs),
            }
        )
        return {
            "embeddings": [
                {"values": [0.1 * (i + 1), 0.9, 0.0, 0.2]}
                for i in range(len(reqs))
            ]
        }

    return twin


async def test_all_five_providers_and_multimodal_vision_against_twins(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every LLM + multimodal vision path speaks real wire JSON & lazy DPAPI credentials."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    import sys

    twin_keys = {
        "openai-cred": "sk-openai-twin",
        "deepseek-cred": "sk-deepseek-twin",
        "anthropic-cred": "sk-ant-twin",
        "gemini-cred": "gm-twin-secret",
    }
    if sys.platform == "win32":
        for k, v in twin_keys.items():
            creds.store_api_key(k, v)
    else:
        import backend.app.llm.provider as llm_provider_mod

        monkeypatch.setattr(creds, "load_api_key", lambda name: twin_keys[name])
        monkeypatch.setattr(llm_provider_mod, "load_api_key", lambda name: twin_keys[name])

    state = TwinState()
    twin = _create_provider_twin(state)
    transport = httpx.ASGITransport(app=twin)  # type: ignore[arg-type]
    png_bytes = b"\x89PNG\r\n\x1a\nfake-schematic-bytes"
    sample_image = VisionImage(data=png_bytes, mime_type="image/png")

    ollama = OllamaProvider(
        ModelProfile(model="qwen2.5-coder:7b", context_length=32768, endpoint="http://twin/v1"),
        transport=transport,
    )
    out_ollama = await ollama.complete("summarize FB_Pump", system="sys")
    assert out_ollama.startswith("openai:qwen2.5-coder:7b:vision=False")
    assert state.journal[-1]["authorization"] is None

    openai_p = OpenAIProvider(
        ModelProfile(model="gpt-4.1", context_length=128000, endpoint="http://twin/v1"),
        credential_name="openai-cred",
        transport=transport,
    )
    out_openai = await openai_p.complete_vision("read ladder diagram", [sample_image])
    assert out_openai.startswith("openai:gpt-4.1:vision=True")
    assert state.journal[-1]["authorization"] == "Bearer sk-openai-twin"

    deepseek_p = DeepSeekProvider(
        ModelProfile(model="deepseek-chat", context_length=65536, endpoint="http://twin/v1"),
        credential_name="deepseek-cred",
        transport=transport,
    )
    out_ds = await deepseek_p.complete("trace fault code")
    assert out_ds.startswith("openai:deepseek-chat:vision=False")
    assert state.journal[-1]["authorization"] == "Bearer sk-deepseek-twin"

    anthropic_p = AnthropicHttpProvider(
        ModelProfile(
            model="claude-sonnet-4-5",
            context_length=200000,
            endpoint="http://twin",
        ),
        credential_name="anthropic-cred",
        transport=transport,
    )
    out_ant = await anthropic_p.complete_vision(
        "inspect drive wiring diagram", [sample_image], system="be precise"
    )
    assert out_ant.startswith("anthropic:claude-sonnet-4-5:vision=True")
    assert state.journal[-1]["x_api_key"] == "sk-ant-twin"
    assert state.journal[-1]["anthropic_version"] == "2023-06-01"
    sent_b64 = state.journal[-1]["body"]["messages"][0]["content"][0]["source"]["data"]  # type: ignore[index]
    assert base64.b64decode(sent_b64) == png_bytes

    gemini_p = GeminiProvider(
        ModelProfile(
            model="gemini-2.5-flash",
            context_length=1000000,
            endpoint="http://twin/v1beta",
            supports_json_mode=True,
        ),
        credential_name="gemini-cred",
        transport=transport,
    )
    out_gem = await gemini_p.complete_vision(
        "extract alarm table", [sample_image], system="json output"
    )
    assert out_gem.startswith("gemini:gemini-2.5-flash:vision=True")
    assert state.journal[-1]["x_goog_api_key"] == "gm-twin-secret"
    assert state.journal[-1]["body"]["generationConfig"]["responseMimeType"] == "application/json"  # type: ignore[index]


async def test_hosted_providers_refuse_missing_dpapi_credential_lazily(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Hosted HTTPS transports construct quietly and fail cleanly without DPAPI credentials."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    gemini = build_provider("gemini", model="gemini-2.5-flash", credential_name=None)
    anthropic = build_provider("anthropic", model="claude-sonnet-4-5", credential_name=None)
    assert isinstance(gemini, GeminiProvider)
    assert isinstance(anthropic, AnthropicHttpProvider)
    with pytest.raises(ProviderNotConfiguredError):
        await gemini.complete("hello")
    with pytest.raises(ProviderNotConfiguredError):
        await anthropic.complete("hello")


async def test_embedding_client_openai_and_gemini_twins(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """EmbeddingClient embeds batches for Ollama/OpenAI and Gemini via DPAPI + httpx."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    import sys

    if sys.platform == "win32":
        creds.store_api_key("gemini-embed", "gm-embed-secret")
    else:
        import backend.app.llm.provider as llm_provider_mod

        monkeypatch.setattr(creds, "load_api_key", lambda name: "gm-embed-secret")
        monkeypatch.setattr(llm_provider_mod, "load_api_key", lambda name: "gm-embed-secret")

    state = TwinState()
    transport = httpx.ASGITransport(app=_create_provider_twin(state))  # type: ignore[arg-type]

    ollama_embed = EmbeddingClient(
        provider="ollama",
        model="nomic-embed-text",
        endpoint="http://twin/v1",
        transport=transport,
    )
    vecs_local = await ollama_embed.embed_texts(["CONVEYOR_JAM", "E_STOP"])
    assert len(vecs_local) == 2
    assert vecs_local[0] == [1.0, 0.5, 0.25, 0.0]

    gemini_embed = EmbeddingClient(
        provider="gemini",
        model="text-embedding-004",
        endpoint="http://twin/v1beta",
        credential_name="gemini-embed",
        transport=transport,
    )
    vecs_gem = await gemini_embed.embed_texts(["alarm SRVO-062"])
    assert len(vecs_gem) == 1
    assert state.journal[-1]["x_goog_api_key"] == "gm-embed-secret"


def test_graph_store_node_vector_upsert_and_knn_search(tmp_path: Path) -> None:
    """Windows sqlite-vec runtime loads in GraphStore and returns exact nearest neighbors."""
    store = GraphStore(db_path=tmp_path / "graph.db")
    store.open()
    store.apply_schema()
    try:
        span = Span(start_line=1, start_col=0, end_line=10, end_col=0)
        n1 = GraphNode(
            id="plc:pou:conv",
            kind=NodeKind.POU,
            name="FB_Conveyor",
            domain=Domain.PLC,
            project="PlantLine_PLC",
            file="PlantLine_PLC/POUs/FB_Conveyor.TcPOU",
            span=span,
            attrs={},
        )
        n2 = GraphNode(
            id="plc:pou:pump",
            kind=NodeKind.POU,
            name="FB_Pump",
            domain=Domain.PLC,
            project="PlantLine_PLC",
            file="PlantLine_PLC/POUs/FB_Pump.TcPOU",
            span=span,
            attrs={},
        )
        with store._writer_lock:  # test seed
            conn = store._require_writer()
            for node in (n1, n2):
                conn.execute(
                    """
                    INSERT INTO nodes (
                        id, kind, name, name_normalized, domain, project, file,
                        span_start_line, span_start_col, span_end_line, span_end_col, attrs_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '{}')
                    """,
                    (
                        node.id,
                        node.kind.value,
                        node.name,
                        node.name.casefold(),
                        node.domain.value,
                        node.project,
                        node.file,
                        span.start_line,
                        span.start_col,
                        span.end_line,
                        span.end_col,
                    ),
                )
            conn.commit()

        count = store.upsert_node_vectors(
            [
                ("plc:pou:conv", [1.0, 0.0, 0.0, 0.0]),
                ("plc:pou:pump", [0.0, 1.0, 0.0, 0.0]),
            ]
        )
        assert count == 2
        assert store.vector_dimension() == 4
        hits = store.query_similar_nodes([0.95, 0.05, 0.0, 0.0], limit=2)
        assert [node_id for node_id, _ in hits] == ["plc:pou:conv", "plc:pou:pump"]
        assert hits[0][1] < hits[1][1]
    finally:
        store.close()


def test_rlm_split_routing_config_route_and_env_precedence(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GET/POST /config/rlm stores split routing without accepting raw secrets."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    headers = {"Authorization": "Bearer test-token"}
    client = TestClient(app)

    r_initial = client.get("/config/rlm", headers=headers)
    assert r_initial.status_code == 200
    assert r_initial.json()["effective"]["max_depth"] == 2
    assert r_initial.json()["effective"]["max_subcalls"] == 6

    r_post = client.post(
        "/config/rlm",
        headers=headers,
        json={
            "sub_provider": "ollama",
            "sub_model": "qwen2.5:7b-instruct",
            "vision_provider": "gemini",
            "vision_model": "gemini-2.5-flash",
            "vision_credential_name": "gemini-key",
            "max_depth": 2,
            "max_subcalls": 8,
        },
    )
    assert r_post.status_code == 200
    body = r_post.json()
    assert body["effective"]["sub_provider"] == "ollama"
    assert body["effective"]["vision_provider"] == "gemini"
    assert body["sources"]["sub_provider"] == "saved"
    assert body["effective"]["max_subcalls"] == 8

    # Raw API keys are rejected with 422.
    assert (
        client.post("/config/rlm", headers=headers, json={"api_key": "sk-raw"}).status_code
        == 422
    )

    # Environment variables win over saved configuration cleanly.
    monkeypatch.setenv(RLM_SUB_PROVIDER_ENV, "gemini")
    monkeypatch.setenv(RLM_SUB_MODEL_ENV, "gemini-2.5-flash")
    monkeypatch.setenv(RLM_MAX_DEPTH_ENV, "3")
    resolved = resolve_rlm_settings()
    assert resolved.sub_provider == "gemini"
    assert resolved.sub_model == "gemini-2.5-flash"
    assert resolved.max_depth == 3
    assert resolved.sources["sub_provider"] == "environment"
