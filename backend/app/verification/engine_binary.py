"""Where the formal-verification engine's executable is. Nothing more.

Block `P14-B`, under `0107` decision 4 -- the record `0070` decision 2 requires
before anything may be added to `PINNED_ASSETS`, because an entry there is a
change to what the product is permitted to execute.

**This module resolves; it never runs.** It imports no process starter, spawns
nothing, and reads no file. That is not stylistic tidiness: the backend starts
child processes in exactly two places -- `backend/app/llm/provider.py`'s
`_run_cli` and, since `P14-F`, `backend/app/verification/engine.py`'s
`_run_engine` -- and this module is deliberately neither. It exists so that the
*address* of the engine is settled in one place well before anything is in a
position to execute it.

The prose above deliberately does not spell the module name it is promising not
to import. `P14-B`'s own exit criterion greps this file for that token and reads
a **non**-match as the passing result, and a sentence naming it would falsify
that check while changing nothing about the code -- the same shape as the token
census a document's own prose corrupted at `P14-A`. `backend/tests/test_engine_binary.py`
makes the real assertion, anchored on import statements rather than on a bare
word, and its docstring says why.

**Why there is a module here at all, rather than a literal at the call site.**
`resolve_external_binary` takes a name, and the name is the pin. Spelling
`"NuSMV"` at each future call site would put the pin's identity in as many places
as there are callers, and `_candidate_names` makes the near-miss silent: a caller
that writes `"NuSMV.exe"` still resolves a bundled file, quietly bypassing the
digest gate, because `PINNED_ASSETS.get("NuSMV.exe")` misses and the cache step
never runs. One constant, imported, removes that failure entirely.

**What the seam guarantees, and what it does not.** `resolve_external_binary`
tries the frozen payload's `bin/` first, then the data-root cache, then `PATH`.
Only the middle step is digest-checked -- the bundled payload is covered by the
installer's SHA-256 manifest instead, and `PATH` is the developer's own machine.
So a `None` here means "not found anywhere", and a path here means "found", never
"verified" in the same sense for all three steps. `0070` decision 2 settled that
shape; this module inherits it rather than re-deciding it.
"""

from __future__ import annotations

from backend.app import external_assets

#: The `PINNED_ASSETS` key for the shipped verification engine.
#:
#: The **bare** name, never the filename. `_candidate_names` adds the `.exe` at
#: resolve time, and the pin belongs to the asset rather than to the name a
#: platform gives its file -- so this constant stays `"NuSMV"` even though what
#: ships on Windows is `NuSMV.exe`.
#:
#: Not `nuXmv`. That engine is a user-supplied drop-in placed into the same
#: `bin\` directory by hand (`BLUEPRINT_V2_5.md` line 152, `0107` decision 4);
#: it is not redistributable here, nothing fetches it, and nothing in this
#: repository resolves its name. See `vendor/nusmv/README.md`.
ENGINE_PIN_NAME = "NuSMV"


def resolve_engine_binary() -> str | None:
    """Absolute path to the pinned verification engine, or `None`.

    Delegates to seam 3 (`external_assets.resolve_external_binary`) and adds
    nothing to it. `None` on a miss mirrors `shutil.which`, which is the shape
    the seam already has: the caller owns the error, because only the caller
    knows whether a missing engine is a misconfiguration to report or a reason
    to fall back to the agent's own verdict.

    The single input is a module constant. Nothing here reads caller input, a
    request payload, or ingested project content -- `0029` decision 3's safety
    property as amended by `0070` decision 3, unchanged by this block.
    """
    return external_assets.resolve_external_binary(ENGINE_PIN_NAME)
