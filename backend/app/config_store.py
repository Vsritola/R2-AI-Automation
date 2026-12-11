"""The persisted half of provider configuration (`0090` decision 4), and of
the two verification settings (`0109` decision 4).

`0032` decision 2 froze environment variables as the configuration mechanism
and explicitly rejected a settings endpoint for it. This module does not
overturn that: it adds a layer *beneath* the environment, never above it.
`0090` decision 3 fixes the provider precedence -- environment, then this
file, then a documented constant, resolved **per value** -- and
`routes/generate.py` is where the three layers meet. The verification pair has
**two** layers and not three (`0111` decision 2): the saved file, then the
documented constant, met in `routes/verify.py`.

**`0087` decision 7 is the bound this file is written to.** Fixed-key,
self-overwriting JSON files -- **two** of them since `P14-F2`. Each is
rewritten in place and never accumulates, so neither has anything to retain or
to clean up, and `0038` decision 4's deferred retention policy -- which covers
the three producers that *do* grow -- is untouched by them. Not one file per
job, per session or per project: if this store ever needs a file whose size
grows with use, or a file per anything, that is a fourth accumulating producer
and the block proposing it halts and takes its own record.

**The second file was proposed and recorded rather than added quietly.** This
docstring used to say that a store needing *more than one file* halts and
takes its own record; `0109` decision 4 **is** that record, accepted at
`P14-F`'s gate against two rejected alternatives, and `P14-F2` implements it.
So the sentence above is what the rule became, not a softening of it: what
`0087` decision 7 bounds is accumulation, and a second fixed name that is
replaced whole accumulates nothing. A **third** fixed-key file would want its
own record for the same reason this one did -- the question is always whether
the store has started to grow.

**The third file exists, by record, and lives beside its guard.** `0132`
decision 3 is the record the sentence above asked for: `sitl-config.json`,
the Production Safety Interlock's allowlist, replaced whole on every `POST
/config/sitl` through the same atomic write. It holds what an engineer typed,
entry by entry, and is bounded by that act, so the store has still not
started to grow. Its name constant, its reader and its writer are in
`backend/app/sitl/interlock.py` -- the way `0111` kept
`VERIFICATION_CONFIG_FILENAME` beside its readers -- and they reach the two
helpers below by their public names, which is why `read_stored` and
`write_stored` dropped their underscores at `P16-B`: the interlock is their
third caller, and a safety unit should not reach for another module's
private names. For that file the reader's every-failure-reads-as-empty rule
is not a forgiveness but default-deny, which is the reason `0132` reuses it.

**Two more fixed-key files, by record, and the question the sentence above
asks is answered for both.** `0177` decisions 2 and 5 add `rag-config.json`,
the embedding-endpoint settings `/config/rag` replaces whole, and `0177`
decisions 6 and 7 add `mysql-config.json`, the named MySQL connections
`/config/mysql` replaces whole. Each is a fixed name rewritten in place
through the one atomic write below, so neither accumulates: the RAG file
holds four values and the MySQL file holds what an engineer typed, connection
by connection, bounded by that act. The store has still not started to grow,
and the four `*_CONFIG_FILENAME` constants under `backend/app` become six.
The MySQL file's reader reuses the every-failure-reads-as-empty rule
unchanged, and its file model runs the same uniqueness check the request
does, so a duplicate that reaches the disk by any other route reads as the
empty list (`0132` decision 2's form). The RAG resolver lives HERE rather
than in a route module so that `P17-K` (lane L1) can import it without
reaching into `routes/`.

**A seventh fixed-key file, by record, and the question is answered for it
too.** `0178` (Q3, Q4) adds `rules-config.json`, the active rule page per
language that `/config/rules` replaces whole: five slots, each a page id or
nothing, rewritten in place through the one atomic write below. It holds
what an engineer chose, slot by slot, and is bounded by the five languages
the library knows, so the store has still not started to grow; the six
`*_CONFIG_FILENAME` constants under `backend/app` become seven. Its file
model runs the same check the request does -- every saved id names a page
in the library, for the slot's own language -- so a file naming a page the
library no longer holds reads as the EMPTY selection and the shipped default
applies: `read_stored`'s every-failure-reads-as-empty rule, fail-closed to
the default rather than to a page that is not there. The resolver lives HERE
so that a parser row (lane L2) can import it without reaching into
`routes/`; nothing reads it before those rows land (`0178` Q7).

**No credential value is persisted here** (`0029` decision 1, `0087`
decision 6, `0090` decision 5). `credential_name` is a plain string naming an
entry the DPAPI store may hold, exactly as `AUTOMATIONAI_LLM_CREDENTIAL`
already is. Nothing in this module reads, lists, resolves or reports on
`backend/app/llm/credentials.py`.
"""

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Final, TypeVar

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)

