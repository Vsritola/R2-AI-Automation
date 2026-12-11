"""The RAG embedding-endpoint settings -- the store, the resolver and the route.

Pins `0177` decisions 2, 4 and 5, on `test_config_route.py`'s form. The
substance is decision 5: two layers and no environment variable -- the saved
file, then a published base address for `endpoint` alone and only for the two
providers that have one -- resolved per value, with `sources` naming the
winner. The direction is easy to get backwards, which is why the precedence
tests assert the loser as well as the winner.

`AUTOMATIONAI_DATA_DIR` is redirected per test rather than session-wide, for
the reason `test_config_route.py` gives: a file written into the shared
directory would outlive the test that wrote it.
"""

import json
from collections.abc import Iterator
from pathlib import Path
from typing import get_args

import pytest
from fastapi.testclient import TestClient

from backend.app import config_store
from backend.app.config_store import (
    RAG_CONFIG_FILENAME,
    RAG_DEFAULT_ENDPOINTS,
    RAG_PROVIDERS,
    RagConfigFile,
    read_rag_config,
    resolve_rag_settings,
    write_rag_config,
)
from backend.app.main import app
from backend.app.routes import config as config_route

RAG_CONFIG_PATH = "/config/rag"

OPENROUTER = "https://openrouter.ai/api/v1"
VOYAGE = "https://api.voyageai.com/v1"


@pytest.fixture()
def data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """An isolated data directory."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    yield tmp_path


@pytest.fixture()
def client(data_dir: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    """An authenticated client against the isolated data directory."""
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    test_client = TestClient(app)
    test_client.headers.update({"Authorization": "Bearer test-token"})
    yield test_client


# --------------------------------------------------------------------------
# The store -- 0087 decision 7's bound, carried to a fifth fixed-key file
# --------------------------------------------------------------------------


def test_the_store_is_one_fixed_key_file_that_overwrites_itself(data_dir: Path) -> None:
    """0087 decision 7: it never accumulates, so it has nothing to clean up."""
    write_rag_config(RagConfigFile(model="first"))
    write_rag_config(RagConfigFile(model="second"))

    files = sorted(p.name for p in data_dir.iterdir() if p.is_file())
    assert files == [RAG_CONFIG_FILENAME]
    assert read_rag_config().model == "second"


def test_the_write_is_atomic_and_leaves_no_temporary_behind(data_dir: Path) -> None:
    """The one atomic write `config_store.py` has, reused unchanged."""
    write_rag_config(RagConfigFile(endpoint="http://localhost:11434/v1"))
    assert not (data_dir / (RAG_CONFIG_FILENAME + ".tmp")).exists()
    stored = json.loads((data_dir / RAG_CONFIG_FILENAME).read_text(encoding="utf-8"))
    assert stored["endpoint"] == "http://localhost:11434/v1"
    assert sorted(stored) == ["credential_name", "endpoint", "model", "provider"]


def test_saving_the_rag_file_touches_no_sibling_file(data_dir: Path) -> None:
    """The stores stay independent: one name written, nothing else created."""
    config_store.write_config(config_store.LlmConfigFile(model="llm"))
    before = (data_dir / config_store.CONFIG_FILENAME).read_bytes()

    write_rag_config(RagConfigFile(model="embed"))

    assert (data_dir / config_store.CONFIG_FILENAME).read_bytes() == before
    files = sorted(p.name for p in data_dir.iterdir() if p.is_file())
    assert files == [config_store.CONFIG_FILENAME, RAG_CONFIG_FILENAME]


def test_an_absent_store_reads_as_empty_rather_than_raising(data_dir: Path) -> None:
    """The state on every fresh install."""
    assert not (data_dir / RAG_CONFIG_FILENAME).exists()
    assert read_rag_config() == RagConfigFile()


@pytest.mark.parametrize(
    "contents",
    ["{ not json at all", "[]", '"a string"', '{"provider": ["not", "a", "string"]}'],
)
def test_a_corrupt_store_reads_as_empty_rather_than_raising(
    data_dir: Path, contents: str
) -> None:
    """0090 decision 4's forgiveness, reused: nothing is deleted on a bad read."""
    (data_dir / RAG_CONFIG_FILENAME).write_text(contents, encoding="utf-8")
    assert read_rag_config() == RagConfigFile()
    assert (data_dir / RAG_CONFIG_FILENAME).exists(), "a bad read must not delete the file"


def test_an_unknown_key_in_the_file_does_not_discard_the_good_values(data_dir: Path) -> None:
    """`extra="ignore"` on read, `extra="forbid"` on the wire, deliberately."""
    (data_dir / RAG_CONFIG_FILENAME).write_text(
        json.dumps({"model": "kept", "a_future_key": 1}), encoding="utf-8"
    )
    assert read_rag_config().model == "kept"


