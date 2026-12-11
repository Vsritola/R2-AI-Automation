"""Pytest session-wide fixtures and module-level test isolation.

This module is imported by pytest before any test module, which is exactly
the ordering guarantee needed here: AUTOMATIONAI_DATA_DIR must be set before
backend.app.jobs is ever imported (directly or transitively via
backend.app.main), so the module-level `job_store` singleton -- and every
test that imports it -- resolves to an isolated temporary directory instead
of the real per-user AutomationAI data directory.
"""

import os
import tempfile

os.environ.setdefault("AUTOMATIONAI_DATA_DIR", tempfile.mkdtemp(prefix="automationai-test-data-"))
