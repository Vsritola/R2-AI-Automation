"""Graph routes endpoint, backed by the graph store (decision `0027`).

`response_model_exclude_none=True` on both routes is a contract requirement,
not a preference: `GraphEdge.schema.json` types `network_details` as an
object with no null branch, so a non-network edge must **omit** the field
rather than send `null`. `0026`'s own pins encode the same expectation --
they build their payloads with `model_dump(mode="json", exclude_none=True)`.
Without this, every subgraph response carrying an ordinary `declares` edge
fails its own frozen schema.
"""

from fastapi import APIRouter, Depends
from starlette.concurrency import run_in_threadpool

from backend.app.graph.runtime import get_graph_store
from backend.app.graph.store import GraphQuery, GraphResult, GraphStore, SubgraphRequest

router = APIRouter(tags=["graph"])


@router.post("/graph/query", response_model=GraphResult, response_model_exclude_none=True)
async def query_graph(
    request: GraphQuery, store: GraphStore = Depends(get_graph_store)
) -> GraphResult:
    """Filtered node lookup.

    `edges` is always empty here — connections are `/graph/subgraph`'s
    answer, not this endpoint's (decision `0027` decision 2). `truncated`
    reports whether `limit` capped the answer (decision `0027` decision 1).

    Run off the event loop: the store's reads are blocking SQLite calls, and
    each opens and closes its own connection inside the call, so the thread
    they land on does not matter.
    """
    return await run_in_threadpool(store.query, request)


@router.post(
    "/graph/subgraph", response_model=GraphResult, response_model_exclude_none=True
)
async def get_subgraph(
    request: SubgraphRequest, store: GraphStore = Depends(get_graph_store)
) -> GraphResult:
    """Seeded traversal, capped by `max_nodes` and reported via `truncated`."""
    return await run_in_threadpool(store.subgraph, request)
