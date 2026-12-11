"""The LLM provider abstraction and its two transports (decision `0029`).

Two providers, deliberately reached in different ways:

- `OpenAICompatibleProvider` speaks the OpenAI-compatible chat-completions
  protocol over HTTP. This is what `BLUEPRINT_V2_4.md:111` specifies and it
  covers every local endpoint the blueprint names at `:58` - Ollama, vLLM,
  LM Studio - which is what keeps the air-gapped case (`0017` item 1 and
  seam 14) working.
- `AnthropicCliProvider` does **not** speak HTTP to Anthropic. It delegates
  to the separately installed, separately authenticated Claude Code CLI as a
  child process. It ships no SDK and holds no Anthropic credential; auth,
  updates and account management belong to that installed tool. This is
  `0029` decision 3, and that record states plainly that a subprocess
  transport is a **deviation** from `BLUEPRINT_V2_4.md:111`.

When this module landed nothing here was wired to a route; `/generate` wiring
arrived at `P2-D` (prompt templates at `P2-C`, `BLUEPRINT_V2_4.md:116`), and
today `backend/app/routes/generate.py` constructs both providers and drives
them. `backend/app/mock_llm.py` sat beside this module then -- its
`generate(str) -> str` was synchronous and shape-incompatible with an async
provider, so it was left unwrapped -- and was deleted at `P13-C` with the
eval harness. This paragraph claimed both era facts in the present tense
until `P15R-L` (P15D-10).
"""

from __future__ import annotations

import asyncio
import base64
import contextlib
import json
import math
import os
import tempfile
from abc import ABC, abstractmethod
from collections.abc import Awaitable, Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from typing import Final

import httpx
from pydantic import BaseModel, ConfigDict, Field

from backend.app import external_assets
from backend.app.jobs import resolve_data_dir
from backend.app.llm.credentials import (
    CredentialError,
    CredentialNotFoundError,
    load_api_key,
)

#: Blueprint 113's conservative heuristic: roughly this many characters per
#: token when no exact tokenizer is known for the model.
CHARS_PER_TOKEN = 3.5

#: Blueprint 113 requires "a conservative heuristic (chars/3.5) **plus a
#: safety margin**". The margin is required by the blueprint and is absent
#: from the `PROGRESS.md:84` board row, so it is named here rather than left
#: implicit. It is multiplicative and it only ever makes the estimate larger:
#: under-counting is what overflows a context window.
TOKEN_SAFETY_MARGIN = 1.15

#: Blueprint 115 requires request timeouts, retry-with-backoff on transient
#: failures, and a clear "endpoint unreachable" state. It gives **no numeric
#: values**. These three are decided in flight under master plan section 6.4 -
#: reversible, no public contract - and pinned by a test that asserts the
#: configured default rather than making a live call.
#:
#: The deadline was 60.0 until `P4R-A`. `0044`'s measurement put the default
#: model's answer to a minimal request at 57.4 s -- inside the old value's own
#: variance band, so the shipped configuration timed out on its first request
#: (`DEF-32`) -- and two real generations completed with every attempt under
#: 300 s. One constant for both transports, deliberately (`0045` decision 3);
#: the cost is that a genuinely hung endpoint takes this long to report.
DEFAULT_TIMEOUT_SECONDS = 300.0
DEFAULT_MAX_ATTEMPTS = 3
DEFAULT_BACKOFF_SECONDS = 0.5

#: The delegated CLI, resolved on PATH by name. Never a caller-supplied path
#: (`0029` decision 3).
CLI_EXECUTABLE_NAME = "claude"

#: How much of a failing transport's own words ride into an error message.
#: `0119` decision 3, fixed at `P15R-D`: the CLI reports many failures in its
#: JSON envelope on stdout and surfaced as `no stderr`, and an
#: OpenAI-compatible endpoint puts its reason in the response body
#: (`error.message`) and surfaced as a bare status code -- the reason was
#: gone, and characterising one abort of that shape cost `P14-J` 10 of 12
#: fixtures and 5 live calls. One bound for both transports, matching
#: `DEFAULT_TIMEOUT_SECONDS`'s one-constant convention (`0045` decision 3);
#: the cut keeps a pathological stream out of the log line while keeping the
#: reason in it.
ERROR_DETAIL_HEAD_CHARS = 500


def _detail_head(text: str) -> str:
    """The first `ERROR_DETAIL_HEAD_CHARS` characters, marked when cut.

    Whitespace-stripped first, so an all-whitespace stream reads as empty --
    the caller can then say nothing instead of appending a blank suffix.
    """
    stripped = text.strip()
    if len(stripped) <= ERROR_DETAIL_HEAD_CHARS:
        return stripped
    return stripped[:ERROR_DETAIL_HEAD_CHARS] + " ...(truncated)"


class ProviderError(Exception):
    """Base for every failure this layer reports.

    Carries no credential value, on purpose: these messages reach log lines
    and will reach an error envelope, and `0029` decision 1 forbids a
    credential appearing in either.
    """


