"""brief_check.py -- validate a v2 block brief, and check a staged set against it.

Levels L0 and L1 of decision 0080 decision 2. Three subcommands, all pure
Python 3.11 standard library -- that constraint is binding, so the YAML
front-matter is read by the small line-based reader below rather than by a
dependency:

  validate <brief>      L0. Parse the ```yaml front-matter fence, assert every
                        required field is present and well-formed, exit
                        non-zero naming the FIRST violation.
  staged-check <brief>  L1. Compare `git diff --cached --name-only` against the
                        brief's write_set / forbidden fields plus the standing
                        allowlist, and name the offending path. This mechanizes
                        run-block SKILL.md section 3's assert-by-derivation
                        rule. It ADVISES the session and gates nothing else:
                        close-block.ps1 is not modified and does not call it
                        (0022 / 0073 ownership, restated by 0080 decision 8).
  self-test             The tool's own checks. preflight.ps1 runs no gate over
                        scripts/tools/ and scripts/tests/ holds Pester tests
                        only, so this is the tool's sole automated proof. 0080
                        decision 2 leaves the placement an execution-time
                        option and P12-A named this one.

Reader scope, stated so nobody mistakes it for YAML: block mappings, block
sequences, sequences of mappings, flow sequences, single- and double-quoted and
plain scalars, and trailing `#` comments outside quotes. Tabs are refused. A
key containing a `:` is not supported -- the first colon on a line delimits.
"""

import fnmatch
import os
import re
import subprocess
import sys

AUTONOMY_TIERS = ("auto", "ping", "attended")
# board.ps1 does not constrain lane; this is the vocabulary PROGRESS.md's 112
# rows actually use, censused at P12-A: L1-L5, PLAN, USER.
LANE_RE = re.compile(r"^(L[0-9]+|PLAN|USER)$")
BLOCK_ID_RE = re.compile(r"^[A-Za-z0-9]+(-[A-Za-z0-9]+)*$")
SHA_RE = re.compile(r"^[0-9a-f]{7,40}$")
KEY_RE = re.compile(r"^([^:\s][^:]*):(?:\s+(.*))?$")

REQUIRED_FIELDS = ("block", "lane", "dep", "autonomy", "model", "write_set",
                   "forbidden", "facts", "exit", "evidence")
OPTIONAL_FIELDS = ("records", "read_set")
KNOWN_FIELDS = REQUIRED_FIELDS + OPTIONAL_FIELDS
FACT_KEYS = ("id", "claim", "at", "rederive")
EXIT_KEYS = ("id", "claim", "proof")

# Paths every block may stage regardless of its write_set: the board, the CI
# ledger RC-3 opens before a push, and the evidence directory a close writes.
STANDING_ALLOWLIST = ("PROGRESS.md",
                      "docs/verification/PENDING_CI_RECORDS.md",
                      "docs/verification/evidence/*")

# The E4 guard (P12-B). unescape_double() below maps \n and \t and otherwise
# appends the escaped character and DISCARDS the backslash, so a double-quoted
# rederive carrying an ordinary grep escape -- \| \. \s \( -- is silently
# rewritten into a different command. Measured: the scalar
#   "grep -n \"^def a\|^def b\" f.py"
# parses to   grep -n "^def a|^def b" f.py   -- a BRE matching a literal pipe:
# zero matches, exit 1, empty stdout, which in this repository is the passing
# shape of half the absence proofs. L2 would execute the corrupted command,
# print a clean-looking nothing, and confirm a fact it never checked. Refuse,
# do not warn: a warning in a tool that runs unattended is a warning nobody
# reads. Single-quoted scalars pass through verbatim and are the documented way
# to write a regex.
HONOURED_ESCAPES = ("n", "t", '"', "\\")
GUARDED_KEYS = ("rederive", "proof")


class BriefError(Exception):
    pass


# --- reader ---------------------------------------------------------------

def strip_comment(text):
    out = []
    in_single = in_double = False
    i = 0
    while i < len(text):
        ch = text[i]
        if in_double and ch == "\\" and i + 1 < len(text):
            out.append(ch)
            out.append(text[i + 1])
            i += 2
            continue
        if ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "'" and not in_double:
            in_single = not in_single
        elif ch == "#" and not in_single and not in_double:
            if not out or out[-1].isspace():
                break
        out.append(ch)
        i += 1
    return "".join(out).rstrip()


