# AutomationAI — overview

One document, two pages. Page 1 is written for the leadership of the site receiving
this package. Page 2 is the project's own status summary, written for its board.

---

## Page 1 — for the site's leadership

**The problem.** Your machines run on controller programs written in a specialised
language (Structured Text, in the TwinCAT 3 environment). A small number of engineers
carry those programs in their heads. Every change is careful, slow work: understanding
which routine touches which signal, editing files in a format that punishes hand
editing, and testing the result. The engineers who can do this safely are scarce, and
each change takes hours of their time before anyone would trust it near a machine.

**What AutomationAI does.** It installs on one Windows computer. Pointed at a copy of a
controller project, it reads every routine and builds a map of the program: which
routines call which, which variables they share, where each piece of data comes from.
An engineer then describes a change in plain words. The tool drafts that change and
shows the engineer the exact difference against the current code — every line that
would be added or removed, before anything is touched.

**What it does not do.** It never connects to a machine or to the plant network; it
works on one computer, on a copy. It does not change anything on its own; every draft
remains a proposal until a person accepts it. And it does not replace your own test and
commissioning procedures — it prepares a change for the engineer, it does not certify
one.

**What happens to your source code.** The project folder you point it at is only ever
read. All work happens inside the tool's own workspace copy. Nothing reaches your
project until a person has reviewed the exact difference and pressed **Apply** — and
before applying, the tool writes a backup of every file it is about to change. A
finished change leaves the workspace only through an explicit export step. One step
involves an outside service: generating a draft sends the selected code excerpt to the
language-model provider your administrator configured, and the screen can show the
exact text before it is sent.

---

## Page 2 — for our board: what was built, what was measured

**Version 4.0.0, cut 2026-09-14. Version 3.0.0 was cut 2026-08-28; version 2.0.0,
2026-08-26; version 1.0.0, 2026-08-21.** An offline-first
desktop tool: TwinCAT
Structured Text projects read into a code graph, plain-language change requests drafted
by a language model, an exact preview of every proposed edit, apply-with-backup, and
export. Backend and interface run entirely on the local machine; the one generation
step talks to the configured provider.

**Measured, not asserted.** Version 1.0 was declared complete against a six-criterion
acceptance set (internal record 0077), each criterion backed by a named evidence file:

- the sample project ingests cleanly and the parser's golden tests pass;
- malformed Structured Text degrades with a recorded warning — ingest never aborts;
- context assembly respects a configured token budget;
- a finding on a parsed node maps back to the correct line of the original file;
- the hardest fixture (compiler pragmas, direct hardware addresses) survives the
  read-edit-write path without loss;
- unwrap, edit, rewrap yields a minimal one-hunk difference with container identity
  preserved — re-proven on the installed product, not only in tests.

Two of the original eight criteria were formally moved to 2.0.0 rather than silently
dropped: the multi-language path (visualisation scripting and database layers) and the
cross-controller network-exchange map.

**Numbers as of 2026-08-26, on the development line:** 1,359 automated backend tests
pass, alongside 86 in the frozen C# solution. The installer places 566 files, of which
96 are the backend bundle built from hash-pinned dependency locks — **both of those
counts were measured on the 1.0.0 package, and none of the 2.0.0, 3.0.0 or 4.0.0 cuts
re-measures them**, because none of them builds anything (internal records 0106, 0120,
and the 4.0.0 cut's own evidence); expect more at 4.0.0, whose bundle carries the NuSMV
engine added at 3.0.0 and the simulation modules added at 4.0.0. The field kit on
this media is eight documents, including a twenty-case test plan.

**What 2.0.0 adds ("Check it"):** requirement extraction, where free
text becomes a requirement list a person reviews and approves before anything is
generated; a verification agent that must quote the code it is judging — a claim whose
quotation cannot be located is refused — first measurement on hand-planted defects: 5/5
precision, 5/8 recall, and all three misses were found and described by the agent —
they surfaced outside the requirement-scoped pass/fail channel, a finding about the
report format rather than the model; a bounded repair loop — at most three iterations, off by
default, and built so it can never fail a generation that would otherwise have
succeeded; an evaluation harness with a golden task set (eight hand-planted defects,
four clean controls) so every later number has a fixed baseline; and a vendored public
test corpus that exceeds the reference plant project on the measures that matter
(largest container 76,757 bytes against 64,126; largest single routine 1,804 lines
against 1,716).

**All of that is now closed.** Loop visibility in the served page, the cross-controller
network-exchange scanner and its two-project proof, the formal-verification feasibility
spike, the acceptance drill on the installed product and the version cut itself have all
landed. The spike shipped no product code by design — it answered a feasibility question
and its result informed 3.0.0.

**What 3.0.0 adds ("Prove it"):** formal verification behind an explicit opt-in. A
requirement can be formalized into a temporal-logic property — drafted by a model,
reviewed and approved by a person before anything runs — then checked by the bundled
NuSMV engine against an SMV model translated from the generated code, with
counterexamples rendered in the engineer's own symbol names and fed to the repair loop.
The engine is digest-pinned, installed inside the SHA-256-manifested payload, and never
downloaded at runtime. **The acceptance drill measured the prover making the two
headline numbers worse, and the changelog says so on its face** (internal records 0119,
0120): detection found 4 planted defects with the prover on against 5 with it off,
repair fixed 3 of 12 fixtures against 4, both regressions one root cause — and a
journey that never formalizes a requirement takes the same code paths 2.0.0 did.

**What 4.0.0 adds ("Run it"):** simulation-in-the-loop over TwinCAT ADS, against a
simulated controller only. A person registers a simulation target on an allowlist — the
Production Safety Interlock, built before any code that could reach a controller existed,
default-deny, and enforced in the backend — and the tool then checks the target is
reachable, stages a deploy the engineer activates under guidance, drafts test cases from
the approved requirements or builds them from a fault log recorded on a real machine, and
runs only the cases a person approved, refusing before its first write when anything does
not match. OPC-UA moved to 5.0.0. Before the cut the whole release was reviewed read-only
— 202 findings, every one dispositioned — and fifteen fix rows closed what the review
asked to have fixed (internal record 0161). **Measured on the installed product against
the simulated controller:** all five acceptance clauses met, the telemetry clause against
a hand-authored log. **Measured once against real TwinCAT 3.1.4024.78:** the pass
succeeded with findings — nine drafted cases passed twice, including cases that depend on
the program reacting — and three defects were registered and are not fixed in this
release: the telemetry reader refuses a genuine TwinCAT Scope export, a runtime that has
never been activated cannot receive a deploy, and the test project every earlier drill
used does not open in the TwinCAT editor. The release number and its tag move; the
contract version the local API reports does not, because nothing in the contract broke.
This page states no dates for what is still ahead, by design.
