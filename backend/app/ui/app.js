// P1-G built this script; P3-A made it call the backend; P3-B added the browse
// pane. Decisions 0028, 0039, 0040.
//
// Three constraints this file is pinned against and must keep satisfying:
//   - no network origin may be referenced (0018 constraint 2, offline-first);
//   - no session token VALUE may appear here. That is 0028 decision 2 as
//     re-expressed by 0039 decision 3: the rule protects the secret, not the
//     name of the header that carries it nor the name of the environment
//     variable that holds it;
//   - every quoted root-relative string literal in this file is asserted to
//     resolve to something the application actually serves. That pin scans
//     TEXT, so it reads comments too: a quoted path written into a comment is
//     checked exactly as if the script called it. None are written below.
//
// This file is PURE ASCII and is pinned that way. It is served as
// application/javascript with NO charset parameter -- verified against the
// running app, not assumed -- so a classic script's bytes are decoded by the
// browser's fallback rules rather than by a declaration. Every glyph the
// browse pane needs (the tree twisty, the breadcrumb separator) is supplied by
// CSS in index.html instead, which IS declared UTF-8. This repository has
// already paid for one encoding assumption; it does not need a second.
//
// Paths are root-relative because this document is served at /ui with no
// trailing slash, so a bare relative path would resolve against / and 404.
//
// textContent throughout, never innerHTML. Node names, ids and file paths come
// from parsed source, and the source window renders arbitrary bytes out of the
// engineer's own project. There is no sanitiser on this page and there must not
// need to be one.

"use strict";

// The API endpoints this page calls. See the note above about the pin that
// checks them.
var INGEST_URL = "/ingest";
var JOB_URL_PREFIX = "/jobs/";
var GRAPH_QUERY_URL = "/graph/query";
var SUBGRAPH_URL = "/graph/subgraph";
var SOURCE_WINDOW_URL = "/source/window";
var CONTEXT_PREVIEW_URL = "/context/preview";
var CONTEXT_TEXT_URL = "/context/text";
// In-product provider configuration (P13-B, record 0090 decision 1). One
// path, GET to read what is in force and POST to replace what is saved.
var CONFIG_LLM_URL = "/config/llm";
var CONFIG_RLM_URL = "/config/rlm";
var MANUALS_URL = "/manuals";
var MANUALS_INGEST_URL = "/manuals/ingest";
var RLM_QUERY_URL = "/rlm/query";
// The two verification settings (P14-F2, record 0111 decision 1). The second
// and last path under this prefix, in the same shape as the one above.
var CONFIG_VERIFICATION_URL = "/config/verification";
// The registered simulation targets -- the Production Safety Interlock's own
// allowlist (P16-B, record 0132 decision 3). The THIRD and last path under
// this prefix, in the same shape as the two above: GET to read, POST to
// replace. POST replaces the list WHOLE -- there is no add-one and no
// remove-one -- which is what makes the read this page does before a save a
// safety property rather than a convenience (0146 decision 3).
var CONFIG_SITL_URL = "/config/sitl";
// The registered telemetry-log folders -- the import's own path guard (P16-H,
// record 0149 decision 1; drawn here at P16-I4 by 0152 decision 5). The FOURTH
// and last path under this prefix, in the same shape as the three above: GET to
// read, POST to replace, and the POST replaces the list WHOLE.
//
// IT IS A SEPARATE ALLOWLIST FROM THE ONE ABOVE, and the separation is the
// safety property rather than a filing preference (0149 decision 1). The list
// above says which controllers this tool may WRITE to; this one says which
// folders a log may be READ from. Folding them together would mean an engineer
// editing where fault logs come from posts a body that also decides which PLCs
// may be written to -- and the interlock is the first surface run-block section
// 5 names. The backend keeps them in two files for exactly that reason, and
// this page keeps them in two editors.
var CONFIG_REPLAY_URL = "/config/replay";
// The registered MySQL connections (P17-A, record 0177 decision 7; drawn here
// at P17-E4 by record 0187). GET to read, POST to replace the list WHOLE. The
// page never connects to a database: a registered connection is read by the
// introspection command typed at a command prompt (0186 decision 1).
var CONFIG_MYSQL_URL = "/config/mysql";
// The connection pre-flight (P16-D, records 0136 and 0137). Served, behind
// the token and reachable since P16-D, and this page had never once called
// it -- the same producerless surface P13-H2 closed for POST /verify and
// P14-H for the formalizer. SYNCHRONOUS: it answers the report itself, so it
// adds no journey descriptor. Read-only on the controller.
var SITL_PREFLIGHT_URL = "/sitl/preflight";
// The staged deploy and its record (P16-F, drawn at P16-I2 by record 0151).
// ASYNCHRONOUS, unlike the pre-flight above: POST answers a job and the work
// is a fifteen-minute watch, so this one DOES add a journey descriptor -- the
// sixth -- through the same pollJob every other journey uses.
var SITL_DEPLOY_URL = "/sitl/deploy";
// The record the staged deploy writes. Readable from the END OF STAGING
// onward and not only once the job succeeds (routes/sitl.py:818, 0138
// decision 6): that is the whole reason the address exists, and 0151
// decision 4 is the page finally using it for what it is for.
var SITL_DEPLOY_RESULT_URL = "/sitl/deploy/{job_id}/result";
// Cancelling a job (P16-I2, records 0151 decisions 1 to 3). The page's FIRST
// use of this address: until this block nothing on screen had ever called it,
// which is why DEF-66 -- the route not setting the flag a running handler
// reads -- had never been visible to a user.
//
// Written WHOLE rather than as a trailing fragment appended to
// JOB_URL_PREFIX, and that is not a style choice. test_ui_workspace.py pins
// every root-relative URL literal in this file against the application's
// declared routes and it scans the TEXT of this file, so a last-segment
// fragment held in its own constant resolves to no served route and fails
// that pin. It caught exactly that here, and it is right to: a fragment
// nobody can check against the routing table is how a page starts calling an
// address that does not exist. The pin scans comments too, which is why this
// paragraph describes the shape rather than quoting it -- a confession that
// re-plants the literal it is confessing to is a trap this repository has
// sprung before.
var JOB_CANCEL_URL = "/jobs/{job_id}/cancel";
// The progress the deploy task reports the moment staging finishes
// (deploy.py's report_progress(0.3, ...), the same number PHASE_PROGRESS
// gives the "router" phase). At or above this, the record exists and can be
// asked for; below it, staging is still copying containers and the record has
// not been written. Held here as ONE number rather than compared inline, so
// that a reader meets the reason next to the value.
var SITL_DEPLOY_STAGED_PROGRESS = 0.3;
// The simulation test cases (P16-E, record 0101 decision 3's shape one
// package over; drawn here at P16-I3 by record 0152). Two paths, exactly as
// the requirements list has: one to read and replace the stored document, one
// to ask the model to draft it. GET is collection-free on purpose -- the
// store is ONE fixed-key document, so an id segment would be a lie the
// address tells about the machine behind it.
//
// THERE IS NO APPROVE ADDRESS AND NONE IS OWED (0101 decision 3, 0146
// standing obligation 2, due here). Approval is a FIELD on the document a
// person composed, posted through the replace path below -- the only
// operation in the product that may store an approved set. A third constant
// here would be this page inventing an address the backend does not serve,
// and test_ui_workspace.py resolves every quoted root-relative literal in
// this file against the routing table, comments included.
var SITL_CASES_URL = "/sitl/cases";
var SITL_CASES_GENERATE_URL = "/sitl/cases/generate";
// The run (P16-G, record 0144; drawn here). ASYNCHRONOUS, like the deploy and
// unlike the pre-flight: POST answers a job, and the work writes to a
// controller behind six refusals. So this adds the EIGHTH journey descriptor
// through the same pollJob every other journey uses.
var SITL_RUN_URL = "/sitl/run";
// What a succeeded run produced, one result per case. The timeline reference
// inside it is A PATH TO SHOW and never a URL to fetch: nothing in the
// product resolves it, there is no read address for a timeline at all, and
// 0026's rule is that a path a browser cannot open is printed plainly rather
// than dressed as a link (0145, 0144 decision 10).
var SITL_RUN_RESULT_URL = "/sitl/{job_id}/result";
// The telemetry-log import (P16-H, records 0149 and 0150; drawn here at
// P16-I4). ASYNCHRONOUS, like the deploy and the run: POST answers a job and
// the work reads a file, selects context and may ask a model about the columns
// it could not bind on its own. So this adds the NINTH journey descriptor
// through the same pollJob every other journey uses.
var SITL_REPLAY_URL = "/sitl/replay";
// What one succeeded import produced: the cases it built, every column it bound
// and how it bound it, the columns it bound to nothing, the source, and its
// warnings. PER-JOB rather than at a fixed key (0150 decision 1), because an
// older import's reference must never resolve to a newer import's cases -- the
// opposite of the drafted set above, which is one fixed-key document.
var SITL_REPLAY_RESULT_URL = "/sitl/replay/{job_id}/result";
// The requirements list (P13-H, record 0101 decision 3). Two paths: one to
// read and replace the stored document, one to ask the model to draft it.
// GET is the collection-free shape on purpose -- the store is ONE fixed-key
// document, so an id segment would be a lie the address tells about the
// machine behind it.
var REQUIREMENTS_URL = "/requirements";
var REQUIREMENTS_EXTRACT_URL = "/requirements/extract";
// Drafting a formal property for each formalizable requirement (P14-G, record
// 0113). The THIRD and last path under this prefix. Declared, served and
// reachable since P14-G, and this page had never once called it -- the same
// producerless surface P13-H2 closed for POST /verify, and the other half of
// what P14-H exists to close. No new address was needed for either half.
var REQUIREMENTS_FORMALIZE_URL = "/requirements/formalize";
var GENERATE_URL = "/generate";
// The contract's own templated path, held whole and substituted at call time
// rather than assembled from a prefix and a trailing segment. That segment
// would be a quoted root-relative literal naming nothing the application
// serves, and test_ui_workspace.py's fetch-target pin would fail on it --
// correctly, since it is not a path. That pin reads comments too, so this one
// is careful not to quote such a literal while explaining it.
var GENERATE_RESULT_URL = "/generate/{job_id}/result";
// P3-C2's two calls, held whole for the same reason and pinned the same way
// (test_ui_apply.py). Both are declared in the frozen contract exactly as
// written here, so each resolves as a whole literal.
var GENERATE_DIFF_URL = "/generate/{job_id}/diff";
var GENERATE_APPLY_URL = "/generate/{job_id}/apply";
// The repair trace (P13-H2, record 0102 decision 2). The FOURTH member of the
// same family, held whole for the same reason as the three above. The id is
// the GENERATION job's -- 0097 decision 1 puts the loop inside that job, so
// there is no repair job and no other id this could be, which is why the
// address hangs here and not under a name that says repair job.
var GENERATE_REPAIR_URL = "/generate/{job_id}/repair";
// Checking a change (P13-H2, records 0087 decision 3 and 0096). Both have been
// declared, served and reachable since P13-F and this page had never called
// either -- the producerless surface P13-H2 exists to close. No new address
// was needed for this half; only the trace above needed one.
var VERIFY_URL = "/verify";
var VERIFY_RESULT_URL = "/verify/{job_id}/result";
var JOB_ID_PLACEHOLDER = "{job_id}";

// Mirrors backend/app/routes/jobs.py:12 exactly, and is asserted equal to it by
// test_ui_workspace.py, test_terminal_states_match_the_backend. A loop that
// stops on the wrong set either spins forever or reports a running job as
// finished, and no gate in this repository can watch it do either -- which is
// why the list is pinned and the loop is not.
var TERMINAL_STATES = ["succeeded", "failed", "cancelled"];

// Polling. Decided in flight under master plan 6.4 and recorded in 0039's
// in-flight table, because no gate here can observe a loop.
//
// P14-I CHANGED WHAT MAKES THIS PAGE GIVE UP, and it is the operator's answer
// at 0115's gate rather than a tuning choice: WAIT AS LONG AS IT TAKES, ASK
// LESS OFTEN. With the prover inside the repair loop a generation's honest
// worst case is 7200 + 4NT seconds -- 2 h 40 m at one formal property and ten
// hours at twelve (0115 decision 1) -- so a thirty-minute ceiling is short by
// a factor of five in the mild case and twenty in the worst. Raising the count
// is not the fix on its own either: at one request a second a ten-hour job is
// thirty-six thousand requests from a page that is doing nothing but waiting.
//
// So there are TWO conditions now, and they are different questions the old
// code could not tell apart. A page that waits out a WORKING server is
// patient; a page that waits out a DEAD one is hung. BLUEPRINT_V2_5.md:129's
// clause that actually matters -- "the interface never hangs on a dead
// endpoint" -- is the second, and POLL_MAX_ERRORS is what answers it.
//
//   POLL_INTERVAL_MS  one second, while a person is watching something happen.
//   POLL_SLOW_*       the backoff. Past POLL_SLOW_AFTER_MS this is plainly a
//   POLL_SLOWEST_*    long run and nobody is watching each second of it, so the
//                     interval steps up. A ten-hour job costs about 1 350
//                     requests on this ladder instead of 36 000. The schedule
//                     is pinned by test_ui_generate.py, because a backoff
//                     nobody pinned is a number that drifts.
//   POLL_MAX_ERRORS   consecutive UNREACHABLE attempts tolerated before the
//                     page reports that the backend stopped answering. THIS is
//                     the give-up condition. A 404 or a 401 still stops the
//                     loop at once, so a page polling an unknown id has never
//                     depended on a ceiling to stop.
//   POLL_MAX_ATTEMPTS retained, and NO LONGER GATES A RUNNING JOB. It is the
//                     page-patience figure test_ui_workspace.py holds above the
//                     server's own worst case (STRUCTURED_MAX_ATTEMPTS x the
//                     provider deadline, 3 x 300 s = 900 s) -- the relationship
//                     0045 decision 6 pinned after DEF-35, where a 600 s
//                     ceiling sat under a real generation's 617 s and the
//                     reload it advised discarded the only copy of the job id.
//                     That failure is now prevented by construction rather than
//                     by arithmetic: with no wall-clock ceiling there is
//                     nothing left to be exceeded. The two lines of
//                     BLUEPRINT_V2_5.md:129 this falsifies go to P14-K's row,
//                     never into the read-only file (0115 decision 2).
var POLL_INTERVAL_MS = 1000;
var POLL_MAX_ATTEMPTS = 1800;
var POLL_MAX_ERRORS = 5;
var POLL_SLOW_AFTER_MS = 60000;
var POLL_SLOW_INTERVAL_MS = 5000;
var POLL_SLOWEST_AFTER_MS = 600000;
var POLL_SLOWEST_INTERVAL_MS = 30000;

// The graph shape the tree is built from. /graph/query returns zero edges
// always (0027 decision 2), so the parent/child structure comes from a seeded
// traversal of `declares` edges instead: depth 2 reaches file -> unit -> member,
// which is exactly the tree's depth. Both endpoints are frozen and are used as
// frozen; nothing here needs a contract change.
var DECLARES_EDGE = "declares";
var TREE_DEPTH = 2;

// The window size setting (0040 decision 3). The server caps each side at 200
// and REJECTS above it rather than clamping, so the page refuses to send a
// request it already knows is invalid and says why.
var MAX_WINDOW_SIDE = 200;
var DEFAULT_WINDOW_SIDE = 25;

// sessionStorage, never localStorage: scoped to this tab, discarded when the tab
// closes, but surviving a reload -- which is the first thing anyone does when a
// page misbehaves. 0039 decision 2 records that trade as deliberate. The window
// size rides the same storage because it is a page setting: the /settings route
// is a stub that persists nothing (0040 decision 3).
var TOKEN_STORAGE_KEY = "automationai.session-token";
var WINDOW_SIZE_STORAGE_KEY = "automationai.window-size";

// The diagram (P3-B2, decision 0041). Cytoscape.js is vendored at
// backend/app/ui/vendor/cytoscape.min.js and index.html loads it before this
// file, so `cytoscape` is a global by the time start() runs.
//
// Four edge kinds, not all of them. EdgeKind also carries sql_touches,
// tag_bind and network_exchange, which are cross-domain edges this slice's
// Structured Text parser does not produce. P3-B2's brief called the enum
// "exactly four values"; it is seven, and the brief's cited line range stopped
// after the fourth. test_ui_graphview.py pins the four against the server's
// enum rather than trusting either list.
var GRAPH_EDGE_KINDS = ["calls", "declares", "reads", "writes"];

// Focused view: one hop from the selection, growing on click. The zoom-out
// uses the server's own caps -- guessing them sends a request the server
// rejects with a 422 and shows the engineer nothing useful.
var GRAPH_FOCUS_DEPTH = 1;
var GRAPH_WHOLE_DEPTH = 6;
var GRAPH_WHOLE_MAX_NODES = 2000;

// The seed queries name their limit (DEF-50, 0071 decision 6). Without it
// both take the server's DEFAULT_QUERY_LIMIT of 200 (store.py), so on a
// project over 200 containers only the first 200 files by id would seed the
// tree and the diagram, and GRAPH_WHOLE_MAX_NODES above could never be the
// binding constraint. The value is the envelope's own maximum
// (MAX_QUERY_LIMIT, store.py); test_ui_browse.py holds the two equal.
var GRAPH_SEED_LIMIT = 5000;

// Layout is a visual choice with no gate that can check it, so it is decided
// in flight and stated here (0041's in-flight table). `cose` is force-directed
// and reads best for a small focused picture, but it is physics and gets
// expensive quickly; above this many nodes the view falls back to
// `concentric`, which is cheap and still legible. Both ship with the core
// library -- no extension, per 0040 decision 6.
var GRAPH_COSE_NODE_LIMIT = 200;

// localStorage, and the difference from the two keys above is deliberate
// (0041 Consequences). The token is sessionStorage because the shortest
// lifetime is obviously right for a credential (0039 decision 2), and the
// window size is sessionStorage because P3-B scoped it to the tab. The
// operator was asked about this setting specifically and chose to have it
// survive a browser restart, which sessionStorage cannot do.
//
// The value written is one of exactly two literals, so this key physically
// cannot come to hold a credential, a path, or a node id.
var GRAPH_VIEW_STORAGE_KEY = "automationai.graph-view";
var GRAPH_VIEW_ON = "on";
var GRAPH_VIEW_OFF = "off";

// localStorage, and the SECOND key on this page to sit there rather than in
// sessionStorage (P13-H2, record 0103 decision 2). The reason is the one the
// note above gives for the first: this is a standing preference the operator
// was asked about by name and chose to have survive a browser restart, which
// sessionStorage cannot do. 0102 decision 3 called `remember`/`recall`
// localStorage helpers; they are sessionStorage helpers, and 0103 decision 2
// settles which half of that sentence was meant -- the setting is a standing
// preference about spending money, and one forgotten every time the browser
// closes is not standing.
//
// Two literals and nothing else, so this key physically cannot come to hold a
// credential, a path or a job id -- the same property that makes the key above
// safe, inherited rather than re-argued.
//
// NOT generalised into rememberView/recallView with a flag, deliberately: the
// two have OPPOSITE failure directions. An unreadable graph-view preference
// means off; an unreadable auto-check preference means ON, because failing to
// the checking state costs money and failing the other way silently stops
// checking (0102 decision 3). Two helpers with opposite failure directions must
// not become one helper with a flag, because the flag is then the thing a later
// reader gets wrong.
var AUTO_CHECK_STORAGE_KEY = "automationai.auto-check";
var AUTO_CHECK_ON = "on";
var AUTO_CHECK_OFF = "off";

// How much of the project the model is shown -- P3-C question Q3, 0042
// decision 6. Three scopes, and they are the only three the backend can
// honour. SelectionStrategy ORDERS the candidate pool; it does not restrict
// it: with node_ids given, the pool is always the seeds plus their depth-1
// neighbours (context/sources.py:218-222, NEIGHBOUR_DEPTH = 1). So "only the
// thing I selected, nothing else" does not exist, and it must never appear as
// a label on this page -- a label promising a narrower scope than the request
// delivers is a privacy claim the product cannot keep.
//
// The choice is deliberately NOT persisted. A remembered "whole project"
// would silently spend a much larger budget on the next request.
var SCOPE_AROUND = "around";
var SCOPE_SELECTION_FIRST = "selection-first";
var SCOPE_WHOLE = "whole";

// Mirrors SelectionStrategy (backend/app/context/sources.py:51-61); the
// default mirrors DEFAULT_STRATEGY (:64). Pinned equal by test_ui_generate.py
// rather than trusted, on test_terminal_states_match_the_backend's precedent.
var STRATEGY_CONNECTED = "connected";
var STRATEGY_SELECTED = "selected";

// 0028 Consequences obliges this block to surface the path refusal as a
// CONFIGURATION problem. The general ErrorEnvelope mapping is SWEEP-A, below.
var PATH_HELP =
  "The project path is relative to the folder named by " +
  "AUTOMATIONAI_PROJECTS_DIR, uses forward slashes, and is never absolute. " +
  "Worked example: start the backend with AUTOMATIONAI_PROJECTS_DIR=testdata " +
  "and enter project here.";

// SWEEP-A -- P3-C, decision 0042, closing DEF-12.
//
// One sentence for every ErrorEnvelope.code the backend can produce. Each says
// what to DO about the refusal; the specific fact -- which path, which file,
// which variable -- stays in the backend's own message, which the dispatch
// below puts in front of the sentence rather than replacing with it.
//
// The set is pinned EQUAL to the codes backend/app/ emits, in both directions,
// by test_ui_generate.py. A code with no sentence reaches the user raw; a
// sentence with no code is dead text that reads like coverage. Adding an
// ERR_ code anywhere in the backend means adding its sentence here in the
// same commit -- that standing cost is the point.
//
// Five ERR_APPLY_ entries cannot be provoked from this page until P3-C2 wires
// the Apply button. They land here anyway: DEF-12 is one defect and closes in
// one place.
var ERROR_HELP = {
  // --- The credential (auth.py) --------------------------------------------
  "ERR_NO_SESSION_TOKEN":
    "The backend itself was started without a session token, so it refuses " +
    "every protected request no matter what you paste here. Stop it, set " +
    "AUTOMATIONAI_IPC_TOKEN to a value of your choosing, start it again, and " +
    "put the same value in the Session token field above.",
  "ERR_UNAUTHORIZED":
    "The backend refused the session token. Check that what you pasted into " +
    "the Session token field above matches AUTOMATIONAI_IPC_TOKEN exactly, " +
    "with no stray spaces at either end.",

  // --- The envelope itself (errors.py) -------------------------------------
  "ERR_REQUEST_VALIDATION":
    "The backend rejected the shape of the request this page sent, which is a " +
    "defect in the page rather than anything you did wrong. Copy the detail " +
    "above if you report it.",
  "ERR_INTERNAL_SERVER_ERROR":
    "Something failed inside the backend that it did not expect. Nothing on " +
    "this page will change the outcome; the backend's own console output is " +
    "where the cause is written.",

  // --- The job queue (executor.py, routes/jobs.py) -------------------------
  "ERR_EXECUTOR_UNAVAILABLE":
    "The backend's job queue is not running, so it cannot accept work of any " +
    "kind. Restart the backend, and if it happens every time, read its " +
    "console output -- startup is failing before the queue is bound.",
  "ERR_JOB_NOT_FOUND":
    "The backend has no record of that job. Run the request again. An id " +
    "from an earlier run will not be found if the backend is now using a " +
    "different data directory, which AUTOMATIONAI_DATA_DIR selects.",
  "ERR_JOB_TERMINAL":
    "That job had already finished before the cancel reached it, so there " +
    "was nothing left to stop. Its outcome stands as reported.",
  "ERR_JOB_UNKNOWN_TASK":
    "The backend does not recognise the kind of work that job asked for, " +
    "which means this page and the backend are different versions of the " +
    "tool. Update whichever of the two is older.",
  "ERR_JOB_CANCELLED":
    "The job was cancelled before it finished, so there is no result to " +
    "show. Submit it again if you still want it.",
  "ERR_JOB_LEASE_LOST":
    "The worker running that job stopped holding it before it finished, " +
    "which usually means the backend was restarted or the machine slept " +
    "part-way through. Submit the request again.",
  "ERR_JOB_ATTEMPTS_EXHAUSTED":
    "The job failed on every attempt the backend was willing to make, so it " +
    "stopped retrying rather than looping forever. The failure from the last " +
    "attempt is in the backend's console output.",
  "ERR_JOB_FAILED":
    "The job failed without reporting a more specific reason than this. The " +
    "backend's console output is where the cause is written.",
  "ERR_JOB_REEXECUTION_REFUSED":
    "This run was interrupted on an earlier attempt, usually because the " +
    "backend crashed or was restarted part-way through. A run writes to the " +
    "controller, so the backend will not run it again on its own: this " +
    "attempt wrote nothing, and the earlier one may have left the controller " +
    "part-way through a case. Check the controller, then submit the run " +
    "again if you still want it.",

  // --- Paths the backend will not read or write ----------------------------
  // 0028 Consequences obliges the page to surface a path refusal as a
  // CONFIGURATION problem rather than as a fault in the engineer's project.
  // That framing and PATH_HELP are what the pre-SWEEP-A bespoke 400 branch
  // said, preserved here deliberately.
  "ERR_INGEST_PATH_REJECTED":
    "This is a configuration problem, not a fault in your project. " +
    PATH_HELP,
  "ERR_CONTEXT_PATH_REJECTED":
    "The backend refused a path while gathering the code to send. This is a " +
    "configuration problem, not a fault in your project. " + PATH_HELP,
  "ERR_SOURCE_PATH_REJECTED":
    "The backend will not read that file because its path falls outside the " +
    "folder it is allowed to read from. This is a configuration problem, not " +
    "a fault in your project. " + PATH_HELP,
  "ERR_SOURCE_FILE_NOT_FOUND":
    "The file is in the tool's index but is no longer on disk, so the index " +
    "is out of date. Ingest the project again in section 2.",
  "ERR_SOURCE_FILE_NOT_INDEXED":
    "The tool has not ingested that file, and it will only show you files it " +
    "has. Ingest the project that contains it in section 2, or pick a node " +
    "out of the tree in section 3.",
  "ERR_SOURCE_LINE_OUT_OF_RANGE":
    "The file on disk is shorter than the tool's index expects, so the index " +
    "is out of date. Ingest the project again in section 2.",

  // --- Asking the model (routes/generate.py) -------------------------------
  // The first of these is the first refusal a real user meets: nothing
  // configures a provider out of the box. It names all four variables
  // because a sentence that named only some would leave the reader stuck.
  "ERR_GENERATE_NOT_CONFIGURED":
    "No model is configured, so there is nothing to ask. Set " +
    "AUTOMATIONAI_LLM_PROVIDER to anthropic_cli, which is the separately " +
    "installed Claude CLI and the default, or to openai_compatible, which is " +
    "any OpenAI-compatible address including a model running on this " +
    "machine. For openai_compatible also set AUTOMATIONAI_LLM_ENDPOINT to " +
    "that address. AUTOMATIONAI_LLM_MODEL names the model to ask, and " +
    "AUTOMATIONAI_LLM_CREDENTIAL names a stored key, which a local endpoint " +
    "does not need. All four are read where the backend runs, so set them " +
    "there and restart it.",
  "ERR_GENERATE_PROVIDER_UNAVAILABLE":
    "The configured model could not be reached, refused the request, or ran " +
    "past its deadline. On anthropic_cli, the default, check that the " +
    "separately installed Claude CLI is signed in and that the model named " +
    "by AUTOMATIONAI_LLM_MODEL exists; a very long request can also exceed " +
    "the tool's deadline. On openai_compatible, check that the address in " +
    "AUTOMATIONAI_LLM_ENDPOINT is running and reachable from this machine, " +
    "and that the key named by AUTOMATIONAI_LLM_CREDENTIAL is the one it " +
    "expects. Nothing was generated and nothing was changed.",
  "ERR_GENERATE_INVALID_ANSWER":
    "The model answered, but not in the shape this tool requires, so the " +
    "answer was rejected rather than half-understood. That is the model " +
    "replying badly, not a fault in your project. Ask again; if it keeps " +
    "happening, ask for a smaller change or configure a more capable model.",
  // P15R-D, record 0125 decision 2. A refusal, not a fault: a budget this
  // small would have silently stripped the agent's safety instructions
  // while the project content still went out, so nothing is sent at all.
  // The context budget variable is deliberately not named here -- 0069
  // decision 6, pinned below: the packaged product cannot receive it.
  "ERR_GENERATE_BUDGET_TOO_SMALL":
    "The context budget is too small to even fit the agent's instructions " +
    "and your request, so nothing was sent to the model. Raise the budget " +
    "on the request, or leave it unset to use the default.",
  "ERR_GENERATE_JOB_NOT_FOUND":
    "That job is not a generation job this backend issued. An ingest job's " +
    "id will not work here -- the two are different kinds of work. Start a " +
    "generation in section 4 and use the id it reports.",
  "ERR_GENERATE_RESULT_NOT_READY":
    "The generation has not finished, so there is no answer to show yet. " +
    "Wait for the progress above to reach a finished state.",
  "ERR_GENERATE_RESULT_MISSING":
    "The backend recorded an answer for that job but can no longer find it " +
    "on disk, so it cannot be shown again. Run the generation again.",
  // P16R-F, closing P16M4-02. The file is THERE and cannot be read back --
  // told apart from MISSING above, which is the file being gone, for the
  // reason ERR_VERIFY_REPORT_UNREADABLE and ERR_REPAIR_TRACE_UNREADABLE are
  // told apart from their own siblings: one is a job that lost its answer,
  // the other is an answer that is there and damaged.
  "ERR_GENERATE_RESULT_UNREADABLE":
    "That job's answer is stored but this backend cannot read it back, so " +
    "it is being refused by name rather than shown half-understood. That " +
    "usually means the file was edited by hand, truncated, or written by a " +
    "different version of this tool. Run the generation again to store a " +
    "fresh one.",
  // P13-H2, records 0102 decision 2 and 0103 decision 3. THE ORDINARY CASE,
  // not a fault: the repair loop is off unless it has been switched on, so
  // most generations write no trace and most readers meet this first. The
  // sentence carries the ACTION and the backend's message carries the FACT --
  // explainCode composes the two, so a backend message written as advice
  // reaches the reader as the same instruction twice (0102 decision 5, the
  // finding P13-H's drill produced and the one no unit test here can see).
  "ERR_REPAIR_TRACE_NOT_FOUND":
    "Nothing is wrong: the loop is off unless AUTOMATIONAI_REPAIR_ENABLED is " +
    "set in the environment the backend was started in, and a generation that " +
    "ran without it has no repair history to show. Section 4 says the same " +
    "beside the Generate button.",
  // P13-H3, record 0104 decisions 2 and 5. The two states the tool could not
  // tell apart until the trace file became its own witness. Neither is a fault
  // in the generated code, and both sentences say so first: the answer above
  // was produced, checked and stored exactly as it would have been -- what is
  // missing is the RECORD of the checking, which is diagnostic only.
  "ERR_REPAIR_TRACE_INCOMPLETE":
    "The checking and repair loop did run for this change, but the record of " +
    "what it did was not finished -- usually because the backend was stopped " +
    "or lost its data directory partway through. The generated code itself is " +
    "unaffected and is still the answer the loop settled on. Run the " +
    "generation again if you need to see the iterations.",
  "ERR_REPAIR_TRACE_UNREADABLE":
    "A repair record is stored for this change but this backend cannot read " +
    "it, so it is being refused by name rather than shown half-understood. " +
    "That usually means the file was edited by hand, truncated, or written by " +
    "a different version of this tool. The generated code is unaffected. Run " +
    "the generation again to produce a fresh record.",
  "ERR_GENERATE_UNKNOWN_PROJECT":
    "Nothing indexed carries the project name you asked for, so the request " +
    "was refused before the model was asked -- nothing was generated and " +
    "nothing was spent. This is almost always two different names for what " +
    "looks like one thing: adding a project reports the folder that was " +
    "walked, while every search matches the PLC project inside that folder, " +
    "and the two are rarely spelled the same. The refusal lists the names " +
    "that do work; use one of those.",

  // --- Checking a change (routes/verify.py; 0087 decision 3, 0096) ---------
  // The page has no verification pane yet -- P13-H builds one. These
  // sentences exist because 0042 decision 2 makes a code without one a
  // refusal that reaches the user as whatever the backend happened to
  // phrase it, and that rule does not wait for a pane.
  //
  // AMENDED AT P13-F, NOT WEAKENED. The two below were written for a product
  // in which no engine consumed a verification job, and ERR_VERIFY_REPORT_-
  // NOT_READY said so: "a verification job you start now will never produce
  // one." That sentence stopped being true the moment P13-F registered the
  // task and made the declared 200 reachable (0087 decisions 2 and 3), and a
  // help sentence that is no longer true is worse than none -- it is the
  // display-that-lies 0075 decision 4 declined by name. The eleven codes the
  // verification task can now fail with follow it.
  "ERR_VERIFY_JOB_NOT_FOUND":
    "That job is not a verification job this backend issued. A generation " +
    "job's id will not work here -- the two are different kinds of work.",
  "ERR_VERIFY_REPORT_NOT_READY":
    "The verification has not finished, so there is no report to show yet. " +
    "Wait for the job to succeed and ask again; if it failed, the job's own " +
    "error says why.",
  "ERR_VERIFY_RESULT_MISSING":
    "That verification finished, but its report is no longer stored on " +
    "disk, so it cannot be shown again. Run the verification again.",
  "ERR_VERIFY_REPORT_UNREADABLE":
    "That verification's report is stored but this backend cannot read it " +
    "back, so it is being refused by name rather than shown half-understood. " +
    "Run the verification again to store a fresh one.",
  "ERR_VERIFY_NOT_CONFIGURED":
    "No model is configured, so there is nothing to check the change with. " +
    "Set one up on the Provider panel of this page, then run the " +
    "verification again.",
  "ERR_VERIFY_PROVIDER_UNAVAILABLE":
    "The model could not be reached, so the change was not checked. This is " +
    "the connection, not your code: nothing was wrong with the request. Try " +
    "again, and check the Provider panel if it keeps happening.",
  "ERR_VERIFY_NO_PROJECT":
    "That generation did not name a project, so the tool cannot work out " +
    "which files its changes belong to, and it never will for this job. " +
    "Generations started from this page always name one; run it again here.",
  "ERR_VERIFY_REQUIREMENTS_NOT_FOUND":
    "No requirements have been written down yet, so there is nothing to " +
    "check the change against. Extract the requirements from your " +
    "specification first, read them, and approve them.",
  "ERR_VERIFY_REQUIREMENTS_UNREADABLE":
    "The requirements file could not be read -- it has been edited into " +
    "something the tool does not recognise. The refusal names what is wrong " +
    "with it. Fix that, or extract the requirements again.",
  "ERR_VERIFY_REQUIREMENTS_NOT_APPROVED":
    "The requirements are still a draft, and nothing is checked against " +
    "requirements nobody has read. Open the requirements file, read the " +
    "list, correct anything the model got wrong, and set \"approval\" to " +
    "\"approved\".",
  "ERR_VERIFY_PATH_REJECTED":
    "One of the files that change refers to sits outside the folder the " +
    "tool is allowed to read, so nothing was checked. Add the project again " +
    "from the folder that really contains it.",
  "ERR_VERIFY_NOT_PRODUCIBLE":
    "The change could not be turned into finished code, so there was " +
    "nothing to check. The refusal names the member and the block it could " +
    "not produce; that is the same reason the diff would refuse.",
  "ERR_VERIFY_INVALID_REPORT":
    "The model did not return a usable answer after several tries -- most " +
    "often it quoted code that is not in the file, or missed a requirement. " +
    "Nothing was reported rather than something unreliable. Run it again.",
  "ERR_VERIFY_SPAN_MISMATCH":
    "The tool found the quoted code but could not agree with itself about " +
    "where it sits, so it refused to show a report pointing at the wrong " +
    "place. This is a fault in the tool, not in your project; please report " +
    "it.",

  // --- The requirements list (P13-H, record 0101 decision 3) --------------
  //
  // Six codes, and every one of them is the FIRST thing in the product that
  // could report on this store at all: until P13-H nothing wrote a
  // requirements file, so none of these situations had a way to be reached,
  // let alone explained.
  "ERR_REQUIREMENTS_NOT_FOUND":
    "No requirements have been drafted yet, which is the ordinary state " +
    "before you draft or write some. Use the buttons above the list.",
  "ERR_REQUIREMENTS_UNREADABLE":
    "A requirements file exists but the tool cannot read it as a " +
    "requirements list. If you edited it outside this page, the detail says " +
    "what is wrong with it. Drafting a new list replaces it.",
  "ERR_REQUIREMENTS_APPROVED_EXISTS":
    "A requirements list that someone has already approved is stored, and " +
    "drafting a new one would replace it. Nothing was sent to the model and " +
    "nothing was changed. Tick \"Replace a list I have already approved\" if " +
    "that is what you meant.",
  "ERR_REQUIREMENTS_NOT_CONFIGURED":
    "Drafting requirements needs a model, and none is configured. Open " +
    "\"Which AI provider this sends to\" below and set one. You can still " +
    "write the list by hand and save it without configuring anything.",
  "ERR_REQUIREMENTS_PROVIDER_UNAVAILABLE":
    "The tool reached the configured model and the call failed. Nothing was " +
    "stored. Check the provider settings below, and that the machine can " +
    "reach whatever address they name.",
  "ERR_REQUIREMENTS_INVALID_DRAFT":
    "The model did not return a usable requirements list in the attempts " +
    "the tool was willing to make, so nothing was stored and any previous " +
    "list is untouched. Try again, or describe the change above in more " +
    "specific terms.",

  // --- Drafting formal properties (P14-G; 0113 decision 7) -----------------
  //
  // ERROR_HELP entries and nothing else. The review screen is P14-H's: this
  // block adds no control, no journey step and no rendering. The table is
  // here because `test_every_backend_code_has_a_sentence` demands it, and it
  // fired naming all four of these before any of them was written.
  //
  // Each sentence says what to DO. The backend message states the FACT, and
  // `explainCode` composes the two -- so a sentence that repeated the backend
  // message would reach the reader as the same thing twice, which is the
  // defect the P13-H drill saw on screen and no unit test could see.
  "ERR_FORMALIZE_NO_REQUIREMENTS":
    "There is nothing to write formal properties for: either no requirements " +
    "list has been drafted, or none of the requirements in it was marked as " +
    "one that could be stated formally. Draft or write a list first. Nothing " +
    "was sent to the model.",
  "ERR_FORMALIZE_NOT_CONFIGURED":
    "Drafting formal properties needs a model, and none is configured. Open " +
    "\"Which AI provider this sends to\" below and set one. You can still " +
    "write a property by hand into the list and save it.",
  "ERR_FORMALIZE_PROVIDER_UNAVAILABLE":
    "The tool reached the configured model and the call failed. Nothing was " +
    "stored and your requirements are untouched. Check the provider settings " +
    "below, and that the machine can reach whatever address they name.",
  "ERR_FORMALIZE_INVALID_DRAFT":
    "The model did not return usable formal properties in the attempts the " +
    "tool was willing to make, so nothing was stored and your requirements " +
    "are untouched. This usually means it kept naming signals that are not " +
    "in the code it was shown; select the POUs the requirements are about " +
    "and try again.",
  // 0171 decision 5 (P16R-L): 0125's delivered-or-nothing rule at the
  // formalize route. The context budget variable is deliberately not named
  // here -- 0069 decision 6, pinned in test_ui_generate.py.
  "ERR_FORMALIZE_BUDGET_TOO_SMALL":
    "The context budget is too small to even fit the agent's instructions " +
    "and the requirements, so nothing was sent to the model and your " +
    "requirements are untouched. Raise the budget on the request, or leave " +
    "it unset to use the default.",

  // --- Reviewing a change (P3-C2's pane; the sentences land here) ----------
  "ERR_DIFF_NO_PROJECT":
    "That generation did not name a project, so the tool cannot work out " +
    "which files its changes belong to, and it never will for this job. " +
    "Generations started from this page always name one; run it again here.",
  "ERR_DIFF_PATH_REJECTED":
    "The change names a file outside the project the tool is allowed to work " +
    "in, so no comparison was produced. Check the project path in section 2.",
  "ERR_DIFF_NOT_PRODUCIBLE":
    "The generated change could not be written back into the original " +
    "file's structure, so there is nothing to compare. The detail names the " +
    "member and the block it failed on; ask again for that member alone, or " +
    "ask for a smaller change.",

  // --- Writing a change into the project (P3-C2's button) ------------------
  "ERR_APPLY_NO_PROJECT":
    "That generation did not name a project, so the tool cannot work out " +
    "which files to write and will not guess. Generations started from this " +
    "page always name one; run it again here.",
  "ERR_APPLY_PATH_REJECTED":
    "The change names a file outside the project the tool is allowed to " +
    "write to, so nothing was written. Check the project path in section 2.",
  "ERR_APPLY_NOT_PRODUCIBLE":
    "The change could not be written back into the original file's " +
    "structure, so nothing was written. The detail names the member and the " +
    "block it failed on.",
  "ERR_APPLY_CONFIRMATION_MISMATCH":
    "The files you confirmed are no longer the files this change resolves " +
    "to, so nothing was written. This is the safety check doing its job: the " +
    "project altered between the comparison you reviewed and the moment you " +
    "confirmed it. Look at the comparison again and confirm from what it " +
    "shows you now.",
  "ERR_APPLY_WRITE_FAILED":
    "The tool could not write into your project. The usual causes are the " +
    "file being open in TwinCAT or marked read-only. Close it, make it " +
    "writable, and try again. Every original is copied into the tool's own " +
    "data directory before anything is written, so the previous contents are " +
    "recoverable.",

  // --- Simulation-in-the-loop (P16-A, 0130 decision 3; P16-B, 0132; P16-D, 0136)
  // Three refusals coined when both SITL write routes were typed and made
  // honest (P16-A): no transport exists behind either yet, so each refuses
  // rather than claiming success or queueing work nothing will run (DEF-63).
  // Two more at P16-B, when the Production Safety Interlock's allowlist
  // went in front of both routes (0132 decision 5): the guard refuses an
  // unregistered id, and a registered one was refused by the route because
  // that release had no transport to reach it. At P16-D the ADS client and
  // the connection pre-flight arrived (0136 decision 4): that third refusal
  // is retired, and both write routes now pre-flight a registered target
  // after the guard and refuse three ways instead -- unreachable, not in
  // RUN, or fine but with nothing to hand it to yet -- so the page can tell
  // the three apart by code. The sentences describe the product as it is;
  // the SITL panel is P16-I's, exactly as 0087 decision 3's two sentences
  // preceded the pane P13-H built. At P16-F (0138) the staged deploy arrived
  // and the deploy route stopped refusing a reachable target: six codes join
  // -- the project check the deploy runs before it touches the network, the
  // two ways the job itself fails, and the three the deploy record's own
  // address draws -- and two sentences below are re-trued, because "cannot
  // deploy" and "a deploy is refused" both stopped being true of this
  // version. Census 61 -> 64 at P16-A, 64 -> 66 at P16-B, 66 -> 68 at P16-D
  // and 68 -> 74 at P16-F, amended and not weakened.
  "ERR_SITL_NO_TARGET_REGISTERED":
    "No simulation target is registered, so the tool will neither deploy " +
    "to one nor run test cases against one. The allowlist of simulation " +
    "targets is empty until you register one on purpose at /config/sitl, " +
    "and while it is empty every deploy and every run is refused by " +
    "design rather than sent anywhere.",
  "ERR_SITL_TARGET_NOT_REGISTERED":
    "The target named in the request is not on the allowlist of " +
    "simulation targets, so nothing was sent to it. Only a target you " +
    "registered at /config/sitl can be deployed to or run against: check " +
    "the id against the registered list, or register that target first.",
  "ERR_SITL_TARGET_UNREACHABLE":
    "The target is registered, but the connection pre-flight could not " +
    "reach it, so nothing was written. Check the host you registered for " +
    "it and that TwinCAT's AMS router, or the simulated target, is " +
    "listening there. Over the network the PLC must also hold a static " +
    "route back to this machine: the report in the detail says which step " +
    "failed and names the exact route to add.",
  "ERR_SITL_TARGET_NOT_RUNNING":
    "The target is registered and answered the pre-flight, but its PLC " +
    "runtime is not in RUN, so no test cases were run. Start the runtime in " +
    "TwinCAT and try again; the report in the detail names the state it " +
    "is in. Only a run is refused for this: a deploy accepts a stopped " +
    "runtime, because waiting for you to activate it is what a deploy does.",
  "ERR_SITL_JOB_NOT_FOUND":
    "That job is not a simulation run this backend issued. A generation or " +
    "verification job's id will not work here -- they are different kinds " +
    "of work.",
  "ERR_SITL_RESULT_NOT_READY":
    "That simulation run has not produced results yet. Watch the job: it " +
    "stores every case's outcome in one go when the batch finishes, so a " +
    "run that is still going has nothing to show. If the job failed, its " +
    "own error says why and no results were ever written.",
  "ERR_SITL_RESULT_UNREADABLE":
    "That simulation run finished, and the file holding its results cannot " +
    "be read -- it is there and damaged, which usually means the tool was " +
    "killed mid-write or the file was edited by hand. The run itself did " +
    "happen; run the cases again to get results you can read.",
  "ERR_SITL_RUN_DUPLICATE_CASE_ID":
    "Two of the cases in this run share an id, so the whole run was refused " +
    "and nothing was written. A run keeps one recording per case id, so a " +
    "batch like this would drive the controller for both cases and then " +
    "lose one of the two recordings. The message names the id. Give every " +
    "case its own id, store the set again, and run it.",
  "ERR_SITL_RUN_NO_APPROVED_CASES":
    "Nothing has been approved to run, so the request was refused before " +
    "the target was contacted. Draft the test cases, read them, and mark " +
    "the set approved -- a run only ever executes cases a person signed " +
    "off, because the values they carry are written into a controller.",
  "ERR_SITL_RUN_CASE_NOT_APPROVED":
    "One of the cases you asked to run is not in the approved set, so the " +
    "whole run was refused and nothing was written. The message names it. " +
    "If you edited a case after approving the set, approve the set again " +
    "so what runs is what you read.",
  "ERR_SITL_RUN_REQUIREMENTS_CHANGED":
    "The approved requirements have changed since these test cases were " +
    "drafted from them, so the cases may no longer test what they claim " +
    "to and nothing was written. Draft the cases again against the current " +
    "requirements, read the new set, and approve it.",
  "ERR_SITL_RUN_NO_DEPLOY":
    "No deploy has been verified for this target, so nothing says which " +
    "variables it was given and the run was refused before the target was " +
    "written to. Deploy the project to this target and finish activating " +
    "it in TwinCAT; the deploy confirms the variables, then run the cases.",
  "ERR_SITL_RUN_DEPLOY_NOT_FOUND":
    "The deploy you named cannot bound this run: there is no such deploy, " +
    "it never reached verified, or it was staged for a different target. " +
    "The message says which. Leave the deploy out of the request and the " +
    "tool uses the newest verified one for this target.",
  "ERR_SITL_RUN_VAR_NOT_DEPLOYED":
    "A case names a variable the deployed program does not offer, so the " +
    "run was refused and nothing was written. The message names the case, " +
    "the variable, and whether the project never declared it or the target " +
    "did not know it -- a name the project never declares is a case to fix; " +
    "one the target did not know usually means that part was left out of " +
    "the simulation project, or its global list is not compiled in.",
  "ERR_SITL_RUN_VALUE_TYPE":
    "A value in one of the cases does not fit the type the target declares " +
    "for that variable, so the whole run was refused and NOTHING was " +
    "written -- every value is checked before the first write for exactly " +
    "this reason. The message names the case, the variable, the declared " +
    "type and what was offered. If the type is a structure, an array or an " +
    "enum, this version cannot write it at all.",
  "ERR_SITL_RUN_ALREADY_RUNNING":
    "Another run is already driving this target, and two runs writing to " +
    "one controller would leave both sets of results meaningless -- so this " +
    "one was refused before it wrote anything. The message names the job " +
    "that holds it: wait for it to finish, or cancel it. A run against a " +
    "different target is unaffected.",
  "ERR_SITL_RUN_FAILED":
    "The run could not be completed: the connection dropped, a variable " +
    "went missing between the check and the batch, or the results could " +
    "not be stored. THE VALUES ANY CASES THAT RAN ALREADY WROTE ARE STILL " +
    "ON THE CONTROLLER -- the tool does not put them back, because the " +
    "program keeps running and restoring them would be a guess. Check the " +
    "target before you run again.",
  "ERR_SITL_PROJECT_NOT_INDEXED":
    "The project named in the deploy request has no ingested code, so there " +
    "is nothing to stage and the target was never contacted. Ingest the " +
    "project first, or use the name the ingest report stamped on it -- the " +
    "PLC project name, which is often not the folder name you picked.",
  "ERR_SITL_STAGING_FAILED":
    "The deploy could not copy your project's code into its staging folder, " +
    "so nothing was sent anywhere. The message names the file it stopped " +
    "on: the usual causes are that the file has moved or been renamed since " +
    "the ingest, or that the tool's data directory could not be written.",
  "ERR_SITL_ACTIVATION_TIMEOUT":
    "The deploy staged your code and waited fifteen minutes for the target " +
    "to reach RUN, and it never did. Nothing was written to the controller. " +
    "The deploy record shows the last state the target was seen in, which " +
    "is the place to start: finish the activation in TwinCAT and deploy " +
    "again, or open the record to see how far it got.",
  "ERR_SITL_DEPLOY_JOB_NOT_FOUND":
    "That job is not a staged deploy this backend issued. A generation, a " +
    "verification or a simulation run job's id will not work here -- they " +
    "are different kinds of work.",
  "ERR_SITL_DEPLOY_RESULT_NOT_READY":
    "That deploy has not written its record yet. The record appears as soon " +
    "as staging finishes, well before the job does, so this usually means " +
    "the job is still copying files -- or that it failed before it got " +
    "there, in which case the job's own status says why.",
  "ERR_SITL_DEPLOY_RESULT_UNREADABLE":
    "That deploy's record is on disk and cannot be read: the file is torn " +
    "or is not what the tool wrote, which a crash part-way through a write " +
    "can leave behind. The staged files and the checklist beside it are " +
    "unaffected. Run the deploy again to rewrite the record.",
  "ERR_SITL_CASES_NOT_FOUND":
    "No test cases have been drafted yet, which is the ordinary state " +
    "before you draft some. Approve the requirements list first, then ask " +
    "the tool to draft cases from it.",
  "ERR_SITL_CASES_UNREADABLE":
    "A test-case file exists but the tool cannot read it as a test-case " +
    "set. If you edited it outside this page, the detail says what is wrong " +
    "with it. Drafting a new set replaces it.",
  "ERR_SITL_CASES_APPROVED_EXISTS":
    "A test-case set that someone has already approved is stored, and " +
    "drafting a new one would replace it. Nothing was sent to the model and " +
    "nothing was changed. Ask to replace the approved set if that is what " +
    "you meant.",
  "ERR_SITL_CASES_NO_APPROVED_REQUIREMENTS":
    "Test cases are drafted from an approved requirements list, and there " +
    "is none: no list has been drafted, or the stored one is not approved, " +
    "or it cannot be read, or it holds no requirements. Approve the " +
    "requirements list first. Nothing was sent to the model.",
  "ERR_SITL_CASES_STALE_INDEX":
    "Test cases are not drafted from code the index cannot vouch for. The " +
    "detail above names the file. Ingest the project again in section 2, " +
    "then retry. Nothing was sent to the model.",
  "ERR_SITL_CASES_BUDGET_TOO_SMALL":
    "The context budget was too small to fit both the instructions the tool " +
    "sends the model and your selection, so nothing was sent. The detail " +
    "above says which part did not fit and what the budget was. Raise the " +
    "budget on this request, or select fewer POUs, and retry.",
  "ERR_SITL_CASES_NO_CODE":
    "No code reached the prompt: nothing was selected, or nothing selected " +
    "fit the budget. Select the POUs the requirements are about, the " +
    "program that instantiates them included, and retry. Nothing was sent " +
    "to the model.",
  "ERR_SITL_CASES_NOT_CONFIGURED":
    "Drafting test cases needs a model, and none is configured. Open " +
    "\"Which AI provider this sends to\" below and set one. You can still " +
    "write test cases by hand and store them.",
  "ERR_SITL_CASES_PROVIDER_UNAVAILABLE":
    "The tool reached the configured model and the call failed. Nothing was " +
    "stored and your requirements are untouched. Check the provider " +
    "settings below, and that the machine can reach whatever address they " +
    "name.",
  "ERR_SITL_CASES_INVALID_DRAFT":
    "The model did not return usable test cases in the attempts the tool " +
    "was willing to make, so nothing was stored and your requirements are " +
    "untouched. This usually means it kept naming variables that are not in " +
    "the code it was shown, or left a step half-written; select the program " +
    "that instantiates the blocks as well as the blocks themselves, and try " +
    "again.",
  "ERR_SITL_CASES_DUPLICATE_ID":
    "Two of the cases in this set share an id, so nothing was stored and " +
    "the set on disk is untouched. A run keeps one recording per case id, " +
    "so a set like this would lose one of the two recordings while " +
    "reporting both results. The message names every repeated id. Give " +
    "every case its own id and store the set again.",
  "ERR_SITL_CASES_RUN_IN_PROGRESS":
    "A simulation run is queued or running, and a run executes the test " +
    "cases it reads when it starts -- so the set was not replaced and " +
    "nothing was changed. The message names the run. Wait for it to " +
    "finish, or cancel it, then store the set again.",

  // The Telemetry Replay Handler's twenty (P16-H, 0149, 0150 decision 4).
  // Every one of them says something TRUE about an import: 0150 decision 4
  // put reuse of the run's and the drafter's codes to the operator and it was
  // declined, because "That simulation run has not produced results yet ...
  // run the cases again" is false for an import, which executes no cases.
  "ERR_REPLAY_NO_ROOT_REGISTERED":
    "No folder is registered for telemetry logs, so nothing was opened. " +
    "This is deliberate: the tool only reads logs from folders you have " +
    "named. Register the folder your fault logs are in, then import again.",
  "ERR_REPLAY_PATH_NOT_ALLOWED":
    "That file is not inside a registered log folder, so nothing was " +
    "opened. Either move the log into a folder you have registered, or " +
    "register the folder it is already in. A shortcut or a path with \"..\" " +
    "in it that leads out of a registered folder is refused the same way.",
  "ERR_REPLAY_FILE_UNREADABLE":
    "The log is in a registered folder and could not be read. The detail " +
    "above says why -- usually the file has been moved or deleted since you " +
    "picked it, another program is holding it open, or it is not UTF-8 " +
    "text. Nothing was imported.",
  "ERR_REPLAY_FILE_TOO_LARGE":
    "The log is larger than this tool will read. The detail above gives its " +
    "size and the limit. Export a shorter recording -- the window around " +
    "the fault is what a replay needs -- and import that.",
  "ERR_REPLAY_CSV_MALFORMED":
    "The log is not a table this tool can read. The detail above says which " +
    "row or column is the problem: a missing header, two columns with the " +
    "same name, a row with the wrong number of cells, a time column it " +
    "could not read, or rows that go backwards in time. Nothing was " +
    "imported.",
  "ERR_REPLAY_TOO_MANY_ROWS":
    "The log has more rows than this tool will read. Export the window the " +
    "fault is in rather than the whole recording, and import that.",
  "ERR_REPLAY_TOO_MANY_COLUMNS":
    "The log has more channels than this tool will read. A recording with " +
    "this many is not one you would review column by column: export the " +
    "channels the fault is about and import those.",
  "ERR_REPLAY_STALE_INDEX":
    "Test cases are not built from code the index cannot vouch for. The " +
    "detail above names the file that changed after it was indexed. Ingest " +
    "the project again in section 2, then retry. Nothing was sent to the " +
    "model.",
  "ERR_REPLAY_BUDGET_TOO_SMALL":
    "The context budget was too small to fit both the instructions the tool " +
    "sends the model and your selection, so nothing was sent. The detail " +
    "above says which part did not fit and what the budget was. Raise the " +
    "budget on this request, or select fewer POUs, and retry.",
  "ERR_REPLAY_NO_CODE":
    "No code reached the prompt: nothing was selected, or nothing selected " +
    "fit the budget. The importer binds the log's columns to variables in " +
    "your code, so with no code there is nothing to bind them to. Select " +
    "the POUs the fault is about and retry. Nothing was sent to the model.",
  "ERR_REPLAY_NOT_CONFIGURED":
    "Some of the log's columns could not be matched to a variable by name, " +
    "and working out what they are needs a model -- none is configured. " +
    "Open \"Which AI provider this sends to\" below and set one. A log " +
    "whose columns are already full symbol paths, as a TwinCAT Scope export " +
    "usually is, imports with no model at all.",
  "ERR_REPLAY_PROVIDER_UNAVAILABLE":
    "The tool reached the configured model and the call failed. Nothing was " +
    "imported and your stored test cases are untouched. Check the provider " +
    "settings below, and that the machine can reach whatever address they " +
    "name.",
  "ERR_REPLAY_NO_MAPPING":
    "The model did not return a usable column mapping in the attempts the " +
    "tool was willing to make, so nothing was imported. Selecting the " +
    "program that instantiates the blocks, as well as the blocks " +
    "themselves, gives it more names to choose from. You can also map the " +
    "columns yourself and import again.",
  "ERR_REPLAY_UNKNOWN_VARIABLE":
    "A column was bound to a name that is not in the code that was shown, " +
    "so nothing was imported. The detail above names the column and the " +
    "name. This is checked the same way whether the model proposed the " +
    "binding or you confirmed it -- a replay that writes to a signal your " +
    "code does not have would not reproduce anything.",
  "ERR_REPLAY_GAP_TOO_LONG":
    "The log jumps forward in time by more than the simulator will wait in " +
    "one step. The detail above names both timestamps. This is refused now, " +
    "while you still have the file in front of you, rather than during a " +
    "run where it would look like the controller had stopped. Import a " +
    "window that does not span the gap.",
  "ERR_REPLAY_TOO_MANY_STEPS":
    "This window needs more steps than a single test case may carry. Every " +
    "step is a real write to the controller when the case runs, so the " +
    "limit bounds that too. The detail above says how far into the window " +
    "the limit is reached, so you can ask for a window ending there.",
  "ERR_REPLAY_EMPTY_WINDOW":
    "The time window you asked for holds no samples. The detail above gives " +
    "the range this log actually covers, measured in milliseconds from its " +
    "first row. The window was not quietly moved to fit -- importing a " +
    "different window from the one you asked for would reproduce something " +
    "that did not happen.",
  "ERR_REPLAY_JOB_NOT_FOUND":
    "That job is not a telemetry import this backend issued. A drafting, " +
    "simulation-run or generation job's id will not work here -- they are " +
    "different kinds of work.",
  "ERR_REPLAY_RESULT_NOT_READY":
    "That telemetry import has not produced cases yet. Watch the job: it " +
    "writes its cases in one go when the import finishes, so an import that " +
    "is still going has nothing to show. If the job failed, its own error " +
    "says why and no cases were ever written.",
  "ERR_REPLAY_RESULT_UNREADABLE":
    "That telemetry import finished, and the file holding its cases cannot " +
    "be read -- it is there and damaged, which usually means the tool was " +
    "killed mid-write or the file was edited by hand. The import itself did " +
    "happen; import the log again to get cases you can read.",
  "ERR_MANUAL_NOT_FOUND":
    "The manual file or identifier could not be found in the manual store or " +
    "allowed directories. Check the relative manual path under testdata/manuals " +
    "or data/manuals and try again.",
  "ERR_MANUAL_PATH_REJECTED":
    "The manual path points outside the repository manuals folder or the " +
    "configured workspace and data manual directories, so the backend refused to " +
    "read it. Place manuals under data/manuals or testdata/manuals.",
  "ERR_RLM_NOT_CONFIGURED":
    "No usable root or sub-reader language model is configured yet. Select a " +
    "provider and model (and stored credential name for hosted APIs) before " +
    "running RLM research.",
  "ERR_RLM_PROVIDER_UNAVAILABLE":
    "The configured LLM or Split RLM sub-reader provider failed to respond or " +
    "rejected the request. Check endpoint reachability, model name, or stored " +
    "DPAPI credentials and try again."
};

function el(id) {
  return document.getElementById(id);
}

function clear(node) {
  while (node.firstChild) {
    node.removeChild(node.firstChild);
  }
}

function textNode(tag, className, text) {
  var node = document.createElement(tag);
  if (className) {
    node.className = className;
  }
  node.textContent = text;
  return node;
}

// ---------------------------------------------------------------------------
// The credential -- 0039 decisions 1 and 2
// ---------------------------------------------------------------------------

function readToken() {
  var field = el("token");
  return field ? field.value.trim() : "";
}

function remember(key, value) {
  try {
    if (value) {
      window.sessionStorage.setItem(key, value);
    } else {
      window.sessionStorage.removeItem(key);
    }
  } catch (error) {
    // Storage can be disabled by browser policy. The page still works; the
    // value simply does not survive a reload. Not worth an interruption.
  }
}

function recall(key) {
  try {
    return window.sessionStorage.getItem(key);
  } catch (error) {
    return null;
  }
}

function rememberToken(token) {
  remember(TOKEN_STORAGE_KEY, token);
}

// The view preference rides localStorage rather than the sessionStorage the
// two helpers above use. See the note at GRAPH_VIEW_STORAGE_KEY for why the
// two storages sit side by side deliberately.
function rememberView(on) {
  try {
    window.localStorage.setItem(
      GRAPH_VIEW_STORAGE_KEY,
      on ? GRAPH_VIEW_ON : GRAPH_VIEW_OFF
    );
  } catch (error) {
    // Storage can be disabled by browser policy. The view still switches; the
    // choice simply does not survive a reload. Not worth an interruption.
  }
}

function recallView() {
  try {
    return window.localStorage.getItem(GRAPH_VIEW_STORAGE_KEY) === GRAPH_VIEW_ON;
  } catch (error) {
    // Absence, a hand-edited value and a throw all mean the same thing: off.
    // The page must never fail to load because a preference could not be read.
    return false;
  }
}

// The auto-check preference (0102 decision 3, stored where 0103 decision 2
// puts it). Modelled on the pair above exactly, with the ONE difference that
// note names: this one fails to ON.
function rememberAutoCheck(on) {
  try {
    window.localStorage.setItem(
      AUTO_CHECK_STORAGE_KEY,
      on ? AUTO_CHECK_ON : AUTO_CHECK_OFF
    );
  } catch (error) {
    // Storage can be disabled by browser policy. The checkbox still governs
    // this session; the choice simply does not survive a restart. Not worth
    // an interruption, and not worth failing to check over.
  }
}

// ANYTHING that is not exactly the stored "off" literal means ON -- 0102
// decision 3, and the comparison is written that way round on purpose. Absence,
// a hand-edited value, a half-written value and a storage that throws all land
// on the checking state, which is the direction that costs a model call rather
// than the direction that silently stops checking a change before it is written
// into an engineer's files.
function recallAutoCheck() {
  try {
    return window.localStorage.getItem(AUTO_CHECK_STORAGE_KEY) !== AUTO_CHECK_OFF;
  } catch (error) {
    return true;
  }
}

function restoreSettings() {
  var stored = recall(TOKEN_STORAGE_KEY);
  if (stored) {
    el("token").value = stored;
  }
  var size = recall(WINDOW_SIZE_STORAGE_KEY);
  el("window-size").value =
    size !== null && size !== "" ? size : String(DEFAULT_WINDOW_SIDE);
}

// The header's name is not the secret; its value is. 0039 decision 3.
function authHeaders(token) {
  return {
    "Authorization": "Bearer " + token,
    "Content-Type": "application/json"
  };
}

// ---------------------------------------------------------------------------
// Reporting
// ---------------------------------------------------------------------------

// The four reporting helpers below take a JOURNEY rather than writing fixed
// element ids. See the JOURNEYS note further down for why.
function setStatus(journey, text) {
  el(journey.statusId).textContent = text;
}

function showBox(id, text) {
  var box = el(id);
  box.textContent = text;
  if (text) {
    box.classList.add("shown");
  } else {
    box.classList.remove("shown");
  }
}

function setJobError(journey, text) {
  showBox(journey.errorId, text);
}

function setBrowseError(text) {
  showBox("browse-error", text);
}

function setProgress(journey, fraction) {
  // JobModel.progress is a float 0.0 to 1.0 (backend/app/jobs.py:51), not a
  // percentage. Converting it is this page's job.
  var bounded = Math.max(0, Math.min(1, Number(fraction) || 0));
  var percent = Math.round(bounded * 100);
  el(journey.barId).style.width = percent + "%";
  el(journey.trackId).setAttribute("aria-valuenow", String(percent));
  return percent;
}

// The error envelope is FLAT -- code, message, detail, correlation_id
// (backend/app/errors.py:16-23) -- not nested under an "error" key.
function envelopeMessage(payload, fallback) {
  if (payload && typeof payload.message === "string" && payload.message) {
    return payload.message;
  }
  return fallback;
}

// The backend's messages are phrases, not sentences: ProjectPathRejectedError
// raises its forward-slash-separator rule with no terminating full stop
// (project_walk.py:128-131). Concatenating the page's own guidance straight
// onto that ran two sentences together on screen, which the observation caught.
function sentence(text) {
  return /[.!?]$/.test(text) ? text : text + ".";
}

function fatal(message) {
  var error = new Error(message);
  error.fatal = true;
  return error;
}

function releaseButton(journey) {
  el(journey.buttonId).disabled = false;
}

function readBody(response) {
  return response
    .json()
    .catch(function () {
      return null;
    })
    .then(function (payload) {
      return { status: response.status, ok: response.ok, payload: payload };
    });
}

// SWEEP-A's dispatch -- 0042 decision 2. The key is the envelope's CODE, not
// the HTTP status. Status cannot tell these apart: /generate/{job_id}/result
// answers 404 for three distinguishable situations (0032 decision 1) and five
// apply codes share one 404 (0038 decision 5).
//
// The reader gets the backend's own words first -- they carry the specific
// fact, the path or the variable, which a 32-entry table cannot hold -- and
// then this page's sentence about what to do. Both halves pass through
// sentence(), because the backend's messages are phrases rather than
// sentences and running them together is a defect P3-B observed on screen.
//
// hasOwnProperty rather than a bare lookup: "constructor" and "toString" are
// truthy on any object literal, and an envelope carrying one as its code
// would otherwise reach the user as a rendered function.
function explainCode(payload) {
  var code = payload && typeof payload.code === "string" ? payload.code : "";
  if (!Object.prototype.hasOwnProperty.call(ERROR_HELP, code)) {
    return null;
  }
  var detail = envelopeMessage(payload, "");
  var help = ERROR_HELP[code];
  return detail ? sentence(detail) + " " + sentence(help) : sentence(help);
}

// One place that turns an HTTP refusal into a sentence a human can act on.
function refusalMessage(result, fallback) {
  var explained = explainCode(result.payload);
  if (explained) {
    return explained;
  }
  // No code, or a code this page has never heard of -- which means a backend
  // newer than this script. The status dispatch SWEEP-A replaced is kept for
  // exactly that case, because "unknown code" must still say something.
  if (result.status === 401) {
    return (
      "The backend refused the session token. Check that what you pasted " +
      "matches AUTOMATIONAI_IPC_TOKEN exactly."
    );
  }
  if (result.status === 422) {
    return "The backend rejected the request as invalid: " +
      sentence(envelopeMessage(result.payload, "the body failed validation"));
  }
  return sentence(
    envelopeMessage(result.payload, fallback + " (" + result.status + ")")
  );
}

// The same table reached from a JOB ROW rather than from an HTTP response --
// 0042 decision 4, and the one asymmetry in the sweep. A generation fails
// asynchronously, and GenerateFailure (generate.py:191-202) exists precisely
// so the executor writes the real code into JobModel.error instead of a
// blanket ERR_JOB_FAILED. Without this, the three most likely first-run
// failures -- nothing configured, endpoint unreachable, model answered badly
// -- would all arrive as "the job ended as failed".
function jobErrorMessage(job, what) {
  var explained = explainCode(job.error);
  if (explained) {
    return "The " + what + " ended as " + job.state + ". " + explained;
  }
  return (
    "The " + what + " ended as " + job.state + ". " +
    sentence(envelopeMessage(job.error, "The backend recorded no further detail"))
  );
}

function postJson(url, token, body) {
  return fetch(url, {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify(body)
  }).then(readBody);
}

// ---------------------------------------------------------------------------
// JOURNEYS -- two kinds of work, one poller (P3-C, 0042 Consequences)
// ---------------------------------------------------------------------------
//
// Ingest and generation are different requests that produce the SAME kind of
// thing: a job row polled through GET /jobs/{job_id} until it reaches a
// terminal state. Before P3-C the poller was hardwired to the ingest pane --
// it wrote #job-status and #job-error by name, moved the one progress bar,
// re-enabled #ingest, and called loadGraph() on success.
//
// It is parameterised rather than copied. A second 55-line polling loop is
// two places for one bug to live, and no gate in this repository can watch
// either of them run. Decided in flight under master plan 6.4; the pin is
// that test_ui_workspace.py's ingest constants pass unchanged and that
// test_ui_generate.py asserts the generate journey names its own elements.

var INGEST_JOB = {
  noun: "ingest",
  statusId: "job-status",
  errorId: "job-error",
  trackId: "progress-track",
  barId: "progress-bar",
  buttonId: "ingest",
  onSucceeded: function (job) {
    // The graph the ingest just built is what the browse pane exists to show,
    // so it is loaded without making the operator ask twice.
    loadGraph();
    // And what the ingest made of the project -- the stamped PLC names and
    // every warning it recorded -- is rendered where the engineer is already
    // looking (DEF-58, P9-H3).
    loadIngestFindings(job);
  }
};

// The requirements draft (P13-H). A THIRD journey through the same poller,
// which is the whole reason P3-C parameterised it rather than copying it: a
// second 55-line polling loop would be two places for one bug to live, and a
// third would be three. Nothing about pollJob changes here.
var REQUIREMENTS_JOB = {
  noun: "requirements draft",
  statusId: "requirements-status",
  errorId: "requirements-error",
  trackId: "requirements-progress-track",
  barId: "requirements-progress-bar",
  buttonId: "requirements-draft",
  onSucceeded: function () {
    // The task deliberately returns no result_ref (0101 decision 3): a
    // drafted set is not per-job, it lands at the fixed key. So the answer is
    // read from the store rather than from the row.
    loadRequirements("Drafted.");
  }
};

// Drafting the formal properties (P14-H, record 0114 decision 6). A FIFTH
// journey through the same poller, and a descriptor of its own BY FORCE
// rather than by taste. Three of the four shapes this could have taken are
// closed:
//
//   reusing REQUIREMENTS_JOB above passes every test and is wrong on the
//     page -- releaseButton re-enables journey.buttonId, so pressing Draft
//     formal properties would re-enable the EXTRACTION button;
//   a fifth descriptor sharing the status, error or progress ids fails
//     test_ui_generate.py's collision check, by design;
//   a descriptor derived inside a function evades the regex that finds the
//     declarations while doing exactly what that check forbids, and 0114
//     decision 6 refuses it by name.
//
// So: five elements, none of them shared with any other journey.
var FORMALIZE_JOB = {
  noun: "formal property draft",
  statusId: "formalize-status",
  errorId: "formalize-error",
  trackId: "formalize-progress-track",
  barId: "formalize-progress-bar",
  buttonId: "requirements-formalize",
  onSucceeded: function () {
    // No result_ref, for the reason the extraction task returns none (0101
    // decision 3): a drafted set is not per-job, it lands at the fixed key.
    // So the answer is read from the store rather than from the row, and the
    // list above re-renders with the properties on it.
    //
    // What lands is ALWAYS a draft, including when an approved set was
    // replaced (0113 decision 4). loadRequirements' own status line reads the
    // stored document's approval and says which of the two it is, so an
    // engineer whose approval was dropped is told rather than left to find out.
    loadRequirements("Formal properties drafted.");
  }
};

var GENERATE_JOB = {
  noun: "generation",
  statusId: "generate-status",
  errorId: "generate-error",
  trackId: "generate-progress-track",
  barId: "generate-progress-bar",
  buttonId: "generate-run",
  onSucceeded: function (job) {
    readGeneratedCode(job.id);
    // The repair loop runs INSIDE this job (0097 decision 1), so its trace is
    // complete exactly now. Fetched rather than polled, and unconditionally:
    // whether the loop ran is not something this page can know without asking,
    // and the "no trace" answer is an ordinary state the pane draws plainly.
    readRepairTrace(job.id);
    // 0102 decision 3: the check runs without a second click, unless the
    // operator has turned that off. The preference is read at the moment it is
    // needed rather than cached, so a change in another tab is honoured.
    if (recallAutoCheck()) {
      startVerification(job.id);
    } else {
      setStatus(
        VERIFY_JOB,
        "Not checked. Automatic checking is off -- press Check this change."
      );
    }
  }
};

// The verification (P13-H2, record 0102). A FOURTH journey through the same
// poller. P3-C parameterised pollJob rather than copying it precisely so that
// this stays a descriptor instead of a fourth 55-line polling loop; nothing
// about pollJob changes here, and test_ui_generate.py's collision check now has
// four descriptors to find an overlap between instead of three.
var VERIFY_JOB = {
  noun: "check",
  statusId: "verify-status",
  errorId: "verify-error",
  trackId: "verify-progress-track",
  barId: "verify-progress-bar",
  buttonId: "verify-run",
  onSucceeded: function (job) {
    readVerificationReport(job.id);
  }
};

// The staged deploy (P16-I2, record 0151). A SIXTH journey through the same
// poller, and the first one whose job is measured in minutes rather than
// seconds: it waits up to fifteen of them for the engineer to activate the
// configuration in TwinCAT XAE.
//
// It is the FIRST descriptor to declare onProgress, and the reason is the
// wait. GET /sitl/deploy/{job_id}/result answers from the end of staging
// onward (0138 decision 6), so the six checklist sentences describing the
// very action the job is waiting on can be on screen for the whole wait
// rather than arriving after it (0151 decision 4). The alternative -- a
// second timer loop for the record -- is the thing this file's comments have
// refused three times over: a second polling loop is two places for one bug
// to live.
//
// Five elements, none shared with any other journey, exactly as the five
// before it. The collision check in test_ui_generate.py is what enforces
// that, and the progress rules the track and bar join are pinned for the
// first time by this block (0151 decision 6).
var DEPLOY_JOB = {
  noun: "deploy",
  statusId: "sitl-deploy-status",
  errorId: "sitl-deploy-error",
  trackId: "sitl-deploy-progress-track",
  barId: "sitl-deploy-progress-bar",
  buttonId: "sitl-deploy",
  onProgress: function (job) {
    sitlDeployTick(job);
  },
  onStopped: function () {
    stopSitlDeployControls();
  },
  onSucceeded: function (job) {
    // Read again at the end, and this is not the same read as the one
    // onProgress does. The record CHANGES: staging writes it with status
    // "staged" and empty observations, and the watch rewrites it with the
    // runtime's device name and version, every observation it made, the
    // inventory names the runtime knew and the ones it did not, and how long
    // it took. Showing the staged copy as the outcome would report a deploy
    // that never finished.
    readSitlDeployRecord(job.id, "Deployed. The record is below.");
  }
};

// The cases draft (P16-I3, record 0152). A SEVENTH journey through the same
// poller, and it declares NO hook: drafting is one model call and reports
// itself through the ordinary tick.
//
// Five elements, none of them shared with any other journey, exactly as the
// six before it. The collision check in test_ui_generate.py is what enforces
// that, and it now has eight descriptors to find an overlap between.
var CASES_JOB = {
  noun: "cases draft",
  statusId: "sitl-cases-status",
  errorId: "sitl-cases-error",
  trackId: "sitl-cases-progress-track",
  barId: "sitl-cases-progress-bar",
  buttonId: "sitl-cases-draft",
  onSucceeded: function () {
    // The drafting task returns no result_ref, for the reason the extraction
    // task returns none (0101 decision 3): a drafted set is not per-job, it
    // lands at the fixed key. So the answer is read from the STORE rather
    // than from the row -- which is also what refreshes the approved set the
    // run will send, because that set is only ever what the store reported.
    //
    // What lands is ALWAYS a draft, including when an approved set was
    // replaced. loadSitlCases' own status line reads the stored document's
    // approval and says which of the two it is, so an engineer whose
    // approval was dropped is told rather than left to find out.
    loadSitlCases("Drafted.");
  }
};

// The run (P16-I3, records 0152 decision 4 and 0153 decision 4). The EIGHTH
// journey, and the second to declare onProgress.
//
// THE HOOK IS FORCED, not chosen, and 0153 decision 4 is where that was
// decided in flight rather than guessed. This journey needs to retire a
// control the moment its job STOPS, however it stops. finishJob calls
// onSucceeded on `succeeded` ALONE and writes the error box otherwise, so a
// Cancel button retired from onSucceeded would survive a run that failed or
// was cancelled -- staying on screen forever and answering 409 on every
// press. onProgress runs at renderJob's call site, which is reached on EVERY
// tick including terminal ones, which is exactly what that needs. The
// alternative -- a second timer loop for the button -- is the thing this
// file's comments have refused four times over.
//
// The brief predicted neither new journey would need it. That holds for the
// cases draft above and is false here; 0153 decision 4 records the
// correction rather than leaving the file and the brief disagreeing.
var RUN_JOB = {
  noun: "run",
  statusId: "sitl-run-status",
  errorId: "sitl-run-error",
  trackId: "sitl-run-progress-track",
  barId: "sitl-run-progress-bar",
  buttonId: "sitl-run",
  onProgress: function (job) {
    sitlRunTick(job);
  },
  onStopped: function () {
    stopSitlRunControls();
  },
  onSucceeded: function (job) {
    readSitlRunResult(job.id);
  }
};

// The telemetry-log import (P16-I4, records 0152 and 0155). The NINTH journey
// through the same poller, and the THIRD to declare onProgress.
//
// The hook is taken for the reason 0153 decision 4 took it for the run, and it
// is forced by the same measurement rather than chosen: this journey has a Stop
// button that must be retired the moment its job stops, HOWEVER it stops.
// finishJob calls onSucceeded on `succeeded` ALONE and writes the error box
// otherwise, so a Stop retired from there would survive a failed or cancelled
// import forever -- on screen and answering 409 on every press. onProgress runs
// at renderJob's call site, which is reached on EVERY tick including terminal
// ones. The alternative -- a second timer loop for the button -- is the thing
// this file's comments have now refused five times over.
//
// The Stop is ONE CLICK and not confirmed, and the difference from the run's is
// measured rather than stylistic (0155 decision 2). sitl_replay_task writes
// nothing to a controller, nothing to the approved case store, and its own
// result file only at the LAST step -- so a cancel before then leaves no file at
// all. Nothing is left behind, so there is nothing for a confirmation to say.
// One of its five checkpoints sits immediately before the provider is resolved,
// so a Stop pressed on a wrong path or a wrong window saves a real model call.
//
// Five elements, none shared with any other journey, exactly as the eight
// before it. The collision check in test_ui_generate.py is what enforces that,
// and it now has nine descriptors to find an overlap between.
var REPLAY_JOB = {
  noun: "import",
  statusId: "sitl-replay-status",
  errorId: "sitl-replay-error",
  trackId: "sitl-replay-progress-track",
  barId: "sitl-replay-progress-bar",
  buttonId: "sitl-replay-import",
  onProgress: function (job) {
    sitlReplayTick(job);
  },
  onStopped: function () {
    stopSitlReplayControls();
  },
  onSucceeded: function (job) {
    readSitlReplayResult(job.id);
  }
};

function startIngest() {
  var token = readToken();
  var projectPath = el("project-path").value.trim();

  setJobError(INGEST_JOB, "");
  setProgress(INGEST_JOB, 0);
  // A findings line from the previous run must not sit beside a fresh
  // ingest's status: a stale "no warnings" is a display that lies (DEF-34).
  el("ingest-findings").textContent = "";

  if (!token) {
    setStatus(INGEST_JOB, "Not started.");
    setJobError(
      INGEST_JOB,
      "Paste your session token above first. It is the value you set in " +
      "AUTOMATIONAI_IPC_TOKEN when you started the backend."
    );
    return;
  }
  if (!projectPath) {
    setStatus(INGEST_JOB, "Not started.");
    setJobError(INGEST_JOB, "Enter a project path. " + PATH_HELP);
    return;
  }

  rememberToken(token);
  el("ingest").disabled = true;
  setStatus(INGEST_JOB, "Submitting the project for ingest...");

  postJson(INGEST_URL, token, { project_path: projectPath })
    .then(function (result) {
      // The bespoke 400 branch that used to live here is gone: SWEEP-A carries
      // ERR_INGEST_PATH_REJECTED, including the configuration-problem framing
      // and PATH_HELP that 0028 Consequences requires.
      if (!result.ok || !result.payload || !result.payload.id) {
        throw fatal(
          refusalMessage(
            result,
            "The backend answered without a job"
          )
        );
      }
      setStatus(
        INGEST_JOB,
        "Job " + result.payload.id + " accepted. Waiting for progress..."
      );
      pollJob(INGEST_JOB, result.payload.id, token, 0, 0);
    })
    .catch(function (error) {
      releaseButton(INGEST_JOB);
      setStatus(INGEST_JOB, "Not started.");
      setJobError(INGEST_JOB, error.message);
    });
}

function renderJob(journey, job) {
  var percent = setProgress(journey, job.progress);
  var phase = job.phase_text ? " - " + job.phase_text : "";
  setStatus(
    journey,
    "Job " + job.id + ": " + job.state + " (" + percent + "%)" + phase
  );
}

function finishJob(journey, job) {
  releaseButton(journey);
  renderJob(journey, job);
  if (job.state === "succeeded") {
    setJobError(journey, "");
    journey.onSucceeded(job);
    return;
  }
  // JobModel.error carries the envelope shape or null (backend/app/jobs.py:56),
  // and jobErrorMessage reads its code through SWEEP-A's table.
  setJobError(journey, jobErrorMessage(job, journey.noun));
}

// How long to wait before the next ask, given how long this job has already
// been running. Three steps, and the thresholds are the schedule 0115
// decision 2 left to this block to choose and required a test to pin.
function pollIntervalMs(waitedMs) {
  if (waitedMs >= POLL_SLOWEST_AFTER_MS) {
    return POLL_SLOWEST_INTERVAL_MS;
  }
  if (waitedMs >= POLL_SLOW_AFTER_MS) {
    return POLL_SLOW_INTERVAL_MS;
  }
  return POLL_INTERVAL_MS;
}

// THE STOP HOOK (P16R-I, closing P16M6-01 and its confirming half P16M7-04).
// Run whenever the poll loop ENDS, on every one of its three exits: the
// terminal state, the fatal 401/404 refusal, and the POLL_MAX_ERRORS give-up.
//
// onProgress was already documented as reaching every tick "so a journey can
// also use it to retire a control the moment its job stops", and the three
// journeys that own a Stop button declare it for exactly that -- RUN_JOB's
// comment says "HOWEVER it stops". But the two error exits return without
// ever reaching renderJob, so the hook did not run on them: five consecutive
// unreachable polls -- a backend restart mid-run -- left all three Stop
// controls on screen with their job ids still set, and a press then posted a
// cancel that no poller was following. The invariant the comments claimed was
// true on one exit out of three. This makes it true on all of them.
//
// A journey without the hook is unaffected, exactly as onProgress's own
// optional contract is.
function stopJourney(journey) {
  if (journey.onStopped) {
    journey.onStopped();
  }
}

// `waitedMs` is how long this page has been following THIS job, not an attempt
// count: with a varying interval the two stop being interchangeable, and the
// backoff is a function of the job's age rather than of how many times it has
// been asked about.
//
// THERE IS NO ELAPSED CEILING (0115 decision 2). The loop ends on a terminal
// job state, on a 404 or 401 -- which is how an unknown id has always stopped
// it -- or on POLL_MAX_ERRORS consecutive unreachable attempts, which is the
// dead-endpoint condition. It does not end because the job took a long time,
// because taking a long time is now the expected shape of a run with a prover
// in it.
function pollJob(journey, jobId, token, waitedMs, consecutiveErrors) {
  var interval = pollIntervalMs(waitedMs);

  window.setTimeout(function () {
    fetch(JOB_URL_PREFIX + encodeURIComponent(jobId), {
      headers: authHeaders(token)
    })
      .then(readBody)
      .then(function (result) {
        // The two client refusals stop the loop; anything else is retried up
        // to POLL_MAX_ERRORS. That split is P3-A's and is preserved exactly --
        // only the wording now comes from SWEEP-A, so a job the backend has no
        // record of explains itself instead of naming an id back at the reader.
        if (result.status === 404 || result.status === 401) {
          throw fatal(
            refusalMessage(
              result,
              "The backend would not report on job " + jobId
            )
          );
        }
        if (!result.ok) {
          throw new Error("the backend answered " + result.status);
        }
        var job = result.payload;
        renderJob(journey, job);
        // THE ONE OPTIONAL HOOK (0151 decision 4). A journey that needs to do
        // something with a tick BEFORE the job is over declares onProgress;
        // the five journeys that shipped before this one declare nothing and
        // are unaffected, which test_ui_generate.py asserts rather than
        // assumes. The deploy uses it to fetch its record the moment staging
        // finishes, so the activation checklist is on screen for the whole
        // fifteen-minute wait instead of arriving after it.
        //
        // Invoked at renderJob's call site, which is reached on EVERY tick
        // that arrives, terminal ones included -- so a journey can also use it
        // to retire a control the moment its job stops, which the deploy's
        // Cancel button needs and which a non-terminal-only hook could not
        // give it. Everything else here is untouched: the give-up condition,
        // the backoff schedule and TERMINAL_STATES are exactly as they were.
        if (journey.onProgress) {
          journey.onProgress(job);
        }
        if (TERMINAL_STATES.indexOf(job.state) !== -1) {
          stopJourney(journey);
          finishJob(journey, job);
          return;
        }
        pollJob(journey, jobId, token, waitedMs + interval, 0);
      })
      .catch(function (error) {
        if (error.fatal) {
          releaseButton(journey);
          stopJourney(journey);
          setJobError(journey, error.message);
          return;
        }
        if (consecutiveErrors + 1 >= POLL_MAX_ERRORS) {
          releaseButton(journey);
          stopJourney(journey);
          setJobError(
            journey,
            "The backend stopped answering: " + error.message + ". Gave up after " +
            POLL_MAX_ERRORS + " consecutive attempts."
          );
          return;
        }
        pollJob(journey, jobId, token, waitedMs + interval, consecutiveErrors + 1);
      });
  }, interval);
}

// ---------------------------------------------------------------------------
// INGEST FINDINGS -- the line DEF-58 was about (P9-H3)
// ---------------------------------------------------------------------------
//
// GET /ingest/{project}/findings has existed and been correct since P9-G2,
// and until P9-H3 nothing in this page called it -- so the WARN_* rows an
// ingest persists, and the stamped PLC project names a generation actually
// matches, were readable only by an API client holding the session token
// (DEF-58). The fix is the asking, exactly as P8R-D's context-accounting
// line was: an independent informational fetch with its own handlers,
// writing #ingest-findings and nothing else, so a bug here cannot cost an
// ingest.
//
// The path parameter is the last segment of the job's own result_ref:
// ingest_task returns IngestSummary.project_dir, whose final segment is the
// walked directory's name -- the key warnings_for_project reads back
// (IngestSummary.project). The value the ingest itself reported, never the
// page's re-parse of the input field.

function ingestFindingsMessage(findings) {
  var stamped = findings.stamped_projects || [];
  var warnings = findings.warnings || [];
  var parts = [];

  if (stamped.length === 0) {
    parts.push(
      "The ingest stamped no PLC project name, so there is nothing for a " +
      "generation or the graph filter to match yet."
    );
  } else if (stamped.length === 1) {
    parts.push(
      "PLC project name: " + stamped[0] + ". This is the name a generation " +
      "and the graph filter will match."
    );
  } else {
    parts.push(
      "PLC project names: " + stamped.join(", ") + ". These are the names " +
      "a generation and the graph filter will match."
    );
  }

  if (warnings.length === 0) {
    parts.push("The ingest recorded no warnings.");
  } else {
    // Every warning is rendered, never a first-N slice: a capped list reads
    // as "that is all there was" when it is not.
    var lines = warnings.map(function (warning) {
      var where =
        warning.file + (warning.line ? " line " + warning.line : "");
      return warning.code + " (" + where + "): " + warning.message;
    });
    parts.push(
      "The ingest recorded " + warnings.length +
      (warnings.length === 1 ? " warning: " : " warnings: ") +
      lines.join(" ")
    );
  }

  return parts.join(" ");
}

function loadIngestFindings(job) {
  var target = el("ingest-findings");
  target.textContent = "";

  var ref = job && job.result_ref ? String(job.result_ref) : "";
  var segments = ref.split("/").filter(Boolean);
  var name = segments.length ? segments[segments.length - 1] : "";
  if (!name) {
    target.textContent =
      "The ingest reported no project directory, so its findings cannot " +
      "be looked up.";
    return;
  }

  // The declared path verbatim, with the one segment substituted: written
  // this way so test_ui_workspace.py's fetch-target census resolves it
  // against the application's own route table rather than a rebuilt prefix.
  var url = "/ingest/{project}/findings".replace(
    "{project}", encodeURIComponent(name)
  );
  fetch(url, {
    headers: authHeaders(readToken())
  })
    .then(readBody)
    .then(function (result) {
      if (!result.ok || !result.payload) {
        target.textContent = refusalMessage(
          result,
          "The backend would not report the ingest findings"
        );
        return;
      }
      target.textContent = ingestFindingsMessage(result.payload);
    })
    .catch(function (error) {
      // Informational only: a failure here explains itself in its own
      // element and never touches the ingest journey's status or error.
      target.textContent =
        "Could not read the ingest findings: " + error.message;
    });
}

// ---------------------------------------------------------------------------
// The browse pane -- P3-B, decision 0040
// ---------------------------------------------------------------------------

// Everything the tree needs, rebuilt on each load. `parents` is what makes the
// containment breadcrumb possible: it is the `declares` edge read backwards, so
// a member can name the unit and file it belongs to. That answers the finding
// this block was shaped by -- an empty property-accessor declaration is a
// correct line that reads as a defect until the page says whose it is.
var graph = { byId: {}, children: {}, parents: {}, roots: [] };
var selectedId = null;

function windowSide() {
  var raw = Number(el("window-size").value);
  if (!isFinite(raw)) {
    return null;
  }
  var side = Math.round(raw);
  if (side < 0 || side > MAX_WINDOW_SIDE) {
    return null;
  }
  return side;
}

function buildGraph(fileNodes, result) {
  var byId = {};
  var children = {};
  var parents = {};

  fileNodes.forEach(function (node) {
    byId[node.id] = node;
  });
  result.nodes.forEach(function (node) {
    byId[node.id] = node;
  });

  result.edges.forEach(function (edge) {
    if (edge.kind !== DECLARES_EDGE) {
      return;
    }
    if (!children[edge.src]) {
      children[edge.src] = [];
    }
    if (children[edge.src].indexOf(edge.dst) === -1) {
      children[edge.src].push(edge.dst);
    }
    parents[edge.dst] = edge.src;
  });

  Object.keys(children).forEach(function (id) {
    children[id].sort(function (a, b) {
      var left = byId[a] ? byId[a].name : a;
      var right = byId[b] ? byId[b].name : b;
      return left.localeCompare(right);
    });
  });

  var roots = fileNodes
    .map(function (node) {
      return node.id;
    })
    .sort(function (a, b) {
      return byId[a].file.localeCompare(byId[b].file);
    });

  return { byId: byId, children: children, parents: parents, roots: roots };
}

function breadcrumbFor(id) {
  var trail = [];
  var cursor = id;
  var guard = 0;
  // The guard is not decoration: `parents` is built from data the parser
  // produced, and a cycle would hang the page rather than fail loudly.
  while (cursor && graph.byId[cursor] && guard < 32) {
    trail.unshift(graph.byId[cursor].name);
    cursor = graph.parents[cursor];
    guard += 1;
  }
  return trail;
}

function makeRow(id, depth, expandable, expanded) {
  var node = graph.byId[id];
  var row = document.createElement("button");
  row.type = "button";
  row.className =
    "tree-row" +
    (id === selectedId ? " selected" : "") +
    (expandable ? " expandable" : " leaf");
  row.style.paddingLeft = (0.4 + depth * 0.2) + "rem";
  row.setAttribute("data-node-id", id);
  if (expandable) {
    // Carries the state for assistive technology AND selects the twisty glyph,
    // which CSS supplies so this file can stay ASCII.
    row.setAttribute("aria-expanded", expanded ? "true" : "false");
  }

  row.appendChild(textNode("span", "twisty", ""));
  row.appendChild(textNode("span", "tree-name", node.name));

  // A file node's name is its BASENAME, so two files with the same basename in
  // different folders render as two identical rows. That is not hypothetical:
  // driving this page against the committed corpus put two rows reading
  // "FB_Pump.TcPOU" next to each other, one from testdata/st and one from
  // testdata/project, with nothing on screen to tell them apart. The directory
  // is what distinguishes them, so file rows carry it.
  if (node.kind === "file") {
    var cut = node.file.lastIndexOf("/");
    if (cut > 0) {
      row.appendChild(textNode("span", "tree-where", node.file.slice(0, cut)));
    }
  }

  row.appendChild(textNode("span", "kind", node.kind));
  return row;
}

function renderBranch(id, depth, expandedIds) {
  var item = document.createElement("li");
  var kids = graph.children[id] || [];
  var expandable = kids.length > 0;
  var expanded = expandable && expandedIds[id] === true;

  var row = makeRow(id, depth, expandable, expanded);
  row.addEventListener("click", function () {
    if (expandable) {
      expandedIds[id] = !expanded;
    }
    selectNode(id, expandedIds);
  });
  item.appendChild(row);

  if (expanded) {
    var group = document.createElement("ul");
    group.className = "tree-group";
    kids.forEach(function (childId) {
      group.appendChild(renderBranch(childId, depth + 1, expandedIds));
    });
    item.appendChild(group);
  }

  return item;
}

var expanded = {};

function renderTree() {
  var pane = el("tree");
  clear(pane);

  if (!graph.roots.length) {
    pane.appendChild(
      textNode("p", "placeholder", "The graph holds no files. Ingest a project first.")
    );
    return;
  }

  var group = document.createElement("ul");
  group.className = "tree-group";
  graph.roots.forEach(function (id) {
    group.appendChild(renderBranch(id, 0, expanded));
  });
  pane.appendChild(group);
}

function renderInspector(node) {
  var pane = el("inspector");
  clear(pane);

  pane.appendChild(textNode("p", "inspector-name", node.name));

  // The containment breadcrumb -- the direct answer to the finding this block
  // was shaped by. Each step is its own element and the separator is drawn by
  // CSS, which keeps this file ASCII and means no separator character can ever
  // be mistaken for part of a name the parser produced.
  var crumb = document.createElement("p");
  crumb.className = "crumb";
  breadcrumbFor(node.id).forEach(function (step) {
    crumb.appendChild(textNode("span", "crumb-part", step));
  });
  pane.appendChild(crumb);

  var facts = document.createElement("dl");
  facts.className = "facts";

  function fact(term, value) {
    facts.appendChild(textNode("dt", null, term));
    facts.appendChild(textNode("dd", null, value));
  }

  fact("Kind", node.kind);
  fact("File", node.file);
  fact(
    "Lines",
    node.span.start_line === node.span.end_line
      ? String(node.span.start_line)
      : node.span.start_line + " to " + node.span.end_line
  );
  fact("Domain", node.domain);
  fact("Id", node.id);

  Object.keys(node.attrs || {})
    .sort()
    .forEach(function (key) {
      var value = node.attrs[key];
      if (value === null || typeof value === "object") {
        return;
      }
      fact(key, String(value));
    });

  pane.appendChild(facts);

  var source = document.createElement("div");
  source.id = "source";
  var loading = textNode("div", null, "Loading the source...");
  loading.id = "source-caption";
  source.appendChild(loading);
  pane.appendChild(source);
}

function renderSource(payload) {
  var source = el("source");
  if (!source) {
    return;
  }
  clear(source);

  var caption =
    payload.file + " - lines " + payload.start_line + " to " +
    payload.end_line + " of " + payload.total_lines +
    ", showing line " + payload.target_line;
  if (payload.text_is_lossy) {
    caption +=
      ". Some characters could not be decoded and are shown as placeholders; " +
      "the file itself is untouched";
  }
  var heading = textNode("div", null, caption);
  heading.id = "source-caption";
  source.appendChild(heading);

  var body = document.createElement("div");
  body.id = "source-lines";

  payload.lines.forEach(function (line, index) {
    var number = payload.start_line + index;
    var row = document.createElement("div");
    row.className = "src-row" + (number === payload.target_line ? " target" : "");
    row.appendChild(textNode("span", "src-num", String(number)));
    row.appendChild(textNode("span", "src-text", line));
    body.appendChild(row);
  });

  source.appendChild(body);
}

function sourceFailed(message) {
  var source = el("source");
  if (!source) {
    return;
  }
  clear(source);
  var heading = textNode("div", null, message);
  heading.id = "source-caption";
  source.appendChild(heading);
}

function loadSource(node) {
  var token = readToken();
  var side = windowSide();

  if (side === null) {
    sourceFailed(
      "Context lines must be a whole number between 0 and " + MAX_WINDOW_SIDE +
      ". That upper limit is the backend's, and it refuses anything larger " +
      "rather than quietly showing you less than you asked for."
    );
    return;
  }

  postJson(SOURCE_WINDOW_URL, token, {
    file: node.file,
    line: node.span.start_line,
    before: side,
    after: side
  })
    .then(function (result) {
      if (!result.ok) {
        sourceFailed(
          refusalMessage(result, "The backend would not show this file")
        );
        return;
      }
      renderSource(result.payload);
    })
    .catch(function (error) {
      sourceFailed("Could not reach the backend: " + error.message + ".");
    });
}

function selectNode(id, expandedIds) {
  selectedId = id;
  if (expandedIds) {
    expanded = expandedIds;
  }
  renderTree();

  var node = graph.byId[id];
  if (!node) {
    return;
  }
  renderInspector(node);
  loadSource(node);
  describeSelection();

  // The focused diagram follows the selection, so picking something in the
  // tree and switching to the diagram lands on the same node.
  if (diagramOn) {
    seedDiagram(id);
  }
}

function describeGraph(fileCount, memberCount, truncated) {
  el("browse-summary").textContent =
    fileCount + (fileCount === 1 ? " file, " : " files, ") +
    memberCount + (memberCount === 1 ? " unit inside" : " units inside") +
    (truncated ? " - capped" : "");
}

function loadGraph() {
  var token = readToken();

  setBrowseError("");
  el("browse-banner").classList.remove("shown");

  if (!token) {
    setBrowseError(
      "Paste your session token above first. The graph endpoints need it even " +
      "though this page does not."
    );
    return;
  }
  rememberToken(token);

  var button = el("load-graph");
  button.disabled = true;

  var fileNodes = [];
  var truncated = false;

  postJson(GRAPH_QUERY_URL, token, { kinds: ["file"], limit: GRAPH_SEED_LIMIT })
    .then(function (result) {
      if (!result.ok) {
        throw fatal(refusalMessage(result, "The backend would not return the graph"));
      }
      fileNodes = result.payload.nodes;
      truncated = result.payload.truncated === true;

      if (!fileNodes.length) {
        return null;
      }
      // /graph/query never returns edges (0027 decision 2), so the structure
      // comes from a seeded traversal rather than from the query above.
      return postJson(SUBGRAPH_URL, token, {
        seed_ids: fileNodes.map(function (node) {
          return node.id;
        }),
        edge_kinds: [DECLARES_EDGE],
        direction: "outbound",
        depth: TREE_DEPTH
      });
    })
    .then(function (result) {
      var payload = result && result.ok
        ? result.payload
        : { nodes: [], edges: [], truncated: false };

      if (result && !result.ok) {
        throw fatal(
          refusalMessage(result, "The backend would not return the graph structure")
        );
      }

      graph = buildGraph(fileNodes, payload);
      expanded = {};
      selectedId = null;
      describeSelection();

      // A freshly loaded graph invalidates whatever the diagram was showing.
      resetDiagram();

      // Expanding the first file costs nothing and stops the pane opening as a
      // wall of collapsed rows with no hint of what is inside them.
      if (graph.roots.length) {
        expanded[graph.roots[0]] = true;
      }

      truncated = truncated || payload.truncated === true;
      if (truncated) {
        el("browse-banner").classList.add("shown");
      }

      describeGraph(
        fileNodes.length,
        Object.keys(graph.byId).length - fileNodes.length,
        truncated
      );
      renderTree();

      clear(el("inspector"));
      el("inspector").appendChild(
        textNode("p", "placeholder", "Select something in the tree.")
      );
    })
    .catch(function (error) {
      setBrowseError(
        error.fatal ? error.message : "Could not reach the backend: " + error.message + "."
      );
    })
    .then(function () {
      button.disabled = false;
    });
}

// ---------------------------------------------------------------------------
// The diagram -- P3-B2, decision 0041, question Q2
// ---------------------------------------------------------------------------

var diagram = null;
var diagramOn = false;

// No `background-image` anywhere in this style, and its absence is
// load-bearing rather than incidental. The vendored library's only
// network-capable code path is its image cache, and that runs only for a
// `background-image` value which is neither null nor "none". 0041 decision 3
// is the reasoning and test_ui_graphview.py pins the absence.
function diagramStyle() {
  return [
    {
      selector: "node",
      style: {
        "label": "data(label)",
        "font-size": "10px",
        "text-wrap": "ellipsis",
        "text-max-width": "140px",
        "text-valign": "bottom",
        "text-margin-y": 3,
        "color": "#c8d0e0",
        "background-color": "#7aa2f7",
        "width": 14,
        "height": 14
      }
    },
    { selector: 'node[kind = "file"]', style: { "background-color": "#e0af68", "shape": "round-rectangle", "width": 20, "height": 14 } },
    { selector: 'node[kind = "pou"]', style: { "background-color": "#bb9af7", "width": 18, "height": 18 } },
    { selector: "node:selected", style: { "border-width": 3, "border-color": "#f7768e" } },
    {
      selector: "edge",
      style: {
        "width": 1,
        "line-color": "#3b4261",
        "target-arrow-color": "#3b4261",
        "target-arrow-shape": "triangle",
        "arrow-scale": 0.6,
        "curve-style": "bezier"
      }
    },
    { selector: 'edge[kind = "calls"]', style: { "line-color": "#9ece6a", "target-arrow-color": "#9ece6a" } },
    { selector: 'edge[kind = "reads"]', style: { "line-color": "#7dcfff", "target-arrow-color": "#7dcfff" } },
    { selector: 'edge[kind = "writes"]', style: { "line-color": "#f7768e", "target-arrow-color": "#f7768e" } }
  ];
}

function ensureDiagram() {
  if (diagram) {
    return diagram;
  }
  diagram = cytoscape({
    container: el("graph"),
    style: diagramStyle(),
    wheelSensitivity: 0.2
  });
  // Clicking a node grows the picture from that node. Q2's default mode: the
  // graph arrives under the engineer's hand rather than all at once.
  diagram.on("tap", "node", function (event) {
    seedDiagram(event.target.id());
  });
  return diagram;
}

// Labels reach the renderer as element *data* and are mapped by a data(...)
// style mapper, never interpolated into markup. Fact 14 binds the diagram too.
function diagramLabel(node) {
  return node.name || node.id;
}

// Dedupe by element id. Cytoscape throws on a duplicate id, and re-adding a
// node already present is exactly what expand-on-click does. Nodes go in
// before edges so an edge never references an endpoint that is not there yet.
function mergeIntoDiagram(payload) {
  var target = ensureDiagram();
  var nodes = [];
  var edges = [];

  (payload.nodes || []).forEach(function (node) {
    if (target.getElementById(node.id).length === 0) {
      nodes.push({
        data: { id: node.id, label: diagramLabel(node), kind: node.kind }
      });
    }
  });
  target.add(nodes);

  (payload.edges || []).forEach(function (edge) {
    var id = edge.kind + "|" + edge.src + "|" + edge.dst;
    if (target.getElementById(id).length !== 0) {
      return;
    }
    if (target.getElementById(edge.src).length === 0) {
      return;
    }
    if (target.getElementById(edge.dst).length === 0) {
      return;
    }
    edges.push({
      data: { id: id, source: edge.src, target: edge.dst, kind: edge.kind }
    });
  });
  target.add(edges);

  var name = target.nodes().length > GRAPH_COSE_NODE_LIMIT ? "concentric" : "cose";
  target.layout({ name: name, animate: false }).run();
}

function noteDiagramTruncation(payload) {
  if (payload.truncated === true) {
    el("graph-banner").classList.add("shown");
  }
}

function resetDiagram() {
  if (diagram) {
    diagram.elements().remove();
  }
  el("graph-banner").classList.remove("shown");
}

function diagramFailed(message) {
  setBrowseError(message);
}

// Focused view (Q2's default): one hop out from a single node, merged into
// whatever is already drawn.
function seedDiagram(id) {
  var token = readToken();
  if (!token) {
    diagramFailed(
      "Paste your session token above first. The graph endpoints need it even " +
      "though this page does not."
    );
    return;
  }

  postJson(SUBGRAPH_URL, token, {
    seed_ids: [id],
    edge_kinds: GRAPH_EDGE_KINDS,
    direction: "both",
    depth: GRAPH_FOCUS_DEPTH
  })
    .then(function (result) {
      if (!result.ok) {
        diagramFailed(
          refusalMessage(result, "The backend would not return the diagram")
        );
        return;
      }
      mergeIntoDiagram(result.payload);
      noteDiagramTruncation(result.payload);
    })
    .catch(function (error) {
      diagramFailed("Could not reach the backend: " + error.message + ".");
    });
}

// The zoom-out (Q2's amendment): every file node as a seed, at the server's
// own caps. It must say so in words when the answer comes back capped -- a
// big picture that is silently partial is worse than none, because the shape
// on screen is not the shape of the project.
function showWholeProject() {
  var token = readToken();
  if (!token) {
    diagramFailed(
      "Paste your session token above first. The graph endpoints need it even " +
      "though this page does not."
    );
    return;
  }

  var button = el("graph-whole-project");
  button.disabled = true;

  postJson(GRAPH_QUERY_URL, token, { kinds: ["file"], limit: GRAPH_SEED_LIMIT })
    .then(function (result) {
      if (!result.ok) {
        throw fatal(refusalMessage(result, "The backend would not return the graph"));
      }
      var seeds = result.payload.nodes.map(function (node) {
        return node.id;
      });
      if (!seeds.length) {
        return null;
      }
      resetDiagram();
      if (result.payload.truncated === true) {
        noteDiagramTruncation(result.payload);
      }
      return postJson(SUBGRAPH_URL, token, {
        seed_ids: seeds,
        edge_kinds: GRAPH_EDGE_KINDS,
        direction: "both",
        depth: GRAPH_WHOLE_DEPTH,
        max_nodes: GRAPH_WHOLE_MAX_NODES
      });
    })
    .then(function (result) {
      if (!result) {
        return;
      }
      if (!result.ok) {
        throw fatal(
          refusalMessage(result, "The backend would not return the graph structure")
        );
      }
      mergeIntoDiagram(result.payload);
      noteDiagramTruncation(result.payload);
    })
    .catch(function (error) {
      diagramFailed(
        error.fatal ? error.message : "Could not reach the backend: " + error.message + "."
      );
    })
    .then(function () {
      button.disabled = false;
    });
}

function setDiagramView(on) {
  diagramOn = on;

  // The tree is deliberately not hidden here (P8-C). It stays on screen beside
  // the diagram, so a selection re-seeds the diagram where it stands instead of
  // costing toggle-off, select, toggle-on.
  el("graph").hidden = !on;
  el("graph-whole-project").hidden = !on;
  el("graph-legend").hidden = !on;
  el("browse-panes").classList.toggle("diagram", on);

  if (!on) {
    el("graph-banner").classList.remove("shown");
    return;
  }

  // The container had no size while it was hidden, so the renderer has to be
  // told the box changed before anything will be visible in it.
  ensureDiagram().resize();

  var seed = selectedId || (graph.roots.length ? graph.roots[0] : null);
  if (!seed) {
    return;
  }
  // Follow the selection. Before P8-C the tree was hidden while the diagram was
  // up, so the only way a selection reached the diagram was: pick a node in the
  // tree, then turn this on. The tree is visible beside it now, so a selection
  // can also arrive while this is already on -- selectNode() seeds it directly
  // in that case, and this path is what the switch-on still uses. An earlier
  // version returned early whenever the diagram already
  // held anything, which meant the second and every later switch showed the
  // node selected before -- caught by driving the page, not by a test.
  //
  // Seeding merges rather than replaces, so exploration already on screen is
  // kept; a seed that is already drawn needs no request at all.
  if (diagram.getElementById(seed).length) {
    return;
  }
  seedDiagram(seed);
}

// ---------------------------------------------------------------------------
// The prompt box -- P3-C, decision 0042
// ---------------------------------------------------------------------------

// What the scope control is talking about, said in the toolbar so the choice
// below it is not made against a selection the reader has to scroll up to
// remember.
function describeSelection() {
  var label = el("generate-selection");
  if (!label) {
    return;
  }
  var node = selectedId ? graph.byId[selectedId] : null;
  label.textContent = node
    ? "Selected: " + node.name
    : "Nothing selected in section 3.";
}

function resetAnswer(text) {
  var pane = el("answer");
  clear(pane);
  pane.appendChild(textNode("p", "placeholder", text));
}

// The project a generated change is RESOLVED against, which is not the path
// typed in section 2 -- 0043 decision 9, and the defect that record was
// written to close.
//
// Section 2's field is the directory the ingest walks, relative to
// AUTOMATIONAI_PROJECTS_DIR. The diff and apply routes filter on
// nodes.project, which the PARSER stamps from the PLC project a file belongs
// to; apply.py:425-427 says so in as many words -- "stamped by the parser at
// parse time and is NOT the project argument index_file was called with". For
// the bundled corpus those two are "project" and "PlantLine_PLC", and sending
// the first is what made every generation this page submitted readable but
// permanently un-diffable and un-appliable.
//
// The graph loaded after an ingest is the only place the page can learn the
// stamped name, and it carries it on every node.
function graphProjects() {
  var found = [];
  Object.keys(graph.byId).forEach(function (id) {
    var project = graph.byId[id].project;
    if (project && found.indexOf(project) === -1) {
      found.push(project);
    }
  });
  return found.sort();
}

// Returns { project: name } or { error: sentence }. A solution routinely holds
// several PLC projects, and with nothing selected there is no honest way to
// pick between them -- so the page refuses and names them rather than guessing
// at the one moment it is about to overwrite real files (0043 decision 9).
function resolveGraphProject() {
  var node = selectedId ? graph.byId[selectedId] : null;
  if (node && node.project) {
    return { project: node.project };
  }

  var found = graphProjects();
  if (!found.length) {
    return {
      error:
        "The code graph has not been loaded, so the tool does not yet know " +
        "which PLC project a change would belong to. Ingest the project in " +
        "section 2, or press Load graph in section 3."
    };
  }
  if (found.length > 1) {
    return {
      error:
        "This solution holds more than one PLC project (" +
        found.join(", ") + "), so the tool will not guess which one your " +
        "change belongs to. Select a file or a unit in section 3 first; the " +
        "change is resolved against whichever PLC project you pick."
    };
  }
  return { project: found[0] };
}

// The request body. `project` is ALWAYS sent, and that is not redundancy to be
// tidied away later -- 0042 decision 5. GenerateRequest.project is optional and
// is IGNORED for context selection whenever node_ids is given
// (generate.py:172-174), so it reads as discardable; but the diff route
// recovers the project from the submitted request payload and nowhere else
// (generate.py:452-468, 0035 decision 3). A generation sent without it
// succeeds, answers perfectly well, and can then never be diffed or applied:
// 404 ERR_DIFF_NO_PROJECT, permanently, with no repair but running the whole
// generation again. Nothing this page can see would be broken by omitting it,
// which is exactly what makes it worth a test.
//
// WHICH project is the other half of the same trap, and cost P3-C2 its first
// drive: the value comes from resolveGraphProject(), never from section 2's
// path field. Sending the path satisfies every check P3-C could make and
// resolves to no indexed container at all. 0043 decision 9.
function generateBody(scope, project, prompt) {
  if (scope === SCOPE_WHOLE) {
    return {
      project: project,
      node_ids: [],
      strategy: STRATEGY_CONNECTED,
      prompt: prompt
    };
  }
  return {
    project: project,
    node_ids: [selectedId],
    strategy:
      scope === SCOPE_SELECTION_FIRST ? STRATEGY_SELECTED : STRATEGY_CONNECTED,
    prompt: prompt
  };
}

function startGenerate() {
  var token = readToken();
  var resolved = resolveGraphProject();
  var project = resolved.project;
  var prompt = el("prompt").value.trim();
  var scope = el("generate-scope").value;

  setJobError(GENERATE_JOB, "");
  setProgress(GENERATE_JOB, 0);

  if (!token) {
    setStatus(GENERATE_JOB, "Not started.");
    setJobError(
      GENERATE_JOB,
      "Paste your session token in section 1 first. It is the value you set " +
      "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
    );
    return;
  }
  if (!prompt) {
    setStatus(GENERATE_JOB, "Not started.");
    setJobError(GENERATE_JOB, "Type what you want changed, then generate.");
    return;
  }
  if (!project) {
    // Not a nicety, and not the section 2 path field -- see
    // resolveGraphProject above. Without the PLC project the parser stamped,
    // the answer can be read but never compared against your files or written
    // back: 404 ERR_DIFF_NO_PROJECT, or a change that resolves to no indexed
    // container at all. This refusal is the page declining to guess.
    setStatus(GENERATE_JOB, "Not started.");
    setJobError(GENERATE_JOB, resolved.error);
    return;
  }
  // Refuse rather than quietly widening the scope. Sending the whole project
  // under a label that says "my selection" is the dishonesty 0042 decision 6
  // exists to prevent.
  if (scope !== SCOPE_WHOLE && !selectedId) {
    setStatus(GENERATE_JOB, "Not started.");
    setJobError(
      GENERATE_JOB,
      "This scope needs something selected. Pick a file or a unit in " +
      "section 3, or choose The whole project."
    );
    return;
  }

  // Only here, with every refusal above declined, may the previous answer
  // leave the screen. What the three calls below clear is re-fetchable by
  // nothing once the remembered job id is nulled -- no element holds one by
  // design (0043 decision 8) -- so clearing before the refusals priced a
  // mis-click at a paid generation's whole on-screen answer (P15G-01). A
  // refused click now leaves the answer, report, trace, diff, review key
  // and context line exactly as they were.
  resetAnswer("Nothing generated yet.");
  // Section 5 is about the answer currently on screen. A new generation
  // replaces that answer, so a file list left over from the previous one
  // would be a confirmation step naming the wrong files.
  resetReview("Generate a change in section 4 first.");
  // Section 4's accounting line. A line left over from the previous
  // generation would describe a selection that is no longer on screen.
  el("generate-context").textContent = "";

  rememberToken(token);
  el("generate-run").disabled = true;
  setStatus(GENERATE_JOB, "Submitting the request...");

  postJson(GENERATE_URL, token, generateBody(scope, project, prompt))
    .then(function (result) {
      if (!result.ok || !result.payload || !result.payload.id) {
        throw fatal(
          refusalMessage(result, "The backend answered without a job")
        );
      }
      setStatus(
        GENERATE_JOB,
        "Job " + result.payload.id + " accepted. Waiting for progress..."
      );
      pollJob(GENERATE_JOB, result.payload.id, token, 0, 0);
    })
    .catch(function (error) {
      releaseButton(GENERATE_JOB);
      setStatus(GENERATE_JOB, "Not started.");
      setJobError(GENERATE_JOB, error.message);
    });

  // The accounting call. Deliberately NOT chained to the generation above:
  // its own postJson, its own then, its own catch, sharing no promise with
  // it. See the note above contextPreviewMessage for why that independence
  // is load-bearing rather than stylistic. It is issued last so that the
  // request that costs money is submitted first.
  el("generate-context").textContent = "Working out what fits...";
  postJson(CONTEXT_PREVIEW_URL, token, generateBody(scope, project, prompt))
    .then(function (result) {
      if (!result.ok || !result.payload) {
        el("generate-context").textContent = refusalMessage(
          result,
          "The tool could not work out what this request leaves out"
        );
        return;
      }
      renderContextPreview(result.payload);
      // P9-G4: the request has just been re-described, so any text pane
      // fetched under different settings is now stale.
      invalidateContextTextIfStale();
    })
    .catch(function (error) {
      el("generate-context").textContent =
        "Could not work out what this request leaves out: " + error.message;
    });
}

// ---------------------------------------------------------------------------
// THE REQUIREMENTS LIST -- P13-H, record 0101 decisions 3, 4 and 7
// ---------------------------------------------------------------------------
//
// The arrow that had never once run on an installed copy. Nothing in the
// product wrote a requirements file before this block, so the approval gate
// always refused, verification always refused with it, and the repair loop
// always terminated before its first iteration. Four controls close that:
// draft, reload, save, approve.
//
// TWO OBLIGATIONS from 0101 decision 4 are implemented here rather than
// assumed, and they are what bound the cost of approval becoming one click
// where it used to be a deliberate edit to a JSON file on disk:
//
//   1. APPROVE IS A SEPARATE ACTION FROM SAVE. Saving always stores a draft,
//      whatever the editor's own approval field says, so approval can never
//      be a side effect of editing text. Editing means the approval no longer
//      describes what is there.
//   2. THE WHOLE SET IS SHOWN AS IT WILL BE STORED, at the moment of
//      approval. What is approved is what was read -- which is why the
//      approve button opens a confirmation carrying the exact document rather
//      than approving whatever the page last happened to render.

// What a hand-composed list names as its origin. The rule that `source` must
// name something a reader can go and look at is 0094 decision 5's, and it
// binds a person as much as it binds the tool: when someone types the list
// themselves, the page is where it came from and the page is what this says.
// A drafted list carries the extraction job's own locator instead, stamped by
// the backend and never by this script.
var REQUIREMENTS_TYPED_SOURCE = "typed into the requirements list on the page";

function emptyRequirementSet() {
  return {
    approval: "draft",
    source: REQUIREMENTS_TYPED_SOURCE,
    requirements: [],
    warnings: []
  };
}

// 0097 decision 2: `warnings` is the channel the extraction agent's
// untrusted-content declaration writes into when the specification text
// contains something addressed to the model rather than describing the
// machine. It is SHOWN to the reviewing engineer and is never fed back to a
// model. Rendered as text through textContent, like everything else on this
// page -- there is no sanitiser here and there must not need to be one.
function requirementsWarningMessage(doc) {
  var warnings = (doc && doc.warnings) || [];
  if (!warnings.length) {
    return "";
  }
  return (
    "The extraction agent reported " + warnings.length +
    (warnings.length === 1 ? " thing" : " things") +
    " about the text it was given, including anything written in it that was " +
    "addressed to the model rather than describing your machine: " +
    warnings.join(" ")
  );
}

function approvalSentence(doc) {
  if (doc && doc.approval === "approved") {
    return "This list is approved, so checks run against it.";
  }
  return (
    "This list is a draft, so nothing will be checked against it until it " +
    "is approved."
  );
}

// What the checker will actually try to prove, on the row beside the
// requirement it came from (0114 decision 1). This is the READ half of
// section 9.2's human review step; the editor below is the CHANGE half and
// the Approve button under that is the third.
//
// THREE states, and telling them apart is the whole job:
//
//   a property is stored     -- draw it verbatim. It carries the requirement's
//                               own ST names rather than the engine's SMV
//                               rewrite (0114 finding A), so nothing is looked
//                               up to make it readable;
//   formalizable, null       -- the ORDINARY opening state. formal_property is
//                               null on every requirement until a drafter has
//                               run, so this must not read as a failure --
//                               0035 decision 5's rule, one pane over;
//   formalizable false       -- the extraction judged that no formal statement
//                               is possible (0094 decision 5). A blank here is
//                               that judgement being honoured rather than a
//                               gap, and saying so is the difference.
//
// textContent throughout, never innerHTML: a formal property is a model reply
// and there is no sanitiser on this page (0043).
function appendRequirementProperty(row, requirement) {
  if (requirement.formalizable === false) {
    row.appendChild(
      textNode(
        "p",
        "requirement-not-formalizable",
        "Not formalizable: the extraction judged that this cannot be written " +
        "as a property an engine can prove, so nothing is proved about it."
      )
    );
  }
  if (requirement.formal_property) {
    row.appendChild(
      textNode("p", "requirement-property", requirement.formal_property)
    );
    return;
  }
  if (requirement.formalizable === false) {
    return;
  }
  row.appendChild(
    textNode(
      "p",
      "requirement-property-none",
      "No formal property yet. Press Draft formal properties below to write " +
      "one for every requirement that can have one."
    )
  );
}

function renderRequirements(doc) {
  var list = el("requirements-list");
  clear(list);

  var items = (doc && doc.requirements) || [];
  if (!items.length) {
    list.appendChild(
      textNode("p", "placeholder", "No requirements in this list yet.")
    );
  } else {
    for (var i = 0; i < items.length; i++) {
      var row = document.createElement("div");
      row.className = "requirement";
      row.appendChild(textNode("span", "requirement-id", items[i].id));
      row.appendChild(textNode("span", "", items[i].text));
      row.appendChild(textNode("span", "requirement-kind", items[i].kind));
      appendRequirementProperty(row, items[i]);
      list.appendChild(row);
    }
  }

  // The editor holds the document itself, not a rendering of it. What the
  // engineer edits is what is sent back, which is what makes obligation 2
  // above a property of the page rather than a claim about its internals.
  el("requirements-editor").value = JSON.stringify(doc, null, 2);
  el("requirements-warnings").textContent = requirementsWarningMessage(doc);
}

// A JSON primitive parses without throwing and is TRUTHY -- 5, "abc", true --
// so `if (!doc)` let it straight through and the callers' `doc.approval = ...`
// then threw TypeError under this file's "use strict" (:31): Save and Approve
// did nothing visible at all (P16M6-02). A document is a JSON OBJECT, and
// every other shape a person can type into the box now gets the page's own
// refusal sentence instead.
//
// Arrays are refused with the primitives: `[].approval = "draft"` assigns
// without throwing and serialises back to `[]`, so that one failed as a silent
// wrong answer rather than a loud one. The guard lives in the reader so both
// callers -- saveRequirements and showRequirementsConfirm -- inherit it.
function readEditedRequirements() {
  var parsed;
  try {
    parsed = JSON.parse(el("requirements-editor").value);
  } catch (error) {
    return null;
  }
  if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
    return null;
  }
  return parsed;
}

function requirementsTokenMissing() {
  setStatus(
    REQUIREMENTS_JOB,
    "Paste your session token in section 1 first. It is the value you set " +
    "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
  );
}

function loadRequirements(doneText) {
  var token = readToken();
  if (!token) {
    requirementsTokenMissing();
    return;
  }

  setJobError(REQUIREMENTS_JOB, "");
  setStatus(REQUIREMENTS_JOB, "Reading the stored list...");

  fetch(REQUIREMENTS_URL, { headers: authHeaders(token) })
    .then(readBody)
    .then(function (result) {
      if (result.ok && result.payload) {
        renderRequirements(result.payload);
        setStatus(
          REQUIREMENTS_JOB, doneText + " " + approvalSentence(result.payload)
        );
        return;
      }
      // Nothing drafted yet is the ORDINARY opening state and not a failure,
      // and it is told apart from a file that will not parse BY CODE rather
      // than by status -- both are 404s (0035 decision 5). Reporting the
      // first as an error would make every fresh install look broken.
      if (
        result.payload &&
        result.payload.code === "ERR_REQUIREMENTS_NOT_FOUND"
      ) {
        renderRequirements(emptyRequirementSet());
        setStatus(
          REQUIREMENTS_JOB,
          "No list is stored yet. Draft one from the text above, or write " +
          "one here and save it."
        );
        return;
      }
      setStatus(REQUIREMENTS_JOB, "Not loaded.");
      setJobError(
        REQUIREMENTS_JOB,
        refusalMessage(result, "The backend refused to read the list")
      );
    })
    .catch(function (error) {
      setStatus(REQUIREMENTS_JOB, "Not loaded.");
      setJobError(REQUIREMENTS_JOB, error.message);
    });
}

function postRequirements(doc, doneText) {
  var token = readToken();
  if (!token) {
    requirementsTokenMissing();
    return;
  }

  rememberToken(token);
  setJobError(REQUIREMENTS_JOB, "");
  setStatus(REQUIREMENTS_JOB, "Storing the list...");

  postJson(REQUIREMENTS_URL, token, doc)
    .then(function (result) {
      if (!result.ok || !result.payload) {
        setStatus(REQUIREMENTS_JOB, "Not stored.");
        setJobError(
          REQUIREMENTS_JOB,
          refusalMessage(result, "The backend refused the list")
        );
        return;
      }
      // Re-rendered from what the backend answered with, never from what was
      // sent: the response is the document as it is now stored.
      renderRequirements(result.payload);
      setStatus(
        REQUIREMENTS_JOB, doneText + " " + approvalSentence(result.payload)
      );
    })
    .catch(function (error) {
      setStatus(REQUIREMENTS_JOB, "Not stored.");
      setJobError(REQUIREMENTS_JOB, error.message);
    });
}

function requirementsEditorRefusal() {
  setStatus(REQUIREMENTS_JOB, "Not stored.");
  setJobError(
    REQUIREMENTS_JOB,
    "The box above is not valid JSON, so the tool will not guess at what " +
    "you meant. Press Reload the stored list to start again from what is " +
    "stored."
  );
}

function saveRequirements() {
  var doc = readEditedRequirements();
  if (!doc) {
    requirementsEditorRefusal();
    return;
  }
  // OBLIGATION 1. A save always stores a draft, whatever the editor says.
  // The backend would accept an approved document here -- the review route is
  // the one operation in the product that may store one -- and that is
  // exactly why this page refuses to send one from the save path.
  doc.approval = "draft";
  hideRequirementsConfirm();
  postRequirements(doc, "Saved as a draft.");
}

// The document the confirmation is showing, held between opening the panel
// and pressing Yes. The panel shows what will be stored, so what is stored
// must be this object and not a re-read of the editor: re-reading would let
// an edit made while the panel was open be approved without being shown.
var pendingApproval = null;

function hideRequirementsConfirm() {
  el("requirements-confirm").hidden = true;
  el("requirements-confirm-body").textContent = "";
  pendingApproval = null;
}

function showRequirementsConfirm() {
  var doc = readEditedRequirements();
  if (!doc) {
    requirementsEditorRefusal();
    return;
  }
  doc.approval = "approved";
  pendingApproval = doc;
  // OBLIGATION 2. The WHOLE set, exactly as it will be stored.
  el("requirements-confirm-body").textContent = JSON.stringify(doc, null, 2);
  el("requirements-confirm").hidden = false;
  setJobError(REQUIREMENTS_JOB, "");
  setStatus(REQUIREMENTS_JOB, "Read the list below, then confirm.");
}

function approveConfirmed() {
  var doc = pendingApproval;
  hideRequirementsConfirm();
  if (!doc) {
    return;
  }
  postRequirements(doc, "Approved.");
}

function startRequirementsDraft() {
  var token = readToken();
  var text = el("prompt").value.trim();

  setJobError(REQUIREMENTS_JOB, "");
  setProgress(REQUIREMENTS_JOB, 0);
  hideRequirementsConfirm();

  if (!token) {
    requirementsTokenMissing();
    return;
  }
  if (!text) {
    setStatus(REQUIREMENTS_JOB, "Not started.");
    setJobError(
      REQUIREMENTS_JOB,
      "Describe the change you want in the box above first. The " +
      "requirements are drafted from that text."
    );
    return;
  }

  rememberToken(token);
  el("requirements-draft").disabled = true;
  setStatus(REQUIREMENTS_JOB, "Submitting the text for extraction...");

  postJson(REQUIREMENTS_EXTRACT_URL, token, {
    text: text,
    replace: el("requirements-replace").checked
  })
    .then(function (result) {
      if (!result.ok || !result.payload || !result.payload.id) {
        throw fatal(
          refusalMessage(result, "The backend answered without a job")
        );
      }
      setStatus(
        REQUIREMENTS_JOB,
        "Job " + result.payload.id + " accepted. Waiting for progress..."
      );
      pollJob(REQUIREMENTS_JOB, result.payload.id, token, 0, 0);
    })
    .catch(function (error) {
      releaseButton(REQUIREMENTS_JOB);
      setStatus(REQUIREMENTS_JOB, "Not started.");
      setJobError(REQUIREMENTS_JOB, error.message);
    });
}

// ---------------------------------------------------------------------------
// DRAFTING THE FORMAL PROPERTIES -- P14-H, record 0114 decisions 1 and 3
// ---------------------------------------------------------------------------
//
// The drafter is shown WHAT THE PAGE HAS ALREADY SELECTED (0114 decision 3):
// the project from resolveGraphProject, the selection from section 3, and the
// ordering from section 4's scope dropdown -- that is, generateBody's object,
// which is why the scope logic is CALLED here rather than copied. A second
// scope control meaning nearly the same thing as the one below it is how a
// page starts telling small lies about what it actually sent.
//
// ONE FIELD COMES OUT AND ONE GOES IN, and neither is tidiness.
// RequirementsFormalizeRequest sets extra="forbid" and declares exactly
// budget, node_ids, project, replace and strategy -- there is no free-text
// field on it. Posting generateBody's object as it stands is therefore a 422
// at the moment of the click: a failure every route test in this repository
// passes either way, and one that only a real press finds. That is 0114
// decision 5's whole warrant for the live drill.
//
// `replace` comes from the checkbox the extraction path already uses, because
// formalizing writes a DRAFT over whatever was stored -- an approved set
// included -- and the backend refuses before resolving a provider if that
// would drop an approval it was not asked to drop (0101 decision 5).
//
// The four fields are named one at a time rather than deleted from a copy, so
// that a field added to generateBody later cannot arrive here unnoticed.
function formalizeBody(scope, project, replace) {
  var selection = generateBody(scope, project, "");
  return {
    project: selection.project,
    node_ids: selection.node_ids,
    strategy: selection.strategy,
    replace: replace
  };
}

// The same four refusals startGenerate makes, in the same order, minus the one
// about the text box: this request carries no free-text field at all. They are
// written out here rather than shared because each one writes into ITS OWN
// journey's error box, and the two journeys must not overwrite each other's --
// which is the property FORMALIZE_JOB exists to keep.
function startFormalize() {
  var token = readToken();
  var resolved = resolveGraphProject();
  var project = resolved.project;
  var scope = el("generate-scope").value;

  setJobError(FORMALIZE_JOB, "");
  setProgress(FORMALIZE_JOB, 0);

  if (!token) {
    setStatus(FORMALIZE_JOB, "Not started.");
    setJobError(
      FORMALIZE_JOB,
      "Paste your session token in section 1 first. It is the value you set " +
      "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
    );
    return;
  }
  if (!project) {
    // The graph's own project name, never section 2's path field. A drafter
    // shown the wrong project writes properties naming symbols the model does
    // not declare, and NuSMV answers those with an undefined identifier --
    // properties nothing can check, which is the producerless shape this
    // release went out of its way not to have (0113 decision 2).
    setStatus(FORMALIZE_JOB, "Not started.");
    setJobError(FORMALIZE_JOB, resolved.error);
    return;
  }
  if (scope !== SCOPE_WHOLE && !selectedId) {
    setStatus(FORMALIZE_JOB, "Not started.");
    setJobError(
      FORMALIZE_JOB,
      "This scope needs something selected. Pick a file or a unit in " +
      "section 3, or choose The whole project in the dropdown below."
    );
    return;
  }

  rememberToken(token);
  // The third writer to the requirements store closes the approve
  // confirmation exactly as the other two writers do (P15G-06): the job
  // submitted below rewrites the stored list, so a confirmation opened
  // against the current one must not survive to approve a document this
  // draft replaces. After the refusals, like everything else in this block
  // -- a refused press changes nothing, so it closes nothing.
  hideRequirementsConfirm();
  el("requirements-formalize").disabled = true;
  setStatus(FORMALIZE_JOB, "Submitting the requirements for formalization...");

  postJson(
    REQUIREMENTS_FORMALIZE_URL,
    token,
    formalizeBody(scope, project, el("requirements-replace").checked)
  )
    .then(function (result) {
      if (!result.ok || !result.payload || !result.payload.id) {
        throw fatal(
          refusalMessage(result, "The backend answered without a job")
        );
      }
      setStatus(
        FORMALIZE_JOB,
        "Job " + result.payload.id + " accepted. Waiting for progress..."
      );
      pollJob(FORMALIZE_JOB, result.payload.id, token, 0, 0);
    })
    .catch(function (error) {
      releaseButton(FORMALIZE_JOB);
      setStatus(FORMALIZE_JOB, "Not started.");
      setJobError(FORMALIZE_JOB, error.message);
    });
}


// ---------------------------------------------------------------------------
// WHAT THE BUDGET LEFT OUT -- P8R-D, record 0069 decision 2
// ---------------------------------------------------------------------------
//
// The context preview endpoint answers what this tool would send an LLM and
// what it would leave out. It has existed and been correct since P2-B, and
// the frozen bundle has always carried the excluded list; the page simply
// never asked. Nothing here adds a field and nothing here touches a frozen
// envelope -- these numbers are already computed on every generation and, on
// the generate path, discarded unread.
//
// The call is INDEPENDENT of the generation by construction. startGenerate is
// this product's one path to spending money at a provider, and an
// informational display that can throw inside that promise chain is a way to
// lose a generation to a rendering bug. Written as two unconnected calls,
// "the preview cannot affect the generation" is provable by reading -- which
// is the only kind of proof available on a page with no test runner.
//
// The body is generateBody's, posted verbatim. All four of its keys are valid
// preview fields and the request model forbids extras, so that parity is
// load-bearing rather than lucky. Neither instructions nor budget is sent,
// and both omissions are what make the numbers honest: omitted, the preview
// counts the same instruction template the generation sends and resolves the
// same budget it will resolve. Send either and the accounting describes a
// bundle nobody will submit -- a failure that produces plausible numbers
// instead of an error.
//
// What this may never say: the name of the context-budget environment
// variable. The desktop supervisor forwards four such names and that is not
// one of them, so in the packaged product it cannot be received. Naming it
// would turn a visible limit into a fix that appears to have failed, which is
// worse than saying nothing. The two controls suggested below -- the scope
// dropdown in this section, and the selection in section 3 -- are both on the
// page in front of the reader.

var CONTEXT_CODE_SECTION = "graph_selected_code";

// The two sections the budget funds before anything else. Pinned against the
// backend's own FIXED_SECTIONS by test_ui_generate.py rather than trusted.
var CONTEXT_FIXED_SECTIONS = [
  ["agent_instructions", "the instructions that tell the model what to do"],
  ["user_prompt", "your own question"]
];

function contextSection(bundle, name) {
  var sections = (bundle && bundle.sections) || [];
  var index;
  for (index = 0; index < sections.length; index++) {
    if (sections[index].name === name) {
      return sections[index];
    }
  }
  return null;
}

// Rare, serious, and deliberately its own sentence rather than a number folded
// into the code count. The budget funds these two first precisely so this
// cannot happen; if it ever does, the model is answering an incomplete
// request and the answer will be wrong in a way that looks entirely fine.
function starvedSections(bundle) {
  var starved = [];
  var index;
  var section;
  for (index = 0; index < CONTEXT_FIXED_SECTIONS.length; index++) {
    section = contextSection(bundle, CONTEXT_FIXED_SECTIONS[index][0]);
    if (section && section.excluded.length) {
      starved.push(CONTEXT_FIXED_SECTIONS[index][1]);
    }
  }
  return starved;
}

// Counts, never an id list. included and excluded carry node ids, which are
// not the names an engineer knows a unit by; rendering dozens of opaque ids
// would be noise, and mapping them to display names would couple this section
// to section 3's node table. Naming the dropped units is a better feature and
// a separate row.
//
// The wording describes what a request with these settings SELECTS. This is a
// second, independent call -- not the generation's own accounting, which the
// frozen result envelope does not carry -- so it must not read as a report of
// what was sent.
function isNote(entry) {
  // A note is an `excluded` entry that opens with a parenthesis. Node ids
  // are built as domain:kind:digest and can never start with one, which is
  // what makes this a total split rather than a heuristic.
  return entry.charAt(0) === "(";
}

function contextPreviewMessage(bundle) {
  var cost =
    "This request prices at " + bundle.total_tokens + " of " + bundle.budget +
    " tokens.";

  var starved = starvedSections(bundle);
  if (starved.length) {
    return (
      "Something is wrong: the budget did not fit " + starved.join(" or ") +
      ". The model is being sent an incomplete request, so its answer may be " +
      "wrong in a way that looks right. " + cost
    );
  }

  var code = contextSection(bundle, CONTEXT_CODE_SECTION);
  if (!code) {
    return "No code was priced for this request. " + cost;
  }

  // `excluded` carries two kinds of thing. Node ids are units the model
  // will not see and are what every count below is about. Notes are
  // sentences the backend put there because the frozen envelope has no
  // other channel -- the store-capped marker, and from P16-R1 one per file
  // whose bytes changed after it was indexed (DEF-61, 0140 decision 2).
  // A note opens with an opening parenthesis and a node id never can:
  // every id is domain:kind:digest (graph/models.py). Counting a note as a
  // unit would overstate what was dropped and understate what fits.
  var notes = code.excluded.filter(isNote);
  var included = code.included.length;
  var units = code.excluded.length - notes.length;
  // Verbatim, joined by one space. The note already names the file and the
  // remedy, so the page parses none of its words.
  var trailer = notes.length ? " " + notes.join(" ") : "";
  if (!units) {
    // Saying nothing when everything fits reads as a broken feature. A
    // request that fits is information too.
    if (!included) {
      return "This request selected no code at all. " + cost + trailer;
    }
    return (
      "All " + included + " selected units fit. Nothing was left out. " +
      cost + trailer
    );
  }
  return (
    included + " of " + (included + units) + " selected units fit. " +
    units + " were left out, and the model will not see them. " + cost +
    " To send more of them, narrow the scope just above, or select a smaller " +
    "part of the project in section 3." + trailer
  );
}

function renderContextPreview(bundle) {
  // textContent, never innerHTML (app.js:26-29). What lands here is numbers
  // this page computed, but the rule is not conditional on the source.
  el("generate-context").textContent = contextPreviewMessage(bundle);
}

// ---------------------------------------------------------------------------
// THE EXACT TEXT THAT WILL BE SENT -- P9-G4, record 0075 decision 4
// ---------------------------------------------------------------------------
//
// The notice above is counts. This is the code. The product's headline promise
// is that an offline-first tool lets you control what leaves your machine, and
// until this the page could tell you how much was leaving but never what.
//
// Three rules govern this pane and all three are inherited rather than
// invented here:
//
//   1. textContent, NEVER innerHTML (app.js:26-29). What lands here is the
//      user's own source code -- the last content on this page that should
//      ever reach a markup path.
//   2. It shows what the ADDRESS returned, never what this page selected.
//      0075 decision 4 declined the page-composes-its-own-guess option
//      because the page knows what it asked for and not what the budget
//      admitted, and a display that lies is worse than one that says nothing
//      -- DEF-34's shape exactly.
//   3. It is independent of the generation by construction: its own click,
//      its own fetch, its own catch, sharing no promise with startGenerate.
//      This product's one path to spending money at a provider must not be at
//      the mercy of a display.
//
// STALENESS. The text is true for the settings it was fetched under and for no
// others. `contextTextFetchedFor` holds a serialisation of that body; every
// render of the preview re-checks it, and on a mismatch the code is cleared
// and replaced by a line saying so. Clearing rather than annotating is
// deliberate: a stale panel with a warning above it is still a panel of code
// the reader will believe.
var contextTextFetchedFor = null;

// Why this pane needs its own guard, and why it is not startGenerate's.
//
// `generateBody` fills `node_ids` from `selectedId`, which is null until
// something is picked in section 3 -- so an unguarded call posts
// `node_ids: [null]` and earns a 422 that says nothing useful to the
// engineer. startGenerate refuses first, in four steps, and this pane must
// refuse in exactly the same four states or it would answer for a request the
// Generate button would decline to send.
//
// It is a SEPARATE guard rather than a shared one on purpose: startGenerate
// writes per-field refusals into the generation's own error region and this
// writes one line into its own status span, and the whole point of this pane
// is that it shares no code path with the request that costs money. Found by
// driving the real page at P9-G4 -- the first click returned 422, which no
// unit test in this block had asked about.
function contextTextRefusal(token, project, prompt, scope) {
  if (!token) {
    return (
      "Paste your session token in section 1 first. It is the value you set " +
      "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
    );
  }
  if (!prompt) {
    return "Type what you want changed, then ask to see the text.";
  }
  if (!project) {
    return resolveGraphProject().error;
  }
  if (scope !== SCOPE_WHOLE && !selectedId) {
    return (
      "This scope needs something selected. Pick a file or a unit in " +
      "section 3, or choose The whole project."
    );
  }
  return null;
}

function contextTextBody() {
  var resolved = resolveGraphProject();
  return generateBody(
    el("generate-scope").value,
    resolved.project,
    el("prompt").value.trim()
  );
}

function clearContextText(reason) {
  var pane = el("context-text");
  if (!pane) {
    return;
  }
  pane.textContent = "";
  pane.hidden = true;
  contextTextFetchedFor = null;
  var status = el("context-text-status");
  if (status) {
    status.textContent = reason || "";
  }
}

// Called from renderContextPreview's caller path on every preview, which is
// the page's own signal that the request has been re-described.
function invalidateContextTextIfStale() {
  if (contextTextFetchedFor === null) {
    return;
  }
  if (JSON.stringify(contextTextBody()) !== contextTextFetchedFor) {
    clearContextText(
      "The settings changed, so what was shown here is no longer what would " +
        "be sent. It has been cleared rather than left on screen. Show it " +
        "again to see the current text."
    );
  }
}

function showContextText() {
  var pane = el("context-text");
  var status = el("context-text-status");
  if (!pane) {
    return;
  }

  var token = readToken();
  var resolved = resolveGraphProject();
  var refusal = contextTextRefusal(
    token,
    resolved.project,
    el("prompt").value.trim(),
    el("generate-scope").value
  );
  if (refusal) {
    clearContextText(refusal);
    return;
  }

  var body = contextTextBody();
  var asked = JSON.stringify(body);

  status.textContent = "Working out the exact text...";
  pane.hidden = true;
  pane.textContent = "";

  postJson(CONTEXT_TEXT_URL, token, body)
    .then(function (result) {
      if (!result.ok || !result.payload) {
        contextTextFetchedFor = null;
        status.textContent = refusalMessage(
          result,
          "The tool could not work out the exact text"
        );
        return;
      }
      var payload = result.payload;
      // Two strings, shown as two labelled parts, because they are sent as
      // two and the model is told they arrive separately.
      pane.textContent =
        "===== INSTRUCTIONS SENT TO THE MODEL =====\n" +
        payload.system +
        "\n\n===== YOUR PROJECT CONTENT AND QUESTION =====\n" +
        payload.prompt;
      pane.hidden = false;
      contextTextFetchedFor = asked;
      status.textContent =
        "This is exactly what would be sent, " + payload.total_chars +
        " characters in total, for the settings as they are now.";
    })
    .catch(function (error) {
      contextTextFetchedFor = null;
      status.textContent =
        "Could not work out the exact text: " + error.message;
    });
}

// GET /generate/{job_id}/result, once the job row reaches `succeeded`. The
// job row itself never carries the answer; it carries a result_ref that this
// endpoint resolves.
function readGeneratedCode(jobId) {
  var token = readToken();

  fetch(GENERATE_RESULT_URL.replace(JOB_ID_PLACEHOLDER, encodeURIComponent(jobId)), {
    headers: authHeaders(token)
  })
    .then(readBody)
    .then(function (result) {
      if (!result.ok) {
        setJobError(
          GENERATE_JOB,
          refusalMessage(result, "The backend would not return the answer")
        );
        return;
      }
      renderAnswer(result.payload);
      // Section 5's whole key. Remembered here, where the answer is fetched,
      // because this is the first point at which there IS an answer to
      // compare or apply -- and cleared when the next generation starts.
      reviewJobId = jobId;
      setDiffStatus(
        "Ready to compare. Nothing has been written to your files."
      );
    })
    .catch(function (error) {
      setJobError(
        GENERATE_JOB,
        "Could not reach the backend: " + error.message + "."
      );
    });
}

// GeneratedCode: schema_version, summary, edits[] and warnings[]
// (llm/structured.py:288-302). Every edit shows its member_path, block_kind,
// rationale AND code -- decided in flight, pinned by test_ui_generate.py.
// The code is shown in full rather than behind a disclosure: until P3-C2 adds
// the comparison view, this text is the only way to see what was produced,
// and a click between the reader and it is friction on the one thing that
// matters. rationale and member_path are what make the answer reviewable at
// all and neither may be hidden.
function renderAnswer(answer) {
  var pane = el("answer");
  clear(pane);

  pane.appendChild(textNode("p", "answer-summary", answer.summary));

  (answer.warnings || []).forEach(function (warning) {
    pane.appendChild(textNode("p", "answer-warning", warning));
  });

  (answer.edits || []).forEach(function (edit) {
    var card = document.createElement("div");
    card.className = "edit";

    var head = document.createElement("p");
    head.className = "edit-head";
    head.appendChild(textNode("span", "edit-path", edit.member_path));
    head.appendChild(textNode("span", "kind", edit.block_kind));
    card.appendChild(head);

    card.appendChild(textNode("p", "edit-rationale", edit.rationale));
    card.appendChild(textNode("pre", "edit-code", edit.code));

    pane.appendChild(card);
  });
}

// ---------------------------------------------------------------------------
// CHECKING THE CHANGE, AND WHAT THE REPAIR LOOP DID -- P13-H2, records 0102
// and 0103
// ---------------------------------------------------------------------------
//
// Two documents this product has been able to WRITE and unable to SHOW.
// P13-F built the verifier and P13-G built the repair loop; both store what
// they produce, and until this block nothing on the page fetched either --
// repair.store.read_trace had no product caller at all. On an installed copy
// the loop could run, write its trace, and be invisible.
//
// The report half needed NO new address: GET /verify/{job_id}/result has been
// declared, served and reachable since P13-F. Only the trace needed one, and
// 0102 decision 2 took it.

function startVerification(jobId) {
  var token = readToken();

  setJobError(VERIFY_JOB, "");
  setProgress(VERIFY_JOB, 0);

  if (!token) {
    setStatus(VERIFY_JOB, "Nothing checked yet.");
    setJobError(
      VERIFY_JOB,
      "Paste your session token in section 1 first. It is the value you set " +
      "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
    );
    return;
  }
  if (!jobId) {
    setStatus(VERIFY_JOB, "Nothing checked yet.");
    setJobError(
      VERIFY_JOB,
      "There is no generated change to check yet. Ask for one in section 4."
    );
    return;
  }

  // A report from the previous answer must not sit under a fresh check's
  // status line. A stale verdict beside a new answer is a display that lies,
  // which is DEF-34's shape one pane over. Written only after both refusals
  // above have declined (P15G-03): a refused click neither wipes a prior
  // report nor leaves this pane promising a check nobody submitted.
  clearVerificationReport("Checking...");

  el("verify-run").disabled = true;
  setStatus(VERIFY_JOB, "Submitting the change for checking...");

  postJson(VERIFY_URL, token, { generation_job_id: jobId })
    .then(function (result) {
      if (!result.ok || !result.payload || !result.payload.id) {
        throw fatal(
          refusalMessage(result, "The backend answered without a job")
        );
      }
      setStatus(
        VERIFY_JOB,
        "Job " + result.payload.id + " accepted. Waiting for progress..."
      );
      pollJob(VERIFY_JOB, result.payload.id, token, 0, 0);
    })
    .catch(function (error) {
      releaseButton(VERIFY_JOB);
      setStatus(VERIFY_JOB, "Nothing checked yet.");
      // The submission failed, so the promise the placeholder made above is
      // withdrawn with it -- left standing, the pane would claim a check is
      // running when nothing is (P15G-03's shape on the failure path).
      clearVerificationReport("Nothing checked yet.");
      setJobError(VERIFY_JOB, error.message);
    });
}

function clearVerificationReport(reason) {
  var pane = el("verification-report");
  clear(pane);
  pane.appendChild(textNode("p", "placeholder", reason));
}

function readVerificationReport(jobId) {
  var token = readToken();

  fetch(VERIFY_RESULT_URL.replace(JOB_ID_PLACEHOLDER, encodeURIComponent(jobId)), {
    headers: authHeaders(token)
  })
    .then(readBody)
    .then(function (result) {
      if (!result.ok) {
        clearVerificationReport("Nothing checked yet.");
        setJobError(
          VERIFY_JOB,
          refusalMessage(result, "The backend would not return the report")
        );
        return;
      }
      renderVerificationReport(result.payload);
    })
    .catch(function (error) {
      clearVerificationReport("Nothing checked yet.");
      setJobError(
        VERIFY_JOB,
        "Could not reach the backend: " + error.message + "."
      );
    });
}

// WHICH producer decided an item, in words (P14-H, 0114 decision 4's other
// half). The wire value is the string "agent" or "engine" (0108 decision 6)
// and neither word means anything to the engineer reading the report, so the
// page says what actually happened instead of printing the enum.
//
// The field is DEFAULTED rather than required on the wire, because every
// report stored before 3.0.0 was agent-produced and the result route still
// validates those files. So an item that carries no producer at all reads as
// the agent's, which is what it is, and never as a gap.
function producerSentence(producer) {
  if (producer === "engine") {
    return (
      "Decided by the proof engine, which checked the formal property " +
      "against a model built from your code."
    );
  }
  return (
    "Decided by the reviewing model, which read the code and gave its " +
    "judgement."
  );
}

// The refuting run, WHOLE and folded away (0114 decision 2).
//
// NOTHING HERE FILTERS, KEYS OR COLLAPSES, and that is binding rather than
// stylistic. 0110 decision 5: `assignments` is an ORDERED ARRAY and must never
// be read into a map keyed by symbol, because the order is NuSMV's declaration
// order rather than scan order -- so "the last entry for a symbol" is an
// arbitrary intermediate value, and a change-only view would be a filtering
// rule over data nobody may filter. 0110 decision 1 records what that class of
// defect costs: it was found by a corpus sweep and not by a test, because a
// rendering rule that drops a row loses a proof result SILENTLY instead of
// failing.
//
// The measured trace is 2 states of 33 rows over 22 distinct symbols, with one
// symbol appearing 12 TIMES IN A SINGLE STATE. Those twelve rows are CORRECT:
// a variable written several times in one scan gets one name per write, and
// every one of those names maps back to the ST symbol it is. The wire carries
// no field that could label them apart -- 0108 decision 4's shape is `symbol`
// and `value` and nothing else -- so the pane explains them ONCE, in prose,
// above the fold, and never tries to collapse them.
//
// `loop_start` is optional and OMITTED rather than sent as null on a finite
// trace, so its absence is drawn as an ordinary finite run and never as the
// word undefined.
//
// `property` carries the requirement's STORED text, not the SMV rewrite the
// engine actually parsed (0114 finding A, correcting 0108 decision 5 on a
// point of fact). It already reads in the engineer's own names, so it is drawn
// verbatim and labelled as the property that WAS CHECKED rather than as what
// the requirement says now -- the two can differ, which is exactly what the
// review step this block adds makes possible.
//
// textContent throughout, never innerHTML. Every string here is a symbol name
// or a value printed by a child process, by way of the backend (0043).
function renderCounterexample(card, counterexample) {
  var states = counterexample.states || [];
  var loops = typeof counterexample.loop_start === "number";

  // A refuted existential property arrives with no states at all -- NuSMV
  // prints no trace for a false EF/EG/EX, because the refutation is the
  // whole state space rather than any single run (P15F-12's probe). Saying
  // so is the only honest render; the sentence below the branch would
  // announce a found run that is 0 steps long over an empty fold (P15G-02).
  if (states.length === 0) {
    card.appendChild(
      textNode(
        "p",
        "counterexample-summary",
        "The engine refuted this property without a witness run. " +
        counterexample.engine + " produced no steps to show: the " +
        "refutation is about the whole state space, not any single run " +
        "of the code."
      )
    );
    card.appendChild(
      textNode(
        "p",
        "counterexample-property",
        "The property that was checked: " + counterexample.property
      )
    );
    return;
  }

  card.appendChild(
    textNode(
      "p",
      "counterexample-summary",
      "The engine found a run of this code that breaks the property. " +
      counterexample.engine + " produced it, and it is " + states.length +
      (states.length === 1 ? " step" : " steps") + " long" +
      (loops
        ? ", repeating from step " + (counterexample.loop_start + 1) +
          " onwards."
        : " and does not repeat.")
    )
  );

  card.appendChild(
    textNode(
      "p",
      "counterexample-property",
      "The property that was checked: " + counterexample.property
    )
  );

  card.appendChild(
    textNode(
      "p",
      "counterexample-note",
      "A signal your code writes more than once in a single scan appears " +
      "once per write, so the same name can occur many times inside one " +
      "step below. That is the scan doing several things in order, not a " +
      "fault in the run."
    )
  );

  var fold = document.createElement("details");
  fold.className = "counterexample";
  fold.appendChild(
    textNode("summary", "", "Every step of the run, and every signal in it")
  );

  states.forEach(function (state, index) {
    var block = document.createElement("div");
    block.className = "counterexample-state";
    block.appendChild(
      textNode("p", "counterexample-state-head", "Step " + (index + 1))
    );
    (state.assignments || []).forEach(function (assignment) {
      var line = document.createElement("p");
      line.className = "counterexample-row";
      line.appendChild(
        textNode("span", "counterexample-symbol", assignment.symbol)
      );
      line.appendChild(
        textNode("span", "counterexample-value", assignment.value)
      );
      block.appendChild(line);
    });
    fold.appendChild(block);
  });

  card.appendChild(fold);
}

// VerificationReport: job_id, items[] and summary (routes/verify.py). Every
// item shows its req_id, its status, its notes AND its evidence spans -- 0096
// made those spans resolvable, which is what lets this show the quoted code
// rather than only a line number. `snippet` is OPTIONAL and is omitted rather
// than sent as null, so its absence is an ordinary case and not a gap.
//
// `unknown` is drawn like every other verdict and never hidden: 0097 decision 2
// makes the loop chase failures only, so an unknown claim is precisely the
// thing a person has to look at because no machine will.
//
// textContent throughout, never innerHTML. Every string here reached this page
// from a model reply by way of the backend, and a report is exactly where an
// injected fragment would arrive.
function renderVerificationReport(report) {
  var pane = el("verification-report");
  clear(pane);

  var summary = report.summary || {};
  pane.appendChild(
    textNode(
      "p",
      "verify-summary",
      summary.total + " requirements checked: " +
      summary.passed + " pass, " +
      summary.failed + " fail, " +
      summary.unknown + " unknown, " +
      summary.unverifiable + " unverifiable."
    )
  );

  // The reviewing model's channel to the engineer (0127 decision 6):
  // anything it thinks a person should read -- an assumption it had to
  // make, something it could not check, or text in the code addressed to
  // the model. Shown whole and never fed back to any model, and
  // deliberately not labelled an injection report, because the channel is
  // wider than the case that makes it safety-critical. A report stored
  // before 0127 lacks the key and is served an empty list, so absent and
  // empty draw the same nothing. Styled by the repair pane's channel rule
  // -- the same species of line -- so no new selector is needed.
  (report.warnings || []).forEach(function (warning) {
    pane.appendChild(textNode("p", "repair-warning", warning));
  });

  (report.items || []).forEach(function (item) {
    var card = document.createElement("div");
    card.className = "verify-item";

    var head = document.createElement("p");
    head.className = "verify-head";
    head.appendChild(textNode("span", "verify-req", item.req_id));
    head.appendChild(textNode("span", "kind", item.status));
    card.appendChild(head);

    card.appendChild(textNode("p", "verify-notes", item.notes));
    card.appendChild(
      textNode("p", "verify-producer", producerSentence(item.producer))
    );

    // Present only when the engine refuted the property, and omitted rather
    // than sent as null when it did not (0108 decision 6), so its absence is
    // an ordinary case and draws nothing at all.
    if (item.counterexample) {
      renderCounterexample(card, item.counterexample);
    }

    (item.evidence || []).forEach(function (evidence) {
      var span = evidence.span || {};
      card.appendChild(
        textNode(
          "p",
          "verify-where",
          evidence.file + " lines " + span.start_line + " to " + span.end_line
        )
      );
      // Optional and omitted rather than null, so a missing snippet is drawn
      // as nothing at all rather than as the word "undefined".
      if (evidence.snippet) {
        card.appendChild(textNode("pre", "verify-snippet", evidence.snippet));
      }
    });

    pane.appendChild(card);
  });
}

function readRepairTrace(jobId) {
  var token = readToken();

  fetch(GENERATE_REPAIR_URL.replace(JOB_ID_PLACEHOLDER, encodeURIComponent(jobId)), {
    headers: authHeaders(token)
  })
    .then(readBody)
    .then(function (result) {
      if (!result.ok) {
        // THE ORDINARY CASE, and it must not read as a failure (E2). The loop
        // is off unless AUTOMATIONAI_REPAIR_ENABLED is set, so almost every
        // reader meets this refusal first and it is told apart from the other
        // THREE BY CODE, not by status -- all four are 404s (0032 decision 1).
        //
        // P13-H3 (0104 decision 2) added ERR_REPAIR_TRACE_INCOMPLETE and
        // ERR_REPAIR_TRACE_UNREADABLE. NO NEW ELEMENT AND NO NEW BRANCH: only
        // the ordinary case is special-cased to its reassuring sentence, and
        // every other refusal falls through refusalMessage -> explainCode to
        // the sentence ERROR_HELP holds for its code. A branch here would
        // duplicate that table in a second place.
        var missing =
          result.payload &&
          result.payload.code === "ERR_REPAIR_TRACE_NOT_FOUND";
        renderNoRepairTrace(
          missing
            ? "The automatic repair loop did not run for this change."
            : refusalMessage(result, "The backend would not return the trace")
        );
        return;
      }
      renderRepairTrace(result.payload);
    })
    .catch(function (error) {
      renderNoRepairTrace(
        "Could not reach the backend: " + error.message + "."
      );
    });
}

function renderNoRepairTrace(reason) {
  el("repair-trace-status").textContent = reason;
  var pane = el("repair-trace");
  clear(pane);
  pane.appendChild(textNode("p", "placeholder", "No repair iterations to show."));
}

// RepairTrace: termination, reason, max_iterations, deadline_seconds,
// agent_calls, seconds and iterations[] (repair/models.py). Each iteration
// carries its verdict counts, the failures it found, its unknown and
// unverifiable ids, its warnings and identical_to_previous.
//
// SINCE P14-I A FAILURE CAN CARRY THE RUN THAT PROVED IT. The prover is inside
// the loop, so a requirement the checking agent passed and the engine refuted
// is repaired -- and because the loop stores no verification report, this card
// is the only place on the machine that refutation can be read (0115
// decision 5). Optional and absent on every trace written before 3.0.0, and on
// every run with no formal property approved, so `if (failure.counterexample)`
// is the ordinary case rather than a guard against a defect.
//
// TWO things this draws that a tidier view would have collapsed, both on 0097
// decision 2's instruction:
//
//   warnings                is the PROMPT-INJECTION REPORTING CHANNEL --
//                           verify_st.md tells the model to record here any
//                           text in the code that was addressed to it. It is
//                           shown to the person and never fed back to the
//                           model, so this pane is the entire point of its
//                           existing.
//   identical_to_previous   is the fifth termination reason 0097 considered
//                           and DECLINED. It reaches the reader as a flag on
//                           the iteration rather than as a terminal state.
//
// textContent throughout, never innerHTML, and for a sharper reason than
// usual: `warnings` holds text an attacker put in a project file hoping it
// would be acted on.
function renderRepairTrace(trace) {
  el("repair-trace-status").textContent =
    "Stopped: " + trace.termination +
    (trace.reason ? " -- " + trace.reason : "") +
    ". " + (trace.iterations || []).length + " iterations, " +
    trace.agent_calls + " model calls, " +
    trace.seconds + "s of a " + trace.deadline_seconds + "s budget, cap " +
    trace.max_iterations + ".";

  var pane = el("repair-trace");
  clear(pane);

  (trace.iterations || []).forEach(function (iteration) {
    var card = document.createElement("div");
    card.className = "repair-iteration";

    var head = document.createElement("p");
    head.className = "repair-head";
    head.appendChild(
      textNode(
        "span",
        "repair-index",
        iteration.index === 0
          ? "The first answer"
          : "Repair " + iteration.index
      )
    );
    head.appendChild(
      textNode(
        "span",
        "kind",
        iteration.passed + "/" + iteration.total + " pass, " +
        iteration.failed + " fail, " + iteration.unknown + " unknown, " +
        (iteration.unverifiable || 0) + " unverifiable"
      )
    );
    card.appendChild(head);

    card.appendChild(
      textNode("p", "repair-summary", iteration.answer_summary)
    );

    if (iteration.identical_to_previous) {
      card.appendChild(
        textNode(
          "p",
          "repair-identical",
          "This repair returned the same answer as the one before it."
        )
      );
    }

    (iteration.failures || []).forEach(function (failure) {
      card.appendChild(
        textNode(
          "p",
          "repair-failure",
          failure.req_id + ": " + failure.notes +
          " (" + failure.file + " lines " + failure.start_line +
          " to " + failure.end_line + ")"
        )
      );
      // The proof that drove this repair, folded away, drawn by the SAME
      // function the verification pane uses (P14-I, 0115 decision 6). Reused
      // rather than re-written: two renderings of one shape are two places for
      // 0110 decision 5 to be got wrong, and 0043's textContent-only pin
      // already names renderCounterexample. (The token that pin searches for
      // is deliberately not written in this file, not even inside a comment --
      // a census corrupted by its own document's prose is a defect this
      // repository has already paid for twice.)
      //
      // It matters more here than one screen over. The loop's internal checks
      // store NO verification report, so this trace is the ONLY record on the
      // machine of the refuting run the fixer was shown (0115 decision 5).
      if (failure.counterexample) {
        renderCounterexample(card, failure.counterexample);
      }
    });

    (iteration.unknown_req_ids || []).forEach(function (reqId) {
      card.appendChild(
        textNode(
          "p",
          "repair-unknown",
          reqId + ": could not be decided either way, so it was never fed back."
        )
      );
    });

    // The fourth verdict, which only the engine produces: a statement about
    // the LANGUAGE and not a finding about the code (0096 decision 7). Shown
    // beside `unknown` because 0115 decision 4 puts it on the same side of
    // 0097 decision 2's line -- recorded for a person, never fed to the agent
    // that writes code -- and worded so the difference between the two is on
    // the screen rather than in a record.
    (iteration.unverifiable_req_ids || []).forEach(function (reqId) {
      card.appendChild(
        textNode(
          "p",
          "repair-unknown",
          reqId + ": the engine was asked this as a formal property and could " +
          "not answer it, so it was never fed back."
        )
      );
    });

    (iteration.warnings || []).forEach(function (warning) {
      card.appendChild(textNode("p", "repair-warning", warning));
    });

    pane.appendChild(card);
  });
}

// ---------------------------------------------------------------------------
// REVIEW AND APPLY -- P3-C2, decision 0043
// ---------------------------------------------------------------------------
//
// The last stretch of the journey, and the only place in this product that
// writes into an engineer's own files. Four steps, in this order and for these
// reasons:
//
//   Compare  GET /generate/{job_id}/diff. On an explicit button, never
//            automatically (0043 Q2): producing this re-runs the whole
//            pipeline and saves a verified copy under the tool's data
//            directory, and someone who only wanted to read the answer should
//            pay neither cost.
//   Confirm  a second, deliberate step naming every file about to be
//            overwritten (0043 decision 1). The list it shows IS the array
//            that goes into the request body -- not re-derived, not sorted,
//            not deduplicated -- so the screen and the server's own check
//            cannot disagree.
//   Apply    POST /generate/{job_id}/apply, echoing that array.
//   Report   which files were written, where the originals were copied, and
//            that the tool's picture of the project is now stale (0043 Q3).
//
// There is deliberately NO per-file selection. generate.py refuses any list
// that is not the whole computed list, so a checkbox would produce a refusal
// every time it was used -- and that refusal is the one whose entire job is to
// mean "the project changed under you". See 0043 decision 2.

// The generation whose answer is on screen, and the file list its comparison
// showed. Page state, never a browser storage: the pinned storage set stays at
// three keys, and the two storages are already awaiting reconciliation under
// an open candidate row (0043 decision 8). There is no input element into
// which a job id can be typed -- a hand-typed id would apply an answer nobody
// reviewed, which is the exact thing the confirmation exists to prevent.
var reviewJobId = null;
var reviewFiles = null;

// The apply request body, built in one place so that what a readback observes
// is what the click path sends rather than something that resembles it.
function applyBody() {
  return { files: reviewFiles };
}

function setDiffStatus(text) {
  el("diff-status").textContent = text;
}

function hideConfirm() {
  el("apply-confirm").hidden = true;
}

// Everything section 5 knows, forgotten. Called when a new generation starts,
// because the answer on screen is about to be replaced by a different one and
// a stale file list here would be a confirmation step naming the wrong files.
function resetReview(statusText) {
  reviewJobId = null;
  reviewFiles = null;

  var pane = el("diff");
  clear(pane);
  pane.appendChild(textNode("p", "placeholder", "Nothing compared yet."));

  setDiffStatus(statusText);
  showBox("diff-error", "");
  showBox("apply-error", "");
  hideConfirm();

  el("apply-bar").hidden = true;
  el("applied").hidden = true;
  clear(el("applied"));

  el("diff-run").disabled = false;
  el("apply-run").disabled = false;

  // The check and the repair history are about the answer that is being
  // replaced, so they go with it (P13-H2). A verdict left on screen beside a
  // different answer is the same display-that-lies DEF-34 recorded, and this
  // one would be read as "the new change passed".
  setJobError(VERIFY_JOB, "");
  setProgress(VERIFY_JOB, 0);
  setStatus(VERIFY_JOB, "Nothing checked yet.");
  clearVerificationReport("Nothing checked yet.");
  renderNoRepairTrace("Nothing generated yet.");
}

// One unified-diff line, classified for colour. The order matters: "---" and
// "+++" are the file headers and both start with a character that would
// otherwise read as a removed or added line.
function diffLineClass(line) {
  if (line.indexOf("@@") === 0) {
    return "diff-line hunk";
  }
  if (line.indexOf("---") === 0 || line.indexOf("+++") === 0) {
    return "diff-line meta";
  }
  if (line.charAt(0) === "+") {
    return "diff-line add";
  }
  if (line.charAt(0) === "-") {
    return "diff-line del";
  }
  return "diff-line";
}

// textContent per line, never innerHTML. This is arbitrary text out of the
// engineer's own project rendered on the page; there is no sanitiser here and
// there must not need to be one.
function renderDiffBody(text) {
  var body = document.createElement("pre");
  body.className = "diff-body";

  text.split("\n").forEach(function (line) {
    body.appendChild(textNode("span", diffLineClass(line), line));
  });

  return body;
}

function renderContainer(container) {
  var card = document.createElement("div");
  card.className = "container-diff";

  var head = document.createElement("p");
  head.className = "container-head";
  head.appendChild(textNode("span", "container-file", container.file));
  head.appendChild(
    textNode(
      "span",
      "container-counts",
      "+" + container.lines_added + " / -" + container.lines_removed
    )
  );
  card.appendChild(head);

  // 0043 decision 7, and Q4's answer. The warning sits with the container it
  // describes, not in a footnote, and it says both halves: what could not be
  // shown, and that the bytes to be written are not affected. text_is_lossy is
  // a limit on READING the file for display; the produced bytes were proven to
  // re-open losslessly before this response was assembled (diff.py:80-83).
  if (container.text_is_lossy) {
    card.appendChild(
      textNode(
        "p",
        "container-lossy",
        "Some characters in this file could not be read exactly as text, so " +
        "they appear below as placeholder symbols. That is a limit on " +
        "displaying the comparison, not on what gets written: the bytes this " +
        "would write were checked before this page was drawn. The file can " +
        "still be applied."
      )
    );
  }

  if (container.diff) {
    card.appendChild(renderDiffBody(container.diff));
  } else {
    card.appendChild(
      textNode(
        "p",
        "diff-empty",
        "No difference: applying this would leave the file exactly as it is."
      )
    );
  }

  return card;
}

// GeneratedDiff: job_id, project, containers[] of file, diff, lines_added,
// lines_removed, text_is_lossy (diff.py:61-104).
function renderDiff(payload) {
  var pane = el("diff");
  clear(pane);

  var containers = payload.containers || [];
  if (!containers.length) {
    pane.appendChild(
      textNode(
        "p",
        "placeholder",
        "The comparison came back with no files in it, so there is nothing " +
        "to apply."
      )
    );
    el("apply-bar").hidden = true;
    return;
  }

  containers.forEach(function (container) {
    pane.appendChild(renderContainer(container));
  });

  // The file list, taken from the response in the response's own order and
  // kept unchanged from here to the request body. 0038 decision 1: the server
  // recomputes this list and refuses anything that is not exactly it, which is
  // what makes the confirmation a check rather than a declaration of intent.
  reviewFiles = containers.map(function (container) {
    return container.file;
  });

  el("apply-bar").hidden = false;
}

function fetchDiff() {
  var token = readToken();

  showBox("diff-error", "");
  showBox("apply-error", "");
  hideConfirm();

  if (!reviewJobId) {
    setDiffStatus("Nothing to compare.");
    showBox(
      "diff-error",
      "Ask for a change in section 4 first. The comparison is of the answer " +
      "that generation produced, so there has to be one."
    );
    return;
  }
  if (!token) {
    setDiffStatus("Nothing to compare.");
    showBox(
      "diff-error",
      "Paste your session token in section 1 first. It is the value you set " +
      "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
    );
    return;
  }

  el("diff-run").disabled = true;
  setDiffStatus("Working out what would change...");

  fetch(
    GENERATE_DIFF_URL.replace(JOB_ID_PLACEHOLDER, encodeURIComponent(reviewJobId)),
    { headers: authHeaders(token) }
  )
    .then(readBody)
    .then(function (result) {
      el("diff-run").disabled = false;
      if (!result.ok || !result.payload) {
        setDiffStatus("Nothing to compare.");
        showBox(
          "diff-error",
          refusalMessage(result, "The backend would not produce a comparison")
        );
        return;
      }
      renderDiff(result.payload);
      setDiffStatus(
        "Compared against " + result.payload.project + ". Nothing has been " +
        "written to your files."
      );
    })
    .catch(function (error) {
      el("diff-run").disabled = false;
      setDiffStatus("Nothing to compare.");
      showBox("diff-error", "Could not reach the backend: " + error.message + ".");
    });
}

// The confirmation gate (0043 decision 1). The list is built from reviewFiles,
// which is the diff response's own array; it is not re-derived from the DOM,
// re-sorted or filtered, because the whole point is that the screen names the
// same files in the same order as the request body will.
function showConfirm() {
  showBox("apply-error", "");

  if (!reviewFiles || !reviewFiles.length) {
    showBox(
      "apply-error",
      "There is nothing to apply yet. Press Compare against my files first."
    );
    return;
  }

  var list = el("apply-confirm-files");
  clear(list);
  reviewFiles.forEach(function (file) {
    list.appendChild(textNode("li", null, file));
  });

  el("apply-confirm").hidden = false;
}

// AppliedCode: job_id, project, files (generate.py:521-540). The three
// sentences are 0043 Q3's answer, and the third one earns its place: without
// it, the refusal that a second apply of the same job produces reads as a bug.
function renderApplied(payload) {
  var pane = el("applied");
  clear(pane);

  var files = payload.files || [];
  pane.appendChild(
    textNode(
      "p",
      "applied-note",
      files.length === 1
        ? "Written. One file in " + payload.project + " was overwritten:"
        : "Written. " + files.length + " files in " + payload.project +
          " were overwritten:"
    )
  );

  var list = document.createElement("ul");
  list.className = "applied-files";
  files.forEach(function (file) {
    list.appendChild(textNode("li", null, file));
  });
  pane.appendChild(list);

  // The backups. Named honestly: the page cannot know the live directory --
  // AUTOMATIONAI_DATA_DIR is server-side and /settings persists nothing -- and
  // the backup filenames are digest-derived rather than recognisable
  // (0038 decision 2, 0043 decision 6). So this names the variable and the
  // subfolder, and promises neither a path nor a filename.
  pane.appendChild(
    textNode(
      "p",
      "applied-note",
      "Every original was copied first, before anything was overwritten, into " +
      "a backups folder named after this job inside the tool's own data " +
      "directory. AUTOMATIONAI_DATA_DIR is the setting that decides where " +
      "that directory is. The copies are stored under generated names rather " +
      "than their original filenames, so look for the job id."
    )
  );

  // The stale index. This is the only place the product ever says it.
  pane.appendChild(
    textNode(
      "p",
      "applied-note",
      "The tool's picture of this project is now out of date, because the " +
      "files on disk no longer match what it read when you ingested them. " +
      "Ingest the project again in section 2 before asking for another " +
      "change to these files. Until you do, applying this same change again " +
      "will be refused -- that is the tool protecting you, not a fault."
    )
  );

  pane.hidden = false;
}

function applyConfirmed() {
  var token = readToken();

  showBox("apply-error", "");

  if (!reviewJobId || !reviewFiles || !reviewFiles.length) {
    hideConfirm();
    showBox(
      "apply-error",
      "There is nothing to apply. Press Compare against my files first."
    );
    return;
  }
  if (!token) {
    hideConfirm();
    showBox(
      "apply-error",
      "Paste your session token in section 1 first. It is the value you set " +
      "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
    );
    return;
  }

  el("apply-go").disabled = true;
  el("apply-run").disabled = true;
  setDiffStatus("Writing the change into your files...");

  postJson(
    GENERATE_APPLY_URL.replace(JOB_ID_PLACEHOLDER, encodeURIComponent(reviewJobId)),
    token,
    applyBody()
  )
    .then(function (result) {
      el("apply-go").disabled = false;
      hideConfirm();

      if (!result.ok || !result.payload) {
        el("apply-run").disabled = false;
        setDiffStatus("Nothing was written.");
        showBox(
          "apply-error",
          refusalMessage(result, "The backend would not apply the change")
        );
        return;
      }

      renderApplied(result.payload);
      setDiffStatus("Applied. Your files have been changed.");

      // 0043 decision 5. Both controls would now refuse: the index went stale
      // the instant the write succeeded, so the pipeline both of them re-run
      // raises StaleLineMapError. Compare's own sentence -- "ask for a
      // smaller change" -- is good advice for the case it was written for and
      // misleading for this one, and a control that can only produce a
      // misleading refusal is worth disabling. The honest explanation is in
      // the report beside them. Both come back when a generation starts.
      el("diff-run").disabled = true;
      el("apply-run").disabled = true;
    })
    .catch(function (error) {
      el("apply-go").disabled = false;
      el("apply-run").disabled = false;
      hideConfirm();
      setDiffStatus("Nothing was written.");
      showBox("apply-error", "Could not reach the backend: " + error.message + ".");
    });
}

// ---------------------------------------------------------------------------

// ---------------------------------------------------------------------------
// The provider panel -- gap 18, record 0090
// ---------------------------------------------------------------------------
//
// Five values, three layers. The environment wins over the saved file, which
// wins over a documented constant, PER VALUE (0090 decision 3). The backend
// resolves all of that; this panel's only job is to send what the user typed
// and render what came back.
//
// Rendering `sources` is a requirement rather than decoration. Without it,
// someone who once set AUTOMATIONAI_LLM_MODEL in Windows changes it here and
// sees nothing happen, with nothing anywhere saying why -- DEF-34's principle
// and the display 0075 decision 4 declined by name. It is also why the panel
// re-renders from the POST's own response instead of assuming the save took
// effect: the response is re-resolved by the backend, so a saved value the
// environment overrides arrives back still overridden.

var PROVIDER_ROWS = [
  { key: "provider", label: "Provider", field: "provider-kind" },
  { key: "model", label: "Model", field: "provider-model" },
  { key: "endpoint", label: "Address", field: "provider-endpoint" },
  { key: "credential_name", label: "Credential name", field: "provider-credential" },
  { key: "context_length", label: "Context length", field: "provider-context" }
];

var PROVIDER_SOURCES = {
  environment: "the machine's environment -- this overrides what you save here",
  saved: "saved in this panel",
  "default": "the tool's own default",
  unset: "not set anywhere"
};

function setProviderStatus(text) {
  var node = el("provider-status");
  if (node) {
    node.textContent = text;
  }
}

function setProviderError(text) {
  var node = el("provider-error");
  if (node) {
    node.textContent = text;
  }
}

// Blank is a real answer -- "leave it alone" -- and is sent as null rather
// than as "", so a field the user cleared stops being saved instead of
// storing an empty string that can never win.
function providerFieldValue(row) {
  var node = el(row.field);
  if (!node) {
    return null;
  }
  var raw = String(node.value).trim();
  if (!raw) {
    return null;
  }
  if (row.key === "context_length") {
    var parsed = parseInt(raw, 10);
    return isNaN(parsed) ? null : parsed;
  }
  return raw;
}

function renderProviderConfig(view) {
  var body = el("provider-effective-body");
  if (!body) {
    return;
  }
  clear(body);

  for (var i = 0; i < PROVIDER_ROWS.length; i++) {
    var row = PROVIDER_ROWS[i];
    var value = view.effective ? view.effective[row.key] : null;
    var source = view.sources ? view.sources[row.key] : "unset";

    var tr = document.createElement("tr");
    tr.appendChild(textNode("td", null, row.label));
    tr.appendChild(
      textNode(
        "td",
        null,
        value === null || value === undefined ? "not set" : String(value)
      )
    );
    tr.appendChild(
      textNode(
        "td",
        "source-" + String(source),
        PROVIDER_SOURCES[source] || String(source)
      )
    );
    body.appendChild(tr);

    // The form shows what is SAVED, not what is in force. Those differ
    // exactly when the environment is overriding, and the table beside it is
    // what explains the difference.
    var field = el(row.field);
    if (field) {
      var saved = view.saved ? view.saved[row.key] : null;
      field.value = saved === null || saved === undefined ? "" : String(saved);
    }
  }
}

function handleProviderResponse(result, doneText) {
  if (result.ok) {
    renderProviderConfig(result.payload || {});
    setProviderError("");
    setProviderStatus(doneText);
    return;
  }
  setProviderStatus("");
  setProviderError(
    sentence(
      envelopeMessage(
        result.payload,
        "The backend refused the request and recorded no further detail"
      )
    )
  );
}

function loadProviderConfig() {
  var token = readToken();
  if (!token) {
    setProviderStatus("Paste your session token in section 1 first.");
    return;
  }
  setProviderStatus("Reading the current settings...");
  fetch(CONFIG_LLM_URL, { headers: authHeaders(token) })
    .then(readBody)
    .then(function (result) {
      handleProviderResponse(result, "These are the settings in force now.");
    })
    .catch(function () {
      setProviderStatus("");
      setProviderError(
        "Could not reach the backend to read the provider settings."
      );
    });
}

function saveProviderConfig() {
  var token = readToken();
  if (!token) {
    setProviderStatus("Paste your session token in section 1 first.");
    return;
  }

  var body = {};
  for (var i = 0; i < PROVIDER_ROWS.length; i++) {
    body[PROVIDER_ROWS[i].key] = providerFieldValue(PROVIDER_ROWS[i]);
  }

  setProviderStatus("Saving...");
  postJson(CONFIG_LLM_URL, token, body)
    .then(function (result) {
      handleProviderResponse(
        result,
        "Saved. The table below is what is in force now -- a row that says " +
          "the environment overrides it was saved but is not being used."
      );
    })
    .catch(function () {
      setProviderStatus("");
      setProviderError("Could not reach the backend to save the settings.");
    });
}

// The two verification settings (P14-F2, record 0111). The provider panel's
// substrate exactly, and no new substrate of its own (0081 decision 7): the
// same fetch, the same authHeaders, the same readBody and postJson, the same
// plain-textContent status and error paragraphs.
//
// The page holds NO copy of either default. Both numbers arrive in the
// response's `effective` half, which is why the response carries three parts
// even though it has only two layers (0111 decision 3): either default spelled
// here would be the same constant in two places with no gate between them.
var VERIFICATION_SETTING_ROWS = [
  {
    key: "verification_timeout_seconds",
    label: "Time limit per requirement",
    field: "verification-timeout"
  },
  { key: "scan_time_ms", label: "Scan time", field: "verification-scan-time" }
];

// Two members, not four: these values have two layers, so neither can come
// from the environment and neither can be unset (0111 decision 2).
var VERIFICATION_SOURCES = {
  saved: "saved in this panel",
  "default": "the tool's own measured value"
};

function setVerificationSettingsStatus(text) {
  var node = el("verification-settings-status");
  if (node) {
    node.textContent = text;
  }
}

function setVerificationSettingsError(text) {
  var node = el("verification-settings-error");
  if (node) {
    node.textContent = text;
  }
}

// Blank is a real answer -- "use the measured value" -- and is sent as null
// rather than as "", so a box the user cleared stops being saved instead of
// storing a value that can never be undone from here.
function verificationFieldValue(row) {
  var node = el(row.field);
  if (!node) {
    return null;
  }
  var raw = String(node.value).trim();
  if (!raw) {
    return null;
  }
  var parsed = parseInt(raw, 10);
  return isNaN(parsed) ? null : parsed;
}

function renderVerificationSettings(view) {
  var body = el("verification-effective-body");
  if (!body) {
    return;
  }
  clear(body);

  for (var i = 0; i < VERIFICATION_SETTING_ROWS.length; i++) {
    var row = VERIFICATION_SETTING_ROWS[i];
    var value = view.effective ? view.effective[row.key] : null;
    var source = view.sources ? view.sources[row.key] : "default";

    var tr = document.createElement("tr");
    tr.appendChild(textNode("td", null, row.label));
    tr.appendChild(
      textNode(
        "td",
        null,
        value === null || value === undefined ? "not set" : String(value)
      )
    );
    tr.appendChild(
      textNode(
        "td",
        "source-" + String(source),
        VERIFICATION_SOURCES[source] || String(source)
      )
    );
    body.appendChild(tr);

    // The boxes show what is SAVED, not what is in force. They differ exactly
    // when nothing is saved, and the table beside them is what says so.
    var field = el(row.field);
    if (field) {
      var saved = view.saved ? view.saved[row.key] : null;
      field.value = saved === null || saved === undefined ? "" : String(saved);
    }
  }
}

function handleVerificationSettingsResponse(result, doneText) {
  if (result.ok) {
    renderVerificationSettings(result.payload || {});
    setVerificationSettingsError("");
    setVerificationSettingsStatus(doneText);
    return;
  }
  setVerificationSettingsStatus("");
  setVerificationSettingsError(
    sentence(
      envelopeMessage(
        result.payload,
        "The backend refused the request and recorded no further detail"
      )
    )
  );
}

function loadVerificationSettings() {
  var token = readToken();
  if (!token) {
    setVerificationSettingsStatus("Paste your session token in section 1 first.");
    return;
  }
  setVerificationSettingsStatus("Reading the current settings...");
  fetch(CONFIG_VERIFICATION_URL, { headers: authHeaders(token) })
    .then(readBody)
    .then(function (result) {
      handleVerificationSettingsResponse(
        result,
        "These are the settings the next check will use."
      );
    })
    .catch(function () {
      setVerificationSettingsStatus("");
      setVerificationSettingsError(
        "Could not reach the backend to read the checking settings."
      );
    });
}

function saveVerificationSettings() {
  var token = readToken();
  if (!token) {
    setVerificationSettingsStatus("Paste your session token in section 1 first.");
    return;
  }

  var body = {};
  for (var i = 0; i < VERIFICATION_SETTING_ROWS.length; i++) {
    body[VERIFICATION_SETTING_ROWS[i].key] = verificationFieldValue(
      VERIFICATION_SETTING_ROWS[i]
    );
  }

  setVerificationSettingsStatus("Saving...");
  postJson(CONFIG_VERIFICATION_URL, token, body)
    .then(function (result) {
      handleVerificationSettingsResponse(
        result,
        "Saved. The next check uses what the table below says -- a row that " +
          "says the tool's own measured value is one you left blank."
      );
    })
    .catch(function () {
      setVerificationSettingsStatus("");
      setVerificationSettingsError(
        "Could not reach the backend to save the checking settings."
      );
    });
}

// ---------------------------------------------------------------------------
// Section 6 -- the simulator setup panel (P16-I, record 0146)
// ---------------------------------------------------------------------------
//
// Two controls over surfaces that already existed and had never once been
// reachable from this page: the Production Safety Interlock's registered
// target list, and the connection pre-flight.
//
// THE LIST IS THE INTERLOCK. require_simulation_target consults it before any
// route may write to a controller, so this is the first write control this
// page has ever put on a safety-critical surface, and 0146 decision 3 is the
// record that permits it. Three properties come from that record rather than
// from this file's judgement:
//
//   1. The list is replaced WHOLE. There is no add-one and no remove-one
//      (0132 decision 1), so removing a target is posting the list without
//      it and an empty list is a valid body meaning "deny everything".
//   2. Save is INERT until a successful read has populated the editor. This
//      is the property that matters most. Because the POST replaces the list
//      whole, the plausible page bug -- render nothing because the read
//      failed, then save what is on screen -- posts an EMPTY list and
//      silently revokes every registered target. sitlRegistered stays null
//      until a read succeeds and postSitlTargets refuses to send while it is.
//   3. Nothing is sent until a second, deliberate act on a control that did
//      not exist a moment before, and that control NAMES what changes by id.
//      The same shape as showConfirm/applyConfirmed and
//      showRequirementsConfirm/approveConfirmed above.
//
// The pre-flight is SYNCHRONOUS -- POST /sitl/preflight answers the report
// itself -- so this block adds no journey descriptor and touches no polling
// machinery, and the four helpers that take a journey are not used here.
// Its status and error paragraphs follow #provider-error's plain-textContent
// idiom instead, which is why they join none of the three boxed-error
// selector lists in the stylesheet.

// AdsTarget.transport is Literal["ads"] and one transport exists (0128
// decision 1's seam). It is written by the page and never typed, because a
// discriminator with one member is not a choice an engineer can make. It is
// NOT a prefill in the sense the port and router-address boxes are: those
// two carry values the engineer accepts or overwrites, and they live in the
// served markup precisely so that this file holds no copy of either number.
var SITL_TRANSPORT = "ads";

// The four steps the pre-flight runs, in the order it runs them, drawn with
// the words an engineer would use rather than the wire's own names. A step
// after a failure is ABSENT from the report, which is why the table is built
// from what came back and not from this map.
var SITL_STEP_LABELS = {
  connect: "Open a connection to the router",
  register: "Get a source address",
  device_info: "Ask the runtime what it is",
  state: "Ask the runtime what state it is in"
};

// The list as the backend last confirmed it -- an array, or NULL when no read
// has succeeded. Null is the whole of property 2 above: it is the difference
// between "the list is empty" and "we do not know what the list is", and the
// two are indistinguishable on screen if the page does not hold them apart.
var sitlRegistered = null;

// The list the confirmation is showing, held between opening the panel and
// pressing Yes. What is sent must be this array and not a re-read of the
// editor, on the same reasoning pendingApproval carries above: re-reading
// would let an edit made while the panel was open be saved without ever
// having been shown.
var pendingSitlTargets = null;

function setSitlStatus(text) {
  var node = el("sitl-status");
  if (node) {
    node.textContent = text;
  }
}

function setSitlError(text) {
  var node = el("sitl-error");
  if (node) {
    node.textContent = text;
  }
}

function setSitlPreflightStatus(text) {
  var node = el("sitl-preflight-status");
  if (node) {
    node.textContent = text;
  }
}

function setSitlPreflightError(text) {
  var node = el("sitl-preflight-error");
  if (node) {
    node.textContent = text;
  }
}

// A value that may be absent. The pre-flight reports null for everything it
// never got as far as asking, and "null" rendered raw would read as an answer.
function sitlValue(value) {
  if (value === null || value === undefined || value === "") {
    return "not reported";
  }
  return String(value);
}

function sitlYesNo(value) {
  return value ? "yes" : "no";
}

// What the engineer typed, verbatim. A cleared box is posted cleared: the
// backend refuses it as a 422 and says which field it was, which is the
// honest outcome. Refilling it here would store a value nobody chose, and a
// value nobody chose is the thing 0132 decision 2 kept off this list.
function sitlText(id) {
  var node = el(id);
  return node ? String(node.value).trim() : "";
}

// AdsTarget.port is a STRICT int (0136 decision 5): a JSON integer only,
// never a numeric string, a float or a boolean, because `true` read as port 1
// is the one coercion no engineer means. So a box holding a whole number is
// sent as a number and anything else -- empty, a word, a decimal point -- is
// sent exactly as it was typed and refused by the backend as a 422. Sending
// null for a cleared box would have been this page inventing a value.
function sitlPort(raw) {
  return /^[0-9]+$/.test(raw) ? Number(raw) : raw;
}

function sitlTargetIds(targets) {
  var ids = [];
  for (var i = 0; i < targets.length; i++) {
    ids.push(String(targets[i].id));
  }
  return ids;
}

// Two entries with the same id are the same entry re-pointed. The address is
// the three parts a deploy actually travels over; `transport` joins them
// because a second one arrives at 5.0.0 and a silently switched transport
// would be exactly the change this confirmation exists to show.
function sitlAddress(target) {
  return [
    String(target.transport),
    String(target.ams_net_id),
    String(target.port),
    String(target.host)
  ].join(" ");
}

function sitlFind(targets, id) {
  for (var i = 0; i < targets.length; i++) {
    if (String(targets[i].id) === id) {
      return targets[i];
    }
  }
  return null;
}

// ---------------------------------------------------------------------------
// Drawing what is registered, and what saving would store
// ---------------------------------------------------------------------------

// Every field of every entry, in DOM text nodes. An id is a string an
// engineer typed and an ams_net_id is a string that came back off disk;
// there is no sanitiser on this page and there must not need to be one.
function renderSitlRegistered(targets) {
  var body = el("sitl-registered-body");
  var table = el("sitl-registered");
  var empty = el("sitl-registered-empty");
  if (!body || !table || !empty) {
    return;
  }

  clear(body);
  for (var i = 0; i < targets.length; i++) {
    var target = targets[i];
    var row = document.createElement("tr");
    row.appendChild(textNode("td", null, String(target.id)));
    row.appendChild(textNode("td", "sitl-transport", String(target.transport)));
    row.appendChild(textNode("td", null, String(target.ams_net_id)));
    row.appendChild(textNode("td", null, String(target.port)));
    row.appendChild(textNode("td", null, String(target.host)));
    body.appendChild(row);
  }

  // An empty allowlist is the ORDINARY state of a fresh install and the
  // fail-closed answer to a bad read, and the backend deliberately does not
  // tell them apart (interlock.py's read_sitl_config). Drawing either as an
  // error would make every first run look broken; the sentence says what the
  // state means instead.
  table.hidden = targets.length === 0;
  empty.hidden = targets.length !== 0;
}

function appendSitlEditorRow(target) {
  var body = el("sitl-editor-body");
  if (!body) {
    return;
  }

  var row = document.createElement("tr");
  // The transport rides the row rather than a cell's text, so reading the
  // editor back does not depend on which column it was drawn in.
  row.setAttribute("data-transport", String(target.transport));

  var fields = ["id", "ams_net_id", "port", "host"];
  for (var i = 0; i < fields.length; i++) {
    var cell = document.createElement("td");
    var input = document.createElement("input");
    input.type = "text";
    input.autocomplete = "off";
    input.spellcheck = false;
    input.value = String(target[fields[i]]);
    cell.appendChild(input);
    row.appendChild(cell);
  }

  row.appendChild(
    textNode("td", "sitl-transport", String(target.transport))
  );

  var last = document.createElement("td");
  var remove = document.createElement("button");
  remove.type = "button";
  remove.className = "secondary";
  remove.textContent = "Remove";
  remove.addEventListener("click", function () {
    row.parentNode.removeChild(row);
    syncSitlEditorEmptiness();
  });
  last.appendChild(remove);
  row.appendChild(last);

  body.appendChild(row);
}

// An editor holding no rows would save an empty list, which denies every
// write. That is the fail-safe direction and it is still a change nobody
// should make by accident, so it is said on screen and again in the
// confirmation.
function syncSitlEditorEmptiness() {
  var body = el("sitl-editor-body");
  var table = el("sitl-editor");
  var empty = el("sitl-editor-empty");
  if (!body || !table || !empty) {
    return;
  }
  var rows = body.getElementsByTagName("tr").length;
  table.hidden = rows === 0;
  empty.hidden = rows !== 0;
}

function renderSitlEditor(targets) {
  var body = el("sitl-editor-body");
  if (!body) {
    return;
  }
  clear(body);
  for (var i = 0; i < targets.length; i++) {
    appendSitlEditorRow(targets[i]);
  }
  syncSitlEditorEmptiness();
}

// The picker offers what the backend confirmed, never what the editor holds:
// a row typed in but not yet saved is not on the allowlist, and the guard
// would refuse it.
// Both pickers over the registered list, filled from the SAME read.
//
// The connection test and the deploy each get their own <select> rather than
// sharing one, because they are two steps and an engineer may well test one
// target and deploy to another. What they must NOT have is two ideas of what
// is registered: a second read for the deploy could disagree with the first,
// and the panel would then be offering a target the list above does not show.
// So one read fills both, and a picker whose element the page does not serve
// is skipped rather than throwing.
function renderSitlTargetPicker(targets) {
  var ids = ["sitl-target", "sitl-deploy-target", "sitl-run-target"];
  for (var p = 0; p < ids.length; p++) {
    fillSitlTargetPicker(el(ids[p]), targets);
  }
}

function fillSitlTargetPicker(picker, targets) {
  if (!picker) {
    return;
  }
  var chosen = picker.value;
  clear(picker);
  for (var i = 0; i < targets.length; i++) {
    var option = document.createElement("option");
    option.value = String(targets[i].id);
    option.textContent = String(targets[i].id);
    picker.appendChild(option);
  }
  if (chosen) {
    picker.value = chosen;
  }
}

// The body the editor would send, built from WHAT IS ON SCREEN. A row the
// engineer deleted is simply absent from it; nothing is flagged, because the
// POST replaces the list whole and absence IS the removal.
function readSitlEditor() {
  var body = el("sitl-editor-body");
  var targets = [];
  if (!body) {
    return targets;
  }

  var rows = body.getElementsByTagName("tr");
  for (var i = 0; i < rows.length; i++) {
    var inputs = rows[i].getElementsByTagName("input");
    if (inputs.length < 4) {
      continue;
    }
    targets.push({
      transport: rows[i].getAttribute("data-transport") || SITL_TRANSPORT,
      id: String(inputs[0].value).trim(),
      ams_net_id: String(inputs[1].value).trim(),
      port: sitlPort(String(inputs[2].value).trim()),
      host: String(inputs[3].value).trim()
    });
  }
  return targets;
}

// ---------------------------------------------------------------------------
// Reading the list, and the one place that sends
// ---------------------------------------------------------------------------

function renderSitlConfig(view) {
  var targets = view && view.targets ? view.targets : [];
  sitlRegistered = targets;
  renderSitlRegistered(targets);
  renderSitlEditor(targets);
  renderSitlTargetPicker(targets);
  var save = el("sitl-save");
  if (save) {
    save.disabled = false;
  }
}

// A read that failed, was refused, or never ran leaves the page not knowing
// what the allowlist holds. Save goes back to inert and STAYS there until a
// read succeeds -- 0146 decision 3's second half, and the reason
// sitlRegistered is set to null here rather than to an empty array.
function forgetSitlConfig() {
  sitlRegistered = null;
  var save = el("sitl-save");
  if (save) {
    save.disabled = true;
  }
}

function sitlTokenMissing() {
  setSitlStatus("Not loaded.");
  setSitlError(
    "Paste your session token in section 1 first. It is the value you set " +
    "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
  );
}

function loadSitlTargets() {
  var token = readToken();
  if (!token) {
    forgetSitlConfig();
    sitlTokenMissing();
    return;
  }

  setSitlError("");
  setSitlStatus("Reading the registered targets...");

  fetch(CONFIG_SITL_URL, { headers: authHeaders(token) })
    .then(readBody)
    .then(function (result) {
      if (result.ok && result.payload) {
        renderSitlConfig(result.payload);
        setSitlStatus(
          "This is what the tool may write to now. Editing below changes " +
          "nothing until you save."
        );
        return;
      }
      forgetSitlConfig();
      setSitlStatus("Not loaded.");
      setSitlError(
        refusalMessage(result, "The backend refused to read the registered targets")
      );
    })
    .catch(function () {
      forgetSitlConfig();
      setSitlStatus("Not loaded.");
      setSitlError(
        "Could not reach the backend to read the registered targets. " +
        "Nothing has been changed."
      );
    });
}

// THE ONE PLACE THAT SENDS, and the guard that makes Save inert lives here
// rather than only on the button's disabled attribute. A disabled attribute
// is a display property: it can be cleared from a console, and a later
// refactor that re-enables the button early would silently re-open exactly
// the hole 0146 decision 3 closed. The check is on sitlRegistered, which is
// null until a read has succeeded.
function postSitlTargets(targets) {
  if (sitlRegistered === null) {
    setSitlStatus("Not saved.");
    setSitlError(
      "Nothing has been sent. The registered list has not been read yet, so " +
      "the tool cannot tell an empty list from a list it failed to read -- " +
      "and saving would replace whatever is registered with what is on " +
      "screen. Press Read the registered targets first."
    );
    return;
  }

  var token = readToken();
  if (!token) {
    sitlTokenMissing();
    return;
  }

  rememberToken(token);
  setSitlError("");
  setSitlStatus("Saving the list...");

  postJson(CONFIG_SITL_URL, token, { targets: targets })
    .then(function (result) {
      if (result.ok && result.payload) {
        // Re-rendered from what the backend answered with, never from what
        // was sent: that response is re-read from the file, so it is what
        // the guard will consult on the next write.
        renderSitlConfig(result.payload);
        setSitlStatus("Saved. This is what the tool may write to now.");
        return;
      }
      // The editor is deliberately NOT re-rendered here. A refused save must
      // leave the engineer's typing on screen to correct; wiping it would
      // lose the work and, worse, leave a shorter list on screen than the
      // one that was refused.
      setSitlStatus("Not saved. The registered list is unchanged.");
      setSitlError(refusalMessage(result, "The backend refused the list"));
    })
    .catch(function () {
      setSitlStatus("Not saved. The registered list is unchanged.");
      setSitlError("Could not reach the backend to save the registered targets.");
    });
}

// ---------------------------------------------------------------------------
// The second deliberate act
// ---------------------------------------------------------------------------

function hideSitlConfirm() {
  var panel = el("sitl-confirm");
  if (panel) {
    panel.hidden = true;
  }
  pendingSitlTargets = null;
}

function appendSitlChanges(listId, lines) {
  var list = el(listId);
  if (!list) {
    return;
  }
  clear(list);
  if (!lines.length) {
    list.appendChild(textNode("li", null, "nothing"));
    return;
  }
  for (var i = 0; i < lines.length; i++) {
    list.appendChild(textNode("li", null, lines[i]));
  }
}

// Names what changes BY ID, against the list the backend last confirmed.
//
// The third list -- entries whose id stays and whose address moves -- is not
// named by 0146 decision 3, which fixes added and removed. It is added here
// under master plan 6.4 as a strict addition to a floor that record set: an
// entry re-pointed from a simulator to a plant PLC is neither an addition nor
// a removal, and is precisely the direction 0132 names as the dangerous one.
// It weakens nothing, adds no contract and is reversible; the pin is
// test_ui_sitl.py's confirmed_save selection, which asserts all three lists.
function showSitlConfirm() {
  setSitlError("");

  if (sitlRegistered === null) {
    setSitlStatus("Not saved.");
    setSitlError(
      "Nothing has been sent. The registered list has not been read yet, so " +
      "there is nothing to compare what is on screen against. Press Read " +
      "the registered targets first."
    );
    return;
  }

  var wanted = readSitlEditor();
  var after = sitlTargetIds(wanted);
  var added = [];
  var removed = [];
  var changed = [];
  var i;

  for (i = 0; i < wanted.length; i++) {
    var was = sitlFind(sitlRegistered, String(wanted[i].id));
    if (!was) {
      added.push(String(wanted[i].id) + " -- " + sitlAddress(wanted[i]));
    } else if (sitlAddress(was) !== sitlAddress(wanted[i])) {
      changed.push(
        String(wanted[i].id) + " -- was " + sitlAddress(was) +
        ", would become " + sitlAddress(wanted[i])
      );
    }
  }
  for (i = 0; i < sitlRegistered.length; i++) {
    var wasId = String(sitlRegistered[i].id);
    if (after.indexOf(wasId) === -1) {
      removed.push(wasId + " -- " + sitlAddress(sitlRegistered[i]));
    }
  }

  appendSitlChanges("sitl-confirm-added", added);
  appendSitlChanges("sitl-confirm-removed", removed);
  appendSitlChanges("sitl-confirm-changed", changed);

  pendingSitlTargets = wanted;
  var panel = el("sitl-confirm");
  if (panel) {
    panel.hidden = false;
  }
  setSitlStatus(
    wanted.length
      ? "Read what is changing below, then confirm."
      : "This would leave nothing registered, so the tool would write to " +
        "nothing. Read what is changing below, then confirm."
  );
}

function sitlSaveConfirmed() {
  var targets = pendingSitlTargets;
  hideSitlConfirm();
  if (!targets) {
    return;
  }
  postSitlTargets(targets);
}

function addSitlTarget() {
  // Verbatim, and not validated here. What the engineer typed is what is
  // posted and what the backend judges; a page that quietly corrected a
  // field would be storing a value nobody chose.
  appendSitlEditorRow({
    transport: SITL_TRANSPORT,
    id: sitlText("sitl-new-id"),
    ams_net_id: sitlText("sitl-new-ams"),
    port: sitlText("sitl-new-port"),
    host: sitlText("sitl-new-host")
  });
  syncSitlEditorEmptiness();

  // The name and the Net ID are cleared because they name one target and the
  // next one is different. The port and the router address are LEFT AS TYPED
  // -- restoring them would need a copy of the prefilled values in this
  // file, and they live in the served markup so that no such copy exists.
  var name = el("sitl-new-id");
  var ams = el("sitl-new-ams");
  if (name) {
    name.value = "";
  }
  if (ams) {
    ams.value = "";
  }

  // A confirmation opened before this row was added would send a list that no
  // longer matches what is on screen. Same rule the three requirements
  // writers follow.
  hideSitlConfirm();
  setSitlError("");
  setSitlStatus(
    "Added to the list below. Nothing is written until you press Save."
  );
}

// ---------------------------------------------------------------------------
// THE REGISTERED TELEMETRY-LOG FOLDERS (P16-I4, records 0152 decision 5 and
// 0155 decision 3)
// ---------------------------------------------------------------------------
//
// SAFETY-CRITICAL: this is a write control on a PATH GUARD, which is one of the
// surfaces run-block section 5 names. The list it edits is what
// resolve_replay_log consults before a single byte of a log is read, and the
// guard is default-deny -- nothing registered means no import can happen at all.
//
// It is the interlock target editor one allowlist over (0152 decision 5), and it
// carries the SAME TWO PROPERTIES for the same two reasons:
//
//   - THE LIST IS EDITED WHOLE. POST /config/replay replaces it whole, so there
//     is no add-one and no remove-one, and removing a folder is saving the list
//     without it. A one-folder Add was offered at the gate and declined because
//     it would fake a shape the contract does not have.
//   - SAVE IS INERT UNTIL A SUCCESSFUL READ HAS POPULATED THE EDITOR. This is
//     the safety half. Because the post replaces the list whole, the plausible
//     page bug is specific and it fails in the destructive direction: render
//     nothing because the read failed, then save what is on screen, and the page
//     posts an empty list and SILENTLY UN-REGISTERS EVERY FOLDER. That is a
//     person's deliberate list destroyed by a page. The guard lives INSIDE
//     postSitlRoots and not only on the button's disabled attribute, for the
//     reason postSitlTargets gives about itself: a disabled attribute is a
//     display property and can be cleared from a console.
//
// A ROOT IS A BARE STRING, so this editor has an added list and a removed list
// and NO changed list -- a root cannot be re-pointed, only added or removed.
// That is the one shape difference from showSitlConfirm above.
//
// It is served in its OWN collapsed panel beside the interlock's, not inside it,
// and its elements are named sitl-roots-* rather than sitl-replay-* (0155
// decision 3). The naming is not cosmetic: test_ui_sitl.py derives the setup
// panel's element set by EXCLUDING the journey prefixes, so a folder editor
// sharing the import journey's prefix would have been excluded from a pin whose
// whole subject is that this panel's elements belong to no journey -- leaving it
// green while covering less than it did before.

// What the backend last confirmed is registered, or NULL when no read has
// succeeded. Null and [] are different states and the difference is the whole
// safety property: [] means "nothing is registered" and null means "this page
// does not know", and only the first may be saved.
var sitlRootsRegistered = null;

// The list pressing Yes will send, held from the moment the confirmation is
// drawn. What is sent must be this array and never a re-read of the editor: a
// re-read would let an edit made while the panel was open be saved without ever
// having been shown.
var pendingSitlRoots = null;

function setSitlRootsStatus(text) {
  var node = el("sitl-roots-status");
  if (node) {
    node.textContent = text;
  }
}

function setSitlRootsError(text) {
  var node = el("sitl-roots-error");
  if (node) {
    node.textContent = text;
  }
}

// Every folder in a DOM text node. A root is a string an engineer typed and
// that came back off disk; there is no sanitiser on this page and there must
// not need to be one (0043).
function renderSitlRootsRegistered(roots) {
  var body = el("sitl-roots-registered-body");
  var table = el("sitl-roots-registered");
  var empty = el("sitl-roots-registered-empty");
  if (!body || !table || !empty) {
    return;
  }

  clear(body);
  for (var i = 0; i < roots.length; i++) {
    var row = document.createElement("tr");
    row.appendChild(textNode("td", null, String(roots[i])));
    body.appendChild(row);
  }

  // An empty list is the ORDINARY state of a fresh install and is also the
  // fail-closed answer to a file that could not be read -- read_replay_config
  // deliberately does not tell them apart. Drawing either as an error would
  // make every first run look broken, so the sentence beside it says what the
  // state means instead (0143's rule).
  table.hidden = roots.length === 0;
  empty.hidden = roots.length !== 0;
}

// An editor holding no rows would save an empty list, which denies every
// import. That is the fail-safe direction and it is still a change nobody
// should make by accident, so it is said on screen and again in the
// confirmation.
function syncSitlRootsEditorEmptiness() {
  var body = el("sitl-roots-editor-body");
  var table = el("sitl-roots-editor");
  var empty = el("sitl-roots-editor-empty");
  if (!body || !table || !empty) {
    return;
  }
  var rows = body.getElementsByTagName("tr").length;
  table.hidden = rows === 0;
  empty.hidden = rows !== 0;
}

function appendSitlRootRow(root) {
  var body = el("sitl-roots-editor-body");
  if (!body) {
    return;
  }

  var row = document.createElement("tr");

  var cell = document.createElement("td");
  var input = document.createElement("input");
  input.type = "text";
  input.autocomplete = "off";
  input.spellcheck = false;
  input.value = String(root);
  cell.appendChild(input);
  row.appendChild(cell);

  var last = document.createElement("td");
  var remove = document.createElement("button");
  remove.type = "button";
  remove.className = "secondary";
  remove.textContent = "Remove";
  remove.addEventListener("click", function () {
    row.parentNode.removeChild(row);
    syncSitlRootsEditorEmptiness();
  });
  last.appendChild(remove);
  row.appendChild(last);

  body.appendChild(row);
}

function renderSitlRootsEditor(roots) {
  var body = el("sitl-roots-editor-body");
  if (!body) {
    return;
  }
  clear(body);
  for (var i = 0; i < roots.length; i++) {
    appendSitlRootRow(roots[i]);
  }
  syncSitlRootsEditorEmptiness();
}

// The read-only copy that renders BESIDE the typed path box in the import
// panel, from the SAME read (0152 decision 6). The engineer should not have to
// remember the exact spelling of a folder they registered, and a browser cannot
// produce an absolute path for them -- so the page SHOWS what is allowed and
// lets them copy from it. It does not gate: nothing here is compared against
// what is typed, and resolve_replay_log stays the only thing that decides.
function renderSitlReplayRoots(roots) {
  var list = el("sitl-replay-roots");
  if (!list) {
    return;
  }
  clear(list);
  if (!roots.length) {
    list.appendChild(
      textNode(
        "li",
        "placeholder",
        "No folder is registered yet, so no log can be imported."
      )
    );
    return;
  }
  for (var i = 0; i < roots.length; i++) {
    list.appendChild(textNode("li", null, String(roots[i])));
  }
}

// The body the editor would send, built from WHAT IS ON SCREEN. A row the
// engineer deleted is simply absent from it; nothing is flagged, because the
// POST replaces the list whole and absence IS the removal.
//
// Verbatim and not validated here. What was typed is what is posted and what
// the backend judges. Registering a folder IS the decision (0149 decision 1),
// and a page that quietly corrected a path would be registering a folder
// nobody chose.
function readSitlRootsEditor() {
  var body = el("sitl-roots-editor-body");
  var roots = [];
  if (!body) {
    return roots;
  }

  var rows = body.getElementsByTagName("tr");
  for (var i = 0; i < rows.length; i++) {
    var inputs = rows[i].getElementsByTagName("input");
    if (!inputs.length) {
      continue;
    }
    roots.push(String(inputs[0].value).trim());
  }
  return roots;
}

function renderSitlRootsConfig(view) {
  var roots = view && view.roots ? view.roots : [];
  sitlRootsRegistered = roots;
  renderSitlRootsRegistered(roots);
  renderSitlRootsEditor(roots);
  renderSitlReplayRoots(roots);
  var save = el("sitl-roots-save");
  if (save) {
    save.disabled = false;
  }
}

// A read that failed, was refused, or never ran leaves the page not knowing
// what the allowlist holds. Save goes back to inert and STAYS there until a
// read succeeds -- 0152 decision 5's second half, and the reason
// sitlRootsRegistered is set to null here rather than to an empty array.
function forgetSitlRootsConfig() {
  sitlRootsRegistered = null;
  var save = el("sitl-roots-save");
  if (save) {
    save.disabled = true;
  }
}

function sitlRootsTokenMissing() {
  setSitlRootsStatus("Not loaded.");
  setSitlRootsError(
    "Paste your session token in section 1 first. It is the value you set " +
    "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
  );
}

function loadSitlRoots() {
  var token = readToken();
  if (!token) {
    forgetSitlRootsConfig();
    sitlRootsTokenMissing();
    return;
  }

  setSitlRootsError("");
  setSitlRootsStatus("Reading the registered folders...");

  fetch(CONFIG_REPLAY_URL, { headers: authHeaders(token) })
    .then(readBody)
    .then(function (result) {
      if (result.ok && result.payload) {
        renderSitlRootsConfig(result.payload);
        setSitlRootsStatus(
          "These are the folders a log may be imported from now. Editing " +
          "below changes nothing until you save."
        );
        return;
      }
      forgetSitlRootsConfig();
      setSitlRootsStatus("Not loaded.");
      setSitlRootsError(
        refusalMessage(result, "The backend refused to read the registered folders")
      );
    })
    .catch(function () {
      forgetSitlRootsConfig();
      setSitlRootsStatus("Not loaded.");
      setSitlRootsError(
        "Could not reach the backend to read the registered folders. " +
        "Nothing has been changed."
      );
    });
}

// THE ONE PLACE THAT SENDS, and the guard that makes Save inert lives HERE
// rather than only on the button's disabled attribute. A disabled attribute is
// a display property: it can be cleared from a console, and a later refactor
// that re-enabled the button early would silently re-open exactly the hole
// 0152 decision 5 closed. The check is on sitlRootsRegistered, which is null
// until a read has succeeded.
function postSitlRoots(roots) {
  if (sitlRootsRegistered === null) {
    setSitlRootsStatus("Not saved.");
    setSitlRootsError(
      "Nothing has been sent. The registered list has not been read yet, so " +
      "the tool cannot tell an empty list from a list it failed to read -- " +
      "and saving would replace whatever is registered with what is on " +
      "screen. Press Read the registered folders first."
    );
    return;
  }

  var token = readToken();
  if (!token) {
    sitlRootsTokenMissing();
    return;
  }

  rememberToken(token);
  setSitlRootsError("");
  setSitlRootsStatus("Saving the list...");

  postJson(CONFIG_REPLAY_URL, token, { roots: roots })
    .then(function (result) {
      if (result.ok && result.payload) {
        // Re-rendered from what the backend answered with, never from what was
        // sent: that response is re-read from the file, so it is what the
        // guard will consult on the next import.
        renderSitlRootsConfig(result.payload);
        setSitlRootsStatus("Saved. A log may be imported from these folders now.");
        return;
      }
      // The editor is deliberately NOT re-rendered here. A refused save must
      // leave the engineer's typing on screen to correct; wiping it would lose
      // the work and, worse, leave a shorter list on screen than the one that
      // was refused.
      setSitlRootsStatus("Not saved. The registered list is unchanged.");
      setSitlRootsError(refusalMessage(result, "The backend refused the list"));
    })
    .catch(function () {
      setSitlRootsStatus("Not saved. The registered list is unchanged.");
      setSitlRootsError("Could not reach the backend to save the registered folders.");
    });
}

function hideSitlRootsConfirm() {
  var panel = el("sitl-roots-confirm");
  if (panel) {
    panel.hidden = true;
  }
  pendingSitlRoots = null;
}

// Names what changes, against the list the backend last confirmed. Two lists
// and not three: a root is a bare string, so it can be added or removed and
// there is no third state in which it stays and moves.
function showSitlRootsConfirm() {
  setSitlRootsError("");

  if (sitlRootsRegistered === null) {
    setSitlRootsStatus("Not saved.");
    setSitlRootsError(
      "Nothing has been sent. The registered list has not been read yet, so " +
      "there is nothing to compare what is on screen against. Press Read the " +
      "registered folders first."
    );
    return;
  }

  var wanted = readSitlRootsEditor();
  var added = [];
  var removed = [];
  var i;

  for (i = 0; i < wanted.length; i++) {
    if (sitlRootsRegistered.indexOf(wanted[i]) === -1) {
      added.push(String(wanted[i]));
    }
  }
  for (i = 0; i < sitlRootsRegistered.length; i++) {
    if (wanted.indexOf(String(sitlRootsRegistered[i])) === -1) {
      removed.push(String(sitlRootsRegistered[i]));
    }
  }

  appendSitlChanges("sitl-roots-confirm-added", added);
  appendSitlChanges("sitl-roots-confirm-removed", removed);

  pendingSitlRoots = wanted;
  var panel = el("sitl-roots-confirm");
  if (panel) {
    panel.hidden = false;
  }
  setSitlRootsStatus(
    wanted.length
      ? "Read what is changing below, then confirm."
      : "This would leave no folder registered, so no log could be imported " +
        "at all. Read what is changing below, then confirm."
  );
}

function sitlRootsSaveConfirmed() {
  var roots = pendingSitlRoots;
  hideSitlRootsConfirm();
  if (!roots) {
    return;
  }
  postSitlRoots(roots);
}

function addSitlRoot() {
  appendSitlRootRow(sitlText("sitl-roots-new"));
  syncSitlRootsEditorEmptiness();

  var box = el("sitl-roots-new");
  if (box) {
    box.value = "";
  }

  // A confirmation opened before this row was added would send a list that no
  // longer matches what is on screen. The same rule the interlock editor and
  // the three requirements writers follow.
  hideSitlRootsConfirm();
  setSitlRootsError("");
  setSitlRootsStatus(
    "Added to the list below. Nothing is registered until you press Save."
  );
}

// ---------------------------------------------------------------------------
// The connection test
// ---------------------------------------------------------------------------

function appendSitlReportRow(body, label, value) {
  var row = document.createElement("tr");
  row.appendChild(textNode("th", null, label));
  row.appendChild(textNode("td", null, value));
  body.appendChild(row);
}

// Every field of SitlPreflightReport, drawn as a REPORT whatever it says.
//
// The trap this exists to avoid: POST /sitl/preflight answers 200 whatever it
// met -- a target that could not be reached is the report's content, not a
// refusal of the request (routes/sitl.py:717). A panel that routed a
// `reachable: false` report into the error box would hide the one thing the
// engineer needs, which is WHICH of the four steps failed and what static
// route to add. reachable, ok and guidance are fields.
function renderSitlReport(report) {
  var box = el("sitl-report");
  if (!box) {
    return;
  }
  clear(box);

  var verdict;
  if (report.ok) {
    verdict = "This target answered and its runtime is running.";
  } else if (report.reachable) {
    verdict = "This target answered, but its runtime is not running.";
  } else {
    verdict = "This target did not answer.";
  }
  box.appendChild(
    textNode(
      "p",
      "sitl-verdict " + (report.ok ? "sitl-verdict-ok" : "sitl-verdict-bad"),
      verdict +
        " Reachable: " + sitlYesNo(report.reachable) +
        ". Ready to use: " + sitlYesNo(report.ok) + "."
    )
  );

  // Empty exactly when there was nothing to say (preflight.py's `guidance`
  // is one sentence about the failure met, or empty when ok), so an empty
  // box is never drawn.
  if (report.guidance) {
    box.appendChild(textNode("p", "sitl-guidance", sentence(report.guidance)));
  }

  var facts = document.createElement("table");
  facts.className = "sitl-report-table";
  var factsBody = document.createElement("tbody");
  facts.appendChild(factsBody);
  appendSitlReportRow(factsBody, "Target", sitlValue(report.target_id));
  appendSitlReportRow(factsBody, "AMS Net ID", sitlValue(report.ams_net_id));
  appendSitlReportRow(factsBody, "ADS port", sitlValue(report.port));
  appendSitlReportRow(factsBody, "Router address", sitlValue(report.host));
  appendSitlReportRow(factsBody, "Router TCP port", sitlValue(report.tcp_port));
  appendSitlReportRow(
    factsBody, "This machine's AMS Net ID", sitlValue(report.source_ams_net_id)
  );
  appendSitlReportRow(
    factsBody, "This machine's ADS port", sitlValue(report.source_port)
  );
  appendSitlReportRow(factsBody, "Device", sitlValue(report.device_name));
  appendSitlReportRow(factsBody, "Version", sitlValue(report.device_version));
  appendSitlReportRow(
    factsBody,
    "Runtime state",
    sitlValue(report.ads_state_name) + " (" + sitlValue(report.ads_state) + ")"
  );
  box.appendChild(facts);

  // Built from what came back, never from SITL_STEP_LABELS: a step after a
  // failure is ABSENT from the report, and drawing a row for it would invent
  // an outcome for something that never ran.
  var steps = report.steps || [];
  var table = document.createElement("table");
  table.className = "sitl-steps";
  var head = document.createElement("thead");
  var headRow = document.createElement("tr");
  headRow.appendChild(textNode("th", null, "Step"));
  headRow.appendChild(textNode("th", null, "Result"));
  headRow.appendChild(textNode("th", null, "What happened"));
  head.appendChild(headRow);
  table.appendChild(head);

  var stepsBody = document.createElement("tbody");
  for (var i = 0; i < steps.length; i++) {
    var step = steps[i];
    var name = String(step.name);
    var row = document.createElement("tr");
    row.appendChild(
      textNode("td", null, SITL_STEP_LABELS[name] || name)
    );
    row.appendChild(
      textNode("td", "sitl-step-" + String(step.status), String(step.status))
    );
    row.appendChild(textNode("td", null, sitlValue(step.detail)));
    stepsBody.appendChild(row);
  }
  table.appendChild(stepsBody);
  box.appendChild(table);
}

function startSitlPreflight() {
  var picker = el("sitl-target");
  var targetId = picker ? String(picker.value) : "";

  setSitlPreflightError("");

  if (!targetId) {
    setSitlPreflightStatus("Not tested.");
    setSitlPreflightError(
      "No registered target has been read yet, so there is nothing to test. " +
      "Press Read the registered targets first."
    );
    return;
  }

  var token = readToken();
  if (!token) {
    setSitlPreflightStatus("Not tested.");
    setSitlPreflightError(
      "Paste your session token in section 1 first. It is the value you set " +
      "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
    );
    return;
  }

  rememberToken(token);
  var test = el("sitl-test");
  if (test) {
    test.disabled = true;
  }
  setSitlPreflightStatus("Trying to reach the target...");

  postJson(SITL_PREFLIGHT_URL, token, { target_id: targetId })
    .then(function (result) {
      if (test) {
        test.disabled = false;
      }
      // A 200 IS the report, whatever it says. Only the interlock guard's two
      // refusals reach the error box, and both have a sentence in ERROR_HELP.
      if (result.ok && result.payload) {
        renderSitlReport(result.payload);
        setSitlPreflightStatus("The target was asked. The report is below.");
        return;
      }
      setSitlPreflightStatus("Not tested.");
      setSitlPreflightError(
        refusalMessage(result, "The backend refused the connection test")
      );
    })
    .catch(function () {
      if (test) {
        test.disabled = false;
      }
      setSitlPreflightStatus("Not tested.");
      setSitlPreflightError(
        "Could not reach the backend to run the connection test."
      );
    });
}

// ---------------------------------------------------------------------------
// THE DEPLOY CONTROL -- P16-I2, record 0151
// ---------------------------------------------------------------------------
//
// The sixth journey, and the page's first control over a job measured in
// minutes. What it draws is the deploy record, and WHEN it draws it is the
// whole point: GET /sitl/deploy/{job_id}/result answers from the end of
// staging onward (0138 decision 6), so the checklist describing the action
// the job is waiting for is on screen during the wait rather than after it.
//
// Three pieces of state, all of them about the job being followed right now.
// None is remembered across a page load, and nothing on this page is.

// Whether the record has already been fetched for the job being followed. The
// hook runs on EVERY tick, and a fifteen-minute watch at this page's backoff
// is a lot of ticks; without this flag the panel would re-ask for a record
// that does not change until the job ends.
var sitlDeployRecordFetched = false;

// Whether Stop has been pressed for the job being followed. The page holds
// this itself because the row cannot tell it: cancelling a RUNNING job sets a
// flag the handler reads at its next checkpoint, and until then the row
// truthfully still says `running` (0151 decision 3). Adding `cancel_requested`
// to the job envelope so the page could read it instead was put at that gate
// and declined.
var sitlDeployStopping = false;

// The job Stop would stop, or null when nothing is running. Set when the
// deploy is accepted and cleared the moment a tick reports a terminal state,
// which is what keeps the Cancel button off the page when there is nothing to
// cancel.
var sitlDeployJobId = null;

// Said in the page's own words, not the backend's. There is no row state that
// means "stopping" and there deliberately is not one.
var SITL_DEPLOY_STOPPING_TEXT =
  "Stopping... the deploy stops at its next check, in about two seconds.";

function showSitlDeployCancel(on) {
  var button = el("sitl-deploy-cancel");
  if (!button) {
    return;
  }
  button.hidden = !on;
  // A tick must not undo the press (P16M7-07). cancelSitlDeploy disables the
  // button and sets sitlDeployStopping; re-enabling here offered a second
  // press of a Stop already in flight, so the control misstated its own state
  // for the whole window between the press and the next checkpoint. The
  // cancel's refusal arm is what restores it, and it clears the flag first.
  if (on && !sitlDeployStopping) {
    button.disabled = false;
  }
}

// Every tick of the deploy job, terminal ones included. Called through
// DEPLOY_JOB.onProgress, which pollJob invokes at renderJob's call site.
//
// It does three things and each is a property this block is pinned on:
// it retires the Cancel button the moment the job stops; it keeps saying
// STOPPING while a cancel is in flight, rather than reporting `cancelled`
// from the answer to its own request (that is DEF-66 moved to the page, and
// 0151 decision 3 refuses it); and it fetches the record ONCE, at the first
// tick reporting staging complete.
// The stop reset, in ONE place (P16R-I). The tick's terminal branch and
// DEPLOY_JOB.onStopped -- which pollJob runs on every exit -- both call it, so
// there is no second copy to drift.
function stopSitlDeployControls() {
  sitlDeployJobId = null;
  sitlDeployStopping = false;
  showSitlDeployCancel(false);
}

function sitlDeployTick(job) {
  if (TERMINAL_STATES.indexOf(job.state) !== -1) {
    stopSitlDeployControls();
    return;
  }

  showSitlDeployCancel(true);

  if (sitlDeployStopping) {
    setStatus(DEPLOY_JOB, SITL_DEPLOY_STOPPING_TEXT);
  }

  // The record exists from the moment staging finishes and not before. Asking
  // earlier answers 404 ERR_SITL_DEPLOY_RESULT_NOT_READY, which is an ordinary
  // state and not an error to show the engineer.
  if (
    !sitlDeployRecordFetched &&
    Number(job.progress) >= SITL_DEPLOY_STAGED_PROGRESS
  ) {
    sitlDeployRecordFetched = true;
    readSitlDeployRecord(job.id, null);
  }
}

// The two per-job addresses this control uses, built the way every other
// per-job address on this page is: substitute into the declared template, and
// encode the id. The id came from the backend and is a `job-` plus eight hex
// characters, but encoding it is what makes that a fact about today's ids
// rather than a thing this page depends on.
function sitlDeployResultUrl(jobId) {
  return SITL_DEPLOY_RESULT_URL.replace(
    "{job_id}", encodeURIComponent(jobId)
  );
}

function jobCancelUrl(jobId) {
  return JOB_CANCEL_URL.replace("{job_id}", encodeURIComponent(jobId));
}

// Read the record and draw it. `doneText` is a status line to write on
// success, or null to leave the status line alone -- which is what the
// mid-flight fetch wants, because the job's own phase sentence is the more
// useful thing to be reading while the watch runs.
//
// THE THREE 404s ARE TOLD APART BY CODE AND NOT BY STATUS (0032 decision 1,
// and P16M7-02). This address answers 404 for three distinguishable things --
// no such deploy job, no record written yet, and a record on disk that cannot
// be read -- and `if (result.status === 404) { return; }` swallowed all three
// in silence: a succeeded deploy whose record was broken drew no record, wrote
// no sentence, and never got its "Deployed" line. The cases reader and the
// replay reader already separate their own 404s by code, and this is their
// shape rather than a new one.
//
// The old comment here said a refusal NEVER touches the error box, which the
// code below it already contradicted for every non-404. What is true is
// narrower and is what the split now says: the two 404s that are STATES stay
// out of the box, and a record that cannot be read is a real failure and goes
// in it.
function readSitlDeployRecord(jobId, doneText) {
  var token = readToken();
  if (!token) {
    return;
  }
  fetch(sitlDeployResultUrl(jobId), { headers: authHeaders(token) })
    .then(readBody)
    .then(function (result) {
      if (result.ok && result.payload) {
        renderSitlDeployRecord(result.payload);
        if (doneText) {
          setStatus(DEPLOY_JOB, doneText);
        }
        return;
      }
      var code = result.payload ? result.payload.code : "";

      // The record exists only from the end of staging onward, so NOT_READY is
      // the ordinary state for the mid-flight read and that read says nothing
      // at all. Once the deploy is over -- doneText set -- the same code means
      // the record never arrived, which is worth a sentence.
      if (code === "ERR_SITL_DEPLOY_RESULT_NOT_READY") {
        if (doneText) {
          setStatus(
            DEPLOY_JOB,
            "Deployed, but no record has been written for it yet. Deploy " +
            "again to read one."
          );
        }
        return;
      }

      // The row is gone: a state rather than a failure, so it stays out of the
      // error box, exactly as the replay reader treats its own.
      if (code === "ERR_SITL_DEPLOY_JOB_NOT_FOUND") {
        setStatus(
          DEPLOY_JOB,
          "This deploy is no longer on record, so there is nothing to read. " +
          "Deploy again."
        );
        return;
      }

      // Everything else, the unreadable record among them, is a real failure
      // and belongs in the box.
      setStatus(DEPLOY_JOB, "The deploy record could not be read.");
      setJobError(
        DEPLOY_JOB,
        refusalMessage(result, "The backend would not report on this deploy")
      );
    })
    .catch(function () {
      setJobError(
        DEPLOY_JOB, "Could not reach the backend to read the deploy record."
      );
    });
}

function appendSitlDeployFact(body, label, value) {
  var row = document.createElement("tr");
  row.appendChild(textNode("th", null, label));
  row.appendChild(textNode("td", null, value));
  body.appendChild(row);
}

// A heading plus either a list of names or a plain sentence saying the list is
// empty. `resolved` and `missing` are both DATA -- a variable the runtime did
// not know is a fact about the deploy, not a failure of it -- so neither is
// ever drawn as an error.
function appendSitlDeployNames(box, heading, names) {
  box.appendChild(textNode("h4", "sitl-heading", heading));
  if (!names.length) {
    box.appendChild(textNode("p", "sitl-deploy-empty", "None."));
    return;
  }
  var list = document.createElement("ul");
  for (var i = 0; i < names.length; i++) {
    list.appendChild(textNode("li", null, String(names[i])));
  }
  box.appendChild(list);
}

function appendSitlDeployTable(box, heading, columns, rows) {
  box.appendChild(textNode("h4", "sitl-heading", heading));
  if (!rows.length) {
    box.appendChild(textNode("p", "sitl-deploy-empty", "None."));
    return;
  }
  var table = document.createElement("table");
  var head = document.createElement("thead");
  var headRow = document.createElement("tr");
  for (var c = 0; c < columns.length; c++) {
    headRow.appendChild(textNode("th", null, columns[c]));
  }
  head.appendChild(headRow);
  table.appendChild(head);

  var tbody = document.createElement("tbody");
  for (var r = 0; r < rows.length; r++) {
    var row = document.createElement("tr");
    for (var v = 0; v < rows[r].length; v++) {
      row.appendChild(textNode("td", null, rows[r][v]));
    }
    tbody.appendChild(row);
  }
  table.appendChild(tbody);
  box.appendChild(table);
}

// Every field of SitlDeployResult, drawn as a record.
//
// The checklist is rendered in NUMBER order and the sentences are drawn as
// they arrived: the deploy substitutes the AMS Net ID, the port, the staging
// folder and the file count into them before they are stored (0139), so this
// page renders data and never formats a template. Re-formatting them here
// would be a second place for the same sentence to live and the two would
// drift.
//
// `status` is one of staged / verified / timed_out and each is an outcome, not
// an error. A cancelled deploy leaves the record reading `staged` with the
// checklist and inventory in it, which is why cancelling is harmless and why
// this panel keeps showing it afterwards.
function renderSitlDeployRecord(record) {
  var box = el("sitl-deploy-record");
  if (!box) {
    return;
  }
  clear(box);

  var verdict;
  if (record.status === "verified") {
    verdict =
      "The target came up and the staged project's variables were checked " +
      "against it.";
  } else if (record.status === "timed_out") {
    verdict =
      "The target did not reach RUN inside the deadline. The staged files " +
      "and the checklist below are still on disk.";
  } else {
    verdict =
      "The project is staged. Follow the checklist below in TwinCAT XAE; " +
      "this panel updates as the target comes up.";
  }
  box.appendChild(textNode("p", "sitl-deploy-verdict", verdict));

  var facts = document.createElement("table");
  var factsBody = document.createElement("tbody");
  facts.appendChild(factsBody);
  appendSitlDeployFact(factsBody, "Job", sitlValue(record.job_id));
  appendSitlDeployFact(factsBody, "Project", sitlValue(record.project));
  appendSitlDeployFact(factsBody, "Target", sitlValue(record.target_id));
  appendSitlDeployFact(factsBody, "AMS Net ID", sitlValue(record.ams_net_id));
  appendSitlDeployFact(factsBody, "ADS port", sitlValue(record.port));
  appendSitlDeployFact(factsBody, "Router address", sitlValue(record.host));
  appendSitlDeployFact(factsBody, "Staged into", sitlValue(record.staging_dir));
  appendSitlDeployFact(factsBody, "Status", sitlValue(record.status));
  appendSitlDeployFact(factsBody, "Device", sitlValue(record.device_name));
  appendSitlDeployFact(factsBody, "Version", sitlValue(record.device_version));
  appendSitlDeployFact(
    factsBody, "Willing to wait", sitlValue(record.deadline_s) + " seconds"
  );
  appendSitlDeployFact(
    factsBody, "Reached RUN after", sitlValue(record.verified_after_s)
  );
  box.appendChild(facts);

  // The staging folder is a path on THIS machine and is shown so it can be
  // opened by hand. The browser cannot open it and this panel does not
  // pretend to offer that.
  box.appendChild(
    textNode(
      "p",
      "help",
      "The staged files and an ACTIVATE.md carrying these same steps are in " +
      "the folder above. Open it yourself; a web page cannot."
    )
  );

  var steps = record.checklist || [];
  box.appendChild(textNode("h4", "sitl-heading", "Do this in TwinCAT XAE"));
  if (!steps.length) {
    box.appendChild(textNode("p", "sitl-deploy-empty", "None."));
  } else {
    var ordered = document.createElement("ol");
    for (var s = 0; s < steps.length; s++) {
      ordered.appendChild(
        textNode(
          "li", null, String(steps[s].number) + ". " + String(steps[s].text)
        )
      );
    }
    box.appendChild(ordered);
  }

  var files = record.files || [];
  var fileRows = [];
  for (var f = 0; f < files.length; f++) {
    fileRows.push([
      sitlValue(files[f].name),
      sitlValue(files[f].file),
      sitlValue(files[f].size_bytes) + " bytes",
      sitlValue(files[f].sha256)
    ]);
  }
  appendSitlDeployTable(
    box,
    "Files staged",
    ["Staged as", "Came from", "Size", "SHA-256"],
    fileRows
  );

  var inventory = record.inventory || [];
  var inventoryRows = [];
  for (var v = 0; v < inventory.length; v++) {
    inventoryRows.push([
      sitlValue(inventory[v].name),
      sitlValue(inventory[v].type),
      sitlValue(inventory[v].scope),
      sitlValue(inventory[v].file)
    ]);
  }
  appendSitlDeployTable(
    box,
    "Variables the staged files declare",
    ["Name", "Type", "Scope", "Declared in"],
    inventoryRows
  );

  var observations = record.observations || [];
  var observationRows = [];
  for (var o = 0; o < observations.length; o++) {
    observationRows.push([
      sitlValue(observations[o].elapsed_s) + " s",
      sitlYesNo(observations[o].reachable),
      sitlValue(observations[o].ads_state_name),
      sitlValue(observations[o].detail)
    ]);
  }
  appendSitlDeployTable(
    box,
    "What the watch saw",
    ["After", "Answered", "Runtime state", "What happened"],
    observationRows
  );

  appendSitlDeployNames(
    box, "Variables the runtime knew", record.resolved || []
  );
  appendSitlDeployNames(
    box, "Variables the runtime did not know", record.missing || []
  );
}

// Press Stop.
//
// It asks, and then it goes on watching. It does NOT write the answer's state
// onto the status line: a cancelled RUNNING job answers `running`, and a page
// that rendered that answer would either say nothing had happened or -- with
// the pre-P16-I2 backend -- would say `cancelled` for a job still running.
// The row is what decides when this deploy has stopped, and the poller that
// is already running is what reads it.
function cancelSitlDeploy() {
  var jobId = sitlDeployJobId;
  if (!jobId) {
    return;
  }
  var token = readToken();
  if (!token) {
    setJobError(
      DEPLOY_JOB,
      "Paste your session token in section 1 first. It is the value you set " +
      "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
    );
    return;
  }

  var button = el("sitl-deploy-cancel");
  if (button) {
    button.disabled = true;
  }
  sitlDeployStopping = true;
  setStatus(DEPLOY_JOB, SITL_DEPLOY_STOPPING_TEXT);

  postJson(jobCancelUrl(jobId), token, {})
    .then(function (result) {
      if (result.ok) {
        return;
      }
      // The job finished on its own between the press and the ask. That is
      // not a failure of anything and the poller is about to say so.
      if (result.status === 409) {
        return;
      }
      sitlDeployStopping = false;
      if (button) {
        button.disabled = false;
      }
      setJobError(
        DEPLOY_JOB, refusalMessage(result, "The backend would not stop this deploy")
      );
    })
    .catch(function () {
      sitlDeployStopping = false;
      if (button) {
        button.disabled = false;
      }
      setJobError(
        DEPLOY_JOB, "Could not reach the backend to stop this deploy."
      );
    });
}

// Press Stage and watch.
//
// The body is exactly {project, target_id} -- SitlDeployRequest declares those
// two, both required and non-empty, with extra forbidden. The project comes
// from resolveGraphProject and never from section 2's path box, which is
// 0043 decision 9's rule and the trap it was written about: a path satisfies
// every check this page can make and resolves to no indexed container at all.
function startSitlDeploy() {
  var picker = el("sitl-deploy-target");
  var targetId = picker ? String(picker.value) : "";

  setJobError(DEPLOY_JOB, "");
  setProgress(DEPLOY_JOB, 0);
  clear(el("sitl-deploy-record"));
  sitlDeployRecordFetched = false;
  sitlDeployStopping = false;
  sitlDeployJobId = null;
  showSitlDeployCancel(false);

  if (!targetId) {
    setStatus(DEPLOY_JOB, "Nothing deployed.");
    setJobError(
      DEPLOY_JOB,
      "No registered target has been read yet, so there is nowhere to " +
      "deploy. Press Read the registered targets first."
    );
    return;
  }

  var token = readToken();
  if (!token) {
    setStatus(DEPLOY_JOB, "Nothing deployed.");
    setJobError(
      DEPLOY_JOB,
      "Paste your session token in section 1 first. It is the value you set " +
      "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
    );
    return;
  }

  var resolved = resolveGraphProject();
  if (resolved.error) {
    setStatus(DEPLOY_JOB, "Nothing deployed.");
    setJobError(DEPLOY_JOB, resolved.error);
    return;
  }

  rememberToken(token);
  el("sitl-deploy").disabled = true;
  setStatus(DEPLOY_JOB, "Staging the project...");

  postJson(SITL_DEPLOY_URL, token, {
    project: resolved.project,
    target_id: targetId
  })
    .then(function (result) {
      if (!result.ok || !result.payload || !result.payload.id) {
        throw fatal(
          refusalMessage(result, "The backend answered without a job")
        );
      }
      sitlDeployJobId = result.payload.id;
      showSitlDeployCancel(true);
      setStatus(
        DEPLOY_JOB,
        "Job " + result.payload.id + " accepted. Staging the containers..."
      );
      pollJob(DEPLOY_JOB, result.payload.id, token, 0, 0);
    })
    .catch(function (error) {
      releaseButton(DEPLOY_JOB);
      showSitlDeployCancel(false);
      setStatus(DEPLOY_JOB, "Nothing deployed.");
      setJobError(DEPLOY_JOB, error.message);
    });
}

// ---------------------------------------------------------------------------
// THE CASES PANE, THE RUN AND THE RESULTS -- P16-I3, records 0152 and 0153
// ---------------------------------------------------------------------------
//
// Draft, edit, approve, run and read. Every address below was declared,
// served and behind the token before this block existed and this page had
// never once called any of them -- the same producerless surface P13-H2
// closed for the check and P14-H for the formalizer, two sections up.
//
// The requirements pane is the precedent for the whole first half and is
// followed deliberately rather than reinvented: the editor holds the
// DOCUMENT ITSELF rather than a rendering of it, Save forces approval to
// draft on the way out, and Approve holds the pending document in a variable
// so an edit made while the panel is open cannot be approved unseen.

var SITL_CASES_TYPED_SOURCE = "typed into the cases list on the page";

// SitlCaseSet.source is required with no default and a minimum length of one,
// so the seed document carries a real one rather than an empty string: a
// blank here would be a 422 the first time anyone pressed Save on an
// untouched page.
function emptySitlCaseSet() {
  return {
    approval: "draft",
    source: SITL_CASES_TYPED_SOURCE,
    cases: [],
    warnings: []
  };
}

// The set the RUN will send: the stored document as the STORE last reported
// it, and never the editor's contents (0144 decision 2, this block's E6).
//
// The executor compares every posted case against the stored approved set by
// value down the whole tree. A page that posted the textarea would therefore
// get a 202 and then a refusal from inside the job -- a failure that arrives
// after the run has been accepted, which is the worst place for one. Set from
// the payload of a read and from the payload of a write, both of which ARE
// the stored document; never from what was typed.
var sitlStoredCases = null;

// The document the approve confirmation is showing, held between opening the
// panel and pressing Yes.
var pendingCaseApproval = null;

// The observed value, AS TEXT (0145, and this block's E7). SitlObservation.
// value is typed Any and MAY be the string "NaN", "Infinity" or "-Infinity":
// run.py:828-831 converts a non-finite float to one of those three because
// JSON carries none of them as a number. Number() would turn all three into
// something no controller reported, so nothing here coerces. null is the only
// absence -- an empty string is a value the machine returned and is drawn as
// one, which is why this is not sitlValue.
function sitlObservedValue(value) {
  if (value === null || value === undefined) {
    return "not reported";
  }
  return String(value);
}

function sitlCaseRequirements(testCase) {
  var ids = (testCase && testCase.req_ids) || [];
  return ids.length ? ids.join(", ") : "no requirement named";
}

// The three lists a case carries, each rendered as text. They are not
// interchangeable and are labelled separately for that reason: `setup` is
// what is written before the case starts, `stimulus` is what happens during
// it, and `expectations` is what must be true at the end.
function sitlSetupLines(testCase) {
  var rows = (testCase && testCase.setup) || [];
  var out = [];
  for (var i = 0; i < rows.length; i++) {
    out.push(sitlValue(rows[i].var) + " := " + sitlObservedValue(rows[i].value));
  }
  return out;
}

function sitlStimulusLines(testCase) {
  var rows = (testCase && testCase.stimulus) || [];
  var out = [];
  for (var i = 0; i < rows.length; i++) {
    var step = rows[i];
    var text = sitlValue(step.type);
    if (step.var !== null && step.var !== undefined) {
      text += " " + String(step.var);
    }
    if (step.value !== null && step.value !== undefined) {
      text += " := " + sitlObservedValue(step.value);
    }
    if (step.cycles !== null && step.cycles !== undefined) {
      text += " for " + String(step.cycles) + " cycles";
    }
    if (step.ms !== null && step.ms !== undefined) {
      text += " for " + String(step.ms) + " ms";
    }
    out.push(text);
  }
  return out;
}

function sitlExpectationLines(testCase) {
  var rows = (testCase && testCase.expectations) || [];
  var out = [];
  for (var i = 0; i < rows.length; i++) {
    var row = rows[i];
    var text = sitlValue(row.var) + " = " + sitlObservedValue(row.expected_value);
    if (row.tolerance !== null && row.tolerance !== undefined) {
      text += " +/- " + String(row.tolerance);
    }
    if (row.within_ms !== null && row.within_ms !== undefined) {
      text += " within " + String(row.within_ms) + " ms";
    }
    out.push(text);
  }
  return out;
}

// An empty list is drawn as "nothing" rather than omitted, so that a case
// with no setup writes is told apart from a pane that forgot to draw them.
function appendSitlCaseDetail(row, label, lines) {
  row.appendChild(
    textNode(
      "p",
      "sitl-case-line",
      label + ": " + (lines.length ? lines.join("; ") : "nothing")
    )
  );
}

// 0097 decision 2's channel, one store over: `warnings` is where the drafting
// agent's untrusted-content declaration reports anything in the text it was
// given that was addressed to the MODEL rather than describing the machine.
// Shown to the engineer, never fed back to a model, and drawn through
// textContent like everything else on this page.
function sitlCasesWarningMessage(doc) {
  var warnings = (doc && doc.warnings) || [];
  if (!warnings.length) {
    return "";
  }
  return (
    "The drafting agent reported " + warnings.length +
    (warnings.length === 1 ? " thing" : " things") +
    " about what it was given, including anything written in it that was " +
    "addressed to the model rather than describing your machine: " +
    warnings.join(" ")
  );
}

function sitlCasesApprovalSentence(doc) {
  if (doc && doc.approval === "approved") {
    return "This set is approved, so it can be run.";
  }
  return (
    "This set is a draft. Approve it before running -- the run refuses cases " +
    "that are not the approved ones."
  );
}

// textContent throughout, never innerHTML. A case id, a variable name and a
// value are all things a MODEL wrote, and there is no sanitiser on this page
// (0043).
function renderSitlCases(doc) {
  var list = el("sitl-cases-list");
  clear(list);

  var items = (doc && doc.cases) || [];
  if (!items.length) {
    list.appendChild(
      textNode("p", "placeholder", "No cases in this set yet.")
    );
  } else {
    for (var i = 0; i < items.length; i++) {
      var row = document.createElement("div");
      row.className = "sitl-case";
      row.appendChild(textNode("span", "sitl-case-id", String(items[i].id)));
      row.appendChild(
        textNode("span", "sitl-case-reqs", sitlCaseRequirements(items[i]))
      );
      appendSitlCaseDetail(row, "Sets up", sitlSetupLines(items[i]));
      appendSitlCaseDetail(row, "Then does", sitlStimulusLines(items[i]));
      appendSitlCaseDetail(row, "Expects", sitlExpectationLines(items[i]));
      list.appendChild(row);
    }
  }

  // The editor holds the document itself, not a rendering of it. What the
  // engineer edits is what is sent back.
  el("sitl-cases-editor").value = JSON.stringify(doc, null, 2);
  el("sitl-cases-warnings").textContent = sitlCasesWarningMessage(doc);
}

// readEditedRequirements' guard, for the same reason and with the same three
// callers to protect (P16M7-06, P16M6-02's twin): saveSitlCases and
// showSitlCasesConfirm assign doc.approval, and promoteSitlReplayCases hands
// the value to appendSitlReplayCases, which assigns doc.cases. Under "use
// strict" a number, a quoted string or true threw TypeError at all three and
// the click did nothing visible. The guard is in the reader so all three
// inherit it.
function readEditedSitlCases() {
  var parsed;
  try {
    parsed = JSON.parse(el("sitl-cases-editor").value);
  } catch (error) {
    return null;
  }
  if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
    return null;
  }
  return parsed;
}

function sitlCasesTokenMissing() {
  setStatus(
    CASES_JOB,
    "Paste your session token in section 1 first. It is the value you set " +
    "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
  );
}

function sitlCasesEditorRefusal() {
  setStatus(CASES_JOB, "Not stored.");
  setJobError(
    CASES_JOB,
    "The box above is not valid JSON, so the tool will not guess at what " +
    "you meant. Press Reload the stored cases to start again from what is " +
    "stored."
  );
}

// 0152 decision 2, THIS ROW'S HALF, and DEF-67's page side.
//
// Two cases sharing an id is not cosmetic. A run keeps ONE recording per case
// id -- run.py:1084 assigns timelines[case.id] -- and run.py:1012 hands both
// results the SAME timeline reference, so a duplicate silently loses one
// recording while reporting both outcomes. NOTHING in the backend refuses it:
// case_store.write_reviewed says in its own docstring that it makes no
// refusal of its own, and the approval gate compares by value down the tree
// and never by id. That is DEF-67, registered at this row's gate and owned by
// P16-M; this page cannot fix it and does not try.
//
// What it does is refuse to CREATE the shape. With no import panel yet, the
// one producer of a duplicate is a hand-edit of the box above, and this is
// where a hand-edit is read. The append and the renumber 0152 decision 2 also
// names land in P16-I4 with the importer that drives them -- writing them
// here would ship two functions with no caller.
//
// hasOwnProperty rather than a truthiness test on the bag: a case whose id is
// "constructor" would otherwise collide with Object.prototype and be refused
// as a duplicate of nothing.
function repeatedCaseId(doc) {
  var cases = (doc && doc.cases) || [];
  var seen = {};
  for (var i = 0; i < cases.length; i++) {
    var id = String(cases[i] && cases[i].id);
    if (Object.prototype.hasOwnProperty.call(seen, id)) {
      return id;
    }
    seen[id] = true;
  }
  return "";
}

function sitlCasesDuplicateRefusal(id) {
  setStatus(CASES_JOB, "Not stored.");
  setJobError(
    CASES_JOB,
    "Two cases in this set share the id " + id + ". A run keeps one " +
    "recording per case id, so a set like this would lose one of the two " +
    "recordings while reporting both results. Give every case its own id " +
    "and save again."
  );
}

function loadSitlCases(doneText) {
  var token = readToken();
  if (!token) {
    sitlCasesTokenMissing();
    return;
  }

  setJobError(CASES_JOB, "");
  setStatus(CASES_JOB, "Reading the stored cases...");

  fetch(SITL_CASES_URL, { headers: authHeaders(token) })
    .then(readBody)
    .then(function (result) {
      if (result.ok && result.payload) {
        sitlStoredCases = result.payload;
        renderSitlCases(result.payload);
        setStatus(
          CASES_JOB,
          doneText + " " + sitlCasesApprovalSentence(result.payload)
        );
        return;
      }
      sitlStoredCases = null;
      // NOTHING DRAFTED YET IS THE ORDINARY OPENING STATE (0143) and is not a
      // failure. It is told apart from a file that will not parse BY CODE and
      // not by status -- both are 404s (0032 decision 1) -- exactly as the
      // requirements pane tells its own two apart. Reporting the first as an
      // error would make every fresh install look broken.
      if (
        result.payload &&
        result.payload.code === "ERR_SITL_CASES_NOT_FOUND"
      ) {
        renderSitlCases(emptySitlCaseSet());
        setStatus(
          CASES_JOB,
          "No cases are stored yet. Draft them from your approved " +
          "requirements, or write a set here and save it."
        );
        return;
      }
      setStatus(CASES_JOB, "Not loaded.");
      setJobError(
        CASES_JOB,
        refusalMessage(result, "The backend refused to read the cases")
      );
    })
    .catch(function (error) {
      sitlStoredCases = null;
      setStatus(CASES_JOB, "Not loaded.");
      setJobError(CASES_JOB, error.message);
    });
}

function postSitlCases(doc, doneText) {
  var token = readToken();
  if (!token) {
    sitlCasesTokenMissing();
    return;
  }

  rememberToken(token);
  setJobError(CASES_JOB, "");
  setStatus(CASES_JOB, "Storing the cases...");

  postJson(SITL_CASES_URL, token, doc)
    .then(function (result) {
      if (!result.ok || !result.payload) {
        setStatus(CASES_JOB, "Not stored.");
        setJobError(
          CASES_JOB,
          refusalMessage(result, "The backend refused the cases")
        );
        return;
      }
      // Re-rendered from what the backend answered with, never from what was
      // sent: the response IS the document as it is now stored, which is also
      // what makes it the right thing to hand the run.
      sitlStoredCases = result.payload;
      renderSitlCases(result.payload);
      setStatus(
        CASES_JOB, doneText + " " + sitlCasesApprovalSentence(result.payload)
      );
    })
    .catch(function (error) {
      setStatus(CASES_JOB, "Not stored.");
      setJobError(CASES_JOB, error.message);
    });
}

// A save always stores a DRAFT, whatever the editor says. The backend would
// accept an approved document here -- this is the one operation in the
// product that may store one -- and that is exactly why the save path refuses
// to send one.
function saveSitlCases() {
  var doc = readEditedSitlCases();
  if (!doc) {
    sitlCasesEditorRefusal();
    return;
  }
  var repeated = repeatedCaseId(doc);
  if (repeated) {
    sitlCasesDuplicateRefusal(repeated);
    return;
  }
  doc.approval = "draft";
  hideSitlCasesConfirm();
  postSitlCases(doc, "Saved as a draft.");
}

function hideSitlCasesConfirm() {
  el("sitl-cases-confirm").hidden = true;
  el("sitl-cases-confirm-body").textContent = "";
  pendingCaseApproval = null;
}

// The WHOLE set, exactly as it will be stored, and the duplicate refusal runs
// HERE TOO. Save and Approve are two buttons but one operation as far as the
// store is concerned, so a rule enforced on only one of them is a rule with a
// way round it.
function showSitlCasesConfirm() {
  var doc = readEditedSitlCases();
  if (!doc) {
    sitlCasesEditorRefusal();
    return;
  }
  var repeated = repeatedCaseId(doc);
  if (repeated) {
    sitlCasesDuplicateRefusal(repeated);
    return;
  }
  doc.approval = "approved";
  pendingCaseApproval = doc;
  el("sitl-cases-confirm-body").textContent = JSON.stringify(doc, null, 2);
  el("sitl-cases-confirm").hidden = false;
  setJobError(CASES_JOB, "");
  setStatus(CASES_JOB, "Read the set below, then confirm.");
}

// What is posted is the document that was SHOWN, held in the variable, and
// never a re-read of the editor: re-reading would let an edit made while the
// panel was open be approved without ever having been seen.
function sitlCasesApproveConfirmed() {
  var doc = pendingCaseApproval;
  hideSitlCasesConfirm();
  if (!doc) {
    return;
  }
  postSitlCases(doc, "Approved.");
}

// The drafter is shown WHAT THE PAGE HAS ALREADY SELECTED, exactly as the
// formalizer is (0114 decision 3): the project from resolveGraphProject, the
// selection from section 3 and the ordering from section 4's scope dropdown.
// formalizeBody is CALLED rather than copied, because SitlCasesGenerateRequest
// declares the same four fields it builds -- project, node_ids, strategy and
// replace -- with extras forbidden. A second scope control meaning nearly the
// same thing as the one above it is how a page starts telling small lies
// about what it actually sent.
//
// The three refusals are startFormalize's, minus the one about the text box:
// this request carries no free-text field at all. They are written out here
// rather than shared because each writes into ITS OWN journey's error box,
// and the journeys must not overwrite each other's.
function startSitlCasesDraft() {
  var token = readToken();
  var resolved = resolveGraphProject();
  var project = resolved.project;
  var scope = el("generate-scope").value;

  setJobError(CASES_JOB, "");
  setProgress(CASES_JOB, 0);
  hideSitlCasesConfirm();

  if (!token) {
    sitlCasesTokenMissing();
    return;
  }
  if (!project) {
    setStatus(CASES_JOB, "Not started.");
    setJobError(CASES_JOB, resolved.error);
    return;
  }
  if (scope !== SCOPE_WHOLE && !selectedId) {
    setStatus(CASES_JOB, "Not started.");
    setJobError(
      CASES_JOB,
      "This scope needs something selected. Pick a file or a unit in " +
      "section 3, or choose The whole project in the dropdown in section 4."
    );
    return;
  }

  rememberToken(token);
  el("sitl-cases-draft").disabled = true;
  setStatus(CASES_JOB, "Submitting the requirements for drafting...");

  postJson(
    SITL_CASES_GENERATE_URL,
    token,
    formalizeBody(scope, project, el("sitl-cases-replace").checked)
  )
    .then(function (result) {
      if (!result.ok || !result.payload || !result.payload.id) {
        throw fatal(
          refusalMessage(result, "The backend answered without a job")
        );
      }
      setStatus(
        CASES_JOB,
        "Job " + result.payload.id + " accepted. Waiting for progress..."
      );
      pollJob(CASES_JOB, result.payload.id, token, 0, 0);
    })
    .catch(function (error) {
      releaseButton(CASES_JOB);
      setStatus(CASES_JOB, "Not started.");
      setJobError(CASES_JOB, error.message);
    });
}

// ---------------------------------------------------------------------------
// THE RUN AND ITS RESULTS
// ---------------------------------------------------------------------------

// Two pieces of state, both about the job being followed right now, and
// neither remembered across a page load.

// Whether Stop has been pressed for the job being followed. The page holds
// this itself because the row cannot tell it: cancelling a RUNNING job sets a
// flag the handler reads at its next checkpoint, and until then the row
// truthfully still says `running` (0151 decision 3).
var sitlRunStopping = false;

// The job Stop would stop, or null when nothing is running. Cleared the
// moment a tick reports a terminal state, which is what keeps the button off
// the page when there is nothing to cancel.
var sitlRunJobId = null;

// Said in the page's own words. There is no row state that means "stopping"
// and there deliberately is not one.
var SITL_RUN_STOPPING_TEXT =
  "Stopping... the run stops after the case it is on, and the simulator " +
  "keeps whatever that case wrote.";

// What `error` MEANS, said on the row (0145). SitlResult carries pass, fail
// or error and NO message field, and the difference between "the expectation
// was not met" and "the tool gave up waiting on a deadline" lives in the
// timeline -- which has no read address. So the panel says which two things
// the word can mean rather than printing it and letting the reader assume the
// wrong one.
var SITL_RESULT_ERROR_TEXT =
  "This case ended in an error, which can mean the tool gave up waiting on " +
  "a timing deadline rather than that the expectation was wrong. The " +
  "recording named below is where that difference is written down.";

function showSitlRunCancel(on) {
  var button = el("sitl-run-cancel");
  if (!button) {
    return;
  }
  button.hidden = !on;
  // A tick must not undo the press (P16M7-07). See showSitlDeployCancel.
  if (on && !sitlRunStopping) {
    button.disabled = false;
  }
}

function hideSitlRunConfirm() {
  var panel = el("sitl-run-confirm");
  if (panel) {
    panel.hidden = true;
  }
}

function showSitlRunConfirm() {
  // Not while a Stop is already in flight (P16M7-07's second half): the panel
  // would ask whether to stop a run that is already stopping, and the second
  // cancel it offers answers ok or 409 with nothing to show for it.
  if (!sitlRunJobId || sitlRunStopping) {
    return;
  }
  var panel = el("sitl-run-confirm");
  if (panel) {
    panel.hidden = false;
  }
}

// Every tick of the run job, terminal ones included, through RUN_JOB.
// onProgress.
//
// It retires the Cancel the moment the job stops, and it keeps saying
// STOPPING while a cancel is in flight rather than reporting `cancelled` from
// the answer to its own request. That second half is DEF-66 moved to the
// page, and 0151 decision 3 refuses it: a cancelled RUNNING job answers
// `running` with the flag set and turns `cancelled` at its next checkpoint,
// so the only honest thing the page can render from its own request is
// "stopping".
// The stop reset, in ONE place (P16R-I). The tick's terminal branch and
// RUN_JOB.onStopped -- which pollJob runs on every exit -- both call it. The
// confirmation panel is retired with the button: a panel asking whether to
// stop a job that has already stopped answers 409 on every press.
function stopSitlRunControls() {
  sitlRunJobId = null;
  sitlRunStopping = false;
  showSitlRunCancel(false);
  hideSitlRunConfirm();
}

function sitlRunTick(job) {
  if (TERMINAL_STATES.indexOf(job.state) !== -1) {
    stopSitlRunControls();
    return;
  }

  showSitlRunCancel(true);

  if (sitlRunStopping) {
    setStatus(RUN_JOB, SITL_RUN_STOPPING_TEXT);
  }
}

function sitlRunResultUrl(jobId) {
  return SITL_RUN_RESULT_URL.replace("{job_id}", encodeURIComponent(jobId));
}

// The body is target_id plus the cases INLINE plus an OPTIONAL deploy_job_id,
// with extras forbidden -- so an empty box leaves the key OUT rather than
// sending null. Omitted, the newest verified deploy for that target is used,
// which is the ordinary case (0144 decision 10).
function sitlRunBody(targetId, cases) {
  var body = { target_id: targetId, cases: cases };
  var deployJob = sitlText("sitl-run-deploy-job");
  if (deployJob) {
    body.deploy_job_id = deployJob;
  }
  return body;
}

// Press Run the approved cases.
//
// THE CASES COME FROM THE STORE AND NEVER FROM THE EDITOR (0144 decision 2,
// this block's E6). sitlStoredCases is only ever assigned the payload of a
// read or of a write, both of which are the stored document; the textarea is
// not read on this path at all. The executor compares what is posted against
// the stored approved set by value down the whole tree, so posting an unsaved
// edit would be accepted as a job and then refused from inside it.
function startSitlRun() {
  var picker = el("sitl-run-target");
  var targetId = picker ? String(picker.value) : "";

  setJobError(RUN_JOB, "");
  setProgress(RUN_JOB, 0);
  clear(el("sitl-run-results"));
  hideSitlRunConfirm();
  sitlRunStopping = false;
  sitlRunJobId = null;
  showSitlRunCancel(false);

  if (!targetId) {
    setStatus(RUN_JOB, "Nothing run.");
    setJobError(
      RUN_JOB,
      "No registered target has been read yet, so there is nowhere to run. " +
      "Press Read the registered targets first."
    );
    return;
  }

  var token = readToken();
  if (!token) {
    setStatus(RUN_JOB, "Nothing run.");
    setJobError(
      RUN_JOB,
      "Paste your session token in section 1 first. It is the value you set " +
      "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
    );
    return;
  }

  if (!sitlStoredCases || sitlStoredCases.approval !== "approved") {
    setStatus(RUN_JOB, "Nothing run.");
    setJobError(
      RUN_JOB,
      "No approved set of cases has been read from the store yet. Approve " +
      "the cases above, or press Reload the stored cases, and then run. The " +
      "run sends what is stored, not what is in the box."
    );
    return;
  }

  var cases = sitlStoredCases.cases || [];
  if (!cases.length) {
    setStatus(RUN_JOB, "Nothing run.");
    setJobError(
      RUN_JOB,
      "The approved set holds no cases, so there is nothing to run."
    );
    return;
  }

  rememberToken(token);
  el("sitl-run").disabled = true;
  setStatus(RUN_JOB, "Submitting the approved cases...");

  postJson(SITL_RUN_URL, token, sitlRunBody(targetId, cases))
    .then(function (result) {
      if (!result.ok || !result.payload || !result.payload.id) {
        throw fatal(
          refusalMessage(result, "The backend answered without a job")
        );
      }
      sitlRunJobId = result.payload.id;
      showSitlRunCancel(true);
      setStatus(
        RUN_JOB,
        "Job " + result.payload.id + " accepted. Running the cases..."
      );
      pollJob(RUN_JOB, result.payload.id, token, 0, 0);
    })
    .catch(function (error) {
      releaseButton(RUN_JOB);
      showSitlRunCancel(false);
      setStatus(RUN_JOB, "Nothing run.");
      setJobError(RUN_JOB, error.message);
    });
}

// Reached ONLY from the confirmation's Yes, never from the Stop button
// itself. 0152 decision 4 took the confirmation over the deploy's one click
// on a real difference: a cancelled deploy changes nothing on the controller,
// and a cancelled run leaves it holding whatever the last completed case
// wrote. The words are in the markup, where a reader meets them.
function cancelSitlRunConfirmed() {
  var jobId = sitlRunJobId;
  hideSitlRunConfirm();
  if (!jobId) {
    return;
  }
  var token = readToken();
  if (!token) {
    setJobError(
      RUN_JOB,
      "Paste your session token in section 1 first. It is the value you set " +
      "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
    );
    return;
  }

  var button = el("sitl-run-cancel");
  if (button) {
    button.disabled = true;
  }
  sitlRunStopping = true;
  setStatus(RUN_JOB, SITL_RUN_STOPPING_TEXT);

  postJson(jobCancelUrl(jobId), token, {})
    .then(function (result) {
      if (result.ok) {
        return;
      }
      // The run finished on its own between the press and the ask. That is
      // not a failure of anything and the poller is about to say so.
      if (result.status === 409) {
        return;
      }
      sitlRunStopping = false;
      if (button) {
        button.disabled = false;
      }
      setJobError(
        RUN_JOB, refusalMessage(result, "The backend would not stop this run")
      );
    })
    .catch(function () {
      sitlRunStopping = false;
      if (button) {
        button.disabled = false;
      }
      setJobError(RUN_JOB, "Could not reach the backend to stop this run.");
    });
}

function readSitlRunResult(jobId) {
  var token = readToken();
  if (!token) {
    return;
  }

  fetch(sitlRunResultUrl(jobId), { headers: authHeaders(token) })
    .then(readBody)
    .then(function (result) {
      if (result.ok && result.payload) {
        renderSitlRunResult(result.payload);
        return;
      }
      // Unlike the deploy's mid-flight record read, a refusal HERE does reach
      // the journey's error box: this runs after the job succeeded, so there
      // is no live status line to leave alone and results that cannot be read
      // are the only thing left to report.
      setJobError(
        RUN_JOB,
        refusalMessage(result, "The backend would not report on this run")
      );
    })
    .catch(function (error) {
      setJobError(RUN_JOB, error.message);
    });
}

function appendSitlRunFact(body, label, value) {
  var row = document.createElement("tr");
  row.appendChild(textNode("th", "", label));
  row.appendChild(textNode("td", "", value));
  body.appendChild(row);
}

function sitlResultClass(status) {
  if (status === "pass") {
    return "sitl-result-pass";
  }
  if (status === "fail") {
    return "sitl-result-fail";
  }
  return "sitl-result-error";
}

function appendSitlObservations(card, observed) {
  var rows = observed || [];
  if (!rows.length) {
    card.appendChild(
      textNode(
        "p", "sitl-result-empty", "Nothing was read back for this case."
      )
    );
    return;
  }

  var table = document.createElement("table");
  var head = document.createElement("thead");
  var headRow = document.createElement("tr");
  headRow.appendChild(textNode("th", "", "Variable"));
  headRow.appendChild(textNode("th", "", "Value read back"));
  headRow.appendChild(textNode("th", "", "At (ms)"));
  head.appendChild(headRow);
  table.appendChild(head);

  var body = document.createElement("tbody");
  for (var i = 0; i < rows.length; i++) {
    var row = document.createElement("tr");
    row.appendChild(textNode("td", "", sitlValue(rows[i].var)));
    row.appendChild(textNode("td", "", sitlObservedValue(rows[i].value)));
    row.appendChild(textNode("td", "", sitlValue(rows[i].timestamp_ms)));
    body.appendChild(row);
  }
  table.appendChild(body);
  card.appendChild(table);
}

function appendSitlResultCase(box, result) {
  var card = document.createElement("div");
  card.className = "sitl-case";
  card.appendChild(textNode("span", "sitl-case-id", sitlValue(result.case_id)));
  card.appendChild(
    textNode("span", sitlResultClass(result.status), sitlValue(result.status))
  );

  if (result.status === "error") {
    card.appendChild(
      textNode("p", "sitl-result-note", SITL_RESULT_ERROR_TEXT)
    );
  }

  appendSitlObservations(card, result.observed);

  // A PATH TO SHOW, NEVER A URL TO FETCH (0145, 0144 decision 10). Nothing in
  // the product resolves a timeline reference -- there is no read address for
  // one -- so it is printed as text. No anchor, no href, no window.open:
  // 0026's rule, and a link a browser silently refuses is worse than a path
  // plainly printed.
  card.appendChild(
    textNode(
      "p",
      "sitl-result-path",
      "Recording written to " + sitlValue(result.timeline_ref)
    )
  );

  box.appendChild(card);
}

function renderSitlRunResult(result) {
  var box = el("sitl-run-results");
  if (!box) {
    return;
  }
  clear(box);

  box.appendChild(
    textNode("h4", "sitl-result-heading", "What the run did")
  );

  var table = document.createElement("table");
  var body = document.createElement("tbody");
  appendSitlRunFact(body, "Job", sitlValue(result.job_id));
  appendSitlRunFact(body, "Target", sitlValue(result.target_id));
  table.appendChild(body);
  box.appendChild(table);

  var results = result.results || [];
  if (!results.length) {
    box.appendChild(
      textNode("p", "sitl-result-empty", "This run reported no cases.")
    );
    return;
  }

  for (var i = 0; i < results.length; i++) {
    appendSitlResultCase(box, results[i]);
  }
}

// ---------------------------------------------------------------------------
// THE TELEMETRY-LOG IMPORT (P16-I4, records 0152 and 0155)
// ---------------------------------------------------------------------------
//
// Register a folder, name a log, read the mapping the tool proposed, confirm
// the whole table, look at the cases it built, and promote them into the set
// the run already sends. P16-H built all of it behind the token and NO PAGE
// CONTROL REACHED ANY OF IT until this block.
//
// TWO PROPERTIES HERE ARE SAFETY-CRITICAL and neither was decided in flight.
//
//   1. THE PAGE SHOWS, IT DOES NOT GATE (0149 decision 1, 0152 decision 6).
//      The log path is TYPED, on #project-path's precedent, because log_path is
//      an ABSOLUTE path and a browser cannot produce one -- a file input yields
//      a basename behind a fabricated prefix, a drop event the same, and the
//      File System Access API a handle with a name and no path. So the
//      registered folders are rendered BESIDE the box to copy from, and nothing
//      here compares what was typed against them: resolve_replay_log reads the
//      registered list fresh on every call and refuses default-deny, and it is
//      the only thing that decides. A page that pre-checked would be a second
//      guard disagreeing with the first.
//
//   2. THE WHOLE MAPPING IS CONFIRMED BEFORE ANYTHING MAY BE PROMOTED (0149
//      decision 2, 0152 decision 3). ReplayMapping.how is carried ONLY so this
//      page can show which mappings a person still has to look at -- THE BACKEND
//      ENFORCES NOTHING ABOUT IT. If the page rendered the table and promoted
//      anyway, a model's guess about which CSV column is which PLC variable
//      could reach a set that drives a real controller, and 0149 decision 2's
//      central promise would be a sentence nothing in the product holds up.
//      That is the state the product is in until this block. The guard lives
//      INSIDE promoteSitlReplayCases and not only on the button's disabled
//      attribute, for the reason postSitlTargets gives about itself.
//
// The confirm pass costs NO model call and no money, which is measured from the
// code rather than hoped: match_columns checks a confirmed mapping FIRST so the
// residual comes back empty, and routes/sitl.py gates the whole model half --
// the summaries, the prompt, the reply and resolve_provider itself -- behind
// `if residual:`. Confirming does not bypass a guard either: check_mappings
// still runs against the same identifier set, because an engineer can mistype a
// name as easily as a model can invent one.

// Whether Stop has been pressed for the import being followed. The page holds
// this itself because the row cannot tell it: cancelling a RUNNING job sets a
// flag the handler reads at its next checkpoint, and until then the row
// truthfully still says `running` (0151 decision 3).
var sitlReplayStopping = false;

// The job Stop would stop, or null when nothing is running. Cleared the moment
// a tick reports a terminal state, which is what keeps the button off the page
// when there is nothing to cancel.
var sitlReplayJobId = null;

// THE BODY of the import now in flight. Held whole rather than re-read from the
// boxes, because the confirmation pass has to re-submit the SAME log path, time
// unit and window as the pass that produced the table (0155 standing obligation
// 1) -- confirming mappings against the columns of one window and then building
// cases from another is exactly the failure that obligation exists to stop, and
// an engineer may well type a different window while reading the table.
var sitlReplaySubmitted = null;

// The last result read, and THE REQUEST THAT PRODUCED IT, kept together so the
// two cannot drift apart. Null until an import has succeeded and its result has
// been read.
var sitlReplayResult = null;

// Said in the page's own words, not the backend's. There is no row state that
// means "stopping" and there deliberately is not one.
var SITL_REPLAY_STOPPING_TEXT =
  "Stopping... the import stops at its next check. It has written nothing to " +
  "any controller and nothing to your stored cases, so there is nothing to " +
  "put back.";

function showSitlReplayCancel(on) {
  var button = el("sitl-replay-cancel");
  if (!button) {
    return;
  }
  button.hidden = !on;
  // A tick must not undo the press (P16M7-07). See showSitlDeployCancel.
  if (on && !sitlReplayStopping) {
    button.disabled = false;
  }
}

// Every tick of the import job, terminal ones included, through
// REPLAY_JOB.onProgress.
//
// It retires the Stop the moment the job stops, and it keeps saying STOPPING
// while a cancel is in flight rather than reporting `cancelled` from the answer
// to its own request. That second half is DEF-66 moved to the page, and 0151
// decision 3 refuses it: a cancelled RUNNING job answers `running` with the
// flag set and turns `cancelled` at its next checkpoint, so the only honest
// thing the page can render from its own request is "stopping".
// The stop reset, in ONE place (P16R-I). The tick's terminal branch and
// REPLAY_JOB.onStopped -- which pollJob runs on every exit -- both call it.
function stopSitlReplayControls() {
  sitlReplayJobId = null;
  sitlReplayStopping = false;
  showSitlReplayCancel(false);
}

function sitlReplayTick(job) {
  if (TERMINAL_STATES.indexOf(job.state) !== -1) {
    stopSitlReplayControls();
    return;
  }

  showSitlReplayCancel(true);

  if (sitlReplayStopping) {
    setStatus(REPLAY_JOB, SITL_REPLAY_STOPPING_TEXT);
  }
}

// ONE CLICK AND NO CONFIRMATION (0155 decision 2), and the ground is 0151
// decision 1's own test rather than a preference: sitl_replay_task writes
// nothing to a controller, nothing to the approved case store, and its own
// result file only at the LAST of its five checkpoints -- so a cancel before
// then leaves no file at all. Nothing is left behind, so there is nothing for a
// confirmation to say. The run's Stop is confirmed because a stopped run leaves
// the controller holding whatever the last completed case wrote; this one is
// not, and the difference is that measurement.
function cancelSitlReplay() {
  var jobId = sitlReplayJobId;
  if (!jobId) {
    return;
  }
  var token = readToken();
  if (!token) {
    setJobError(
      REPLAY_JOB,
      "Paste your session token in section 1 first. It is the value you set " +
      "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
    );
    return;
  }

  var button = el("sitl-replay-cancel");
  if (button) {
    button.disabled = true;
  }
  sitlReplayStopping = true;
  setStatus(REPLAY_JOB, SITL_REPLAY_STOPPING_TEXT);

  postJson(jobCancelUrl(jobId), token, {})
    .then(function (result) {
      if (result.ok) {
        return;
      }
      // The import finished on its own between the press and the ask. That is
      // not a failure of anything and the poller is about to say so.
      if (result.status === 409) {
        return;
      }
      sitlReplayStopping = false;
      if (button) {
        button.disabled = false;
      }
      setJobError(
        REPLAY_JOB, refusalMessage(result, "The backend would not stop this import")
      );
    })
    .catch(function () {
      sitlReplayStopping = false;
      if (button) {
        button.disabled = false;
      }
      setJobError(REPLAY_JOB, "Could not reach the backend to stop this import.");
    });
}

function sitlReplayResultUrl(jobId) {
  return SITL_REPLAY_RESULT_URL.replace("{job_id}", encodeURIComponent(jobId));
}

// A window box that is empty is ABSENCE and not a value. Both window fields are
// optional with a null default, so leaving one out means "from the first row"
// or "to the last row"; sending null instead would be a value the engineer
// never typed, and `extra` is forbidden so there is no third state to invent.
//
// A box holding anything that is not a plain number is sent EXACTLY AS TYPED
// and refused by the backend as a 422 naming the field, on sitlPort's
// precedent. A page that quietly corrected it would be importing a window
// nobody chose -- and a window is the difference between the log this case
// reproduces and a different one.
function sitlReplayWindow(id) {
  var text = sitlText(id);
  if (!text) {
    return null;
  }
  var value = Number(text);
  return text === String(value) ? value : text;
}

// The body of POST /sitl/replay. EVERY KEY IN IT IS ONE SitlReplayRequest
// DECLARES: the model is frozen with `extra` forbidden, so a key that is not
// one of these is a 422 rather than a silent drop.
//
// The three selection fields are the formalizer's and are named ONE AT A TIME
// rather than deleted from a copy of generateBody's, so that a field added
// there later cannot arrive here unnoticed. `replace` is deliberately not among
// them: the cases draft sends it because drafting overwrites a stored document,
// and an import writes no document at all. `budget` is not sent either, exactly
// as the draft does not send it -- omitted, it resolves through a documented
// constant.
//
// DEADBAND IS NOT SENT AT ALL, and that is 0155 decision 1 rather than an
// oversight. It is keyed by CSV column header, and an engineer does not learn a
// single column header until an import has already succeeded and answered with
// `mapping` and `unmapped` -- so there is no honest place on this panel to type
// one. Posting an empty object instead would be a claim to have asked; the
// field's own default already gives exactly that.
function sitlReplayBody(scope, project, panel) {
  var selection = generateBody(scope, project, "");
  var body = {
    project: selection.project,
    node_ids: selection.node_ids,
    strategy: selection.strategy,
    log_path: panel.log_path,
    time_unit: panel.time_unit
  };
  if (panel.window_start_ms !== null) {
    body.window_start_ms = panel.window_start_ms;
  }
  if (panel.window_end_ms !== null) {
    body.window_end_ms = panel.window_end_ms;
  }
  return body;
}

// The three knobs 0155 decision 1 puts on this panel, read from the boxes.
// They are the smallest set that makes every refusal the backend can produce
// recoverable in the product: two refusal sentences tell the engineer to import
// a window and one of them names the millisecond figure to type, and when the
// log's own header does not name a unit it is THIS value that decides how every
// bare number in the time column is read -- a silent factor of a thousand on
// the one axis the feature exists to get right.
function sitlReplayPanelValues() {
  var unit = el("sitl-replay-time-unit");
  return {
    log_path: sitlText("sitl-replay-path"),
    time_unit: unit ? String(unit.value) : "ms",
    window_start_ms: sitlReplayWindow("sitl-replay-window-start"),
    window_end_ms: sitlReplayWindow("sitl-replay-window-end")
  };
}

// The confirmation's body: the request that produced the table on screen, key
// for key, plus the mapping. Copied rather than rebuilt from the boxes, which
// is 0155 standing obligation 1 held in code rather than in a convention.
function sitlReplayConfirmBody(request, mapping) {
  var body = {};
  var keys = Object.keys(request);
  for (var i = 0; i < keys.length; i++) {
    body[keys[i]] = request[keys[i]];
  }
  body.mapping = mapping;
  return body;
}

function clearSitlReplayResult() {
  sitlReplayResult = null;
  renderSitlReplayWarnings([]);
  renderSitlReplayMapping([]);
  renderSitlReplayUnmapped([]);
  renderSitlReplayCases([]);
  var source = el("sitl-replay-source");
  if (source) {
    source.textContent = "";
  }
  syncSitlReplayPromote();
}

// Press Import and watch.
//
// The refusals are startSitlCasesDraft's, plus one about the path box. Written
// out here rather than shared because each writes into ITS OWN journey's error
// box, and the journeys must not overwrite each other's.
//
// The path refusal says nothing about the registered folders and does not
// compare the typed path against them. It fires on an EMPTY box only, which is
// a required field with a minimum length rather than a judgement about where a
// folder is allowed to be -- that judgement is resolve_replay_log's and this
// page does not make a second one.
function startSitlReplay() {
  var token = readToken();
  var resolved = resolveGraphProject();
  var project = resolved.project;
  var scope = el("generate-scope").value;
  var panel = sitlReplayPanelValues();

  setJobError(REPLAY_JOB, "");
  setProgress(REPLAY_JOB, 0);
  clearSitlReplayResult();
  sitlReplayStopping = false;
  sitlReplayJobId = null;
  showSitlReplayCancel(false);

  if (!token) {
    setStatus(REPLAY_JOB, "Not started.");
    setJobError(
      REPLAY_JOB,
      "Paste your session token in section 1 first. It is the value you set " +
      "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
    );
    return;
  }
  if (!panel.log_path) {
    setStatus(REPLAY_JOB, "Not started.");
    setJobError(
      REPLAY_JOB,
      "Enter the full path of the log file to import. It is the whole path, " +
      "starting from the drive, and the folders listed beside the box are " +
      "there to copy from."
    );
    return;
  }
  if (!project) {
    setStatus(REPLAY_JOB, "Not started.");
    setJobError(REPLAY_JOB, resolved.error);
    return;
  }
  if (scope !== SCOPE_WHOLE && !selectedId) {
    setStatus(REPLAY_JOB, "Not started.");
    setJobError(
      REPLAY_JOB,
      "This scope needs something selected. Pick a file or a unit in " +
      "section 3, or choose The whole project in the dropdown in section 4."
    );
    return;
  }

  rememberToken(token);
  var body = sitlReplayBody(scope, project, panel);
  sitlReplaySubmitted = body;
  el("sitl-replay-import").disabled = true;
  setStatus(REPLAY_JOB, "Submitting the log for import...");

  postJson(SITL_REPLAY_URL, token, body)
    .then(function (result) {
      if (!result.ok || !result.payload || !result.payload.id) {
        throw fatal(refusalMessage(result, "The backend answered without a job"));
      }
      sitlReplayJobId = result.payload.id;
      setStatus(
        REPLAY_JOB,
        "Job " + result.payload.id + " accepted. Waiting for progress..."
      );
      pollJob(REPLAY_JOB, result.payload.id, token, 0, 0);
    })
    .catch(function (error) {
      releaseButton(REPLAY_JOB);
      sitlReplayJobId = null;
      setStatus(REPLAY_JOB, "Not started.");
      setJobError(REPLAY_JOB, error.message);
    });
}

// Re-submit the WHOLE table as the engineer's own (0152 decision 3, step 3).
// One action for the whole table and not one per column: a forty-column Scope
// export is one button, not forty.
//
// The body is the previous request with `mapping` added, so the log path, the
// time unit and the window are the same values that produced the table on
// screen -- 0155 standing obligation 1. It is a second job row and a second
// result file, and that is the price of the promise.
function confirmSitlReplayMapping() {
  setJobError(REPLAY_JOB, "");

  if (!sitlReplayResult) {
    setStatus(REPLAY_JOB, "Nothing to confirm.");
    setJobError(
      REPLAY_JOB,
      "There is no imported mapping on screen to confirm. Import a log first."
    );
    return;
  }

  var mapping = readSitlReplayMapping();
  if (!mapping.length) {
    setStatus(REPLAY_JOB, "Nothing to confirm.");
    setJobError(
      REPLAY_JOB,
      "Every variable box is empty, so there is nothing to confirm. Fill in " +
      "the variable each column should be bound to, then confirm the table."
    );
    return;
  }

  var token = readToken();
  if (!token) {
    setStatus(REPLAY_JOB, "Nothing confirmed.");
    setJobError(
      REPLAY_JOB,
      "Paste your session token in section 1 first. It is the value you set " +
      "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
    );
    return;
  }

  rememberToken(token);
  var body = sitlReplayConfirmBody(sitlReplayResult.request, mapping);
  sitlReplaySubmitted = body;
  setProgress(REPLAY_JOB, 0);
  el("sitl-replay-import").disabled = true;
  setStatus(REPLAY_JOB, "Confirming the whole mapping and importing again...");

  // THE TABLE IS CLEARED ONLY ONCE THE JOB IS ACCEPTED (P16M7-03). Clearing it
  // before the post meant a refused pass -- a mistyped variable that
  // check_mappings rejects, which this panel names as an expected answer --
  // left the error box beside an empty panel: the table and everything the
  // engineer had typed were gone, the button then answered "There is no
  // imported mapping on screen to confirm", and the only way back was a fresh
  // import, which is a new job and another model call. The setup editor states
  // the page's rule for exactly this case: a refused save must leave the
  // engineer's typing on screen to correct.
  postJson(SITL_REPLAY_URL, token, body)
    .then(function (result) {
      if (!result.ok || !result.payload || !result.payload.id) {
        throw fatal(refusalMessage(result, "The backend answered without a job"));
      }
      clearSitlReplayResult();
      sitlReplayJobId = result.payload.id;
      setStatus(
        REPLAY_JOB,
        "Job " + result.payload.id + " accepted. Waiting for progress..."
      );
      pollJob(REPLAY_JOB, result.payload.id, token, 0, 0);
    })
    .catch(function (error) {
      releaseButton(REPLAY_JOB);
      sitlReplayJobId = null;
      setStatus(REPLAY_JOB, "Nothing confirmed.");
      setJobError(REPLAY_JOB, error.message);
    });
}

// The three 404s this address answers are told apart BY CODE and not by status
// (0032 decision 1), exactly as the cases pane tells its own two apart. Two of
// them are states rather than failures -- the row has gone, or the file is not
// written yet -- and reporting either in the error box would make an ordinary
// moment look broken. The third means the stored result cannot be read, which
// is a real failure and belongs in the box.
function readSitlReplayResult(jobId) {
  var token = readToken();
  if (!token) {
    return;
  }
  fetch(sitlReplayResultUrl(jobId), { headers: authHeaders(token) })
    .then(readBody)
    .then(function (result) {
      if (result.ok && result.payload) {
        sitlReplayResult = {
          result: result.payload,
          request: sitlReplaySubmitted
        };
        renderSitlReplayResult(result.payload);
        setStatus(REPLAY_JOB, sitlReplayDoneText(sitlReplayResult));
        return;
      }
      var code = result.payload ? result.payload.code : "";
      if (code === "ERR_REPLAY_RESULT_NOT_READY") {
        setStatus(
          REPLAY_JOB,
          "The import finished but its result has not been written yet. " +
          "Press Import again to read it."
        );
        return;
      }
      if (code === "ERR_REPLAY_JOB_NOT_FOUND") {
        setStatus(
          REPLAY_JOB,
          "This import is no longer on record, so there is nothing to read. " +
          "Import the log again."
        );
        return;
      }
      setStatus(REPLAY_JOB, "Imported, but the result could not be read.");
      setJobError(
        REPLAY_JOB,
        refusalMessage(result, "The backend would not report on this import")
      );
    })
    .catch(function () {
      setStatus(REPLAY_JOB, "Imported, but the result could not be read.");
      setJobError(REPLAY_JOB, "Could not reach the backend to read the import.");
    });
}

// What the engineer is being asked to do next, said on the status line. A
// result the page itself confirmed needs no second pass; anything else does,
// and saying which is what makes the inert promote control legible rather than
// mysterious. Read from the page's own record -- the result AND the request
// that produced it -- for the reason everySitlMappingConfirmed gives.
function sitlReplayDoneText(entry) {
  if (everySitlMappingConfirmed(entry)) {
    return (
      "Imported. Every column below is bound to a variable you confirmed, so " +
      "these cases can be promoted."
    );
  }
  return (
    "Imported. Read every row below and correct any variable, then confirm " +
    "the whole mapping -- nothing can be promoted until you have."
  );
}

// ---------------------------------------------------------------------------
// The result view. textContent throughout, never innerHTML.
// ---------------------------------------------------------------------------
//
// The strings here are untrusted by construction and this is the worst case on
// the page: a column header came out of a CSV file the product did not write,
// and a variable name was proposed by a MODEL. There is no sanitiser on this
// page and there must not need to be one (0043).

function renderSitlReplayWarnings(warnings) {
  var list = el("sitl-replay-warnings");
  if (!list) {
    return;
  }
  clear(list);
  for (var i = 0; i < warnings.length; i++) {
    list.appendChild(textNode("li", null, String(warnings[i])));
  }
  list.hidden = warnings.length === 0;
}

function appendSitlReplayMappingRow(body, item) {
  var row = document.createElement("tr");
  row.appendChild(textNode("td", null, String(item.column)));

  var cell = document.createElement("td");
  var input = document.createElement("input");
  input.type = "text";
  input.autocomplete = "off";
  input.spellcheck = false;
  input.value = String(item.var);
  cell.appendChild(input);
  row.appendChild(cell);

  row.appendChild(textNode("td", "sitl-replay-how", String(item.how)));
  body.appendChild(row);
}

// EVERY mapping, with its `how`, and the variable in a box the engineer may
// correct (0152 decision 3, step 2). `how` is what says which rows a person
// still has to look at: `exact` and `normalized` are the tool's own, `model`
// was proposed by a model and checked against the code, and `confirmed` is the
// engineer's own answer coming back.
function renderSitlReplayMapping(mappings) {
  var body = el("sitl-replay-mapping-body");
  var table = el("sitl-replay-mapping");
  var empty = el("sitl-replay-mapping-empty");
  if (!body || !table || !empty) {
    return;
  }

  clear(body);
  for (var i = 0; i < mappings.length; i++) {
    appendSitlReplayMappingRow(body, mappings[i]);
  }
  table.hidden = mappings.length === 0;
  empty.hidden = mappings.length !== 0;
}

// The columns the import bound to NOTHING. They are shown because a column
// missing from the case is the difference between a recording of the machine
// and a recording of part of it, and because binding one is how the engineer
// answers: typing a variable beside it puts it in the confirmed table.
function renderSitlReplayUnmapped(columns) {
  var body = el("sitl-replay-unmapped-body");
  var table = el("sitl-replay-unmapped");
  var empty = el("sitl-replay-unmapped-empty");
  if (!body || !table || !empty) {
    return;
  }

  clear(body);
  for (var i = 0; i < columns.length; i++) {
    var row = document.createElement("tr");
    row.appendChild(textNode("td", null, String(columns[i])));

    var cell = document.createElement("td");
    var input = document.createElement("input");
    input.type = "text";
    input.autocomplete = "off";
    input.spellcheck = false;
    input.value = "";
    cell.appendChild(input);
    row.appendChild(cell);

    body.appendChild(row);
  }
  table.hidden = columns.length === 0;
  empty.hidden = columns.length !== 0;
}

function renderSitlReplayCases(cases) {
  var list = el("sitl-replay-cases");
  if (!list) {
    return;
  }
  clear(list);
  if (!cases.length) {
    list.appendChild(
      textNode("p", "placeholder", "Nothing imported yet.")
    );
    return;
  }
  for (var i = 0; i < cases.length; i++) {
    var row = document.createElement("div");
    row.className = "sitl-case";
    row.appendChild(textNode("span", "sitl-case-id", String(cases[i].id)));
    row.appendChild(
      textNode("span", "sitl-case-reqs", sitlCaseRequirements(cases[i]))
    );
    appendSitlCaseDetail(row, "Sets up", sitlSetupLines(cases[i]));
    appendSitlCaseDetail(row, "Then does", sitlStimulusLines(cases[i]));
    appendSitlCaseDetail(row, "Expects", sitlExpectationLines(cases[i]));
    list.appendChild(row);
  }
}

function renderSitlReplayResult(result) {
  renderSitlReplayWarnings((result && result.warnings) || []);
  renderSitlReplayMapping((result && result.mapping) || []);
  renderSitlReplayUnmapped((result && result.unmapped) || []);
  renderSitlReplayCases((result && result.cases) || []);

  var source = el("sitl-replay-source");
  if (source) {
    source.textContent = result && result.source ? String(result.source) : "";
  }

  syncSitlReplayPromote();
}

// What is on screen, read back. A row whose variable box is EMPTY is left out
// rather than sent with an empty name: check_mappings measures every mapping
// against the identifiers the selected code actually declares, and "" is not
// one of them, so sending it would turn a column the engineer chose to leave
// alone into a refusal of the whole import. A column left out simply returns to
// the residual, where the tool matches it again and the model proposes for what
// is left.
//
// `how` is sent as `confirmed` because that is what the act means. It is not
// what decides: match_columns stamps `confirmed` on every column that arrives
// on the request, whatever this page sends.
function readSitlReplayMapping() {
  var mapping = [];
  var ids = ["sitl-replay-mapping-body", "sitl-replay-unmapped-body"];
  for (var t = 0; t < ids.length; t++) {
    var body = el(ids[t]);
    if (!body) {
      continue;
    }
    var rows = body.getElementsByTagName("tr");
    for (var i = 0; i < rows.length; i++) {
      var cells = rows[i].getElementsByTagName("td");
      var inputs = rows[i].getElementsByTagName("input");
      if (!cells.length || !inputs.length) {
        continue;
      }
      var name = String(inputs[0].value).trim();
      if (!name) {
        continue;
      }
      mapping.push({
        column: String(cells[0].textContent),
        "var": name,
        how: "confirmed"
      });
    }
  }
  return mapping;
}

// 0152 decision 3, step 4, AND THE SAFETY PROPERTY THIS PANEL EXISTS FOR.
//
// THE WORD `confirmed` IS A PERSON'S WORD (0167 decision 3). This reads the
// confirmation THIS PAGE RECORDED -- the mapping it sent on the request that
// produced the result on screen -- and never the payload's `how` alone. A
// first pass sends no mapping, so nothing a first pass returns can be promoted
// whatever its rows say; a confirm pass sends the whole table, and a result is
// promotable only when every row's column is one the person confirmed, bound
// to the variable they typed -- as typed, or filled in with a program prefix,
// which is the one rewrite the tool makes to a confirmed binding (0164) -- and
// reads `confirmed`. Until 0167 the backend could serve a model-written
// `confirmed` and this function believed it (P16M7-01).
//
// A result carrying one `exact`, `normalized` or `model` mapping cannot be
// promoted. Nor can a result with NO mappings at all: an import that bound no
// column builds a case that asserts nothing about the machine and drives
// nothing on it, and promoting one would put a case into the approved set that
// a run would execute for no effect.
function everySitlMappingConfirmed(entry) {
  var result = entry ? entry.result : null;
  var request = entry ? entry.request : null;
  var mappings = (result && result.mapping) || [];
  var confirmed = (request && request.mapping) || [];
  if (!mappings.length) {
    return false;
  }
  if (!confirmed.length) {
    return false;
  }
  var typed = {};
  for (var c = 0; c < confirmed.length; c++) {
    typed[String(confirmed[c].column)] = String(confirmed[c]["var"]);
  }
  for (var i = 0; i < mappings.length; i++) {
    var column = String(mappings[i].column);
    if (!Object.prototype.hasOwnProperty.call(typed, column)) {
      return false;
    }
    if (!sitlVarCameBack(typed[column], String(mappings[i]["var"]))) {
      return false;
    }
    if (String(mappings[i].how) !== "confirmed") {
      return false;
    }
  }
  return true;
}

// The person's own answer coming back: as typed, or filled in. qualify_name
// has three outcomes and two of them return the name unchanged; the third
// writes a program prefix in front of it and leaves the rest untouched, so
// `nCount` comes back `MAIN.nCount` and `fbPump.Q` comes back `MAIN.fbPump.Q`.
// Anything else is not the answer the person gave.
function sitlVarCameBack(typed, served) {
  if (served === typed) {
    return true;
  }
  var suffix = "." + typed;
  return (
    served.length > suffix.length &&
    served.slice(served.length - suffix.length) === suffix
  );
}

// The DISPLAY half only. The button is greyed when the result on screen may not
// be promoted, and the real refusal is in promoteSitlReplayCases, because a
// disabled attribute can be cleared from a console.
function syncSitlReplayPromote() {
  var button = el("sitl-replay-promote");
  if (!button) {
    return;
  }
  button.disabled = !everySitlMappingConfirmed(sitlReplayResult);
}

// ---------------------------------------------------------------------------
// The promote: 0152 decision 2's append and renumber, which P16-I3 left here
// ---------------------------------------------------------------------------

// CASE_ID_FORMAT's shape, and the one place this page writes a case id. The
// backend's format is "CASE-{index:03d}" counting from 1, which zero-pads to
// three digits and does not truncate beyond them -- a hundredth case reads
// CASE-100 and a thousandth CASE-1000.
function sitlCaseId(index) {
  var text = String(index);
  while (text.length < 3) {
    text = "0" + text;
  }
  return "CASE-" + text;
}

// The next id to hand out, and "next" means AFTER THE HIGHEST ALREADY USED
// rather than the lowest gap. Both readings are collision-free; this one is the
// reading 0152 decision 2's own stated purpose picks -- "so a set stays sorted
// the way it reads". An appended case goes at the END of the document, so
// giving it a number that filled an earlier gap would leave the document
// reading 001, 003, 002. Decided in flight under master plan 6.4, and the pin
// is test_ui_sitl_replay.py's renumber selection, which asserts both halves.
//
// An id that is not in that shape at all -- a hand-typed name -- contributes no
// number here, and appendSitlReplayCases still treats it as taken, so a literal
// CASE-004 typed into the editor cannot be handed out a second time.
function nextSitlCaseIndex(cases) {
  var highest = 0;
  for (var i = 0; i < cases.length; i++) {
    var match = /^CASE-(\d+)$/.exec(String(cases[i] && cases[i].id));
    if (match) {
      var index = Number(match[1]);
      if (index > highest) {
        highest = index;
      }
    }
  }
  return highest + 1;
}

// A shallow copy, so renumbering does not rewrite the id of the case still
// being rendered above. Only `id` changes and nothing nested is touched.
function copySitlCase(item) {
  var copy = {};
  var keys = Object.keys(item);
  for (var i = 0; i < keys.length; i++) {
    copy[keys[i]] = item[keys[i]];
  }
  return copy;
}

// APPEND, not replace (0152 decision 2, rule 1). An import adds its case to the
// document the editor is already holding; an engineer who wants the import
// alone can clear the editor first.
//
// RENUMBER on append (rule 2). Both cases are CASE-001 when they arrive --
// replay.py builds one case and numbers it from 1, and a drafted set's first
// case is numbered from 1 too -- and NOTHING IN THE BACKEND REFUSES THE
// COLLISION. A run keeps one recording per case id, so a set carrying the same
// id twice reports both results while losing one recording. That is DEF-67,
// owned by P16-M; this page does not create the shape, and rule 3's refusal --
// built at P16-I3 and reached through the save this promote posts through --
// is the belt to this renumbering's braces.
function appendSitlReplayCases(doc, imported) {
  var cases = ((doc && doc.cases) || []).slice();
  var taken = {};
  var i;
  for (i = 0; i < cases.length; i++) {
    taken[String(cases[i] && cases[i].id)] = true;
  }

  var index = nextSitlCaseIndex(cases);
  for (i = 0; i < imported.length; i++) {
    var id = sitlCaseId(index);
    while (Object.prototype.hasOwnProperty.call(taken, id)) {
      index += 1;
      id = sitlCaseId(index);
    }
    var copy = copySitlCase(imported[i]);
    copy.id = id;
    taken[id] = true;
    index += 1;
    cases.push(copy);
  }

  doc.cases = cases;
  return doc;
}

// source becomes a COMPOSED value carrying BOTH halves (0152 decision 2).
// SitlCaseSet.source is stamped by the caller and must name something a reader
// can go and look at (0094 decision 5), and a set holding a drafted case and an
// imported one has two such things -- GET /jobs/{job_id} resolves either half.
// Keeping whichever was there first would make the field lie about the other
// half's cases.
//
// De-duplicated, so promoting the same import twice does not grow the field
// without adding a reference anyone could follow.
//
// JOINED WITH A SEMICOLON AND A SPACE, AND SPLIT ON THE SAME, which is not a
// cosmetic choice: a job reference carries no space but the default source of a
// set typed into the box on this page is an English sentence that does. Split
// on a bare space, that sentence would be shredded into words and its repeated
// ones dropped by the de-duplication -- a field silently rewritten into
// something nobody wrote. A whole part is the unit here.
function composeSitlCaseSource(existing, added) {
  var parts = String(existing || "").split("; ");
  var kept = [];
  var i;
  for (i = 0; i < parts.length; i++) {
    if (parts[i] && kept.indexOf(parts[i]) === -1) {
      kept.push(parts[i]);
    }
  }
  if (added && kept.indexOf(String(added)) === -1) {
    kept.push(String(added));
  }
  return kept.join("; ");
}

// THE GUARD IS HERE, in the function that acts, and not only on the button's
// disabled attribute (0152 decision 3, step 4). A disabled attribute is a
// display property and can be cleared from a console; this cannot.
//
// It posts through saveSitlCases -- the SAME control P16-I3 drew -- so it
// inherits that row's duplicate-id refusal and its rule that a save always
// stores a draft, rather than writing a second copy of either. write_reviewed
// keeps its single caller.
function promoteSitlReplayCases() {
  setJobError(REPLAY_JOB, "");

  if (!sitlReplayResult || !everySitlMappingConfirmed(sitlReplayResult)) {
    setStatus(REPLAY_JOB, "Not promoted.");
    setJobError(
      REPLAY_JOB,
      "These cases cannot be promoted yet. Every column has to be bound to a " +
      "variable you have confirmed -- a binding the tool or the model proposed " +
      "is a guess about which column is which variable, and a case built on a " +
      "guess is run against your controller as confidently as one built on an " +
      "answer. Correct any variable below, then confirm the whole mapping."
    );
    return;
  }

  var imported = sitlReplayResult.result.cases || [];
  if (!imported.length) {
    setStatus(REPLAY_JOB, "Not promoted.");
    setJobError(REPLAY_JOB, "This import built no cases, so there is nothing to promote.");
    return;
  }

  var doc = readEditedSitlCases();
  if (!doc) {
    setStatus(REPLAY_JOB, "Not promoted.");
    sitlCasesEditorRefusal();
    return;
  }

  appendSitlReplayCases(doc, imported);
  doc.source = composeSitlCaseSource(doc.source, sitlReplayResult.result.source);
  el("sitl-cases-editor").value = JSON.stringify(doc, null, 2);

  // THE STATUS CLAIMS THE ACT AND NEVER THE OUTCOME, and the difference is not
  // pedantic. saveSitlCases below can REFUSE -- the cases already in the editor
  // may share an id with each other, which the renumber cannot prevent because
  // it only renumbers what this import appends -- and it can fail on the wire.
  // Both land in the CASES journey's error box. A line here saying "saved as a
  // draft" would then be a second panel reporting a success next to the panel
  // reporting the refusal, which is DEF-34's display that lies. So this says
  // what was actually done at this moment and points at the panel that owns the
  // answer.
  setStatus(
    REPLAY_JOB,
    "Added to the cases below and sent to be stored as a draft -- the cases " +
    "panel says whether it was. Read them and approve them before running: an " +
    "imported case asserts nothing until you add what the machine should read " +
    "back."
  );
  saveSitlCases();
}

// ---------------------------------------------------------------------------
// THE REGISTERED MYSQL CONNECTIONS (P17-E4, record 0187)
// ---------------------------------------------------------------------------
//
// The page control for the list P17-A declared (0177 decision 7), a copy of the
// simulator-target editor function for function: it is the one editor on this
// page whose entries carry a name and several fields. NOTHING HERE CONNECTS TO
// A DATABASE. A registered connection is read by the introspection command
// typed at a command prompt (0186 decision 1); this panel only edits the list
// that command reads.
//
// It carries the target editor's two properties, for the same two reasons:
//
//   1. The list is replaced WHOLE by POST /config/mysql, so removing a
//      connection is saving the list without it.
//   2. Save is INERT until a read has succeeded (0146 decision 3, 0152
//      decision 5). mysqlRegistered stays null until then and
//      postMysqlConnections refuses to send while it is, so a page whose read
//      failed cannot save an empty list over a registered one.
//
// The confirmation has three lists, added, removed and changed (0187 Q2): a
// connection re-pointed from one server to another keeps its name and is
// neither added nor removed.
//
// The credential box takes a NAME only (0090 decision 5); no password moves
// through this page and nothing here reads the credential store. The port
// prefill lives in the served markup, so this file holds no copy of it (0177
// determination 4). Nothing here is a journey: the status and error paragraphs
// follow #provider-error's plain-textContent idiom.

// The list as the backend last confirmed it, or NULL when no read has
// succeeded. Null and [] are different states, and only [] may be saved.
var mysqlRegistered = null;

// The list the confirmation is showing, held between opening it and pressing
// Yes. What is sent is this array and never a re-read of the editor, which
// would let an edit made while the confirmation was open be saved unseen.
var pendingMysqlConnections = null;

function setMysqlStatus(text) {
  var node = el("mysql-status");
  if (node) {
    node.textContent = text;
  }
}

function setMysqlError(text) {
  var node = el("mysql-error");
  if (node) {
    node.textContent = text;
  }
}

// What the engineer typed, verbatim. A cleared box is posted cleared and the
// backend refuses it as a 422 naming the field.
function mysqlText(id) {
  var node = el(id);
  return node ? String(node.value).trim() : "";
}

// MysqlConnection.port is a STRICT int, so sitlPort's rule is copied: a box
// holding a whole number is sent as a number and anything else exactly as it
// was typed, for the backend to refuse.
function mysqlPort(raw) {
  return /^[0-9]+$/.test(raw) ? Number(raw) : raw;
}

function mysqlNames(connections) {
  var names = [];
  for (var i = 0; i < connections.length; i++) {
    names.push(String(connections[i].name));
  }
  return names;
}

// The five fields that say where a connection points, in the introspection
// command's own list-line form (0186 decision 20), so the engineer meets one
// format in both places. Two entries with the same name whose addresses differ
// are the same connection re-pointed.
function mysqlAddress(connection) {
  return [
    "host=" + String(connection.host),
    "port=" + String(connection.port),
    "database=" + String(connection.database),
    "user=" + String(connection.user),
    "credential=" + String(connection.credential_name)
  ].join(" ");
}

function mysqlFind(connections, name) {
  for (var i = 0; i < connections.length; i++) {
    if (String(connections[i].name) === name) {
      return connections[i];
    }
  }
  return null;
}

// Every field of every entry, in DOM text nodes: each is a string an engineer
// typed that came back off disk, and there is no sanitiser on this page (0043).
function renderMysqlRegistered(connections) {
  var body = el("mysql-registered-body");
  var table = el("mysql-registered");
  var empty = el("mysql-registered-empty");
  if (!body || !table || !empty) {
    return;
  }

  clear(body);
  for (var i = 0; i < connections.length; i++) {
    var connection = connections[i];
    var row = document.createElement("tr");
    row.appendChild(textNode("td", null, String(connection.name)));
    row.appendChild(textNode("td", null, String(connection.host)));
    row.appendChild(textNode("td", null, String(connection.port)));
    row.appendChild(textNode("td", null, String(connection.database)));
    row.appendChild(textNode("td", null, String(connection.user)));
    row.appendChild(textNode("td", null, String(connection.credential_name)));
    body.appendChild(row);
  }

  // An empty list is the ordinary state of a fresh install; the sentence
  // beside it says what empty means rather than drawing it as an error.
  table.hidden = connections.length === 0;
  empty.hidden = connections.length !== 0;
}

function appendMysqlEditorRow(connection) {
  var body = el("mysql-editor-body");
  if (!body) {
    return;
  }

  var row = document.createElement("tr");
  var fields = ["name", "host", "port", "database", "user", "credential_name"];
  for (var i = 0; i < fields.length; i++) {
    var cell = document.createElement("td");
    var input = document.createElement("input");
    input.type = "text";
    input.autocomplete = "off";
    input.spellcheck = false;
    input.value = String(connection[fields[i]]);
    cell.appendChild(input);
    row.appendChild(cell);
  }

  var last = document.createElement("td");
  var remove = document.createElement("button");
  remove.type = "button";
  remove.className = "secondary";
  remove.textContent = "Remove";
  remove.addEventListener("click", function () {
    row.parentNode.removeChild(row);
    syncMysqlEditorEmptiness();
  });
  last.appendChild(remove);
  row.appendChild(last);

  body.appendChild(row);
}

// An editor holding no rows would save an empty list. That is allowed and it
// is still a change nobody should make by accident, so it is said on screen
// and again in the confirmation.
function syncMysqlEditorEmptiness() {
  var body = el("mysql-editor-body");
  var table = el("mysql-editor");
  var empty = el("mysql-editor-empty");
  if (!body || !table || !empty) {
    return;
  }
  var rows = body.getElementsByTagName("tr").length;
  table.hidden = rows === 0;
  empty.hidden = rows !== 0;
}

function renderMysqlEditor(connections) {
  var body = el("mysql-editor-body");
  if (!body) {
    return;
  }
  clear(body);
  for (var i = 0; i < connections.length; i++) {
    appendMysqlEditorRow(connections[i]);
  }
  syncMysqlEditorEmptiness();
}

// The body the editor would send, built from WHAT IS ON SCREEN. A row the
// engineer deleted is simply absent from it, because the POST replaces the
// list whole and absence IS the removal. Verbatim and not validated here: the
// backend judges every field.
function readMysqlEditor() {
  var body = el("mysql-editor-body");
  var connections = [];
  if (!body) {
    return connections;
  }

  var rows = body.getElementsByTagName("tr");
  for (var i = 0; i < rows.length; i++) {
    var inputs = rows[i].getElementsByTagName("input");
    if (inputs.length < 6) {
      continue;
    }
    connections.push({
      name: String(inputs[0].value).trim(),
      host: String(inputs[1].value).trim(),
      port: mysqlPort(String(inputs[2].value).trim()),
      database: String(inputs[3].value).trim(),
      user: String(inputs[4].value).trim(),
      credential_name: String(inputs[5].value).trim()
    });
  }
  return connections;
}

function renderMysqlConfig(view) {
  var connections = view && view.connections ? view.connections : [];
  mysqlRegistered = connections;
  renderMysqlRegistered(connections);
  renderMysqlEditor(connections);
  var save = el("mysql-save");
  if (save) {
    save.disabled = false;
  }
}

// A read that failed, was refused, or never ran leaves the page not knowing
// what the list holds. Save goes back to inert and STAYS there until a read
// succeeds, which is why mysqlRegistered is set to null and not to [].
function forgetMysqlConfig() {
  mysqlRegistered = null;
  var save = el("mysql-save");
  if (save) {
    save.disabled = true;
  }
}

function mysqlTokenMissing() {
  setMysqlStatus("Not loaded.");
  setMysqlError(
    "Paste your session token in section 1 first. It is the value you set " +
    "in AUTOMATIONAI_IPC_TOKEN when you started the backend."
  );
}

function loadMysqlConnections() {
  var token = readToken();
  if (!token) {
    forgetMysqlConfig();
    mysqlTokenMissing();
    return;
  }

  setMysqlError("");
  setMysqlStatus("Reading the registered connections...");

  fetch(CONFIG_MYSQL_URL, { headers: authHeaders(token) })
    .then(readBody)
    .then(function (result) {
      if (result.ok && result.payload) {
        renderMysqlConfig(result.payload);
        setMysqlStatus(
          "This is what is registered now. Editing below changes nothing " +
          "until you save."
        );
        return;
      }
      forgetMysqlConfig();
      setMysqlStatus("Not loaded.");
      setMysqlError(
        refusalMessage(result, "The backend refused to read the registered connections")
      );
    })
    .catch(function () {
      forgetMysqlConfig();
      setMysqlStatus("Not loaded.");
      setMysqlError(
        "Could not reach the backend to read the registered connections. " +
        "Nothing has been changed."
      );
    });
}

// THE ONE PLACE THAT SENDS, and the guard that makes Save inert lives HERE
// rather than only on the button's disabled attribute, which is a display
// property and can be cleared from a console. The check is on mysqlRegistered,
// which is null until a read has succeeded.
function postMysqlConnections(connections) {
  if (mysqlRegistered === null) {
    setMysqlStatus("Not saved.");
    setMysqlError(
      "Nothing has been sent. The registered list has not been read yet, so " +
      "the tool cannot tell an empty list from a list it failed to read -- " +
      "and saving would replace whatever is registered with what is on " +
      "screen. Press Read the registered connections first."
    );
    return;
  }

  var token = readToken();
  if (!token) {
    mysqlTokenMissing();
    return;
  }

  rememberToken(token);
  setMysqlError("");
  setMysqlStatus("Saving the list...");

  postJson(CONFIG_MYSQL_URL, token, { connections: connections })
    .then(function (result) {
      if (result.ok && result.payload) {
        // Re-rendered from what the backend answered with, never from what
        // was sent: the answer is what the command will read.
        renderMysqlConfig(result.payload);
        setMysqlStatus("Saved. This is what is registered now.");
        return;
      }
      // The editor is deliberately NOT re-rendered here: a refused save
      // leaves the engineer's typing on screen to correct.
      setMysqlStatus("Not saved. The registered list is unchanged.");
      setMysqlError(refusalMessage(result, "The backend refused the list"));
    })
    .catch(function () {
      setMysqlStatus("Not saved. The registered list is unchanged.");
      setMysqlError("Could not reach the backend to save the registered connections.");
    });
}

function hideMysqlConfirm() {
  var panel = el("mysql-confirm");
  if (panel) {
    panel.hidden = true;
  }
  pendingMysqlConnections = null;
}

function appendMysqlChanges(listId, lines) {
  var list = el(listId);
  if (!list) {
    return;
  }
  clear(list);
  if (!lines.length) {
    list.appendChild(textNode("li", null, "nothing"));
    return;
  }
  for (var i = 0; i < lines.length; i++) {
    list.appendChild(textNode("li", null, lines[i]));
  }
}

// Names what changes BY NAME, against the list the backend last confirmed, in
// three lists (0187 Q2). Changed means the name stays and any of host, port,
// database, user or credential name differs.
function showMysqlConfirm() {
  setMysqlError("");

  if (mysqlRegistered === null) {
    setMysqlStatus("Not saved.");
    setMysqlError(
      "Nothing has been sent. The registered list has not been read yet, so " +
      "there is nothing to compare what is on screen against. Press Read " +
      "the registered connections first."
    );
    return;
  }

  var wanted = readMysqlEditor();
  var after = mysqlNames(wanted);
  var added = [];
  var removed = [];
  var changed = [];
  var i;

  for (i = 0; i < wanted.length; i++) {
    var was = mysqlFind(mysqlRegistered, String(wanted[i].name));
    if (!was) {
      added.push(String(wanted[i].name) + " -- " + mysqlAddress(wanted[i]));
    } else if (mysqlAddress(was) !== mysqlAddress(wanted[i])) {
      changed.push(
        String(wanted[i].name) + " -- was " + mysqlAddress(was) +
        ", would become " + mysqlAddress(wanted[i])
      );
    }
  }
  for (i = 0; i < mysqlRegistered.length; i++) {
    var wasName = String(mysqlRegistered[i].name);
    if (after.indexOf(wasName) === -1) {
      removed.push(wasName + " -- " + mysqlAddress(mysqlRegistered[i]));
    }
  }

  appendMysqlChanges("mysql-confirm-added", added);
  appendMysqlChanges("mysql-confirm-removed", removed);
  appendMysqlChanges("mysql-confirm-changed", changed);

  pendingMysqlConnections = wanted;
  var panel = el("mysql-confirm");
  if (panel) {
    panel.hidden = false;
  }
  setMysqlStatus(
    wanted.length
      ? "Read what is changing below, then confirm."
      : "This would leave nothing registered, so the command would have " +
        "nothing to read. Read what is changing below, then confirm."
  );
}

function mysqlSaveConfirmed() {
  var connections = pendingMysqlConnections;
  hideMysqlConfirm();
  if (!connections) {
    return;
  }
  postMysqlConnections(connections);
}

function addMysqlConnection() {
  // Verbatim, and not validated here: what the engineer typed is what is
  // posted and what the backend judges.
  appendMysqlEditorRow({
    name: mysqlText("mysql-new-name"),
    host: mysqlText("mysql-new-host"),
    port: mysqlText("mysql-new-port"),
    database: mysqlText("mysql-new-database"),
    user: mysqlText("mysql-new-user"),
    credential_name: mysqlText("mysql-new-credential")
  });
  syncMysqlEditorEmptiness();

  // Five boxes are cleared because they name one connection. The port box is
  // LEFT AS TYPED: restoring it would need a copy of the prefill in this file,
  // and it lives in the served markup so that no such copy exists.
  var boxes = [
    el("mysql-new-name"),
    el("mysql-new-host"),
    el("mysql-new-database"),
    el("mysql-new-user"),
    el("mysql-new-credential")
  ];
  for (var i = 0; i < boxes.length; i++) {
    if (boxes[i]) {
      boxes[i].value = "";
    }
  }

  // A confirmation opened before this row was added would send a list that no
  // longer matches what is on screen.
  hideMysqlConfirm();
  setMysqlError("");
  setMysqlStatus(
    "Added to the list below. Nothing is saved until you press Save."
  );
}

function start() {
  restoreSettings();

  var button = el("ingest");
  if (button) {
    button.addEventListener("click", startIngest);
  }

  // Step 2 -- the registered MySQL connections (P17-E4, record 0187). The list
  // loads when the panel is OPENED rather than at start-up, because a start-up
  // read would fire before a token is pasted: the target panel's shape. Save
  // opens the confirmation, and only #mysql-confirm-yes reaches the one
  // function that sends.
  var mysqlPanel = el("mysql-panel");
  if (mysqlPanel) {
    mysqlPanel.addEventListener("toggle", function () {
      if (mysqlPanel.open) {
        loadMysqlConnections();
      }
    });
  }

  var mysqlLoad = el("mysql-load");
  if (mysqlLoad) {
    mysqlLoad.addEventListener("click", loadMysqlConnections);
  }

  var mysqlAdd = el("mysql-add");
  if (mysqlAdd) {
    mysqlAdd.addEventListener("click", addMysqlConnection);
  }

  var mysqlSave = el("mysql-save");
  if (mysqlSave) {
    mysqlSave.addEventListener("click", showMysqlConfirm);
  }

  var mysqlYes = el("mysql-confirm-yes");
  if (mysqlYes) {
    mysqlYes.addEventListener("click", mysqlSaveConfirmed);
  }

  // The way out that writes nothing (0043 decision 1, property 4).
  var mysqlNo = el("mysql-confirm-no");
  if (mysqlNo) {
    mysqlNo.addEventListener("click", function () {
      hideMysqlConfirm();
      setMysqlStatus(
        "Cancelled. Nothing was sent and the registered list is unchanged."
      );
    });
  }

  var field = el("token");
  if (field) {
    field.addEventListener("change", function () {
      rememberToken(readToken());
    });
  }

  var load = el("load-graph");
  if (load) {
    load.addEventListener("click", loadGraph);
  }

  var size = el("window-size");
  if (size) {
    size.addEventListener("change", function () {
      remember(WINDOW_SIZE_STORAGE_KEY, size.value);
      if (selectedId && graph.byId[selectedId]) {
        loadSource(graph.byId[selectedId]);
      }
    });
  }

  // The diagram (P3-B2). The stored preference decides the opening view, and
  // anything other than the "on" literal -- absence, garbage, a storage that
  // throws -- leaves the tree showing.
  var view = el("graph-view");
  if (view) {
    view.checked = recallView();
    setDiagramView(view.checked);
    view.addEventListener("change", function () {
      rememberView(view.checked);
      setDiagramView(view.checked);
    });
  }

  var whole = el("graph-whole-project");
  if (whole) {
    whole.addEventListener("click", showWholeProject);
  }

  // The prompt box (P3-C). The scope control is deliberately not restored
  // from storage -- 0042 decision 6 -- so it opens on the backend's own
  // default every time.
  var generate = el("generate-run");
  if (generate) {
    generate.addEventListener("click", startGenerate);
  }

  // Checking the change (P13-H2, records 0102 decision 3 and 0103 decision 2).
  // The checkbox opens on the STORED preference, and the comparison inside
  // recallAutoCheck is written so that absence, garbage and a storage that
  // throws all leave it CHECKED -- the opposite direction to the graph-view
  // control above, and deliberately so: failing to the checking state costs a
  // model call, and failing the other way silently stops checking a change
  // before it is written into an engineer's files.
  var verifyAuto = el("verify-auto");
  if (verifyAuto) {
    verifyAuto.checked = recallAutoCheck();
    verifyAuto.addEventListener("change", function () {
      rememberAutoCheck(verifyAuto.checked);
    });
  }

  // The manual trigger, which the automatic path calls too -- one function,
  // one place for a bug to live. It reads reviewJobId rather than a field:
  // there is no input into which a job id can be typed, for the reason the
  // note over reviewJobId gives.
  var verifyRun = el("verify-run");
  if (verifyRun) {
    verifyRun.addEventListener("click", function () {
      startVerification(reviewJobId);
    });
  }

  // The requirements list (P13-H, record 0101 decisions 3, 4 and 7). Four
  // controls, and the two write ones are deliberately separate handlers:
  // approve is not save with a flag set, it is its own action that shows the
  // whole document first.
  //
  // NOT fetched at start-up, for the reason the provider panel below gives:
  // a fetch here would fire before the operator has pasted a token into
  // section 1 and would report a 401 nobody asked for. The editor is seeded
  // with an empty document instead, so the box shows the shape to fill in
  // rather than being blank, and the status line says plainly that nothing
  // has been read from the store yet.
  var requirementsDraft = el("requirements-draft");
  if (requirementsDraft) {
    requirementsDraft.addEventListener("click", startRequirementsDraft);
  }

  // The fifth journey's button (P14-H). Its own handler and its own
  // descriptor, for the reason FORMALIZE_JOB states: this press must not
  // release the extraction button above it.
  var requirementsFormalize = el("requirements-formalize");
  if (requirementsFormalize) {
    requirementsFormalize.addEventListener("click", startFormalize);
  }

  var requirementsLoad = el("requirements-load");
  if (requirementsLoad) {
    requirementsLoad.addEventListener("click", function () {
      loadRequirements("Loaded.");
    });
  }

  var requirementsSave = el("requirements-save");
  if (requirementsSave) {
    requirementsSave.addEventListener("click", saveRequirements);
  }

  var requirementsApprove = el("requirements-approve");
  if (requirementsApprove) {
    requirementsApprove.addEventListener("click", showRequirementsConfirm);
  }

  var requirementsYes = el("requirements-confirm-yes");
  if (requirementsYes) {
    requirementsYes.addEventListener("click", approveConfirmed);
  }

  var requirementsNo = el("requirements-confirm-no");
  if (requirementsNo) {
    requirementsNo.addEventListener("click", function () {
      hideRequirementsConfirm();
      setStatus(REQUIREMENTS_JOB, "Not approved.");
    });
  }

  if (el("requirements-editor")) {
    renderRequirements(emptyRequirementSet());
    setStatus(
      REQUIREMENTS_JOB,
      "Not loaded yet. Press Reload the stored list to read what is stored."
    );
  }

  // The provider panel (P13-B, record 0090). Loaded when it is OPENED rather
  // than at start-up, for two reasons: the panel is closed by default, and a
  // fetch at start-up would fire before the user has pasted a token in
  // section 1 and would report a 401 nobody asked for. Saving is its own
  // control -- nothing here writes until the button is pressed.
  var providerPanel = el("provider-panel");
  if (providerPanel) {
    providerPanel.addEventListener("toggle", function () {
      if (providerPanel.open) {
        loadProviderConfig();
      }
    });
  }

  var providerSave = el("provider-save");
  if (providerSave) {
    providerSave.addEventListener("click", saveProviderConfig);
  }

  // The verification settings panel (P14-F2, record 0111), wired exactly as
  // the provider panel above: loaded when OPENED rather than at start-up, so
  // no fetch fires before a token has been pasted in section 1.
  var verificationSettings = el("verification-settings");
  if (verificationSettings) {
    verificationSettings.addEventListener("toggle", function () {
      if (verificationSettings.open) {
        loadVerificationSettings();
      }
    });
  }

  var verificationSettingsSave = el("verification-settings-save");
  if (verificationSettingsSave) {
    verificationSettingsSave.addEventListener("click", saveVerificationSettings);
  }

  // P9-G4: seeing the exact text. A separate control with its own handler --
  // it shares no promise with the generation, so a rendering fault here can
  // never cost a generation.
  var contextText = el("context-text-run");
  if (contextText) {
    contextText.addEventListener("click", showContextText);
  }

  // Staleness, wired to every input that changes what would be sent. Without
  // these the pane would keep displaying code the current settings would no
  // longer send, and 0075 decision 4 declined the page-guesses option
  // precisely because a display that lies is worse than one that says
  // nothing -- a stale panel is that same failure with a different cause.
  // The tree listener is on the container rather than each row because rows
  // are rebuilt on every load; selection changes `selectedId`, which the
  // scope control reads.
  var stalePrompt = el("prompt");
  if (stalePrompt) {
    stalePrompt.addEventListener("input", invalidateContextTextIfStale);
  }
  var staleScope = el("generate-scope");
  if (staleScope) {
    staleScope.addEventListener("change", invalidateContextTextIfStale);
  }
  var staleTree = el("tree");
  if (staleTree) {
    staleTree.addEventListener("click", invalidateContextTextIfStale);
  }

  // Review and apply (P3-C2). Four controls, and the two that matter are
  // separated by the confirm step deliberately: nothing between Compare and
  // Apply writes anything, and nothing writes until apply-go.
  var compare = el("diff-run");
  if (compare) {
    compare.addEventListener("click", fetchDiff);
  }

  var apply = el("apply-run");
  if (apply) {
    apply.addEventListener("click", showConfirm);
  }

  var confirmGo = el("apply-go");
  if (confirmGo) {
    confirmGo.addEventListener("click", applyConfirmed);
  }

  // The way out that writes nothing (0043 decision 1, property 4).
  var confirmCancel = el("apply-cancel");
  if (confirmCancel) {
    confirmCancel.addEventListener("click", function () {
      hideConfirm();
      setDiffStatus("Cancelled. Nothing has been written to your files.");
    });
  }

  // Section 6 -- the simulator setup panel (P16-I, record 0146).
  //
  // The list is loaded when the panel is OPENED, on #provider-panel's and
  // #verification-settings' precedent and for the reason both give: a fetch
  // at start-up would fire before a token has been pasted into section 1 and
  // would report a 401 nobody asked for. The same read is on its own button
  // beside the connection test, so an engineer who only wants to test a
  // target does not have to open a settings fold to fill the picker.
  //
  // Save and the confirmation are deliberately SEPARATE handlers: pressing
  // Save opens the panel that names what changes, and only #sitl-confirm-yes
  // reaches the one function that sends.
  var sitlPanel = el("sitl-targets");
  if (sitlPanel) {
    sitlPanel.addEventListener("toggle", function () {
      if (sitlPanel.open) {
        loadSitlTargets();
      }
    });
  }

  var sitlLoad = el("sitl-load");
  if (sitlLoad) {
    sitlLoad.addEventListener("click", loadSitlTargets);
  }

  var sitlAdd = el("sitl-add");
  if (sitlAdd) {
    sitlAdd.addEventListener("click", addSitlTarget);
  }

  var sitlSave = el("sitl-save");
  if (sitlSave) {
    sitlSave.addEventListener("click", showSitlConfirm);
  }

  var sitlYes = el("sitl-confirm-yes");
  if (sitlYes) {
    sitlYes.addEventListener("click", sitlSaveConfirmed);
  }

  // The way out that writes nothing (0043 decision 1, property 4, applied to
  // the interlock).
  var sitlNo = el("sitl-confirm-no");
  if (sitlNo) {
    sitlNo.addEventListener("click", function () {
      hideSitlConfirm();
      setSitlStatus(
        "Cancelled. Nothing was sent and the registered list is unchanged."
      );
    });
  }

  var sitlDeploy = el("sitl-deploy");
  if (sitlDeploy) {
    sitlDeploy.addEventListener("click", startSitlDeploy);
  }

  var sitlDeployCancel = el("sitl-deploy-cancel");
  if (sitlDeployCancel) {
    sitlDeployCancel.addEventListener("click", cancelSitlDeploy);
  }

  var sitlTest = el("sitl-test");
  if (sitlTest) {
    sitlTest.addEventListener("click", startSitlPreflight);
  }

  // Section 6 -- the cases pane, the run and the results (P16-I3, records
  // 0152 and 0153).
  //
  // Five controls on the cases half, and the two write ones are deliberately
  // separate handlers on the requirements pane's precedent: approve is not
  // save with a flag set, it is its own action that shows the whole document
  // first. NOT fetched at start-up, for the reason every other panel here
  // gives -- a fetch would fire before a token has been pasted into section 1
  // and report a 401 nobody asked for. The editor is seeded with an empty
  // document instead, so the box shows the shape to fill in rather than being
  // blank.
  var sitlCasesDraft = el("sitl-cases-draft");
  if (sitlCasesDraft) {
    sitlCasesDraft.addEventListener("click", startSitlCasesDraft);
  }

  var sitlCasesLoad = el("sitl-cases-load");
  if (sitlCasesLoad) {
    sitlCasesLoad.addEventListener("click", function () {
      loadSitlCases("Loaded.");
    });
  }

  var sitlCasesSave = el("sitl-cases-save");
  if (sitlCasesSave) {
    sitlCasesSave.addEventListener("click", saveSitlCases);
  }

  var sitlCasesApprove = el("sitl-cases-approve");
  if (sitlCasesApprove) {
    sitlCasesApprove.addEventListener("click", showSitlCasesConfirm);
  }

  var sitlCasesYes = el("sitl-cases-confirm-yes");
  if (sitlCasesYes) {
    sitlCasesYes.addEventListener("click", sitlCasesApproveConfirmed);
  }

  // The way out that writes nothing (0043 decision 1, property 4).
  var sitlCasesNo = el("sitl-cases-confirm-no");
  if (sitlCasesNo) {
    sitlCasesNo.addEventListener("click", function () {
      hideSitlCasesConfirm();
      setStatus(CASES_JOB, "Not approved.");
    });
  }

  if (el("sitl-cases-editor")) {
    renderSitlCases(emptySitlCaseSet());
    setStatus(
      CASES_JOB,
      "Not loaded yet. Press Reload the stored cases to read what is stored."
    );
  }

  // The run. Stop opens the confirmation and ONLY the confirmation's Yes
  // reaches the one function that sends -- the same two-step separation the
  // apply and the interlock editor use, and the difference from the deploy's
  // one-click Stop (0152 decision 4).
  var sitlRun = el("sitl-run");
  if (sitlRun) {
    sitlRun.addEventListener("click", startSitlRun);
  }

  var sitlRunCancel = el("sitl-run-cancel");
  if (sitlRunCancel) {
    sitlRunCancel.addEventListener("click", showSitlRunConfirm);
  }

  var sitlRunYes = el("sitl-run-confirm-yes");
  if (sitlRunYes) {
    sitlRunYes.addEventListener("click", cancelSitlRunConfirmed);
  }

  var sitlRunNo = el("sitl-run-confirm-no");
  if (sitlRunNo) {
    sitlRunNo.addEventListener("click", function () {
      hideSitlRunConfirm();
      setStatus(RUN_JOB, "Still running. Nothing was stopped.");
    });
  }


  // Section 6 -- the registered telemetry-log folders (P16-I4, records 0152
  // decision 5 and 0155 decision 3).
  //
  // Its own collapsed panel beside the interlock's, loaded when the panel is
  // OPENED, on that panel's own precedent and for the reason it gives: a fetch
  // at start-up would fire before a token has been pasted into section 1 and
  // report a 401 nobody asked for. The same read is on its own button, and the
  // import panel below needs it too -- the roots list rendered beside the typed
  // path box comes from this read and no other.
  //
  // Save and the confirmation are deliberately SEPARATE handlers: pressing Save
  // opens the panel that names what is being added and removed, and only
  // #sitl-roots-confirm-yes reaches the one function that sends.
  var sitlRootsPanel = el("sitl-roots-panel");
  if (sitlRootsPanel) {
    sitlRootsPanel.addEventListener("toggle", function () {
      if (sitlRootsPanel.open) {
        loadSitlRoots();
      }
    });
  }

  var sitlRootsLoad = el("sitl-roots-load");
  if (sitlRootsLoad) {
    sitlRootsLoad.addEventListener("click", loadSitlRoots);
  }

  var sitlRootsAdd = el("sitl-roots-add");
  if (sitlRootsAdd) {
    sitlRootsAdd.addEventListener("click", addSitlRoot);
  }

  var sitlRootsSave = el("sitl-roots-save");
  if (sitlRootsSave) {
    sitlRootsSave.addEventListener("click", showSitlRootsConfirm);
  }

  var sitlRootsYes = el("sitl-roots-confirm-yes");
  if (sitlRootsYes) {
    sitlRootsYes.addEventListener("click", sitlRootsSaveConfirmed);
  }

  // The way out that writes nothing (0043 decision 1, property 4, applied to
  // the log guard).
  var sitlRootsNo = el("sitl-roots-confirm-no");
  if (sitlRootsNo) {
    sitlRootsNo.addEventListener("click", function () {
      hideSitlRootsConfirm();
      setSitlRootsStatus(
        "Cancelled. Nothing was sent and the registered list is unchanged."
      );
    });
  }

  // Section 6 -- the telemetry-log import (P16-I4, records 0152 and 0155).
  //
  // Four controls, and Stop is the fourth cancel control on this page. It posts
  // in ONE CLICK with no confirmation, because a cancelled import writes
  // nothing anywhere -- which is why it is wired straight to the function that
  // sends, unlike the run's Stop two panels down.
  var sitlReplayImport = el("sitl-replay-import");
  if (sitlReplayImport) {
    sitlReplayImport.addEventListener("click", startSitlReplay);
  }

  var sitlReplayCancel = el("sitl-replay-cancel");
  if (sitlReplayCancel) {
    sitlReplayCancel.addEventListener("click", cancelSitlReplay);
  }

  var sitlReplayConfirm = el("sitl-replay-confirm");
  if (sitlReplayConfirm) {
    sitlReplayConfirm.addEventListener("click", confirmSitlReplayMapping);
  }

  var sitlReplayPromote = el("sitl-replay-promote");
  if (sitlReplayPromote) {
    sitlReplayPromote.addEventListener("click", promoteSitlReplayCases);
  }
  wireCapstonePanels();
  describeSelection();
}

function renderManualList(manuals) {
  var container = el("manuals-list");
  if (!container) {
    return;
  }
  clear(container);
  if (!manuals || !manuals.length) {
    container.appendChild(textNode("p", "placeholder", "No manuals ingested yet."));
    return;
  }
  for (var i = 0; i < manuals.length; i++) {
    var m = manuals[i];
    var card = document.createElement("div");
    card.className = "manual-card";
    card.appendChild(textNode("strong", "", m.title + " (" + m.doc_type + ")"));
    card.appendChild(
      textNode(
        "p",
        "",
        "Path: " + m.source_path + " | Pages: " + m.page_count +
          " | Sections: " + m.section_count + " | Chunks: " + m.chunk_count +
          " | Vision pages: " + m.vision_pages_used
      )
    );
    container.appendChild(card);
  }
}

function loadManualLibrary() {
  var token = readToken();
  var status = el("manual-status");
  var errBox = el("manual-error");
  if (errBox) {
    errBox.textContent = "";
  }
  if (!token) {
    if (status) {
      status.textContent = "Paste your session token in section 1 first.";
    }
    return;
  }
  if (status) {
    status.textContent = "Loading manual library...";
  }
  fetch(MANUALS_URL, { headers: authHeaders(token) })
    .then(readBody)
    .then(function (result) {
      if (!result.ok) {
        if (errBox) {
          errBox.textContent = refusalMessage(result, "Could not load manuals");
        }
        return;
      }
      var list = (result.payload && result.payload.manuals) || [];
      renderManualList(list);
      if (status) {
        status.textContent = list.length + " manual(s) indexed.";
      }
    })
    .catch(function () {
      if (errBox) {
        errBox.textContent = "Could not reach backend to list manuals.";
      }
    });
}

function runManualIngest() {
  var token = readToken();
  var status = el("manual-status");
  var errBox = el("manual-error");
  var pathEl = el("manual-path");
  var titleEl = el("manual-title");
  var doclingEl = el("manual-prefer-docling");
  if (errBox) {
    errBox.textContent = "";
  }
  if (!token) {
    if (status) {
      status.textContent = "Paste your session token in section 1 first.";
    }
    return;
  }
  var pathVal = pathEl ? pathEl.value.trim() : "";
  if (!pathVal) {
    if (errBox) {
      errBox.textContent = "Provide a relative manual path under testdata/manuals or data/manuals.";
    }
    return;
  }
  var body = {
    path: pathVal,
    title: titleEl && titleEl.value.trim() ? titleEl.value.trim() : null,
    prefer_docling: Boolean(doclingEl && doclingEl.checked)
  };
  if (status) {
    status.textContent = "Ingesting and indexing manual...";
  }
  postJson(MANUALS_INGEST_URL, token, body)
    .then(function (result) {
      if (!result.ok) {
        if (errBox) {
          errBox.textContent = refusalMessage(result, "Manual ingest failed");
        }
        if (status) {
          status.textContent = "Manual ingest failed.";
        }
        return;
      }
      var info = result.payload || {};
      var man = info.manual || {};
      if (status) {
        status.textContent =
          "Ingested " + man.title + ": " +
          man.section_count + " sections, " +
          info.cross_domain_links + " cross-domain links, " +
          info.vectors_indexed + " vectors.";
      }
      loadManualLibrary();
    })
    .catch(function () {
      if (errBox) {
        errBox.textContent = "Network error during manual ingest.";
      }
    });
}

function renderRlmTreeNode(node) {
  var details = document.createElement("details");
  details.className = "rlm-tree-node";
  if (node.depth <= 1) {
    details.open = true;
  }
  var summaryText =
    "[d=" + node.depth + " " + node.role + "] " + node.action +
    " (" + node.model_used + ", ~" + (node.prompt_tokens_est + node.response_tokens_est) +
    " tok, " + Math.round(node.duration_ms) + "ms)";
  var summary = document.createElement("summary");
  summary.textContent = summaryText;
  details.appendChild(summary);
  details.appendChild(textNode("p", "", "In: " + node.input_summary));
  details.appendChild(textNode("p", "", "Out: " + node.output_summary));
  if (node.children && node.children.length) {
    for (var i = 0; i < node.children.length; i++) {
      details.appendChild(renderRlmTreeNode(node.children[i]));
    }
  }
  return details;
}

function renderRlmResponse(data) {
  var statsEl = el("rlm-stats");
  var ansEl = el("rlm-answer");
  var citEl = el("rlm-citations");
  var treeEl = el("rlm-tree");
  if (statsEl) {
    clear(statsEl);
    var s = data.stats;
    var badges = [
      "Root: " + s.root_model,
      "Sub: " + s.sub_model,
      "Depth: " + s.max_depth_reached + "/" + s.max_depth_configured,
      "Subcalls: " + s.subcalls_used + "/" + s.max_subcalls_configured,
      "Peak Call: " + s.peak_single_call_tokens + " tok",
      "Total Elapsed: " + Math.round(s.elapsed_ms) + " ms"
    ];
    for (var i = 0; i < badges.length; i++) {
      statsEl.appendChild(textNode("span", "rlm-badge", badges[i]));
    }
  }
  if (ansEl) {
    ansEl.textContent = data.answer || "";
  }
  if (citEl) {
    clear(citEl);
    if (data.citations && data.citations.length) {
      citEl.appendChild(textNode("h4", "", "Verified Citations (" + data.citations.length + ")"));
      for (var j = 0; j < data.citations.length; j++) {
        var c = data.citations[j];
        var item = document.createElement("div");
        item.className = "rlm-cit-item";
        var loc = c.source_path + " L" + c.line_start + "-" + c.line_end;
        if (c.page_start) {
          loc += " p." + c.page_start;
        }
        if (c.section_number) {
          loc += " sec." + c.section_number;
        }
        item.appendChild(textNode("strong", "", c.title + " [" + loc + "]"));
        if (c.snippet) {
          item.appendChild(textNode("p", "", c.snippet));
        }
        citEl.appendChild(item);
      }
    }
  }
  if (treeEl) {
    clear(treeEl);
    if (data.trace) {
      treeEl.appendChild(textNode("h4", "", "Recursive Execution Tree"));
      treeEl.appendChild(renderRlmTreeNode(data.trace));
    }
  }
}

function loadRlmRoutingConfig() {
  var token = readToken();
  var status = el("rlm-routing-status");
  if (!token) {
    if (status) {
      status.textContent = "Paste your session token in section 1 first.";
    }
    return;
  }
  fetch(CONFIG_RLM_URL, { headers: authHeaders(token) })
    .then(readBody)
    .then(function (res) {
      if (!res.ok || !res.payload) {
        return;
      }
      var saved = res.payload.saved || {};
      var eff = res.payload.effective || {};
      if (el("rlm-sub-provider")) { el("rlm-sub-provider").value = saved.sub_provider || ""; }
      if (el("rlm-sub-model")) { el("rlm-sub-model").value = saved.sub_model || ""; }
      if (el("rlm-sub-endpoint")) { el("rlm-sub-endpoint").value = saved.sub_endpoint || ""; }
      if (el("rlm-sub-credential")) { el("rlm-sub-credential").value = saved.sub_credential_name || ""; }
      if (el("rlm-vision-provider")) { el("rlm-vision-provider").value = saved.vision_provider || ""; }
      if (el("rlm-vision-model")) { el("rlm-vision-model").value = saved.vision_model || ""; }
      if (el("rlm-vision-endpoint")) { el("rlm-vision-endpoint").value = saved.vision_endpoint || ""; }
      if (el("rlm-vision-credential")) { el("rlm-vision-credential").value = saved.vision_credential_name || ""; }
      if (status) {
        status.textContent =
          "Active sub-reader: " + (eff.sub_provider || "root fallback") +
          (eff.sub_model ? " (" + eff.sub_model + ")" : "") +
          " | Vision: " + (eff.vision_provider || "root fallback");
      }
    })
    .catch(function () {});
}

function saveRlmRoutingConfig() {
  var token = readToken();
  var status = el("rlm-routing-status");
  if (!token) {
    if (status) {
      status.textContent = "Paste your session token in section 1 first.";
    }
    return;
  }
  var body = {
    sub_provider: el("rlm-sub-provider") ? el("rlm-sub-provider").value : "",
    sub_model: el("rlm-sub-model") ? el("rlm-sub-model").value : "",
    sub_endpoint: el("rlm-sub-endpoint") ? el("rlm-sub-endpoint").value : "",
    sub_credential_name: el("rlm-sub-credential") ? el("rlm-sub-credential").value : "",
    vision_provider: el("rlm-vision-provider") ? el("rlm-vision-provider").value : "",
    vision_model: el("rlm-vision-model") ? el("rlm-vision-model").value : "",
    vision_endpoint: el("rlm-vision-endpoint") ? el("rlm-vision-endpoint").value : "",
    vision_credential_name: el("rlm-vision-credential") ? el("rlm-vision-credential").value : ""
  };
  if (status) {
    status.textContent = "Saving split routing...";
  }
  postJson(CONFIG_RLM_URL, token, body)
    .then(function (res) {
      if (!res.ok) {
        if (status) {
          status.textContent = refusalMessage(res, "Could not save split routing");
        }
        return;
      }
      var eff = (res.payload && res.payload.effective) || {};
      if (status) {
        status.textContent =
          "Saved. Effective sub-reader: " + (eff.sub_provider || "root fallback") +
          (eff.sub_model ? " (" + eff.sub_model + ")" : "");
      }
    })
    .catch(function () {
      if (status) {
        status.textContent = "Could not reach backend to save split routing.";
      }
    });
}

function runBoundedRlmQuery() {
  var token = readToken();
  var status = el("rlm-status");
  var errBox = el("rlm-error");
  var qEl = el("rlm-question");
  if (errBox) {
    errBox.textContent = "";
  }
  if (!token) {
    if (status) {
      status.textContent = "Paste your session token in section 1 first.";
    }
    return;
  }
  var question = qEl ? qEl.value.trim() : "";
  if (!question) {
    if (errBox) {
      errBox.textContent = "Enter an engineering question to investigate.";
    }
    return;
  }
  var maxDepth = el("rlm-max-depth") ? Number(el("rlm-max-depth").value || 2) : 2;
  var maxSubcalls = el("rlm-max-subcalls") ? Number(el("rlm-max-subcalls").value || 6) : 6;
  var body = {
    question: question,
    max_depth: maxDepth,
    max_subcalls: maxSubcalls
  };
  if (el("rlm-sub-provider") && el("rlm-sub-provider").value) {
    body.sub_provider = el("rlm-sub-provider").value;
  }
  if (el("rlm-sub-model") && el("rlm-sub-model").value.trim()) {
    body.sub_model = el("rlm-sub-model").value.trim();
  }
  if (el("rlm-sub-endpoint") && el("rlm-sub-endpoint").value.trim()) {
    body.sub_endpoint = el("rlm-sub-endpoint").value.trim();
  }
  if (el("rlm-sub-credential") && el("rlm-sub-credential").value.trim()) {
    body.sub_credential_name = el("rlm-sub-credential").value.trim();
  }
  if (status) {
    status.textContent = "Running bounded RLM recursion...";
  }
  postJson(RLM_QUERY_URL, token, body)
    .then(function (res) {
      if (!res.ok) {
        if (errBox) {
          errBox.textContent = refusalMessage(res, "RLM query failed");
        }
        if (status) {
          status.textContent = "RLM query failed.";
        }
        return;
      }
      if (status) {
        status.textContent = "RLM synthesis complete.";
      }
      renderRlmResponse(res.payload);
    })
    .catch(function () {
      if (errBox) {
        errBox.textContent = "Network error contacting /rlm/query.";
      }
    });
}

function wireCapstonePanels() {
  var manualsPanel = el("manuals-panel");
  if (manualsPanel) {
    manualsPanel.addEventListener("toggle", function () {
      if (manualsPanel.open) {
        loadManualLibrary();
      }
    });
  }
  var preset = el("manual-preset");
  if (preset) {
    preset.addEventListener("change", function () {
      if (preset.value && el("manual-path")) {
        el("manual-path").value = preset.value;
      }
    });
  }
  var ingestBtn = el("manual-ingest-btn");
  if (ingestBtn) {
    ingestBtn.addEventListener("click", runManualIngest);
  }
  var refreshBtn = el("manual-refresh-btn");
  if (refreshBtn) {
    refreshBtn.addEventListener("click", loadManualLibrary);
  }
  var routingPanel = el("rlm-routing-panel");
  if (routingPanel) {
    routingPanel.addEventListener("toggle", function () {
      if (routingPanel.open) {
        loadRlmRoutingConfig();
      }
    });
  }
  var routingSave = el("rlm-routing-save");
  if (routingSave) {
    routingSave.addEventListener("click", saveRlmRoutingConfig);
  }
  var rlmBtn = el("rlm-run-btn");
  if (rlmBtn) {
    rlmBtn.addEventListener("click", runBoundedRlmQuery);
  }
}

document.addEventListener("DOMContentLoaded", start);
