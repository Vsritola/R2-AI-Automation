"""The rule library's footing: a folder of rule pages, a loader and a listing.

`P17-B`, record `0178`, on `0034`'s footing and `BLUEPRINT_V2_5.md` section
17.6: language-specific and vendor-specific knowledge -- identifier rules,
container formats, idiom and naming conventions, per-vendor quirks -- belongs
in a maintainable rule library that is *data* to the engine rather than
branches inside it, so that a new vendor is an addition rather than an edit.
This module is the footing of that library and nothing more: what a rule
page is, where the pages live, how one is loaded and how the library is
listed. `0177` decision 2 moved the library's listing and selection surface
here from `P17-A`, because declaring the listing before the library existed
would have decided its design in the wrong row.

**A rule page is one Markdown file with a header** (`0178` Q1). The header
is the same `---` fenced `key: value` front matter the seven prompt
templates carry, scanned by the same `parse_front_matter` -- factored out
of `parse_template` for exactly this -- and it carries exactly five fields:
`id`, `version`, `language`, `vendor`, `title`. The body opens with four
sections in the blueprint's own words and order (section 17.6), each
non-empty; further sections may follow the fourth. A page is knowledge; a
template is an instruction set. The two are sibling folders and neither is
listed with the other (Q6).

**The pages live under the shipped prompts folder** (Q2): `RULES_DIR` is
`backend/prompts/rules/`, so the installer packages them with the folder it
already packages whole, and both censuses of that folder -- which glob its
top level only -- do not see the subfolder. Only files reviewed in this
repository can ever reach a prompt: there is no user-editable location, no
overlay and no update mechanism, each a question that halts for its own
record (`0034` decision 4, `0031` decision 5). Adding a page is a release.

**Strictness is the rule page's, not the template's.** `load_rule_set`
calls `load_template` first, so the bare-id check, the missing-file
refusal, the front-matter checks and the id-equals-filename refusal are the
seam's own; it then reads the three fields a template does not carry and
refuses any key outside the five. Templates keep their permissive scanner
unchanged, and the template pins are the proof the seam did not move.

**Five language tokens, named after the parser modules** (`0178`
determination 3): `st` is the Structured Text parser's own `name`, and
`quickscript`, `sql`, `cpp` and `csharp` are the modules `P17-D` to `P17-G`
fill in. Suffixes, keywords and identifier case folding stay in code
(`parsers/st_parser.py`, `graph/models.py`); a page *describes* them.

**What this module does not do**, so no later reader mistakes an absence for
an omission: it makes no LLM call and imports nothing from the LLM layer
beyond the scanner; it creates and edits nothing on disk; it reads no
selection -- the active page per language is `config_store.py`'s, and
`rule_reader.py` is the one module that consumes it, rendering every
active page into the generation prompt (`P17-S`, record `0183`, which
discharged Q7 and `0181` decision 2). The half of `0034` that has the
model rewrite a page is safety-critical, not pre-approved, and not built
here (`0034` decision 4, `0175` decision 7).
"""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from backend.app.llm.structured import (
    PROMPTS_DIR,
    TemplateError,
    load_template,
    parse_front_matter,
)

#: Where the rule pages live: a subfolder of the shipped prompts folder
#: (`0178` Q2). The installer packages `backend/prompts` whole, so a page
#: here ships with no packaging change; the two censuses of that folder glob
#: its top level only, so a page here is counted by `test_rule_library.py`
#: instead of by them.
RULES_DIR: Final[Path] = PROMPTS_DIR / "rules"

#: The five language tokens a rule page may name, one per parser module.
#: `st` is `StructuredTextParser.name`; the other four are the tokens the
#: parser rows `P17-D` to `P17-G` will carry (`0178` determination 3).
RULE_LANGUAGE_ST: Final = "st"
RULE_LANGUAGE_QUICKSCRIPT: Final = "quickscript"
RULE_LANGUAGE_SQL: Final = "sql"
RULE_LANGUAGE_CPP: Final = "cpp"
RULE_LANGUAGE_CSHARP: Final = "csharp"
RULE_LANGUAGES: Final[tuple[str, ...]] = (
    RULE_LANGUAGE_ST,
    RULE_LANGUAGE_QUICKSCRIPT,
    RULE_LANGUAGE_SQL,
    RULE_LANGUAGE_CPP,
    RULE_LANGUAGE_CSHARP,
)

#: The five header fields, and the only five: a key outside this tuple is
#: refused, which is the strictness a template's header does not have.
RULE_PAGE_FIELDS: Final[tuple[str, ...]] = ("id", "version", "language", "vendor", "title")

#: The four sections every page opens with, in this order, each non-empty
#: -- `BLUEPRINT_V2_5.md` section 17.6's own words. Further sections are
#: permitted after the fourth.
RULE_PAGE_SECTIONS: Final[tuple[str, ...]] = (
    "# Identifier rules",
    "# Container formats",
    "# Idiom and naming conventions",
    "# Vendor quirks",
)