# --------------------------------------------------------------------------
# The resolver -- 0177 decision 5
# --------------------------------------------------------------------------


def test_an_empty_store_resolves_every_value_as_unset(data_dir: Path) -> None:
    """Nothing saved anywhere: four nulls, four `unset`, no default for anything.

    `provider`, `model` and `credential_name` have no constant, and
    `endpoint`'s constant exists only once a provider with a published
    address is chosen. Search is inert until configured (`0175` decision 5).
    """
    settings = resolve_rag_settings()
    assert (settings.provider, settings.endpoint, settings.model, settings.credential_name) == (
        None,
        None,
        None,
        None,
    )
    assert settings.sources == {
        "provider": "unset",
        "endpoint": "unset",
        "model": "unset",
        "credential_name": "unset",
    }


@pytest.mark.parametrize(
    ("provider", "published"), [("openrouter", OPENROUTER), ("voyage", VOYAGE)]
)
def test_the_two_published_addresses_fill_a_blank_endpoint(
    data_dir: Path, provider: str, published: str
) -> None:
    """0177 decision 5: leave the address blank and the published one is in force.

    Each is the published embeddings URL with `/embeddings` removed, so it
    means what `LlmConfigRequest.endpoint` means: a base URL.
    """
    write_rag_config(RagConfigFile(provider=provider))

    settings = resolve_rag_settings()
    assert settings.endpoint == published
    assert settings.sources["endpoint"] == "default"
    assert settings.provider == provider
    assert settings.sources["provider"] == "saved"
    assert RAG_DEFAULT_ENDPOINTS[provider] == published


@pytest.mark.parametrize("provider", ["openai_compatible", "litellm"])
def test_the_two_self_hosted_providers_have_no_default_address(
    data_dir: Path, provider: str
) -> None:
    """There is no one address for a server the engineer runs, so a blank
    endpoint stays `unset` rather than being reported as a default nothing
    documents (`0090` decision 3's reasoning)."""
    write_rag_config(RagConfigFile(provider=provider))

    settings = resolve_rag_settings()
    assert settings.endpoint is None
    assert settings.sources["endpoint"] == "unset"
    assert provider not in RAG_DEFAULT_ENDPOINTS


@pytest.mark.parametrize(
    ("provider", "endpoint"),
    [
        ("voyage", "http://127.0.0.1:8000/v1"),
        ("openrouter", "http://127.0.0.1:8000/v1"),
        ("openai_compatible", "http://localhost:11434/v1"),
        ("litellm", "http://127.0.0.1:4000"),
    ],
)
def test_a_saved_endpoint_wins_over_the_published_one(
    data_dir: Path, provider: str, endpoint: str
) -> None:
    """Implemented backwards -- the constant over the file -- this is what fails.

    The `openai_compatible` case is Ollama's OpenAI-compatible layer, which is
    how a local model is reached (`0177` decision 4).
    """
    write_rag_config(RagConfigFile(provider=provider, endpoint=endpoint))

    settings = resolve_rag_settings()
    assert settings.endpoint == endpoint
    assert settings.sources["endpoint"] == "saved"


def test_a_blank_saved_endpoint_is_treated_as_absent(data_dir: Path) -> None:
    """Whitespace in the file is not a saved address; the published one wins."""
    write_rag_config(RagConfigFile(provider="voyage", endpoint="   "))

    settings = resolve_rag_settings()
    assert settings.endpoint == VOYAGE
    assert settings.sources["endpoint"] == "default"


def test_a_provider_the_map_does_not_know_gets_no_default(data_dir: Path) -> None:
    """A name that reached the file by hand is reported as saved and nothing more.

    The wire refuses it (below); the file model does not, on
    `LlmConfigFile.provider`'s precedent -- the constraint belongs on the
    request. The resolver neither invents an address for it nor hides it.
    """
    write_rag_config(RagConfigFile(provider="not-a-provider"))

    settings = resolve_rag_settings()
    assert settings.provider == "not-a-provider"
    assert settings.sources["provider"] == "saved"
    assert settings.endpoint is None
    assert settings.sources["endpoint"] == "unset"


