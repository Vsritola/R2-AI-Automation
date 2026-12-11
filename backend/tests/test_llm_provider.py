"""Block `P2-A`: the provider abstraction, both transports, and the store.

Every contract this file pins is **restated by hand** rather than read back
out of the module under test, so each test is a second, independent statement
of the contract instead of a tautology. That posture is
`backend/tests/test_executor_contract.py:7-9`'s and it is the right one for
pinning a token estimator, whose whole risk is that nobody notices it drifted.

No test here makes a network call, spawns a process, or needs a credential:
`V1_SLICE_MASTER_PLAN.md:1044` makes the mock this block's exit proof. The
HTTP transport is `httpx.MockTransport`; the CLI transport is a hand-written
runner injected through `AnthropicCliProvider(runner=...)`, which is the seam
that keeps `asyncio.create_subprocess_exec` out of the test suite entirely.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from pathlib import Path

import httpx
import pytest

from backend.app.llm import credentials as creds
from backend.app.llm.provider import (
    CHARS_PER_TOKEN,
    CLI_EXECUTABLE_NAME,
    DEFAULT_BACKOFF_SECONDS,
    DEFAULT_MAX_ATTEMPTS,
    DEFAULT_TIMEOUT_SECONDS,
    ERROR_DETAIL_HEAD_CHARS,
    TOKEN_SAFETY_MARGIN,
    AnthropicCliProvider,
    LLMProvider,
    ModelProfile,
    OpenAICompatibleProvider,
    ProviderNotConfiguredError,
    ProviderResponseError,
    ProviderUnavailableError,
    resolve_cli_executable,
)

pytestmark = pytest.mark.anyio

WINDOWS_ONLY = pytest.mark.skipif(
    sys.platform != "win32",
    reason="DPAPI is a Windows API; decision 0029 decision 1 ships no "
    "plaintext fallback, so there is nothing to test off-Windows",
)

#: A value that must never leak. Not a real key and not a real credential -
#: it is the `P1-G` / `0028` sentinel technique applied to `0029` decision 1's
#: "no credential in any log line or error message" constraint.
SENTINEL_KEY = "p2a-sentinel-key-must-not-leak"

#: Captured from the installed CLI at authoring time, not recalled. The real
#: envelope also carries usage, cost and timing fields; the three this layer
#: reads are reproduced here and the rest stand in for "and other keys".
CLI_SUCCESS_ENVELOPE = json.dumps(
    {
        "type": "result",
        "subtype": "success",
        "is_error": False,
        "result": "OK",
        "total_cost_usd": 0.01,
        "num_turns": 1,
    }
)


def profile(**overrides: object) -> ModelProfile:
    """A minimal valid profile; each test overrides only what it pins."""
    base: dict[str, object] = {
        "endpoint": "http://127.0.0.1:11434/v1",
        "model": "test-model",
        "context_length": 8192,
    }
    base.update(overrides)
    return ModelProfile(**base)  # type: ignore[arg-type]


class RecordingRunner:
    """A hand-written stand-in for `_run_cli`, per house convention.

    Records what it was handed so a test can assert the argument vector and
    the stdin payload without a process ever being created.
    """

    def __init__(self, returncode: int = 0, stdout: str = "", stderr: str = "") -> None:
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr
        self.argv: list[str] = []
        self.stdin_text: str | None = None
        self.timeout_seconds: float | None = None
        #: What `--system-prompt-file` named and what that file held AT CALL
        #: TIME -- the only moment it exists, because the provider removes it
        #: in `finally` (`0171` decision 4). Read here, as the real child
        #: reads it at startup.
        self.system_file_path: str | None = None
        self.system_file_text: str | None = None

    async def __call__(
        self, argv: Sequence[str], stdin_text: str, timeout_seconds: float
    ) -> tuple[int, str, str]:
        self.argv = list(argv)
        self.stdin_text = stdin_text
        self.timeout_seconds = timeout_seconds
        if "--system-prompt-file" in self.argv:
            self.system_file_path = self.argv[
                self.argv.index("--system-prompt-file") + 1
            ]
            self.system_file_text = Path(self.system_file_path).read_text(
                encoding="utf-8"
            )
        return self.returncode, self.stdout, self.stderr


# --------------------------------------------------------------------------
# Module layout and lazy resolution (master plan section 6.4, in flight)
# --------------------------------------------------------------------------


def test_public_names_are_importable() -> None:
    """Pins the in-flight module-layout decision: one `provider` module.

    The brief's in-flight table allows "one `provider.py` with a Protocol/ABC
    plus concrete classes, no package sprawl", pinned by an import test
    asserting the public names. `credentials` is a second module because
    Windows crypto is a distinct concern with its own test surface and its
    own console entry point; that is named in the evidence, not smuggled.
    """
    assert issubclass(OpenAICompatibleProvider, LLMProvider)
    assert issubclass(AnthropicCliProvider, LLMProvider)
    assert LLMProvider.__abstractmethods__ == frozenset({"complete"})


def test_importing_the_module_with_no_configuration_does_not_raise(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Pins lazy resolution: nothing binds configuration at import.

    `backend/tests/conftest.py:14` sets `AUTOMATIONAI_DATA_DIR` at import
    time, so a module that resolved configuration at import would inherit
    that ordering fragility - the hazard recorded at
    `backend/app/graph/runtime.py:21-51`. Constructing a provider with no
    endpoint and no credential must also stay quiet until something is asked
    of it.
    """
    monkeypatch.delenv("AUTOMATIONAI_DATA_DIR", raising=False)
    built = OpenAICompatibleProvider(
        ModelProfile(model="m", context_length=1), credential_name="absent"
    )
    assert built.profile.model == "m"


