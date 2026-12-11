# Domain Docs

How the engineering skills should consume this repo's domain documentation when exploring the codebase.

This repo is **single-context**: one `CONTEXT.md` at the root, with all architectural decisions in `docs/decisions/`.

> **Note on the ADR path.** The skills' default convention is `docs/adr/`. This repo keeps its ADRs in **`docs/decisions/`** (`0001-ui-framework.md` … `0016-engine-resolution-contract.md`). Read and write ADRs there.

## Before exploring, read these

- **`CONTEXT.md`** at the repo root, or
- **`CONTEXT-MAP.md`** at the repo root if it exists — it points at one `CONTEXT.md` per context. Read each one relevant to the topic.
- **`docs/decisions/`** — read ADRs that touch the area you're about to work in. In multi-context repos, also check `src/<context>/docs/decisions/` for context-scoped decisions.

If any of these files don't exist, **proceed silently**. Don't flag their absence; don't suggest creating them upfront. The `/domain-modeling` skill (reached via `/grill-with-docs` and `/improve-codebase-architecture`) creates them lazily when terms or decisions actually get resolved.

## File structure

Single-context repo (this repo):

```
/
├── CONTEXT.md
├── docs/decisions/
│   ├── 0001-ui-framework.md
│   └── 0016-engine-resolution-contract.md
├── backend/
└── frontend/
```

Multi-context repo (presence of `CONTEXT-MAP.md` at the root) — for reference only; not this repo today:

```
/
├── CONTEXT-MAP.md
├── docs/decisions/                    ← system-wide decisions
└── src/
    ├── ordering/
    │   ├── CONTEXT.md
    │   └── docs/decisions/            ← context-specific decisions
    └── billing/
        ├── CONTEXT.md
        └── docs/decisions/
```

## Use the glossary's vocabulary

When your output names a domain concept (in an issue title, a refactor proposal, a hypothesis, a test name), use the term as defined in `CONTEXT.md`. Don't drift to synonyms the glossary explicitly avoids.

If the concept you need isn't in the glossary yet, that's a signal — either you're inventing language the project doesn't use (reconsider) or there's a real gap (note it for `/domain-modeling`).

## Flag ADR conflicts

If your output contradicts an existing ADR, surface it explicitly rather than silently overriding:

> _Contradicts ADR-0010 (graph and parser contract freeze) — but worth reopening because…_
