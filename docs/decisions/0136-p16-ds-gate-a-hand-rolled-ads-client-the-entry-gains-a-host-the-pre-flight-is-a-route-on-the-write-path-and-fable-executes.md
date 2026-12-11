# 0136 — `P16-D`'s gate: a hand-rolled ADS client, the entry gains a `host`, the pre-flight is a route and sits on the write path, and Fable executes

- **Status:** accepted
- **Date:** 2026-09-02
- **Block:** `P16-D`, lane `L2` — **authoring only.** This session authors this record
  and `docs/plans/v2/P16-D.md`, fills the row's `spec:` field, restates the row, adds
  one clause to the Phase 16 header, and edits nothing executable. **It builds no
  client, ticks nothing and closes nothing.** Execution runs in a fresh session under
  `0080` decision 3 — on **Fable 5**, by decision 1 below. `P16-D` is safety-critical
  (`0128` decision 2, the Phase 16 header, `run-block` §5), so this is the block's gate
  record and the executing session owes a second, as-applied record — `0133`'s shape
  for `P16-B` — carrying the diff, the pins as they fired and the mutation drill.
- **Model:** Fable 5.1 (`claude-fable-5-1`) — checked **first** on entry. `0134`
  decision 5 puts brief authoring on Fable; this is that half.
- **Decided by:** the operator, at this gate, on 2026-09-02. Four questions were put in
  plain language, each with costed options and a named recommendation, and **all four
  came back on the recommendation at the first put.** Answers: **Fable 5 executes this
  row** (the per-row override `0134` decision 5 invited); **a hand-rolled, stdlib-only
  ADS client**; **the allowlist entry gains a required `host`**; **the pre-flight is a
  new route and also runs on both write routes.** A fifth determination was stated in
  the gate message with its recommendation rather than put as a question, because
  `0133` had already recommended it and left it to this record: **`port` becomes
  strict** (decision 5). It was not objected to.