def test_no_environment_variable_reaches_the_resolver(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0177 decision 5: two layers, and `environment` is not a member of `sources`.

    No `AUTOMATIONAI_RAG*` variable exists and none is added; setting one
    changes nothing, which is what keeps the three-member literal honest.
    """
    monkeypatch.setenv("AUTOMATIONAI_RAG_ENDPOINT", "http://127.0.0.1:9/v1")
    monkeypatch.setenv("AUTOMATIONAI_RAG_PROVIDER", "voyage")

    settings = resolve_rag_settings()
    assert settings.endpoint is None
    assert settings.provider is None
    assert set(settings.sources.values()) == {"unset"}
    assert "environment" not in get_args(config_route.RagConfigSource)
    assert set(get_args(config_route.RagConfigSource)) == {"saved", "default", "unset"}


# --------------------------------------------------------------------------
# The route -- 0177 decisions 2 and 5
# --------------------------------------------------------------------------


def test_the_route_is_protected(data_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Both operations, not just the one a behavioural sample happens to hit."""
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    anonymous = TestClient(app)
    assert anonymous.get(RAG_CONFIG_PATH).status_code == 401
    assert anonymous.post(RAG_CONFIG_PATH, json={}).status_code == 401


def test_get_reports_the_three_parts(client: TestClient) -> None:
    """0177 decision 5, on 0090 decision 3's form: the page needs all three."""
    write_rag_config(RagConfigFile(provider="openrouter", model="text-embedding-3-small"))

    body = client.get(RAG_CONFIG_PATH).json()
    assert set(body) == {"effective", "sources", "saved"}
    assert body["saved"]["endpoint"] is None
    assert body["effective"]["endpoint"] == OPENROUTER
    assert body["sources"]["endpoint"] == "default"
    assert body["effective"]["model"] == "text-embedding-3-small"
    assert body["sources"]["model"] == "saved"
    assert body["sources"]["credential_name"] == "unset"


def test_post_saves_and_answers_with_what_is_now_in_force(client: TestClient) -> None:
    """The round trip a page performs, re-resolved rather than echoed."""
    body = client.post(
        RAG_CONFIG_PATH,
        json={
            "provider": "openai_compatible",
            "endpoint": "http://localhost:11434/v1",
            "model": "nomic-embed-text",
            "credential_name": "ollama-key",
        },
    ).json()

    assert body["effective"] == {
        "provider": "openai_compatible",
        "endpoint": "http://localhost:11434/v1",
        "model": "nomic-embed-text",
        "credential_name": "ollama-key",
    }
    assert set(body["sources"].values()) == {"saved"}
    assert read_rag_config().model == "nomic-embed-text"


def test_post_replaces_the_resource_whole(client: TestClient) -> None:
    """One fixed-key file, replaced rather than merged."""
    client.post(RAG_CONFIG_PATH, json={"model": "m", "credential_name": "c"})
    client.post(RAG_CONFIG_PATH, json={"model": "m2"})

    saved = read_rag_config()
    assert saved.model == "m2"
    assert saved.credential_name is None


def test_an_emptied_endpoint_brings_the_published_address_back(client: TestClient) -> None:
    """A form posts "" for a field the user emptied.

    With OpenRouter chosen, clearing the address is visible as the published
    one coming into force in the same round trip -- which is the reason the
    response is re-resolved and not echoed.
    """
    client.post(RAG_CONFIG_PATH, json={"provider": "openrouter", "endpoint": "http://x/v1"})
    body = client.post(RAG_CONFIG_PATH, json={"provider": "openrouter", "endpoint": "   "}).json()

    assert read_rag_config().endpoint is None
    assert body["saved"]["endpoint"] is None
    assert body["effective"]["endpoint"] == OPENROUTER
    assert body["sources"]["endpoint"] == "default"


@pytest.mark.parametrize(
    "payload",
    [
        {"provider": "anthropic"},
        {"provider": "mock"},
        {"provider": "Voyage"},
        {"unknown_key": 1},
        {"chunk_max_lines": 120},
        {"vector_store": "sqlite-vec"},
    ],
)
def test_a_body_the_model_forbids_is_refused(client: TestClient, payload: dict[str, object]) -> None:
    """Reject unknown RAG embedding providers and extraneous keys with 422."""
    assert client.post(RAG_CONFIG_PATH, json=payload).status_code == 422


# --------------------------------------------------------------------------
# The credential boundary -- 0029 decision 1, 0090 decision 5
# --------------------------------------------------------------------------


def test_no_credential_value_can_be_posted_at_all(client: TestClient) -> None:
    """The name moves, the value does not: every spelling of a key field is a 422."""
    for key in ("api_key", "credential_value", "key", "secret", "token"):
        response = client.post(RAG_CONFIG_PATH, json={key: "sk-not-a-real-key"})
        assert response.status_code == 422, key
        assert "sk-not-a-real-key" not in read_rag_config().model_dump_json()


def test_the_provider_literal_cannot_drift_from_the_constants() -> None:
    """The `Literal` is written out because a Literal needs literal members.

    That is the drift this pins: a fifth provider added to the store's
    constants and not to the request model would be resolvable and silently
    unsettable from the page, or the reverse.
    """
    declared = set(get_args(config_route.RagProviderKind))
    assert declared == set(RAG_PROVIDERS)
    assert declared == {
        "openai_compatible",
        "litellm",
        "openrouter",
        "voyage",
        "ollama",
        "openai",
        "gemini",
    }
    assert set(RAG_DEFAULT_ENDPOINTS) < declared
