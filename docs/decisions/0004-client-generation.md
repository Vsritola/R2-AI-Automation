# Decision D9: IPC Client Generation Strategy

- Date: 2026-07-28
- Status: Approved
- Decision: For Milestone 1, frontend/AutomationAI/Services/IpcClient.cs remains hand
  authored rather than generated from contracts/openapi.json. Generation from the
  OpenAPI spec, for example via NSwag or Kiota, is deferred to Milestone 2.
- Context: Blueprint Section 3 states the C# client is generated from the contract.
  At Milestone 1 only Job and ErrorEnvelope carry real payloads; the graph, context,
  and verification DTOs are still empty stubs pending the Milestone 2 parser and
  graph engine work. Generating a client now would produce churn as those schemas
  solidify and would not exercise the generator against the shapes that matter most.
- Consequence: contracts/openapi.json must still be expanded with requestBody and
  response schema references to the ten JSON Schema files in contracts/schemas before
  Milestone 2 client generation is attempted, since a generator run against the
  current bare-description paths would produce untyped stubs.
- Alternatives considered: generate now against the current thin schemas and accept
  regeneration churn through Milestone 2; hand author permanently and never generate.
  Both rejected in favor of the deferral above.
- Approved by: project owner, in the Milestone 1 validation session.
