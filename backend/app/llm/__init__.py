"""The LLM provider layer (block `P2-A`, decision `0029`).

Three modules, one public surface:

- `provider` - the `LLMProvider` abstraction, the `ModelProfile` field list
  from `BLUEPRINT_V2_4.md:111`, and the two transports.
- `credentials` - DPAPI-protected storage for an outbound API key, plus the
  one-time console command that writes one.
- `structured` - block `P2-C`, decision `0031`: the prompt template loaded
  from `backend/prompts`, the shape a generated answer must arrive in, and
  the bounded validate-and-retry loop around it.

`backend/app/routes/generate.py` is the first caller of all three (block
`P2-D`, decision `0032`): it resolves a provider from the `AUTOMATIONAI_LLM_*`
environment, lazily and never at import, and drives `generate_structured`.
"""