class ProviderNotConfiguredError(ProviderError):
    """Nothing is configured yet, and that is the normal state.

    `0029` decision 4: offline-first (`0017` item 1) makes "no provider
    configured" the ordinary condition, not a startup failure. Parsing,
    indexing and browsing need no LLM. This is raised when generation is
    actually requested, and it names exactly what is missing.
    """


class ProviderUnavailableError(ProviderError):
    """A configured provider could not be reached.

    Blueprint 115's "endpoint unreachable" state. Distinct from
    `ProviderNotConfiguredError`: something *was* configured, and it failed.
    """


class ProviderResponseError(ProviderError):
    """The provider answered, but not with something usable.

    Raised rather than returning a partial or empty string: `0029` decision 3
    forbids returning anything partial as if it were an answer.
    """


class ModelProfile(BaseModel):
    """What one agent binds to, per `BLUEPRINT_V2_4.md:111`.

    The field list is **determined** by that line and is reproduced here
    exactly rather than redesigned:
    `{endpoint, model, context_length, supports_json_mode, supports_tools,
    tokenizer_hint, sampling}`.

    Not a wire type and not persisted - no `contracts/` schema carries any of
    this. Six quote-free greps over `contracts/` for `temperature`,
    `max_tokens`, `usage`, `provider`, `model_name` and `model` each exit 1
    with empty stdout, and `Job.schema.json` sets `additionalProperties:
    false` with no model, provider, usage or token field. The frozen contract
    positively excludes this shape, which is what lets it change without a
    contract change.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Base URL of an OpenAI-compatible endpoint. Ignored by
    #: `AnthropicCliProvider`, which has no endpoint to call.
    endpoint: str = ""
    model: str
    context_length: int = Field(gt=0)
    supports_json_mode: bool = False
    supports_tools: bool = False
    #: Names an exact tokenizer when one is known for the model. Carried but
    #: **not yet honoured**: no tokenizer ships in this block, so
    #: `count_tokens` uses the heuristic for every profile. When one lands,
    #: `LLMProvider.count_tokens` is the single place that changes.
    tokenizer_hint: str | None = None
    sampling: Mapping[str, float] = Field(default_factory=dict)


class VisionImage(BaseModel):
    """Binary image payload sent to multimodal vision providers."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    data: bytes
    mime_type: str = "image/png"

    def as_base64(self) -> str:
        """Return base64-encoded image bytes as ASCII text."""
        return base64.b64encode(self.data).decode("ascii")

    def as_data_uri(self) -> str:
        """Return an RFC 2397 data URI for OpenAI-compatible vision payloads."""
        return f"data:{self.mime_type};base64,{self.as_base64()}"


DEFAULT_PROVIDER_ENDPOINTS: Final[dict[str, str]] = {
    "ollama": "http://127.0.0.1:11434/v1",
    "openai": "https://api.openai.com/v1",
    "deepseek": "https://api.deepseek.com/v1",
    "anthropic": "https://api.anthropic.com",
    "gemini": "https://generativelanguage.googleapis.com/v1beta",
}


class LLMProvider(ABC):
    """One way of turning a prompt into text.

    `count_tokens` is a method here rather than a module function so the
    chars/3.5 estimate is an **implementation of this abstraction**, not a
    schema commitment - which is what `PROGRESS.md:84` asks for. A profile
    that later names an exact tokenizer overrides this method; no caller
    changes.
    """

    def __init__(self, profile: ModelProfile) -> None:
        self.profile = profile

    @abstractmethod
    async def complete(self, prompt: str, *, system: str | None = None) -> str:
        """Return the model's completion, or raise a `ProviderError`.

        Never returns a partial or placeholder answer. A caller that gets a
        string from this method got one from the model.
        """

    async def complete_vision(
        self,
        prompt: str,
        images: Sequence[VisionImage],
        *,
        system: str | None = None,
    ) -> str:
        """Return a completion grounded on image pages plus text, or raise."""
        raise ProviderNotConfiguredError(
            f"{type(self).__name__} does not support multimodal image inputs"
        )

    def count_tokens(self, text: str) -> int:
        """Estimate `text` in tokens, erring high (`BLUEPRINT_V2_4.md:113`).

        `ceil(len(text) / CHARS_PER_TOKEN * TOKEN_SAFETY_MARGIN)`. The margin
        is the blueprint's required safety margin; the rounding is up for the
        same reason the margin exists.
        """
        if not text:
            return 0
        return math.ceil(len(text) / CHARS_PER_TOKEN * TOKEN_SAFETY_MARGIN)


def _load_credential_secret(
    credential_name: str | None,
    *,
    required_for: str | None = None,
) -> str | None:
    """Resolve an API key lazily from the DPAPI credential store by name."""
    if credential_name is None:
        if required_for is not None:
            raise ProviderNotConfiguredError(
                f"{required_for} requires a stored DPAPI credential_name; set it "
                "using `python -m backend.app.llm.credentials set <name>` and "
                "reference that name in config"
            )
        return None
    try:
        return load_api_key(credential_name)
    except CredentialNotFoundError as exc:
        raise ProviderNotConfiguredError(str(exc)) from exc
    except CredentialError as exc:
        raise ProviderNotConfiguredError(
            f"stored credential {credential_name!r} could not be read: {exc}"
        ) from exc


