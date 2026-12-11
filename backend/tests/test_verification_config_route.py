"""The two verification settings -- the store, the resolver, and the route.

Block `P14-F2`, decision `0111`. `P14-F` made the engine run against two
constants nobody could change; this module pins the surface that hands both to
the person using the product.

Three properties carry the weight here, and each is easy to implement
backwards:

- **Two layers, not three** (`0111` decision 2). The saved file, then a
  documented constant, resolved **per value**. No environment layer exists and
  no test below sets one -- which is asserted rather than left implicit,
  because "no test sets one" and "the code ignores one" are different facts.
- **`effective` is what the page learns the defaults from** (`0111`
  decision 3). It is non-nullable, and a `600` or a `10` spelled into the
  served page would be the same constant in two places with no gate between
  them. The last test in this module is that gate.
- **The second file is isolated from the first** (`0109` decision 4). Writing
  either must leave the other byte-identical, or `0087` decision 7's bound is
  not what it says it is.

`AUTOMATIONAI_DATA_DIR` is redirected per test rather than session-wide, for
the reason `test_config_route.py` records: `conftest.py` sets it once for the
whole run so `job_store` resolves somewhere isolated, and a settings file
written into that shared directory would outlive the test that wrote it. The
`TestClient` here is built **without** entering it as a context manager, on
that module's precedent -- starting the app's lifespan under a redirected data
directory latches `JobStore._initialized` against a database whose schema was
never created, and every later module then fails with `no such table: jobs`.
"""

import json
import os
from collections.abc import Iterator
from pathlib import Path

import jsonschema
import pytest
from fastapi.testclient import TestClient

