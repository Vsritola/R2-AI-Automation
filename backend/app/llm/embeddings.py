"""Universal embedding client for Tri-Modal Hybrid RAG.

Supports OpenAI-compatible endpoints (``openai_compatible``, ``litellm``,
``openrouter``, ``voyage``, ``ollama``, ``openai``) and Google Gemini
``batchEmbedContents`` over pure ``httpx``, resolving credentials lazily from
the Windows DPAPI store via ``credential_name``.
"""

from __future__ import annotations

from collections.abc import Sequence

import httpx

from backend.app.config_store import (
    RAG_DEFAULT_ENDPOINTS,
    RAG_PROVIDER_GEMINI,
    RAG_PROVIDER_OLLAMA,
    resolve_rag_settings,
)
from backend.app.llm.provider import (
    DEFAULT_BACKOFF_SECONDS,
    DEFAULT_MAX_ATTEMPTS,
    DEFAULT_TIMEOUT_SECONDS,
    ProviderNotConfiguredError,
    ProviderResponseError,
    _load_credential_secret,
    _post_json_with_retry,
)

_KEYLESS_RAG_PROVIDERS = frozenset({RAG_PROVIDER_OLLAMA, "openai_compatible", "litellm"})


class EmbeddingClient:
    """Async batch embedding client over HTTP for configured RAG providers."""

    def __init__(
        self,
        *,
        provider: str,
        model: str,
        endpoint: str | None = None,
        credential_name: str | None = None,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        max_attempts: int = DEFAULT_MAX_ATTEMPTS,
        backoff_seconds: float = DEFAULT_BACKOFF_SECONDS,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.provider = provider
        self.model = model
        self.endpoint = (endpoint or RAG_DEFAULT_ENDPOINTS.get(provider, "")).strip()
        self.credential_name = credential_name
        self.timeout_seconds = timeout_seconds
        self.max_attempts = max_attempts
        self.backoff_seconds = backoff_seconds
        self._transport = transport

    def _auth_headers(self) -> dict[str, str]:
        required_for = None if self.provider in _KEYLESS_RAG_PROVIDERS else self.provider
        secret = _load_credential_secret(
            self.credential_name,
            required_for=required_for,
        )
        headers = {"content-type": "application/json"}
        if secret is None:
            return headers
        if self.provider == RAG_PROVIDER_GEMINI:
            headers["x-goog-api-key"] = secret
        else:
            headers["Authorization"] = f"Bearer {secret}"
        return headers

    async def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        """Compute embedding vectors matching input text order."""
        if not texts:
            return []
        if not self.model:
            raise ProviderNotConfiguredError("embedding model name is not configured")
        if not self.endpoint:
            raise ProviderNotConfiguredError(
                f"embedding endpoint for provider {self.provider!r} is not configured"
            )
        headers = self._auth_headers()
        if self.provider == RAG_PROVIDER_GEMINI:
            return await self._embed_gemini(texts, headers)
        return await self._embed_openai_compat(texts, headers)

    async def _embed_openai_compat(
        self,
        texts: Sequence[str],
        headers: dict[str, str],
    ) -> list[list[float]]:
        url = f"{self.endpoint.rstrip('/')}/embeddings"
        body = await _post_json_with_retry(
            url=url,
            endpoint_label=self.endpoint,
            headers=headers,
            payload={"model": self.model, "input": list(texts)},
            timeout_seconds=self.timeout_seconds,
            max_attempts=self.max_attempts,
            backoff_seconds=self.backoff_seconds,
            transport=self._transport,
        )
        raw_items = body.get("data")
        if not isinstance(raw_items, list) or len(raw_items) != len(texts):
            raise ProviderResponseError(
                "embedding response did not return one vector per input text"
            )
        indexed: list[tuple[int, list[float]]] = []
        for fallback_idx, item in enumerate(raw_items):
            if not isinstance(item, dict) or not isinstance(item.get("embedding"), list):
                raise ProviderResponseError("embedding entry was malformed")
            pos = int(item.get("index", fallback_idx))
            indexed.append((pos, [float(v) for v in item["embedding"]]))
        indexed.sort(key=lambda pair: pair[0])
        return [vec for _, vec in indexed]

    async def _embed_gemini(
        self,
        texts: Sequence[str],
        headers: dict[str, str],
    ) -> list[list[float]]:
        model_path = self.model if self.model.startswith("models/") else f"models/{self.model}"
        url = f"{self.endpoint.rstrip('/')}/{model_path}:batchEmbedContents"
        requests = [
            {"model": model_path, "content": {"parts": [{"text": text}]}}
            for text in texts
        ]
        body = await _post_json_with_retry(
            url=url,
            endpoint_label=self.endpoint,
            headers=headers,
            payload={"requests": requests},
            timeout_seconds=self.timeout_seconds,
            max_attempts=self.max_attempts,
            backoff_seconds=self.backoff_seconds,
            transport=self._transport,
        )
        embeddings = body.get("embeddings")
        if not isinstance(embeddings, list) or len(embeddings) != len(texts):
            raise ProviderResponseError(
                "Gemini embedding response did not match input count"
            )
        vectors: list[list[float]] = []
        for entry in embeddings:
            if not isinstance(entry, dict) or not isinstance(entry.get("values"), list):
                raise ProviderResponseError("Gemini embedding entry carried no values")
            vectors.append([float(v) for v in entry["values"]])
        return vectors


def resolve_embedding_client() -> EmbeddingClient | None:
    """Build an ``EmbeddingClient`` from ``resolve_rag_settings()``, or None if unconfigured."""
    settings = resolve_rag_settings()
    if not settings.provider or not settings.model:
        return None
    endpoint = settings.endpoint or RAG_DEFAULT_ENDPOINTS.get(settings.provider)
    if not endpoint:
        return None
    return EmbeddingClient(
        provider=settings.provider,
        model=settings.model,
        endpoint=endpoint,
        credential_name=settings.credential_name,
    )


__all__ = [
    "EmbeddingClient",
    "resolve_embedding_client",
]
