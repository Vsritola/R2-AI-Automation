"""Structural pin for the unauthenticated surface (DEF-49; 0064 decision 5; 0071).

Walks the live route table and asserts every route either carries
`verify_bearer_token` or sits in the explicit allowlist below. The seven tests
in `test_ipc_auth.py` are behavioural samples -- they answer "is this route
protected?" and pass unchanged however many further routes are open. Only an
enumeration answers "which routes are not?", which is how three records came to
claim three different, smaller surfaces (DEF-49). This file is the enumeration.
"""

from fastapi.routing import APIRoute
from starlette.routing import BaseRoute

from backend.app.auth import verify_bearer_token
from backend.app.main import app

# The allowlist is grouped by WHY each path is exempt (0064 decision 3; the
# groups are deliberately not merged -- a merged list is newly complete and
# newly wrong about *why*, which is the drift this pin exists to stop).
#
# Reason 1 -- the page and its assets: a browser opening a URL cannot send an
# Authorization header (0028 decision 1). One path, two route objects (the
# /ui APIRoute and the /ui StaticFiles mount).
_PAGE_AND_ASSETS = {"/ui"}

# Reason 2 -- liveness: something outside the product must be able to ask
# whether the backend is alive before it holds a token at all.
_LIVENESS = {"/", "/health"}

# Reason 3 -- the generated documentation family: FastAPI defaults, kept
# reachable BY CHOICE at an operator gate (0071 decision 2), no longer by
# inheritance. Adding a path here is a decision that owes a record, not a
# default that happened.
_GENERATED_DOCS = {"/openapi.json", "/docs", "/docs/oauth2-redirect", "/redoc"}

ALLOWLIST = _PAGE_AND_ASSETS | _LIVENESS | _GENERATED_DOCS


def _route_path(route: BaseRoute) -> str:
    # Route, Mount and APIRoute all carry .path; BaseRoute's interface does
    # not promise it, so derive rather than assume.
    path = getattr(route, "path", None)
    assert isinstance(path, str), f"route {route!r} exposes no path"
    return path


def _is_protected(route: BaseRoute) -> bool:
    return isinstance(route, APIRoute) and any(
        d.call is verify_bearer_token for d in route.dependant.dependencies
    )


def test_every_route_is_protected_or_allowlisted() -> None:
    """Coverage: growth of the unauthenticated surface fails here, by name."""
    uncovered = sorted(
        _route_path(route)
        for route in app.routes
        if not _is_protected(route) and _route_path(route) not in ALLOWLIST
    )
    assert uncovered == [], (
        f"route(s) answer without a token and are not allowlisted: {uncovered} "
        "-- opening a route is a decision (0071 decision 2), not a default"
    )


def test_no_allowlisted_path_is_protected() -> None:
    """Staleness: a path that stops being open must leave the allowlist."""
    protected = {_route_path(r) for r in app.routes if _is_protected(r)}
    stale = sorted(ALLOWLIST & protected)
    assert stale == [], (
        f"allowlisted path(s) are actually protected: {stale} "
        "-- remove them so the allowlist cannot overstate the surface"
    )


def test_every_allowlisted_path_is_a_live_route() -> None:
    """Dead entries: a deleted route must leave the allowlist too."""
    live = {_route_path(r) for r in app.routes}
    dead = sorted(ALLOWLIST - live)
    assert dead == [], (
        f"allowlisted path(s) match no route: {dead} "
        "-- remove them so the allowlist cannot understate what was closed"
    )