async def _post_json_with_retry(
    *,
    url: str,
    endpoint_label: str,
    headers: Mapping[str, str],
    payload: Mapping[str, object],
    timeout_seconds: float,
    max_attempts: int,
    backoff_seconds: float,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, object]:
    """POST JSON with transient transport/5xx retry and structured error classification."""
    last_error: Exception | None = None
    async with httpx.AsyncClient(
        timeout=timeout_seconds, transport=transport
    ) as client:
        for attempt in range(max_attempts):
            try:
                response = await client.post(url, json=payload, headers=dict(headers))
            except httpx.TransportError as exc:
                last_error = exc
            else:
                if response.status_code < 400:
                    try:
                        body = response.json()
                    except json.JSONDecodeError as exc:
                        raise ProviderResponseError(
                            f"{endpoint_label} answered HTTP {response.status_code} "
                            "with a body that is not JSON: "
                            f"{_detail_head(response.text) or 'empty body'}"
                        ) from exc
                    if not isinstance(body, dict):
                        raise ProviderResponseError(
                            "response body was not a JSON object"
                        )
                    return body
                detail = _detail_head(response.text)
                suffix = f": {detail}" if detail else ""
                if response.status_code < 500:
                    raise ProviderResponseError(
                        f"{endpoint_label} refused the request with "
                        f"HTTP {response.status_code}{suffix}"
                    )
                last_error = ProviderUnavailableError(
                    f"{endpoint_label} returned HTTP {response.status_code}{suffix}"
                )

            if attempt + 1 < max_attempts:
                await asyncio.sleep(backoff_seconds * (2**attempt))

    raise ProviderUnavailableError(
        f"endpoint unreachable after {max_attempts} attempts: "
        f"{endpoint_label} ({last_error})"
    )