from backend.app.jobs import resolve_data_dir
from backend.app.rule_library import DEFAULT_RULE_SETS, RULE_LANGUAGES, list_rule_sets

#: The provider file. Fixed, so the store overwrites itself.
CONFIG_FILENAME = "llm-config.json"

#: The sibling the atomic write lands in before `os.replace` moves it into
#: place. Also fixed, and also self-overwriting, so a process killed between
#: the write and the replace leaves at most one stale sibling *per file*
#: rather than accumulating them -- which is what keeps `0087` decision 7's
#: bound true even in the failure case.
#:
#: `write_stored` derives this name from whichever file it is writing rather
#: than reading this constant, so the second file gets the identical treatment
#: without a second public constant. The name is kept because it is what
#: `test_config_route.py` asserts is *absent* after a completed write.
TEMP_FILENAME = CONFIG_FILENAME + ".tmp"

#: The verification file (`0109` decision 4). Fixed and self-overwriting on
#: exactly the same terms, and deliberately **not** folded into
#: `CONFIG_FILENAME`: `GET /config/llm` reports that file's whole `saved`
#: block, so two verification numbers would surface inside the provider
#: panel's saved view and the view would have to be narrowed to hide them --
#: more contract movement, not less.
VERIFICATION_CONFIG_FILENAME = "verification-config.json"

#: The RAG embedding-endpoint file (`0177` decision 2). Fixed and
#: self-overwriting on exactly the same terms as the provider file, and
#: deliberately NOT folded into `CONFIG_FILENAME` for the reason the constant
#: above gives: `GET /config/llm` reports its file's whole `saved` block, so
#: four embedding values would surface inside the provider panel's saved view.
RAG_CONFIG_FILENAME = "rag-config.json"

#: The MySQL connection list (`0177` decisions 6 and 7). Fixed and replaced
#: whole through the one atomic write below, so it accumulates nothing: the
#: list holds what an engineer typed, connection by connection, and is bounded
#: by that act -- `sitl-config.json`'s reasoning (`0132` decision 3).
MYSQL_CONFIG_FILENAME = "mysql-config.json"

#: The rule-library selection (`0178` Q3 and Q4): the active rule page per
#: language, five slots, replaced whole through the one atomic write below,
#: so it accumulates nothing -- bounded by the five languages the library
#: knows, `sitl-config.json`'s reasoning (`0132` decision 3).
RULES_CONFIG_FILENAME = "rules-config.json"
RLM_CONFIG_FILENAME = "rlm-config.json"

RLM_SUB_PROVIDER_ENV = "AUTOMATIONAI_RLM_SUB_PROVIDER"
RLM_SUB_MODEL_ENV = "AUTOMATIONAI_RLM_SUB_MODEL"
RLM_SUB_ENDPOINT_ENV = "AUTOMATIONAI_RLM_SUB_ENDPOINT"
RLM_SUB_CREDENTIAL_ENV = "AUTOMATIONAI_RLM_SUB_CREDENTIAL"
RLM_VISION_PROVIDER_ENV = "AUTOMATIONAI_RLM_VISION_PROVIDER"
RLM_VISION_MODEL_ENV = "AUTOMATIONAI_RLM_VISION_MODEL"
RLM_VISION_ENDPOINT_ENV = "AUTOMATIONAI_RLM_VISION_ENDPOINT"
RLM_VISION_CREDENTIAL_ENV = "AUTOMATIONAI_RLM_VISION_CREDENTIAL"
RLM_MAX_DEPTH_ENV = "AUTOMATIONAI_RLM_MAX_DEPTH"
RLM_MAX_SUBCALLS_ENV = "AUTOMATIONAI_RLM_MAX_SUBCALLS"

DEFAULT_RLM_MAX_DEPTH = 2
DEFAULT_RLM_MAX_SUBCALLS = 6

#: The embedding providers `/config/rag` accepts.
RAG_PROVIDER_OPENAI_COMPATIBLE = "openai_compatible"
RAG_PROVIDER_LITELLM = "litellm"
RAG_PROVIDER_OPENROUTER = "openrouter"
RAG_PROVIDER_VOYAGE = "voyage"
RAG_PROVIDER_OLLAMA = "ollama"
RAG_PROVIDER_OPENAI = "openai"
RAG_PROVIDER_GEMINI = "gemini"
RAG_PROVIDERS: Final = (
    RAG_PROVIDER_OPENAI_COMPATIBLE,
    RAG_PROVIDER_LITELLM,
    RAG_PROVIDER_OPENROUTER,
    RAG_PROVIDER_VOYAGE,
    RAG_PROVIDER_OLLAMA,
    RAG_PROVIDER_OPENAI,
    RAG_PROVIDER_GEMINI,
)

