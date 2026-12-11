# 0171 — P16R-L: the delegated CLI runs with no tool and no MCP server, the declaration is the whole system prompt and travels by file, and a budget that cannot fit it sends nothing from any caller

- **Date:** 2026-09-11
- **Status:** accepted
- **Block:** `P16R-L`, lane L3 (`backend/app/llm/**`, serial), discharging three
  entries of the `P16-M` sheet under `0161` decision 1: `P16M10-01`, `P16M10-02`,
  `P16M10-03`. `0020` decision 6 requires the record twice over: decisions 2–4
  change a child-process argument vector (`0029` decision 3's surface) and
  decisions 3–5 change how and whether the untrusted-content declaration reaches
  the model (`0031` decision 5's surface). The brief's X5 adds a third reason —
  `0161` decision 14 left two forks open, replace-versus-append and
  flag-versus-file, and directed this record to answer both **before the argv
  edit**, or halt. Both are answered below, from the records and from the
  measurement, and the argv was edited after this file existed.
- **Model:** Fable 5.1 (`claude-fable-5-1`), the brief's `model: fable-5` (`0161`
  decision 22); checked first on entry, no routing deviation. One session, solo:
  the prompt read *"no helpers solo"*, the prompt-forbids form, so the helper
  question was not put. No `Agent`, `Workflow` or subagent call was made.
- **Base commit at authoring:** `9251e9b` (HEAD, `ahead 1` of `f655f9e` by
  `P16R-K`'s RC-4 verdict). F1–F4 rederived clean before any edit: `grep -c` over
  `provider.py` for a tool or permission flag reads `0` with exit 1 (the passing
  shape of an absence check); the concatenation at `provider.py:536`; the
  `provider.complete(attempt_prompt, system=system)` call at `formalize.py:513`
  with `payload.system` handed unread at `routes/requirements.py` (1),
  `eval/runner.py` (2) and `eval/formalize.py` (1); the argv pin's *"is a test
  failure rather than a quiet widening"* sentence at `test_llm_provider.py:592`.
- **Amends / corrects:** nothing frozen. Takes what **`0044` decision 7** deferred
  (*"a decision for a block that owns the lane, taken with a test that pins it"*):
  the concatenated system prompt is replaced, not reworded around. Extends
  **`0125` decision 1** from `generate_task` to the second product caller and the
  two harness callers `0125` decision 2 scoped out in writing. Leaves the P15D-era
  replay key (`transcript.py:101-116`) exactly as it is — see decision 4.
- **Related:** `0161` D1, D5, D14, D18, D22; `0125` D1, D2; `0044` D7; `0031` D5;
  `0029` D3; `0069` D6 (the budget variable stays out of the sentence); `0042`
  D2/D3 (`ERROR_HELP`); `0047`/`DEF-36` (the neutral cwd); `0045` D3 (one rule for
  both transports); `0085` D6 (the phone); findings `P16M10-01/-02/-03`,
  `P16M10-04/-05` left as the candidates the sheet already names.

## The three findings being closed

- **`P16M10-02` (S1, safety-critical).** `build_argv` emitted `--print
  --output-format json --model <id>` and nothing else, so the delegated CLI ran a
  print-mode session with whatever tools the installed tool gives such a session by
  default, while reading untrusted project content. The review started no provider
  process, so the tool's live defaults were unmeasured.
- **`P16M10-03` (S5, safety-critical).** On the default transport the system prompt
  was the head of the user turn — `stdin_text = f"{system}\n\n{prompt}"` — so the
  declaration's own sentence that the engineer's request *"is delivered to you
  separately from the project content"* was a paragraph break. `0044` decision 7
  observed it and deferred it; no row had taken it since.
- **`P16M10-01` (S1, safety-critical).** `formalize_requirements` sends whatever
  `system` it is handed, and its product caller and both harness callers hand it
  `payload.system` with no read of the bundle, so a budget that cannot fit
  `formalize.md` sends the requirements and the code with no declaration — the shape
  `0125` closed at `generate_task` and scoped to that one caller.

## The operator's answer and instruction, verbatim

`0161` decision 14, which binds this row, in full:

> **Operator's answer (13): *"Restrict it to answering only, flags verified first
> (Recommended)"*, under the opening instruction quoted below.** Binding on `P16R-L`,
> in this order:
>
> 1. **First step, before any edit:** verify the installed Claude CLI's flag spellings
>    against its own help output and **record them**. No provider process ran anywhere
>    in the review; `P16M10-02` and `P16M10-03` are the two facts in this gate with no
>    measurement behind them.
> 2. Start the delegated program with **every tool disallowed** (the repository's own
>    `--disallowedTools` precedent) and pass the system prompt through the program's
>    system-prompt flag if the check finds one. The installed tool documents **two**
>    system-prompt flags (replace and append) plus file forms and two tool flags; the
>    row's record answers replace-versus-append and flag-versus-file **before** the
>    argv edit.
> 3. **If no tool-restriction flag exists, the row halts** with the finding. It does
>    not guess.
>
> The argv pin is an exact list, so every flag added is named in it.
> `ERR_FORMALIZE_BUDGET_TOO_SMALL` is a **new** code and moves both exact code
> censuses.
>
> **The operator's opening instruction, verbatim, which reshaped questions 13 and 14:**
>
> > *"Two facts no probe measured must be settled inside the wave rather than at the
> > gate: the installed CLI's tool flags, and the bench."*

## Decision 1 — X1: the installed tool's flags, captured and then measured

**Captured from `claude --help`, version `2.1.240`, invoked from PowerShell in a
scratch directory holding no `.claude/settings.json` (the repository's own
configuration was not loaded), before any edit.** The exact spellings, as the tool
prints them:

| Job | Spelling in the help | Help text, verbatim |
|---|---|---|
| tool restriction | `--tools <tools...>` | Specify the list of available tools from the built-in set. Use "" to disable all tools, "default" to use all tools, or specify tool names (e.g. "Bash,Edit,Read"). |
| tool restriction | `--disallowedTools, --disallowed-tools <tools...>` | Comma or space-separated list of tool names to deny (e.g. "Bash(git *) Edit") |
| tool restriction | `--allowedTools, --allowed-tools <tools...>` | Comma or space-separated list of tool names to allow (e.g. "Bash(git *) Edit") |
| tool restriction | `--permission-mode <mode>` | Permission mode to use for the session (choices: "acceptEdits", "auto", "bypassPermissions", "manual", "dontAsk", "plan") |
| MCP restriction | `--strict-mcp-config` | Only use MCP servers from --mcp-config, ignoring all other MCP configurations |
| system prompt, replace | `--system-prompt <prompt>` | System prompt to use for the session |
| system prompt, append | `--append-system-prompt <prompt>` | Append a system prompt to the default system prompt |
| system prompt, file forms | `--system-prompt-file`, `--append-system-prompt-file` | **Not in the options table.** Named only inside `--bare`'s text: *"Explicitly provide context via: --system-prompt[-file], --append-system-prompt[-file], ..."* |

Two further lines settle replace-versus-append from the help alone:
`--exclude-dynamic-system-prompt-sections` reads *"Only applies with the default
system prompt (ignored with --system-prompt)"*, so `--system-prompt` displaces the
default; and `--append-system-prompt` says *"to the default system prompt"*, so the
append form keeps it.

**A `--help` line is a spelling, not a behaviour**, and two of the eight spellings
are not even in the table, so the capture was followed by two probes, both without a
model call and both driven from Python `subprocess` so that an empty-string argument
travels exactly as the product's `asyncio.create_subprocess_exec` sends it
(PowerShell 5.1 drops empty arguments to a native command — the first probe of this
session, in PowerShell, fed the tool `--tools --version` and the tool swallowed
`--version` as a tool name; that capture is in the evidence as the reason the
probes moved to Python):

1. **Parse acceptance.** `claude --print --output-format json --model opus <flag>`
   with empty stdin. A parse that succeeds ends at the tool's own *"Input must be
   provided either through stdin or as a prompt argument when using --print"*; an
   unknown flag ends at `error: unknown option`. The control (`--no-such-flag-p16r-l`)
   fails as unknown; every candidate above is accepted, including both `-file` forms;
   `--tools` with no value is refused with `argument missing`, which is the fact that
   makes the empty string load-bearing (decision 2); and `--system-prompt-file` naming
   a file that does not exist ends at `Error: System prompt file not found: <path>`,
   so the file is read at startup, before the input check.
2. **Effect on the tool list, from the tool's own `init` event.** With
   `ANTHROPIC_BASE_URL` pointed at a closed loopback port (`http://127.0.0.1:9`), so
   the first API request fails at connect and no request leaves the machine, the
   tool still emits its `system`/`init` event under `--output-format stream-json
   --verbose`, and that event lists the session's `tools` and `mcp_servers`. Four
   arms, same scratch cwd, the product's own six-name environment:

   | Arm | argv tail | `init.tools` | `init.mcp_servers` |
   |---|---|---|---|
   | A control | *(none)* | **76** — 22 built-in plus 54 MCP | 4 connected (`plugin:claude-mem:mcp-search`, three `claude.ai` connectors) |
   | B | `--tools ""` | **54** — every built-in gone, every MCP tool still offered | 4 connected |
   | C | `--tools "" --strict-mcp-config` | **0** | **0** |
   | D the precedent | `--disallowedTools *` | **0** | 4 connected |

   Arm A is the measurement `P16M10-02` said was missing: on this machine the default
   print-mode session offers the model seventy-six tools, among them `Bash`, `Write`,
   `Edit`, `WebFetch`, and Gmail, Calendar and Drive connectors from the user's own
   `claude.ai` configuration.

**The `claude-api` skill.** `0166` decision 10 turned it off at `TE-S1` and bound this
row to turn it on at its start and off before its close. It was turned on by emptying
the `skillOverrides` object in `.claude/settings.json` (byte-level, LF kept), the
running session listed it within the same turn, and it was invoked. It is the Claude
API and SDK reference — models, pricing, parameters, tool use, Managed Agents — and
carries **no Claude Code CLI flag reference**, so it settled nothing here; the help
output stays the authority, exactly as `0029` decision 3 rested on it. The file was
restored to its committed bytes before preflight; the staged set carries no
`.claude/settings.json`, which is the detector the `TE-S1` carry-in designed.

## Decision 2 — every tool disallowed: `--tools ""` and `--strict-mcp-config`

**`build_argv` passes `--tools ""` and `--strict-mcp-config`, in that order, on every
call.** The argv pin names both.

Reasons, in the order they decided it:

1. **`--tools ""` is the one spelling whose documented meaning is the requirement.**
   *"Use "" to disable all tools"* is the tool's own sentence. Every other candidate
   names tools, and a name list goes stale the day the tool adds one.
2. **`--tools ""` alone is not *every* tool.** Arm B: 54 MCP tools remain, because the
   flag governs *"the built-in set"* and the user's own MCP configuration — plugins,
   `claude.ai` connectors — is attached regardless of cwd. `_neutral_working_directory`
   keeps *project* configuration out of the child (`DEF-36`) and deliberately leaves
   user configuration in (the sign-in lives there), so a user who installs an MCP
   server for their own sessions hands it to every product call. `--strict-mcp-config`
   with no `--mcp-config` is the documented way to attach none: arm C, `0` tools, `0`
   servers, no MCP process started.
3. **The empty string fails closed.** The tool refuses `--tools` with no value
   (`argument missing`, exit 1), and `--tools` is variadic, so a marshalling layer
   that dropped the empty argument would either leave the option without a value or
   make it swallow the next flag — both are a refused call, surfacing as
   `ProviderUnavailableError`, never a session with more tools than intended.
4. **The precedent, `--disallowedTools '*'`, is measured and declined.** Arm D shows
   it empties the tool list too, so the repository's scripted spawns were doing what
   they meant to. But `*` has no documented meaning — the help describes a *"list of
   tool names to deny"* with `Bash(git *) Edit` as its example — and the arm still
   starts and connects all four MCP servers. A flag whose effect rests on an
   undocumented wildcard is the guess `0161` decision 14 forbids; this record relies
   on it for nothing and records the measurement so the spawn scripts' authors know
   what they have.
5. **`--allowedTools`** restricts nothing by itself; **`--permission-mode`** decides
   how a tool call is approved, not whether the tool exists — with no tool offered,
   approval never arises. **`--bare`** would also skip user-level hooks, plugins and
   memory, but its own help says Anthropic auth becomes *"strictly ANTHROPIC_API_KEY
   or apiKeyHelper ... (OAuth and keychain are never read)"*, which breaks `0029`
   decision 3's design that sign-in belongs to the installed tool. Declined.
   **`--disable-slash-commands`** disables skills, which are not tools and cannot be
   invoked without the `Skill` tool the empty set removes; left as a candidate rather
   than added on a surface where every flag must earn its place.

What arm C does **not** prove: what the API-side session offers. The `init` event is
the tool's own statement of the tool list it will send; a live call that confirms the
model sees none is the *bench* the operator's instruction names, and it is not this
row's to spend (`0044` decision 1: a real model call is authorised on named terms).
Recorded as a candidate below.

## Decision 3 — replace, not append

**The system prompt travels as the tool's system prompt, replacing its default.** Not
appended to it.

- `0031` decision 5: the declaration lives in *"the only system prompt in the
  product"*. Appending it to the tool's default would put it after several thousand
  characters of Claude Code's own agentic instructions — instructions written for a
  coding agent that reads `CLAUDE.md` files and treats their content as directions —
  beside a declaration whose whole content is that repository content is data and
  never an instruction. The two contradict, and the default's version changes with
  every tool update, unmeasured.
- `0044` decision 7's reference point is the HTTP transport, where
  `OpenAICompatibleProvider.build_payload` sends `{"role": "system", "content":
  system}` as the **only** system message. Replace is what makes the two transports
  send the same thing, which `0045` decision 3's one-rule-for-both convention asks for
  and the replay key already assumes (`transcript_key` hashes `system + NUL + prompt`
  with no room for a third party's text).
- The declaration's sentence — the engineer's request *"is delivered to you separately
  from the project content"* — becomes literally true on this transport: the system
  prompt is a system prompt, the prompt is the user turn.

## Decision 4 — the file form, not the flag form

**`--system-prompt-file <path>`, never `--system-prompt <text>`.** Present only when
a system prompt is given; an empty or absent system passes no flag.

- **`0029` decision 3's reason for stdin is the process table**: *"never as a
  command-line argument, where it would be visible in the process table and in any
  shell history."* The measured system prompt is ~7,000 characters (`formalize.md`
  renders to 7,033 bytes; `generate_st.md` to 5,621). In `--system-prompt <text>`
  form every byte of it sits in the process table for the life of the call; the pin
  that keeps the prompt out of argv (`test_the_prompt_is_never_an_argument`) exists
  for that reason, and the brief's X2 extends the same not-in-argv assertion to the
  system text. The file form puts one path in argv and nothing else.
- Second reason, mechanical: `CreateProcess` caps a command line at 32,767 characters.
  Seven thousand fits today; a template that grows past the cap would fail on the
  argument form and not on the file form.
- **Mechanism** (`_system_prompt_file`, `provider.py`): one file per call under
  `<data dir>/llm/system/` — beside the neutral cwd, never inside it, so the child's
  cwd stays the empty directory `DEF-36` chose — created by `tempfile.mkstemp` so the
  name is unguessable and the file is the product's before it is written; UTF-8 (all
  seven shipped templates are pure ASCII, censused this session, so the encoding
  question cannot arise today); the absolute path in argv; removed in `finally` after
  the child has exited or been killed. A removal that fails — a scanner holding the
  handle, which Windows reports as `PermissionError` — is not raised: the call's
  outcome is the model's answer, and what the file holds is the rendered template the
  caller passed as `system`, which in every shipped caller is a template and never
  project content. The pins: the file's text at call time equals `system`, the text
  appears in no argv element and not in stdin, stdin is the prompt alone, and the
  file is gone after the call on both the success and the non-zero-exit paths.
- **`None` and `""` stay one thing.** `AnthropicCliProvider.complete` passes no flag
  for either, exactly as it sent the bare prompt for either before; `transcript_key`'s
  documented reason for keying them the same (`transcript.py:104-106`) is unchanged
  and untouched.

## Decision 5 — `0125` decision 1 at every caller, and the code it mints

**Every caller that sends a `build_prompt_payload` payload reads the bundle's FIXED
sections back before the call, and a section the budget could not fit means nothing
is sent.** `generate_task` has had this since `0125`; both SITL routes carry it
(`routes/sitl.py:690`, `:1374`); this row adds it to the three remaining callers.

- **One helper, three callers.** `require_fixed_sections_delivered(bundle)` in
  `backend/app/requirements/formalize.py` raises `FixedSectionExcludedError` (a
  `ValueError` carrying `section` and `budget`) when `agent_instructions` or
  `user_prompt` has a non-empty `excluded` list — the read `0125` decision 1 chose
  over the `system == ""` test, for the reason it gives: the bundle distinguishes *"the
  caller passed no instructions"* from *"the budget dropped them"*. Its natural home
  is `backend/app/context/budget.py` beside `SectionName`; that tree is forbidden to
  this row, so it lives with the formalizer that is its first product caller and the
  runner imports it from there. The move is a candidate.
- **The route** (`requirements_formalize_task`) maps the error to
  `RequirementsFailure(ERR_FORMALIZE_BUDGET_TOO_SMALL, ...)`, a job failure on the
  same pattern as `ERR_GENERATE_BUDGET_TOO_SMALL`: the check sits after
  `build_prompt_payload` and before the *"Asking the model"* progress report, so it
  reports under the phase that was selecting context (`0045` decision 2); it moves no
  HTTP envelope (`POST /requirements/formalize` still declares `202, 401, 422, 500`);
  the message names the budget and the section and adds the request's `budget` field,
  and — `0069` decision 6 — never the environment variable. The stored document is
  untouched, because `write_draft` is never reached.
- **The harness's generation arm** (`run_task`, `eval/runner.py`) takes the read
  immediately after assembly, inside the scored `try`, before the token count and
  before `generate_structured`. `classify` maps by type and has no case for it, so it
  folds into **`FailureStage.HARNESS_ERROR`** with `detail` reading
  `FixedSectionExcludedError: the context budget of N tokens cannot fit the
  agent_instructions section, so nothing was sent to the model` — the honest stage,
  because a task whose budget cannot carry the declaration is a fact about the
  harness's configuration, not about the model. The row reports `reached=None`,
  `attempts_used=0`, `prompt_tokens=0`. In replay mode the proof is structural: a
  runner that reached the provider would look up a key the transcript does not hold,
  and `TranscriptMissError` is deliberately not scored — it escapes `run_suite`.
- **The harness's formalize arm** (`draft_for_fixture`, `eval/formalize.py`) takes
  the read after assembly and lets the error propagate, exactly as it lets the
  nothing-formalizable `ValueError` propagate and for the same stated reason: a
  fixture whose budget cannot fit the declaration is a run-level fact, not a scored
  row. `run_formalize` therefore aborts before any call is spent. Reachable only
  through `AUTOMATIONAI_CONTEXT_BUDGET`, since that caller passes `budget=None`.
- **The code is new** — `ERR_FORMALIZE_BUDGET_TOO_SMALL` existed nowhere in the tree,
  measured at `P16-M` and again at this row's open — so `0125` decision 2's order
  applies: the `ERROR_HELP` sentence lands in `app.js` **first**, both exact censuses
  fire reporting 119 against 118 with both sibling directions green, and only then do
  `test_ui_generate.py`'s and `test_ui_sitl_replay.py`'s numbers move, each amended
  with a paragraph naming this row and never weakened. `P16R-O` writes the code into
  the frozen document, which is why that row waits on this one.

## Decision 6 — X4: every assemble-and-send site, read, with a verdict

`0161` decision 5 folded the targeted read into this row's second step. A census by
`git grep` over the tracked blobs of `backend/app/**/*.py` and `backend/eval/**/*.py`
for `build_prompt_payload(`, `provider.complete(`, `generate_structured(`,
`render_*_prompt()` and `system=`, every hit read:

| Site | What it does | Verdict |
|---|---|---|
| `routes/generate.py:621`, `:661` | budgeted bundle → `generate_structured` | read-back present since `0125` (`:636-656`); forbidden here; nothing to do |
| `routes/sitl.py:664`, `:747` | budgeted bundle → SITL cases | read-back present (`:690`, `ERR_SITL_CASES_BUDGET_TOO_SMALL`) |
| `routes/sitl.py:1405`, `:1510` | budgeted bundle → telemetry replay | read-back present (`:1374`, `ERR_REPLAY_BUDGET_TOO_SMALL`) |
| `routes/requirements.py:512`, `:524` | budgeted bundle → `formalize_requirements` | **no read-back — fixed here (decision 5)** |
| `eval/runner.py:208`, `:219` | budgeted bundle → `generate_structured` | **no read-back — fixed here** |
| `eval/formalize.py:311`, `:323` | budgeted bundle (`budget=None`) → `formalize_requirements` | **no read-back — fixed here** |
| `routes/context.py:106`, `:194`, `:205` | previews | nothing is sent; not a seam |
| `requirements/extract.py:115`, `:121` | `render_requirements_prompt()` straight to `provider.complete` | no budget touches the system text; the declaration cannot be excluded; not a seam |
| `repair/repair.py:250`, `:253` | `render_repair_st_prompt()` straight to `generate_structured` | same; `0125` decision 2 verified it, re-verified |
| `verification/verify.py:176`, `:182` | `render_verify_st_prompt()` straight to `provider.complete` | same |
| `sitl/cases.py:1009`, `sitl/replay.py:1041`, `llm/structured.py:450`, `requirements/formalize.py:513` | the retry loops; each sends the `system` its caller handed it | the callers above are where the read belongs, and each is listed |
| `llm/provider.py:298`, `:536` | the two transports | `:536` is `P16M10-03`, fixed here (decisions 3–4) |
| `eval/transcript.py:148`, `:152` | the recorder passes `system` through and stores it | no assembly; not a seam |
| `context/sources.py:471`, `:653` | the assembly itself | `agent_instructions` is framed by `_section_text` from the included chunks alone: no project content enters `system` |

No defect outside this row's three entries was found at any site. `eval/extraction.py`,
`eval/verification.py` and `eval/repair.py` call no `build_prompt_payload` (grep exit 1)
and send the fixed templates above; they are on the table by inheritance.

## Decision 7 — what this row leaves named

Candidates, written into `PROGRESS.md` beside the record, not owned here:

1. **User-level hooks, plugins and memory still load into the child.** Arm A shows
   the user's `claude-mem` plugin and `claude.ai` connectors attached; decision 2
   removes their *tools*, but a user-scope `SessionStart`/`UserPromptSubmit`/`Stop`
   hook still runs inside every product call and sees the prompt, and this row did
   not measure what it captured. `--bare` is the tool's own answer and breaks
   sign-in; `--setting-sources` is the other candidate spelling. Lane L3; a record.
2. **The bench** (`0161` decision 2 item 9, the operator's instruction): one authorised
   live call under the shipped argv, confirming from the API side what the `init`
   event states.
3. **`require_fixed_sections_delivered` moves to `context/budget.py`**, and
   `generate_task`'s inline copy and both SITL routes' call it, when a row next owns
   that tree.
4. **`--disable-slash-commands`** on the argv, if skills' descriptions are ever found
   in the child's system prompt after decision 3.
5. `P16M10-04` and `-05` stay the candidates the sheet made them.

## The pins

- Decision 2: `test_the_prompt_is_never_an_argument` (`test_llm_provider.py`), the
  exact vector extended in place by three elements, its two other assertions kept.
- Decisions 3–4: `test_the_system_prompt_travels_by_file_and_never_in_argv_or_stdin`,
  `test_an_empty_system_passes_no_flag_and_keys_as_none`,
  `test_the_system_prompt_file_is_removed_when_the_child_fails` (same file).
- Decision 5, the route: `test_a_budget_that_cannot_fit_the_declaration_sends_nothing`
  (`test_requirements_route.py`, on `test_generate_route.py:502`'s pattern — a typed
  failure, zero provider calls, the stored document byte-identical).
- Decision 5, the runner: `test_a_budget_that_cannot_fit_the_declaration_is_a_harness_error_and_looks_up_nothing`
  (`test_eval_replay.py`, through `run_suite`).
- Decision 5, the formalize arm: `test_a_budget_that_cannot_fit_the_declaration_drafts_nothing`
  (`test_eval_formalize.py`, through `draft_for_fixture` against the real corpus with
  `AUTOMATIONAI_CONTEXT_BUDGET=1`).
- Decision 5, the censuses: `test_ui_generate.py` and `test_ui_sitl_replay.py` at 119.

Each pin is mutation-tested in the block's evidence — the flag dropped, the file
form reverted to the concatenation, each caller's read removed, the sentence removed,
each census number reverted — and restored by SHA-256.

## Consequences

- The delegated CLI is, on this transport, a completion engine: no built-in tool, no
  MCP tool, no MCP server, the product's declaration as its entire system prompt, the
  untrusted content on stdin. `0027:174-180`'s disclosure threat is unchanged in kind
  — the bytes still leave the machine through the installed tool — and narrower in
  reach, because the process that carries them can no longer act on them.
- The `0044` decision 7 observation is closed rather than reworded around: the
  declaration's *"separately"* is now a separate channel on both transports.
- `P16R-O` reads one more code from `routes/requirements.py`.
- `provider.py` now writes under the data directory on every call with a system
  prompt (`llm/system/`), beside the `llm/cwd` it already creates. `0038` decision 4's
  retention question gains no new producer in the harness — the harness's tests still
  redirect nothing and write nothing there, because they never construct the CLI
  provider.

## Standing obligations this record opens or leaves standing

- **SO-1** — the bench (decision 7 item 2): one live call, authorised on `0044`
  decision 1's terms, under the shipped argv.
- **SO-2** — the user-scope hook question (decision 7 item 1): measure what a
  user-level hook captures from a product call before deciding `--setting-sources`.