class OpenAICompatibleProvider(LLMProvider):
    """Chat completions over HTTP, per `BLUEPRINT_V2_4.md:111`.

    `credential_name` is the name a key is stored under in the DPAPI store
    (`backend/app/llm/credentials.py`). Leave it `None` for a local endpoint -
    Ollama, vLLM and LM Studio need no key, and asking for one would break
    the offline-first default. When it is set, the key is decrypted **lazily
    on first use**, never at import (`0029` decision 4, following
    `backend/app/graph/runtime.py:21-51`).
    """

    DEFAULT_ENDPOINT: str = ""
    REQUIRES_CREDENTIAL: bool = False
    PROVIDER_LABEL: str = "openai_compatible"

    def __init__(
        self,
        profile: ModelProfile,
        *,
        credential_name: str | None = None,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        max_attempts: int = DEFAULT_MAX_ATTEMPTS,
        backoff_seconds: float = DEFAULT_BACKOFF_SECONDS,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        super().__init__(profile)
        self.credential_name = credential_name
        self.timeout_seconds = timeout_seconds
        self.max_attempts = max_attempts
        self.backoff_seconds = backoff_seconds
        self._transport = transport

    @property
    def effective_endpoint(self) -> str:
        """Resolved base URL (profile endpoint, falling back to provider default)."""
        return (self.profile.endpoint or self.DEFAULT_ENDPOINT).strip()

    @property
    def completions_url(self) -> str:
        """The chat-completions URL derived from the profile's endpoint."""
        endpoint = self.effective_endpoint
        if not endpoint:
            raise ProviderNotConfiguredError(
                "no endpoint is configured for this model profile; set one "
                "before requesting generation"
            )
        return f"{endpoint.rstrip('/')}/chat/completions"

    def _auth_headers(self) -> dict[str, str]:
        """Bearer header when a credential is configured, else nothing."""
        secret = _load_credential_secret(
            self.credential_name,
            required_for=self.PROVIDER_LABEL if self.REQUIRES_CREDENTIAL else None,
        )
        if secret is None:
            return {}
        return {"Authorization": f"Bearer {secret}"}

    def build_payload(
        self,
        prompt: str,
        *,
        system: str | None = None,
        images: Sequence[VisionImage] = (),
    ) -> dict[str, object]:
        """The request body, sampling parameters and optional vision blocks included."""
        messages: list[dict[str, object]] = []
        if system:
            messages.append({"role": "system", "content": system})
        if images:
            content: list[dict[str, object]] = [{"type": "text", "text": prompt}]
            for image in images:
                content.append(
                    {
                        "type": "image_url",
                        "image_url": {"url": image.as_data_uri()},
                    }
                )
            messages.append({"role": "user", "content": content})
        else:
            messages.append({"role": "user", "content": prompt})

        payload: dict[str, object] = {
            "model": self.profile.model,
            "messages": messages,
        }
        if self.profile.supports_json_mode:
            payload["response_format"] = {"type": "json_object"}
        payload.update(self.profile.sampling)
        return payload

    async def complete(self, prompt: str, *, system: str | None = None) -> str:
        url = self.completions_url
        headers = self._auth_headers()
        payload = self.build_payload(prompt, system=system)
        body = await _post_json_with_retry(
            url=url,
            endpoint_label=self.effective_endpoint or self.profile.endpoint,
            headers=headers,
            payload=payload,
            timeout_seconds=self.timeout_seconds,
            max_attempts=self.max_attempts,
            backoff_seconds=self.backoff_seconds,
            transport=self._transport,
        )
        return _extract_openai_text(body)

    async def complete_vision(
        self,
        prompt: str,
        images: Sequence[VisionImage],
        *,
        system: str | None = None,
    ) -> str:
        url = self.completions_url
        headers = self._auth_headers()
        payload = self.build_payload(prompt, system=system, images=images)
        body = await _post_json_with_retry(
            url=url,
            endpoint_label=self.effective_endpoint or self.profile.endpoint,
            headers=headers,
            payload=payload,
            timeout_seconds=self.timeout_seconds,
            max_attempts=self.max_attempts,
            backoff_seconds=self.backoff_seconds,
            transport=self._transport,
        )
        return _extract_openai_text(body)


class OllamaProvider(OpenAICompatibleProvider):
    """Local Ollama transport (defaults to ``http://127.0.0.1:11434/v1``; keyless)."""

    DEFAULT_ENDPOINT = DEFAULT_PROVIDER_ENDPOINTS["ollama"]
    REQUIRES_CREDENTIAL = False
    PROVIDER_LABEL = "ollama"


class OpenAIProvider(OpenAICompatibleProvider):
    """OpenAI REST transport (defaults to ``https://api.openai.com/v1``)."""

    DEFAULT_ENDPOINT = DEFAULT_PROVIDER_ENDPOINTS["openai"]
    REQUIRES_CREDENTIAL = True
    PROVIDER_LABEL = "openai"


class DeepSeekProvider(OpenAICompatibleProvider):
    """DeepSeek OpenAI-compatible REST transport (defaults to ``https://api.deepseek.com/v1``)."""

    DEFAULT_ENDPOINT = DEFAULT_PROVIDER_ENDPOINTS["deepseek"]
    REQUIRES_CREDENTIAL = True
    PROVIDER_LABEL = "deepseek"


class AnthropicHttpProvider(LLMProvider):
    """Anthropic Messages API transport over HTTP with multimodal vision support."""

    DEFAULT_ENDPOINT = DEFAULT_PROVIDER_ENDPOINTS["anthropic"]
    DEFAULT_MAX_TOKENS = 4096
    API_VERSION = "2023-06-01"

    def __init__(
        self,
        profile: ModelProfile,
        *,
        credential_name: str | None = None,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        max_attempts: int = DEFAULT_MAX_ATTEMPTS,
        backoff_seconds: float = DEFAULT_BACKOFF_SECONDS,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        super().__init__(profile)
        self.credential_name = credential_name
        self.timeout_seconds = timeout_seconds
        self.max_attempts = max_attempts
        self.backoff_seconds = backoff_seconds
        self._transport = transport

    @property
    def effective_endpoint(self) -> str:
        return (self.profile.endpoint or self.DEFAULT_ENDPOINT).strip()

    @property
    def messages_url(self) -> str:
        base = self.effective_endpoint.rstrip("/")
        if base.endswith("/v1"):
            return f"{base}/messages"
        return f"{base}/v1/messages"

    def _auth_headers(self) -> dict[str, str]:
        api_key = _load_credential_secret(self.credential_name, required_for="anthropic")
        assert api_key is not None
        return {
            "x-api-key": api_key,
            "anthropic-version": self.API_VERSION,
            "content-type": "application/json",
        }

    def build_payload(
        self,
        prompt: str,
        *,
        system: str | None = None,
        images: Sequence[VisionImage] = (),
    ) -> dict[str, object]:
        content: list[dict[str, object]] = []
        for image in images:
            content.append(
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": image.mime_type,
                        "data": image.as_base64(),
                    },
                }
            )
        content.append({"type": "text", "text": prompt})

        max_tokens_raw = self.profile.sampling.get("max_tokens")
        max_tokens = (
            int(max_tokens_raw)
            if isinstance(max_tokens_raw, (int, float)) and max_tokens_raw > 0
            else self.DEFAULT_MAX_TOKENS
        )
        payload: dict[str, object] = {
            "model": self.profile.model,
            "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": content if images else prompt}],
        }
        if system:
            payload["system"] = system
        for key in ("temperature", "top_p"):
            if key in self.profile.sampling:
                payload[key] = self.profile.sampling[key]
        return payload

    async def _send(
        self,
        prompt: str,
        *,
        system: str | None = None,
        images: Sequence[VisionImage] = (),
    ) -> str:
        body = await _post_json_with_retry(
            url=self.messages_url,
            endpoint_label=self.effective_endpoint,
            headers=self._auth_headers(),
            payload=self.build_payload(prompt, system=system, images=images),
            timeout_seconds=self.timeout_seconds,
            max_attempts=self.max_attempts,
            backoff_seconds=self.backoff_seconds,
            transport=self._transport,
        )
        return _extract_anthropic_text(body)

    async def complete(self, prompt: str, *, system: str | None = None) -> str:
        return await self._send(prompt, system=system)

    async def complete_vision(
        self,
        prompt: str,
        images: Sequence[VisionImage],
        *,
        system: str | None = None,
    ) -> str:
        return await self._send(prompt, system=system, images=images)