from backend.app.config_store import (
    CONFIG_FILENAME,
    VERIFICATION_CONFIG_FILENAME,
    LlmConfigFile,
    VerificationConfigFile,
    read_config,
    read_verification_config,
    write_config,
    write_verification_config,
)
from backend.app.main import app
from backend.app.routes import verify as verify_route
from backend.app.verification.smv import (
    DEFAULT_ENGINE_TIMEOUT_SECONDS,
    DEFAULT_SCAN_TIME_MS,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
UI_DIR = REPO_ROOT / "backend" / "app" / "ui"

VERIFICATION_CONFIG_PATH = "/config/verification"

ERROR_ENVELOPE_SCHEMA = json.loads(
    (SCHEMAS_DIR / "ErrorEnvelope.schema.json").read_text(encoding="utf-8")
)
VERIFICATION_VIEW_SCHEMA = json.loads(
    (SCHEMAS_DIR / "VerificationConfigView.schema.json").read_text(encoding="utf-8")
)

#: Every `AUTOMATIONAI_` name that could conceivably be read as a layer for
#: these two values. Cleared in the fixture and asserted absent in one test:
#: `0111` decision 2's answer is that no such layer exists, and a variable
#: inherited from the developer's own environment would decide that silently.
CANDIDATE_ENV_NAMES = (
    "AUTOMATIONAI_VERIFICATION_TIMEOUT_SECONDS",
    "AUTOMATIONAI_VERIFICATION_TIMEOUT",
    "AUTOMATIONAI_ENGINE_TIMEOUT_SECONDS",
    "AUTOMATIONAI_SCAN_TIME_MS",
    "AUTOMATIONAI_SCAN_TIME",
)


@pytest.fixture()
def data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """An isolated data directory, with every candidate variable cleared."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    for name in CANDIDATE_ENV_NAMES:
        monkeypatch.delenv(name, raising=False)
    yield tmp_path


@pytest.fixture()
def client(data_dir: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    """An authenticated client against the isolated data directory."""
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "test-token")
    test_client = TestClient(app)
    test_client.headers.update({"Authorization": "Bearer test-token"})
    yield test_client


def _served_page() -> str:
    return (UI_DIR / "index.html").read_text(encoding="utf-8")


def _script() -> str:
    return (UI_DIR / "app.js").read_text(encoding="utf-8")


# --------------------------------------------------------------------------
# E2 -- with nothing saved, the defaults come from the backend
# --------------------------------------------------------------------------


def test_with_nothing_saved_both_values_are_the_measured_defaults(
    client: TestClient, data_dir: Path
) -> None:
    """**E2.** The state on every fresh install, read over the wire.

    Both numbers are asserted against the constants **imported from
    `smv.py`**, not against literals typed here: `0111` decision 5 says
    neither default moves in this block, and a test spelling `600` would go
    on passing if the constant did move, which is the one thing it must not
    do.
    """
    assert not (data_dir / VERIFICATION_CONFIG_FILENAME).exists()

    response = client.get(VERIFICATION_CONFIG_PATH)
    assert response.status_code == 200, response.text
    body = response.json()

    jsonschema.validate(instance=body, schema=VERIFICATION_VIEW_SCHEMA)
    assert set(body) == {"effective", "sources", "saved"}
    assert body["effective"] == {
        "verification_timeout_seconds": DEFAULT_ENGINE_TIMEOUT_SECONDS,
        "scan_time_ms": DEFAULT_SCAN_TIME_MS,
    }
    assert body["sources"] == {
        "verification_timeout_seconds": "default",
        "scan_time_ms": "default",
    }
    assert body["saved"] == {
        "verification_timeout_seconds": None,
        "scan_time_ms": None,
    }


def test_neither_of_the_two_defaults_moved_in_this_block(client: TestClient) -> None:
    """**E9's wire half.** `0111` decision 5 and `0110` decision 6.

    600 was measured by `P14-D` against models carrying no property -- its own
    comment calls that *a floor on what `P14-F` must allow, not a ceiling* --
    and `P14-F`'s sweep then found three models exceeding 60 s. Lowering it
    without re-measuring is what that record forbids, and re-measuring is not
    this block's work. This block changed **who chooses** the numbers.
    """
    assert DEFAULT_ENGINE_TIMEOUT_SECONDS == 600
    assert DEFAULT_SCAN_TIME_MS == 10
    assert client.get(VERIFICATION_CONFIG_PATH).json()["effective"] == {
        "verification_timeout_seconds": 600,
        "scan_time_ms": 10,
    }


def test_the_page_holds_no_copy_of_the_two_defaults() -> None:
    """**E2's page half.** The drift this response shape exists to prevent.

    `0111` decision 3: `effective` is how the page learns the defaults without
    duplicating them, because a `600` and a `10` typed into `app.js` would be
    the same constant in two places with no gate between them.

    **A bare search for `600` cannot pin this and is not used.** `index.html`
    carries eleven `font-weight: 600` declarations and `app.js` a comment
    about a different 600 entirely (the old context ceiling), so a naive
    absence check answers *found* for reasons that have nothing to do with
    this setting -- the same shape as every other clean-looking check in this
    repository that is blind to the question it is asked. What is asserted
    instead is exactly the property that matters: no line that mentions either
    verification setting anywhere in the served page or its script also spells
    that setting's default, and neither input carries a value of its own.
    """
    page = _served_page()
    script = _script()

    named = ("verification_timeout_seconds", "verification-timeout", "scan_time_ms",
             "scan-time")
    offenders = []
    for source, text in (("index.html", page), ("app.js", script)):
        for number, line in enumerate(text.splitlines(), start=1):
            if not any(token in line for token in named):
                continue
            if "600" in line or "10" in line.replace("scan_time_ms", ""):
                offenders.append(f"{source}:{number}: {line.strip()}")
    assert not offenders, offenders

    # The browser must show nothing until the fetch lands, so neither field
    # may carry a value attribute. `min="1"` is the gt=0 constraint mirrored
    # into the control and is not a default.
    for field_id in ("verification-timeout", "verification-scan-time"):
        marker = 'id="' + field_id + '"'
        assert marker in page, field_id
        element = page[page.index(marker) : page.index(marker) + 400]
        element = element[: element.index(">")]
        assert "value=" not in element, field_id
        assert 'min="1"' in element, field_id

    # And the page really does read the effective half rather than the saved
    # one for what it displays as in force.
    assert "view.effective" in script


# --------------------------------------------------------------------------
# E3 -- the two-layer precedence, per value
# --------------------------------------------------------------------------


def test_precedence_is_the_saved_file_then_the_constant_per_value(
    client: TestClient,
) -> None:
    """**E3.** Saving one value leaves the other at its constant.

    The failure this excludes is a resolver that takes the file *wholesale*
    when any value is saved, which passes a single-value test and is wrong.
    """
    written = client.post(
        VERIFICATION_CONFIG_PATH, json={"verification_timeout_seconds": 45}
    )
    assert written.status_code == 200, written.text
    body = written.json()

    assert body["effective"]["verification_timeout_seconds"] == 45
    assert body["sources"]["verification_timeout_seconds"] == "saved"
    assert body["effective"]["scan_time_ms"] == DEFAULT_SCAN_TIME_MS
    assert body["sources"]["scan_time_ms"] == "default"
    assert body["saved"] == {
        "verification_timeout_seconds": 45,
        "scan_time_ms": None,
    }

    # The GET agrees with the POST's re-resolved answer, which is what makes
    # the response honest rather than an echo of the request.
    assert client.get(VERIFICATION_CONFIG_PATH).json() == body


def test_precedence_returns_to_the_constant_when_a_value_is_cleared(
    client: TestClient,
) -> None:
    """**E3.** Posting null clears, and the source goes back to `default`.

    The resource is replaced whole (`0090` decision 2's shape, carried
    forward by `0109` decision 4), so *nothing saved for this value* has to be
    reachable from the page or a number could be set once and never undone.
    """
    client.post(
        VERIFICATION_CONFIG_PATH,
        json={"verification_timeout_seconds": 45, "scan_time_ms": 20},
    )
    assert client.get(VERIFICATION_CONFIG_PATH).json()["sources"] == {
        "verification_timeout_seconds": "saved",
        "scan_time_ms": "saved",
    }

    cleared = client.post(
        VERIFICATION_CONFIG_PATH,
        json={"verification_timeout_seconds": None, "scan_time_ms": 20},
    ).json()
    assert cleared["saved"]["verification_timeout_seconds"] is None
    assert cleared["effective"]["verification_timeout_seconds"] == (
        DEFAULT_ENGINE_TIMEOUT_SECONDS
    )
    assert cleared["sources"]["verification_timeout_seconds"] == "default"
    assert cleared["sources"]["scan_time_ms"] == "saved"

    # An empty body clears both, because the resource is replaced whole.
    emptied = client.post(VERIFICATION_CONFIG_PATH, json={}).json()
    assert emptied["saved"] == {
        "verification_timeout_seconds": None,
        "scan_time_ms": None,
    }
    assert emptied["sources"] == {
        "verification_timeout_seconds": "default",
        "scan_time_ms": "default",
    }


def test_precedence_declares_no_environment_layer_and_reads_none(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**E3.** `0111` decision 2: two layers, and the third does not exist.

    Asserted from both sides. The contract declares only `saved` and
    `default`, so `environment` cannot appear on the wire; and setting every
    plausible variable name changes nothing, so the absence is a property of
    the code rather than of what this suite happens not to set. The con is
    real and is recorded rather than softened: a site wanting these fixed
    across many machines must set them per machine on the page.
    """
    for name in CANDIDATE_ENV_NAMES:
        monkeypatch.setenv(name, "3")

    body = client.get(VERIFICATION_CONFIG_PATH).json()
    assert body["effective"]["verification_timeout_seconds"] == (
        DEFAULT_ENGINE_TIMEOUT_SECONDS
    )
    assert body["effective"]["scan_time_ms"] == DEFAULT_SCAN_TIME_MS
    assert set(body["sources"].values()) == {"default"}

    sources = VERIFICATION_VIEW_SCHEMA["$defs"]["VerificationConfigSources"]
    for field in ("verification_timeout_seconds", "scan_time_ms"):
        assert sources["properties"][field]["enum"] == ["saved", "default"], field


def test_precedence_ignores_a_saved_value_that_could_never_be_posted(
    client: TestClient,
) -> None:
    """**E3.** A non-positive number in the file falls through to the constant.

    The route cannot produce this state -- `gt=0` refuses it with a `422` --
    so it can only arrive by hand-editing the file or by an older build. The
    forgiving answer is `_coerce_context_length`'s recorded precedent, and it
    is strictly better than rejecting the whole file: rejecting would throw
    away the *other*, good, value to punish this one.
    """
    write_verification_config(
        VerificationConfigFile(verification_timeout_seconds=0, scan_time_ms=25)
    )

    body = client.get(VERIFICATION_CONFIG_PATH).json()
    assert body["effective"]["verification_timeout_seconds"] == (
        DEFAULT_ENGINE_TIMEOUT_SECONDS
    )
    assert body["sources"]["verification_timeout_seconds"] == "default"
    assert body["effective"]["scan_time_ms"] == 25
    assert body["sources"]["scan_time_ms"] == "saved"


# --------------------------------------------------------------------------
# E4 -- what the route refuses, in the declared envelope
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "body",
    [
        {"verification_timeout_seconds": 0},
        {"verification_timeout_seconds": -1},
        {"scan_time_ms": 0},
        {"scan_time_ms": -5},
        {"scan_time_ms": "ten"},
        {"verification_timeout_seconds": 1.5},
        {"nope": 1},
        {"verification_timeout_seconds": 30, "also_nope": True},
    ],
)
def test_the_route_rejects_what_the_contract_says_it_rejects(
    client: TestClient, data_dir: Path, body: dict
) -> None:
    """**E4.** Every refusal is a `422` in the declared `ErrorEnvelope` shape.

    `gt=0` on both fields and `extra="forbid"` on the request, which is
    `0027` decision 3's request-typing pattern and `0109` decision 4's
    carried-forward shape. Declaring the `422` is only honest while the
    machine can produce it (`0027` decision 6), which is what this drives.

    A refused write must also leave nothing behind -- a store that recorded a
    rejected value would make the refusal cosmetic.
    """
    response = client.post(VERIFICATION_CONFIG_PATH, json=body)
    assert response.status_code == 422, response.text
    jsonschema.validate(instance=response.json(), schema=ERROR_ENVELOPE_SCHEMA)
    assert not (data_dir / VERIFICATION_CONFIG_FILENAME).exists()


