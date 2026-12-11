"""In-product provider configuration -- the store, the seam, and the route.

Pins `0090`. The three layers (`decision 3`) are the substance: environment,
then the saved file, then a documented constant, resolved **per value**. The
direction matters and is easy to implement backwards, which is why the
precedence tests below assert the *loser* as well as the winner.

`AUTOMATIONAI_DATA_DIR` is redirected per test rather than session-wide.
`conftest.py` sets it once for the whole run so `job_store` resolves somewhere
isolated; a config file written into that shared directory would outlive the
test that wrote it and be visible to `test_generate_route.py`'s
provider-resolution tests. `config_path()` resolves on every call -- never at
import (`0029` decision 4, `0032` decision 2) -- which is exactly what makes
redirecting it per test work.
"""

import json
import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import config_store
from backend.app.config_store import (
    CONFIG_FILENAME,
    LlmConfigFile,
    read_config,
    write_config,
)
from backend.app.main import app
from backend.app.routes import config as config_route
from backend.app.routes import generate as generate_route

CONFIG_PATH = "/config/llm"

LLM_ENV_NAMES = (
    generate_route.LLM_PROVIDER_ENV,
    generate_route.LLM_MODEL_ENV,
    generate_route.LLM_ENDPOINT_ENV,
    generate_route.LLM_CREDENTIAL_ENV,
    generate_route.LLM_CONTEXT_LENGTH_ENV,
)


@pytest.fixture()
def data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """An isolated data directory, with every LLM variable cleared.

    The variables are cleared rather than assumed absent: this suite's whole
    subject is which layer wins, and a value inherited from the developer's own
    environment would silently decide that for it.
    """
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    for name in LLM_ENV_NAMES:
        monkeypatch.delenv(name, raising=False)
    yield tmp_path


