"""The repair loop: the fourth agent, and the coordinator that drives it.

`0097`. `BLUEPRINT_V2_5.md` section 9.1's third agent -- *"a Repair agent
performs iterative corrections driven by that report. Hard iteration cap
(default 3, configurable); terminate on all-pass, cap, or timeout; persist the
full trace."* `P13-F` built the verifier and measured it; this package closes
the loop.

Four modules, split the way `backend/app/verification/` is split and
`backend/app/requirements/` before it:

- `models.py` -- the trace shapes. Pure; **served** since `P13-H2`
  (`GET /generate/{job_id}/repair` returns `RepairTrace`, so a docstring on
  those pydantic classes is wire-visible -- `models.py` says so itself).
- `repair.py` -- the adapter: the fourth system prompt, the user prompt, and
  one call through `generate_structured`.
- `coordinator.py` -- the loop, its four terminations, and the configuration
  surface (`0097` decision 7).
- `store.py` -- where the trace is written. The **fifth** accumulating producer
  under `AUTOMATIONAI_DATA_DIR` (`0097` decision 5).

**Three properties decide what this package means**, and each is asserted in
`backend/tests/test_repair.py` rather than left to inspection:

1. **The loop is off by default** and proving it is a matter of *counting calls*
   (`0097` decision 6a). With no `AUTOMATIONAI_REPAIR_*` variable set, one
   generation makes exactly one model call -- so a regression that silently
   switched the loop on fails a test rather than merely costing money.
2. **The loop never fails a generation that would otherwise have succeeded**
   (`0097` decision 6). Every in-loop failure terminates with `aborted` and a
   reason in the trace; the job still succeeds; no error code is coined, which
   is why this package left the `ERROR_HELP` census unchanged (46 when the
   loop landed) and `backend/app/ui/app.js` untouched.
3. **Warnings are persisted and never fed back** (`0097` decision 2). The
   channel `verify_st.md` tells the model to report code addressed to it in
   does not reach the agent that writes code.

At `0097` nothing here was on the wire: decision 1 kept the frozen envelope
shut at 2.0.0, with the repaired answer stored at `generated/{job_id}` -- the
address it had always been stored at -- and the trace without a fetch address.
`P13-H2` then added one under its own record, `GET /generate/{job_id}/repair`,
which is what put `models.py`'s shapes on the wire (see the module list
above). This paragraph claimed the wire was untouched until `P15R-L`
(P15D-08).
"""
