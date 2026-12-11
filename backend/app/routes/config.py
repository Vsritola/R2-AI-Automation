"""In-product configuration -- the provider, the two verification settings,
the simulation allowlist, the telemetry-log folders, the embedding endpoint,
the MySQL connections and the rule-library selection.

`0090` decision 1: one path, `/config/llm`, with `GET` and `POST`. `0111`
decision 1 adds the second: `/config/verification`, with `GET` and `POST`,
carrying `verification_timeout_seconds` and `scan_time_ms`. `0132` decision 1
adds the third: `/config/sitl`, with `GET` and `POST`, carrying the
Production Safety Interlock's allowlist of registered simulation targets.
`0149` decision 1 adds the fourth: `/config/replay`, the folders telemetry
logs may be imported from. `0177` decisions 2 and 6 add the fifth and sixth:
`/config/rag`, the embedding endpoint search will use, and `/config/mysql`,
the named connections introspection will use. `0178` (Q4) adds the seventh:
`/config/rules`, the rule library's listing and the active rule page per
language, the surface `0177` decision 2 moved to the row that built the
library.
`0081` decision 4's *"minimally"* is a bound rather than a style note, so
those seven paths are the whole of what the records authorise; `/config`
alone is not declared and answers FastAPI's default `404`, and an **eighth**
path under the prefix fails
`test_the_only_config_path_is_the_one_the_record_authorises` exactly as a
third one did before `0132` was written.

**Why `verification` and not `engine` or `verify`** (`0111` decision 1). Only
one of the two numbers is about the engine: `scan_time_ms` is an assumption
about the PLC being modelled and is consumed by the translator before any
engine runs, so `/config/engine` would be permanently misleading about half of
what it carries -- in the one file this repository treats as frozen.
`/config/verify` collides in the reader's eye with the `/verify` job.

**`POST` rather than `PUT`, decided on evidence.** `PUT` is the more natural
verb for full replacement of a fixed resource and was the first choice. It is
wrong here, and the repository says so mechanically:
`test_envelope_freeze.py::test_declared_error_codes_are_each_deliverable`
asserts ``all(method == "post" for _, method in with_422)``, so a body-taking
`PUT` fails a pin that may not be weakened. No `put` or `patch` operation
exists anywhere in `contracts/openapi.json` today.

**This is not a revival of `/settings`.** That stub is adjudicated
(`0087` decision 5), its retirement is deferred (`0089`), and this block does
not touch it. The two coexist at different addresses: one is a stub awaiting
deletion, this is a served surface.

**No credential value moves through here** (`0029` decision 1, `0087`
decision 6, `0090` decision 5). The surface carries the *name* of a credential
and nothing else about it: it does not accept, echo, store, display or log a
key, and it does not read, list or even confirm the existence of an entry in
the DPAPI store. `backend/app/llm/credentials.py` is neither imported nor
touched by this module. A wrong name surfaces exactly as it does today --
`OpenAICompatibleProvider` resolves it lazily on first use and raises
`CredentialNotFoundError`. The one-time console command stays the only way a
key enters the product.
"""

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from backend.app.config_store import (
    LlmConfigFile,
    MysqlConfigFile,
    MysqlConnectionList,
    RagConfigFile,
    ResolvedRagSettings,
    ResolvedRlmSettings,
    ResolvedRulesSelection,
    RlmConfigFile,
    RulesConfigFile,
    RulesSelection,
    VerificationConfigFile,
    read_config,
    read_mysql_config,
    read_rag_config,
    read_rlm_config,
    read_rules_config,
    read_verification_config,
    require_selection_in_library,
    resolve_rag_settings,
    resolve_rlm_settings,
    resolve_rules_selection,
    write_config,
    write_mysql_config,
    write_rag_config,
    write_rlm_config,
    write_rules_config,
    write_verification_config,
)
from backend.app.rule_library import RULE_PAGE_FIELDS, RuleSet, list_rule_sets
from backend.app.routes.generate import (
    PROVIDER_ANTHROPIC,
    PROVIDER_ANTHROPIC_CLI,
    PROVIDER_DEEPSEEK,
    PROVIDER_GEMINI,
    PROVIDER_OLLAMA,
    PROVIDER_OPENAI,
    PROVIDER_OPENAI_COMPATIBLE,
    ResolvedLlmSettings,
    resolve_llm_settings,
)
from backend.app.routes.verify import (
    ResolvedVerificationSettings,
    resolve_verification_settings,
)
from backend.app.sitl.interlock import (
    SitlConfigFile,
    SitlConfigRequest,
    SitlConfigView,
    read_sitl_config,
    write_sitl_config,
)
from backend.app.sitl.replay_store import (
    ReplayConfigFile,
    ReplayConfigRequest,
    ReplayConfigView,
    read_replay_config,
    write_replay_config,
)

router = APIRouter(tags=["config"])

#: The four answers `sources` can carry, and the reason there are four rather
#: than three: `endpoint` and `credential_name` have no documented constant,
#: so reporting `default` for a value that is null would be the same class of
#: untruth the display requirement exists to prevent (`0090` decision 3).
ConfigSource = Literal["environment", "saved", "default", "unset"]

