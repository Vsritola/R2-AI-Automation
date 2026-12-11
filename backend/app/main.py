"""FastAPI Main Application Entrypoint with authentication and error handling."""

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Response

from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.types import Scope

from backend.app.auth import verify_bearer_token
from backend.app.errors import (
    APIException,
    api_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from backend.app.executor import JobClass, JobExecutor
# Aliased, unlike its neighbours below: `main()` binds a local named `config`
# for `uvicorn.Config`, and a bare `config` here shadows the module for the
# whole file. mypy catches it as two errors at that assignment rather than
# anywhere near this line, so the alias is load-bearing, not a style choice.
from backend.app.routes import config as config_routes
from backend.app.routes import (
    context,
    findings,
    generate,
    graph,
    health,
    ingest,
    jobs,
    manuals,
    repair,
    requirements,
    rlm,
    settings,
    shutdown,
    sitl,
    source,
    verify,
)
from backend.app.version import API_VERSION

# W1-E, Exception B: binds JobExecutor.start()/stop() to the ASGI lifespan.
job_executor = JobExecutor()

# P1-F / decision 0027: the first production task on the registry. WRITE
# class is load-bearing rather than descriptive -- MAX_CONCURRENT_WRITE_JOBS
# is 1, and that is what stops two ingests holding the store's single writer
# connection at once.
job_executor.registry.register(
    ingest.INGEST_TASK_NAME,
    ingest.ingest_task,
    JobClass.WRITE,
    ingest.IngestRequest,
)
ingest.register_executor(job_executor)

# P2-D / decision 0032: the second production task. READ rather than WRITE
# because a generate job reads the graph store and writes nothing to it, so the
# write-serialising class that protects the store's single writer connection is
# not required. The consequence is that two generations can run at once
# (DEFAULT_MAX_CONCURRENT_READ_JOBS is 2), which on a metered endpoint means two
# paid calls in flight -- recorded in 0032's Consequences rather than left to be
# discovered.
job_executor.registry.register(
    generate.GENERATE_TASK_NAME,
    generate.generate_task,
    JobClass.READ,
    generate.GenerateRequest,
)
generate.register_executor(job_executor)

# P9-G3 / decision 0075 decision 3: the demonstration job stops being the one
# route that bypasses all of this. READ rather than WRITE because it touches
# the graph store not at all -- giving it WRITE would make a demonstration job
# serialise against a real ingest, which is the opposite of harmless. The task
# name is the value that reaches JobModel.type, and it is deliberately the
# string the hand-rolled version produced.
job_executor.registry.register(
    jobs.DUMMY_TASK_NAME,
    jobs.dummy_task,
    JobClass.READ,
    jobs.DummyRequest,
)
jobs.register_executor(job_executor)

# P13-F / decision 0096: the fourth production task, and the one `0087`
# decision 2 assigned here by name -- *"P13-F submits through the executor
# exactly as /generate does, and the stored payload appears then."* Until this
# line, `POST /verify` called `create_job_async` directly, stored no payload
# and enrolled the row in no queue.
#
# READ rather than WRITE on `generate`'s recorded reasoning: a verification job
# reads the graph store and writes nothing to it, so the write-serialising
# class that protects the store's single writer connection is not required. The
# consequence is the same one `0032` recorded and is worth restating because
# this endpoint is also metered: two verifications can run at once
# (DEFAULT_MAX_CONCURRENT_READ_JOBS is 2), which means two paid calls in
# flight.
job_executor.registry.register(
    verify.VERIFY_TASK_NAME,
    verify.verify_task,
    JobClass.READ,
    verify.VerifyRequest,
)
verify.register_executor(job_executor)

# P13-H / decision 0101 decision 3: the fifth production task, and the one
# that closes the gap the whole block exists for -- until this line nothing in
# the product wrote a requirements file at all, so `load_approved()` always
# raised on an installed copy, `/verify` always refused, and `0097`'s repair
# loop always terminated `aborted` before its first iteration.
#
# READ rather than WRITE on `generate`'s and `verify`'s recorded reasoning: an
# extraction job touches the graph store not at all, so the write-serialising
# class that protects the store's single writer connection is not required.
# The consequences are the two `0032` recorded and both are worth restating
# because this endpoint is also metered: two extractions can run at once
# (DEFAULT_MAX_CONCURRENT_READ_JOBS is 2), which means two paid calls in
# flight, and -- the limitation `0101` decision 3 states rather than solves --
# they would race for one fixed key. Giving this task WRITE would serialise it
# against a real ingest, which is a worse answer to a race this
# single-operator loopback product does not have, and inventing a lock is
# what that record declined.
job_executor.registry.register(
    requirements.REQUIREMENTS_TASK_NAME,
    requirements.requirements_extract_task,
    JobClass.READ,
    requirements.RequirementsExtractRequest,
)

# P14-G / decision 0113 decision 4: the sixth production task, and the producer
# `Requirement.formal_property` has been waiting for since `0094` decision 5
# parked the field with the note that 3.0.0 would fill it.
#
# READ for the same reasons the extraction task above is READ, plus one this
# task adds: it *does* touch the graph store, through `build_prompt_payload`,
# but only through `query` and `subgraph` -- the two frozen public reads. A
# read job does not serialise against the store's single writer connection and
# does not need to. The metered-concurrency limitation `0101` decision 3 states
# rather than solves applies here unchanged, and for the same fixed key.
job_executor.registry.register(
    requirements.FORMALIZE_TASK_NAME,
    requirements.requirements_formalize_task,
    JobClass.READ,
    requirements.RequirementsFormalizeRequest,
)
requirements.register_executor(job_executor)

# P16-F / decision 0138: the seventh production task, and the first one that
# speaks to a controller. It stages a project's PLC containers into a per-job
# folder beside a checklist, then watches the registered target come up over
# the read-only connection pre-flight P16-D shipped and asks it which of the
# staged variables it knows.
#
# READ on generate's and verify's recorded reasoning, plus one this task makes
# load-bearing rather than merely true (0138 decision 6, which takes that
# class on generate's reasoning): it reads the graph store through
# `query` and writes nothing to it, so the write-serialising class that
# protects the store's single writer connection is not required -- and giving
# it WRITE would let one fifteen-minute deploy, most of it spent waiting for a
# human in TwinCAT, hold MAX_CONCURRENT_WRITE_JOBS against every ingest for
# the duration. The consequence 0032 recorded applies unchanged: two deploys
# can run at once (DEFAULT_MAX_CONCURRENT_READ_JOBS is 2, restated in 0138's
# Context). Recorded rather than prevented is 0032's disposition, not
# 0138's; this endpoint is not metered.
job_executor.registry.register(
    sitl.SITL_DEPLOY_TASK_NAME,
    sitl.sitl_deploy_task,
    JobClass.READ,
    sitl.SitlDeployRequest,
)
# The EIGHTH task (P16-E, 0142 decision 6). READ, and for the plainest of the
# reasons on this page: it reads the graph store through the one assembly path,
# opens source files through the context boundary, asks a model, and writes one
# fixed-key file that is not the graph store. Nothing it touches is the single
# writer connection WRITE exists to serialise. Seven of the eight registrations
# are now READ; ingest remains the only WRITE.
job_executor.registry.register(
    sitl.SITL_CASES_TASK_NAME,
    sitl.sitl_cases_generate_task,
    JobClass.READ,
    sitl.SitlCasesGenerateRequest,
)
# The NINTH task (P16-G, 0144 decision 8 row 2), and the first one in this
# product that writes to a PLC. READ for the reason the seventh and eighth
# give and one more: it does not touch the graph store at all, reads two
# fixed-key files and one deploy manifest, and writes one file that is not the
# graph store -- nothing it touches is the single writer connection WRITE
# exists to serialise, and a run that waits on a controller must not hold
# MAX_CONCURRENT_WRITE_JOBS against every ingest for the duration.
#
# **The reason transfers from the deploy; its recorded consequence does NOT,
# and that is why this comment is longer than its neighbours** (0144 decision
# 12). READ means DEFAULT_MAX_CONCURRENT_READ_JOBS jobs may be in flight, so
# the sentence above about two deploys becomes "two runs can drive the same
# PLC at once, interleaving writes" -- which is a different sentence, because
# a deploy READS the controller and a run WRITES it. What prevents it is NOT
# the job class: the run task refuses at lease time if another run already
# holds the same target (ERR_SITL_RUN_ALREADY_RUNNING). Making the run a WRITE
# job was the declined alternative -- it would serialise runs against ingest,
# a cost paid by every project load for a problem only same-target runs have.
job_executor.registry.register(
    sitl.SITL_RUN_TASK_NAME,
    sitl.sitl_run_task,
    JobClass.READ,
    sitl.SitlRunRequest,
    # The ONE task the executor enters at most once per row (0168 decision 1,
    # 0161 decision 8): a run writes a controller, so a second attempt after
    # a crash or a restart is refused before its first case with
    # ERR_JOB_REEXECUTION_REFUSED, and a person submits it again. No other
    # registration on this page carries the mark; test_sitl_run.py pins the
    # marked set as exactly this one.
    one_execution=True,
)
# The TENTH task (P16-H, 0149 decision 8). READ, and the reason is the plainest
# on this page: a telemetry import READS a CSV, READS the graph store through
# the one assembly path, asks a model, and writes nothing to the graph store at
# all -- it writes one file per job under the data directory and that file is
# not the store. Nothing it touches is the single writer connection WRITE
# exists to serialise.
#
# **0144 decision 12's warning does NOT transfer, and that is why this comment
# exists rather than pointing at the ninth's.** That record made the run's class
# careful because READ means DEFAULT_MAX_CONCURRENT_READ_JOBS jobs may be in
# flight, which for a run reads "two runs can drive the same PLC at once,
# interleaving writes". An import reaches no controller: two concurrent imports
# produce two independent job results, named by their own job ids, and collide
# over nothing. The metered-concurrency consequence 0032 recorded DOES apply
# unchanged -- two imports can be in flight and each may pay for a model call --
# and it is recorded rather than prevented.
#
# Ten of ten registrations are now READ but for ingest, which remains the only
# WRITE.
job_executor.registry.register(
    sitl.SITL_REPLAY_TASK_NAME,
    sitl.sitl_replay_task,
    JobClass.READ,
    sitl.SitlReplayRequest,
)
sitl.register_executor(job_executor)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    await job_executor.start()
    yield
    await job_executor.stop()


app = FastAPI(
    title="AutomationAI Backend API",
    version=API_VERSION,
    description="IPC REST API for AutomationAI C# Shell and Python Backend",
    lifespan=lifespan,
)


# Register standard error envelope handlers
app.add_exception_handler(APIException, api_exception_handler)  # type: ignore[arg-type]
app.add_exception_handler(
    RequestValidationError, validation_exception_handler  # type: ignore[arg-type]
)
app.add_exception_handler(Exception, unhandled_exception_handler)

# Health endpoint (unprotected for ping/readiness checks)
app.include_router(health.router)

# Protected API routes (require active session bearer token)
protected_dependency = [Depends(verify_bearer_token)]
app.include_router(settings.router, dependencies=protected_dependency)
# In-product provider configuration (`0090` decision 1). Protected by router
# inclusion like every route but the six allowlisted ones; opening one is a
# decision that owes a record (`0071` decision 2) and nothing is opened here.
app.include_router(config_routes.router, dependencies=protected_dependency)
app.include_router(ingest.router, dependencies=protected_dependency)
app.include_router(findings.router, dependencies=protected_dependency)
app.include_router(graph.router, dependencies=protected_dependency)
app.include_router(source.router, dependencies=protected_dependency)
app.include_router(context.router, dependencies=protected_dependency)
app.include_router(generate.router, dependencies=protected_dependency)
app.include_router(verify.router, dependencies=protected_dependency)
# The requirements list (P13-H, record 0101 decision 3). Mounted PROTECTED
# like every route but the six allowlisted ones, which is what makes
# test_auth_surface.py cover it without a new test and without an allowlist
# edit -- opening a route is a decision (0071 decision 2), not a default.
app.include_router(requirements.router, dependencies=protected_dependency)
app.include_router(manuals.router, dependencies=protected_dependency)
app.include_router(rlm.router, dependencies=protected_dependency)
app.include_router(repair.router, dependencies=protected_dependency)
app.include_router(sitl.router, dependencies=protected_dependency)
app.include_router(jobs.router, dependencies=protected_dependency)
app.include_router(shutdown.router, dependencies=protected_dependency)


# `include_in_schema=False`: `0028` decision 4 declared `/`'s absence from
# `contracts/openapi.json` "correct and intended" -- the document describes the
# JSON API programs are written against -- but the route itself kept advertising
# a 29th path in the served schema (finding P15B-06). Hidden at `0127`
# decision 3, on `/ui`'s precedent below; the route still answers.
@app.get("/", include_in_schema=False)
async def root():
    return {"status": "ok", "service": "AutomationAI Backend"}


# P1-G / decision 0028: the page and its assets answer WITHOUT the session token
# (decision 1). The token is header-only -- `HTTPBearer` at `auth.py:20` -- and a
# browser navigating to a URL sends no header, so a `/ui` behind
# `verify_bearer_token` would be unreachable by a human rather than merely
# guarded. This unlocks an enumerated directory of committed static files; it adds
# no authentication mechanism, and `401` semantics are untouched. Nothing served
# from here may carry the token (decision 2).
#
# `include_in_schema=False`: `/ui` is deliberately absent from
# `contracts/openapi.json` (decision 4), which describes the JSON API programs are
# written against. This keeps the generated schema agreeing with that record.
UI_DIR = Path(__file__).resolve().parent / "ui"


@app.get("/ui", include_in_schema=False)
async def ui_page() -> FileResponse:
    """Serve the page itself.

    Registered *before* the mount below so that `/ui` answers `200` directly.
    A `StaticFiles` mount alone would redirect `/ui` to `/ui/`, and the page's
    asset paths are root-relative precisely because it is served without the
    trailing slash.
    """
    return FileResponse(UI_DIR / "index.html", media_type="text/html")


# P5-A \ decision 0053: Windows' registry and Linux's MIME map disagree on `.js`
# (`application/javascript` vs `text/javascript`), and Starlette appends
# `; charset=utf-8` to every `text/*` type -- so an unpinned mount serves a
# different Content-Type per platform (DEF-41). Two tests pin the charset-free
# form because two records rest on it (the ASCII restriction's rationale; `0041`
# decision 5's decode-by-document-encoding measurement), so the label is declared
# here instead of read from the host OS. `.js` is the only asset extension the
# platforms disagree on; 304s carry no content-type (`NotModifiedResponse`
# whitelists its headers), hence the presence guard.
class _DeterministicStaticFiles(StaticFiles):
    def file_response(
        self,
        full_path: str | os.PathLike[str],
        stat_result: os.stat_result,
        scope: Scope,
        status_code: int = 200,
    ) -> Response:
        response = super().file_response(full_path, stat_result, scope, status_code)
        is_js = str(full_path).lower().endswith(".js")
        if is_js and "content-type" in response.headers:
            response.headers["content-type"] = "application/javascript"
        return response


app.mount("/ui", _DeterministicStaticFiles(directory=UI_DIR), name="ui")


if __name__ == "__main__":
    import sys

    import uvicorn

    from backend.app.auth import DEV_NO_AUTH_ENV, TOKEN_ENV
    from backend.app.bootstrap import (
        emit_bootstrap_handshake,
        get_bound_socket_and_port,
    )

    # Fail closed at startup: refuse to serve if no session token is
    # configured and the explicit dev opt-in flag is not set. This must run
    # before the socket is bound so a misconfigured launch never opens a
    # listening, unauthenticated endpoint at all.
    if not os.environ.get(TOKEN_ENV) and os.environ.get(DEV_NO_AUTH_ENV) != "1":
        sys.stderr.write(
            f"Refusing to start: {TOKEN_ENV} is not set. Set {TOKEN_ENV} to a "
            f"session bearer token, or explicitly set {DEV_NO_AUTH_ENV}=1 for "
            "local development only.\n"
        )
        sys.exit(2)

    requested_port = int(os.environ.get("PORT", "0"))
    sock, actual_port = get_bound_socket_and_port(requested_port)
    emit_bootstrap_handshake(actual_port)

    config = uvicorn.Config(app, log_level="warning")
    server = uvicorn.Server(config)

    # Bind the live server so POST /shutdown can ask it to exit gracefully
    # instead of the supervisor having to kill the process tree.
    shutdown.register_server(server)

    server.run(sockets=[sock])