class GeminiProvider(LLMProvider):
    """Google Gemini ``generateContent`` REST transport with native inline PNG vision."""

    DEFAULT_ENDPOINT = DEFAULT_PROVIDER_ENDPOINTS["gemini"]

    def __init__(
        self,
        profile: ModelProfile,
        *,
        credential_name: str | None = None,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        max_attempts: int = DEFAULT_MAX_ATTEMPTS,
        backoff_seconds: float = DEFAULT_BACKOFF_SECONDS,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        super().__init__(profile)
        self.credential_name = credential_name
        self.timeout_seconds = timeout_seconds
        self.max_attempts = max_attempts
        self.backoff_seconds = backoff_seconds
        self._transport = transport

    @property
    def effective_endpoint(self) -> str:
        return (self.profile.endpoint or self.DEFAULT_ENDPOINT).strip()

    @property
    def generate_url(self) -> str:
        model = self.profile.model.strip()
        if model.startswith("models/"):
            model = model[len("models/") :]
        return f"{self.effective_endpoint.rstrip('/')}/models/{model}:generateContent"

    def _auth_headers(self) -> dict[str, str]:
        api_key = _load_credential_secret(self.credential_name, required_for="gemini")
        assert api_key is not None
        return {
            "x-goog-api-key": api_key,
            "content-type": "application/json",
        }

    def build_payload(
        self,
        prompt: str,
        *,
        system: str | None = None,
        images: Sequence[VisionImage] = (),
    ) -> dict[str, object]:
        parts: list[dict[str, object]] = [{"text": prompt}]
        for image in images:
            parts.append(
                {
                    "inlineData": {
                        "mimeType": image.mime_type,
                        "data": image.as_base64(),
                    }
                }
            )
        payload: dict[str, object] = {
            "contents": [{"role": "user", "parts": parts}],
        }
        if system:
            payload["systemInstruction"] = {"parts": [{"text": system}]}
        gen_cfg: dict[str, object] = {}
        if "temperature" in self.profile.sampling:
            gen_cfg["temperature"] = self.profile.sampling["temperature"]
        if "top_p" in self.profile.sampling:
            gen_cfg["topP"] = self.profile.sampling["top_p"]
        if "max_tokens" in self.profile.sampling:
            gen_cfg["maxOutputTokens"] = int(self.profile.sampling["max_tokens"])
        if self.profile.supports_json_mode:
            gen_cfg["responseMimeType"] = "application/json"
        if gen_cfg:
            payload["generationConfig"] = gen_cfg
        return payload

    async def _send(
        self,
        prompt: str,
        *,
        system: str | None = None,
        images: Sequence[VisionImage] = (),
    ) -> str:
        body = await _post_json_with_retry(
            url=self.generate_url,
            endpoint_label=self.effective_endpoint,
            headers=self._auth_headers(),
            payload=self.build_payload(prompt, system=system, images=images),
            timeout_seconds=self.timeout_seconds,
            max_attempts=self.max_attempts,
            backoff_seconds=self.backoff_seconds,
            transport=self._transport,
        )
        return _extract_gemini_text(body)

    async def complete(self, prompt: str, *, system: str | None = None) -> str:
        return await self._send(prompt, system=system)

    async def complete_vision(
        self,
        prompt: str,
        images: Sequence[VisionImage],
        *,
        system: str | None = None,
    ) -> str:
        return await self._send(prompt, system=system, images=images)


def _extract_openai_text(body: object) -> str:
    """Pull the completion text out of an OpenAI-compatible response body."""
    if not isinstance(body, dict):
        raise ProviderResponseError("response body was not a JSON object")
    try:
        content = body["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise ProviderResponseError(
            "response did not carry choices[0].message.content"
        ) from exc

    if not isinstance(content, str) or not content:
        raise ProviderResponseError("response carried no completion text")
    return content


def _extract_anthropic_text(body: object) -> str:
    """Pull the text content blocks from an Anthropic Messages response body."""
    if not isinstance(body, dict):
        raise ProviderResponseError("response body was not a JSON object")
    blocks = body.get("content")
    if not isinstance(blocks, list) or not blocks:
        raise ProviderResponseError("response did not carry content blocks")
    parts = [
        str(block.get("text", ""))
        for block in blocks
        if isinstance(block, dict) and block.get("type") == "text"
    ]
    joined = "".join(parts).strip()
    if not joined:
        raise ProviderResponseError("response carried no completion text")
    return joined


def _extract_gemini_text(body: object) -> str:
    """Pull candidate text parts from a Gemini ``generateContent`` response body."""
    if not isinstance(body, dict):
        raise ProviderResponseError("response body was not a JSON object")
    try:
        parts = body["candidates"][0]["content"]["parts"]
    except (KeyError, IndexError, TypeError) as exc:
        raise ProviderResponseError(
            "response did not carry candidates[0].content.parts"
        ) from exc
    if not isinstance(parts, list) or not parts:
        raise ProviderResponseError("response carried no candidate text parts")
    text = "".join(
        str(part.get("text", ""))
        for part in parts
        if isinstance(part, dict) and isinstance(part.get("text"), str)
    ).strip()
    if not text:
        raise ProviderResponseError("response carried no completion text")
    return text


#: What `AnthropicCliProvider` calls to run the CLI. Injected in tests so no
#: test spawns a process or makes a network call.
CliRunner = Callable[[Sequence[str], str, float], Awaitable[tuple[int, str, str]]]


def resolve_cli_executable() -> str:
    """Absolute path to the Claude Code CLI, or raise.

    Resolved through seam 3's `resolve_external_binary`, whose inputs are
    code constants only - never caller input, request payload, or ingested
    project content (`0029` decision 3, as amended by `0070` decision 3;
    the safety property is unchanged). For the CLI the seam's earlier
    steps are provably vacuous - it is never bundled and never pinned, so
    PATH still decides in practice; `backend/tests/test_external_assets.py`
    pins the never-pinned half as a standing test.
    """
    found = external_assets.resolve_external_binary(CLI_EXECUTABLE_NAME)
    if found is None:
        raise ProviderNotConfiguredError(
            f"{CLI_EXECUTABLE_NAME!r} was not found on PATH; the Anthropic "
            "provider delegates to the separately installed Claude Code CLI "
            "(decision 0029 decision 3), so install and sign in to it before "
            "requesting generation"
        )
    return found


async def _run_cli(
    argv: Sequence[str], stdin_text: str, timeout_seconds: float
) -> tuple[int, str, str]:
    """Run `argv`, feed `stdin_text`, return `(returncode, stdout, stderr)`.

    The only place in this package that starts a process. Every constraint
    `0029` decision 3 lists is enforced here or by the caller that builds
    `argv`:

    - `create_subprocess_exec`, never `_shell`: no string is handed to a
      shell, so nothing in a prompt can become a command.
    - The prompt goes in on **stdin**. It is never an argument, where it
      would be visible in the process table and in shell history.
    - A hard timeout bounds the call and the child is killed on expiry.
    - No `CREATE_BREAKAWAY_FROM_JOB`. The WPF supervisor puts the backend in
      a Job Object with `KILL_ON_JOB_CLOSE`
      (`frontend/AutomationAI/Native/JobObject.cs:66`), and on Windows a
      child of a job member joins that job unless a breakaway flag is set.
      Setting none is what makes this child die with the backend.
    - A neutral cwd under the data directory, never the backend's own
      (`DEF-36`, `0047`): a development checkout's tracked Claude Code
      configuration would otherwise load into the child, and its blocking
      Stop hook displaced every JSON answer from the CLI envelope.
    """
    process = await asyncio.create_subprocess_exec(
        *argv,
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env=_child_environment(),
        cwd=_neutral_working_directory(),
    )
    try:
        stdout, stderr = await asyncio.wait_for(
            process.communicate(stdin_text.encode("utf-8")),
            timeout=timeout_seconds,
        )
    except asyncio.TimeoutError:
        process.kill()
        await process.wait()
        raise ProviderUnavailableError(
            f"{CLI_EXECUTABLE_NAME} did not answer within "
            f"{timeout_seconds:g}s and was terminated"
        ) from None

    return (
        process.returncode if process.returncode is not None else -1,
        stdout.decode("utf-8", errors="replace"),
        stderr.decode("utf-8", errors="replace"),
    )


def _child_environment() -> dict[str, str]:
    """The minimal, explicit environment handed to the delegated CLI.

    Built up rather than inherited, so the child cannot receive something
    merely because the backend happened to hold it. `0029` decision 3: the
    child never gets `AUTOMATIONAI_IPC_TOKEN` and never gets the DPAPI key.

    The CLI needs its own credentials, which it manages itself and keeps in
    the user profile - hence `USERPROFILE`/`HOME` and `APPDATA` - plus `PATH`
    to find its own runtime and `SYSTEMROOT`, without which Windows sockets
    fail to initialise.
    """
    keep = ("PATH", "SYSTEMROOT", "USERPROFILE", "HOME", "APPDATA", "LOCALAPPDATA")
    return {name: os.environ[name] for name in keep if name in os.environ}


def _neutral_working_directory() -> str:
    """An empty, product-owned directory for the delegated CLI's cwd.

    `DEF-36`: started with no cwd override, the child inherits the backend's
    working directory. A backend launched from a development checkout hands
    the CLI this repository, whose tracked `.claude/settings.json` carries a
    blocking Stop hook - it fired inside every delegated call, and the
    model's forced continuation displaced the JSON answer from the CLI
    envelope's `result` field, so every valid answer was rejected as
    invalid (six of six observed). Running from a directory the product owns
    means no project-level Claude Code configuration of any kind can load
    into a product call. User-level configuration is deliberately untouched:
    the CLI's own sign-in lives there, and `P4-A`'s clean-clone calls proved
    it does not interfere (`0047`).
    """
    directory = (resolve_data_dir() / "llm" / "cwd").resolve()
    directory.mkdir(parents=True, exist_ok=True)
    return str(directory)


@contextmanager
def _system_prompt_file(system: str | None) -> Iterator[str | None]:
    """A file holding `system` for `--system-prompt-file`, gone after the call.

    `0171` decision 4. Yields `None` when there is no system prompt, so no
    flag is passed and the tool runs with its own default -- the P15D-era rule
    that an empty system is none, which the replay key (`transcript_key`)
    depends on and which is unchanged.

    Beside the neutral cwd, never inside it: `<data dir>/llm/system/`, a
    directory the product owns for the reason `_neutral_working_directory`
    gives, one file per call so concurrent jobs never share one, created by
    `mkstemp` so the name is unguessable and the file is ours before it is
    written. UTF-8, which is what the tool reads; every shipped template is
    pure ASCII (censused at `P16R-L`), so the question cannot arise today.
    Removed in `finally`, after the child has exited or been killed. A
    removal that fails -- a scanner holding the handle, which Windows reports
    as `PermissionError` -- is not raised: the call's outcome is the model's
    answer, and what the file holds is the rendered template the caller
    passed as `system`, which in every shipped caller is a template and never
    project content (`0171` decision 6's table).
    """
    if not system:
        yield None
        return
    directory = (resolve_data_dir() / "llm" / "system").resolve()
    directory.mkdir(parents=True, exist_ok=True)
    handle, path = tempfile.mkstemp(prefix="system-", suffix=".md", dir=directory)
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="") as stream:
            stream.write(system)
        yield path
    finally:
        with contextlib.suppress(OSError):
            os.unlink(path)