# --------------------------------------------------------------------------
# The model profile (BLUEPRINT_V2_4.md:111 - determined, not designed here)
# --------------------------------------------------------------------------


def test_model_profile_carries_exactly_the_blueprint_field_list() -> None:
    """Blueprint 111's field list, restated by hand.

    `{endpoint, model, context_length, supports_json_mode, supports_tools,
    tokenizer_hint, sampling}`. Typed out rather than derived so that adding
    an eighth field to the model is a test failure and a decision, not a
    silent widening of a shape the blueprint determined.
    """
    expected = {
        "endpoint",
        "model",
        "context_length",
        "supports_json_mode",
        "supports_tools",
        "tokenizer_hint",
        "sampling",
    }
    assert set(ModelProfile.model_fields) == expected


def test_model_profile_forbids_unknown_fields() -> None:
    """`extra="forbid"`: a typo becomes an error, not a silently ignored key."""
    with pytest.raises(ValueError):
        ModelProfile(model="m", context_length=1, temperature=0.5)  # type: ignore[call-arg]


# --------------------------------------------------------------------------
# count_tokens (BLUEPRINT_V2_4.md:113 + PROGRESS.md:84)
# --------------------------------------------------------------------------


def test_count_tokens_applies_the_blueprint_safety_margin() -> None:
    """Blueprint 113: chars/3.5 **plus a safety margin**, restated by hand.

    350 characters / 3.5 = 100, and 100 * 1.15 = 115. Written as literals so
    this test fails if either constant moves, which is the point: the margin
    is required by the blueprint and absent from the `PROGRESS.md:84` row, so
    nothing else in the repository would notice its removal.
    """
    provider = OpenAICompatibleProvider(profile())
    assert provider.count_tokens("x" * 350) == 115
    assert CHARS_PER_TOKEN == 3.5
    assert TOKEN_SAFETY_MARGIN == 1.15


def test_count_tokens_never_under_estimates() -> None:
    """The estimate rounds up, for the same reason the margin exists.

    Under-counting is what overflows a context window; over-counting merely
    wastes a little of it.
    """
    provider = OpenAICompatibleProvider(profile())
    for length in (1, 7, 33, 100, 1001):
        text = "y" * length
        assert provider.count_tokens(text) >= math.ceil(length / CHARS_PER_TOKEN)
    assert provider.count_tokens("") == 0


