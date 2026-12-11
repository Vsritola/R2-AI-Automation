"""Single source of truth for the IPC contract version.

This constant must equal `info.version` in contracts/openapi.json and the
`api_version` field emitted in the bootstrap handshake (backend/app/bootstrap.py).
It represents the IPC contract version, not a release/package version.
"""

API_VERSION = "1.0.0"