class AnthropicCliProvider(LLMProvider):
    """Anthropic by delegation to the installed CLI (`0029` decision 3).

    Ships no Anthropic SDK, holds no Anthropic credential, and makes no HTTP
    request to `api.anthropic.com`. The installed tool owns its own sign-in
    and its own updates, which is the whole point of the design: nothing
    Anthropic is bundled into this program.

    This provider cannot work on an air-gapped OT network - the CLI needs
    internet and an account - and that is the intended boundary. The
    air-gapped case is served by `OpenAICompatibleProvider` against the local
    endpoints the blueprint names at `:58`.
    """

    def __init__(
        self,
        profile: ModelProfile,
        *,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        runner: CliRunner | None = None,
    ) -> None:
        super().__init__(profile)
        self.timeout_seconds = timeout_seconds
        self._runner: CliRunner = runner if runner is not None else _run_cli

    def build_argv(
        self, executable: str, *, system_prompt_path: str | None = None
    ) -> list[str]:
        """The exact argument vector. No prompt appears in it, ever.

        Flags are the ones the installed tool documents in its own `--help`,
        the first three captured at `0029` decision 3 and the rest at `P16R-L`
        from `claude 2.1.240` (`0171` decision 1), then measured on the tool's
        own `init` event rather than trusted from the help line:

        - `-p/--print` ("Print response and exit (useful for pipes)"),
          `--output-format` (`text` | `json` | `stream-json`, "only works with
          --print") and `--model`.
        - `--tools ""` ('Use "" to disable all tools') and
          `--strict-mcp-config` ("Only use MCP servers from --mcp-config,
          ignoring all other MCP configurations", with no `--mcp-config`
          given). Together they are `0161` decision 14's *every tool
          disallowed* (`0171` decision 2): `--tools ""` alone still offered
          54 MCP tools from the user's own configuration; the pair offers
          none and starts no MCP server. The empty string is a real argument
          -- the tool refuses `--tools` with no value -- so a marshalling
          layer that dropped it fails the call rather than widening it.
        - `--system-prompt-file <path>`, present only when a system prompt
          is given: the declaration is the whole system prompt (replace, not
          append -- `0171` decision 3) and travels by file, not by argument
          (`0171` decision 4), for the reason the prompt itself travels on
          stdin: an argument is visible in the process table. The path is
          the only thing the vector carries.
        """
        argv = [
            executable,
            "--print",
            "--output-format",
            "json",
            "--model",
            self.profile.model,
            "--tools",
            "",
            "--strict-mcp-config",
        ]
        if system_prompt_path is not None:
            argv += ["--system-prompt-file", system_prompt_path]
        return argv

    async def complete(self, prompt: str, *, system: str | None = None) -> str:
        executable = resolve_cli_executable()
        # `0171` decision 4: the system prompt reaches the tool as a system
        # prompt, through a file it reads at startup, and stdin carries the
        # prompt alone. Until `P16R-L` the two were joined with a blank line
        # in one stream (`0044` decision 7, observed and not fixed), so the
        # declaration's "delivered to you separately" was a paragraph break
        # on the default transport. An empty system is none, exactly as
        # before, so the replay key is unmoved.
        with _system_prompt_file(system) as system_prompt_path:
            argv = self.build_argv(executable, system_prompt_path=system_prompt_path)
            returncode, stdout, stderr = await self._runner(
                argv, prompt, self.timeout_seconds
            )
        if returncode != 0:
            # `0119` decision 3, fixed here (P15D-01): the installed CLI
            # reports many of its failures in its own JSON envelope on
            # stdout and writes nothing to stderr, so this message read
            # `no stderr` and the reason was gone. stdout rides along
            # exactly when stderr is empty; stderr stays authoritative
            # when it speaks.
            detail = stderr.strip()
            if not detail:
                head = _detail_head(stdout)
                detail = f"no stderr; stdout: {head}" if head else "no stderr"
            raise ProviderUnavailableError(
                f"{CLI_EXECUTABLE_NAME} exited {returncode}: {detail}"
            )
        return _extract_cli_text(stdout)