def test_count_tokens_is_a_method_on_the_abstraction() -> None:
    """`PROGRESS.md:84`: token counting sits behind `provider.count_tokens()`.

    The row's phrasing is deliberate - "so the chars/3.5 estimate is an
    implementation, not a schema commitment". A module-level function would
    not satisfy it, because a profile naming an exact tokenizer must be able
    to override the estimate without any caller changing.
    """
    assert callable(LLMProvider.count_tokens)
    assert "count_tokens" in vars(LLMProvider)


# --------------------------------------------------------------------------
# Resilience defaults (BLUEPRINT_V2_4.md:115 gives mechanisms, not numbers)
# --------------------------------------------------------------------------


def test_resilience_defaults_are_pinned_without_a_live_call() -> None:
    """Blueprint 115 requires a timeout and backoff but names no values.

    Decided in flight under master plan section 6.4 and pinned here, so the
    numbers are a recorded choice rather than whatever the last edit left.
    The deadline moved 60 -> 300 at `P4R-A` on `0044`'s measurement: 57.4 s
    for the default model's minimal answer sat inside the old deadline's own
    variance band (`DEF-32`, `0045` decision 3).
    """
    assert DEFAULT_TIMEOUT_SECONDS == 300.0
    assert DEFAULT_MAX_ATTEMPTS == 3
    assert DEFAULT_BACKOFF_SECONDS == 0.5

    built = OpenAICompatibleProvider(profile())
    assert built.timeout_seconds == DEFAULT_TIMEOUT_SECONDS
    assert built.max_attempts == DEFAULT_MAX_ATTEMPTS


# --------------------------------------------------------------------------
# OpenAI-compatible transport (BLUEPRINT_V2_4.md:111)
# --------------------------------------------------------------------------


def test_payload_carries_sampling_from_the_profile() -> None:
    """The profile's `sampling` mapping reaches the request body.

    Blueprint 111 puts `sampling` in the profile; if it never reached the
    wire the field would be decorative.
    """
    built = OpenAICompatibleProvider(profile(sampling={"temperature": 0.2}))
    payload = built.build_payload("hello", system="be terse")

    assert payload["model"] == "test-model"
    assert payload["temperature"] == 0.2
    assert payload["messages"] == [
        {"role": "system", "content": "be terse"},
        {"role": "user", "content": "hello"},
    ]


def test_payload_omits_the_system_turn_when_none_is_given() -> None:
    """No system prompt means no empty system turn on the wire."""
    payload = OpenAICompatibleProvider(profile()).build_payload("hello")
    assert payload["messages"] == [{"role": "user", "content": "hello"}]


async def test_completion_returns_the_model_text() -> None:
    """The happy path, against `httpx.MockTransport` - no live endpoint."""

    def handler(request: httpx.Request) -> httpx.Response:
        assert str(request.url).endswith("/chat/completions")
        return httpx.Response(
            200, json={"choices": [{"message": {"content": "generated"}}]}
        )

    built = OpenAICompatibleProvider(
        profile(), transport=httpx.MockTransport(handler)
    )
    assert await built.complete("hi") == "generated"


async def test_unconfigured_endpoint_fails_only_when_generation_is_asked_for() -> None:
    """`0029` decision 4: nothing configured is not a startup failure.

    Constructing the provider must succeed - the backend starts fine and stays
    usable for parsing and browsing, which is most of what this tool does -
    and the error must arrive only when generation is actually requested.
    """
    built = OpenAICompatibleProvider(ModelProfile(model="m", context_length=1))
    with pytest.raises(ProviderNotConfiguredError) as excinfo:
        await built.complete("hi")
    assert "endpoint" in str(excinfo.value)


async def test_client_error_is_not_retried() -> None:
    """A 4xx will not become a 2xx by being repeated.

    Retrying one would burn the blueprint-115 attempt budget on a request the
    endpoint has already rejected on its merits.
    """
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(400, json={"error": "bad request"})

    built = OpenAICompatibleProvider(
        profile(), transport=httpx.MockTransport(handler)
    )
    with pytest.raises(ProviderResponseError):
        await built.complete("hi")
    assert calls == 1


