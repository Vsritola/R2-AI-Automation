# 0137 — `P16-D` as applied: the client registers over loopback, the pre-flight sits on the write path, the entry carries `host`, and every pin was drilled

- **Status:** accepted
- **Date:** 2026-09-02 (the session's local date; the machine-written captures in the
  evidence carry UTC)
- **Block:** `P16-D`, lane `L2`, executing `docs/plans/v2/P16-D.md` as authored at
  `046c6c2` under `0136` (facts pinned at `6f6b503`; row restated at `68fb824`). This is
  the record `0136` standing obligation 1 said the executing session owes: the diff **as
  applied**, the arithmetic with both sides printed, the pins as they fired, the mutation
  drill, and the read-only review — `0133`'s shape, for the same reason `0133` had it:
  the block amends the Production Safety Interlock's entry shape, opens the frozen
  envelope a third time this release, and creates the first code in the repository able
  to write to a controller, and every change on that surface takes a record however
  reversible it looks (`0128` decision 2, `0020` decision 6, `run-block` §5).
- **Model:** Fable 5.1 (`claude-fable-5-1`) — checked **first** on entry, before the
  preconditions, in **both** sessions this block ran in, and honoured: `0136` decision 1
  routes this row to Fable 5, the point release is read as the Fable 5 **tier** (`0131`'s
  treatment, `0133`'s repeated), and the brief's `model: fable-5` line was met by the
  sessions it names. Nothing sits above Fable, so no *"recommend elevation"* sentence is
  owed on any halt (`0128` decision 4); **no halt occurred and no fix budget was
  exhausted.**
- **Two sessions, one block.** The first session ran the brief's Method steps 1–12 and
  was **paused** by the operator at the five-hour limit — not halted, nothing blocked. Its
  work is the part-1 commit **`65323e1`**: every product, contract, double and test
  change, ruff and mypy clean, the nine affected modules green. It parked its captures
  (the precheck before the first edit, the line-ending census, every pin as it fired, the
  generator run, the runs in which the tests found things) outside the session
  scratchpad, and recorded the boundary on the row (`82c4af9`). The second session — this
  one — resumed from that commit: the mutation drill, the read-only review, this record,
  the evidence and the close. It did **not** re-run `precheck.py` as a before-the-first-
  edit capture, because the tree had changed and a re-run reports drift the block itself
  caused; the first session's capture is what the evidence embeds.
- **Helper agents:** **every file in this block was written by one of the two sessions by
  hand**, and every command in the evidence was run by one of them. `0134` decision 5 is
  the standing answer to the helper question for the rest of 4.0.0 — read-only helpers
  need no fresh question, *"a helper that would write is not authorised by this ruling
  and never was"* — so no question was put; the ruling was **stated** in this session's
  opening message, as that decision instructs. Read-only helpers were used once, for an
  adversarial review of the finished diff and the draft of this record, after both
  existed and before preflight, on `run-block` §4's terms for `/code-review`. **They were
  requested on Fable explicitly, `model: "fable"` on every agent call** — `0133`'s lesson,
  that an agent type brings its own model, applied — and the per-agent model the tooling
  reported is stated in *The review* below rather than assumed. The guard against a
  read-only reviewer writing anyway is mechanical and is in the evidence: the repository
  porcelain and a SHA-256 listing of every scratchpad file, before and after, showing no
  pre-existing file modified outside this session's own capture directories, nothing
  disappeared, and no new file this session did not author. Ultracode was **on** for both
  sessions; it authorised nothing by itself.
- **Supersedes / amends:**
  - **Applies `0136` decisions 1–5 without changing them.** Fable executed; the client is
    stdlib only and adds no dependency; the entry gained a required `host` and a strict
    `port`; `POST /sitl/preflight` exists and both write routes pre-flight after the guard
    and refuse three ways; `ERR_SITL_NO_TRANSPORT` is retired whole.
  - **Corrects one number in `0136` decision 4 and one in the brief's E6.** The gate
    record wrote *paths 29 → 30*, carrying `0133` decision 7's table forward; `0133`'s
    30 was the count **after** `P16-B`, so this block's base is **30** and the measured
    after is **31**. The brief's E6 says *30 paths served and frozen*; the measured count
    is 31. The +1 was right in both places; the absolutes were copied. Decision 7 below
    prints both sides.
  - **Discharges `0133` standing obligation 3 as `0136` amended it**: the census moved
    **66 → 68** (one retired, three coined), the sentence left `ERROR_HELP` in `0042`
    decision 3's order, both SITL posts' `400` description was re-trued, the literal pin
    was amended and renamed, and drill rows in `M17`'s shape were run (`M14`, `M14b`).
  - **Amends the brief's E2 spelling** from `client` to **`client_`** — a reading of what
    pytest does with `-k`, measured, not a change of what E2 proves (Deviation 1).
  - **Amends `0135` decision 1 row 9 in the code**, as `0136` decision 3 authorised: the
    double now acts on the AMS/TCP reserved word.
  - `0136` standing obligation 1 is discharged by this record, the evidence and the close.
- **Related:** `0136` (this block's gate — every determination below is that record's,
  applied), `0134` decisions 2, 4, 5 and 6, `0135` decision 1 and its hand-offs, `0133`
  decisions 2, 4 and 5 and standing obligations 3 and 4, `0132` decisions 1, 2, 4, 5, 6
  and 7 and standing obligation 3, `0131` decisions 1 and 7, `0130` decisions 1 and 3,
  `0128` decisions 2–4, `0042` decision 3, `0032` decision 1, `0080` decisions 2, 3 and
  5, `0085` decisions 2 and 3, `0060` (digests over stored blobs), `0020` decision 6,
  `run-block` §1, §3, §4, §5 and §7, blueprint §4 panel 5, §9.3 and §10.

---

## Context — measured at `68fb824` before the first edit, and at `82c4af9` at the resume

**Push state first.** The first session opened `ahead 3` with a clean tree — `6f6b503`
(the RC-4 verdict for `P16-C`'s push), `046c6c2` and `68fb824` (the brief and the row) —
with `origin/main` at `b62ebc4`, read by `git ls-remote`. This session opened `ahead 5`
(those three, the part-1 commit, the row), clean, `origin/main` unchanged. No pause file
exists, the ledger holds no live `### OPEN` entry, and `board.ps1 -Check` passed 171 rows.
The close is therefore in `PUSH` mode, owned by `close-block.ps1`, which carries those
five commits and this block's own out — the push that takes `6f6b503` out, as `0136`
standing obligation 1 describes.

**Preconditions, re-run by `precheck.py` before the first edit and captured with `HEAD`
and an empty porcelain beside it** (evidence section 1): **22 OK, 0 DRIFT**, the three
load-bearing facts (`F1`, `F2`, `F8`) among them. The block started from the state the
brief described.

**Line endings, before the first edit** (evidence section 2): `routes/sitl.py` CR=336 and
`test_envelope_freeze.py` CR=2446, CRLF; every other file in the write set LF; every one
stored LF in the index. Both CRLF files were edited at byte level (`rb`, `\r\n` needles,
`wb`) and end the block CRLF at **CR=412** and **CR=2616** with no mixed line (evidence
section 18); every LF file is still LF; every new file is LF and pure ASCII.

---

## Decision 1 — the envelope diff as applied: one path, two components, two files regenerated, two descriptions trued

`contracts/openapi.json` was edited **canonically** — the stored bytes were first shown to
equal `json.dumps(doc, indent=2) + "\n"`, the parsed document was edited, and it was
written back the same way; decision 7's census asserts the round trip on both sides.

- **`/sitl/preflight`**, `post` only, placed **directly after `/sitl/{job_id}/result`**:
  summary *"Pre-flight a registered simulation target"*; a `required` `requestBody` of
  `SitlPreflightRequest`; `200` → `SitlPreflightReport` with the description the brief
  fixes (*"... a target that could not be reached is reported here, not refused"*); `400`
  naming the guard's two codes **and no other**; `401`, `422`, `500` byte-for-byte
  `/sitl/deploy`'s, key for key. The pin
  `test_sitl_preflight_is_declared_in_the_sitl_deploy_shape` holds it to the sibling
  rather than to a copied literal, and asserts the pre-flight's three codes are **absent**
  from the new route's own `400`.
- **`components.schemas.SitlPreflightRequest`** and **`.SitlPreflightReport`**, each
  `{"$ref": "./schemas/<Name>.schema.json"}`, placed directly after `SitlRunResult` so the
  SITL entries sit together.
- **Both SITL posts' `400` description** re-trued in place, on `0131` decision 4's
  precedent, to name five codes in the order the write path refuses: the guard's two, then
  `ERR_SITL_TARGET_UNREACHABLE`, `ERR_SITL_TARGET_NOT_RUNNING`, `ERR_SITL_NO_EXECUTOR`.
  `test_both_sitl_write_routes_declare_the_refusal_they_produce` asserts the two
  descriptions equal, the five names in that order, and the retired name absent; drill
  `M21` un-trued one description and it fired.

**The two new schema files were generated, not typed**, exactly as `P16-B` generated its
pair — `$schema`, `title`, `description`, then every key `model_json_schema()` emits —
and **the two config files were regenerated** for `host`. The generator proved itself
first on two untouched generated files, byte-identical once CRLF is folded to LF, because
`LlmConfigRequest.schema.json` is CRLF in this checkout (evidence section 4). `SitlPreflightRequest`
is flat and joined the generated-pair tuple (fourteen); `SitlPreflightReport` carries
`$defs` (the closed step object with its two enums) and is held by a whole-dict,
both-direction pin instead, `0132` decision 6's local form — drill `M20` dropped `$schema`
from it and the pin fired.

## Decision 2 — the shapes as landed, and the points read from the record rather than decided

```
AdsTarget                          extra=forbid, frozen -- 0132 D2's shape plus one field
  transport   Literal["ads"]       unchanged
  id          str, pattern         unchanged
  ams_net_id  str, six octets      unchanged
  port        int                  Field(ge=1, le=65535, strict=True)   -- 0136 D5
  host        str                  REQUIRED, no default; four dot-separated decimal octets in the
                                   Net ID's own canonical grammar (_AMS_OCTET, fullmatch, 0-255),
                                   validated by the model; the schema declares string -- 0136 D3
  uniqueness  UNCHANGED            id, and (transport, ams_net_id, port); host is not in the key
  required    [transport, id, ams_net_id, port, host]   -- appended, not reordered

SitlPreflightRequest               extra=forbid, frozen; target_id: str = Field(min_length=1)
SitlPreflightStep                  extra=forbid, frozen; name in {connect, register, device_info, state};
                                   status in {ok, failed, skipped}; detail: str
SitlPreflightReport                extra=forbid, frozen; the fifteen fields the brief lists, in its order
                                   (target_id, ams_net_id, port, host, tcp_port, source_ams_net_id,
                                   source_port, steps, device_name, device_version, ads_state,
                                   ads_state_name, reachable, ok, guidance)
```

Every line of that is `0136` decisions 3–5 and the brief's *shapes* block, applied. The
guard function, the capability and the uniqueness check are **byte-untouched**: no hunk of
the diff from `68fb824` touches any of the three definitions, and each hashes identically
at the base commit and at `HEAD` (evidence section 11). Three things were **read from the
record rather than decided**, and are stated so the reading is reviewable:

1. **`host` refuses a leading zero, whitespace and a trailing newline** exactly as
   `ams_net_id` does — the brief fixes *"the `_AMS_OCTET` grammar, `fullmatch`"* and one
   spelling per address is what makes an exact string comparison honest. Fifteen refused
   forms and four accepted ones are pinned by name
   (`test_explicit_host_outside_the_ipv4_grammar_is_refused`, `..._canonical_ipv4_forms_are_accepted`).
2. **A strict `port` refuses JSON `false` by type**, not only by `ge=1` catching the `0`
   it used to become. The brief names `"851"`, `851.0` and `true`; `false` is the fourth
   case in the re-aimed test, and it is stated here because it is one refusal more than
   the brief enumerates, on the same rule.
3. **`host` is how a target is reached, not what it is** (`0136` decision 3), so two
   entries naming one AMS identity through two routers are still one controller and a
   `422` — pinned by `test_explicit_two_hosts_for_one_identity_is_refused_and_the_key_is_unchanged`,
   which also shows a different port with a different host is a different address.

**A stored list written before `host` existed reads as empty** — `0136`'s stated
consequence, fail-closed (`0132` decision 3) — and so does a list whose `port` is a
numeric string on disk now that the field is strict. Both are new parametrised cases of
the store-garbage test, so the direction is pinned rather than described.

## Decision 3 — the client as landed: one socket, header first, two source modes, and the two things the tests found

`backend/app/sitl/ams.py` is the wire layer — pure functions and constants, no I/O — and
every layout the brief's *The shapes* section writes out is implemented as written and
**pinned as bytes** against a hand-assembled literal in the `wire` group: the 6-byte
AMS/TCP header, the 8-byte registration request and its 14-byte response, the 32-byte AMS
header in its documented order, the six command payloads, the 49-byte symbol entry, the
ten codecs with their sizes and ADST ids, the twenty ADS state names, and every protocol
number against a written-down literal rather than against the module (`0135` decision 2's
lesson; drill `M18` changed a wire constant at its definition and the pin fired).

`backend/app/sitl/ads_client.py` is `open_ads_connection(target: AllowlistedTarget, *,
router_port: int | None = None)` over one blocking socket, `settimeout` on connect
(`CONNECT_TIMEOUT_S = 3.0`) and on every read (`REQUEST_TIMEOUT_S = 5.0`), a fresh invoke
id per request, and every reply read **header first**: an AMS error in the header raises
`AmsError` before `Result` is looked at (drill `M03`); a non-zero `Result` raises
`AdsError` before `length` is trusted (`M04`); a frame under 32 AMS bytes, over the 1 MiB
cap (`M06`), under a foreign reserved word, or carrying another invoke id (`M05`) is
`AdsProtocolError`. **Two exceptions to *foreign*, and they are the brief's, not this
block's:** a frame under the router-notification word `0x1001` or the get-local-Net-ID
word `0x1002` is read to its declared length and **discarded**, in `request()` and in
`register_with_router()` alike, and the wait for the reply continues — *"the client
sends neither and ignores a frame under either"*, the brief's shapes table. **The first
form of the client closed on both**; the review found it (finding 1, independently by
four lenses) and the code was put back to the fixed shape, pinned by
`test_client_a_router_note_or_a_get_local_netid_frame_is_read_and_discarded` and drilled
as `M26`. **The request deadline is per operation, not per read**: the socket timeout is
re-armed with the *remaining* budget before every read, so a peer that trickles bytes
cannot hold a request thread past `REQUEST_TIMEOUT_S`. The review found the first form
per-read only (finding 3): it satisfied the brief's *"settimeout on every recv"* and not
`0136`'s *"a deadline on every operation"*; both wordings hold now, pinned by
`test_client_a_trickling_peer_cannot_stretch_one_operation_past_the_deadline` and
drilled as `M27`. **The one branch on `host`** is `ipaddress.IPv4Address(host).is_loopback`
(`M07` inverted it and nine tests fired): over loopback the client sends the registration
frame first and adopts the Net ID and port the router assigns; over any other host it
registers nothing and uses the connected socket's own IPv4 address plus `.1.1` at
`PRODUCT_AMS_PORT = 32750`. `ROUTER_TCP_PORT = 48898` is read **at call time** through
`resolve_router_port()`, so a monkeypatched constant is honoured and no default froze the
number into a signature (pinned by `test_client_the_router_port_default_is_read_at_call_time`,
which also pins the signature: two parameters, `router_port` keyword-only, default `None`).

**Which errors close the connection is decided by which channel they travel in**, and
the tests pin it: a routing refusal (`AmsError`) leaves the connection open — the router
answered and can answer again; a protocol error or a timeout closes it — the stream can
no longer be trusted. The typed pair `read_symbol` / `write_symbol` is the recipe a real
runtime serves (info → handle → value → release), releases the handle on the way out
**without masking an exception already travelling**, and is exercised for every one of
the ten PLC types against the double.

**Two things the tests found in the first session, both fixed before any commit**
(evidence section 5):

1. **The connection lifecycle.** The first run of the new module stopped at its first
   failure: a connection reported open after its `with` block, because the context
   manager closed the socket and not the connection object. The assertion that found it
   is unchanged; `open_ads_connection` now closes the connection, or the bare socket when
   registration failed before a connection existed.
2. **The defect: the pre-flight misreported `tcp_port`.** The routes test asserted the
   report's `tcp_port` equals the port the double was bound on and read **48898**: the
   pre-flight had *copied* the router-port constant at import, so under the monkeypatched
   constant the connection went to the double and the report named the wrong port. A
   report that names a port the connection did not go to would send an engineer to check
   the wrong thing. Fixed by `ads_client.resolve_router_port()` and by reading the
   client's constants **through the module at call time** (`ads_client.REQUEST_TIMEOUT_S`
   likewise, so the guidance names the deadline actually waited). Drill `M23` re-applies
   the copy and the routes test catches it.

Two smaller catches in the same runs, both prose: the hygiene grep found the literal route
port in the client's own docstring (the sentence said *no route port* with the number in
it), and the node-granular token pin found the capability's bare name in the same
docstring's prose. Both sentences were reworded; neither pin was touched.