#: Providers with a published base address.
RAG_DEFAULT_ENDPOINTS: Final[dict[str, str]] = {
    RAG_PROVIDER_OPENROUTER: "https://openrouter.ai/api/v1",
    RAG_PROVIDER_VOYAGE: "https://api.voyageai.com/v1",
    RAG_PROVIDER_OLLAMA: "http://127.0.0.1:11434/v1",
    RAG_PROVIDER_OPENAI: "https://api.openai.com/v1",
    RAG_PROVIDER_GEMINI: "https://generativelanguage.googleapis.com/v1beta",
}

#: The three answers a RAG value's source can carry (`0177` decision 5).
#: `routes/generate.py` spells the same strings for the provider settings;
#: they are repeated here rather than imported because this store sits below
#: the route modules and imports nothing from them.
RAG_SOURCE_SAVED = "saved"
RAG_SOURCE_DEFAULT = "default"
RAG_SOURCE_UNSET = "unset"


# NOTE: `extra="ignore"` here is deliberate and is the one place this module
# differs from `LlmConfigRequest`, which forbids extras (`0027` decision 3).
# The distinction is read versus write: an unknown key arriving over HTTP is a
# caller mistake and earns a 422, while an unknown key found *in the file* is
# most likely a newer build's key seen by an older one. Refusing the whole file
# over it would discard four good values to punish a fifth, and this store's
# only job is to answer "what did the user save". A round-trip drops the
# unknown key, which is correct for a resource that is replaced whole.
class LlmConfigFile(BaseModel):
    """The five values this product persists about its model provider."""

    model_config = ConfigDict(extra="ignore", frozen=True)

    provider: str | None = None
    model: str | None = None
    endpoint: str | None = None
    credential_name: str | None = None
    context_length: int | None = None


# The read-versus-write distinction above, carried forward verbatim by `0109`
# decision 4. Neither field carries `gt=0` *here*, and that mirrors
# `LlmConfigFile.context_length` rather than diverging from the request model
# by accident: the constraint belongs on the request, where a bad value is a
# caller mistake that earns a 422 at the moment it is made. A non-positive
# number that somehow reaches the file is ignored by the resolver and the
# documented constant wins, which is `_coerce_context_length`'s recorded
# precedent -- and it is strictly better than rejecting the whole file, which
# would throw away the *other*, good, value.
class VerificationConfigFile(BaseModel):
    """The two values this product persists about checking a change."""

    model_config = ConfigDict(extra="ignore", frozen=True)

    verification_timeout_seconds: int | None = None
    scan_time_ms: int | None = None


#: Read once and reused rather than rebuilt, since they hold nothing.
EMPTY_CONFIG = LlmConfigFile()
EMPTY_VERIFICATION_CONFIG = VerificationConfigFile()

_StoredT = TypeVar("_StoredT", bound=BaseModel)


def _stored_path(filename: str) -> Path:
    """Where one of this store's files lives.

    Resolved on every call rather than at import, for the same reason
    `resolve_provider()` is lazy (`0029` decision 4, `0032` decision 2):
    `conftest.py` sets `AUTOMATIONAI_DATA_DIR` at import time, so a path
    captured at module scope would be the wrong one under test and would be
    fixed to whatever the environment held when the process started.
    """
    return resolve_data_dir() / filename


def read_stored(filename: str, model: type[_StoredT], empty: _StoredT) -> _StoredT:
    """One saved file, or the empty value standing in for it.

    **Every failure reads as empty rather than raising**, and that is a
    decision rather than an oversight (`0090` decision 4): the file is absent
    on a fresh install, and a corrupt one should fall back to the documented
    constants rather than making a feature unreachable. That is the same
    forgiveness `_resolve_context_length` already extends to a malformed
    environment value, for the reason `resolve_total_budget` records.

    Nothing is deleted on a bad read -- the next write overwrites it.
    """
    path = _stored_path(filename)
    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, ValueError):
        return empty

    try:
        parsed = json.loads(raw)
    except ValueError:
        return empty

    if not isinstance(parsed, dict):
        return empty

    try:
        return model.model_validate(parsed)
    except ValidationError:
        return empty


def write_stored(filename: str, config: _StoredT) -> _StoredT:
    """Replace one saved file, atomically, and return what was written.

    The write goes to a sibling temporary file and is moved into place with
    `os.replace`, which is atomic on Windows and POSIX alike. A torn file would
    otherwise be read at generation or verification time, which is the worst
    possible moment for it.

    **One implementation, deliberately** (`P14-F2` D-1). Two copies of an
    atomic write -- the one operation whose entire purpose is crash-atomicity
    -- is precisely the drift a shared helper removes, and each file's
    identity stays in its own public function above it.

    The returned value is the argument, not a re-read: the caller asked for
    this to be stored, and a re-read here would only be able to report a
    different answer if something outside this process raced it.
    """
    path = _stored_path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.parent / (filename + ".tmp")

    temp_path.write_text(
        json.dumps(config.model_dump(), indent=2) + "\n", encoding="utf-8"
    )
    os.replace(temp_path, path)
    return config


