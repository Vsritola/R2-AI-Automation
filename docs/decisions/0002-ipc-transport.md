# Decision D2: IPC Transport

- Date: 2026-07-28
- Status: Approved
- Decision: FastAPI REST + SSE bound to 127.0.0.1 with dynamic port allocation and session bearer auth.
- Context: Provides clean, decoupled contract-first communication between C# frontend shell and Python backend.
- Alternatives: gRPC (if performance or streaming requirements demand).
