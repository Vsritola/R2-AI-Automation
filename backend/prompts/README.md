# Prompts

Agent prompt templates, per the blueprint's §13 repository layout: every
system prompt the backend sends is a template file here, never inlined in
code (`BLUEPRINT_V2_4.md:116`). Each template carries an `id` and a
`version` in front matter; `backend/app/llm/structured.py` owns the parser.

Seven templates live here, one per LLM-facing subsystem:

- `generate_st.md` — code generation.
- `requirements.md` — requirement extraction.
- `verify_st.md` — the verification agent.
- `repair_st.md` — the repair loop.
- `formalize.md` — formal-property drafting.
- `sitl_cases.md` — simulation test-case drafting.
- `telemetry_replay.md` — telemetry column mapping for a replay import.

Until `P15R-L` (P15D-07) this file still described the directory as
deliberately empty, with no route yet issuing a real prompt — true when it
was written at Milestone 1, then carried forward false beside five shipped
prompts that four adapters render and send.

## The `rules/` subfolder

`rules/` holds **rule pages**, not templates (`P17-B`, record `0178`; `0034`,
`BLUEPRINT_V2_5.md` section 17.6): one Markdown file per language-and-vendor
pair -- `st_twincat.md` first, `quickscript_wonderware.md` second, `sql_mysql.md` third, `cpp_twincat.md` fourth, `csharp_twincat.md` fifth -- carrying what the engine should know about
identifier rules, container formats, idiom and naming conventions and vendor
quirks. A rule page's header is the same front matter a template carries, read
by the same scanner, plus three fields a template's does not have: `language`,
`vendor` and `title`. The two censuses of this folder (`test_repair.py`,
`test_verification.py`) glob its top level only and do not descend into
`rules/`, so a page is counted by `backend/tests/test_rule_library.py` instead;
`backend/app/rule_library.py` owns the loader and the listing, and
`backend/app/rule_reader.py` is what puts a page in front of a model: from
`P17-S` (record `0183`) the active page for every language travels in
`generate_st.md`'s last section, each page inside a `rule_page` block
carrying its id, language and version, below the untrusted-content rule
that ranks it. No other template renders a page yet.