def config_path() -> Path:
    """Where the saved provider configuration lives."""
    return _stored_path(CONFIG_FILENAME)


def read_config() -> LlmConfigFile:
    """The saved provider configuration, or an empty one."""
    return read_stored(CONFIG_FILENAME, LlmConfigFile, EMPTY_CONFIG)


def write_config(config: LlmConfigFile) -> LlmConfigFile:
    """Replace the saved provider configuration, atomically."""
    return write_stored(CONFIG_FILENAME, config)


def read_verification_config() -> VerificationConfigFile:
    """The saved verification settings, or an empty pair.

    Empty is the ordinary state, not a failure: nothing is saved on a fresh
    install and both values then resolve to the constants `P14-D` and `P14-E`
    measured.
    """
    return read_stored(
        VERIFICATION_CONFIG_FILENAME,
        VerificationConfigFile,
        EMPTY_VERIFICATION_CONFIG,
    )


def write_verification_config(config: VerificationConfigFile) -> VerificationConfigFile:
    """Replace the saved verification settings, atomically.

    Writes `VERIFICATION_CONFIG_FILENAME` and touches no other file, which is
    what keeps the two stores independent: saving a verification setting
    cannot disturb a byte of `llm-config.json`, and the reverse.
    """
    return write_stored(VERIFICATION_CONFIG_FILENAME, config)


# --- The RAG embedding endpoint (`P17-A`, `0177` decisions 2 to 5) ------------


# The read-versus-write distinction above, carried a fourth time. `provider`
# is a plain string HERE and a four-member `Literal` on the wire
# (`routes/config.py`'s `RagConfigRequest`), mirroring `LlmConfigFile.provider`
# against `LlmConfigRequest.provider`: the constraint belongs on the request,
# where a typo is a caller mistake that earns a 422 at the moment it is made.
# A provider name that somehow reaches the file is reported as `saved` by the
# resolver below and refused by the consumer at first use, exactly as an
# unknown saved LLM provider behaves today.
class RagConfigFile(BaseModel):
    """The four values this product persists about its embedding endpoint."""

    model_config = ConfigDict(extra="ignore", frozen=True)

    provider: str | None = None
    endpoint: str | None = None
    model: str | None = None
    credential_name: str | None = None


#: Read once and reused rather than rebuilt, since it holds nothing -- and
#: "nothing" is the whole default on a fresh install: search is inert until
#: an endpoint is configured (`0175` decision 5).
EMPTY_RAG_CONFIG = RagConfigFile()


def read_rag_config() -> RagConfigFile:
    """The saved embedding-endpoint settings, or an empty set of four.

    Empty is the ordinary state, not a failure: nothing is saved on a fresh
    install and every value then resolves as `unset`, except `endpoint` for
    the two providers with a published address.
    """
    return read_stored(RAG_CONFIG_FILENAME, RagConfigFile, EMPTY_RAG_CONFIG)


def write_rag_config(config: RagConfigFile) -> RagConfigFile:
    """Replace the saved embedding-endpoint settings, atomically.

    Writes `RAG_CONFIG_FILENAME` and touches no other file, which keeps the
    stores independent: saving an embedding setting cannot disturb a byte of
    `llm-config.json`, and the reverse.
    """
    return write_stored(RAG_CONFIG_FILENAME, config)


@dataclass(frozen=True)
class ResolvedRagSettings:
    """The four embedding-endpoint values in force, and where each one came from.

    `sources` is keyed by the field names above it, and every value is one of
    the three `RAG_SOURCE_*` constants. `GET /config/rag` serialises this;
    `P17-K`'s embedding client is its first reader outside that route.
    """

    provider: str | None
    endpoint: str | None
    model: str | None
    credential_name: str | None
    sources: dict[str, str]


def _saved_or_unset(saved: str | None) -> tuple[str | None, str]:
    """One string value from the saved layer, with its source."""
    from_file = (saved or "").strip()
    if from_file:
        return from_file, RAG_SOURCE_SAVED
    return None, RAG_SOURCE_UNSET