## Decision 4 — the pre-flight and the routes: four steps, a report that never raises, three refusals in a fixed order, no job row

`run_preflight(target: AllowlistedTarget, *, router_port=None) -> SitlPreflightReport`
runs `connect`, then `register` (over loopback) or `skipped` (over the network, the detail
naming the fixed source the frames will carry), then `device_info`, then `state`, and
stops at the first failure; `reachable` is every attempted step `ok`, `ok` is `reachable`
and the state is `RUN` (drill `M12` dropped the `RUN` check and the pin fired). It **never
raises for a target's failure** — a closed port, a silent listener, a peer that closes at
once, a router with no route, a wrong ADS port, a runtime in `STOP` are each a report —
and **never sends `Write` or `WriteControl`**: every command the double sees from it is
recorded and is `ReadDeviceInfo` or `ReadState` (`M22` added a `WriteControl` and the pin
fired). The guidance sentences are the brief's six, plus three generic fallbacks the brief
did not enumerate: an AMS error other than `0x6`/`0x7`, an ADS `Result` refusal, and a
malformed reply — each names the address and the code so a report never fails to say what
it saw. The non-loopback case ran on this machine's own address (`192.168.1.237`) rather
than skipping, and its guidance names the exact static route to add: the source Net ID
and this machine's address.