async def test_transport_failure_retries_then_reports_unreachable() -> None:
    """Blueprint 115's retry-with-backoff and "endpoint unreachable" state.

    `backoff_seconds=0` keeps the test fast without weakening what it pins:
    the attempt count and the terminal error type, not the sleep duration.
    """
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        raise httpx.ConnectError("refused", request=request)

    built = OpenAICompatibleProvider(
        profile(),
        transport=httpx.MockTransport(handler),
        backoff_seconds=0.0,
    )
    with pytest.raises(ProviderUnavailableError):
        await built.complete("hi")
    assert calls == DEFAULT_MAX_ATTEMPTS


async def test_malformed_response_is_an_error_not_a_partial_answer() -> None:
    """A near-OpenAI-compatible endpoint is a realistic thing to meet.

    `0029` decision 3's rule - never return something partial as if it were an
    answer - applies to the HTTP transport too.
    """

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"choices": []})

    built = OpenAICompatibleProvider(
        profile(), transport=httpx.MockTransport(handler)
    )
    with pytest.raises(ProviderResponseError):
        await built.complete("hi")


async def test_a_2xx_non_json_body_is_a_typed_refusal_not_a_decode_crash() -> None:
    """P15D-02: `complete`'s contract is "the completion, or a `ProviderError`".

    A misconfigured OpenAI-compatible endpoint answering 200 with HTML used
    to escape as a raw `json.JSONDecodeError` and ride the generic
    job-failure path unclassified. The body head rides into the message so
    the misconfiguration names itself.
    """

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text="<html>router login page</html>")

    built = OpenAICompatibleProvider(
        profile(), transport=httpx.MockTransport(handler)
    )
    with pytest.raises(ProviderResponseError) as excinfo:
        await built.complete("hi")
    assert "router login page" in str(excinfo.value)


async def test_a_4xx_refusal_carries_the_body_head() -> None:
    """P15D-03: the endpoint's own reason is carried, not discarded.

    An OpenAI-compatible endpoint puts its actual reason in the response
    body (`error.message`); reporting only the status code was `0119`
    decision 3's discard family on the HTTP transport.
    """

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            404, json={"error": {"message": "model 'x' not found"}}
        )

    built = OpenAICompatibleProvider(
        profile(), transport=httpx.MockTransport(handler)
    )
    with pytest.raises(ProviderResponseError) as excinfo:
        await built.complete("hi")
    message = str(excinfo.value)
    assert "HTTP 404" in message
    assert "model 'x' not found" in message


async def test_a_5xx_failure_carries_the_body_head() -> None:
    """P15D-03's other half: the retried path reports the body too."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, text="upstream worker crashed")

    built = OpenAICompatibleProvider(
        profile(),
        transport=httpx.MockTransport(handler),
        backoff_seconds=0.0,
    )
    with pytest.raises(ProviderUnavailableError) as excinfo:
        await built.complete("hi")
    message = str(excinfo.value)
    assert "HTTP 503" in message
    assert "upstream worker crashed" in message


async def test_an_empty_error_body_leaves_the_message_bare() -> None:
    """No body, no suffix: `HTTP 429` ends the sentence rather than `: `."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429)

    built = OpenAICompatibleProvider(
        profile(), transport=httpx.MockTransport(handler)
    )
    with pytest.raises(ProviderResponseError) as excinfo:
        await built.complete("hi")
    assert str(excinfo.value).endswith("HTTP 429")


# --------------------------------------------------------------------------
# Credential handling (0029 decision 1 - SAFETY-CRITICAL)
# --------------------------------------------------------------------------


