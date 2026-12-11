"""Render a NuSMV transcript in the original ST symbol names.

BLUEPRINT_V2_5.md section 9.2 requires a variable-mapping table so that
counterexample traces come back in ST symbols rather than model names.
This is the smallest thing that discharges that requirement: it applies
symbol-map.tsv to a captured transcript, longest name first so no name is
a prefix of a substitution already made.

THROWAWAY SPIKE ARTIFACT (P13-K). Nothing imports this and no test runs
it. It exists so the rendered trace is machine-produced from the machine-
captured transcript instead of being retyped by hand.

    python docs/spikes/p13k-smv/render_trace.py <map.tsv> <transcript.txt>

Writes the rendered text to stdout.
"""

import re
import sys


def main() -> int:
    map_path, transcript_path = sys.argv[1], sys.argv[2]

    pairs = []
    with open(map_path, encoding="utf-8") as handle:
        for line_no, line in enumerate(handle):
            if line_no == 0 or not line.strip():
                continue  # header row
            smv_name, st_symbol = line.rstrip("\n").split("\t")[:2]
            pairs.append((smv_name, st_symbol))

    # Longest first: tonTripDelay.Q must not be reached as tonTripDelay.
    pairs.sort(key=lambda pair: len(pair[0]), reverse=True)

    with open(transcript_path, encoding="utf-8") as handle:
        text = handle.read()

    for smv_name, st_symbol in pairs:
        # re.escape so the '.' in fbSensor_fbDebounce.Q is a literal dot and
        # not a wildcard -- an unescaped dot here would substitute the wrong
        # spans and the trace would read as authoritative while being wrong.
        pattern = r"(?<![\w.])" + re.escape(smv_name) + r"(?![\w.])"
        text = re.sub(pattern, st_symbol, text)

    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
