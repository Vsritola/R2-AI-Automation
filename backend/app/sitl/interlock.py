"""The Production Safety Interlock: the allowlist's shape, its store, and the
default-deny check every controller write passes through (`0132`; block
`P16-B`).

Blueprint section 9.3 asks for writes *"only to endpoints explicitly
registered as simulation targets on an allowlist; default-deny"*, and
section 10 puts the check in the backend service layer -- *"the write path
checks the allowlist regardless of which component requests the write"*.
`0128` decision 2 names the five things that make that real and requires
them to ship as one unit under one record: the allowlist's address, its
entry shape, its stored shape, the default-deny check, and the enforcement
call site. `0130` decision 1 moved the contract surface here from `P16-A`
for the same reason. This module is the unit; the three route call sites are
in `routes/sitl.py` -- `preflight_sitl`, `deploy_sitl` and `run_sitl`, three
since `P16-D` and pinned at that count -- the deploy and run tasks ask the
guard again at lease time (`deploy.py`, `run.py`), and the two `/config/sitl`
handlers are in `routes/config.py`.

**Why the entry model lives here and not in `routes/config.py`** (`0132`
decision 7). The entry shape *is* the interlock's state, and a reader
auditing the guard must not have to open a second file to see what it
guards. That is the one departure from `0090`/`0111`'s layout, where a
config route's models sit beside its handlers; the handlers themselves stay
in `routes/config.py`, so the prefix's three paths are served from the one
module the prefix pin's docstring names.

**One layer, read fail-closed** (`0132` decision 3). The saved file is the
only layer: no environment variable, because a variable that silently adds
a target is the exact shape a safety list must not have, and no documented
constant, because the default *is* the empty list and the empty list is
default-deny. The reader returns the empty list on every failure -- absent
file, unreadable file, malformed JSON, a non-object, a validation failure --
and for an allowlist every one of those is *"no target is registered"*,
which refuses every write. A stricter reader that raised would turn a
corrupt file into a `500` on the write route, which is louder, not safer.

**No transport lives in this module.** The ADS client and the connection
pre-flight joined the package at `P16-D` (`ads_client.py` on the wire layer
`ams.py`, and `preflight.py`; record `0136`) BEHIND this guard, and so did
the run executor at `P16-G` (`run.py`; record `0144`): each takes the
capability `require_simulation_target` returns and never a raw address. No
simulated target (`P16-C`, a dev tool under `backend/tools/`), and no
operation anywhere in the package that looks for controllers on the network
or adds a route to one: `/config/sitl` offers `get` and `post` and nothing
else, and the package's absence of any such operation is an exit criterion
of the block that wrote it, checked by a grep over code-shaped forms that
reaches every module here (`0132` decision 4). Nothing in this module reads
a controller either.
"""

import re
from dataclasses import dataclass
from typing import Annotated, Literal, Union

from fastapi import status
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from backend.app.config_store import read_stored, write_stored
from backend.app.errors import APIException

# The two refusals the guard raises, separated by CODE rather than by status
# (`0032` decision 1); `ErrorEnvelope.code` carries no enum (`0030` decision
# 6), so a new value breaks no frozen contract. Each owes a sentence in
# `backend/app/ui/app.js`'s `ERROR_HELP` table (`0042` decisions 2 and 3),
# and the census there moved 64 -> 66 for `P16-B`'s two new codes; the
# third refusal that block coined was the route's, lived in
# `routes/sitl.py`, and `P16-D` retired it for the pre-flight's three
# (`0136` decision 4, census 66 -> 68).
#
# `ERR_SITL_NO_TARGET_REGISTERED` is the code `P16-A` hardcoded on both write
# routes; it moved here with the refusal (`0132` decision 5), and a real
# lookup now produces it for the same input -- an empty allowlist -- which is
# what `0130` decision 3 promised when it called the hardcoded refusal
# "default-deny's own answer arriving one block early".
ERR_SITL_NO_TARGET_REGISTERED = "ERR_SITL_NO_TARGET_REGISTERED"
# New here: the list is not empty and the named id is not on it.
ERR_SITL_TARGET_NOT_REGISTERED = "ERR_SITL_TARGET_NOT_REGISTERED"

#: An AMS Net ID octet in its one canonical decimal spelling. Comparison
#: between entries is exact -- no case-folding, no trimming beyond what the
#: grammar refuses (`0132` decision 2) -- so the grammar admits exactly one
#: spelling per address: a leading zero would let `01.0.0.1.1.1` and
#: `1.0.0.1.1.1` name one controller twice and slip past the address
#: uniqueness check below.
_AMS_OCTET = re.compile(r"^(0|[1-9][0-9]{0,2})$")
_AMS_OCTET_COUNT = 6