def _extract_cli_text(stdout: str) -> str:
    """Pull the completion out of the CLI's `--output-format json` envelope.

    The envelope shape was captured from the installed tool at authoring
    time rather than recalled: a single JSON object carrying `type`
    (`"result"`), `subtype` (`"success"`), `is_error`, `result`, plus usage
    and cost fields this layer ignores.
    """
    try:
        body = json.loads(stdout)
    except json.JSONDecodeError as exc:
        raise ProviderResponseError(
            f"{CLI_EXECUTABLE_NAME} did not return JSON on stdout"
        ) from exc

    if not isinstance(body, dict):
        raise ProviderResponseError(
            f"{CLI_EXECUTABLE_NAME} returned JSON that was not an object"
        )

    if body.get("is_error"):
        raise ProviderResponseError(
            f"{CLI_EXECUTABLE_NAME} reported an error: "
            f"{body.get('subtype') or body.get('api_error_status') or 'unknown'}"
        )

    text = body.get("result")
    if not isinstance(text, str) or not text:
        raise ProviderResponseError(
            f"{CLI_EXECUTABLE_NAME} returned no result text"
        )
    return text


_HTTP_PROVIDER_CLASSES: dict[str, type[OpenAICompatibleProvider] | type[AnthropicHttpProvider] | type[GeminiProvider]] = {
    "openai_compatible": OpenAICompatibleProvider,
    "ollama": OllamaProvider,
    "openai": OpenAIProvider,
    "deepseek": DeepSeekProvider,
    "anthropic": AnthropicHttpProvider,
    "gemini": GeminiProvider,
}