def test_a_file_key_the_request_rejects_is_ignored_on_read(data_dir: Path) -> None:
    """**E4, the other direction.** Read versus write, asserted both ways.

    `0090` decision 4's distinction, carried forward by `0109` decision 4: an
    unknown key arriving over HTTP is a caller mistake and earns a `422`,
    while an unknown key found *in the file* is most likely a newer build's
    key seen by an older one. Refusing the whole file over it would discard a
    good value to punish an unknown one. The round trip drops the key, which
    is correct for a resource that is replaced whole.
    """
    (data_dir / VERIFICATION_CONFIG_FILENAME).write_text(
        json.dumps({"scan_time_ms": 25, "a_future_key": "whatever"}),
        encoding="utf-8",
    )
    assert read_verification_config().scan_time_ms == 25

    write_verification_config(read_verification_config())
    stored = json.loads(
        (data_dir / VERIFICATION_CONFIG_FILENAME).read_text(encoding="utf-8")
    )
    assert sorted(stored) == ["scan_time_ms", "verification_timeout_seconds"]


def test_the_undeclared_prefix_still_rejects_with_a_default_404(
    client: TestClient,
) -> None:
    """`0081` decision 4's contrast case, unchanged by this block.

    `/config` alone is declared by nothing and answers FastAPI's own `404`,
    whose body is not an `ErrorEnvelope` at all. Restated here because this
    block added a path under the prefix and the bound is what makes that safe.
    """
    undeclared = client.get("/config")
    assert undeclared.status_code == 404
    assert undeclared.json() == {"detail": "Not Found"}