- **Helper agents:** **one, read-only, under the standing ruling `0134` decision 5
  records** — the authoring half may use read-only Fable helpers without putting the
  question again, and the gate message *stated* that ruling rather than re-asking, as
  that decision instructs. A single `general-purpose` agent with **`model: "fable"`
  passed explicitly** (`0133`'s lesson: an agent type brings its own model). As at
  `0134`, the model it actually ran on cannot be read back from the tooling, so this
  record says *requested as Fable*, not *ran on Fable*. Its task: read the pyads 3.6.0
  source (downloaded into the session scratchpad, never installed), Beckhoff InfoSys,
  the Beckhoff/ADS `adslib` sources vendored inside pyads, and the `ads-client` Node.js
  client, and write a cited fact sheet on AMS routing — the port-registration
  handshake, what a missing route looks like on the wire, what `add_route_to_plc`
  does, the Net ID convention. It ran 127 tool calls over eighteen minutes and wrote
  **one** file, 778 lines, pure ASCII, every fact carrying a URL or `file:line`, with
  **nine items listed as unconfirmed rather than guessed** (they are named in Context
  where they matter). **It wrote nothing in the repository**: `git status --porcelain`
  was empty at `6f6b503` before it started and empty after it finished, and every path
  this commit touches was written by this session by hand. Ultracode was **on** for the
  session and authorised nothing by itself. The run of put-and-declined helper answers
  **does not advance** — the question was not put, the standing ruling was stated —
  and stands where `0097` left it.
- **Supersedes / amends:**
  - **Overrides `0134` decision 5 for this row only**: `P16-D` executes on **Fable 5**,
    not Opus 5 (decision 1). `0134` decision 5 itself is untouched — it flagged this row
    and `P16-K` for exactly this per-row call — and every other remaining row keeps its
    routing.
  - **Amends `0132` decision 2's entry shape** by addition: a fifth required field,
    `host`, and `strict` on `port` (decisions 3 and 5). `0132`'s *"nothing implied, no
    default"* principle is what forces both edits rather than what they break.
  - **Amends `0133` standing obligation 3's arithmetic**: the census moves **66 → 68**,
    not 66 → 65, because the one refusal retired is replaced by three (decision 4).
    Everything else that obligation owes — the sentence removed from `ERROR_HELP`, the
    contract's `400` description re-trued, the literal pin amended, a drill row — is
    owed as written.
  - **Amends `0135` decision 1 row 9** (*"the AMS/TCP reserved word is read and not
    acted on"*): the double learns the port-registration handshake (decision 3), an
    addition `0134`'s *Not decided here* left to a later record. Its loopback-only
    construction (`0134` decision 4, `0135` standing obligation 3) is untouched.
  - **Discharges `0128`'s and `0134`'s *"which ADS library"*** with the installer cost
    measured first (decision 2), and **answers `0133`'s strict-port question**
    (decision 5).
- **Related:** `0128` (decisions 1–4 and 6's row table), `0130` decisions 1 and 3,
  `0131` (the envelope-opening mechanics this row repeats), `0132` decisions 1, 2, 4,
  5, 6 and 7 and standing obligation 3, `0133` decisions 2, 4 and 5 and standing
  obligations 3 and 4, `0134` decisions 2–6 and Context, `0135` decision 1 and its
  hand-offs, `0081` decision 8 (Q17), `0080` decisions 2, 3 and 5, `0085` decisions 2
  and 3, `0042` decision 3 (the census order), `0032` decision 1 (situations separated
  by code), `0020` decision 6, `run-block` §1, §4, §5 and §8, blueprint §4 panel 5,
  §9.3 and §10.

---

## Context — measured this session at `6f6b503`, not carried from `0134` or `0135`

**Push state first.** The session opened `ahead 1` with a clean tree at `6f6b503` —
`P16-C`'s RC-4 verdict commit. The operator's opening line did not ask for the lone
push, so the settled practice holds: it stays local and rides out on `P16-D`'s close.
This record's commit sits on top of it. Re-derive the count with `git status -sb`.

**What exists behind the interlock.** `backend/app/sitl/` holds `interlock.py` and a
docstring `__init__.py` and nothing else. Both write routes validate a typed body, call
`require_simulation_target`, and refuse a registered target with `ERR_SITL_NO_TRANSPORT`
— `_no_transport(` appears **three** times in `routes/sitl.py`: the definition and one
call per route. The contract's shared `400` description on both posts names three codes;
the `ERROR_HELP` census pin stands at **66**; the `/sitl` path pin holds **three** paths;
`with_400` holds **six** routes; `ALL_SCHEMA_FILES` lists **25** files and the
generated-pair tuple **13** models. The census collector reads **quoted** `ERR_` literals
under `backend/app/`, so a retired code's literal must leave the tree entirely; a comment
naming it unquoted is invisible to it. `AllowlistedTarget` is constructed at exactly one
site, inside the unit, and the node-granular token pin over `backend/app/` is live.
`AdsTarget.port` is `Field(ge=1, le=65535)` with no `strict`, and
`test_explicit_port_lax_coercion_is_the_siblings_and_is_pinned_here` pins `"851"`,
`851.0` and `True` as **accepted** — by name, so that the record adding `strict` fails a
test rather than a memory (`0133` decision 2).

**What the double offers.** `backend/tools/ads_simulator/` binds loopback only,
`serve()` takes a TCP port and no host, and the AMS/TCP reserved word is *"read and not
acted on"*: a frame carrying anything but `0` still declares a length the reader
honours, and a port-registration frame — length **2** — then fails the 32-byte floor and
**closes the connection**. So the double cannot today answer the handshake a raw client
must perform against a real TwinCAT router over loopback; decision 3 gives it that. No
TCP server other than the double exists under `backend/`; `run_in_threadpool` is the
product's established way to run blocking work from a route (`routes/context.py`,
`graph/project_walk.py`, `repair/coordinator.py`).

**This machine.** No `TWINCAT3DIR`, no `C:\TwinCAT`, no `TcAdsDll.dll` on the path,
nothing listening on TCP `48898` or UDP `48899` — measured, so the `P16-J` drill can run
the double on the router's own port here without a collision. That is a fact about this
machine, not about the repository, and it is not a brief fact.

**pyads 3.6.0, measured before adoption, as `0128` requires.**

| Measurement | Result |
|---|---|
| Wheel built on Windows from the sdist | `pyads-3.6.0-py3-none-win_amd64.whl`, **76,941 bytes** on disk, 22 entries, **282,385 bytes** uncompressed, no non-Python payload |
| Runtime dependencies | **none** (`Requires-Dist` lists only `docs`, `tests` and `dev` extras) |
| Import on Windows | `ctypes.WinDLL("TcAdsDll.dll")` executes **at module import** (`pyads_ex.py:71`) — a file only a TwinCAT installation provides; on this machine and on `windows-latest` `import pyads` raises |
| Linux wheel on PyPI | **none** for 3.6.0 (`pip download --only-binary :all: --platform manylinux2014_x86_64` finds only 2.2.0–2.2.2); the sdist compiles Beckhoff's `adslib` with **meson and ninja at install time** (`setup.py:50–57`), against locks that are wheel-only (blueprint §17.3 seam 7) |
| Route management on Windows | `RuntimeError("Router interface is not available on Win32 systems ...")` (`pyads_ex.py:169–173`) — on Windows pyads speaks **only** through the TwinCAT router |
| `add_route_to_plc` | hand-builds a UDP datagram to port `48899` carrying the PLC's username and password and writes a **persistent route into the PLC's router configuration** (`pyads_ex.py:290–380`); **not** decorated, so it runs on Windows too |

The size is moot. What decides the question is the third row and the fifth: on the one
platform the product ships to, pyads cannot be imported without TwinCAT and cannot be
pointed at anything but the TwinCAT router — so it cannot reach the double, which makes
`P16-C` useless to it and `P16-J` impossible through it.

**How a raw client reaches a router — the facts the design rests on**, from the fact
sheet and read first-hand where it mattered:

- **A Net ID does not name a machine.** InfoSys: the installation *"constructs the
  AMSNetId from the TCP/IP address of the PC with an extension of '.1.1'"* and *"the
  AMSNetId can in fact be freely chosen"*; Beckhoff's own TC/BSD page shows
  `5.59.21.26.1.1`. Every real client either has a TwinCAT router beside it holding a
  static route, or is handed the IP separately (`adslib`'s `AddRoute(ams, host)`,
  `ads-client`'s `routerAddress`). pyads's `Connection` defaults the IP to the first four
  octets as a convenience and never sends it anywhere on Windows.
- **Over loopback, a raw client registers with the local router.** `ads-client`'s
  *"Setup 4 — connect from local system"* sends an 8-byte AMS/TCP frame — reserved word
  `0x1000`, length `2`, a requested port (`0` = the router chooses) — to `127.0.0.1:48898`
  and receives the router's own Net ID plus an assigned port, which it then uses as its
  source address; no static route is added anywhere. Requires the router's AMS TCP
  loopback, **on by default since TwinCAT 4024.5** per that client's README (no InfoSys
  page found — unconfirmed as an official statement). Port close is reserved word
  `0x0001`. Beckhoff's `adslib` never performs this handshake; it derives its Net ID from
  its socket's own IPv4 address plus `.1.1`.
- **Over the network, the PLC must hold a static route back.** Its `Address` is the
  client's real IP and its `NetId` whatever the client puts in the AMS source field.
  **A missing route is silence, not an error code**: the target router accepts the TCP
  connection and cannot route the reply, so the client sees its own timeout (Beckhoff
  maintainer, Beckhoff/ADS#30: *"the TwinCAT AdsRouter doesn't know to which TCP
  connection it has to route the response"*). AMS error `0x7` is what a **sending-side**
  router answers when *it* has no route; the double answers it for a wrong Net ID, which
  is the same code from the other end.
- **Unconfirmed, and designed around rather than assumed**: whether a router accepts the
  `0x1000` handshake from a non-loopback peer (the design registers only over loopback);
  whether an unregistered arbitrary source works over loopback on ≥ 4024.5 (the design
  never tries it); whether the router imposes an idle timeout (the client opens a
  connection per operation and closes it).

---

## Decision 1 — Fable 5 executes this row; `0134` decision 5 is overridden here and nowhere else

**Put as:** *"Which model executes P16-D?"* — the row's own instruction to put it rather
than assume it. Options: Fable 5 (recommended); Opus 5 as `0134` decision 5 routes;
Opus 5 builds and Fable reviews before close. **Answer: Fable 5.**

**Why.** `0128` decision 4 spent `0080` decision 5's Q34 pre-endorsement on Phase 16
because the SITL and interlock release is safety-critical end to end, and this is the
row that endorsement was really about: it amends the interlock's entry shape, opens the
frozen envelope a third time this release, and creates the first code path in the
repository able to write to a controller. `0134` decision 5 narrowed the routing for the
rest of 4.0.0 with the operator's words *"throughout 4.0.0"*, and in the same breath
flagged this row for a per-row override so that the choice would be seen rather than
assumed. It was seen, and taken.

**Consequences.** The brief's `model:` line reads `fable-5` with a comment naming this
decision. The fresh-session boundary (`0080` decision 3) is unchanged — this authoring
session does not execute. Under `0128` decision 4's own wording a halt on Fable carries
**no** *"recommend elevation"* sentence, because nothing sits above it; the executing
session halts to the operator plainly and must not invent one. `P16-K`'s override stays
its own gate's to answer.

## Decision 2 — a hand-rolled, stdlib-only AMS/TCP client; no dependency; the installer cost is the module's own bytes

**Put as:** *"Which ADS library ships?"* with the pyads measurements above. Options: a
hand-rolled stdlib client (recommended); pyads 3.6.0. **Answer: the recommendation.**

**Why, in the order that decides it.** First, reach: the product must run on machines
without TwinCAT — both CI legs, this machine, the `P16-J` drill — against the double, and
on the engineer's machine against the local runtime. A raw AMS/TCP client does all of
that with `socket` and `struct`; pyads does none of the first three on Windows. Second,
packaging: pyads adds a native build to the Linux leg against wheel-only locks, and adds
a runtime DLL dependency the bundle cannot carry. Third, and last, size: 76,941 bytes
would have been acceptable, which is why it is recorded and not why it was decided.

**The installer consequence of the option taken** is the size of the modules the block
writes, compiled into the bundle like any other product module; the evidence records
their byte counts and that the three dependency declarations are byte-identical to the
base commit. There is no dependency to hash-lock and no platform wheel to pin.

**What the client is, exactly** (the brief's *The shapes* section fixes the bytes):

- **`backend/app/sitl/ams.py`** — the wire layer, pure functions and constants, no I/O:
  the AMS/TCP and AMS headers, the port-registration frames, the six command payloads,
  the `AdsSymbolEntry` decode, the ten PLC type codecs (the double's ten, `0134` decision
  2), the Net ID grammar (the interlock's), and every wire number as a named constant
  **pinned against a written-down literal** — `0135` decision 2's lesson: a test that
  reads a constant from the module it checks is consistent with itself, not with the
  specification.
- **`backend/app/sitl/ads_client.py`** — `open_ads_connection(target: AllowlistedTarget,
  ...)`, a context manager over one blocking TCP socket with a deadline on every
  operation, exposing `read_device_info`, `read_state`, `write_control`, `get_handle`,
  `release_handle`, `read_by_handle`, `write_by_handle`, `symbol_info`, and the typed
  pair `read_symbol(name)` / `write_symbol(name, value)` that `P16-G`'s executor needs
  (info → handle → value, the recipe a real runtime serves). **It takes the capability
  and never an address** (`0132` standing obligation 3): a client cannot be opened on a
  target the guard did not return, and the token pin over `backend/app/` keeps
  `AllowlistedTarget` an annotation there. Every response is read **header first** —
  an AMS error in the header raises before `Result` is looked at, `Result` before
  `length` is trusted (`0135`'s two notes to `P16-D`).
- **It does not import `backend.tools`.** The double and the client are **independent
  implementations of the same specification on purpose**: a shared module would make
  every test against the double self-consistent. `0135` standing obligation 2's pin
  keeps the absence.
- **No notifications, no sum-up, no upload streams, no TLS.** Each is refused by the
  double today and each is an addition under a later record if a block needs it; the
  client does not speak what nothing can answer.

## Decision 3 — the entry gains a required `host`; the endpoint is `host:48898`; the source address is chosen by where the host is

**Put as:** *"How does the client find the machine to connect to?"* — `0134` decision
4's flagged safety-critical point. Options: the entry gains a required `host`
(recommended); derive the host from the Net ID's first four octets; an optional `host`
with the octet rule as fallback. **Answer: the recommendation.**

**Why the field and not the convention.** The convention is Beckhoff's installation
default and is documented as freely changeable; CX controllers ship Net IDs that are not
addresses at all. A pre-flight that derived the host would be right for the double and
the blueprint's default and wrong for the bench, and the field would then land on a
**shipped** safety-critical surface — `0128` decision 1's expensive shape, avoidable now
because 4.0.0 has not been cut. And `0132` decision 2 already refused the implied form
for this entry: *"a safety list assumes nothing: what is stored is exactly what the
engineer confirmed."* An address the engineer never typed is exactly that. The optional
variant was offered and declined for the same reason from the other side: two behaviours
on one safety list, one of them silent.

**The amended entry, fixed here so the brief invents nothing:**

```
AdsTarget                              extra=forbid, frozen — 0132 D2's shape plus one field
  transport   Literal["ads"]           unchanged
  id          str, pattern             unchanged
  ams_net_id  str, six octets          unchanged
  port        int, 1–65535, STRICT     decision 5: a JSON integer only
  host        str, REQUIRED, no default — NEW. An IPv4 dotted-quad literal, each octet in
                                       the Net ID's own canonical spelling (0 or [1-9][0-9]{0,2},
                                       0–255); the address of the AMS ROUTER that serves this
                                       target: 127.0.0.1 when TwinCAT runs on this machine, or
                                       for the double; the controller's own address when it is
                                       reached without a local router
  additionalProperties: false; required = [transport, id, ams_net_id, port, host]
```

Uniqueness within a list is **unchanged**: `id`, and `(transport, ams_net_id, port)`.
`host` is how a target is reached, not what it is; two entries naming one AMS identity
through two routers are still one controller and still a `422`. No host name, no IPv6,
no DNS: a literal needs no resolver, so no lookup can hang the pre-flight and no name can
quietly resolve somewhere else tomorrow. Each is an addition under a later record.

**The TCP endpoint is `host:48898`, and there is exactly one way to point the client
anywhere else.** `ROUTER_TCP_PORT = 48898` is a module constant in `ads_client.py`. The
two entry points — `open_ads_connection` and `run_preflight` — take `router_port: int |
None = None`, and `None` means the constant **read at call time**. That keyword is the
test seam: a test constructs the double on port 0 and passes the bound port, or
monkeypatches the constant for a route-level test. **No environment variable, no
configuration key, no request field names a TCP port or a host**, and the product's own
call sites pass no `router_port` — an AST pin over `backend/app/` asserts every call
omits it, and a grep asserts no `AUTOMATIONAI_ADS*` name exists. So the only address a
write can go to is the `host` an engineer registered, at the router's own port, and the
only way to redirect it is to edit product code — which is what `0134` decision 4 asked
this record to guarantee.

**Two source-address modes, chosen by whether `host` is loopback (`127.0.0.0/8`), and
by nothing else:**

| `host` | What the client does before the first ADS command | Source address in every frame |
|---|---|---|
| loopback | sends the port-registration frame (`0x1000`, requested port `0`) to `host:48898` and waits for the answer under the request deadline | the Net ID and port the router assigned |
| anything else | nothing — no registration is attempted against a remote router (its acceptance is unconfirmed, and `ads-client` never does it) | own IPv4 address of the connected socket + `.1.1`; source AMS port `32750`, a fixed constant |

The loopback row is Beckhoff's own loopback feature as every raw client uses it; the
network row is `adslib`'s own convention for a client's Net ID and the shape a TwinCAT
engineer expects to see in a static route (*this PC's address, plus `.1.1`*). **The
pre-flight report prints the source address it used**, so the route an engineer must
add on a PLC is a sentence in the report rather than a guess — that is what *"no silent
`add_route_to_plc()`"* becomes in practice: the product never adds a route, and it tells
the engineer exactly which one to add.

**The double learns the handshake, and stays loopback-only.** A frame whose reserved
word is `0x1000` with length `2` is answered with the double's own Net ID and a port —
the requested one when non-zero, else the next from `32768` — as an 8-byte frame under
reserved word `0x1000`; a frame under `0x0001` closes the connection; any other reserved
value closes the connection (was: falls to the 32-byte floor, `0135` decision 1 row 9,
amended here). **Registration is optional in the double**: an unregistered client is
still answered, because that is what `P16-C`'s own tests do and because a real router's
behaviour there is unconfirmed either way. `serve()` still takes no host, the CLI gains
no option, the one bind literal stays `127.0.0.1` — `0134` decision 4 and `0135`
standing obligation 3 are untouched, and the brief keeps `P16-C`'s E6 green.

## Decision 4 — the pre-flight is `POST /sitl/preflight` and it runs on both write routes; the third refusal is replaced by three

**Put as:** *"Where does the pre-flight live?"* Options: a new route plus the write path
(recommended); the write path only; the route only. **Answer: the recommendation.**

**The route.** `POST /sitl/preflight`, body `SitlPreflightRequest { target_id }`, the
same bare id the two write bodies carry (`0130` decision 1: an unregistered address
cannot be expressed in a request). It calls the guard, then runs the pre-flight against
the capability, and answers **`200` with a `SitlPreflightReport` whatever the outcome**:
a target that could not be reached is the report's *content*, not a refusal of the
request. Its `400` is the guard's two codes and nothing else; `401`, `422`, `500` as
every body-taking route. This is blueprint panel 5's *"connection test"* served now, so
`P16-I` builds a button against an address rather than opening the envelope under a UI
block. It sits under `/sitl/`, beside the routes it protects, and not under `/config/`:
`0132` decision 1 said a connection test may join `/config/sitl` *"as a field"*, and a
field would make every read of the configuration touch the network; a test is an action
against a target, which is what the `/sitl/` prefix holds.

**The pre-flight itself** (`backend/app/sitl/preflight.py`, `run_preflight(target:
AllowlistedTarget, *, router_port=None) -> SitlPreflightReport`), four steps in order,
each recorded with `ok`, `failed` or `skipped` and a sentence of detail:

1. `connect` — TCP to `host:router_port` under the connect deadline;
2. `register` — the handshake over loopback; **`skipped`** over the network, the detail
   naming the fixed source address the frames will carry;
3. `device_info` — `ReadDeviceInfo`, recording name and version;
4. `state` — `ReadState`, recording the ADS state and its name.

`reachable` is every attempted step `ok`; **`ok` is `reachable` and the state is `RUN`**.
The report also carries what was tried — the entry's four address parts, the TCP port,
the source address used — and a `guidance` sentence for the failure it met: nothing
listening; the router has no route to that Net ID (`0x7`); no device at that port
(`0x6`); **no reply from a non-loopback host, therefore add on the PLC a static route
for Net ID `<source>` at address `<this machine>`**; the runtime is in `<state>`, start it
in TwinCAT. It never raises for a target's failure and never touches a symbol, a write or
`WriteControl`: it is read-only diagnostics, which §9.3 permits even beyond the allowlist
and which here still runs only behind the guard.

**The write path.** Both write routes, after the guard, run the same pre-flight in the
thread pool and refuse by code, in this order:

| The report | `POST /sitl/deploy` and `POST /sitl/run` answer |
|---|---|
| not `reachable` | `400` **`ERR_SITL_TARGET_UNREACHABLE`**, `detail` = the report |
| `reachable`, state ≠ `RUN` | `400` **`ERR_SITL_TARGET_NOT_RUNNING`**, `detail` = the report |
| `ok` | `400` **`ERR_SITL_NO_EXECUTOR`** — the target is registered, reachable and running, and this version has no staged-deploy path (`P16-F`) or no run executor (`P16-G`) to hand it to; nothing was written |

**`ERR_SITL_NO_TRANSPORT` is retired**, as `0133` standing obligation 3 owed: its
definition, `_no_transport()`, both call sites, its `ERROR_HELP` sentence, and its
mention in the contract's `400` description all go, and no quoted literal of it remains
under `backend/app/` because the census reads quoted literals. **Three codes replace
one**, on `0032` decision 1's rule — *unreachable*, *not running* and *nothing to run
yet* are three situations the page must tell apart without parsing a message — so the
census moves **66 → 68**, in `0042` decision 3's fixed order (sentences first, then the
number), and this amends `0133` standing obligation 3's *"66 → 65"*, which was written
before the pre-flight's own refusals existed. `ERR_SITL_NO_EXECUTOR` is `0132` decision
5's third refusal moved one step later: the wiring of the transport is now observable
from outside, because a reachable target and an unreachable one answer differently.
**No job row is created, still**: `DEF-63`'s shape does not return through any of the
three, and the test that reads the jobs table after both refusals stays green.

**Why the write routes touch the network before refusing.** So that the pre-flight is on
the write path *before* the actions exist: `P16-F` and `P16-G` inherit the order guard →
pre-flight → action, and each replaces the last refusal with its action under its own
record, exactly as this block replaces `P16-B`'s. `P16-F` may relax `NOT_RUNNING` for a
deploy under its record — a staged deploy to a stopped runtime is a legitimate case — and
this record neither forbids nor pre-answers that.

**The envelope arithmetic**, every counter to be printed by the executing session:
paths **29 → 30** (`/sitl/preflight`, `post` alone); the `/sitl` path pin **three → four**;
`with_400` **six → seven**; `with_body` grows by the same route and the `with_body <=
with_422` subset holds; `test_declared_status_codes_are_exactly_the_0027_set` **does not
fire** (every code the new path declares is in the pinned set — checked, not assumed);
`ALL_SCHEMA_FILES` **25 → 27** (`SitlPreflightRequest`, `SitlPreflightReport`); the
generated-pair tuple **13 → 14** (`SitlPreflightRequest` is flat); `SitlPreflightReport`
is generated with its `$defs` and held by a whole-dict, both-direction pin, `0132`
decision 6's local form; `SitlConfigRequest.schema.json` and `SitlConfigView.schema.json`
are **regenerated** for `host` and their `required` pin reads five names; the two SITL
posts' `400` description is re-trued to name the guard's two codes and the three above;
**served equals frozen in both directions** after the change. Removal counters all `0`;
`API_VERSION` does not move.

## Decision 5 — `port` is strict; the lax siblings are a candidate, not this block's work

`0133` left this as *"a question for the operator, not decided here"*, recommending
*yes, at `P16-D`'s record, as a narrowing of a safety-critical surface under `0020`
decision 6*. Stated in the gate message with that recommendation; not objected to.
**Resolution: `port: int = Field(ge=1, le=65535, strict=True)`.** `"851"`, `851.0` and
`true` become `422`s; the stored file holds the integer as before, so nothing on disk
changes meaning. `test_explicit_port_lax_coercion_is_the_siblings_and_is_pinned_here`
is the test `0133` wrote to fail on exactly this record; it is re-aimed and renamed to
say what is now true, gaining the three refusals as positive assertions rather than
losing the acceptances silently. The two `gt=0` siblings in `routes/config.py` and the
budget fields stay lax: they are not safety surfaces, and a consistency sweep over them
is a candidate row, named here so its absence is not read as an oversight.

## Decision 6 — what this record hands the rows that follow, as facts

- **To `P16-G`:** the client's typed surface — `read_symbol` / `write_symbol` by name,
  the ten codecs, `read_state`, `write_control` — and the pre-flight already on the
  write path. The executor calls `require_simulation_target` **again at lease time**
  (`0132` standing obligation 3), then `open_ads_connection(target)`; the cycle counter
  it reads for `timestamp_ms` is the double's `CycleCount` symbol (`0135`).
- **To `P16-F`:** `ERR_SITL_NO_EXECUTOR` on `/sitl/deploy` is the refusal its staged
  deploy replaces; whether a deploy may proceed against a stopped runtime is its
  record's.
- **To `P16-I`:** the connection test's address is `POST /sitl/preflight` and its
  report is the thing to render; the registration form gains `host`, prefilled
  `127.0.0.1` beside the `851` prefill — a prefill, never a stored default.
- **To `P16-J`:** the drill registers `host 127.0.0.1` with the double on `48898`, so
  the loopback registration path is exercised end to end on the installed product.
- **To `P16-K`:** two bench facts to confirm in the single pass. First, **the static
  route on the bench PLC is added by hand, before the pass, from the pre-flight
  report's own sentence** — the product will not add it and must not be asked to.
  Second, whether a TwinCAT ≥ 4024.5 router accepts this client's loopback registration
  is a finding of that drill, not a defect here; a refusal there halts to this record.

None of these is forward-appended to a brief, because none of those briefs exists
(`0085` decision 3); this record is where they live until each is authored.

---

## Consequences

- `P16-D` is no longer `spec:-`. Its brief carries the five determinations, the wire
  layouts as bytes to pin, the entry amendment, the double's addition, the pins that
  move with every number printed, the drill list and the halts; the executing session
  decides nothing in flight and owes record `0137` (re-derive the number with `ls
  docs/decisions | tail -3`).
- The `P16-D` row reads **Fable 5** again, by this record rather than by `0128`
  decision 4, and the Phase 16 header gains one clause saying so.
- The allowlist entry has five required fields. Every fixture in the tree that registers
  a target gains `host`; a stored `sitl-config.json` written before this block reads as
  **empty** — fail-closed, `0132` decision 3 — until the engineer posts the list again
  with hosts. That is the correct direction for a safety list and it is stated rather
  than softened; 4.0.0 has not been cut, so no shipped file is affected.
- `0128`'s and `0134`'s *"which ADS library"* is closed by measurement; `0133`'s strict
  port is closed; `0133` standing obligation 3 is discharged as amended.
- The verdict commit for the `520bbf0` push is local and unpushed (`6f6b503`); this
  record's commit sits on it, and all of it rides out on `P16-D`'s close.

## Not decided here

- **Notifications, sum-up commands, symbol and data-type upload streams, secure ADS.**
  Each an addition under a later record; the double refuses each today.
- **Host names, IPv6, DNS in `host`.** An IPv4 literal is the whole grammar; widening it
  is a record.
- **Any route-adding operation, guided or otherwise.** Not in 4.0.0. The product reports
  the route the engineer must add and never adds one; a block that ever adds one halts
  for its own record, and the discovery pin's `add_route_to_plc` alternation is the
  tripwire until then.
- **A `router_port` for a drill machine that runs TwinCAT.** This machine does not; if a
  later drill must run the double beside a real router, that is a record, not a knob.
- **Whether `/sitl/deploy` relaxes `NOT_RUNNING`.** `P16-F`.
- **A keepalive or a long-lived connection.** The client opens a connection per
  operation and closes it; a pooled connection is `P16-G`'s to ask for if the executor
  needs one.
- **The OPC-UA member's endpoint field.** 5.0.0's gate record adds its own address
  fields beside `host`, or reuses it — its call.
- **`P16-K`'s model.** Flagged in its row by `0134`; its own gate's to answer.
- **`0085` decision 2's context-reset precondition after `P16-D`:** no `P16-F` or
  `P16-G` brief exists, so the boundary after the executing session is a fresh process,
  not a reset.

## Standing obligations this record opens or leaves standing

1. **The executing session runs on Fable 5** (decision 1), checks and records its model
   first, re-runs every brief fact with `precheck.py` before the first edit, drills every
   new pin, writes the evidence machine-first and verifies it structurally, owes record
   `0137` in `0133`'s as-applied shape, and closes through `close-block.ps1` — the push
   that carries `6f6b503` out.
2. **`P16-G`'s brief, when authored, cites decision 6** for the client surface and the
   lease-time re-check; **`P16-I`'s** cites the pre-flight address and the `host`
   prefill; **`P16-K`'s** carries the hand-added static route as a scripted step before
   the pass and the loopback-registration acceptance as a finding to record.
3. **`0133` standing obligation 3 is discharged by this block as amended** (66 → 68);
   its standing obligation 4 (5.0.0's OPC-UA member amends the one-member pins) stands,
   and that member's record also decides its own endpoint field.
4. **The double's loopback-only construction stands** (`0134` decision 4, `0135`
   standing obligation 3); this block adds a handshake to it and no host, and `P16-C`'s
   E6 stays green.
5. **Every remaining Phase 16 brief still carries `model: opus-5`** per `0134` decision
   5 unless its own gate overrides it as this one did; `P16-K` is the one other flagged
   row.
6. **No ahead-count is stated here.** Re-derive it with `git status -sb`; this record is
   written before its own commit and any number would be stale by it.
