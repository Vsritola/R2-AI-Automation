"""`DEF-54`: `close-block.ps1` must not count prose as a push.

Why a Python test for a PowerShell bug
--------------------------------------
**Nothing under `scripts/` is checked by anything.** `preflight.ps1`'s two
static gates are `ruff check backend/` and `mypy backend/`, and CI's backend
job runs the same two. No linter, type checker or test reads `scripts/**`. The
only gate that can guard this script is a pytest module under `backend/tests/`,
because pytest is what both preflight and CI actually run.

What this module asserts, and against which engine
--------------------------------------------------
The pattern is **extracted from the script**, never restated here. A test that
carried its own copy would pass while the script drifted, which is the exact
failure shape this repository keeps finding.

The assertions below run Python's `re` against the extracted pattern. Every
construct the pattern uses -- `(?m)`, `^`, a negated character class, a lazy
quantifier, `\\s+` and `(\\d+)` -- has identical semantics in Python's `re` and
in .NET's `System.Text.RegularExpressions`, which is the engine
`[regex]::Matches` actually uses. **That equivalence is the assumption this
whole approach rests on**, so it is stated here rather than left implicit, and
`test_the_dotnet_engine_agrees_with_python` cross-checks it on Windows against
the real engine.

Note also that the pattern's `\\r` and `\\n` live inside a PowerShell
**single-quoted** string, so they reach the regex engine as the two-character
escapes both engines want. A double-quoted string there would be a different
bug entirely (`CLAUDE.md`, Platform facts: a backtick is PowerShell's escape
character, and `"` strings interpolate).

What this module does NOT assert
--------------------------------
It does not run a close. It proves the derivation the script uses computes the
right next number on known ledger shapes; it does not prove `close-block.ps1`
writes, pushes or ticks correctly. Those have no gate and this module does not
pretend to be one.
"""

import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CLOSE_BLOCK = REPO_ROOT / "scripts" / "close-block.ps1"

WINDOWS_ONLY = pytest.mark.skipif(
    sys.platform != "win32",
    reason="cross-checks the extracted pattern against .NET regex semantics "
    "through powershell.exe, which is the engine close-block.ps1 actually "
    "runs; pwsh is not installed here and Windows PowerShell is Windows-only. "
    "The Python assertions above are the gate and they run everywhere -- this "
    "is a platform skip, not a weakened one",
)

#: The failure boilerplate `close-block.ps1` writes into the ledger after a red
#: watch, reproduced as it renders once the variables are expanded. This is one
#: of the two prose shapes that caused `DEF-54`.
BOILERPLATE_FIXTURE = "\n".join(
    [
        "### CLEARED - DEMO-A push 1 (opened before the push)",
        "",
        "- Owned by: **DEMO-A**",
        "- Conclusion: **failure**",
        "",
        "Diagnose, then close DEMO-A again (which will open 'DEMO-A push 2')",
        "once the fix is ready.",
        "",
    ]
)

#: The other shape, and the earlier one: ordinary governance prose in the
#: ledger's preamble naming a push, with **no entry for that block yet**. This
#: is what labelled `P5-A`'s FIRST close `push 2`, and it is why the fixture
#: deliberately carries an unrelated block's header -- a fixture that also
#: carried a matching `DEMO-B` header would not be a red case at all, because
#: both patterns would then agree on 2.
PREAMBLE_FIXTURE = "\n".join(
    [
        "The rule applies again from `DEMO-B push 1` onward.",
        "",
        "### OPEN - DEMO-Z push 1 (an unrelated block; DEMO-B has no entry yet)",
        "",
        "- Owned by: **DEMO-Z**",
        "",
    ]
)

#: A superseded header naming, on its own line, the push that replaced it. The
#: shape `PENDING_CI_RECORDS.md:942` really has.
SUPERSEDED_FIXTURE = "\n".join(
    [
        "### CLEARED (superseded) - DEMO-C push 1 (failed; superseded by DEMO-C push 3)",
        "",
        "### CLEARED - DEMO-C push 3 (opened before the push)",
        "",
    ]
)