def resolve_rag_settings() -> ResolvedRagSettings:
    """The embedding-endpoint settings in force, layer by layer (`0177` decision 5).

    Two layers and no environment variable: the saved file, then -- for
    `endpoint` alone, and only when the provider is one of the two with a
    published address -- a documented constant. `provider`, `model` and
    `credential_name` have no default, so search stays inert until each is
    configured (`0175` decision 5). A saved endpoint always wins over the
    published one.

    The saved file is read HERE and never at import (`0029` decision 4,
    `0032` decision 2), for the reason `resolve_llm_settings` gives. No
    credential is read, resolved or reported on: `credential_name` is a name
    and nothing else (`0029` decision 1, `0090` decision 5).
    """
    saved = read_rag_config()

    provider, provider_source = _saved_or_unset(saved.provider)
    endpoint, endpoint_source = _saved_or_unset(saved.endpoint)
    model, model_source = _saved_or_unset(saved.model)
    credential_name, credential_source = _saved_or_unset(saved.credential_name)

    default_endpoint = (
        RAG_DEFAULT_ENDPOINTS.get(provider) if provider is not None else None
    )
    if endpoint is None and default_endpoint is not None:
        endpoint, endpoint_source = default_endpoint, RAG_SOURCE_DEFAULT

    return ResolvedRagSettings(
        provider=provider,
        endpoint=endpoint,
        model=model,
        credential_name=credential_name,
        sources={
            "provider": provider_source,
            "endpoint": endpoint_source,
            "model": model_source,
            "credential_name": credential_source,
        },
    )


# --- The MySQL connections (`P17-A`, `0177` decisions 6 and 7) ----------------