#: A `host` is four octets in the same grammar (`0136` decision 3): an IPv4
#: literal, one spelling per address, so `127.0.0.01` is refused exactly as
#: a leading zero in the Net ID is.
_HOST_OCTET_COUNT = 4


# NOTE: every class docstring in this module is wire-visible -- the two
# schemas under `contracts/schemas/` are generated from the models -- so each
# describes the contract and not the reasoning. The reasoning sits in `#`
# comments above the class.
#
# The entry is EXPLICIT (`0132` decision 2, answered at the gate): every part
# typed by the engineer, nothing defaulted. `port` in particular carries no
# default -- the blueprint's "851, localhost" is the page's form prefill
# (`P16-I`), not the list's assumption -- because a safety list assumes
# nothing and what is stored is exactly what the engineer confirmed. There
# is no locality bound: any PLC the engineer adds on purpose is accepted,
# because the registration act IS the guard, and a bound the blueprint does
# not ask for would have to be widened by 5.0.0 or the bench. The AMS Net ID
# is validated, not merely typed; `id` is what `SitlDeployRequest.target_id`
# and `SitlRunRequest.target_id` name (`0131` decision 2).
#
# `host` joined the entry at `P16-D` (`0136` decision 3), REQUIRED with no
# default for the same reason as the rest: a Net ID is documented as freely
# chosen and does not name a machine, so the address of the AMS ROUTER that
# serves the target is a part of the address the engineer types --
# `127.0.0.1` when TwinCAT runs on this machine or for the simulated target,
# the controller's own address otherwise -- and an address the engineer
# never typed is exactly what a safety list must not hold. An IPv4 literal
# in the Net ID's own octet grammar: no host name, no IPv6, no DNS, so no
# lookup can hang the pre-flight and no name can quietly resolve elsewhere
# tomorrow. It is how a target is REACHED, not what it is, so it is not part
# of the uniqueness key below. `port` became strict at the same record
# (`0136` decision 5): a JSON integer only, never a numeric string, a float
# or a boolean, because `true` read as port 1 is the one coercion no engineer
# means. Reachability is `P16-D`'s pre-flight, which reads `host`.
class AdsTarget(BaseModel):
    """One registered ADS simulation target: its name, its AMS Net ID, its port, and the address of the AMS router that serves it."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The transport discriminator. One transport exists today.
    transport: Literal["ads"]

    #: The name a deploy or run request carries in its `target_id`.
    id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")

    #: TwinCAT's AMS Net ID: six dot-separated decimal octets, each 0-255.
    ams_net_id: str

    #: The ADS port. Required; there is no default; a JSON integer only.
    port: int = Field(ge=1, le=65535, strict=True)

    #: The AMS router's IPv4 address. Required; there is no default.
    host: str = Field(
        description=(
            "the address of the AMS router that serves this target: 127.0.0.1 when "
            "TwinCAT runs on this machine, the controller's own address otherwise"
        )
    )

    @field_validator("ams_net_id")
    @classmethod
    def _six_decimal_octets(cls, value: str) -> str:
        """Six dot-separated decimal octets, each 0-255, e.g. 127.0.0.1.1.1."""
        # `fullmatch`, not `match`: `$` would accept a trailing newline.
        octets = value.split(".")
        if len(octets) != _AMS_OCTET_COUNT or not all(
            _AMS_OCTET.fullmatch(octet) and int(octet) <= 255 for octet in octets
        ):
            raise ValueError(
                "an AMS Net ID is six dot-separated decimal octets, each 0-255, "
                "for example 127.0.0.1.1.1"
            )
        return value

    @field_validator("host")
    @classmethod
    def _four_decimal_octets(cls, value: str) -> str:
        """Four dot-separated decimal octets, each 0-255, e.g. 127.0.0.1."""
        # The Net ID's own grammar, four octets long: `fullmatch` again, and
        # one spelling per address, so no host name and no leading zero.
        octets = value.split(".")
        if len(octets) != _HOST_OCTET_COUNT or not all(
            _AMS_OCTET.fullmatch(octet) and int(octet) <= 255 for octet in octets
        ):
            raise ValueError(
                "a host is an IPv4 address: four dot-separated decimal octets, "
                "each 0-255, for example 127.0.0.1"
            )
        return value


#: The transport seam (`0128` decision 1): a discriminated union with ONE
#: member today. OPC-UA joins at 5.0.0 by adding a second member here, a
#: second `match` arm in `require_simulation_target`, its own address key in
#: `_require_unique_targets`, a second `oneOf` entry in the generated schemas
#: and a record -- and by reshaping nothing else. Pydantic
#: 2.6.1 accepts a one-member discriminated union and emits `oneOf` with one
#: entry plus `discriminator.propertyName == "transport"`, which is what makes
#: the seam real on the wire before its second member exists (`0132`
#: decision 2, measured as the brief's F9).
SitlTarget = Annotated[Union[AdsTarget], Field(discriminator="transport")]


def _require_unique_targets(targets: tuple[SitlTarget, ...]) -> None:
    """Within one list, `id` is unique and `(transport, ams_net_id, port)` is unique.

    The address key is ADS-specific: a second transport carries its own
    address fields and adds its own key here, which is one of the edits the
    seam comment above names. Typed over the seam so that mypy points at
    this line the moment a second member arrives without one.

    A duplicate of either is a validation failure at the moment it is posted
    (a `422`, never a silent overwrite), and -- because the file model runs
    the same check -- a duplicate that reached the disk by any other route is
    a validation failure on read, which the fail-closed reader turns into the
    empty list (`0132` decisions 2 and 3). So a duplicated `id` on disk is
    not first-wins, not last-wins and not a fourth guard outcome: it is "no
    target is registered".
    """
    ids = [target.id for target in targets]
    duplicate_ids = sorted({name for name in ids if ids.count(name) > 1})
    if duplicate_ids:
        raise ValueError(f"duplicate target id(s): {duplicate_ids}")

    addresses = [(target.transport, target.ams_net_id, target.port) for target in targets]
    duplicate_addresses = sorted({a for a in addresses if addresses.count(a) > 1})
    if duplicate_addresses:
        raise ValueError(
            "duplicate target address(es) (transport, ams_net_id, port): "
            f"{duplicate_addresses}"
        )


# ONE uniqueness validator, shared by the three models below through this
# base rather than copied into each: the request and the file MUST agree on
# what a duplicate is, or a list the route refuses could be accepted from the
# disk. Not itself on the wire -- the three subclasses each carry their own
# docstring, which is what the generated schemas copy.
class _TargetList(BaseModel):
    model_config = ConfigDict(frozen=True)

    targets: tuple[SitlTarget, ...]

    @model_validator(mode="after")
    def _targets_are_unique(self) -> "_TargetList":
        _require_unique_targets(self.targets)
        return self


# NOTE: wire-visible docstring, as above. The reasoning is `0132` decision 1:
# `POST` replaces the list whole -- there is no add-one or remove-one
# operation, because either would be a second path or a verb the envelope
# has never carried. Removing a target is posting the list without it. An
# empty list is a valid body and means "deny everything".
class SitlConfigRequest(_TargetList):
    """The body of `POST /config/sitl`. Replaces the registered simulation targets whole."""

    model_config = ConfigDict(extra="forbid", frozen=True)


# NOTE: wire-visible docstring, as above. The reasoning is `0132` decision 3:
# with ONE layer there is no `effective`/`sources`/`saved` trio, because the
# three would be the same list and declaring three copies would be the
# untruth `0090` decision 3 refused in the other direction. The view stays a
# separate model from the request because it is the one that may grow -- a
# reachability field from `P16-D`'s pre-flight, `sources` if a layer is ever
# added -- and a request must not grow with it.
class SitlConfigView(_TargetList):
    """The registered simulation targets: the 200 of both `GET` and `POST /config/sitl`."""

    model_config = ConfigDict(extra="forbid", frozen=True)


# `extra="ignore"` at the TOP level only -- `0090` decision 4's read-versus-
# write distinction, carried forward a third time: an unknown key found in
# the file is most likely a newer build's key seen by an older one. An
# unknown key INSIDE an entry is still refused by `AdsTarget`'s
# `extra="forbid"`, because an entry the file cannot parse whole is an entry
# the guard must not honour; the fail-closed reader then returns the empty
# list. That asymmetry -- lenient at the file's top level, strict per entry
# -- is deliberate and pinned. `targets` defaults to the empty tuple here and
# nowhere else: the file may be absent, and absent is default-deny.
class SitlConfigFile(_TargetList):
    """What `sitl-config.json` holds: the registered simulation targets, or none."""

    model_config = ConfigDict(extra="ignore", frozen=True)

    targets: tuple[SitlTarget, ...] = ()


#: The third fixed-key, self-overwriting file `config_store.py` holds
#: (`0132` decision 3, the record that file's own docstring asked for). Fixed
#: and replaced whole through the store's one atomic write, so it accumulates
#: nothing and leaves `0087` decision 7's bound intact: the list holds what
#: an engineer typed, entry by entry, and is bounded by that act.
SITL_CONFIG_FILENAME = "sitl-config.json"

#: Read once and reused rather than rebuilt, since it holds nothing -- and
#: "nothing" is the whole default: an absent or unreadable file IS this value.
EMPTY_SITL_CONFIG = SitlConfigFile()


def read_sitl_config() -> SitlConfigFile:
    """The registered simulation targets, or the empty list.

    Empty is the ordinary state on a fresh install and the fail-closed answer
    on every bad read; the two are deliberately indistinguishable here,
    because both mean the same thing to the guard: refuse every write.
    Nothing is deleted on a bad read -- the next `POST` overwrites it.
    """
    return read_stored(SITL_CONFIG_FILENAME, SitlConfigFile, EMPTY_SITL_CONFIG)


def write_sitl_config(config: SitlConfigFile) -> SitlConfigFile:
    """Replace the registered simulation targets, atomically.

    Writes `SITL_CONFIG_FILENAME` and touches no other file, which keeps the
    three stores independent: saving the allowlist cannot disturb a byte of
    `llm-config.json` or `verification-config.json`, and the reverse.
    """
    return write_stored(SITL_CONFIG_FILENAME, config)


# A CAPABILITY, not a lookup result (`0132` decision 4). A frozen, slotted
# dataclass rather than a Pydantic model, so it carries no `model_construct`,
# `model_copy` or `model_validate` path that mints one without naming a
# constructor, and it is constructed ONLY inside this module. `P16-D`'s ADS
# client and `P16-G`'s executor take one of these and never a raw address,
# so a write path that skipped the check has nothing to hand the transport.
# The bare token is pinned by `test_sitl_interlock.py`: every occurrence
# under `backend/app/` outside this file must be an import line or a type
# annotation, which catches an alias, a subclass and a call alike. Python
# does not enforce the constructor's privacy; the pin is a tripwire and the
# review is the second control -- `dataclasses.replace` on a legitimately
# obtained capability names no token and is caught by no grep. Stated so
# the pin is not mistaken for a proof. The entry it holds is frozen too:
# `model_copy` or `model_construct` on `AdsTarget` mint a new ENTRY, never a
# capability, and cannot re-point one that was legitimately obtained.
@dataclass(frozen=True, slots=True)
class AllowlistedTarget:
    """A registered target the guard matched. Constructed only in this module."""

    entry: AdsTarget


def require_simulation_target(target_id: str) -> AllowlistedTarget:
    """Default-deny: the one check every controller write passes through.

    Reads the file on EVERY call -- never at import, never cached -- so a
    list change takes effect on the next write with no restart. A plain
    function with no HTTP in its signature, which is what blueprint section
    10 means by "enforced in the backend service layer": the routes call it,
    a worker calls it again at lease time (`0132` standing obligation 3),
    and the page cannot reach it except through a route that calls it.

    Three outcomes, separated by code (`0132` decision 4), and no fourth --
    a list holding the same `id` twice never reaches this function as a
    list, because the file model refuses it and the reader turns the refusal
    into the empty list:

    - the list is empty -> `ERR_SITL_NO_TARGET_REGISTERED` at `400`;
    - the list is not empty and `target_id` names no entry on it ->
      `ERR_SITL_TARGET_NOT_REGISTERED` at `400`;
    - `target_id` names an entry -> the capability holding that entry.
    """
    registered = read_sitl_config().targets
    if not registered:
        raise APIException(
            code=ERR_SITL_NO_TARGET_REGISTERED,
            message=(
                "No simulation target is registered, so there is nothing to "
                "deploy to or run against. Register one at POST /config/sitl; "
                "until then every controller write is refused by design."
            ),
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    entry = next((target for target in registered if target.id == target_id), None)
    if entry is None:
        raise APIException(
            code=ERR_SITL_TARGET_NOT_REGISTERED,
            message=(
                f"Simulation target {target_id!r} is not registered, so nothing "
                "was sent to it. Only a target on the allowlist at /config/sitl "
                "can be written to: register it there, or name one that is."
            ),
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    # The transport-specific branch: one arm today. OPC-UA (5.0.0's gate
    # record) is a second `case` here, beside its union member above.
    match entry.transport:
        case "ads":
            return AllowlistedTarget(entry=entry)
