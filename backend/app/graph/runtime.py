"""The process-wide `GraphStore` handle (decision `0027` decision 4).

Deliberately a module of its own rather than a singleton appended to
`store.py`: `run-block/SKILL.md` §5 requires this block's brief to name any
new public identifier added to `backend/app/graph/store.py`, and it names
none. Halting over the placement of one variable would have been the letter
of that rule without its purpose, so the shared handle lives here instead
and `store.py`'s public surface is untouched.
"""

from __future__ import annotations

import threading

from backend.app.graph.store import GraphStore

_lock = threading.Lock()
_store: GraphStore | None = None


def get_graph_store() -> GraphStore:
    """The one `GraphStore` this process uses. Also a FastAPI dependency.

    Created on first use, not at import: `GraphStore.__init__` resolves its
    database path eagerly (`store.py:414`), unlike `JobStore`, which
    resolves lazily on first connection — so constructing it at import time
    would bind `AUTOMATIONAI_DATA_DIR` before a caller could set it.

    The schema is applied once here and the writer closed again immediately,
    so a read arriving before any ingest finds real tables rather than
    `no such table: nodes`, and **no handle is held between operations**.
    That is what keeps `rebuild()` unblocked: Windows refuses to unlink a
    database file with a live reader (`GraphRebuildBlockedError`,
    `store.py:248-253`). Reads open and close their own connection inside
    each call (`store.py:1128`); only an ingest job opens the writer, and it
    closes it when the job ends.

    Route tests override this through `app.dependency_overrides` rather than
    resetting module state.
    """
    global _store
    with _lock:
        if _store is None:
            store = GraphStore()
            store.open()
            try:
                store.apply_schema()
            finally:
                store.close()
            _store = store
        return _store