#: The provider kinds `resolve_provider()` knows. Constrained on the SAVED
#: layer only: a typo becomes a `422` at the moment it is made rather than a
#: `ProviderNotConfiguredError` at the moment a generation is attempted. The
#: environment layer is unconstrained and unchanged -- `0032` decision 2 froze
#: it and this block does not narrow it.
ProviderKind = Literal[
    "anthropic_cli",
    "openai_compatible",
    "ollama",
    "gemini",
    "anthropic",
    "openai",
    "deepseek",
]

# Written out because a Literal needs literal members. Pinned against constants
# by `test_config_route.py` so the two cannot drift.
_KNOWN_PROVIDERS = (
    PROVIDER_ANTHROPIC_CLI,
    PROVIDER_OPENAI_COMPATIBLE,
    PROVIDER_OLLAMA,
    PROVIDER_GEMINI,
    PROVIDER_ANTHROPIC,
    PROVIDER_OPENAI,
    PROVIDER_DEEPSEEK,
)


# NOTE: this class's docstring is wire-visible -- it is copied verbatim into
# `contracts/schemas/LlmConfigRequest.schema.json` when that file is
# regenerated from the model, so it describes the contract and not the
# reasoning. The reasoning is `0090` decision 2: every field is optional and
# nullable because the resource is replaced whole, and "nothing saved for this
# value" is a real and reachable state rather than an error. There is no
# credential *value* field and there never will be one under this record --
# `0029` decision 2 makes that a safety-critical surface with its own record
# to write.
class LlmConfigRequest(BaseModel):
    """The body of `POST /config/llm`. Replaces the saved configuration whole."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Which transport to use. Null means "saved nothing", which leaves the
    #: environment or the documented default in force.
    provider: ProviderKind | None = None

    #: The model name passed to the transport.
    model: str | None = None

    #: Base URL of an OpenAI-compatible endpoint. Required by that transport
    #: and ignored by the Claude CLI one.
    endpoint: str | None = None

    #: The NAME of an entry in the credential store -- never a key value.
    credential_name: str | None = None

    #: The model's context window, in tokens.
    context_length: int | None = Field(default=None, gt=0)

    @field_validator("provider", "model", "endpoint", "credential_name", mode="before")
    @classmethod
    def _blank_means_absent(cls, value: object) -> object:
        """An empty or whitespace-only string clears the value.

        A form posts `""` for a field the user emptied, and that means "stop
        saving this", not "save the empty string". Without this the saved
        layer would hold values that can never win and can never be cleared
        from the page.
        """
        if isinstance(value, str) and not value.strip():
            return None
        return value.strip() if isinstance(value, str) else value


class LlmConfigValues(BaseModel):
    """The five provider values, all nullable."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    provider: str | None = None
    model: str | None = None
    endpoint: str | None = None
    credential_name: str | None = None
    context_length: int | None = None


class LlmConfigSources(BaseModel):
    """Which layer each value in force came from."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    provider: ConfigSource
    model: ConfigSource
    endpoint: ConfigSource
    credential_name: ConfigSource
    context_length: ConfigSource


# NOTE: wire-visible docstring, as above. The reasoning is `0090` decision 3:
# the page needs all three parts. `saved` populates the form, `effective` says
# what is actually in force, and `sources` is what turns a silent override
# into a visible one -- without it, someone who once set a variable in Windows
# changes it here and sees nothing happen, with nothing anywhere saying why.
class LlmConfigView(BaseModel):
    """The provider configuration in force, what is saved, and which layer won."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: What `resolve_provider()` would use right now.
    effective: LlmConfigValues

    #: Where each effective value came from.
    sources: LlmConfigSources

    #: What is actually in the saved file -- which may be entirely empty, and
    #: may be overridden per value by the environment.
    saved: LlmConfigValues


def _view(settings: ResolvedLlmSettings, saved: LlmConfigFile) -> LlmConfigView:
    """Assemble the response from the resolved settings and the saved file."""
    return LlmConfigView(
        effective=LlmConfigValues(
            provider=settings.provider,
            model=settings.model,
            endpoint=settings.endpoint,
            credential_name=settings.credential_name,
            context_length=settings.context_length,
        ),
        sources=LlmConfigSources.model_validate(settings.sources),
        saved=LlmConfigValues.model_validate(saved.model_dump()),
    )


@router.get("/config/llm", response_model=LlmConfigView)
async def read_llm_config() -> LlmConfigView:
    """The provider configuration in force, and where each value came from.

    Reads no credential and reports on none. Resolution happens per request
    and never at import (`0029` decision 4, `0032` decision 2).
    """
    return _view(resolve_llm_settings(), read_config())


