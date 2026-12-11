"""Simulation-in-the-loop: the guard first, the transports after it.

`0128` decision 2 requires the Production Safety Interlock to exist before
anything can write to a controller, so this package opens with the guard
(`interlock.py`, block `P16-B`, record `0132`) and nothing else. The rows
that join it later stand behind that guard: the simulated target (`P16-C`),
the ADS client and its connection pre-flight (`P16-D`), and the run executor
(`P16-G`). Each takes the capability the guard returns and never a raw
address (`0132` decision 4).

At `P16-D` (record `0136`) the client and the pre-flight joined the package
behind the guard: `ams.py` is the wire layer, pure and independent of the
simulated target under `backend/tools/`; `ads_client.py` opens one deadline-
bearing connection on a capability and speaks the six commands;
`preflight.py` reports what a registered target answers and never raises for
a target's failure. The product never adds a route -- the pre-flight names
the one to add.

At `P16-F` (record `0138`) the staged deploy joined them, and it is the first
thing in this package that speaks to a controller as a JOB rather than as a
route: `staging.py` is pure file and text work -- the containers copied into a
per-job folder, the variable inventory scanned out of the copies, the numbered
checklist and the record -- and `deploy.py` holds the wire models, the watch
over the pre-flight and the task itself. It reads the controller and writes
nothing to it: the only method it calls on a connection is `symbol_info`. The
first controller write was still `P16-G`'s then, and the AST allowlist that
holds that claim is scoped to those two files by name, so it keeps meaning
what it says now that a third module writes on purpose.

At `P16-E` (record `0142`) the test-case drafter joined them, and it speaks
to nothing at all: `cases.py` holds the four wire models `P16-A` declared,
the sixth agent prompt's reply shape and the tool's checks over it, and
`case_store.py` is the fifth fixed-key file under the data dir with the
draft-and-approve gate on top of it. Neither reaches a target; the route
module drives them.

At `P16-G` (record `0144`) the run executor joined them, and it is **the
first thing in this product that writes to a PLC**: `run.py` holds the three
result models, the seven refusals that stand in front of the first write and
the engine that drives a batch of cases, and `run_store.py` is the seventh
accumulating producer under the data dir. What makes the write safe is not
one check but their ORDER -- the guard again at lease time, then the hold on
the target, then that the batch names no case id twice, then a person's
approval of every case, then the requirements they were drafted from, then
the deploy whose inventory bounds them, then every value against the target's
own declared type -- with nothing written until all of them have passed. The
run is what consumes `case_store.load_approved`, which shipped one block
earlier with its refusal and no caller.
"""