#: The pattern as it stood before `P8R-F`, kept so every case below can show
#: the defect it guards against rather than merely asserting the fix. A test
#: that only checks the new behaviour cannot tell a real guard from a tautology.
UNANCHORED = r"\s+push\s+(\d+)"


def _script_text() -> str:
    return CLOSE_BLOCK.read_text(encoding="utf-8")


def _extract_pattern(block_id: str) -> str:
    """Rebuild the script's effective pattern for one block id.

    Reads the `$pushPattern` assignment out of `close-block.ps1` and joins its
    two single-quoted literals around the escaped id, which is exactly what
    the script's `+` concatenation does at run time.
    """
    assignment = re.search(r"^\$pushPattern = (.+)$", _script_text(), re.MULTILINE)
    assert assignment, "close-block.ps1 no longer assigns $pushPattern on one line"
    expression = assignment.group(1)

    assert "[regex]::Escape($BlockId)" in expression, (
        "the pattern no longer escapes the block id; an id containing a regex "
        "metacharacter would then match the wrong entries"
    )

    literals = re.findall(r"'([^']*)'", expression)
    assert len(literals) == 2, (
        f"expected exactly two single-quoted literals around the escaped id, "
        f"found {len(literals)}: {literals}"
    )
    return literals[0] + re.escape(block_id) + literals[1]


def _next_push(text: str, pattern: str) -> int:
    """The script's own arithmetic: max of the matches, plus one, or 1."""
    numbers = [int(found) for found in re.findall(pattern, text)]
    return max(numbers) + 1 if numbers else 1


def test_the_pattern_is_anchored_to_an_entry_header() -> None:
    """`DEF-54`'s fix, asserted on the shape rather than only on behaviour.

    Three properties, each of which the brief settled for a reason:
    `^###` anchors to an entry header rather than to the whole file; the
    quantifier is LAZY so each header yields its own label; and the pattern
    does not key on the em-dash, because `board.ps1:375-377` records -- twice
    -- that 5.1's `Get-Content` mangles em-dashes on an ANSI-codepage read, so
    a ledger rule keyed to one fails on a platform quirk.
    """
    pattern = _extract_pattern("DEMO-A")

    assert pattern.startswith("(?m)^###"), (
        f"the pattern is not anchored to an entry header: {pattern!r}"
    )
    assert "*?" in pattern, (
        "the pattern is not lazy; a greedy quantifier backtracks to the LAST "
        "match on a header line, so a superseded header reports the push that "
        "replaced it instead of its own label"
    )
    assert chr(0x2014) not in pattern, (
        "the pattern keys on an em-dash; board.ps1:375-377 records why a "
        "ledger rule must not"
    )
    assert re.compile(pattern), "the extracted pattern does not compile"


def test_the_failure_boilerplate_is_not_counted_as_a_push() -> None:
    """The red case. This fixture is what `DEF-54` was registered for.

    After a red watch the script writes a sentence naming the number the NEXT
    close will take. Unanchored, that sentence was counted as though it were an
    entry, so the next real push skipped a number.
    """
    assert _next_push(BOILERPLATE_FIXTURE, UNANCHORED) == 3, (
        "the pre-fix pattern no longer miscounts this fixture, so the fixture "
        "has stopped representing the defect -- re-read DEF-54 rather than "
        "adjusting the number"
    )
    assert _next_push(BOILERPLATE_FIXTURE, _extract_pattern("DEMO-A")) == 2


def test_preamble_prose_is_not_counted_as_a_push() -> None:
    """The earlier instance, and the more damaging one.

    `PENDING_CI_RECORDS.md:45`'s reinstatement note names a push in ordinary
    governance prose written by a human. With no entry for that block yet, the
    unanchored pattern makes the block's very FIRST close take number 2. That
    is what happened to `P5-A` on 2026-08-17, and a `P5-A` session diagnosed it
    correctly and wrote it into the ledger as a "Numbering disclosure" at
    `:447-452` -- where it obliged nobody, and sat until `P8R-E` registered it
    three days later. A disclosure is not a defect record.
    """
    assert _next_push(PREAMBLE_FIXTURE, UNANCHORED) == 2, (
        "the pre-fix pattern no longer miscounts the preamble shape"
    )
    assert _next_push(PREAMBLE_FIXTURE, _extract_pattern("DEMO-B")) == 1