**A loopback timeout is blamed on the loopback setting only when it happened at the
registration step.** Silence *after* a successful registration cannot be the router's
AMS TCP loopback being off — the report's own `register` step just proved it on — so that
case says the router accepted the registration, forwarded the request to the Net ID and
heard nothing back, and names the static route the PLC must hold back to this machine
for the assigned source Net ID. The brief's sentence table keys the loopback sentence on
the host mode; this is the reading by step, found by the review (finding 9), pinned by
`test_preflight_a_loopback_timeout_after_registration_names_the_route_back_not_the_loopback_setting`
and drilled as `M28`. **The three generic sentences are pinned too** (the review found
them unpinned, finding 10): the malformed-reply sentence in the scripted-peer case, the
AMS-error and ADS-refusal sentences by
`test_preflight_the_generic_guidance_names_the_code_for_an_ams_error_and_for_an_ads_refusal`,
drilled as `M29`, `M31` and `M32`.

**The write path.** Both `deploy_sitl` and `run_sitl` call the guard, run the pre-flight
through `run_in_threadpool` (the product's established way, F12), and raise
`_refuse_after_preflight(report, ...)` — **not reachable** `ERR_SITL_TARGET_UNREACHABLE`
with the report as `detail`; then **not in `RUN`** `ERR_SITL_TARGET_NOT_RUNNING` with the
report; then **fine** `ERR_SITL_NO_EXECUTOR`, `detail` `None`, the message naming the id
and the row that replaces it (`P16-F` for deploy, `P16-G` for run). Drill `M14` collapsed
the first two and three pins fired; `M14b` dropped the report from `detail` and two
fired. `POST /sitl/preflight` (`preflight_sitl`) calls the guard, runs the same
pre-flight, and returns the report at `200` for a reachable and an unreachable target
alike, validated against its own generated schema from the live route.

**The guard is wired at three call sites now, not two.** `test_the_guard_is_wired_at_exactly_two_call_sites_one_per_write_route`
became `..._exactly_three_call_sites_one_per_route_that_reaches_a_target`, counted
textually and by AST (`preflight_sitl`, `deploy_sitl`, `run_sitl`, one each). The brief's
Method step 12 did not list this amendment; it is a pin that fired. Drill `M13` removed
the new route's guard call — minting the capability from the file with the id never
looked up — and three pins fired: the call-site pin, the token pin (a construction
outside the unit) and the routes test (an unknown id answered `200`).

**No job row, still.** `test_routes_no_job_row_is_created_by_any_of_the_three` points the
route module at a fresh store, drives the pre-flight route and both refusals on every
branch, and reads the jobs table: empty; the config file's bytes are unchanged. It
compares the data directory by name **ignoring sqlite's own `jobs.db-wal` and
`jobs.db-shm` sidecars**, which come and go with checkpoints and are nothing the routes
wrote — the first form of the test compared every name and saw them appear (evidence
section 5); the table count and the config bytes are the claim.

**The census moved in `0042` decision 3's order, and the order is on record.** The three
sentences went into `ERROR_HELP` and the retired one came out, `test_every_backend_code_has_a_sentence`
and its reverse were green while `test_the_census_is_not_vacuous` fired reporting
`assert 68 == 66` (evidence section 3, captured before the number moved); only then did
the pin move to 68. The retired code's quoted literal appears nowhere under `backend/app`
or `contracts`, and neither does the unquoted name — not even in a comment (evidence
section 13, both exit 1).

## Decision 5 — the double learned the handshake and stayed loopback-only

`protocol.py` gained the reserved words (`AMS_TCP_COMMAND`, `AMS_TCP_PORT_CONNECT = 0x1000`,
`AMS_TCP_PORT_CLOSE = 0x0001`), the two frame sizes, `FIRST_ASSIGNED_PORT = 32768`,
`decode_tcp_header()` returning `(reserved, length)` beside the existing
`decode_frame_header()` (now a one-line reader of the length alone), `decode_port_connect_request()`
and `encode_port_connect_response()`. `server.py`'s connection handler reads the reserved
word: `0x1000` with length 2 is answered with the double's own Net ID and a port — the
requested one when non-zero, else the next from 32768, allocated under the table lock in
`_assign_port()`; `0x0001` closes; any other non-zero word closes; `0` is exactly as
before. **Registration is optional**: an unregistered client is still answered (drill
`M24` made the double refuse one and the pin fired). `serve()` still takes no host, the
CLI gained no option, the one bind literal is still assigned once — `0134` decision 4 and
`0135` standing obligation 3 are untouched, and `P16-C`'s suite is green whole with the
new tests in its `frames` and `loopback` groups (drill `M17` had the double answer with
the wrong length and eight tests fired across both modules).

One point the brief left open was decided in flight, on `0135` decision 1's terms
(reversible, no public contract, not a safety-critical surface, the pinning test named):
**a registration frame whose length is not 2 closes the connection**, like any other
malformed frame — the brief fixes the good frame and the two close words, not a bad
registration. Pinned by the parametrised
`test_loopback_any_other_reserved_word_or_a_malformed_registration_closes_the_connection`
(lengths 3 and 0, and two foreign words).

## Decision 6 — the pins as they fired, and the one that stayed silent

| Pin | Before | After | What was seen |
|---|---|---|---|
| `test_the_census_is_not_vacuous` | 66 | 68 | **Fired** reporting 68 with both direction pins green, before the number moved (evidence section 3) |
| `test_declared_error_codes_are_each_deliverable` (`with_400`) | six routes | seven | **Fired** naming `('/sitl/preflight', 'post')` as the extra member (section 3) |
| `test_the_only_sitl_paths_are_the_three_the_record_authorises` | three paths | four, renamed `..._the_four_the_records_authorise` | **Fired** at index 1 — `'/sitl/preflight' != '/sitl/run'` — with the served-equals-frozen pin green in the same run (section 3) |
| `test_the_served_path_set_is_exactly_the_frozen_path_set` | 30 served | 31 | **Fired** as `served-not-frozen: ['/sitl/preflight']` while the contract still lacked the path (section 3) |
| the generated-pair tuple | thirteen | fourteen, `SitlPreflightRequest` | **Fired** on the regenerated config model before its file was rewritten (section 3) |
| `ALL_SCHEMA_FILES` | 25 | 27 | Adding the two entries **created** the validity check, which fired while the files did not exist (section 3) |
| the config `required` list, both directions | four names | five | **Fired** naming `host` as the extra item (section 3) |
| the producerless test for `/config/sitl` | four-field entry | five | **Fired**: the four-field entry is a `422` once `host` is required (section 3) |
| `test_the_guard_is_wired_at_exactly_two_call_sites_...` | two | three, renamed | Fired in the first session when the route was added; **that run was not captured to a file**. The claim rests on the amended pin passing and on drill `M13`, which removes the new route's guard call and is caught — stated as such rather than dressed as a capture |
| `test_explicit_port_lax_coercion_is_the_siblings_and_is_pinned_here` | three acceptances | re-aimed to four refusals, renamed | The test `0133` wrote to fail on exactly this record; it could not be collected until the retired import was gone, so it fired as a collection error first (section 3) and then by assertion once collected |
| `test_declared_status_codes_are_exactly_the_0027_set` | the `0027` set | unchanged | **Did not move** — absent from the FAILED list in the capture where `with_400` and the path pin fired (section 3), and decision 7's census prints `codes declared on the new path all already in the 0027 set: True`. Checked rather than assumed |

Two pins are **new** in `test_envelope_freeze.py` (the key-for-key comparison to
`/sitl/deploy`'s declaration, and the whole-dict both-direction pin for the two new
files); one is new in `test_sitl_route.py` (the pre-flight route's empty-list refusal
beside its siblings, its typed body refused four ways, `401` without the token). In
`test_sitl_interlock.py` three functions are new (the host grammar refused and accepted,
two hosts for one identity), three were re-aimed or renamed (the strict-port test, the
live-routes refusal — which now draws the pre-flight's first refusal against a closed
loopback port — and the call-site count), and two parametrised cases joined the
store-garbage test. Five are new in `test_ads_simulator.py` (one in `frames`, four in
`loopback`, one of those parametrised over four frames; 58 → 66 cases). The new module
holds **fifty-two** tests in five groups — forty-six at the part-1 commit, two added at
the drill, four after the review. (The review's finding 13 caught the first form of this
paragraph miscounting the simulator's and the interlock's additions.)

## Decision 7 — the additive-only arithmetic, and `API_VERSION` did not move

Re-derived by machine over `git show 68fb824:contracts/openapi.json` and the working
tree, both first shown to round-trip `json.dumps(indent=2) + "\n"` byte-identically
(evidence section 19):

| Measure | Base `68fb824` | After | Verdict |
|---|---|---|---|
| paths | **30** | **31** | ADDED — `/sitl/preflight` |
| `components.schemas` | 38 | 40 | ADDED — `SitlPreflightRequest`, `SitlPreflightReport` |
| operations | 35 | 36 | ADDED — the `post` |
| declared response codes | 139 | 144 | ADDED — the five on the new path |
| operations with a `requestBody` | 17 | 18 | ADDED — the `post` |
| `with_400` | 6 | 7 | MOVED — by the new operation alone |
| `required` lists / entries in the document | 3 / 5 | 3 / 5 | SAME (the entry's five-name list lives in the schema files, not here) |
| existing operations whose declaration changed | — | 2 | the two SITL posts, `400` **description only**, content unchanged |
| existing `components.schemas` entries changed | — | 0 | — |
| every removal counter | — | 0 | — |
| `info.version` / `API_VERSION` | 1.0.0 | 1.0.0 | **did not move**; `backend/app/version.py` is untouched |

Every **delta** `0136` decision 4 predicted is the delta measured. The two **absolutes**
it wrote for paths (29 → 30) were `0133`'s, one block stale; the header above says so.

---

## Decision 8 — the points decided in flight, each with the test that pins it

Beyond the shapes the brief fixes, these came up. Each is **reversible**, **adds no public
contract**, and touches **none** of `run-block` §5's surfaces in a way the brief did not
already fix, so `V1_SLICE_MASTER_PLAN.md` §6.4's latitude applies — on its own terms,
which require naming the test that pins the choice and recording it.

| # | The point the brief leaves open | Decided as | Pinned by |
|---|---|---|---|
| 1 | How much a symbol-info request offers to read. | **`SYMBOL_INFO_READ_LENGTH = 1024`** — a runtime answers with the entry's own length, the double refuses a read shorter than the entry, and 1024 is what its own tests offer. | `test_wire_every_protocol_number_is_the_documented_one` (as a literal) and the by-name forms test |
| 2 | Whether the AMS header's own `data_length` word is checked against the bytes that followed it (the brief's frame-reading rule names three conditions). | **Yes** — a disagreement is `AdsProtocolError` and closes; a reader that trusted the TCP length alone would hand a decoder bytes nobody declared. | `test_client_a_reply_whose_header_length_disagrees_with_its_bytes_is_a_protocol_error` — added in this session at the drill, for a check the code made and the brief did not list; drill `M25` |
| 3 | Which client errors close the connection. | **Routing refusals leave it open; protocol errors and timeouts close it.** | `test_client_every_refusal_arrives_in_its_channel_as_its_exception` (`is_open` after `0x7`), `test_client_a_reply_to_another_invoke_id_is_a_protocol_error_and_closes`, the misframed-reply cases |
| 4 | The helper functions the brief does not name: `is_loopback_host`, `resolve_router_port`, `connect_to_router`, `register_with_router`, `network_source_address`, `source_address_for`, `AdsConnection.request` and the raw `read` / `write` / `read_write`. | **Module-level, public** — the pre-flight composes them step by step so each step can be reported separately, and the tests reach the raw forms to drive `0x702` and `0x701`. | The hygiene AST pin counts `connect_to_router` among the seam names; `-k client_` drives each |
| 5 | The `-k` token for E2. | **`client_`** (Deviation 1). | `test_hygiene_the_five_groups_partition_this_module_exactly`, which collects each group in a subprocess |
| 6 | Guidance for failures the brief's six sentences do not cover. | **Three generic sentences** — an AMS error other than `0x6`/`0x7`, an ADS refusal, a malformed reply — each naming the address and the code. | The malformed-reply sentence asserted in the scripted-peer case of `test_preflight_never_raises_for_a_target_failure_and_never_sends_a_write`; the other two by `test_preflight_the_generic_guidance_names_the_code_for_an_ams_error_and_for_an_ads_refusal`; drilled `M29`, `M31`, `M32`. The review found the first form of this row naming a test that pinned none of the three (finding 10) |
| 7 | What the double answers to a registration frame of the wrong length. | **Close** (decision 5). | the parametrised close test in `test_ads_simulator.py` |
| 8 | Whether the no-job-row comparison sees sqlite's WAL sidecars. | **Ignored by name**; the table count and the config bytes are the claim. | `test_routes_no_job_row_is_created_by_any_of_the_three` |
| 9 | Whether the network mode is observable at all over loopback (drill `M08` escaped: own and peer are the same string on `127.0.0.1`). | **Pinned through a loopback alias** — a listener on `127.0.0.2` reached from `127.0.0.1` tells the socket's own address from the peer's; both CI legs bind the whole `127/8` block. | `test_client_the_network_source_is_the_sockets_own_address_and_not_the_peers` — added in this session at the drill; `M08` re-run and caught |
| 10 | JSON `false` for `port`. | Refused by type (decision 2). | the re-aimed strict-port test |
| 11 | `NETWORK_NET_ID_SUFFIX = ".1.1"` as a named constant, and `_HOST_OCTET_COUNT = 4` beside `_AMS_OCTET_COUNT`. | Named, so no bare literal decides an address. | the wire literal pin; the host grammar tests |
| 12 | Whether the request deadline bounds each read or the whole operation — the brief says *settimeout on every recv*, `0136` says *a deadline on every operation*. | **Per operation**: the socket timeout is re-armed with the remaining budget before every read, which is both. Found per-read by the review (finding 3). | `test_client_a_trickling_peer_cannot_stretch_one_operation_past_the_deadline`; `M27` |
| 13 | Which sentence a loopback timeout gets when the registration already succeeded — the brief's table keys the loopback sentence on the host mode alone. | **By step**: the loopback-setting sentence only for silence at `register`; afterwards the route-back sentence naming the assigned source Net ID. Found by the review (finding 9). | `test_preflight_a_loopback_timeout_after_registration_names_the_route_back_not_the_loopback_setting`; `M28` |
| 14 | How the non-loopback test decides a runner *has* an address to bind. | **Resolve, then bind**: the helper returns the first non-loopback address a listener actually binds, so a name resolving off-interface skips (naming what it looked for) rather than erroring. One conditional skip, still. | `own_non_loopback_ipv4` and the skip message (review finding 12, refuted as hypothetical and hardened anyway) |

**One shape the brief fixed was changed by the first form of the code and put back by the
review — the two router words (Decision 3, review finding 1).** Nothing in the table
above is such a shape.

---

## The mutation drill — three runs, thirty-two mutations, one escape that became a pin

Every new pin was broken once at **byte level**, run against the check meant to catch it,
restored from the captured bytes and verified by SHA-256, with the bytecode caches deleted
before every run (`0135`'s harness). The drill ran **three times**, and all three
captures are in the evidence (section 20) rather than only the last:

1. **The first run, over the part-1 commit: twenty-five rows, twenty-four caught, one
   escaped.** The brief's nineteen (`M01`–`M19`) and six the first session added — the
   report dropped from the refusal's `detail` (`M14b`), `$schema` dropped from the
   generated report file (`M20`), one `400` description un-trued (`M21`), the pre-flight
   sending `WriteControl` (`M22`), the copied router-port constant that was the in-flight
   defect (`M23`), and the double requiring registration (`M24`).
2. **`M08` re-run against the pin its escape produced, plus `M25`: two of two.**
3. **The final run, over the finished code after the review: thirty-three rows, thirty-three
   caught** — the first run's twenty-five, `M25`, and seven for the pins the review
   produced: the router words no longer skipped (`M26`), the deadline per read again
   (`M27`), the loopback sentence for both timeouts (`M28`), the malformed-reply guidance
   deleted (`M29`), `timeout=None` at the connect with the keyword still present (`M30`),
   the AMS-error guidance emptied (`M31`), the ADS-refusal guidance deleted (`M32`).

**`M08` escaped in the first run, and it taught something.** The mutation derives the
network source Net ID from the peer's address instead of the socket's own (`getpeername`
for `getsockname`). Every test drives the double on `127.0.0.1`, where the two are the
same string, so no assertion could tell them apart — the pin was blind to exactly the
mutation it was written for. The fix is a **test**, not a relaxation: a listener bound on
the loopback alias `127.0.0.2` is reached from `127.0.0.1`, so a source derived from the
peer reads `127.0.0.2.1.1` and the right one reads `127.0.0.1.1.1` — the address a PLC's
static route must name. Measured on this machine before the test was written (`own
127.0.0.1 peer 127.0.0.2`); both CI legs bind the whole `127/8` block. The escape is left
standing in the first run's capture rather than edited out. Same shape as `0133`'s `M17`
and `P16-A`'s `M09`: a pin that cannot see the thing it is meant to check. (The review's
finding 14 read the brief's mutation 8 as the entry's own Net ID octets rather than the
peer's address; both skeptics refuted it — *the target's octets* is the peer — and the
entry-octets variant would be caught by the existing own-address test in any case.)

**`M30` is the review's finding 11 made a drill row**: the hygiene pin had recorded only
that a `timeout` keyword was *present* on the connect, so `timeout=None` passed it; the
pin now reads the keyword's AST value and requires the name `CONNECT_TIMEOUT_S`, and
forbids `setblocking(` and `settimeout(None` anywhere in the module.

---

## The review — findings, skeptic votes, and what was done with each

Run under the Workflow tool after the diff and the draft of this record existed and
before preflight, under the standing read-only ruling (`0134` decision 5): six read-only
lenses — records and bounds; wire-layout fidelity; safety; mechanics; whether the tests
pin; facts and claims in this record — each capped at four findings, then two skeptics
per finding, one told to refute the mechanism and one told to refute on scope and
records, each defaulting to *refuted* where the brief leaves the point open.
**Thirty-six agents, twelve minutes, fifteen findings: eight stood 2/2, one stood 1/2,
six were refuted by both.** Every agent call passed `model: "fable"`, and every one of
the thirty-six per-agent meta files and transcripts reports `claude-fable-5-1` — read
from the tooling, not assumed (evidence section 22). The guard around the fan-out: the
repository porcelain listed the same three paths before and after with nothing staged,
and the SHA-256 listing of the scratchpad shows no pre-existing file modified outside
this session's own capture directories, nothing disappeared, and no new file this session
did not author. Every finding was dispositioned by this session by hand.

| # | Lens | Finding | Votes | Disposition |
|---|---|---|---|---|
| 1 | records | The client closes on a `0x1001`/`0x1002` frame where the brief's shapes table fixes *ignores a frame under either*; the draft record listed no such change. Reproduced with a scripted peer. | **2/2** | **Fixed in the code, to the brief's shape** (Decision 3): a frame under either router word is read to its declared length and discarded, in `request()` and `register_with_router()`; every other foreign word stays a protocol error. Pinned by `test_client_a_router_note_or_a_get_local_netid_frame_is_read_and_discarded`; drill `M26`. The same defect was found independently by lenses 2, 4 and 6 (findings 2, 4, 6). |
| 2 | wire | As 1. | **2/2** | As 1. |
| 3 | safety | The request deadline is per `recv`, not per operation: a peer trickling one byte every 1.2 s made the registration *return* after 16 s on a 5 s socket, and a 1 MiB reply could pin a thread-pool slot for days. | **2/2** | **Fixed** (Decision 3): the socket timeout is re-armed with the remaining budget before every read. Pinned by `test_client_a_trickling_peer_cannot_stretch_one_operation_past_the_deadline`; drill `M27`. Finding 8 raised the same mechanism under the mechanics lens and was refuted by both its skeptics as the brief's specified per-read shape; both readings are on record, and the fix satisfies both wordings. |
| 4 | safety | As 1. | **2/2** | As 1. |
| 5 | safety | The host grammar admits `0.0.0.0`, `255.255.255.255`, `224.x` and `0.x`, which `is_loopback` classes as network; on Linux a connect to `0.0.0.0` reaches the local router in the unregistered mode. | 0/2 | **Refuted**: the grammar is `0136` decision 3's, verbatim, and the brief's own refusal list; a narrowing is a record. Named in *What this record does NOT decide* so its absence is not read as an oversight. |
| 6 | mechanics | As 1, rated high: a real router emits `0x1001` on state changes, and `P16-G`'s long-lived connection would drop. | **2/2** | As 1. |
| 7 | mechanics | The write-side codecs coerce silently: `BOOL` packs any non-empty string as true, `STRING` truncates, and an out-of-range integer raises `struct.error`, which is not an `AdsClientError`. | 0/2 | **Refuted; handed to `P16-G`**: no product caller passes a route value to `write_symbol` in this tree, and Method step 3 fixes the codecs as the double's mirrored. The hand-off below says what the executor must do before calling it. |
| 8 | mechanics | As 3, rated low. | 0/2 | Refuted as the specified shape; fixed anyway under 3, and stated. |
| 9 | mechanics | A loopback timeout after a successful registration is blamed on the loopback setting the report's own `register: ok` step just disproved. | **1/2** | **Fixed** (Decision 4): the loopback-setting sentence only for silence at `register`; afterwards the route-back sentence naming the assigned source Net ID. Pinned by `test_preflight_a_loopback_timeout_after_registration_names_the_route_back_not_the_loopback_setting`; drill `M28`. The refuting skeptic is right that the brief's table keys on host mode; Decision 8 row 13 states the reading by step. |
| 10 | pins | The three generic guidance sentences are unpinned, and Decision 8 row 6 named a test that pins none of them; deleting a branch passes every test. | **2/2** | **Fixed in the tests**: the malformed-reply sentence asserted in the scripted-peer case; a new test for the AMS-error and ADS-refusal sentences; drills `M29`, `M31`, `M32`; row 6 corrected. |
| 11 | pins | The connect deadline is pinned by keyword *presence*, not value: `timeout=None` passes; a cleared read deadline shows up as a CI hang rather than a red. | **2/2** | **Fixed in the tests**: the keyword's AST value must be the name `CONNECT_TIMEOUT_S`, and `setblocking(` / `settimeout(None` are forbidden in the module; drill `M30`. The hang half is closed by finding 3's fix: a cleared per-read deadline now fails the trickling-peer test instead of hanging. |
| 12 | pins | The non-loopback skip tests resolvability, not bindability: a runner whose name resolves off-interface errors instead of skipping. | 0/2 | **Refuted as hypothetical, hardened anyway**: `own_non_loopback_ipv4` now returns the first non-loopback address a listener actually binds, so the skip (still the one the brief permits) fires with the address named where a bind would have errored — a CI error where a skip was meant would halt the close. |
| 13 | claims | Decision 6's per-module counts were wrong (four new in the simulator, not five; the interlock's additions muddled). | **2/2** | **Fixed** (Decision 6, wording). |
| 14 | claims | Drill `M08` is not the brief's mutation 8. | 0/2 | **Refuted**: *the target's octets* is the peer's address, which is `M08`; the entry-Net-ID variant is caught by the existing own-address test. Stated in the drill section. |
| 15 | claims | The brief is modified in the working tree and the record does not say so; the brief's path is not in its own write set. | 0/2 | **Refuted**: Method step 15 instructs the rename and `staged-check` allows a brief's own path by construction (`brief_check.py`'s `brief_rel`). One sentence added to Deviations anyway. |

**What the review cost and bought.** Of the nine findings that survived at least one
skeptic, seven changed a file: one shape the brief fixed and the first form of the code
had silently changed, on the very surface `P16-G`'s executor will inherit; a deadline
that bounded each read and not the operation; a guidance sentence the report itself
contradicted; three sentences and one deadline nothing pinned; two wrong counts in this
record. The refuted findings were not worthless either: 5 and 7 are named as later
records' and `P16-G`'s work respectively, and 12 hardened a skip.


---

## The close — push 1 red on `windows-latest`, the cause proven, the fix drilled, push 2

`close-block.ps1` ran preflight (ten gates, exit 0), opened `P16-D push 1`, pushed the
eight local commits and watched run `33647658164`: **`ubuntu-latest` green, the C# leg
green, `windows-latest` red on one test** —
`test_hygiene_the_three_new_modules_and_this_one_are_pure_ascii_and_lf`, asserting
`ams.py`, with 2036 of 2037 tests passed. The script halted by design, left the ledger
entry `OPEN` with the failure detail and recorded that in a local-only commit; nothing
was ticked.

**The cause, proven locally before anything was changed** (evidence section 27): the pin
asserted `b"\r" not in raw` over the three new modules and its own file — the
*working copy's* line endings, which the brief's F15 says in terms are the checkout's
doing and not the tree's. A `windows-latest` checkout under `autocrlf` holds CRLF;
`ubuntu-latest` holds LF; the authoring checkout holds the new files LF because the
tools that wrote them did, and preflight ran there. Converting the four files to CRLF in
place reproduced the failure line for line, and the bytes were restored by SHA-256.

**The fix is the pin, not the code**: it now asserts pure ASCII and **consistent** line
endings — all LF or all CRLF, no mixed file, no lone CR — which either checkout passes;
the stored form stays LF, measured by `git ls-files --eol`. The drill forced a second
step: the first fixed form asserted only *no lone CR*, and one CRLF line inserted into
the LF `ams.py` (`M33`) walked through it — every CR was followed by LF — so the
consistency check was added and the drill re-run. Four ways in the end: the CRLF copies
(pass), the mixed file (`M33`, caught), one non-ASCII byte (`M34`, caught), one bare CR
(`M35`, caught). Registered as **`DEF-65`** in the outline, closed in the same
block, because a test that encodes a checkout property is a repository lesson and not
only this block's: preflight never runs against CI's checkout, so CI's checkout is the
one flipper preflight cannot see. The push-1 ledger entry is superseded with its text
intact (the `P8R-B push 1` precedent) and the block closed on `P16-D push 2`.

## Deviations from the brief, each with its reason

1. **The E2 group token is `client_`, not `client`.** pytest matches `-k` against the
   module's own name as well as the test names, and this module's name contains
   `client`, so `-k client` selects **every** test in the file — measured by collection
   before the group was named (the whole module and `-k client` collect the same count;
   `-k client_` collects the fifteen `test_client_*` tests and nothing else). E2's proof was
   run under both spellings and both are in the evidence.
2. **The interlock's call-site pin moved from two to three** and was renamed; Method step
   12 did not list it. The pre-flight route reaches a target — read-only, but over the
   network — so it calls the guard first, and a pin that counts call sites has to know.
3. **`SYMBOL_INFO_READ_LENGTH = 1024`** was decided in flight (decision 8 row 1).
4. **A defect was found and fixed in flight** (decision 3): the pre-flight copied the
   router-port constant and misreported `tcp_port`. Never committed; drilled as `M23`.
5. **Thirteen mutations beyond the brief's nineteen** (`M14b`, `M20`–`M32`) and one escape
   turned into a pin; the brief's list is a floor. Six tests were added in the second
   session — two at the drill (decision 8 rows 2 and 9), four after the review — so the
   module holds fifty-two tests, not forty-six.
6. **The no-job-row test ignores sqlite's own sidecars by name** (decision 8 row 8).
7. **Two sessions.** The brief assumes one; the operator paused a green intermediate state
   at the five-hour limit and the block resumed from the part-1 commit. Every capture that
   could not be reproduced afterwards was taken in the first session and embedded.
8. **Three proofs read the staged diff and are vacuous with the code committed.** E5's
   guard grep, E11's dependency grep and E12's weakener sweep all read `git diff --cached`;
   with the block's code at `65323e1` the staged set at evidence time is the record. Each
   is shown as written **and** in the range form from the base commit, which is the one
   that answers, and E12 additionally reads the four new files whole.
9. **F22's rederive now hits a gitignored bytecode cache** of the new test module. The
   test composes the environment name from two halves so a source grep cannot match it;
   CPython folds the two constants at compile time and the `.pyc` holds the joined name.
   Re-run with the caches cleared and with `--include=*.py`, both exit 1 (evidence section
   14). A repository trap worth remembering, not a product hit.
10. **A type-checker suppression comment was written into the new test module and removed
    before any commit**, replaced by `monkeypatch.setattr`. E12's sweep exists for exactly
    this; it was re-run on the committed diff and on the files whole and finds nothing.
11. **`MILESTONE_2_MASTER_OUTLINE.md` gains one entry, `DEF-65`** (*The close*): a defect
    that reached `origin/main` — a pin that encoded the checkout's line endings — found
    by CI and closed in the same block. The defect found in flight before the part-1
    commit (the copied router-port constant) never reached a commit and takes none.
12. **The client's docstring** does not spell the capability's name — the token pin fires
    on prose — and says *no route port* without the number, because the hygiene grep
    fires on the literal. Both rewordings were caught by pins, not decided.
13. **The brief's own write-set placeholder was renamed**, as its Method step 15 instructs,
    so `docs/plans/v2/P16-D.md` is in the block's closing commit; `staged-check` allows a
    brief's own path by construction (review finding 15).
15. **One pin rewritten after push 1 went red** (*The close*, `DEF-65`): the line-ending
    assertion over the new files says *consistent, all LF or all CRLF, no lone CR* rather
    than *no CR*, and is renamed to say so. A test change only; the stored bytes of every
    file are unchanged.
14. **Three review-driven changes to the client and the pre-flight after the part-1
    commit**: the two router words skipped (the brief's shape restored, Decision 3), the
    deadline made per operation (a tightening both the brief's and `0136`'s wordings
    accept, Decision 3), and the loopback timeout sentence keyed by step (a reading of the
    sentence table, Decision 4). Each is pinned and drilled; none adds a public contract.

## What this record hands the rows that follow, as facts

No `P16-F`, `P16-G`, `P16-I`, `P16-J` or `P16-K` brief exists, so these live here until
each is authored (`0085` decision 3), and the evidence says so.

- **To `P16-G`:** the typed surface is `open_ads_connection(target)` — the capability,
  never an address — yielding `AdsConnection` with `read_symbol(name)` / `write_symbol(name,
  value)` for the ten types, `read_state()`, `write_control(state)`, `get_handle` /
  `read_by_handle` / `write_by_handle` / `release_handle`, `symbol_info`, and `request()`
  for anything else. A connection lives for one `with` block; a timeout or protocol error
  closes it and the next call raises `AdsClientError`. The executor calls
  `require_simulation_target` **again at lease time** (`0132` standing obligation 3) and
  the pre-flight is already on the write path in front of it. The cycle counter is the
  double's `TwinCAT_SystemInfoVarList._TaskInfo[1].CycleCount` (`0135`), readable by name.
  **`write_symbol` takes a typed Python value and validates nothing about JSON-typed
  input** — a non-empty string for a `BOOL` is truthy, an out-of-range integer raises
  `struct.error`, which is not an `AdsClientError` — so the executor coerces and checks a
  case's value against the symbol's type *before* calling it (review finding 7, refuted
  here as that block's). A router-notification frame arriving mid-request is skipped, so a
  long-lived connection survives a router state change.
- **To `P16-F`:** `ERR_SITL_NO_EXECUTOR` on `/sitl/deploy` is the refusal its staged deploy
  replaces; `_refuse_after_preflight(report, nothing_to_hand_it)` is the shape it inherits,
  and whether a deploy may proceed against a stopped runtime (relaxing `NOT_RUNNING`) is
  its record's, as `0136` said.
- **To `P16-I`:** the connection test is `POST /sitl/preflight` with body `{"target_id"}`
  and its `SitlPreflightReport` is the thing to render — `steps[]` with `name`/`status`/
  `detail`, `reachable`, `ok`, `guidance`; the registration form gains `host`, prefilled
  `127.0.0.1` beside the `851` prefill (a prefill, never a stored default); the three
  `ERROR_HELP` sentences already describe the three refusals.
- **To `P16-J`:** with the double started on `48898` and `host 127.0.0.1` registered, the
  installed product registers with it over loopback and the pre-flight reports `ok`; the
  drill therefore exercises the registration path end to end without a router present.
- **To `P16-K`:** the two bench facts `0136` decision 6 names, unchanged. Add the
  static route on the bench PLC **by hand, before the pass, from the report's own
  sentence** — it names *this machine's IPv4 plus `.1.1`* at *this machine's address*, and
  the source AMS port is the fixed `32750`. Whether a TwinCAT ≥ 4024.5 router accepts the
  `0x1000` handshake from this client is a finding of that drill, not a defect here.

## What this record does NOT decide

- **Deploy, run, an executor, a `sitl_run` task.** `P16-F` and `P16-G`; both write routes
  end in `ERR_SITL_NO_EXECUTOR`.
- **Notifications, sum-up commands, upload streams, secure ADS, host names, IPv6, DNS,
  keepalive, pooling.** Each an addition under a later record; the client speaks what the
  double answers and nothing more.
- **Any route-adding operation.** The product reports the route and never adds one; the
  discovery pin's alternation is the tripwire.
- **A `router_port` for a drill machine that runs TwinCAT.** A record, not a knob.
- **The lax `gt=0` siblings elsewhere.** `0136` decision 5 named the consistency sweep a
  candidate row; nothing here touches them.
- **Whether `host` should refuse the unspecified, broadcast and multicast IPv4 values**
  (`0.0.0.0`, `255.255.255.255`, `224.0.0.0/4`) that the four-octet grammar admits. The
  grammar is `0136` decision 3's verbatim; a narrowing is a later record's (review
  finding 5).
- **`0085` decision 2's context-reset precondition after this block:** no `P16-F` or
  `P16-G` brief exists, so the boundary after this session is a fresh process, not a reset.

## Standing obligations this record opens or leaves standing

1. **`close-block.ps1` owns the close** — preflight, the ledger entry before the push, one
   push carrying the five earlier local commits and this block's own, one blocking watch,
   the tick, and the RC-4 verdict committed local and unpushed. Nothing here is ticked by
   hand.
2. **The evidence file** `docs/verification/evidence/v2-p16d-ads-client-and-preflight.txt`
   is machine-written and verified structurally before it is committed, and this record's
   review section is filled from it.
3. **`P16-G`'s brief, when authored, cites decision 8 rows 1–4 and the hand-off above**;
   `P16-I`'s cites the pre-flight address and the report's fields; `P16-K`'s carries the
   hand-added static route as a scripted step before the pass and the loopback-registration
   acceptance as a finding to record — `0136` standing obligation 2, restated with what now
   exists.
4. **`0133` standing obligation 4 stands** (5.0.0's OPC-UA member amends the one-member
   pins and adds its own address key); that member's record also decides whether it reuses
   `host` or adds its own endpoint field.
5. **The double's loopback-only construction stands** (`0134` decision 4, `0135` standing
   obligation 3): a handshake was added and no host; a host parameter halts to `0134`.
6. **No ahead-count is stated here.** Re-derive it with `git status -sb`; this record is
   written before its own commit and any number would be stale by it.
