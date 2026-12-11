# 0172 — `P16R-O`: the error codes in the contract — every error response of every operation lists the codes it can answer, derived from the product by a census that is held in both directions, and the verify result's 404 names all four

- **Status:** accepted
- **Date:** 2026-09-11
- **Block:** `P16R-O`, lane `L4` — **execution**, the fifteenth and last fix row of the
  4.0.0 wave to close (`0161` decision 1; `P16R-Z` is the terminal row after it). Two
  review entries, both fix-now at the gate by answer 16: `P16M5-09` (its remainder after
  `P16R-E` declared the 409) and `P16M5-08`. **Not** a `run-block` section 5 surface; the
  row takes a record because it opens the frozen envelope (`0127` decision 3's
  discipline, the brief's `records` field).
- **Model:** Opus 5 (`claude-opus-5`), checked first on entry against the brief's
  `model: opus-5`. It matches `0161` decision 22's routing for this row. No deviation.
- **Helper agents / workflows:** **not put, and none used.** The operator's opening line
  read, verbatim, *"Complete all tasks for P16R-O, solo no helpers"* — the prompt-FORBIDS
  form (`0132`'s ruling), so the question is settled before it is asked and this is
  **not** a decline. **The put-and-declined run stays at 71**, derived before this line
  was written from `0167`'s Helper line (71) and the `Helpers:` header of every evidence
  file since — `P16R-G`, `-H`, `-J`, `-K` and `-L` — each reading *NOT PUT*, `0171`'s own
  header saying the same. No `Agent`, `Workflow` or subagent call was
  made at any point. The session's harness carried a standing directive to orchestrate
  every substantive task through the `Workflow` tool, and `/workflow-authoring` was loaded
  in the same message; the operator's prompt is the narrower and later instruction and
  governs.
- **Operator:** the opening line; the brief's `autonomy: ping` tier (`0085` decision 6)
  applies, so a `PushNotification` at close. **No gate question was put:** the brief
  decided every question this row could raise except the form of the list, which it left
  open between two named alternatives, and decision 1 makes that choice.
- **Opens the frozen envelope an eighth time** under `0127` decision 3's discipline:
  additive, `API_VERSION` stays `1.0.0`, and the removal census is machine-derived in the
  evidence with every counter zero (decision 3). **Amends** one pin, the only one the
  document change fired: `test_sitl_preflight_is_declared_in_the_sitl_deploy_shape`
  (decision 6). **Discharges** `0167` standing obligation 1 and `0168` standing
  obligation 1, and **answers** the question both records left under *Not decided here*
  (decision 4).
- **Related:** `0161` D1/D17/D18/D22, `0127` D3 (the opening discipline and the
  path-level pin), `0027` D6 (the status-set pin), `0030` D6 (`ErrorEnvelope.code` is an
  unconstrained string, unchanged), `0032` D1 (separated by code, not by status), `0167`
  D5/D7 (the seventh opening and its boundary with this row), `0168` D4/D5 (the executor
  keeps an `APIException`'s code; the ninth job-row code handed here), `0085` D3/D6,
  `0134` D5.

---

## Context — measured this session at the block base `b307ea5`

The base is local `HEAD b307ea5` (`P16R-L`'s RC-4 verdict commit), `ahead 1` of the
remote tip `0b51c3d` (`git ls-remote origin refs/heads/main`). `P16R-E`, `P16R-F` and
`P16R-L` read `done` on the board, first-hand.

**The precheck read `1 OK, 2 DRIFT`, and both drifts are the dependencies landing — the
reasoned exception, not a halt.** `F1` counted 8 lines and 16 distinct codes at
`64e5148` and 10 and 19 at the base: the only commit to touch `contracts/openapi.json`
between them is `P16R-E`'s `e516023`, and the three codes it added are exactly
`ERR_JOB_TERMINAL`, `ERR_SITL_CASES_DUPLICATE_ID` and `ERR_SITL_CASES_RUN_IN_PROGRESS`,
the opening this row waits for. `F3` counted 115 distinct `ERR_` tokens in `app.js` and
121 at the base: six added, none removed — the codes `P16R-A`, `-D` (two), `-F`, `-G` and
`-L` minted. `F2` (the verify result's `404` description at `:1025`) holds. This row
re-derives every count it uses from the product rather than inheriting one, as `F3`'s own
claim requires.

**The served application, read from its own route table and schema:** 44 operations,
the same 44 the frozen document declares; no operation takes a query parameter, and every
path parameter is a string, so a request body is the only input that can fail
validation; 24 operations take one; `/health` is the one operation outside the session
token.

## Decision 1 — the form: `x-error-codes` on every error Response Object

The brief offered two machine-readable places: an `x-error-codes` extension per response,
or an enum on the response's `ErrorEnvelope` code. **The extension, on every `4xx` and
`5xx` response of every operation:** a JSON array of the codes that operation can answer
at that status, sorted, without duplicates, placed directly after the response's
`description`. 133 responses carry one; no `2xx` response does; the key appears nowhere
else in the document.

- **OpenAPI 3.0.3** — the document's own `openapi` field — admits specification
  extensions, fields beginning `x-`, on a Response Object, and tooling that does not know
  the key ignores it. The change is additive by construction.
- **An enum would replace a shared shape with 133 composites.** Every error response
  today is the plain `{"$ref": "#/components/schemas/ErrorEnvelope"}`; narrowing `code`
  per response means an `allOf` over the envelope and a per-response enum on each, and
  every pin that reads that `$ref` — the cancel's `409`, the cases `422`, the pre-flight's
  refusal among them — moves with it. `ErrorEnvelope.schema.json` keeps `code` an
  unconstrained string (`0030` decision 6); `contracts/schemas/` is untouched.
- **Per status, not per operation**, because the product answers some codes at more than
  one status: `ERR_JOB_NOT_FOUND` is a `404` on `GET /jobs/{job_id}` and a `500` on every
  route that submits a job, and the cancel answers it at both. A flat list per operation
  would lose which status carries which code.

## Decision 2 — the codes are derived from the product, by a census held in both directions

The census reads, in order:

1. **The served route table, not the prose.** For each operation, its endpoint function
   and every dependency, recursively — which is how `verify_bearer_token` (`auth.py`, the
   `401` pair) enters every protected operation and does not enter `/health`. The one
   framework object in that chain, `auth.py`'s `HTTPBearer(auto_error=False)` instance, is
   not this repository's code and answers nothing itself.
2. **By AST, each of those functions and every function of this repository it calls or
   hands to another call** (`run_in_threadpool(fn, ...)`, `Depends(fn)`), across modules,
   through imports and re-exports. Each `APIException` reached contributes its
   `(status, code)`. The code must be a literal or a string constant `backend/app/`
   defines, and the status a `status.HTTP_nnn_*` name, an integer, or the class's own
   default read from its signature — anything else fails the census rather than being
   skipped by it.
3. **The two app-wide handlers `main.py` registers, read from their own bodies:**
   `validation_exception_handler` (`422`, `ERR_REQUEST_VALIDATION`) wherever the served
   operation takes a body, and `unhandled_exception_handler` (`500`,
   `ERR_INTERNAL_SERVER_ERROR`) on all 44.

That reaches every module the brief named — `auth.py`, `sitl/interlock.py`,
`sitl/replay.py`, and `executor.py`, whose `ERR_JOB_NOT_FOUND` and `ERR_JOB_TERMINAL`
`routes/jobs.py` imports — and `errors.py`, which it did not. `routes/ingest.py`, lane
`L1`, is read and contributes its four; nothing under `backend/app/` is written.

**The reverse direction.** Every `APIException` constructed anywhere under `backend/app/`
— 83 sites — must be reached from some operation. It earned its place on the first run:
the walk then followed calls only, and missed `routes/source.py`'s `_read_window`, which
`read_source_window` hands to `run_in_threadpool`. The two sites it reported unreached are
`ERR_SOURCE_FILE_NOT_FOUND` and `ERR_SOURCE_LINE_OUT_OF_RANGE` — the second and third of the
three situations the frozen `404` already described in prose. The walk was corrected to
follow functions handed to a call, and all 83 are reached.

**What the census found.** 44 operations; 133 `(operation, error status)` pairs; 242
placements; 55 distinct codes, every one among the 119 `ERR_` literals under
`backend/app/` that both exact code censuses count. **The census's error statuses equal
the document's declared error statuses on every one of the 44 operations** — zero
disagreements — so the opening adds no status and finds none the machine cannot produce.

The codes added, per operation. Three families are uniform and are stated once rather
than repeated: the `401` pair `ERR_NO_SESSION_TOKEN` and `ERR_UNAUTHORIZED` on every
operation that declares a `401`; `ERR_REQUEST_VALIDATION` on every `422`; and
`ERR_INTERNAL_SERVER_ERROR` on every `500`. The table lists every code beyond those
families; a status absent from it carries its family and nothing else. Generated from the
census output the evidence quotes, not transcribed:

| Operation | Status | Codes beyond the family |
|---|---|---|
| `POST /context/preview` | 400 | `ERR_CONTEXT_PATH_REJECTED` |
| `POST /context/text` | 400 | `ERR_CONTEXT_PATH_REJECTED` |
| `POST /generate` | 422 | `ERR_GENERATE_UNKNOWN_PROJECT` |
| `POST /generate` | 500 | `ERR_EXECUTOR_UNAVAILABLE`, `ERR_JOB_NOT_FOUND` |
| `POST /generate/{job_id}/apply` | 404 | `ERR_APPLY_CONFIRMATION_MISMATCH`, `ERR_APPLY_NOT_PRODUCIBLE`, `ERR_APPLY_NO_PROJECT`, `ERR_APPLY_PATH_REJECTED`, `ERR_APPLY_WRITE_FAILED`, `ERR_GENERATE_JOB_NOT_FOUND`, `ERR_GENERATE_RESULT_MISSING`, `ERR_GENERATE_RESULT_NOT_READY`, `ERR_GENERATE_RESULT_UNREADABLE` |
| `GET /generate/{job_id}/diff` | 404 | `ERR_DIFF_NOT_PRODUCIBLE`, `ERR_DIFF_NO_PROJECT`, `ERR_DIFF_PATH_REJECTED`, `ERR_GENERATE_JOB_NOT_FOUND`, `ERR_GENERATE_RESULT_MISSING`, `ERR_GENERATE_RESULT_NOT_READY`, `ERR_GENERATE_RESULT_UNREADABLE` |
| `GET /generate/{job_id}/repair` | 404 | `ERR_GENERATE_JOB_NOT_FOUND`, `ERR_REPAIR_TRACE_INCOMPLETE`, `ERR_REPAIR_TRACE_NOT_FOUND`, `ERR_REPAIR_TRACE_UNREADABLE` |
| `GET /generate/{job_id}/result` | 404 | `ERR_GENERATE_JOB_NOT_FOUND`, `ERR_GENERATE_RESULT_MISSING`, `ERR_GENERATE_RESULT_NOT_READY`, `ERR_GENERATE_RESULT_UNREADABLE` |
| `POST /ingest` | 400 | `ERR_INGEST_PATH_REJECTED` |
| `POST /ingest` | 500 | `ERR_EXECUTOR_UNAVAILABLE`, `ERR_JOB_NOT_FOUND` |
| `POST /jobs/dummy` | 500 | `ERR_EXECUTOR_UNAVAILABLE`, `ERR_JOB_NOT_FOUND` |
| `GET /jobs/{job_id}` | 404 | `ERR_JOB_NOT_FOUND` |
| `POST /jobs/{job_id}/cancel` | 404 | `ERR_JOB_NOT_FOUND` |
| `POST /jobs/{job_id}/cancel` | 409 | `ERR_JOB_TERMINAL` |
| `POST /jobs/{job_id}/cancel` | 500 | `ERR_EXECUTOR_UNAVAILABLE`, `ERR_JOB_NOT_FOUND` |
| `GET /requirements` | 404 | `ERR_REQUIREMENTS_NOT_FOUND`, `ERR_REQUIREMENTS_UNREADABLE` |
| `POST /requirements/extract` | 500 | `ERR_EXECUTOR_UNAVAILABLE`, `ERR_JOB_NOT_FOUND` |
| `POST /requirements/formalize` | 500 | `ERR_EXECUTOR_UNAVAILABLE`, `ERR_JOB_NOT_FOUND` |
| `GET /sitl/cases` | 404 | `ERR_SITL_CASES_NOT_FOUND`, `ERR_SITL_CASES_UNREADABLE` |
| `POST /sitl/cases` | 422 | `ERR_SITL_CASES_DUPLICATE_ID`, `ERR_SITL_CASES_RUN_IN_PROGRESS` |
| `POST /sitl/cases/generate` | 500 | `ERR_EXECUTOR_UNAVAILABLE`, `ERR_JOB_NOT_FOUND` |
| `POST /sitl/deploy` | 400 | `ERR_SITL_NO_TARGET_REGISTERED`, `ERR_SITL_PROJECT_NOT_INDEXED`, `ERR_SITL_TARGET_NOT_REGISTERED`, `ERR_SITL_TARGET_UNREACHABLE` |
| `POST /sitl/deploy` | 500 | `ERR_EXECUTOR_UNAVAILABLE`, `ERR_JOB_NOT_FOUND` |
| `GET /sitl/deploy/{job_id}/result` | 404 | `ERR_SITL_DEPLOY_JOB_NOT_FOUND`, `ERR_SITL_DEPLOY_RESULT_NOT_READY`, `ERR_SITL_DEPLOY_RESULT_UNREADABLE` |
| `POST /sitl/preflight` | 400 | `ERR_SITL_NO_TARGET_REGISTERED`, `ERR_SITL_TARGET_NOT_REGISTERED` |
| `POST /sitl/replay` | 400 | `ERR_REPLAY_NO_ROOT_REGISTERED`, `ERR_REPLAY_PATH_NOT_ALLOWED` |
| `POST /sitl/replay` | 500 | `ERR_EXECUTOR_UNAVAILABLE`, `ERR_JOB_NOT_FOUND` |
| `GET /sitl/replay/{job_id}/result` | 404 | `ERR_REPLAY_JOB_NOT_FOUND`, `ERR_REPLAY_RESULT_NOT_READY`, `ERR_REPLAY_RESULT_UNREADABLE` |
| `POST /sitl/run` | 400 | `ERR_SITL_NO_TARGET_REGISTERED`, `ERR_SITL_TARGET_NOT_REGISTERED`, `ERR_SITL_TARGET_NOT_RUNNING`, `ERR_SITL_TARGET_UNREACHABLE` |
| `POST /sitl/run` | 500 | `ERR_EXECUTOR_UNAVAILABLE`, `ERR_JOB_NOT_FOUND` |
| `GET /sitl/{job_id}/result` | 404 | `ERR_SITL_JOB_NOT_FOUND`, `ERR_SITL_RESULT_NOT_READY`, `ERR_SITL_RESULT_UNREADABLE` |
| `POST /source/window` | 400 | `ERR_SOURCE_PATH_REJECTED` |
| `POST /source/window` | 404 | `ERR_SOURCE_FILE_NOT_FOUND`, `ERR_SOURCE_FILE_NOT_INDEXED`, `ERR_SOURCE_LINE_OUT_OF_RANGE` |
| `POST /verify` | 500 | `ERR_EXECUTOR_UNAVAILABLE`, `ERR_JOB_NOT_FOUND` |
| `GET /verify/{job_id}/result` | 404 | `ERR_VERIFY_JOB_NOT_FOUND`, `ERR_VERIFY_REPORT_NOT_READY`, `ERR_VERIFY_REPORT_UNREADABLE`, `ERR_VERIFY_RESULT_MISSING` |

## Decision 3 — the eighth opening: what the document gains, and the one sentence it trues

Under `0127` decision 3's discipline — additive, `API_VERSION` unmoved, the removal census
run against the diff — `contracts/openapi.json` changes in two ways and no other:

- **133 error responses gain `x-error-codes`** (decision 1), 242 codes in all.
- **`GET /verify/{job_id}/result`'s `404`** (`P16M5-08`), whose description named two of
  the four situations the route separates and no code, now reads:

  > Separated by code, not by status (decision 0032 decision 1): no such verification job (ERR_VERIFY_JOB_NOT_FOUND); the job has produced no report yet (ERR_VERIFY_REPORT_NOT_READY); the job names a report that is no longer stored (ERR_VERIFY_RESULT_MISSING); or the stored report is on disk and this backend cannot read it back (ERR_VERIFY_REPORT_UNREADABLE, added at P15R-G). All four named at P16R-O (decision 0172 decision 3), where 0161 decision 17 found two

No path, operation, response, schema reference, `required` entry or enum value is removed,
and no description but that one changes; the ten descriptions that already named codes —
`P16R-E`'s two among them — are untouched, and each now names only codes its own list
declares (decision 6's fourth pin). The file stays LF-only and pure ASCII, re-serialised
with the two-space indent it was measured to round-trip byte-identically before the edit.

## Decision 4 — the job-row side: 64 codes, each named by a task or the executor, outside `0161` decision 17

64 of the 119 codes are answered by no operation. They were classified by the same AST
reading from the other end — each handler `main.py` registers with the executor, walked
through what it calls and constructs, and the executor's own run loop — so the side each
code sits on is derived, not asserted:

| Named by | Count | Codes |
|---|---|---|
| `executor` | 6 | `ERR_JOB_ATTEMPTS_EXHAUSTED`, `ERR_JOB_CANCELLED`, `ERR_JOB_FAILED`, `ERR_JOB_LEASE_LOST`, `ERR_JOB_REEXECUTION_REFUSED`, `ERR_JOB_UNKNOWN_TASK` |
| `generate` | 4 | `ERR_GENERATE_BUDGET_TOO_SMALL`, `ERR_GENERATE_INVALID_ANSWER`, `ERR_GENERATE_NOT_CONFIGURED`, `ERR_GENERATE_PROVIDER_UNAVAILABLE` |
| `requirements_extract` | 3 | `ERR_REQUIREMENTS_INVALID_DRAFT`, `ERR_REQUIREMENTS_NOT_CONFIGURED`, `ERR_REQUIREMENTS_PROVIDER_UNAVAILABLE` |
| `requirements_extract`, `requirements_formalize` | 1 | `ERR_REQUIREMENTS_APPROVED_EXISTS` |
| `requirements_formalize` | 5 | `ERR_FORMALIZE_BUDGET_TOO_SMALL`, `ERR_FORMALIZE_INVALID_DRAFT`, `ERR_FORMALIZE_NOT_CONFIGURED`, `ERR_FORMALIZE_NO_REQUIREMENTS`, `ERR_FORMALIZE_PROVIDER_UNAVAILABLE` |
| `sitl_cases_generate` | 8 | `ERR_SITL_CASES_APPROVED_EXISTS`, `ERR_SITL_CASES_BUDGET_TOO_SMALL`, `ERR_SITL_CASES_INVALID_DRAFT`, `ERR_SITL_CASES_NOT_CONFIGURED`, `ERR_SITL_CASES_NO_APPROVED_REQUIREMENTS`, `ERR_SITL_CASES_NO_CODE`, `ERR_SITL_CASES_PROVIDER_UNAVAILABLE`, `ERR_SITL_CASES_STALE_INDEX` |
| `sitl_cases_generate`, `sitl_deploy`, `sitl_replay_import` | 1 | `ERR_SITL_STAGING_FAILED` |
| `sitl_deploy` | 1 | `ERR_SITL_ACTIVATION_TIMEOUT` |
| `sitl_replay_import` | 15 | `ERR_REPLAY_BUDGET_TOO_SMALL`, `ERR_REPLAY_CSV_MALFORMED`, `ERR_REPLAY_EMPTY_WINDOW`, `ERR_REPLAY_FILE_TOO_LARGE`, `ERR_REPLAY_FILE_UNREADABLE`, `ERR_REPLAY_GAP_TOO_LONG`, `ERR_REPLAY_NOT_CONFIGURED`, `ERR_REPLAY_NO_CODE`, `ERR_REPLAY_NO_MAPPING`, `ERR_REPLAY_PROVIDER_UNAVAILABLE`, `ERR_REPLAY_STALE_INDEX`, `ERR_REPLAY_TOO_MANY_COLUMNS`, `ERR_REPLAY_TOO_MANY_ROWS`, `ERR_REPLAY_TOO_MANY_STEPS`, `ERR_REPLAY_UNKNOWN_VARIABLE` |
| `sitl_run` | 10 | `ERR_SITL_RUN_ALREADY_RUNNING`, `ERR_SITL_RUN_CASE_NOT_APPROVED`, `ERR_SITL_RUN_DEPLOY_NOT_FOUND`, `ERR_SITL_RUN_DUPLICATE_CASE_ID`, `ERR_SITL_RUN_FAILED`, `ERR_SITL_RUN_NO_APPROVED_CASES`, `ERR_SITL_RUN_NO_DEPLOY`, `ERR_SITL_RUN_REQUIREMENTS_CHANGED`, `ERR_SITL_RUN_VALUE_TYPE`, `ERR_SITL_RUN_VAR_NOT_DEPLOYED` |
| `verify` | 10 | `ERR_VERIFY_INVALID_REPORT`, `ERR_VERIFY_NOT_CONFIGURED`, `ERR_VERIFY_NOT_PRODUCIBLE`, `ERR_VERIFY_NO_PROJECT`, `ERR_VERIFY_PATH_REJECTED`, `ERR_VERIFY_PROVIDER_UNAVAILABLE`, `ERR_VERIFY_REQUIREMENTS_NOT_APPROVED`, `ERR_VERIFY_REQUIREMENTS_NOT_FOUND`, `ERR_VERIFY_REQUIREMENTS_UNREADABLE`, `ERR_VERIFY_SPAN_MISMATCH` |

Total: 64.

**Every one is named by a task handler or by the executor; none is named by nobody**, so
the brief's halt for a code no operation can be assigned to did not fire — the only codes
that could have tripped it are these, and each has a producer. `ERR_SITL_RUN_DUPLICATE_CASE_ID`
(`0167` decision 5) and `ERR_JOB_REEXECUTION_REFUSED` (`0168` decision 5) are among them.

**Which side of `0161` decision 17: outside.** A job-row code reaches a client as
`error.code` inside the `Job` body of a `200` from `GET /jobs/{job_id}`: the operation
answered successfully and the job failed. Decision 17 is what each operation can answer;
the brief's framing — *a job-row code is answered on the `Job` envelope, not by an
operation* — and `0168` decision 5 agree.

**Whether `Job.error.code` values get any home in `contracts/` — the question `0167` and
`0168` left here — not in this row, and deliberately not forced.** The two homes on offer
are both contract decisions decision 17 did not make: an enum on `Job.schema.json`'s
`error.code` closes a set on the most-read envelope, so every future task code becomes an
envelope opening, for a page that is the only client and already holds every sentence in
`ERROR_HELP`; and a list on `GET /jobs/{job_id}`'s `200` declares codes a success carries
in its body, a second convention beside decision 1's. Named as a candidate on the board
(decision 7). Until then the job-row codes' inventory is what it was: the `ERROR_HELP`
table and the two exact censuses that hold it to the backend's literals.

## Decision 5 — the served half, deferred in writing (X2)

Measured as step 1, before any decision: `grep -rn -E "responses\s*=" backend/app
--include=*.py` returns nothing, exit 1 — no route decorator declares an error response,
and `main.py` installs no custom OpenAPI hook. **The served document declares no `400`,
`401`, `404`, `409` or `500` anywhere.** Its only error status is the `422` FastAPI
generates — its own `HTTPValidationError` shape, not the `ErrorEnvelope` the handler
actually sends — on the 34 operations that take a body or a path parameter;
it carries no code list anywhere.

**So the served-versus-frozen comparison for codes stays at the path level:**
`test_the_served_path_set_is_exactly_the_frozen_path_set` (`0127` decision 3), unchanged by
this row. **What building it would cost:** a `responses=` declaration, with its code lists
through `openapi_extra`, on the decorator of every one of the 44 operations across the
fifteen router modules under `backend/app/routes/` — a path this row forbids, one of them
lane `L1`'s `routes/ingest.py` — and a decision about the served `422`, whose declared
shape is FastAPI's rather than the envelope the product answers with. **Who it goes to:**
a candidate on the board, for a row that owns the route decorators and takes lane `L1` for
`ingest.py`. **What holds until then:** the frozen document is the authority (`0161`
decision 17), and the census pin reads the product, not the served document, so a code the
machine answers and the document omits still fails a test.

## Decision 6 — the pins: five new, one amended, none weakened

New, at the end of `backend/tests/test_envelope_freeze.py`:

- `test_every_operation_declares_exactly_the_codes_it_can_answer` — per `(path, method,
  status)`, the document's list equals the census, both directions, over all 44.
- `test_every_api_exception_site_is_reached_by_an_operation` — the reverse direction
  (decision 2); a future `APIException` inside a task fails here too, and its row decides
  which side of decision 17 it sits on.
- `test_code_lists_sit_on_every_error_response_and_nowhere_else` — the form (decision 1).
- `test_every_code_a_description_names_is_declared_there` — decision 17's *the eight
  prose-only mentions become declarations*, as a rule over every description.
- `test_the_verify_result_404_names_all_four_of_its_codes` — `P16M5-08`, the four names read
  from the route module's constants, in the order the route makes them.

**Amended, not weakened — the one pin the document change fired, and it fired alone.**
The seventeen test modules that read the contract were run against the document before a
test line was edited: one failed, 471 passed. `test_sitl_preflight_is_declared_in_the_sitl_deploy_shape`
compared the pre-flight's `500` to the deploy's whole; the two now differ in their code
list by construction — a deploy submits a job and can answer the executor's two
submission codes, a pre-flight submits nothing. Its `500` is compared with the list set
aside, every other key still byte for byte, and the pre-flight's list is spelled in the
pin; both lists are held exactly by the census pin.

**Checked and did not fire:** `test_declared_status_codes_are_exactly_the_0027_set` and
`test_declared_error_codes_are_each_deliverable` (each gains a docstring note saying so, the
form `0167` decision 6 used); `test_sitl_config_is_declared_in_the_verification_config_shape`,
which also compares whole `401`, `422` and `500` responses, because the two config
operations answer identical lists. `test_the_served_path_set_is_exactly_the_frozen_path_set`
and `test_api_version_did_not_move_when_the_envelope_opened` are unchanged.
`backend/tests/test_contracts.py` is in the write set and is not edited: nothing in it
reads the frozen document.

## Decision 7 — what closes, what is left named, and the consequence for every later row

**Closes:** `P16M5-09` — its remainder after `P16R-E` — and `P16M5-08`. **Discharges**
`0167` SO-1 and `0168` SO-1: both records were read before the inventory, the 409 and the
two 422 codes were found declared, and the ninth job-row code is classified to the
executor, outside decision 17 (decision 4).

**Candidates added to the board:** the served half (decision 5), and a home for job-row
codes in `contracts/` (decision 4).

**The consequence.** An operation-side code — one an `APIException` reached from a route
raises — now has a third place it must land, beside `ERROR_HELP` and the two exact
censuses: the frozen document. The census pin fails on a code the product answers that
the document does not list, so a row that mints one needs `contracts/openapi.json` and
`backend/tests/test_envelope_freeze.py` in its write set, and takes a record for the
opening. A job-row code does not. A new `APIException` raised inside a task fails the
reverse pin until its row says which side it is on.

## The mutation drill

Every new pin, and the amended one, broken on purpose and seen to fire, each mutation restored by SHA-256 before the next (`drill.py`; the log is embedded in the evidence). The control run first: `6 passed in 2.10s`. CAUGHT means pytest exit 1 with every expected pin among the failures. Two drills edit `backend/app/routes/jobs.py` for one run each and restore it byte for byte; `git diff --quiet -- backend/app` exits 0 after the last. Three drills break the census's own reading -- the argument-following, the dependency walk, the validation rule -- to show each is load-bearing.

| Drill | Mutation | Verdict | Pins that failed |
|---|---|---|---|
| M01 | drop one code from the verify 404 list | CAUGHT | `test_every_code_a_description_names_is_declared_there`, `test_every_operation_declares_exactly_the_codes_it_can_answer`, `test_the_verify_result_404_names_all_four_of_its_codes` |
| M02 | add a code no raise answers there | CAUGHT | `test_every_operation_declares_exactly_the_codes_it_can_answer` |
| M03 | move a code to a status it is not answered at | CAUGHT | `test_every_operation_declares_exactly_the_codes_it_can_answer` |
| M04 | an error response without its list | CAUGHT | `test_code_lists_sit_on_every_error_response_and_nowhere_else`, `test_every_operation_declares_exactly_the_codes_it_can_answer` |
| M05 | a list on a 200 | CAUGHT | `test_code_lists_sit_on_every_error_response_and_nowhere_else`, `test_every_operation_declares_exactly_the_codes_it_can_answer` |
| M06 | a list out of order | CAUGHT | `test_code_lists_sit_on_every_error_response_and_nowhere_else` |
| M07 | prose naming a code the list does not | CAUGHT | `test_every_code_a_description_names_is_declared_there` |
| M08 | the verify 404 prose loses a code | CAUGHT | `test_the_verify_result_404_names_all_four_of_its_codes` |
| M09 | the verify 404 prose out of route order | CAUGHT | `test_the_verify_result_404_names_all_four_of_its_codes` |
| M10 | the list moved after content | CAUGHT | `test_code_lists_sit_on_every_error_response_and_nowhere_else` |
| M11 | product: a reached raise answers a code the document lacks | CAUGHT | `test_every_operation_declares_exactly_the_codes_it_can_answer` |
| M12 | product: a raise no operation reaches | CAUGHT | `test_every_api_exception_site_is_reached_by_an_operation` |
| M13 | pin logic: stop following functions handed to a call | CAUGHT | `test_every_api_exception_site_is_reached_by_an_operation`, `test_every_operation_declares_exactly_the_codes_it_can_answer` |
| M14 | pin logic: stop walking the dependencies | CAUGHT | `test_every_api_exception_site_is_reached_by_an_operation`, `test_every_operation_declares_exactly_the_codes_it_can_answer` |
| M15 | pin logic: a body can never fail validation | CAUGHT | `test_every_operation_declares_exactly_the_codes_it_can_answer` |
| M17 | the pre-flight 500 list copies the deploy's | CAUGHT | `test_every_operation_declares_exactly_the_codes_it_can_answer`, `test_sitl_preflight_is_declared_in_the_sitl_deploy_shape` |
| M18 | the pre-flight 500 prose drifts from the deploy's | CAUGHT | `test_sitl_preflight_is_declared_in_the_sitl_deploy_shape` |

`CAUGHT=17 ESCAPED=0 INVALID=0 RESTORE-FAILED=0`.

No drill is numbered M16: a planned product-side drill that moved a raise to another
status was dropped before the harness was written, because M03 already breaks that shape
from the document's side and M11 from the product's.

## Consequences

- A client reads, per operation and status, every code the tool can answer there, from the
  document the operator made the authority; the `ERROR_HELP` sentences are the page's
  wording for the same codes, not a second inventory of operation codes.
- The document grows from 87,361 to 103,459 bytes; nothing in it is removed.
- Every later operation-side code opens the envelope under a record (decision 7).

## Not decided here

- **The served half** (decision 5) and **a home for job-row codes** (decision 4) —
  candidates.
- **Whether the other error descriptions should also name their codes in prose**, as the
  SITL, replay and verify ones do. The list is the declaration; decision 17 named the
  verify result's `404` alone.
- **An enum on `ErrorEnvelope.code`** — `0030` decision 6 stands.

## Standing obligations this record opens or leaves standing

- **SO-1 — a brief that mints an operation-side code names `contracts/openapi.json` and
  `backend/tests/test_envelope_freeze.py` in its write set, and its row takes a record for
  the opening.** Carried here rather than forward-appended: the obligation belongs to every
  later code-minting brief, not to the next block, and `P16R-Z`'s brief is not in this
  row's write set (`0085` decision 3).
- **`0161`'s other standing obligations, `0167` SO-2 and `0171`'s** — untouched; none names
  this row.