@pytest.fixture()
def client(data_dir: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    """An authenticated client against the isolated data directory."""
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    test_client = TestClient(app)
    test_client.headers.update({"Authorization": "Bearer test-token"})
    yield test_client


# --------------------------------------------------------------------------
# The store -- 0087 decision 7's bound and 0090 decision 4
# --------------------------------------------------------------------------


def test_the_store_is_one_fixed_key_file_that_overwrites_itself(
    data_dir: Path,
) -> None:
    """0087 decision 7: it never accumulates, so it has nothing to clean up.

    The bound is the whole reason `0038` decision 4's deferred retention policy
    is untouched by this block. Two writes must leave one file, not two, and
    the file name must not vary with the content -- which is what a per-write
    name would do and what this asserts against.
    """
    write_config(LlmConfigFile(model="first"))
    write_config(LlmConfigFile(model="second"))

    files = sorted(p.name for p in data_dir.iterdir() if p.is_file())
    assert files == [CONFIG_FILENAME]
    assert read_config().model == "second"


def test_the_write_is_atomic_and_leaves_no_temporary_behind(
    data_dir: Path,
) -> None:
    """A torn file would be read at generation time, the worst moment for it."""
    write_config(LlmConfigFile(endpoint="http://127.0.0.1:1234/v1"))
    assert not (data_dir / config_store.TEMP_FILENAME).exists()
    stored = json.loads((data_dir / CONFIG_FILENAME).read_text(encoding="utf-8"))
    assert stored["endpoint"] == "http://127.0.0.1:1234/v1"
    assert sorted(stored) == [
        "context_length",
        "credential_name",
        "endpoint",
        "model",
        "provider",
    ]


def test_an_absent_store_reads_as_empty_rather_than_raising(data_dir: Path) -> None:
    """The state on every fresh install."""
    assert not (data_dir / CONFIG_FILENAME).exists()
    assert read_config() == LlmConfigFile()


@pytest.mark.parametrize(
    "contents",
    ["{ not json at all", "[]", '"a string"', '{"context_length": "not-a-number"}'],
)
def test_a_corrupt_store_reads_as_empty_rather_than_raising(
    data_dir: Path, contents: str
) -> None:
    """0090 decision 4: a corrupt file falls back, it does not brick generation.

    The same forgiveness `_resolve_context_length` extends to a malformed
    environment value, for the reason `resolve_total_budget` records. Nothing
    is deleted on a bad read -- the next write overwrites it.
    """
    (data_dir / CONFIG_FILENAME).write_text(contents, encoding="utf-8")
    assert read_config() == LlmConfigFile()
    assert (data_dir / CONFIG_FILENAME).exists(), "a bad read must not delete the file"


def test_an_unknown_key_in_the_file_does_not_discard_the_good_values(
    data_dir: Path,
) -> None:
    """`extra="ignore"` on read, `extra="forbid"` on the wire, deliberately.

    An unknown key over HTTP is a caller mistake and earns a `422`. An unknown
    key in the file is most likely a newer build's key seen by an older one,
    and refusing the whole file over it would discard four good values to
    punish a fifth.
    """
    (data_dir / CONFIG_FILENAME).write_text(
        json.dumps({"model": "kept", "a_future_key": 1}), encoding="utf-8"
    )
    assert read_config().model == "kept"


# --------------------------------------------------------------------------
# Precedence -- 0090 decision 3 (Q-B's answer at P13-B's gate)
# --------------------------------------------------------------------------


def test_the_environment_wins_over_the_saved_file(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Q-B (B1). Implemented backwards, this test is what fails."""
    write_config(LlmConfigFile(model="from-the-file"))
    monkeypatch.setenv(generate_route.LLM_MODEL_ENV, "from-the-environment")

    settings = generate_route.resolve_llm_settings()
    assert settings.model == "from-the-environment"
    assert settings.sources["model"] == generate_route.SOURCE_ENVIRONMENT


def test_precedence_is_per_value_and_not_per_file(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0090 decision 3: a saved `model` still applies when only the endpoint
    is set in the environment.

    The failure this excludes is an implementation that takes the environment
    *wholesale* when any variable is set, which passes the test above and is
    wrong.
    """
    write_config(LlmConfigFile(model="saved-model", provider="openai_compatible"))
    monkeypatch.setenv(generate_route.LLM_ENDPOINT_ENV, "http://127.0.0.1:9/v1")

    settings = generate_route.resolve_llm_settings()
    assert settings.model == "saved-model"
    assert settings.sources["model"] == generate_route.SOURCE_SAVED
    assert settings.endpoint == "http://127.0.0.1:9/v1"
    assert settings.sources["endpoint"] == generate_route.SOURCE_ENVIRONMENT
    assert settings.provider == "openai_compatible"
    assert settings.sources["provider"] == generate_route.SOURCE_SAVED


def test_the_documented_constant_is_the_last_layer(data_dir: Path) -> None:
    """Nothing set anywhere is the state on a fresh install."""
    settings = generate_route.resolve_llm_settings()
    assert settings.provider == generate_route.DEFAULT_PROVIDER
    assert settings.model == generate_route.DEFAULT_MODEL
    assert settings.context_length == generate_route.DEFAULT_CONTEXT_LENGTH
    assert settings.sources["provider"] == generate_route.SOURCE_DEFAULT
    assert settings.sources["model"] == generate_route.SOURCE_DEFAULT
    assert settings.sources["context_length"] == generate_route.SOURCE_DEFAULT


def test_a_value_with_no_constant_reports_unset_rather_than_default(
    data_dir: Path,
) -> None:
    """0090 decision 3: `default` for a null value would be its own untruth."""
    settings = generate_route.resolve_llm_settings()
    assert settings.endpoint is None
    assert settings.credential_name is None
    assert settings.sources["endpoint"] == generate_route.SOURCE_UNSET
    assert settings.sources["credential_name"] == generate_route.SOURCE_UNSET


def test_a_malformed_context_length_falls_through_both_layers(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The one behaviour change, and it is unreachable without a saved value.

    Before this block a malformed environment value fell straight to the
    constant. It now falls to the saved layer first. With nothing saved the
    two are identical, which is why
    `test_an_unparseable_context_length_falls_back_rather_than_raising` needed
    no edit.
    """
    monkeypatch.setenv(generate_route.LLM_CONTEXT_LENGTH_ENV, "not-a-number")

    settings = generate_route.resolve_llm_settings()
    assert settings.context_length == generate_route.DEFAULT_CONTEXT_LENGTH
    assert settings.sources["context_length"] == generate_route.SOURCE_DEFAULT

    write_config(LlmConfigFile(context_length=4096))
    settings = generate_route.resolve_llm_settings()
    assert settings.context_length == 4096
    assert settings.sources["context_length"] == generate_route.SOURCE_SAVED


def test_the_saved_layer_actually_reaches_the_built_provider(
    data_dir: Path,
) -> None:
    """The seam is only worth anything if `resolve_provider()` reads it.

    A settings surface that stores values nothing consumes is the
    declared-but-producerless shape `0081` decision 4 forbids, expressed in
    configuration rather than in a route.
    """
    from backend.app.llm.provider import OpenAICompatibleProvider

    write_config(
        LlmConfigFile(
            provider="openai_compatible",
            model="local-model",
            endpoint="http://127.0.0.1:1234/v1",
            credential_name="my-key",
            context_length=8192,
        )
    )

    provider = generate_route.resolve_provider()
    assert isinstance(provider, OpenAICompatibleProvider)
    assert provider.profile.model == "local-model"
    assert provider.profile.endpoint == "http://127.0.0.1:1234/v1"
    assert provider.profile.context_length == 8192
    assert provider.credential_name == "my-key"


def test_an_unknown_saved_provider_refuses_and_names_the_layer(
    data_dir: Path,
) -> None:
    """`0029` decision 4: never a canned answer, and now never a wrong turn.

    With two layers, a message that only names the environment variable sends
    someone hunting a variable they never set.
    """
    write_config(LlmConfigFile(provider="not-a-provider"))
    with pytest.raises(generate_route.ProviderNotConfiguredError) as caught:
        generate_route.resolve_provider()
    assert generate_route.SOURCE_SAVED in str(caught.value)


# --------------------------------------------------------------------------
# The route -- 0090 decisions 1 and 2
# --------------------------------------------------------------------------


def test_the_route_is_protected(data_dir: Path) -> None:
    """Both operations, not just the one a behavioural sample happens to hit."""
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        anonymous = TestClient(app)
        assert anonymous.get(CONFIG_PATH).status_code == 401
        assert anonymous.post(CONFIG_PATH, json={}).status_code == 401
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)


def test_get_reports_the_effective_values_and_their_sources(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0090 decision 3: the page needs all three parts."""
    write_config(LlmConfigFile(model="saved-model"))
    monkeypatch.setenv(generate_route.LLM_PROVIDER_ENV, "anthropic_cli")

    body = client.get(CONFIG_PATH).json()
    assert body["effective"]["model"] == "saved-model"
    assert body["saved"]["model"] == "saved-model"
    assert body["sources"]["model"] == "saved"
    assert body["sources"]["provider"] == "environment"
    assert body["saved"]["provider"] is None


def test_post_saves_and_answers_with_what_is_now_in_force(
    client: TestClient,
) -> None:
    """The round trip a page performs."""
    body = client.post(
        CONFIG_PATH,
        json={
            "provider": "openai_compatible",
            "model": "local-model",
            "endpoint": "http://127.0.0.1:1234/v1",
            "credential_name": "my-key",
            "context_length": 8192,
        },
    ).json()

    assert body["effective"]["provider"] == "openai_compatible"
    assert body["effective"]["context_length"] == 8192
    assert body["sources"]["model"] == "saved"
    assert read_config().model == "local-model"


def test_post_reports_a_saved_value_the_environment_still_overrides(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The footgun Q-B's display requirement exists to close.

    Someone who once set the variable in Windows saves a different model here.
    It is stored, and it does not take effect. The response has to say so in
    the same round trip, or the page reports a change that did not happen --
    the display `0075` decision 4 declined by name.
    """
    monkeypatch.setenv(generate_route.LLM_MODEL_ENV, "environment-model")

    body = client.post(CONFIG_PATH, json={"model": "wishful-model"}).json()
    assert body["saved"]["model"] == "wishful-model"
    assert body["effective"]["model"] == "environment-model"
    assert body["sources"]["model"] == "environment"


def test_post_replaces_the_resource_whole(client: TestClient) -> None:
    """0090 decision 4: one fixed-key file, replaced rather than merged."""
    client.post(CONFIG_PATH, json={"model": "m", "credential_name": "c"})
    client.post(CONFIG_PATH, json={"model": "m2"})

    saved = read_config()
    assert saved.model == "m2"
    assert saved.credential_name is None


def test_an_emptied_field_clears_the_saved_value(client: TestClient) -> None:
    """A form posts "" for a field the user emptied.

    Without the normalisation that means "save the empty string", which can
    never win and can never be cleared from the page.
    """
    client.post(CONFIG_PATH, json={"model": "m"})
    body = client.post(CONFIG_PATH, json={"model": "   "}).json()

    assert read_config().model is None
    assert body["sources"]["model"] == "default"


@pytest.mark.parametrize(
    "payload",
    [
        {"provider": "mock"},
        {"context_length": 0},
        {"context_length": -1},
        {"unknown_key": 1},
    ],
)
def test_a_body_the_model_forbids_is_refused(
    client: TestClient, payload: dict[str, object]
) -> None:
    """0027 decision 3 and 0090 decision 2 -- and the 422 the contract declares.

    Constraining `provider` on the saved layer turns a typo into a refusal at
    the moment it is made, rather than a `ProviderNotConfiguredError` at the
    moment a generation is attempted.
    """
    assert client.post(CONFIG_PATH, json=payload).status_code == 422


# --------------------------------------------------------------------------
# The credential boundary -- 0029 decisions 1 and 2, 0087 D6, 0090 D5
# --------------------------------------------------------------------------


def test_no_credential_value_can_be_posted_at_all(client: TestClient) -> None:
    """Q-A was answered (A1): the name moves, the value does not.

    `extra="forbid"` is what makes this structural rather than a convention --
    every spelling of a key field is an unknown key and earns a `422`.
    """
    for key in ("api_key", "credential_value", "key", "secret", "token"):
        response = client.post(CONFIG_PATH, json={key: "sk-not-a-real-key"})
        assert response.status_code == 422, key
        assert "sk-not-a-real-key" not in read_config().model_dump_json()


def test_the_surface_never_touches_the_credential_store() -> None:
    """0090 decision 5, pinned structurally rather than by inspection.

    `backend/app/llm/credentials.py` is in `P13-B`'s `forbidden` list. This
    block does not edit it, and the surface it adds does not import it, read
    it, list it, or report whether a named entry exists -- so a design that
    drifted into confirming a key's existence fails here.
    """
    for module in (config_route, config_store):
        source = Path(module.__file__ or "").read_text(encoding="utf-8")
        assert "llm.credentials" not in source, module.__name__
        assert "llm import credentials" not in source, module.__name__


def test_the_provider_literal_cannot_drift_from_the_constants() -> None:
    """The `Literal` is written out because a Literal needs literal members.

    That is the drift this pins: a third transport added to
    `routes/generate.py` and not to the request model would be configurable by
    environment variable and silently unsettable from the page.
    """
    declared = set(config_route.ProviderKind.__args__)  # type: ignore[attr-defined]
    assert declared == set(config_route._KNOWN_PROVIDERS)
    assert declared == {
        generate_route.PROVIDER_ANTHROPIC_CLI,
        generate_route.PROVIDER_OPENAI_COMPATIBLE,
        generate_route.PROVIDER_OLLAMA,
        generate_route.PROVIDER_GEMINI,
        generate_route.PROVIDER_ANTHROPIC,
        generate_route.PROVIDER_OPENAI,
        generate_route.PROVIDER_DEEPSEEK,
    }
