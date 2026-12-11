"""The connection pre-flight: four read-only steps against a registered
target, reported as a value and never raised (block `P16-D`, record `0136`
decision 4).

`run_preflight` connects, registers over loopback or names the fixed source
over the network, asks the device who it is and what state it is in, and
returns a `SitlPreflightReport` whatever it met. A target's failure is the
report's content -- a closed port, a silent listener, a router with no route,
a runtime in `STOP` -- and never an exception: the only exceptions that leave
this module are programming errors. `POST /sitl/preflight` returns the report
at `200`; both write routes turn it into a refusal by code.

It never sends `Write` or `WriteControl` and never touches a symbol: it is
read-only diagnostics, which blueprint section 9.3 permits even beyond the
allowlist and which here still runs only behind the guard, because the
function takes the capability and never an address.

**The route the engineer must add is a sentence in the report.** Over the
network a missing static route on the PLC is silence, not an error code (the
target's router accepts the connection and cannot route the reply), so a
timeout there is reported with the exact route to add: this machine's source
Net ID at this machine's address. The product never adds it.

The client's constants are read THROUGH the module at call time -- the
router port, the request deadline -- never copied into this one at import,
so the report names the port the connection actually went to and the
deadline it actually waited, including under a test that patches either.

The three wire models live here because the report is what this module
produces; `contracts/schemas/SitlPreflightRequest.schema.json` and
`SitlPreflightReport.schema.json` are generated from them, so every class
docstring below is wire-visible and describes the contract, not the
reasoning.
"""

from __future__ import annotations

import socket
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from backend.app.sitl import ads_client
from backend.app.sitl.ams import (
    ADSSTATE_RUN,
    AMS_ERR_TARGET_MACHINE_NOT_FOUND,
    AMS_ERR_TARGET_PORT_NOT_FOUND,
    AdsClientError,
    AdsError,
    AdsProtocolError,
    AdsTimeout,
    AmsAddr,
    AmsError,
    ads_state_name,
)
from backend.app.sitl.interlock import AllowlistedTarget

StepName = Literal["connect", "register", "device_info", "state"]
StepStatus = Literal["ok", "failed", "skipped"]


# NOTE: every class docstring below is wire-visible -- the schemas under
# `contracts/schemas/` are generated from these models -- so each describes
# the contract and not the reasoning.


class SitlPreflightRequest(BaseModel):
    """The body of `POST /sitl/preflight`: the registered simulation target to pre-flight."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Names a registered simulation target: an `AdsTarget.id` on the
    #: allowlist at `/config/sitl`, exactly as the two write bodies carry.
    target_id: str = Field(min_length=1)


class SitlPreflightStep(BaseModel):
    """One pre-flight step: its name, whether it passed, and a sentence of detail."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: StepName
    status: StepStatus
    detail: str


class SitlPreflightReport(BaseModel):
    """What a registered target answered: the address tried, each step's outcome, the device and its ADS state, and what to do about a failure."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The entry as registered: its id and its four address parts.
    target_id: str
    ams_net_id: str
    port: int
    host: str
    #: The TCP port the connection went to: the AMS router's.
    tcp_port: int
    #: The source address the frames carried, once one was chosen: the one
    #: the router assigned over loopback, or the fixed one over the network.
    source_ams_net_id: str | None
    source_port: int | None
    #: The steps in the order they ran; a step after a failure is absent.
    steps: tuple[SitlPreflightStep, ...]
    device_name: str | None
    device_version: str | None
    ads_state: int | None
    ads_state_name: str | None
    #: Every attempted step passed.
    reachable: bool
    #: Reachable and the runtime is in RUN.
    ok: bool
    #: One sentence about the failure met, or empty when ok.
    guidance: str


def _step(name: StepName, status: StepStatus, detail: str) -> SitlPreflightStep:
    return SitlPreflightStep(name=name, status=status, detail=detail)


class _Probe:
    """The report's fields as they accumulate over the four steps."""

    def __init__(self, target: AllowlistedTarget, tcp_port: int) -> None:
        entry = target.entry
        self.target_id = entry.id
        self.ams_net_id = entry.ams_net_id
        self.port = entry.port
        self.host = entry.host
        self.tcp_port = tcp_port
        self.source: AmsAddr | None = None
        self.own_address: str | None = None
        self.steps: list[SitlPreflightStep] = []
        self.device_name: str | None = None
        self.device_version: str | None = None
        self.ads_state: int | None = None

    def report(self, *, reachable: bool, guidance: str) -> SitlPreflightReport:
        state_name = None if self.ads_state is None else ads_state_name(self.ads_state)
        return SitlPreflightReport(
            target_id=self.target_id,
            ams_net_id=self.ams_net_id,
            port=self.port,
            host=self.host,
            tcp_port=self.tcp_port,
            source_ams_net_id=None if self.source is None else self.source.net_id,
            source_port=None if self.source is None else self.source.port,
            steps=tuple(self.steps),
            device_name=self.device_name,
            device_version=self.device_version,
            ads_state=self.ads_state,
            ads_state_name=state_name,
            reachable=reachable,
            ok=reachable and self.ads_state == ADSSTATE_RUN,
            guidance=guidance,
        )

    def failed(self, name: StepName, detail: str, guidance: str) -> SitlPreflightReport:
        self.steps.append(_step(name, "failed", detail))
        return self.report(reachable=False, guidance=guidance)

    def guidance_for(self, exc: AdsClientError) -> str:
        """One sentence per failure, naming what to do about it."""
        where = f"{self.host}:{self.tcp_port}"
        deadline = ads_client.REQUEST_TIMEOUT_S
        if isinstance(exc, AmsError):
            if exc.code == AMS_ERR_TARGET_MACHINE_NOT_FOUND:
                return (
                    f"The router at {self.host} has no route to AMS Net ID {self.ams_net_id}. "
                    "Check the Net ID, or add a route to it on that router."
                )
            if exc.code == AMS_ERR_TARGET_PORT_NOT_FOUND:
                return (
                    f"No ADS device answers at port {self.port} on AMS Net ID "
                    f"{self.ams_net_id}. Check the port: 851 is the first PLC runtime."
                )
            return f"The router at {self.host} answered AMS error 0x{exc.code:X}."
        if isinstance(exc, AdsTimeout):
            if ads_client.is_loopback_host(self.host):
                if self.source is None:
                    # Silence AT the registration step: the router accepted
                    # the TCP connection and did not answer the handshake.
                    return (
                        f"No reply from the router at {where} within {deadline:g}s to the "
                        "port registration. Over loopback that usually means the router's "
                        "AMS TCP loopback is disabled (TwinCAT before 4024.5); check the "
                        "router settings."
                    )
                # Silence AFTER a successful registration: the router forwarded
                # the request and nothing came back, so the loopback setting is
                # not the cause -- the report's own register step says so.
                return (
                    f"No reply from {where} within {deadline:g}s after the router accepted "
                    f"the registration: it forwarded the request to AMS Net ID "
                    f"{self.ams_net_id} and nothing came back. Check that the router has a "
                    "route to that Net ID, and that the PLC there holds a static route back "
                    f"to this machine for AMS Net ID {self.source.net_id}."
                )
            source = "" if self.source is None else self.source.net_id
            return (
                f"No reply from {where} within {deadline:g}s over the network. The "
                "target's router has no route back to this machine: add on the PLC a "
                f"static route for AMS Net ID {source} at address {self.own_address}."
            )
        if isinstance(exc, AdsError):
            return (
                f"The device at port {self.port} on AMS Net ID {self.ams_net_id} refused "
                f"with ADS error 0x{exc.code:X}."
            )
        if isinstance(exc, AdsProtocolError):
            return (
                f"The reply from {where} was not a well-formed AMS frame ({exc}). "
                f"Check that {where} is an AMS router or the simulated target."
            )
        return f"The pre-flight failed at {where}: {exc}."


