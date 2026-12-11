# Decision D3: Python Packaging

- Date: 2026-07-28
- Status: Approved
- Decision: PyInstaller --onedir mode deployed to static install root (%LOCALAPPDATA%\AutomationAI\app-<semver>\backend).
- Context: Ensures Bit9 / Carbon Black compliance by preventing dynamic extraction of binaries to %TEMP%.
- Alternatives: Embedded CPython with frozen site-packages.