def test_a_superseded_header_yields_its_own_label() -> None:
    """Why the quantifier is lazy rather than the row's proposed `.*`.

    A greedy `^###.*` backtracks to the last match on the line and captures
    the number in the "superseded by" clause instead of the header's own
    label. On today's ledger that changes no outcome, because a maximum is
    taken and the higher number is a real header anyway. It stops being
    harmless the moment a supersede note names a push that never materialised:
    the counter would then skip a number for a push that did not happen, which
    is the same class of bug this row exists to remove.
    """
    greedy = r"(?m)^###.*" + re.escape("DEMO-C") + r"\s+push\s+(\d+)"
    assert re.findall(greedy, SUPERSEDED_FIXTURE) == ["3", "3"], (
        "the greedy form no longer demonstrates the capture it gets wrong"
    )

    assert re.findall(_extract_pattern("DEMO-C"), SUPERSEDED_FIXTURE) == ["1", "3"]


def test_the_fixture_still_matches_the_boilerplate_the_script_writes() -> None:
    """Guards the fixture, not the pattern.

    `BOILERPLATE_FIXTURE` reproduces prose that lives in `close-block.ps1`. If
    that wording is ever reworded, the fixture quietly starts representing text
    that no longer exists anywhere -- a test that passes about nothing. This
    asserts the script still writes the shape the fixture imitates.
    """
    script = _script_text()

    assert "(which will open '$BlockId push $($pushNumber + 1)')" in script, (
        "close-block.ps1 no longer writes the failure boilerplate this "
        "module's fixture reproduces; re-derive the fixture from the script's "
        "current wording rather than deleting this assertion"
    )
    assert "Diagnose, then close $BlockId again" in script

    rendered = "Diagnose, then close DEMO-A again (which will open 'DEMO-A push 2')"
    assert rendered in BOILERPLATE_FIXTURE, (
        "the fixture no longer contains the rendered form of that sentence"
    )


@WINDOWS_ONLY
def test_the_dotnet_engine_agrees_with_python(tmp_path: Path) -> None:
    """The cross-check that makes the claim true of the engine in production.

    Everything above runs Python's `re` against a pattern that will be
    executed by .NET. The two agree on every construct this pattern uses, and
    this test is what turns that from an argument into a measurement.

    The fixture and the pattern are passed as FILES rather than as command
    arguments: PowerShell 5.1 does not escape embedded quotes when marshalling
    a native command's arguments, and the result is a silently different string
    reaching the receiving program (`CLAUDE.md`, Platform facts). Files have no
    such layer.
    """
    pattern = _extract_pattern("DEMO-A")

    text_path = tmp_path / "fixture.txt"
    pattern_path = tmp_path / "pattern.txt"
    runner_path = tmp_path / "run.ps1"
    text_path.write_text(BOILERPLATE_FIXTURE, encoding="utf-8")
    pattern_path.write_text(pattern, encoding="utf-8")
    runner_path.write_text(
        "\n".join(
            [
                "param([string]$TextPath, [string]$PatternPath)",
                "$ErrorActionPreference = 'Stop'",
                "$text = [System.IO.File]::ReadAllText($TextPath)",
                "$pattern = [System.IO.File]::ReadAllText($PatternPath)",
                "$found = [regex]::Matches($text, $pattern)",
                "$numbers = @()",
                "foreach ($m in $found) { $numbers = $numbers + $m.Groups[1].Value }",
                "Write-Output ($numbers -join ',')",
                "",
            ]
        ),
        encoding="ascii",
    )

    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(runner_path),
            str(text_path),
            str(pattern_path),
        ],
        capture_output=True,
        text=True,
        timeout=120,
    )

    assert completed.returncode == 0, (
        f"the PowerShell cross-check did not run: {completed.stderr}"
    )

    dotnet = [n for n in completed.stdout.strip().split(",") if n]
    python = re.findall(pattern, BOILERPLATE_FIXTURE)

    assert dotnet == python == ["1"], (
        f".NET returned {dotnet} where Python returned {python}; the two "
        "engines disagree on this pattern, which invalidates every assertion "
        "in this module that uses Python as a stand-in"
    )