@router.post("/config/llm", response_model=LlmConfigView)
async def update_llm_config(request: LlmConfigRequest) -> LlmConfigView:
    """Replace the saved configuration, and answer with what is now in force.

    The response is re-resolved rather than echoed back, deliberately: a value
    the environment overrides is saved and then does not take effect, and the
    caller has to be able to see that in the same round trip. Echoing the
    request would make the page say the change had landed when it had not,
    which is the display `0075` decision 4 declined by name.
    """
    saved = write_config(LlmConfigFile.model_validate(request.model_dump()))
    return _view(resolve_llm_settings(), saved)


# --- The two verification settings (`P14-F2`, `0111`) -----------------------

#: The two answers `sources` can carry here, and the reason there are two
#: rather than four: `0111` decision 2 gives these values **two** layers, so
#: neither can ever be `environment`, and a documented constant always
#: resolves, so neither can be `unset`. Reusing the wider `ConfigSource` above
#: would declare on the wire two states the machine cannot produce, which is
#: the same class of untruth `0090` decision 3 refused when it added the
#: fourth member rather than reporting `default` for a null. Adding an
#: environment layer later widens this `Literal` and edits no shape --
#: deliberately, so the change a later record might make has that shape.
VerificationSource = Literal["saved", "default"]


# NOTE: wire-visible docstring -- it is copied verbatim into
# `contracts/schemas/VerificationConfigRequest.schema.json` when that file is
# regenerated from the model, so it describes the contract and not the
# reasoning. The reasoning is `0109` decision 4 and `0111` decision 3: both
# fields are optional and nullable because the resource is replaced whole and
# "nothing saved for this value" is a real, reachable state, and both carry
# `gt=0` on the pattern `LlmConfigRequest.context_length` already uses -- a
# zero timeout or a zero scan period is a `422` at the moment it is typed
# rather than a model nobody can check.
class VerificationConfigRequest(BaseModel):
    """The body of `POST /config/verification`. Replaces the saved pair whole."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: How long one engine run may take, in seconds. Null means "saved
    #: nothing", which leaves the measured default in force.
    verification_timeout_seconds: int | None = Field(default=None, gt=0)

    #: The PLC scan period the bounded clock assumes, in milliseconds.
    scan_time_ms: int | None = Field(default=None, gt=0)


class VerificationConfigEffective(BaseModel):
    """The two verification values in force. Neither can be absent."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    verification_timeout_seconds: int
    scan_time_ms: int


class VerificationConfigSaved(BaseModel):
    """What is in the saved file. Either value may be absent."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    verification_timeout_seconds: int | None = None
    scan_time_ms: int | None = None


class VerificationConfigSources(BaseModel):
    """Which layer each value in force came from."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    verification_timeout_seconds: VerificationSource
    scan_time_ms: VerificationSource