def split_flow(text):
    parts = []
    current = []
    depth = 0
    in_single = in_double = False
    i = 0
    while i < len(text):
        ch = text[i]
        if in_double and ch == "\\" and i + 1 < len(text):
            current.append(ch)
            current.append(text[i + 1])
            i += 2
            continue
        if ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "'" and not in_double:
            in_single = not in_single
        elif not in_single and not in_double:
            if ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
            elif ch == "," and depth == 0:
                parts.append("".join(current).strip())
                current = []
                i += 1
                continue
        current.append(ch)
        i += 1
    tail = "".join(current).strip()
    if tail:
        parts.append(tail)
    return parts


def unescape_double(text):
    out = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            out.append({"n": "\n", "t": "\t"}.get(text[i + 1], text[i + 1]))
            i += 2
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def scan_escapes(body):
    """Return every escape in a RAW double-quoted scalar body outside the honoured set."""
    bad = []
    i = 0
    while i < len(body):
        if body[i] != "\\":
            i += 1
            continue
        if i + 1 >= len(body):
            bad.append("a trailing backslash")
            break
        if body[i + 1] not in HONOURED_ESCAPES:
            bad.append("'\\%s'" % body[i + 1])
        i += 2
    return bad


def check_raw_escapes(body, offset=1):
    """Raw-text pre-pass over the fence, BEFORE any unescaping (the E4 guard).

    Runs on the fence text rather than the parsed doc because the corruption
    happens during parsing: by the time doc['facts'][n]['rederive'] exists the
    dropped backslash is unrecoverable. Reports every offender, first-in-order,
    naming the id of the fact or exit entry it sits in and the field.
    """
    problems = []
    section = ident = None
    for number, line in enumerate(body, start=offset):
        if "\t" in line:
            continue                              # tokenize() owns the tab refusal
        content = strip_comment(line)
        stripped = content.strip()
        if not stripped:
            continue
        indent = len(content) - len(content.lstrip(" "))
        if indent == 0 and not _is_seq(stripped):
            match = KEY_RE.match(stripped)
            if match is not None:
                section, ident = match.group(1).strip(), None
        item = stripped[1:].strip() if _is_seq(stripped) else stripped
        match = KEY_RE.match(item) if item else None
        if match is None:
            continue
        key, raw = match.group(1).strip(), (match.group(2) or "").strip()
        if key == "id":
            ident = parse_scalar(raw)
        if key not in GUARDED_KEYS:
            continue
        if len(raw) < 2 or raw[0] != '"' or raw[-1] != '"':
            continue                              # single-quoted and plain are verbatim
        bad = scan_escapes(raw[1:-1])
        if bad:
            problems.append(
                "line %d: %s[%s].%s is a double-quoted scalar containing %s -- the reader "
                "honours only \\n, \\t, \\\" and \\\\ and DROPS the backslash of anything "
                "else, so the command that runs is not the command written. Write it as a "
                "single-quoted scalar."
                % (number, section or "?", ident or "?", key, ", ".join(bad)))
    return problems


def parse_scalar(text):
    text = text.strip()
    if text.startswith("[") and text.endswith("]"):
        inner = text[1:-1].strip()
        return [parse_scalar(p) for p in split_flow(inner)] if inner else []
    if len(text) >= 2 and text[0] == '"' and text[-1] == '"':
        return unescape_double(text[1:-1])
    if len(text) >= 2 and text[0] == "'" and text[-1] == "'":
        return text[1:-1].replace("''", "'")
    return text


def _is_seq(content):
    return content == "-" or content.startswith("- ")


def _is_key_line(content):
    return content[:1] not in ('"', "'", "[") and KEY_RE.match(content) is not None


def extract_fence(lines):
    start = None
    for index, line in enumerate(lines):
        if line.strip() == "```yaml":
            start = index + 1
            break
    if start is None:
        raise BriefError("no ```yaml front-matter fence found")
    body = []
    for line in lines[start:]:
        if line.strip() == "```":
            return body
        body.append(line)
    raise BriefError("the ```yaml front-matter fence is never closed")