# --------------------------------------------------------------------------
# E6 -- the second file: fixed-key, self-overwriting, isolated from the first
# --------------------------------------------------------------------------


def test_the_store_is_a_second_fixed_key_file_that_overwrites_itself(
    data_dir: Path,
) -> None:
    """**E6.** `0109` decision 4, answering `0087` decision 7's standing halt.

    What that bound forbids is *accumulation* -- one file per job, per session
    or per project, or a file that grows with use. Two writes must leave one
    file, and its name must not vary with its content.
    """
    write_verification_config(VerificationConfigFile(scan_time_ms=20))
    write_verification_config(VerificationConfigFile(scan_time_ms=25))

    files = sorted(p.name for p in data_dir.iterdir() if p.is_file())
    assert files == [VERIFICATION_CONFIG_FILENAME]
    assert read_verification_config().scan_time_ms == 25


def test_the_store_keeps_the_two_files_independent(data_dir: Path) -> None:
    """**E6.** Writing either leaves the other byte-identical.

    This is the property that makes a second file cheaper than folding the
    two numbers into `llm-config.json` -- which `0109` decision 4 rejected
    because `GET /config/llm` reports that file's whole `saved` block, so the
    verification pair would surface inside the provider panel's saved view.
    """
    write_config(LlmConfigFile(model="m-1"))
    provider_bytes = (data_dir / CONFIG_FILENAME).read_bytes()

    write_verification_config(VerificationConfigFile(scan_time_ms=20))
    assert (data_dir / CONFIG_FILENAME).read_bytes() == provider_bytes
    assert read_config().model == "m-1"

    verification_bytes = (data_dir / VERIFICATION_CONFIG_FILENAME).read_bytes()
    write_config(LlmConfigFile(model="m-2"))
    assert (data_dir / VERIFICATION_CONFIG_FILENAME).read_bytes() == verification_bytes
    assert read_verification_config().scan_time_ms == 20

    assert sorted(p.name for p in data_dir.iterdir() if p.is_file()) == [
        CONFIG_FILENAME,
        VERIFICATION_CONFIG_FILENAME,
    ]