async def test_missing_credential_is_a_configuration_error(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A configured-but-absent credential names what the user must do.

    It is a `ProviderNotConfiguredError` and not an unavailable-endpoint
    error, because the difference is what the user has to do about it.
    """
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    built = OpenAICompatibleProvider(profile(), credential_name="absent-provider")
    with pytest.raises(ProviderNotConfiguredError) as excinfo:
        await built.complete("hi")
    assert "absent-provider" in str(excinfo.value)


async def test_no_environment_variable_fallback_for_a_credential(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """`0029` decision 1: there is no env-var fallback, by design.

    A fallback would silently reintroduce the plaintext path the DPAPI store
    exists to close, and would do it on exactly the machine where the store
    failed to open. Setting every plausible environment variable must change
    nothing.
    """
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    for name in ("OPENAI_API_KEY", "API_KEY", "AUTOMATIONAI_OPENAI_API_KEY"):
        monkeypatch.setenv(name, SENTINEL_KEY)

    built = OpenAICompatibleProvider(profile(), credential_name="openai")
    with pytest.raises(ProviderNotConfiguredError) as excinfo:
        await built.complete("hi")
    assert SENTINEL_KEY not in str(excinfo.value)


@WINDOWS_ONLY
async def test_a_stored_credential_never_appears_in_an_error_or_a_repr(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Exit criterion 4, and `0029` decision 1's leak constraint.

    The sentinel is stored for real, reaches the `Authorization` header for
    real - that is the provider working - and must appear in nothing else a
    human or a log file ever sees.
    """
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    creds.store_api_key("sentinel-provider", SENTINEL_KEY)

    seen: dict[str, str] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["authorization"] = request.headers.get("authorization", "")
        return httpx.Response(500, json={"error": "boom"})

    built = OpenAICompatibleProvider(
        profile(),
        credential_name="sentinel-provider",
        transport=httpx.MockTransport(handler),
        backoff_seconds=0.0,
    )

    with pytest.raises(ProviderUnavailableError) as excinfo:
        await built.complete("hi")

    assert seen["authorization"] == f"Bearer {SENTINEL_KEY}"
    assert SENTINEL_KEY not in str(excinfo.value)
    assert SENTINEL_KEY not in repr(built)
    assert SENTINEL_KEY not in repr(built.profile)


@WINDOWS_ONLY
def test_credential_round_trip_is_ciphertext_on_disk(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """`BLUEPRINT_V2_4.md:55`: "never plaintext", asserted against the bytes.

    Reading the value back is not enough on its own - an implementation that
    wrote the key verbatim would pass a round-trip test. The stored bytes are
    checked for the plaintext directly.
    """
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    path = creds.store_api_key("roundtrip", SENTINEL_KEY)

    assert creds.load_api_key("roundtrip") == SENTINEL_KEY
    assert SENTINEL_KEY.encode("utf-8") not in path.read_bytes()
    assert creds.has_api_key("roundtrip") is True
    assert creds.list_credential_names() == ["roundtrip"]
    assert creds.delete_api_key("roundtrip") is True
    assert creds.has_api_key("roundtrip") is False


def test_missing_credential_raises_not_found(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The normal state on a machine nobody has configured yet."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    with pytest.raises(creds.CredentialNotFoundError):
        creds.load_api_key("never-stored")


def test_credential_name_cannot_steer_a_write_out_of_the_store(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The name reaches the store from a command line, so it is guarded.

    Restated by hand: a name is letters, digits, hyphen or underscore, and
    nothing else. Separators and traversal are refused before any path is
    built, so a caller can never steer a write outside the store directory.
    """
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    for bad in ("../escape", "sub/dir", r"sub\dir", "", "has space", "a:b"):
        with pytest.raises(creds.CredentialError):
            creds.load_api_key(bad)


def test_an_empty_credential_is_refused(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Storing an empty string would look configured and behave unconfigured."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    with pytest.raises(creds.CredentialError):
        creds.store_api_key("empty", "")


def test_credential_store_lives_under_the_forwarded_data_dir(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """No new environment variable, because none could be forwarded.

    `frontend/AutomationAI/Services/BackendSupervisor.cs:102-103` forwards
    only `AUTOMATIONAI_DATA_DIR` and `AUTOMATIONAI_IPC_TOKEN`, and
    `frontend/**` is frozen (`0018`). Putting the store under the data dir is
    what keeps this layer reachable from the real client.
    """
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    assert creds.credentials_dir().parent == tmp_path
    assert creds.credentials_dir().name == "credentials"


# --------------------------------------------------------------------------
# Anthropic delegation (0029 decision 3 - SAFETY-CRITICAL)
# --------------------------------------------------------------------------


#: The vector every call carries, restated by hand (`0171` decision 2). The
#: system-prompt pair is appended only when a system prompt is given.
FIXED_ARGV = [
    "/fake/claude",
    "--print",
    "--output-format",
    "json",
    "--model",
    "opus",
    "--tools",
    "",
    "--strict-mcp-config",
]


async def test_the_prompt_is_never_an_argument(monkeypatch: pytest.MonkeyPatch) -> None:
    """`0029` decision 3: the prompt goes in on stdin, never in argv.

    An argument is visible in the process table and in shell history. The
    argument vector is restated by hand here - executable, `--print`,
    `--output-format json`, `--model <id>` - so that adding anything to it
    is a test failure rather than a quiet widening of what leaves the
    process.

    **Extended in place at `P16R-L` by exactly three elements, never
    loosened** (`0161` decision 14, `0171` decision 2, `P16M10-02`): `--tools`
    with an EMPTY argument and `--strict-mcp-config`. The empty string is
    asserted as an element of its own because it is load-bearing -- the
    installed tool refuses `--tools` with no value, so a layer that dropped
    the argument fails the call rather than widening it. Both spellings are
    the installed tool's own (`claude 2.1.240 --help`), captured and then
    measured on the tool's `init` event: `--tools ""` alone left 54 MCP tools
    offered; the pair offers none. The two other assertions are kept.
    """
    monkeypatch.setattr(
        "backend.app.llm.provider.resolve_cli_executable", lambda: "/fake/claude"
    )
    runner = RecordingRunner(stdout=CLI_SUCCESS_ENVELOPE)
    built = AnthropicCliProvider(profile(model="opus"), runner=runner)

    secret_prompt = "PROPRIETARY-PLANT-CODE"
    assert await built.complete(secret_prompt) == "OK"

    assert runner.argv == [
        "/fake/claude",
        "--print",
        "--output-format",
        "json",
        "--model",
        "opus",
        "--tools",
        "",
        "--strict-mcp-config",
    ]
    assert "" in runner.argv, "the empty tool list is a real argument"
    assert all(secret_prompt not in argument for argument in runner.argv)
    assert runner.stdin_text == secret_prompt
    assert runner.timeout_seconds == DEFAULT_TIMEOUT_SECONDS


async def test_the_system_prompt_travels_by_file_and_never_in_argv_or_stdin(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """`0171` decisions 3 and 4 (`P16M10-03`, taking what `0044` decision 7
    deferred): the system prompt reaches the tool AS a system prompt, through
    `--system-prompt-file`, replacing the tool's default; stdin carries the
    prompt alone; and the ~7,000 characters of declaration sit in no argument,
    for the reason the prompt itself sits in none (`0029` decision 3: the
    process table). The path is the only thing the vector carries.

    The file's text is read by the runner AT CALL TIME, as the real child reads
    it at startup, and is asserted gone afterwards: the provider removes it in
    `finally`. It lands under the data directory, beside the neutral cwd and
    never inside it.
    """
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    monkeypatch.setattr(
        "backend.app.llm.provider.resolve_cli_executable", lambda: "/fake/claude"
    )
    runner = RecordingRunner(stdout=CLI_SUCCESS_ENVELOPE)
    built = AnthropicCliProvider(profile(model="opus"), runner=runner)

    secret_prompt = "PROPRIETARY-PLANT-CODE"
    secret_system = "DECLARATION-THAT-MUST-NOT-SIT-IN-THE-PROCESS-TABLE\nline two"
    assert await built.complete(secret_prompt, system=secret_system) == "OK"

    assert runner.argv[: len(FIXED_ARGV)] == FIXED_ARGV
    assert runner.argv[len(FIXED_ARGV) :] == [
        "--system-prompt-file",
        runner.system_file_path,
    ]
    assert runner.system_file_path is not None
    system_file = Path(runner.system_file_path)
    assert system_file.is_absolute()
    assert system_file.parent == (tmp_path / "llm" / "system").resolve()
    assert system_file.parent != (tmp_path / "llm" / "cwd").resolve()
    assert runner.system_file_text == secret_system

    assert all(secret_system not in argument for argument in runner.argv)
    assert all(secret_prompt not in argument for argument in runner.argv)
    assert runner.stdin_text == secret_prompt
    assert secret_system not in runner.stdin_text

    assert not system_file.exists(), "the system prompt file outlived the call"


async def test_an_empty_system_passes_no_flag_and_keys_as_none(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The P15D-era rule the replay key depends on (`transcript.py:104-106`):
    `None` and `""` are one system. Neither passes the flag, neither writes a
    file, and stdin is the bare prompt for both -- exactly what the transport
    sent for both before `P16R-L`."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    monkeypatch.setattr(
        "backend.app.llm.provider.resolve_cli_executable", lambda: "/fake/claude"
    )
    for system in (None, ""):
        runner = RecordingRunner(stdout=CLI_SUCCESS_ENVELOPE)
        built = AnthropicCliProvider(profile(model="opus"), runner=runner)
        assert await built.complete("hi", system=system) == "OK"
        assert runner.argv == FIXED_ARGV
        assert runner.stdin_text == "hi"
        assert runner.system_file_path is None
    assert not (tmp_path / "llm" / "system").exists()


async def test_the_system_prompt_file_is_removed_when_the_child_fails(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The removal is in `finally`, so a child that exits non-zero -- which
    this layer reports as `ProviderUnavailableError` -- leaves no file behind
    either."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    monkeypatch.setattr(
        "backend.app.llm.provider.resolve_cli_executable", lambda: "/fake/claude"
    )
    runner = RecordingRunner(returncode=1, stderr="not logged in")
    built = AnthropicCliProvider(profile(model="opus"), runner=runner)
    with pytest.raises(ProviderUnavailableError):
        await built.complete("hi", system="the declaration")
    assert runner.system_file_text == "the declaration"
    assert runner.system_file_path is not None
    assert not Path(runner.system_file_path).exists()


async def test_a_missing_cli_is_a_configuration_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The operator's design: the tool is installed separately or not at all.

    When it is not installed the message says so and says what to do, which
    is `0029` decision 4's shape applied to this transport.
    """
    monkeypatch.setattr(
        "backend.app.external_assets.shutil.which", lambda _name: None
    )
    with pytest.raises(ProviderNotConfiguredError) as excinfo:
        resolve_cli_executable()
    assert CLI_EXECUTABLE_NAME in str(excinfo.value)


async def test_cli_error_envelope_is_not_returned_as_an_answer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`is_error` in the envelope means no answer, not an empty answer."""
    monkeypatch.setattr(
        "backend.app.llm.provider.resolve_cli_executable", lambda: "/fake/claude"
    )
    envelope = json.dumps(
        {"type": "result", "subtype": "error_during_execution", "is_error": True}
    )
    built = AnthropicCliProvider(
        profile(), runner=RecordingRunner(stdout=envelope)
    )
    with pytest.raises(ProviderResponseError):
        await built.complete("hi")


async def test_non_zero_exit_is_unavailable_not_a_response(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A crashed child is an unreachable provider, not a malformed answer."""
    monkeypatch.setattr(
        "backend.app.llm.provider.resolve_cli_executable", lambda: "/fake/claude"
    )
    built = AnthropicCliProvider(
        profile(), runner=RecordingRunner(returncode=1, stderr="not logged in")
    )
    with pytest.raises(ProviderUnavailableError) as excinfo:
        await built.complete("hi")
    assert "not logged in" in str(excinfo.value)


async def test_exit_with_empty_stderr_carries_the_stdout_head(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """P15D-11's exact shape: non-zero exit, empty stderr, envelope on stdout.

    `0119` decision 3: the installed CLI reports many of its failures in its
    own JSON envelope on stdout, so the message read `claude exited 1: no
    stderr` and the reason was gone - characterising one abort of that shape
    cost `P14-J` 10 of 12 fixtures and 5 live calls. The reason must survive
    into the error (P15D-01).
    """
    monkeypatch.setattr(
        "backend.app.llm.provider.resolve_cli_executable", lambda: "/fake/claude"
    )
    envelope = json.dumps(
        {
            "type": "result",
            "subtype": "error_during_execution",
            "is_error": True,
            "result": "Stop hook blocked the reply",
        }
    )
    built = AnthropicCliProvider(
        profile(),
        runner=RecordingRunner(returncode=1, stdout=envelope, stderr=""),
    )
    with pytest.raises(ProviderUnavailableError) as excinfo:
        await built.complete("hi")
    message = str(excinfo.value)
    assert "exited 1" in message
    assert "no stderr" in message
    assert "Stop hook blocked the reply" in message


async def test_stderr_stays_authoritative_when_it_speaks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """stdout rides along only when stderr is empty - `0119` D3's exact rule.

    When the child does explain itself on stderr, the message stays what it
    always was; stdout is not appended alongside a real reason.
    """
    monkeypatch.setattr(
        "backend.app.llm.provider.resolve_cli_executable", lambda: "/fake/claude"
    )
    built = AnthropicCliProvider(
        profile(),
        runner=RecordingRunner(
            returncode=1, stderr="not logged in", stdout="decoy stdout"
        ),
    )
    with pytest.raises(ProviderUnavailableError) as excinfo:
        await built.complete("hi")
    message = str(excinfo.value)
    assert "not logged in" in message
    assert "decoy stdout" not in message


async def test_a_long_stdout_head_is_truncated_in_the_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The carried head is bounded, so a runaway stream cannot flood a log."""
    monkeypatch.setattr(
        "backend.app.llm.provider.resolve_cli_executable", lambda: "/fake/claude"
    )
    built = AnthropicCliProvider(
        profile(),
        runner=RecordingRunner(
            returncode=1, stdout="x" * (ERROR_DETAIL_HEAD_CHARS * 3), stderr=""
        ),
    )
    with pytest.raises(ProviderUnavailableError) as excinfo:
        await built.complete("hi")
    message = str(excinfo.value)
    assert "(truncated)" in message
    assert len(message) < ERROR_DETAIL_HEAD_CHARS * 2


async def test_exit_with_both_streams_empty_still_reads_no_stderr(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Nothing on either stream: the message stays the pre-fix shape."""
    monkeypatch.setattr(
        "backend.app.llm.provider.resolve_cli_executable", lambda: "/fake/claude"
    )
    built = AnthropicCliProvider(profile(), runner=RecordingRunner(returncode=7))
    with pytest.raises(ProviderUnavailableError) as excinfo:
        await built.complete("hi")
    assert str(excinfo.value).endswith("exited 7: no stderr")


async def test_non_json_stdout_is_a_response_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Exit 0 with unparsable stdout still yields nothing usable."""
    monkeypatch.setattr(
        "backend.app.llm.provider.resolve_cli_executable", lambda: "/fake/claude"
    )
    built = AnthropicCliProvider(
        profile(), runner=RecordingRunner(stdout="not json at all")
    )
    with pytest.raises(ProviderResponseError):
        await built.complete("hi")


def test_the_child_environment_carries_no_secret_of_ours(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`0029` decision 3: the child never inherits our IPC token.

    Built up from an explicit allowlist rather than inherited, so the
    delegated process cannot receive something merely because the backend
    happened to hold it. Restated by hand: `PATH`, `SYSTEMROOT`,
    `USERPROFILE`, `HOME`, `APPDATA`, `LOCALAPPDATA` and nothing else.
    """
    from backend.app.llm.provider import _child_environment

    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", SENTINEL_KEY)
    monkeypatch.setenv("PATH", "/usr/bin")

    environment = _child_environment()

    assert "AUTOMATIONAI_IPC_TOKEN" not in environment
    assert SENTINEL_KEY not in environment.values()
    assert set(environment) <= {
        "PATH",
        "SYSTEMROOT",
        "USERPROFILE",
        "HOME",
        "APPDATA",
        "LOCALAPPDATA",
    }
    assert environment["PATH"] == "/usr/bin"