def tokenize(body, offset):
    tokens = []
    for number, line in enumerate(body, start=offset):
        if "\t" in line:
            raise BriefError("line %d: tab indentation is not allowed" % number)
        content = strip_comment(line)
        if not content.strip():
            continue
        tokens.append((len(content) - len(content.lstrip(" ")), content.strip(), number))
    return tokens


def parse_block(tokens, i, indent):
    if i < len(tokens) and _is_seq(tokens[i][1]):
        return parse_sequence(tokens, i, indent)
    return parse_mapping(tokens, i, indent)


def parse_mapping(tokens, i, indent):
    result = {}
    while i < len(tokens):
        cur, content, number = tokens[i]
        if cur != indent or _is_seq(content):
            break
        match = KEY_RE.match(content)
        if match is None:
            raise BriefError("line %d: expected 'key: value', got %r" % (number, content))
        key = match.group(1).strip()
        if key in result:
            raise BriefError("line %d: duplicate key '%s'" % (number, key))
        rest = match.group(2)
        if rest is None or not rest.strip():
            nxt = tokens[i + 1] if i + 1 < len(tokens) else None
            if nxt is not None and nxt[0] > indent:
                value, i = parse_block(tokens, i + 1, nxt[0])
            elif nxt is not None and nxt[0] == indent and _is_seq(nxt[1]):
                value, i = parse_sequence(tokens, i + 1, indent)
            else:
                value, i = None, i + 1
        else:
            value, i = parse_scalar(rest), i + 1
        result[key] = value
    return result, i


def parse_sequence(tokens, i, indent):
    items = []
    while i < len(tokens):
        cur, content, number = tokens[i]
        if cur != indent or not _is_seq(content):
            break
        rest = content[1:].strip()
        if not rest:
            nxt = tokens[i + 1] if i + 1 < len(tokens) else None
            if nxt is None or nxt[0] <= indent:
                raise BriefError("line %d: empty sequence item" % number)
            value, i = parse_block(tokens, i + 1, nxt[0])
            items.append(value)
        elif _is_key_line(rest):
            match = KEY_RE.match(rest)
            val = match.group(2)
            entry = {match.group(1).strip(): parse_scalar(val) if val and val.strip() else None}
            i += 1
            if i < len(tokens) and tokens[i][0] > indent and not _is_seq(tokens[i][1]):
                sub, i = parse_mapping(tokens, i, tokens[i][0])
                for sub_key, sub_val in sub.items():
                    if sub_key in entry:
                        raise BriefError("line %d: duplicate key '%s'" % (number, sub_key))
                    entry[sub_key] = sub_val
            items.append(entry)
        else:
            items.append(parse_scalar(rest))
            i += 1
    return items, i


def parse_lines(lines):
    body = extract_fence(lines)
    escapes = check_raw_escapes(body, 1)
    if escapes:
        raise BriefError(escapes[0])
    tokens = tokenize(body, 1)
    if not tokens:
        raise BriefError("the front-matter fence is empty")
    if tokens[0][0] != 0:
        raise BriefError("line %d: front-matter must start at column 0" % tokens[0][2])
    doc, i = parse_mapping(tokens, 0, 0)
    if i != len(tokens):
        raise BriefError("line %d: content after the top-level mapping: %r"
                         % (tokens[i][2], tokens[i][1]))
    return doc