#: The shipped default per language (`0178` determination 4, `/config/rag`'s
#: published-address form): the page a language uses when nothing is saved
#: for it. A language absent from this map is `unset` until a page AND an
#: entry here land in the same change: `quickscript`'s came from `P17-D3`,
#: not its parser row (`0181` decision 1), `sql`'s from `P17-E2` (`0185`),
#: not its parser row either, `cpp`'s from `P17-F2` (`0189`), not its parser
#: row either, and `csharp`'s from `P17-G2` (`0191`), not its parser row
#: either -- so from `P17-G2` every language has a shipped default and
#: none is absent from this map.
#: `test_rule_library.py` pins that every value names a page in the library
#: whose `language` is its key, so a default can never point at a page that
#: is not there.
DEFAULT_RULE_SETS: Final[dict[str, str]] = {
    RULE_LANGUAGE_ST: "st_twincat",
    RULE_LANGUAGE_QUICKSCRIPT: "quickscript_wonderware",
    RULE_LANGUAGE_SQL: "sql_mysql",
    RULE_LANGUAGE_CPP: "cpp_twincat",
    RULE_LANGUAGE_CSHARP: "csharp_twincat",
}

#: A vendor token, the same shape as a bare template id.
_VENDOR_TOKEN = re.compile(r"^[a-z][a-z0-9_]*$")

#: A level-one Markdown heading, which is what a section is.
_SECTION_HEADING = re.compile(r"^# ")


@dataclass(frozen=True)
class RuleSet:
    """One rule page, loaded: its five header fields and its body."""

    id: str
    version: int
    language: str
    vendor: str
    title: str
    body: str


def _require_sections(body: str, *, source: str) -> None:
    """The body opens with the four sections in order, each non-empty.

    A section is a level-one heading; the text before the first heading must
    be blank, the first four headings must be exactly `RULE_PAGE_SECTIONS`
    in that order, and each of those four must hold something. Headings
    after the fourth are not inspected.
    """
    lines = body.split("\n")
    headings = [
        (index, line.rstrip())
        for index, line in enumerate(lines)
        if _SECTION_HEADING.match(line)
    ]
    found = [heading for _, heading in headings]
    expected = list(RULE_PAGE_SECTIONS)
    if found[: len(expected)] != expected:
        raise TemplateError(
            f"{source}: a rule page opens with the sections {expected} in that "
            f"order; found {found[: len(expected)]}"
        )
    if any(line.strip() for line in lines[: headings[0][0]]):
        raise TemplateError(
            f"{source}: a rule page's body begins with {expected[0]!r}, not with "
            "text before it"
        )
    for position, (start, heading) in enumerate(headings[: len(expected)]):
        end = headings[position + 1][0] if position + 1 < len(headings) else len(lines)
        if not any(line.strip() for line in lines[start + 1 : end]):
            raise TemplateError(f"{source}: section {heading!r} is empty")


def load_rule_set(rule_id: str, *, directory: Path | None = None) -> RuleSet:
    """Read `<directory>/<rule_id>.md` as a rule page.

    The seam first (`0178` determination 1): `load_template` refuses an id
    that is not a bare name, a file that is missing or unreadable, a header
    that is malformed or lacks `id`/`version`, an empty body, and a file
    whose own `id` is not its filename. Then the page's own rules: no key
    outside the five, `language` one of the five tokens, `vendor` a bare
    token, `title` non-empty, and the four sections in order. The file is
    read a second time for its fields because the seam returns only the
    two it knows -- the cost of reusing it rather than copying it.

    Raises:
        TemplateError: any of the refusals above.
    """
    base = RULES_DIR if directory is None else directory
    template = load_template(rule_id, directory=base)

    path = base / f"{rule_id}.md"
    fields, _ = parse_front_matter(path.read_text(encoding="utf-8"), source=str(path))
    unknown = sorted(set(fields) - set(RULE_PAGE_FIELDS))
    if unknown:
        raise TemplateError(
            f"{path}: front matter carries unknown key(s) {unknown}; a rule page "
            f"carries exactly {list(RULE_PAGE_FIELDS)}"
        )

    language = fields.get("language", "")
    if language not in RULE_LANGUAGES:
        raise TemplateError(
            f"{path}: front-matter 'language' must be one of {list(RULE_LANGUAGES)}, "
            f"got {language!r}"
        )

    vendor = fields.get("vendor", "")
    if not _VENDOR_TOKEN.match(vendor):
        raise TemplateError(
            f"{path}: front-matter 'vendor' must be a bare token (lowercase "
            f"letters, digits and underscores), got {vendor!r}"
        )

    title = fields.get("title", "")
    if not title:
        raise TemplateError(f"{path}: front matter has no non-empty 'title'")

    _require_sections(template.body, source=str(path))
    return RuleSet(
        id=template.id,
        version=template.version,
        language=language,
        vendor=vendor,
        title=title,
        body=template.body,
    )


def list_rule_sets(*, directory: Path | None = None) -> tuple[RuleSet, ...]:
    """Every page in the library, sorted by id, read from disk on every call.

    Top level only, mirroring the censuses of the parent folder. A page that
    fails to load fails the whole listing rather than being skipped (`0178`
    determination 6): a library that silently hides a broken page is the
    shape this repository refuses everywhere else.

    Raises:
        TemplateError: any page under the folder does not load.
    """
    base = RULES_DIR if directory is None else directory
    return tuple(
        load_rule_set(rule_id, directory=base)
        for rule_id in sorted(path.stem for path in base.glob("*.md"))
    )
