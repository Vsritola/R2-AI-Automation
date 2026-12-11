"""The verification agent: the model quotes the code, the tool locates the quote.

`0096`. This package is the consumer `0094` decision 2 left waiting -- the
requirement extractor's producer and its consumer *"meet in Python at `P13-F`,
not on the wire"* -- and the engine behind the `200` `0087` decision 3 declared
and could not reach.

**Eight modules**, split the way `backend/app/requirements/` is split and
`backend/app/context/` before it. `0096` shipped the first four and this
sentence said *"four modules"* until `P14-F`; Phase 14 added the other four one
block at a time, so a count restated beside a set that grows is exactly the line
`CLAUDE.md`'s `SessionStart` bullet exists to stop being carried forward false.
Re-derive it rather than trusting it: `ls backend/app/verification/*.py`.

The agent, `0096`:

- `models.py` -- the reply shape and the promotion to a tool-vouched claim.
  Pure.
- `spans.py` -- the anchor resolver. Pure, and the **only** place coordinates
  are produced anywhere in that block.
- `verify.py` -- the adapter: one model call and the shared bounded-retry
  budget.
- `store.py` -- where a finished report is written. The **fourth** accumulating
  producer under `AUTOMATIONAI_DATA_DIR` (`0096` decision 5).

The engine, Phase 14:

- `engine_binary.py` -- where the engine's executable is. `P14-B`, `0107`
  decision 4. Resolves; never runs.
- `subset.py` -- what `BLUEPRINT_V2_5.md` section 9.2's *defined verifiable
  subset* contains, construct by construct, with the reason for each. `P14-C`.
- `smv.py` -- the ST-to-SMV translator, its symbol map and its bounded discrete
  clock. `P14-D` and `P14-E`.
- `engine.py` -- the runner and the counterexample parser. `P14-F`, `0109`.
  **The backend's second child-process site**, and the first whose input is
  derived from ingested project content -- which is why `0109` decision 1 makes
  it safety-critical and why `0029` decision 3's constraint list is re-satisfied
  and separately asserted there rather than inherited by resemblance.

**The one property that matters.** `VerifiedClaim` carries `req_id`, `status`,
`quote` and `notes`, with `extra="forbid"`, and nothing else -- so the model has
no field in which to put a coordinate, and a reply that volunteers one fails
validation and is retried. The tool searches the produced container text and
computes the span itself, refusing a quotation found zero times or more than
once. That is what turns `0081` decision 5's *"every evidence span in every
report resolves"* from a hope about the reply into a property of the machine:
under the rejected alternative -- the model returns line numbers -- a
hallucinated number still points at a real line and the criterion is satisfied
by construction. **A check that cannot fail is not a check** (`0096`
decision 1, `0077` decision 2).
"""