def build_provider(
    kind: str,
    *,
    model: str,
    endpoint: str | None = None,
    credential_name: str | None = None,
    context_length: int = 128_000,
    supports_json_mode: bool = False,
    transport: httpx.AsyncBaseTransport | None = None,
    source_layer: str = "configuration",
    env_var_name: str = "AUTOMATIONAI_LLM_PROVIDER",
    endpoint_env_var_name: str = "AUTOMATIONAI_LLM_ENDPOINT",
) -> LLMProvider:
    """Instantiate any supported LLM/vision transport uniformly from settings."""
    if kind == "anthropic_cli":
        return AnthropicCliProvider(
            ModelProfile(
                model=model,
                context_length=context_length,
                supports_json_mode=supports_json_mode,
            )
        )

    cls = _HTTP_PROVIDER_CLASSES.get(kind)
    if cls is None:
        raise ProviderNotConfiguredError(
            f"{kind!r} is not a provider this build knows (it was read from the "
            f"{source_layer} layer; the environment variable is {env_var_name}). "
            "Supported providers: 'anthropic_cli', 'openai_compatible', 'ollama', "
            "'gemini', 'anthropic', 'openai', 'deepseek'."
        )

    resolved_endpoint = (endpoint or "").strip()
    if kind == "openai_compatible" and not resolved_endpoint:
        raise ProviderNotConfiguredError(
            f"{env_var_name}='openai_compatible' needs an "
            f"address: set {endpoint_env_var_name} to the base URL of the "
            "OpenAI-compatible endpoint to use, or set it on the "
            "Provider panel of the tool's own page. A local model, a "
            "hosted service and an aggregator are all this transport, "
            "differing only in that URL and whether a key is attached."
        )

    return cls(
        ModelProfile(
            model=model,
            context_length=context_length,
            endpoint=resolved_endpoint,
            supports_json_mode=supports_json_mode,
        ),
        credential_name=credential_name,
        transport=transport,
    )


__all__ = [
    "CHARS_PER_TOKEN",
    "CLI_EXECUTABLE_NAME",
    "DEFAULT_BACKOFF_SECONDS",
    "DEFAULT_MAX_ATTEMPTS",
    "DEFAULT_PROVIDER_ENDPOINTS",
    "DEFAULT_TIMEOUT_SECONDS",
    "TOKEN_SAFETY_MARGIN",
    "AnthropicCliProvider",
    "AnthropicHttpProvider",
    "CliRunner",
    "DeepSeekProvider",
    "GeminiProvider",
    "LLMProvider",
    "ModelProfile",
    "OllamaProvider",
    "OpenAICompatibleProvider",
    "OpenAIProvider",
    "ProviderError",
    "ProviderNotConfiguredError",
    "ProviderResponseError",
    "ProviderUnavailableError",
    "VisionImage",
    "build_provider",
    "resolve_cli_executable",
]