# NOTE: wire-visible docstring -- this model is the `$defs` entry of both
# `MysqlConfigRequest.schema.json` and `MysqlConfigView.schema.json`, so the
# docstring describes the contract and not the reasoning. The reasoning is
# `0177` decision 7 and its determinations 5 and 6: every field is required
# and none is defaulted (`0132` decision 2's form -- 3306 is a form prefill for
# `P17-E`'s page, never a contract default); `port` is strict so a numeric
# string is a 422 rather than a silent coercion; the length limits are MySQL's
# own (64 for a database name, 32 for a user name) and DNS's (253 for a host),
# and NONE of the three carries a character pattern, because MySQL permits
# quoted identifiers wider than any pattern this row could justify -- `P17-E`
# parameterises and never interpolates. `credential_name` is the NAME of a
# DPAPI store entry and never a value (`0029` decision 1, `0090` decision 5):
# there is no password field and there never will be one under this record.
# The surface carries connection details and that name only -- no mode, no
# write flag, no DDL or DML switch -- so "read-only by construction" holds
# here by what the shape leaves out; enforcing a read-only session is
# `P17-E`'s (`0177` determination 7).
class MysqlConnection(BaseModel):
    """One named MySQL connection: where it is, which database, which account, and the NAME of the credential that opens it."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The name `P17-E`'s introspection selects a connection by.
    name: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")

    #: A host name or an IP literal. Required; there is no default.
    host: str = Field(
        min_length=1,
        max_length=253,
        description=(
            "a host name or an IP literal, with no scheme, no port suffix and no "
            "whitespace"
        ),
    )

    #: The TCP port. Required; there is no default; a JSON integer only.
    port: int = Field(ge=1, le=65535, strict=True)

    #: The database to introspect. MySQL's own identifier limit is 64.
    database: str = Field(min_length=1, max_length=64)

    #: The account to connect as. MySQL's own user-name limit is 32.
    user: str = Field(min_length=1, max_length=32)

    #: The NAME of an entry in the credential store -- never a password.
    credential_name: str = Field(min_length=1)

    @field_validator("host")
    @classmethod
    def _no_whitespace(cls, value: str) -> str:
        """A host carries no whitespace anywhere: leading, trailing or inside."""
        if any(character.isspace() for character in value):
            raise ValueError(
                "a host is a host name or an IP literal and carries no whitespace"
            )
        return value


def _require_unique_connections(connections: tuple[MysqlConnection, ...]) -> None:
    """Within one list, `name` is unique and `(host, port, database)` is unique.

    Comparison is exact (`0132` decision 2's form, `0177` determination 5). A
    duplicate of either is a validation failure at the moment it is posted (a
    `422`, never a silent overwrite), and -- because the file model runs the
    same check -- a duplicate that reached the disk by any other route is a
    validation failure on read, which the fail-closed reader turns into the
    empty list. So a duplicated name on disk is not first-wins and not
    last-wins: it is "no connection is registered".
    """
    names = [connection.name for connection in connections]
    duplicate_names = sorted({name for name in names if names.count(name) > 1})
    if duplicate_names:
        raise ValueError(f"duplicate connection name(s): {duplicate_names}")

    addresses = [(c.host, c.port, c.database) for c in connections]
    duplicate_addresses = sorted({a for a in addresses if addresses.count(a) > 1})
    if duplicate_addresses:
        raise ValueError(
            "duplicate connection address(es) (host, port, database): "
            f"{duplicate_addresses}"
        )


# ONE uniqueness validator, shared by the file model below and the two wire
# models in `routes/config.py` through this base rather than copied into each:
# the request and the file MUST agree on what a duplicate is, or a list the
# route refuses could be accepted from the disk (`interlock.py`'s `_TargetList`,
# for its reason). Public because the route module subclasses it -- a module
# reaching for another's private name is the smell `0132` decision 3 named.
# Not itself on the wire: each subclass carries its own docstring, which is
# what the generated schemas copy.
class MysqlConnectionList(BaseModel):
    model_config = ConfigDict(frozen=True)

    connections: tuple[MysqlConnection, ...]

    @model_validator(mode="after")
    def _connections_are_unique(self) -> "MysqlConnectionList":
        _require_unique_connections(self.connections)
        return self


# `extra="ignore"` at the TOP level only -- `0090` decision 4's read-versus-
# write distinction, carried forward again: an unknown key found in the file
# is most likely a newer build's key seen by an older one. An unknown key
# INSIDE an entry is still refused by `MysqlConnection`'s `extra="forbid"`,
# because an entry the file cannot parse whole is an entry no reader should
# honour; the fail-closed reader then returns the empty list. `connections`
# defaults to the empty tuple here and nowhere else: the file may be absent,
# and absent is the empty list.
class MysqlConfigFile(MysqlConnectionList):
    """What `mysql-config.json` holds: the named MySQL connections, or none."""

    model_config = ConfigDict(extra="ignore", frozen=True)

    connections: tuple[MysqlConnection, ...] = ()


#: Read once and reused rather than rebuilt, since it holds nothing -- and
#: "nothing" is the whole default: an absent or unreadable file IS this value.
EMPTY_MYSQL_CONFIG = MysqlConfigFile()


def read_mysql_config() -> MysqlConfigFile:
    """The named MySQL connections, or the empty list.

    Empty is the ordinary state on a fresh install and the fail-closed answer
    on every bad read -- an absent file, unreadable bytes, malformed JSON, a
    non-object, an entry the model refuses, or a duplicate name or address.
    Nothing is deleted on a bad read; the next `POST` overwrites it.
    """
    return read_stored(MYSQL_CONFIG_FILENAME, MysqlConfigFile, EMPTY_MYSQL_CONFIG)


def write_mysql_config(config: MysqlConfigFile) -> MysqlConfigFile:
    """Replace the named MySQL connections, atomically.

    Writes `MYSQL_CONFIG_FILENAME` and touches no other file, which keeps the
    stores independent: saving a connection cannot disturb a byte of any
    sibling file, and the reverse.
    """
    return write_stored(MYSQL_CONFIG_FILENAME, config)


# --- The rule-library selection (`P17-B`, `0178` Q3, Q4, determinations 4, 5) --


#: The three answers `sources` can carry for a slot (`0178` determination
#: 9, `0090` decision 3's and `0177` determination 1's form): the saved
#: file, the shipped default in `DEFAULT_RULE_SETS`, or nothing. No
#: `environment` member -- no `AUTOMATIONAI_RULES*` variable exists and none
#: is added.
RULES_SOURCE_SAVED = "saved"
RULES_SOURCE_DEFAULT = "default"
RULES_SOURCE_UNSET = "unset"


# NOTE: wire-visible docstring -- this model is a `$defs` entry of both
# `RulesConfigRequest.schema.json` and `RulesConfigView.schema.json`, so the
# docstring describes the contract and not the reasoning. The reasoning is
# `0178` Q3: one active page per language, so the selection is a five-slot
# table keyed by the five language tokens `rule_library.RULE_LANGUAGES`
# (pinned equal to these field names by `test_rules_config_route.py`), each
# slot a page id or null. Blank or whitespace clears a slot, on
# `LlmConfigRequest`'s rule and for its reason: a form posts `""` for a
# field the user emptied. It lives HERE beside the file model, on
# `MysqlConnection`'s precedent, because the file model and the request must
# run the same library check (`require_selection_in_library` below) and one
# shape shared by both is what keeps them from drifting. Whether an id is IN
# the library is deliberately not this model's check: the view carries a
# selection too, and the view must not re-read the library to say what it
# already read.
class RulesSelection(BaseModel):
    """The active rule page per language: each of the five languages names a page id, or null for no selection."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    st: str | None = None
    quickscript: str | None = None
    sql: str | None = None
    cpp: str | None = None
    csharp: str | None = None

    @field_validator("st", "quickscript", "sql", "cpp", "csharp", mode="before")
    @classmethod
    def _blank_means_absent(cls, value: object) -> object:
        """An empty or whitespace-only string clears the slot."""
        if isinstance(value, str) and not value.strip():
            return None
        return value.strip() if isinstance(value, str) else value

    def by_language(self) -> dict[str, str | None]:
        """The five slots as a dict keyed by language token, in library order."""
        return {language: getattr(self, language) for language in RULE_LANGUAGES}


def require_selection_in_library(selection: RulesSelection) -> None:
    """Every non-null slot names a page in the library, for the slot's own language.

    `0178` determination 5, on `0132` decision 2's form: the request runs
    this so a page that is not there, or a page for another language, is a
    `422` at the moment it is posted; the file model runs the SAME function
    so a saved file that fails it reads as the empty selection and the
    shipped default applies. Public because the route module calls it -- a
    module reaching for another's private name is the smell `0132`
    decision 3 named. The library is read from disk only when a slot is
    set: an empty selection is valid without a read, which is what keeps
    the module-level empty value below free of any import-time I/O.

    Raises:
        ValueError: a slot names an id the library does not hold, or a page
            whose `language` is not the slot's.
    """
    slots = selection.by_language()
    if all(rule_id is None for rule_id in slots.values()):
        return
    library = {rule_set.id: rule_set for rule_set in list_rule_sets()}
    for language, rule_id in slots.items():
        if rule_id is None:
            continue
        page = library.get(rule_id)
        if page is None:
            raise ValueError(
                f"{language}: no rule page with id {rule_id!r} is in the library"
            )
        if page.language != language:
            raise ValueError(
                f"{language}: rule page {rule_id!r} is for language "
                f"{page.language!r}, not {language!r}"
            )


# `extra="ignore"` at the TOP level only -- `0090` decision 4's read-versus-
# write distinction, carried forward once more: an unknown top-level key in
# the file is most likely a newer build's key seen by an older one. An
# unknown key INSIDE `selection` is still refused by `RulesSelection`'s
# `extra="forbid"`, and a slot naming a page the library does not hold is
# refused by the validator, because a selection the file cannot honour whole
# is a selection no reader should honour in part; the fail-closed reader then
# returns the empty selection and the shipped defaults apply. `selection`
# defaults to the empty table here and nowhere else: the file may be absent,
# and absent is "nothing chosen".
class RulesConfigFile(BaseModel):
    """What `rules-config.json` holds: the active rule page per language, or nothing."""

    model_config = ConfigDict(extra="ignore", frozen=True)

    selection: RulesSelection = RulesSelection()

    @model_validator(mode="after")
    def _selection_is_in_the_library(self) -> "RulesConfigFile":
        require_selection_in_library(self.selection)
        return self


#: Read once and reused rather than rebuilt, since it holds nothing -- and
#: "nothing" is the whole default: an absent or unreadable file IS this
#: value, and every language then resolves to its shipped default or `unset`.
EMPTY_RULES_CONFIG = RulesConfigFile()


def read_rules_config() -> RulesConfigFile:
    """The saved rule-page selection, or the empty one.

    Empty is the ordinary state on a fresh install and the fail-closed answer
    on every bad read -- an absent file, unreadable bytes, malformed JSON, a
    non-object, an unknown key inside the selection, a slot naming a page the
    library does not hold, or a page for another language. Nothing is
    deleted on a bad read; the next `POST` overwrites it.
    """
    return read_stored(RULES_CONFIG_FILENAME, RulesConfigFile, EMPTY_RULES_CONFIG)


def write_rules_config(config: RulesConfigFile) -> RulesConfigFile:
    """Replace the saved rule-page selection, atomically.

    Writes `RULES_CONFIG_FILENAME` and touches no other file, which keeps the
    stores independent: saving a selection cannot disturb a byte of any
    sibling file, and the reverse.
    """
    return write_stored(RULES_CONFIG_FILENAME, config)


@dataclass(frozen=True)
class ResolvedRulesSelection:
    """The page in force per language, and where each one came from.

    Both dicts are keyed by the five language tokens in `RULE_LANGUAGES`
    order; every `sources` value is one of the three `RULES_SOURCE_*`
    constants. `GET /config/rules` serialises this; the parser rows are its
    first readers outside that route (`0178` Q7).
    """

    effective: dict[str, str | None]
    sources: dict[str, str]


def resolve_rules_selection() -> ResolvedRulesSelection:
    """The active rule page per language, layer by layer (`0178` determination 4).

    Two layers and no environment variable: the saved file, then the shipped
    default in `DEFAULT_RULE_SETS` for the languages that have one. A saved
    id always wins over the default; a language with neither is `unset`
    until its parser row adds a page and a default in the same change.

    The saved file is read HERE and never at import (`0029` decision 4,
    `0032` decision 2), for the reason `resolve_llm_settings` gives, and it
    has already passed the library check on the way in, so every saved id
    reported here names a page that is there.
    """
    saved = read_rules_config().selection.by_language()
    effective: dict[str, str | None] = {}
    sources: dict[str, str] = {}
    for language in RULE_LANGUAGES:
        from_file = saved[language]
        default = DEFAULT_RULE_SETS.get(language)
        if from_file is not None:
            effective[language], sources[language] = from_file, RULES_SOURCE_SAVED
        elif default is not None:
            effective[language], sources[language] = default, RULES_SOURCE_DEFAULT
        else:
            effective[language], sources[language] = None, RULES_SOURCE_UNSET
    return ResolvedRulesSelection(effective=effective, sources=sources)


# --- Split RLM routing & Tier-3 Vision defaults (`rlm-config.json`) --------


class RlmConfigFile(BaseModel):
    """Persisted Split RLM sub-reader and Tier-3 PDF vision model configuration."""

    model_config = ConfigDict(extra="ignore", frozen=True)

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


EMPTY_RLM_CONFIG = RlmConfigFile()


def read_rlm_config() -> RlmConfigFile:
    """The saved Split RLM routing config, or empty on absent/corrupt disk state."""
    return read_stored(RLM_CONFIG_FILENAME, RlmConfigFile, EMPTY_RLM_CONFIG)


def write_rlm_config(config: RlmConfigFile) -> RlmConfigFile:
    """Replace the saved Split RLM routing config atomically."""
    return write_stored(RLM_CONFIG_FILENAME, config)


@dataclass(frozen=True)
class ResolvedRlmSettings:
    """Effective Split RLM routing + Vision fallback settings and layer sources."""

    sub_provider: str | None
    sub_model: str | None
    sub_endpoint: str | None
    sub_credential_name: str | None
    vision_provider: str | None
    vision_model: str | None
    vision_endpoint: str | None
    vision_credential_name: str | None
    max_depth: int
    max_subcalls: int
    sources: dict[str, str]


def _resolve_optional_env_then_saved(
    env_name: str,
    saved_val: str | None,
) -> tuple[str | None, str]:
    env_raw = os.environ.get(env_name)
    if env_raw is not None and env_raw.strip():
        return env_raw.strip(), "environment"
    if saved_val is not None and saved_val.strip():
        return saved_val.strip(), "saved"
    return None, "unset"


def _resolve_bounded_int(
    env_name: str,
    saved_val: int | None,
    default: int,
    *,
    minimum: int,
    maximum: int,
) -> tuple[int, str]:
    env_raw = os.environ.get(env_name)
    if env_raw is not None and env_raw.strip():
        try:
            parsed = int(env_raw.strip())
            if minimum <= parsed <= maximum:
                return parsed, "environment"
        except ValueError:
            pass
    if saved_val is not None and minimum <= saved_val <= maximum:
        return saved_val, "saved"
    return default, "default"


def resolve_rlm_settings() -> ResolvedRlmSettings:
    """Resolve Split RLM routing + Vision fallback settings per request."""
    saved = read_rlm_config()
    sub_provider, s_sub_p = _resolve_optional_env_then_saved(
        RLM_SUB_PROVIDER_ENV, saved.sub_provider
    )
    sub_model, s_sub_m = _resolve_optional_env_then_saved(
        RLM_SUB_MODEL_ENV, saved.sub_model
    )
    sub_endpoint, s_sub_e = _resolve_optional_env_then_saved(
        RLM_SUB_ENDPOINT_ENV, saved.sub_endpoint
    )
    sub_cred, s_sub_c = _resolve_optional_env_then_saved(
        RLM_SUB_CREDENTIAL_ENV, saved.sub_credential_name
    )
    vis_provider, s_vis_p = _resolve_optional_env_then_saved(
        RLM_VISION_PROVIDER_ENV, saved.vision_provider
    )
    vis_model, s_vis_m = _resolve_optional_env_then_saved(
        RLM_VISION_MODEL_ENV, saved.vision_model
    )
    vis_endpoint, s_vis_e = _resolve_optional_env_then_saved(
        RLM_VISION_ENDPOINT_ENV, saved.vision_endpoint
    )
    vis_cred, s_vis_c = _resolve_optional_env_then_saved(
        RLM_VISION_CREDENTIAL_ENV, saved.vision_credential_name
    )
    max_depth, s_depth = _resolve_bounded_int(
        RLM_MAX_DEPTH_ENV,
        saved.max_depth,
        DEFAULT_RLM_MAX_DEPTH,
        minimum=1,
        maximum=3,
    )
    max_subcalls, s_subcalls = _resolve_bounded_int(
        RLM_MAX_SUBCALLS_ENV,
        saved.max_subcalls,
        DEFAULT_RLM_MAX_SUBCALLS,
        minimum=1,
        maximum=12,
    )
    return ResolvedRlmSettings(
        sub_provider=sub_provider,
        sub_model=sub_model,
        sub_endpoint=sub_endpoint,
        sub_credential_name=sub_cred,
        vision_provider=vis_provider,
        vision_model=vis_model,
        vision_endpoint=vis_endpoint,
        vision_credential_name=vis_cred,
        max_depth=max_depth,
        max_subcalls=max_subcalls,
        sources={
            "sub_provider": s_sub_p,
            "sub_model": s_sub_m,
            "sub_endpoint": s_sub_e,
            "sub_credential_name": s_sub_c,
            "vision_provider": s_vis_p,
            "vision_model": s_vis_m,
            "vision_endpoint": s_vis_e,
            "vision_credential_name": s_vis_c,
            "max_depth": s_depth,
            "max_subcalls": s_subcalls,
        },
    )