def test_the_store_leaves_no_temporary_sibling_behind(data_dir: Path) -> None:
    """**E6.** The write goes through the same `os.replace` path as the first.

    At most one stale `.tmp` sibling **per file** exists in the
    kill-between-write-and-replace case, which is what keeps `0087`
    decision 7's bound true even in the failure case. On a completed write
    there is none.
    """
    write_verification_config(VerificationConfigFile(verification_timeout_seconds=30))
    assert not (data_dir / (VERIFICATION_CONFIG_FILENAME + ".tmp")).exists()

    stored = json.loads(
        (data_dir / VERIFICATION_CONFIG_FILENAME).read_text(encoding="utf-8")
    )
    assert stored == {"verification_timeout_seconds": 30, "scan_time_ms": None}


def test_an_absent_store_reads_as_empty_rather_than_raising(data_dir: Path) -> None:
    """**E6.** The state on every fresh install."""
    assert not (data_dir / VERIFICATION_CONFIG_FILENAME).exists()
    assert read_verification_config() == VerificationConfigFile()


@pytest.mark.parametrize(
    "contents",
    [
        "{ not json at all",
        "[]",
        '"a string"',
        '{"scan_time_ms": "not-a-number"}',
        '{"verification_timeout_seconds": {"nested": 1}}',
    ],
)
def test_a_corrupt_store_reads_as_empty_rather_than_raising(
    data_dir: Path, contents: str
) -> None:
    """**E6.** A corrupt file falls back; it does not make checking unreachable.

    The same forgiveness `read_config` already extends, for the reason
    `0090` decision 4 records. Nothing is deleted on a bad read -- the next
    write overwrites it.
    """
    path = data_dir / VERIFICATION_CONFIG_FILENAME
    path.write_text(contents, encoding="utf-8")

    assert read_verification_config() == VerificationConfigFile()
    assert path.exists(), "a bad read must not delete the file"


def test_a_corrupt_store_still_answers_the_route_with_the_constants(
    client: TestClient, data_dir: Path
) -> None:
    """**E6.** The forgiveness reaches the wire and not just the store."""
    (data_dir / VERIFICATION_CONFIG_FILENAME).write_text(
        "{ torn", encoding="utf-8"
    )

    body = client.get(VERIFICATION_CONFIG_PATH).json()
    assert body["effective"] == {
        "verification_timeout_seconds": DEFAULT_ENGINE_TIMEOUT_SECONDS,
        "scan_time_ms": DEFAULT_SCAN_TIME_MS,
    }
    assert set(body["sources"].values()) == {"default"}


# --------------------------------------------------------------------------
# The resolver itself, and where it lives
# --------------------------------------------------------------------------


def test_the_resolver_is_read_per_call_and_never_at_import(data_dir: Path) -> None:
    """`P14-F2` D-2, and the reason `0029` decision 4 gives.

    A value captured at module scope would be fixed to whatever the
    environment held when the process started. This is also the mechanical
    half of *no restart is needed*: the same process resolves differently
    after a write, in one test, with nothing reloaded.
    """
    before = verify_route.resolve_verification_settings()
    assert before.verification_timeout_seconds == DEFAULT_ENGINE_TIMEOUT_SECONDS
    assert before.sources["verification_timeout_seconds"] == "default"

    write_verification_config(
        VerificationConfigFile(verification_timeout_seconds=42, scan_time_ms=20)
    )

    after = verify_route.resolve_verification_settings()
    assert after.verification_timeout_seconds == 42
    assert after.scan_time_ms == 20
    assert after.sources == {
        "verification_timeout_seconds": "saved",
        "scan_time_ms": "saved",
    }


def test_the_route_is_protected_like_every_other_config_operation() -> None:
    """`P14-F2` fact F7, driven rather than reasoned about.

    A new route on the existing config router inherits `protected_dependency`
    from `main.py`, and `test_auth_surface.py` enumerates `app.routes` rather
    than a hand-kept list -- so it needs no edit, and needing one would mean
    the route answers without a token. That is a safety-critical surface, so
    it is asserted here as well rather than left to an enumeration elsewhere.
    """
    os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"
    try:
        unauthenticated = TestClient(app)
        assert unauthenticated.get(VERIFICATION_CONFIG_PATH).status_code == 401
        assert unauthenticated.post(
            VERIFICATION_CONFIG_PATH, json={}
        ).status_code == 401
    finally:
        os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)