# NOTE: wire-visible docstring, as above. The reasoning is `0111` decision 3.
# Three parts survive the loss of a layer, and not for symmetry with
# `LlmConfigView`: with two layers `effective` *looks* derivable from `saved`,
# but only to someone who already knows the constants -- and the page does not
# and must not, because a `600` and a `10` typed into `app.js` is the same
# constant in two places with no gate between them. `effective` is how the
# page learns the default without duplicating it, and `sources` is what turns
# "600" into "600, the built-in default" rather than "600, which you saved".
#
# Two value classes rather than one, which deliberately diverges from
# `LlmConfigView`'s single nullable `LlmConfigValues`: there, `endpoint` and
# `credential_name` have no documented constant and a null `effective` is a
# real state. Here it is not -- both values always resolve to an integer
# greater than zero -- so one shared nullable class would declare a state the
# machine cannot reach.
class VerificationConfigView(BaseModel):
    """The verification settings in force, what is saved, and which layer won."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: What the next check would actually run with.
    effective: VerificationConfigEffective

    #: Where each effective value came from.
    sources: VerificationConfigSources

    #: What is actually in the saved file, which may be entirely empty.
    saved: VerificationConfigSaved


def _verification_view(
    settings: ResolvedVerificationSettings, saved: VerificationConfigFile
) -> VerificationConfigView:
    """Assemble the response from the resolved settings and the saved file."""
    return VerificationConfigView(
        effective=VerificationConfigEffective(
            verification_timeout_seconds=settings.verification_timeout_seconds,
            scan_time_ms=settings.scan_time_ms,
        ),
        sources=VerificationConfigSources.model_validate(settings.sources),
        saved=VerificationConfigSaved.model_validate(saved.model_dump()),
    )


@router.get("/config/verification", response_model=VerificationConfigView)
async def read_verification_settings() -> VerificationConfigView:
    """The verification settings in force, and where each value came from.

    Resolution happens per request and never at import, exactly as
    `GET /config/llm`'s does and for the reason `0029` decision 4 gives.
    """
    return _verification_view(
        resolve_verification_settings(), read_verification_config()
    )


@router.post("/config/verification", response_model=VerificationConfigView)
async def update_verification_settings(
    request: VerificationConfigRequest,
) -> VerificationConfigView:
    """Replace the saved verification settings, and answer with what is in force.

    The response is re-resolved rather than echoed back, following
    `POST /config/llm`: clearing a value has to be visible in the same round
    trip as the constant coming back into force, or the page would have to
    know the constant to say so.
    """
    saved = write_verification_config(
        VerificationConfigFile.model_validate(request.model_dump())
    )
    return _verification_view(resolve_verification_settings(), saved)


# --- The simulation allowlist (`P16-B`, `0132`) -------------------------------
#
# Two THIN handlers on the siblings' exact form. The models live in
# `backend/app/sitl/interlock.py` and not here (`0132` decision 7): the entry
# shape is the interlock's state, and a reader auditing the guard must not
# have to open a second file to see what it guards. The handlers stay here
# so the prefix's three paths are served from the one module the prefix
# pin's docstring names. ONE layer (`0132` decision 3), so the view is the
# list and nothing else -- no `effective`/`sources`/`saved` trio, because
# with one layer the three would be the same list.


def _sitl_view(saved: SitlConfigFile) -> SitlConfigView:
    """The response, built from the saved file and nothing else."""
    return SitlConfigView(targets=saved.targets)


@router.get("/config/sitl", response_model=SitlConfigView)
async def read_sitl_targets() -> SitlConfigView:
    """The registered simulation targets, read fresh on every request.

    The file is read per request and never at import, exactly as
    `GET /config/llm`'s is and for the reason `0029` decision 4 gives; a
    corrupt file reads as the empty list, which is the same answer the
    guard gives a write against it (`0132` decision 3).
    """
    return _sitl_view(read_sitl_config())


@router.post("/config/sitl", response_model=SitlConfigView)
async def update_sitl_targets(request: SitlConfigRequest) -> SitlConfigView:
    """Replace the registered simulation targets whole, and answer with the list now on disk.

    Replaced whole (`0132` decision 1): there is no add-one or remove-one
    operation, so removing a target is posting the list without it, and an
    empty list is a valid body that denies everything. The response is
    RE-READ from the file rather than echoed back, following `POST
    /config/llm`: what the guard will consult on the next write is the file,
    and the caller has to be shown that in the same round trip.
    """
    write_sitl_config(SitlConfigFile.model_validate(request.model_dump()))
    return _sitl_view(read_sitl_config())


# --- The telemetry-log folders (`P16-H`, `0149` D1, `0150` D1) ----------------
#
# Two THIN handlers on the siblings' exact form, and a FOURTH path under this
# prefix. `0081` decision 4's *"minimally"* is a bound rather than a style note,
# so a path here needs a record to authorise it: `0149` decision 1 is that
# record, and `test_the_only_config_path_is_the_one_the_record_authorises` moves
# from three to four in the same change.
#
# **It is a separate path from `/config/sitl` deliberately, and that is the
# safety property rather than a filing preference** (`0149` decision 1).
# `sitl-config.json` holds the allowlist of PLCs this product may WRITE to, and
# `POST /config/sitl` replaces that list WHOLE. Folding the log folders in as a
# field would mean an engineer editing where fault logs are read from posts a
# body that also decides which controllers may be written to -- and the
# interlock is the first surface `run-block` section 5 names. The two stay
# apart, and `backend/app/sitl/interlock.py` is `forbidden` to this block.
#
# The models live in `backend/app/sitl/replay_store.py` and not here, on `0132`
# decision 7's precedent: the entry shape is the importer's own state, and a
# reader auditing the guard must not have to open a second file to see what it
# guards. ONE layer, so the view is the list and nothing else -- no
# `effective`/`sources`/`saved` trio, because with one layer the three would be
# the same list.


def _replay_view(saved: ReplayConfigFile) -> ReplayConfigView:
    """The response, built from the saved file and nothing else."""
    return ReplayConfigView(roots=saved.roots)


@router.get("/config/replay", response_model=ReplayConfigView)
async def read_replay_roots() -> ReplayConfigView:
    """The registered telemetry-log folders, read fresh on every request.

    The file is read per request and never at import, exactly as
    `GET /config/sitl`'s is and for the reason `0029` decision 4 gives; a
    corrupt file reads as the empty list, which is the same answer the guard
    gives an import against it -- refuse (`0149` decision 1).
    """
    return _replay_view(read_replay_config())


@router.post("/config/replay", response_model=ReplayConfigView)
async def update_replay_roots(request: ReplayConfigRequest) -> ReplayConfigView:
    """Replace the registered telemetry-log folders whole, and answer with the list now on disk.

    Replaced whole on `POST /config/sitl`'s precedent: there is no add-one or
    remove-one operation, so removing a folder is posting the list without it,
    and an empty list is a valid body that denies every import.

    **Registering a folder IS the decision** (`0149` decision 1, in `0132`
    decision 2's words). An engineer who deliberately names a folder of fault
    logs has made it; this route does not second-guess which folder, does not
    check what is in one, and the product never goes looking on its own. A path
    that does not resolve or does not name a directory is not refused here
    either -- a folder can be on a share that is offline at the moment it is
    registered, and refusing the whole list over one such entry would deny the
    folders that are present. `replay.registered_roots` skips it at import time
    instead, which is the fail-closed direction: it can only ever narrow what is
    allowed.

    The response is RE-READ from the file rather than echoed back, following
    `POST /config/sitl`: what the guard will consult on the next import is the
    file, and the caller has to be shown that in the same round trip.
    """
    write_replay_config(ReplayConfigFile.model_validate(request.model_dump()))
    return _replay_view(read_replay_config())


# --- The RAG embedding endpoint (`P17-A`, `0177` decisions 2 to 5) ------------
#
# A FIFTH path under the prefix, on `/config/llm`'s three-part form (`0175`
# decision 5's "the same shape" as `P17-A`'s brief read it, put to the operator
# on those words). The wire models live HERE and the file model, the resolver
# and the default-address map live in `config_store.py` -- `0090`/`0111`'s
# layout, not `0132` decision 7's, because the endpoint settings are nobody's
# safety state and no consuming component exists yet to hold them; `P17-K`
# (lane L1) imports the resolver from the store without reaching into
# `routes/`. This block declares the settings and nothing that reads them: no
# embedding client, no chunker, no index, no rebuild action (`0177` decisions
# 2 and 3).

#: The three answers `sources` can carry here (`0177` decision 5). Two layers
#: -- the saved file, then a published address for `endpoint` alone -- so no
#: value can ever be `environment`: no `AUTOMATIONAI_RAG*` variable exists and
#: none is added (`0111` decision 2's reasoning). `unset` is real here where
#: `VerificationSource` could drop it: `provider`, `model` and
#: `credential_name` have no constant, and `endpoint` has one for two
#: providers only. ONE literal shared across the four fields rather than one
#: per field, `0090` decision 3's own form.
RagConfigSource = Literal["saved", "default", "unset"]

#: The four embedding providers (`0177` decision 4), constrained on the SAVED
#: layer only, as `ProviderKind` is: a typo is a 422 at the moment it is made.
#: Written out because a `Literal` needs literal members; pinned against
#: `config_store.RAG_PROVIDERS` by `test_rag_config_route.py` so the two
#: cannot drift.
RagProviderKind = Literal[
    "openai_compatible",
    "litellm",
    "openrouter",
    "voyage",
    "ollama",
    "openai",
    "gemini",
]


# NOTE: this class's docstring is wire-visible -- it is copied verbatim into
# `contracts/schemas/RagConfigRequest.schema.json` when that file is
# regenerated from the model, so it describes the contract and not the
# reasoning. The reasoning is `0177` decision 2 on `0090` decision 2's form:
# every field is optional and nullable because the resource is replaced whole,
# and "nothing saved for this value" is a real and reachable state. `endpoint`
# is not URL-validated, on `LlmConfigRequest.endpoint`'s precedent: a wrong
# address surfaces at first use in the consumer, as a wrong credential name
# does today. There is no credential *value* field and there never will be one
# under this record (`0029` decision 1, `0090` decision 5).
class RagConfigRequest(BaseModel):
    """The body of `POST /config/rag`. Replaces the saved embedding-endpoint settings whole."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Which embedding API to speak. Null means "saved nothing".
    provider: RagProviderKind | None = None

    #: Base URL of the embedding endpoint. Blank with OpenRouter or Voyage AI
    #: chosen means the published address is used.
    endpoint: str | None = None

    #: The embedding model name passed to the endpoint.
    model: str | None = None

    #: The NAME of an entry in the credential store -- never a key value.
    credential_name: str | None = None

    @field_validator("provider", "endpoint", "model", "credential_name", mode="before")
    @classmethod
    def _blank_means_absent(cls, value: object) -> object:
        """An empty or whitespace-only string clears the value.

        A form posts `""` for a field the user emptied, and that means "stop
        saving this", not "save the empty string" -- `LlmConfigRequest`'s
        rule, for its reason.
        """
        if isinstance(value, str) and not value.strip():
            return None
        return value.strip() if isinstance(value, str) else value


class RagConfigValues(BaseModel):
    """The four embedding-endpoint values, all nullable."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    provider: str | None = None
    endpoint: str | None = None
    model: str | None = None
    credential_name: str | None = None


class RagConfigSources(BaseModel):
    """Which layer each value in force came from."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    provider: RagConfigSource
    endpoint: RagConfigSource
    model: RagConfigSource
    credential_name: RagConfigSource


# NOTE: wire-visible docstring, as above. The reasoning is `0177` decision 5
# on `0090` decision 3's form: the page needs all three parts. `saved`
# populates the form, `effective` says what a reader would use right now, and
# `sources` is what tells someone who left the address blank that the
# published one is in force -- without it a blank field and a working search
# would have nothing anywhere saying why. One nullable value class for both
# `effective` and `saved`, `LlmConfigView`'s form and not
# `VerificationConfigView`'s: three of the four values have no constant, so a
# null `effective` is a real, reachable state.
class RagConfigView(BaseModel):
    """The embedding-endpoint settings in force, what is saved, and which layer won."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: What a reader would use right now.
    effective: RagConfigValues

    #: Where each effective value came from.
    sources: RagConfigSources

    #: What is actually in the saved file, which may be entirely empty.
    saved: RagConfigValues


def _rag_view(settings: ResolvedRagSettings, saved: RagConfigFile) -> RagConfigView:
    """Assemble the response from the resolved settings and the saved file."""
    return RagConfigView(
        effective=RagConfigValues(
            provider=settings.provider,
            endpoint=settings.endpoint,
            model=settings.model,
            credential_name=settings.credential_name,
        ),
        sources=RagConfigSources.model_validate(settings.sources),
        saved=RagConfigValues.model_validate(saved.model_dump()),
    )


@router.get("/config/rag", response_model=RagConfigView)
async def read_rag_settings() -> RagConfigView:
    """The embedding-endpoint settings in force, and where each value came from.

    Reads no credential and reports on none. Resolution happens per request
    and never at import, exactly as `GET /config/llm`'s does and for the
    reason `0029` decision 4 gives.
    """
    return _rag_view(resolve_rag_settings(), read_rag_config())


@router.post("/config/rag", response_model=RagConfigView)
async def update_rag_settings(request: RagConfigRequest) -> RagConfigView:
    """Replace the saved embedding-endpoint settings, and answer with what is now in force.

    The response is re-resolved rather than echoed back, following
    `POST /config/llm`: clearing the address with OpenRouter or Voyage AI
    chosen has to be visible as the published address coming into force in
    the same round trip, or the page would have to know that address to say
    so.
    """
    saved = write_rag_config(RagConfigFile.model_validate(request.model_dump()))
    return _rag_view(resolve_rag_settings(), saved)


# --- The MySQL connections (`P17-A`, `0177` decisions 6 and 7) ----------------
#
# Two THIN handlers on `/config/sitl`'s exact form, and a SIXTH path under
# the prefix. ONE layer (`0177` determination 4, on `0132` decision 3's
# reasoning): no environment variable and no documented constant -- 3306 is a
# form prefill for `P17-E`'s page, never a contract default -- so the view is
# the list and nothing else, with no `effective`/`sources`/`saved` trio. The
# entry shape and the shared uniqueness check live in `config_store.py`
# beside the file model, because the file model must run the same check the
# request does (`0177` determination 5); the two wire models live HERE, on
# `0090`/`0111`'s layout, because the entry is nobody's safety state and
# `0132` decision 7's departure does not apply. This block declares the
# connections and nothing that opens one: no MySQL client, no introspection,
# no read-only session enforcement (`P17-E`), and no page control (`0177`
# decision 8).


# NOTE: wire-visible docstring, as above. The reasoning is `0177` decision 7:
# `POST` replaces the list whole -- there is no add-one or remove-one
# operation, because either would be a second path or a verb the envelope has
# never carried. Removing a connection is posting the list without it. An
# empty list is a valid body and is the state on a fresh install. Which
# connection a project introspects is `P17-E`'s to design.
class MysqlConfigRequest(MysqlConnectionList):
    """The body of `POST /config/mysql`. Replaces the named MySQL connections whole."""

    model_config = ConfigDict(extra="forbid", frozen=True)


# NOTE: wire-visible docstring, as above. The reasoning is `0177`
# determination 4: with ONE layer there is no `effective`/`sources`/`saved`
# trio, because the three would be the same list and declaring three copies
# would be the untruth `0090` decision 3 refused in the other direction. The
# view stays a separate model from the request because it is the one that may
# grow -- `sources` if a layer is ever added, a reachability field from a
# later pre-flight -- and a request must not grow with it (`0132` decision 6).
class MysqlConfigView(MysqlConnectionList):
    """The named MySQL connections: the 200 of both `GET` and `POST /config/mysql`."""

    model_config = ConfigDict(extra="forbid", frozen=True)


def _mysql_view(saved: MysqlConfigFile) -> MysqlConfigView:
    """The response, built from the saved file and nothing else."""
    return MysqlConfigView(connections=saved.connections)


@router.get("/config/mysql", response_model=MysqlConfigView)
async def read_mysql_connections() -> MysqlConfigView:
    """The named MySQL connections, read fresh on every request.

    The file is read per request and never at import, exactly as
    `GET /config/sitl`'s is and for the reason `0029` decision 4 gives; a
    corrupt or duplicate-bearing file reads as the empty list.
    """
    return _mysql_view(read_mysql_config())


@router.post("/config/mysql", response_model=MysqlConfigView)
async def update_mysql_connections(request: MysqlConfigRequest) -> MysqlConfigView:
    """Replace the named MySQL connections whole, and answer with the list now on disk.

    Replaced whole on `POST /config/sitl`'s precedent: there is no add-one or
    remove-one operation, so removing a connection is posting the list
    without it, and an empty list is a valid body. The response is RE-READ
    from the file rather than echoed back, following `POST /config/sitl`:
    what `P17-E`'s introspection will consult is the file, and the caller has
    to be shown that in the same round trip.
    """
    write_mysql_config(MysqlConfigFile.model_validate(request.model_dump()))
    return _mysql_view(read_mysql_config())


# --- The rule-library selection (`P17-B`, `0178` Q3, Q4 and Q7) ---------------
#
# A SEVENTH path under the prefix, `/config/llm`'s three-part form plus the
# listing: `library` is every rule page under `backend/prompts/rules/`,
# summarised; `effective`, `sources` and `saved` are the selection in force,
# where each slot came from, and what the file holds (`0178` Q4, on `0090`
# decision 3's form). Two layers (`0178` determination 4): the saved file,
# then the shipped default per language in `rule_library.DEFAULT_RULE_SETS`.
# The selection shape and the library check live in `config_store.py` beside
# the file model, because the file model must run the same check the request
# does (`0178` determination 5, `MysqlConnection`'s precedent); the summary,
# the sources, the request and the view live HERE, on `0090`/`0111`'s layout,
# because the selection is nobody's safety state. This block declares the
# selection and nothing that reads it (`0178` Q7): no parser, no prompt, no
# adapter consumes it before `P17-D` to `P17-G`, each the first reader of its
# own page -- and no page control (Q9), no write path under the library and
# no request field that could carry page text (`0034` decision 4).

#: The three answers `sources` can carry per slot (`0178` determination 9).
#: ONE literal shared across the five slots, `0090` decision 3's form; no
#: `environment` member, because no `AUTOMATIONAI_RULES*` variable exists.
RulesConfigSource = Literal["saved", "default", "unset"]

#: The five language tokens a rule page may carry (`0178` determination 3),
#: written out because a `Literal` needs literal members; pinned against
#: `rule_library.RULE_LANGUAGES` by `test_rules_config_route.py` so the two
#: cannot drift.
RuleLanguage = Literal["st", "quickscript", "sql", "cpp", "csharp"]


# NOTE: wire-visible docstring -- this model is a `$defs` entry of
# `RulesConfigView.schema.json`, so it describes the contract and not the
# reasoning. The reasoning is `0178` Q4 and Q5: the listing shows each page's
# five header fields and nothing else -- the body is NOT served, because
# nothing needs it and serving it widens the surface -- and the version is
# shown so that a later update mechanism has a number to compare (`0034`'s
# hardest open item, still open). The two patterns are the seam's own bare
# id shape.
class RuleSetSummary(BaseModel):
    """One rule page in the library: its id, version, language, vendor and title. The page's body is not served."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The page id, which is also its filename under the library folder.
    id: str = Field(pattern=r"^[a-z][a-z0-9_]*$")

    #: The page's version stamp, a positive integer.
    version: int = Field(ge=1)

    #: The language the page describes, one of the five tokens.
    language: RuleLanguage

    #: The vendor the page describes.
    vendor: str = Field(pattern=r"^[a-z][a-z0-9_]*$")

    #: A one-line title.
    title: str = Field(min_length=1)


class RulesSelectionSources(BaseModel):
    """Which layer each language's effective page came from: saved, default or unset."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    st: RulesConfigSource
    quickscript: RulesConfigSource
    sql: RulesConfigSource
    cpp: RulesConfigSource
    csharp: RulesConfigSource


# NOTE: wire-visible docstring, as above. The reasoning is `0178` Q3 and Q4
# on `0090` decision 2's form: `POST` replaces the selection whole -- there
# is no set-one or clear-one operation, because either would be a second
# path or a verb the envelope has never carried. Clearing a language is
# posting the selection with that slot null or blank. The body carries ids
# and nothing else: no page text can arrive through this route (`0034`
# decision 4). An id the library does not hold, or a page for another
# language, is a `422` at the moment it is posted (determination 5).
class RulesConfigRequest(BaseModel):
    """The body of `POST /config/rules`. Replaces the saved rule-page selection whole."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The active page per language. Every non-null id must name a page in
    #: the library whose language is the slot's.
    selection: RulesSelection

    @model_validator(mode="after")
    def _selection_is_in_the_library(self) -> "RulesConfigRequest":
        require_selection_in_library(self.selection)
        return self


# NOTE: wire-visible docstring, as above. The reasoning is `0178` Q4 on
# `0090` decision 3's form, plus the listing: the page that will one day
# edit this needs the library to offer, the selection in force to show, the
# file's contents to populate the form, and `sources` to say that a slot
# left empty is running on the shipped default. The view stays a separate
# model from the request because it is the one that grows -- `library`
# already does -- and a request must not grow with it (`0132` decision 6).
# Q7's cost is stated in the docstring's last sentence rather than left to
# be discovered: nothing reads the selection yet.
class RulesConfigView(BaseModel):
    """The rule library and the active page per language: every page summarised, the selection in force, where each slot came from, and what is saved. Until a reader lands, changing the selection changes nothing an engineer can see."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Every page under the library folder, sorted by id.
    library: tuple[RuleSetSummary, ...]

    #: The page a reader would use right now, per language.
    effective: RulesSelection

    #: Where each effective slot came from.
    sources: RulesSelectionSources

    #: What is actually in the saved file, which may be entirely empty.
    saved: RulesSelection


def _rules_view(
    library: tuple[RuleSet, ...],
    resolved: ResolvedRulesSelection,
    saved: RulesConfigFile,
) -> RulesConfigView:
    """Assemble the response from the listing, the resolved selection and the file."""
    return RulesConfigView(
        library=tuple(
            RuleSetSummary.model_validate(
                {field: getattr(rule_set, field) for field in RULE_PAGE_FIELDS}
            )
            for rule_set in library
        ),
        effective=RulesSelection.model_validate(resolved.effective),
        sources=RulesSelectionSources.model_validate(resolved.sources),
        saved=saved.selection,
    )


@router.get("/config/rules", response_model=RulesConfigView)
async def read_rules_settings() -> RulesConfigView:
    """The rule library and the active page per language, and where each came from.

    The library is read from disk on every request, not cached, and a page
    that fails to load fails the request rather than being skipped (`0178`
    determination 6). Resolution happens per request and never at import,
    exactly as `GET /config/llm`'s does and for the reason `0029` decision 4
    gives.
    """
    return _rules_view(list_rule_sets(), resolve_rules_selection(), read_rules_config())


@router.post("/config/rules", response_model=RulesConfigView)
async def update_rules_selection(request: RulesConfigRequest) -> RulesConfigView:
    """Replace the saved rule-page selection whole, and answer with what is now in force.

    The response is re-resolved rather than echoed back, following
    `POST /config/llm`: clearing a slot has to be visible as the shipped
    default coming into force in the same round trip, or a page would have
    to know the default to say so.
    """
    saved = write_rules_config(RulesConfigFile.model_validate(request.model_dump()))
    return _rules_view(list_rule_sets(), resolve_rules_selection(), saved)


# --- Split RLM routing & Tier-3 Vision fallback (`/config/rlm`) ------------


class RlmConfigRequest(BaseModel):
    """The body of `POST /config/rlm`. Replaces saved Split RLM routing and vision fallback settings whole."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    sub_provider: ProviderKind | None = None
    sub_model: str | None = None
    sub_endpoint: str | None = None
    sub_credential_name: str | None = None
    vision_provider: ProviderKind | None = None
    vision_model: str | None = None
    vision_endpoint: str | None = None
    vision_credential_name: str | None = None
    max_depth: int | None = Field(default=None, ge=1, le=3)
    max_subcalls: int | None = Field(default=None, ge=1, le=12)

    @field_validator(
        "sub_provider",
        "sub_model",
        "sub_endpoint",
        "sub_credential_name",
        "vision_provider",
        "vision_model",
        "vision_endpoint",
        "vision_credential_name",
        mode="before",
    )
    @classmethod
    def _blank_means_absent(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value.strip() if isinstance(value, str) else value


class RlmConfigValues(BaseModel):
    """Effective or saved Split RLM routing values."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    sub_provider: str | None = None
    sub_model: str | None = None
    sub_endpoint: str | None = None
    sub_credential_name: str | None = None
    vision_provider: str | None = None
    vision_model: str | None = None
    vision_endpoint: str | None = None
    vision_credential_name: str | None = None
    max_depth: int | None = None
    max_subcalls: int | None = None


class RlmConfigSources(BaseModel):
    """Which layer each effective RLM routing setting came from."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    sub_provider: ConfigSource
    sub_model: ConfigSource
    sub_endpoint: ConfigSource
    sub_credential_name: ConfigSource
    vision_provider: ConfigSource
    vision_model: ConfigSource
    vision_endpoint: ConfigSource
    vision_credential_name: ConfigSource
    max_depth: ConfigSource
    max_subcalls: ConfigSource


class RlmConfigView(BaseModel):
    """Split RLM routing & Tier-3 Vision configuration in force, sources, and saved values."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    effective: RlmConfigValues
    sources: RlmConfigSources
    saved: RlmConfigValues


def _rlm_view(settings: ResolvedRlmSettings, saved: RlmConfigFile) -> RlmConfigView:
    return RlmConfigView(
        effective=RlmConfigValues(
            sub_provider=settings.sub_provider,
            sub_model=settings.sub_model,
            sub_endpoint=settings.sub_endpoint,
            sub_credential_name=settings.sub_credential_name,
            vision_provider=settings.vision_provider,
            vision_model=settings.vision_model,
            vision_endpoint=settings.vision_endpoint,
            vision_credential_name=settings.vision_credential_name,
            max_depth=settings.max_depth,
            max_subcalls=settings.max_subcalls,
        ),
        sources=RlmConfigSources.model_validate(settings.sources),
        saved=RlmConfigValues.model_validate(saved.model_dump()),
    )


@router.get("/config/rlm", response_model=RlmConfigView)
async def read_rlm_settings() -> RlmConfigView:
    """Return effective Split RLM routing and vision fallback settings."""
    return _rlm_view(resolve_rlm_settings(), read_rlm_config())


@router.post("/config/rlm", response_model=RlmConfigView)
async def update_rlm_settings(request: RlmConfigRequest) -> RlmConfigView:
    """Replace saved Split RLM routing and vision fallback settings whole."""
    saved = write_rlm_config(RlmConfigFile.model_validate(request.model_dump()))
    return _rlm_view(resolve_rlm_settings(), saved)