def parse_front_matter(path):
    try:
        with open(path, "r", encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except OSError as err:
        raise BriefError("cannot read brief: %s" % err)
    return parse_lines(lines)


# --- validation -----------------------------------------------------------

def _nonempty_str(value):
    return isinstance(value, str) and value.strip() != ""


def _bad_path(value):
    return "\\" in value or value.startswith("/") or ".." in value.split("/")


def normalize_dep(value):
    """Accept the brief's flow list and the board's comma string alike.

    board.ps1:221 splits a row's dep field on ',' and treats '-' as none; the
    validator agrees with that parser rather than inventing a second grammar.
    """
    if value is None:
        return [], None
    if isinstance(value, str):
        text = value.strip()
        if text in ("", "-"):
            return [], None
        items = [p.strip() for p in text.split(",")]
    elif isinstance(value, list):
        items = []
        for item in value:
            if not isinstance(item, str):
                return [], "%r is not a block id" % (item,)
            items.extend([p.strip() for p in item.split(",")])
    else:
        return [], "must be a list of block ids, or '-' for none"
    for item in items:
        if not item or not BLOCK_ID_RE.match(item):
            return [], "%r is not a block id" % (item,)
    return items, None


def _check_string_list(value, field, allow_empty, allow_glob):
    if not isinstance(value, list):
        return ["field '%s': must be a list" % field]
    if not value and not allow_empty:
        return ["field '%s': must not be empty" % field]
    problems = []
    for index, item in enumerate(value):
        where = "field '%s'[%d]" % (field, index)
        if not _nonempty_str(item):
            problems.append("%s: must be a non-empty string" % where)
        elif _bad_path(item):
            problems.append("%s: %r must be a repo-relative forward-slash path%s"
                            % (where, item, " or glob" if allow_glob else ""))
    return problems


def _check_records(value, field, keys, allow_empty):
    if not isinstance(value, list):
        return ["field '%s': must be a list of mappings" % field]
    if not value and not allow_empty:
        return ["field '%s': must not be empty" % field]
    problems = []
    seen = set()
    for index, entry in enumerate(value):
        where = "field '%s'[%d]" % (field, index)
        if not isinstance(entry, dict):
            problems.append("%s: must be a mapping with keys %s" % (where, ", ".join(keys)))
            continue
        for key in keys:
            if key not in entry:
                problems.append("%s: missing key '%s'" % (where, key))
            elif not _nonempty_str(entry[key]):
                problems.append("%s: key '%s' must be a non-empty string" % (where, key))
        for key in entry:
            if key not in keys:
                problems.append("%s: unknown key '%s' (allowed: %s)" % (where, key, ", ".join(keys)))
        ident = entry.get("id")
        if _nonempty_str(ident):
            if ident in seen:
                problems.append("%s: duplicate id '%s'" % (where, ident))
            seen.add(ident)
        at = entry.get("at")
        if "at" in keys and _nonempty_str(at) and not SHA_RE.match(at):
            problems.append("%s: key 'at' (%r) is not a git sha" % (where, at))
    return problems


def validate_doc(doc):
    """Return every violation found, in report order. The first is the verdict."""
    problems = []
    for key in doc:
        if key not in KNOWN_FIELDS:
            problems.append("unknown field '%s' (known: %s)" % (key, ", ".join(KNOWN_FIELDS)))
    for key in REQUIRED_FIELDS:
        if key not in doc:
            problems.append("missing required field '%s'" % key)
    if "block" in doc and not (_nonempty_str(doc["block"]) and BLOCK_ID_RE.match(doc["block"])):
        problems.append("field 'block': %r is not a block id like 'P12-A'" % (doc["block"],))
    if "lane" in doc and not (_nonempty_str(doc["lane"]) and LANE_RE.match(doc["lane"])):
        problems.append("field 'lane': %r is not a lane PROGRESS.md uses (L<n>, PLAN, USER)"
                        % (doc["lane"],))
    if "dep" in doc:
        _, err = normalize_dep(doc["dep"])
        if err:
            problems.append("field 'dep': %s" % err)
    if "autonomy" in doc and doc["autonomy"] not in AUTONOMY_TIERS:
        problems.append("field 'autonomy': %r is not one of %s -- the tier is conferred by the "
                        "brief, never self-declared (0080 decision 3)"
                        % (doc["autonomy"], ", ".join(AUTONOMY_TIERS)))
    if "model" in doc and not _nonempty_str(doc["model"]):
        problems.append("field 'model': must be a non-empty string (0080 decision 5 routes it)")
    if "write_set" in doc:
        problems.extend(_check_string_list(doc["write_set"], "write_set", False, False))
    if "forbidden" in doc:
        problems.extend(_check_string_list(doc["forbidden"], "forbidden", True, True))
    if "records" in doc:
        problems.extend(_check_string_list(doc["records"], "records", True, True))
    if "facts" in doc:
        problems.extend(_check_records(doc["facts"], "facts", FACT_KEYS, True))
    if "exit" in doc:
        problems.extend(_check_records(doc["exit"], "exit", EXIT_KEYS, False))
    if "read_set" in doc:
        value = doc["read_set"]
        if not isinstance(value, dict):
            problems.append("field 'read_set': must be a mapping of path to 'all' or line ranges")
        else:
            for path, spec in value.items():
                if not (spec == "all" or isinstance(spec, list)):
                    problems.append("field 'read_set'[%r]: must be 'all' or a list of line ranges"
                                    % path)
    if "evidence" in doc:
        value = doc["evidence"]
        if not _nonempty_str(value) or "/" in value or "\\" in value or not value.endswith(".txt"):
            problems.append("field 'evidence': %r must be a bare .txt filename under "
                            "docs/verification/evidence/" % (value,))
    return problems


# --- staged-set check -----------------------------------------------------

def path_matches(path, pattern):
    pat = pattern.replace("\\", "/").strip()
    if pat.endswith("/**"):
        prefix = pat[:-3]
        return path == prefix or path.startswith(prefix + "/")
    if pat.endswith("/"):
        return path.startswith(pat)
    if "*" in pat or "?" in pat:
        return fnmatch.fnmatchcase(path, pat)
    return path == pat


def first_match(path, patterns):
    for pattern in patterns:
        if path_matches(path, pattern):
            return pattern
    return None


def git_output(args):
    result = subprocess.run(["git"] + args, capture_output=True, text=True)
    if result.returncode != 0:
        raise BriefError("git %s exited %d: %s"
                         % (" ".join(args), result.returncode, result.stderr.strip()))
    return result.stdout


# --- subcommands ----------------------------------------------------------

def _load(path):
    doc = parse_front_matter(path)
    problems = validate_doc(doc)
    if problems:
        raise BriefError(problems[0])
    return doc


def cmd_validate(argv):
    if len(argv) != 1:
        return usage("validate <brief>")
    path = argv[0]
    try:
        doc = parse_front_matter(path)
    except BriefError as err:
        print("INVALID %s: %s" % (path, err))
        return 1
    problems = validate_doc(doc)
    if problems:
        print("INVALID %s: %s" % (path, problems[0]))
        if len(problems) > 1:
            print("  (%d further violation(s) found and not shown; fix the first)"
                  % (len(problems) - 1))
        return 1
    deps, _ = normalize_dep(doc["dep"])
    print("VALID %s" % path)
    print("  block=%s lane=%s dep=%s autonomy=%s model=%s"
          % (doc["block"], doc["lane"], ",".join(deps) or "-", doc["autonomy"], doc["model"]))
    print("  facts=%d exit=%d write_set=%d forbidden=%d evidence=%s"
          % (len(doc["facts"]), len(doc["exit"]), len(doc["write_set"]),
             len(doc["forbidden"]), doc["evidence"]))
    return 0


def cmd_staged_check(argv):
    if len(argv) != 1:
        return usage("staged-check <brief>")
    path = argv[0]
    try:
        doc = _load(path)
        root = git_output(["rev-parse", "--show-toplevel"]).strip()
        staged = [p for p in git_output(["diff", "--cached", "--name-only"]).splitlines()
                  if p.strip()]
    except BriefError as err:
        print("staged-check: FAIL -- %s" % err)
        return 1
    brief_rel = os.path.relpath(os.path.abspath(path), root).replace(os.sep, "/")
    allowed = list(doc["write_set"]) + list(STANDING_ALLOWLIST) + [brief_rel]
    forbidden = list(doc["forbidden"])
    print("staged-check %s (block %s)" % (path, doc["block"]))
    print("  write_set: %s" % ", ".join(doc["write_set"]))
    print("  forbidden: %s" % (", ".join(forbidden) or "(none)"))
    print("  allowlist: %s" % ", ".join(list(STANDING_ALLOWLIST) + [brief_rel]))
    if not staged:
        print("  NOTE: the index is empty -- 0 staged paths. This verdict asserts nothing "
              "about the working tree, only about what is staged right now.")
    failures = []
    for item in sorted(staged):
        hit = first_match(item, forbidden)
        if hit is not None:
            print("  REFUSED  %s  -- matches forbidden glob '%s'" % (item, hit))
            failures.append(item)
            continue
        hit = first_match(item, allowed)
        if hit is None:
            print("  REFUSED  %s  -- outside write_set and the standing allowlist" % item)
            failures.append(item)
            continue
        print("  OK       %s  -- via '%s'" % (item, hit))
    if failures:
        print("staged-check: FAIL -- %d of %d staged path(s) refused: %s"
              % (len(failures), len(staged), ", ".join(failures)))
        return 1
    print("staged-check: PASS -- %d staged path(s), none forbidden, none outside write_set"
          % len(staged))
    return 0


SAMPLE = [
    "# heading prose above the fence is ignored",
    "```yaml",
    "block: Z9-A",
    "lane: L4",
    "dep: [P12-A]",
    "autonomy: attended        # a trailing comment outside quotes",
    "model: opus-5",
    'records: ["0080 D2", "0080 D6"]',
    "read_set:",
    "  scripts/board.ps1: [200-235]",
    "  CLAUDE.md: all",
    "write_set:",
    "  - scripts/tools/brief_check.py",
    "  - scripts/tools/fixtures/",
    "forbidden:",
    "  - backend/**",
    "  - scripts/close-block.ps1",
    "facts:",
    "  - id: F1",
    '    claim: "a claim"',
    "    at: a095130",
    '    rederive: "grep -n \\"split \',\'\\" scripts/board.ps1"',
    "  - id: F2",
    '    claim: "another claim"',
    "    at: b1925fb",
    '    rederive: "ls scripts/tools 2>&1; echo exit=$?"   # comment outside quotes',
    "exit:",
    "  - id: E1",
    '    claim: "an exit claim"',
    '    proof: "echo hi # this hash is inside quotes and must survive"',
    "evidence: z9a-sample.txt",
    "```",
    "prose below the fence is ignored",
]


def cmd_self_test(argv):
    if argv:
        return usage("self-test")
    results = []

    def check(name, condition, detail=""):
        results.append((name, bool(condition), detail))

    doc = parse_lines(SAMPLE)
    check("fence: prose above and below the fence is ignored", set(doc) == set(KNOWN_FIELDS),
          "keys=%s" % sorted(doc))
    check("comment: stripped outside quotes", doc["autonomy"] == "attended", repr(doc["autonomy"]))
    check("comment: '#' inside quotes survives",
          doc["exit"][0]["proof"] == "echo hi # this hash is inside quotes and must survive",
          repr(doc["exit"][0]["proof"]))
    check("scalar: escaped double quotes unescape",
          doc["facts"][0]["rederive"] == "grep -n \"split ','\" scripts/board.ps1",
          repr(doc["facts"][0]["rederive"]))
    check("scalar: trailing comment after a quoted scalar",
          doc["facts"][1]["rederive"] == "ls scripts/tools 2>&1; echo exit=$?",
          repr(doc["facts"][1]["rederive"]))
    check("flow list: dep", doc["dep"] == ["P12-A"], repr(doc["dep"]))
    check("flow list: records", doc["records"] == ["0080 D2", "0080 D6"], repr(doc["records"]))
    check("block seq: write_set has 2 items", len(doc["write_set"]) == 2, repr(doc["write_set"]))
    check("seq of mappings: 2 facts, 4 keys each",
          len(doc["facts"]) == 2 and all(set(f) == set(FACT_KEYS) for f in doc["facts"]),
          repr(doc["facts"]))
    check("nested mapping: read_set", doc["read_set"] == {"scripts/board.ps1": ["200-235"],
                                                          "CLAUDE.md": "all"},
          repr(doc["read_set"]))
    check("validate: the sample is clean", validate_doc(doc) == [], repr(validate_doc(doc)))

    def first_violation(mutate):
        bad = dict(doc)
        mutate(bad)
        found = validate_doc(bad)
        return found[0] if found else ""

    def drop_key(target, key):
        target.pop(key)

    check("validate: bad autonomy names the field",
          "'autonomy'" in first_violation(lambda d: d.update(autonomy="semi-attended")),
          first_violation(lambda d: d.update(autonomy="semi-attended")))
    check("validate: missing evidence names the field",
          "'evidence'" in first_violation(lambda d: drop_key(d, "evidence")),
          first_violation(lambda d: drop_key(d, "evidence")))
    check("validate: unknown field is refused",
          "unknown field 'wr1te_set'" in first_violation(lambda d: d.update(wr1te_set=[])),
          first_violation(lambda d: d.update(wr1te_set=[])))
    check("validate: bad lane names the field",
          "'lane'" in first_violation(lambda d: d.update(lane="L4 ")),
          first_violation(lambda d: d.update(lane="L4 ")))
    check("validate: a fact missing 'at' is named",
          "missing key 'at'" in first_violation(
              lambda d: d.update(facts=[{"id": "F1", "claim": "c", "rederive": "r"}])),
          first_violation(lambda d: d.update(facts=[{"id": "F1", "claim": "c", "rederive": "r"}])))
    check("validate: a non-sha 'at' is named",
          "is not a git sha" in first_violation(
              lambda d: d.update(facts=[{"id": "F1", "claim": "c", "at": "HEAD", "rederive": "r"}])),
          "")
    check("validate: duplicate exit ids are named",
          "duplicate id 'E1'" in first_violation(
              lambda d: d.update(exit=[{"id": "E1", "claim": "a", "proof": "p"},
                                       {"id": "E1", "claim": "b", "proof": "q"}])), "")
    check("validate: an empty exit list is refused",
          "must not be empty" in first_violation(lambda d: d.update(exit=[])), "")
    check("dep: the board's comma string agrees with the flow list (board.ps1:221)",
          normalize_dep("P13-H,P13-J,P13-K")[0] == ["P13-H", "P13-J", "P13-K"]
          and normalize_dep("-")[0] == [], "")

    for path, pattern, want in [("backend/app/graph/store.py", "backend/**", True),
                                ("backend/x", "backend/**", True),
                                ("backendish/x", "backend/**", False),
                                ("backend", "backend/**", True),
                                ("frontend/App.xaml", "frontend/**", True),
                                ("contracts/openapi.json", "contracts/**", True),
                                (".github/workflows/ci.yml", ".github/**", True),
                                ("scripts/close-block.ps1", "scripts/close-block.ps1", True),
                                ("scripts/close-block.ps1x", "scripts/close-block.ps1", False),
                                ("scripts/tools/fixtures/a.md", "scripts/tools/fixtures/", True),
                                ("scripts/tools/other.md", "scripts/tools/fixtures/", False),
                                ("docs/verification/evidence/x.txt",
                                 "docs/verification/evidence/*", True),
                                ("docs/plans/v2/P12-A.md", "docs/verification/evidence/*", False)]:
        check("glob: %r vs %r is %s" % (path, pattern, want),
              path_matches(path, pattern) == want, "")

    failed = [row for row in results if not row[1]]
    for name, ok, detail in results:
        print("  %-4s %s%s" % ("ok" if ok else "FAIL", name,
                               ("  <- " + detail) if detail and not ok else ""))
    print("self-test: %s -- %d checks, %d failed"
          % ("FAIL" if failed else "PASS", len(results), len(failed)))
    return 1 if failed else 0


def usage(detail):
    print("usage: brief_check.py {validate|staged-check} <brief>")
    print("       brief_check.py self-test")
    if detail:
        print("expected: brief_check.py %s" % detail)
    return 2


def main(argv):
    if not argv:
        return usage(None)
    command, rest = argv[0], argv[1:]
    try:
        if command == "validate":
            return cmd_validate(rest)
        if command == "staged-check":
            return cmd_staged_check(rest)
        if command in ("self-test", "--self-test"):
            return cmd_self_test(rest)
    except BriefError as err:
        print("ERROR: %s" % err)
        return 1
    print("brief_check.py: unknown subcommand %r" % command)
    return usage(None)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