def run_preflight(
    target: AllowlistedTarget, *, router_port: int | None = None
) -> SitlPreflightReport:
    """Connect, register or name the source, read the device info, read
    the state -- and report. Never raises for a target's failure; never
    sends a write; touches no symbol. `router_port` is the test seam and
    nothing in the product passes it."""
    entry = target.entry
    tcp_port = ads_client.resolve_router_port(router_port)
    probe = _Probe(target, tcp_port)
    where = f"{entry.host}:{tcp_port}"

    try:
        sock = ads_client.connect_to_router(entry.host, router_port)
    except OSError as exc:
        return probe.failed(
            "connect",
            f"could not connect to {where}: {exc}",
            f"Nothing is listening at {where}. Check the host, and that TwinCAT's AMS "
            "router or the simulated target is running there.",
        )
    probe.steps.append(_step("connect", "ok", f"connected to {where}"))

    try:
        probe.own_address = str(sock.getsockname()[0])
        if ads_client.is_loopback_host(entry.host):
            try:
                probe.source = ads_client.register_with_router(sock)
            except AdsClientError as exc:
                return probe.failed(
                    "register",
                    f"the router at {where} did not complete the port registration: {exc}",
                    probe.guidance_for(exc),
                )
            probe.steps.append(
                _step(
                    "register",
                    "ok",
                    f"the router at {entry.host} assigned AMS Net ID "
                    f"{probe.source.net_id} port {probe.source.port}",
                )
            )
        else:
            probe.source = ads_client.network_source_address(sock)
            probe.steps.append(
                _step(
                    "register",
                    "skipped",
                    "no registration over the network; every frame carries the fixed "
                    f"source AMS Net ID {probe.source.net_id} port {probe.source.port}",
                )
            )

        connection = ads_client.AdsConnection(
            sock, source=probe.source, target=AmsAddr(entry.ams_net_id, entry.port)
        )
        try:
            info = connection.read_device_info()
        except AdsClientError as exc:
            return probe.failed(
                "device_info",
                f"ReadDeviceInfo to {entry.ams_net_id}:{entry.port} failed: {exc}",
                probe.guidance_for(exc),
            )
        probe.device_name = info.name
        probe.device_version = info.version
        probe.steps.append(_step("device_info", "ok", f"{info.name} {info.version}"))

        try:
            ads_state, _device_state = connection.read_state()
        except AdsClientError as exc:
            return probe.failed(
                "state",
                f"ReadState to {entry.ams_net_id}:{entry.port} failed: {exc}",
                probe.guidance_for(exc),
            )
        probe.ads_state = ads_state
        probe.steps.append(
            _step("state", "ok", f"ADS state {ads_state} ({ads_state_name(ads_state)})")
        )
    finally:
        _close_quietly(sock)

    if ads_state == ADSSTATE_RUN:
        return probe.report(reachable=True, guidance="")
    return probe.report(
        reachable=True,
        guidance=(
            f"The runtime at port {entry.port} on AMS Net ID {entry.ams_net_id} is in "
            f"{ads_state_name(ads_state)}, not RUN. Start it in TwinCAT and try again."
        ),
    )


def _close_quietly(sock: socket.socket) -> None:
    try:
        sock.close()
    except OSError:
        pass
