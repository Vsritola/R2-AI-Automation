"""The rule library's footing -- the folder, the first page, the loader and the listing.

Pins `0178` Q1, Q2, Q5, Q6 and its determinations 1 to 4 and 6, on
`test_structured_output.py`'s form. The substance is determination 1: the
seam is reused, not copied, so every refusal a template already meets is
met by a rule page too, and the three refusals a page adds -- an unknown
header key, a language outside the five, a missing or empty section -- are
each watched firing on a `tmp_path` page. The seven templates are the proof
the seam did not move: they parse identically through the shared scanner.

Nothing here reads the selection: that is `test_rules_config_route.py`'s.
"""

from pathlib import Path

import pytest

from backend.app import rule_library
from backend.app.llm.structured import (
    PROMPTS_DIR,
    TemplateError,
    load_template,
    parse_front_matter,
    parse_template,
)
from backend.app.parsers.st_parser import StructuredTextParser
from backend.app.rule_library import (
    DEFAULT_RULE_SETS,
    RULE_LANGUAGES,
    RULE_PAGE_FIELDS,
    RULE_PAGE_SECTIONS,
    RULES_DIR,
    RuleSet,
    list_rule_sets,
    load_rule_set,
)

PARSERS_DIR = Path(__file__).resolve().parents[1] / "app" / "parsers"

TEMPLATES = (
    "formalize",
    "generate_st",
    "repair_st",
    "requirements",
    "sitl_cases",
    "telemetry_replay",
    "verify_st",
)

#: Every page on disk, read at collection: a page added later is checked by
#: the sections and ASCII pins below with no edit to either (`P17-D3`).
PAGES = tuple(sorted(path.stem for path in RULES_DIR.glob("*.md")))

GOOD_BODY = (
    "# Identifier rules\n\nA rule.\n\n"
    "# Container formats\n\nA format.\n\n"
    "# Idiom and naming conventions\n\nAn idiom.\n\n"
    "# Vendor quirks\n\nA quirk.\n"
)


def header(**fields: str) -> str:
    """A front-matter block from the fields given, in the order given."""
    lines = "\n".join(f"{key}: {value}" for key, value in fields.items())
    return f"---\n{lines}\n---\n"


def good_header(**overrides: str) -> str:
    fields = {
        "id": "alpha",
        "version": "1",
        "language": "st",
        "vendor": "acme",
        "title": "A page",
    }
    fields.update(overrides)
    return header(**fields)


def page(directory: Path, text: str, *, name: str = "alpha") -> Path:
    path = directory / f"{name}.md"
    path.write_text(text, encoding="utf-8")
    return path


# --------------------------------------------------------------------------
# Q2 -- the folder: a subfolder of the shipped prompts folder, top level only
# --------------------------------------------------------------------------


def test_the_folder_is_a_subfolder_of_the_shipped_prompts_folder() -> None:
    """0178 Q2: `backend/prompts/rules/`, shipped with the folder the installer
    already packages whole, and invisible to that folder's two censuses."""
    assert RULES_DIR == PROMPTS_DIR / "rules"
    assert RULES_DIR.is_dir()
    assert sorted(path.name for path in RULES_DIR.glob("*.md")) == [
        "cpp_twincat.md",
        "csharp_twincat.md",
        "quickscript_wonderware.md",
        "sql_mysql.md",
        "st_twincat.md",
    ]
    # The censuses in `test_repair.py` and `test_verification.py` glob the
    # top level only; no page is among what they see.
    top_level = {path.name for path in PROMPTS_DIR.glob("*.md")}
    assert "st_twincat.md" not in top_level
    assert "quickscript_wonderware.md" not in top_level
    assert "sql_mysql.md" not in top_level
    assert "cpp_twincat.md" not in top_level
    assert "csharp_twincat.md" not in top_level


# --------------------------------------------------------------------------
# Q1, Q5 -- the pages, loaded through the seam
# --------------------------------------------------------------------------


def test_the_first_page_loads_through_the_seam_with_its_five_fields() -> None:
    rule_set = load_rule_set("st_twincat")
    assert isinstance(rule_set, RuleSet)
    assert rule_set.id == "st_twincat"
    assert rule_set.version == 1
    assert rule_set.language == "st"
    assert rule_set.vendor == "twincat"
    assert rule_set.title
    assert "\n" not in rule_set.title
    assert rule_set.body.strip()


def test_the_quickscript_page_loads_through_the_seam_with_its_five_fields() -> None:
    """`P17-D3`: the second page, and the first for a language other than ST."""
    rule_set = load_rule_set("quickscript_wonderware")
    assert isinstance(rule_set, RuleSet)
    assert rule_set.id == "quickscript_wonderware"
    assert rule_set.version == 1
    assert rule_set.language == "quickscript"
    assert rule_set.vendor == "wonderware"
    assert rule_set.title
    assert "\n" not in rule_set.title
    assert rule_set.body.strip()


def test_the_sql_page_loads_through_the_seam_with_its_five_fields() -> None:
    """`P17-E2`: the third page, and the first to land after the reader
    (`P17-S`) put every default page into the generation prompt."""
    rule_set = load_rule_set("sql_mysql")
    assert isinstance(rule_set, RuleSet)
    assert rule_set.id == "sql_mysql"
    assert rule_set.version == 1
    assert rule_set.language == "sql"
    assert rule_set.vendor == "mysql"
    assert rule_set.title
    assert "\n" not in rule_set.title
    assert rule_set.body.strip()


def test_the_cpp_page_loads_through_the_seam_with_its_five_fields() -> None:
    """`P17-F2`: the fourth page, and the second to land after the reader
    (`P17-S`) put every default page into the generation prompt."""
    rule_set = load_rule_set("cpp_twincat")
    assert isinstance(rule_set, RuleSet)
    assert rule_set.id == "cpp_twincat"
    assert rule_set.version == 1
    assert rule_set.language == "cpp"
    assert rule_set.vendor == "twincat"
    assert rule_set.title
    assert "\n" not in rule_set.title
    assert rule_set.body.strip()


def test_the_csharp_page_loads_through_the_seam_with_its_five_fields() -> None:
    """`P17-G2`: the fifth page, the third to land after the reader
    (`P17-S`) put every default page into the generation prompt, and the
    one that fills the default map: every language has a shipped page."""
    rule_set = load_rule_set("csharp_twincat")
    assert isinstance(rule_set, RuleSet)
    assert rule_set.id == "csharp_twincat"
    assert rule_set.version == 1
    assert rule_set.language == "csharp"
    assert rule_set.vendor == "twincat"
    assert rule_set.title
    assert "\n" not in rule_set.title
    assert rule_set.body.strip()


@pytest.mark.parametrize("rule_id", PAGES)
def test_every_page_carries_the_four_sections_in_order(rule_id: str) -> None:
    """Blueprint section 17.6's own words, in its order, each non-empty."""
    body = load_rule_set(rule_id).body
    positions = [body.index(section + "\n") for section in RULE_PAGE_SECTIONS]
    assert positions == sorted(positions)
    assert body.startswith(RULE_PAGE_SECTIONS[0] + "\n")


@pytest.mark.parametrize("rule_id", PAGES)
def test_every_page_is_pure_ascii(rule_id: str) -> None:
    """Data a later reader may hand to a prompt whose output must be ASCII
    (`generate_st.md`'s rules): a page introduces no byte that rule could
    not reproduce. The loader does not check a page's bytes, so this pin is
    the only thing that does."""
    raw = (RULES_DIR / f"{rule_id}.md").read_bytes()
    assert raw.isascii()
    assert b"\x00" not in raw


def test_the_seam_reads_the_page_as_a_template_too() -> None:
    """`load_template(..., directory=RULES_DIR)` is the first call
    `load_rule_set` makes; the id-equals-filename check is the seam's own."""
    template = load_template("st_twincat", directory=RULES_DIR)
    assert template.id == "st_twincat"
    assert template.version == 1
    assert template.body == load_rule_set("st_twincat").body


# --------------------------------------------------------------------------
# Determination 6 -- the listing
# --------------------------------------------------------------------------


def test_the_listing_is_exactly_the_five_pages() -> None:
    """Sorted by id: `cpp` before `csharp` (`p` before `s` at the fourth
    character), `c` before `q`, `q` before `s`, and `sq` before `st`."""
    listed = list_rule_sets()
    assert [rule_set.id for rule_set in listed] == [
        "cpp_twincat",
        "csharp_twincat",
        "quickscript_wonderware",
        "sql_mysql",
        "st_twincat",
    ]
    assert listed[0] == load_rule_set("cpp_twincat")
    assert listed[1] == load_rule_set("csharp_twincat")
    assert listed[2] == load_rule_set("quickscript_wonderware")
    assert listed[3] == load_rule_set("sql_mysql")
    assert listed[4] == load_rule_set("st_twincat")


def test_the_listing_is_sorted_by_id_and_read_from_disk(tmp_path: Path) -> None:
    page(tmp_path, good_header(id="zulu") + GOOD_BODY, name="zulu")
    page(tmp_path, good_header(id="alpha") + GOOD_BODY, name="alpha")
    assert [r.id for r in list_rule_sets(directory=tmp_path)] == ["alpha", "zulu"]

    page(tmp_path, good_header(id="mike") + GOOD_BODY, name="mike")
    assert [r.id for r in list_rule_sets(directory=tmp_path)] == ["alpha", "mike", "zulu"]


def test_a_broken_page_fails_the_whole_listing_rather_than_being_skipped(
    tmp_path: Path,
) -> None:
    """0178 determination 6: a library that hides a broken page is refused."""
    page(tmp_path, good_header(id="alpha") + GOOD_BODY, name="alpha")
    page(tmp_path, good_header(id="beta", language="python") + GOOD_BODY, name="beta")
    with pytest.raises(TemplateError):
        list_rule_sets(directory=tmp_path)


def test_an_empty_folder_lists_nothing(tmp_path: Path) -> None:
    assert list_rule_sets(directory=tmp_path) == ()


# --------------------------------------------------------------------------
# Determinations 3 and 4 -- the language tokens and the shipped defaults
# --------------------------------------------------------------------------


def test_the_five_language_tokens_are_named_after_the_parser_modules() -> None:
    """0178 determination 3: `st` is the ST parser's own name, and each of the
    other four names a parser module under `backend/app/parsers/`."""
    assert RULE_LANGUAGES == ("st", "quickscript", "sql", "cpp", "csharp")
    assert StructuredTextParser().name == "st"
    for token in RULE_LANGUAGES:
        assert (PARSERS_DIR / f"{token}_parser.py").is_file(), token


def test_every_shipped_default_names_a_page_of_its_own_language() -> None:
    """0178 determination 4: a default can never point at a page that is not
    there, or at a page for another language."""
    assert DEFAULT_RULE_SETS == {
        "st": "st_twincat",
        "quickscript": "quickscript_wonderware",
        "sql": "sql_mysql",
        "cpp": "cpp_twincat",
        "csharp": "csharp_twincat",
    }
    assert set(DEFAULT_RULE_SETS) <= set(RULE_LANGUAGES)
    library = {rule_set.id: rule_set for rule_set in list_rule_sets()}
    for language, rule_id in DEFAULT_RULE_SETS.items():
        assert rule_id in library, rule_id
        assert library[rule_id].language == language


def test_the_five_header_fields_are_exactly_the_five() -> None:
    assert RULE_PAGE_FIELDS == ("id", "version", "language", "vendor", "title")


# --------------------------------------------------------------------------
# Determination 1 -- the refusals: the seam's own, then the page's own
# --------------------------------------------------------------------------


def test_a_good_page_on_disk_loads(tmp_path: Path) -> None:
    page(tmp_path, good_header() + GOOD_BODY)
    rule_set = load_rule_set("alpha", directory=tmp_path)
    assert (rule_set.id, rule_set.version, rule_set.language, rule_set.vendor) == (
        "alpha",
        1,
        "st",
        "acme",
    )
    assert rule_set.title == "A page"


@pytest.mark.parametrize("bad_id", ["../secrets", "sub/dir", "Alpha", ""])
def test_the_seams_bare_id_check_is_the_pages_too(tmp_path: Path, bad_id: str) -> None:
    with pytest.raises(TemplateError):
        load_rule_set(bad_id, directory=tmp_path)


def test_a_missing_page_is_refused(tmp_path: Path) -> None:
    with pytest.raises(TemplateError):
        load_rule_set("alpha", directory=tmp_path)


def test_a_page_whose_id_is_not_its_filename_is_refused(tmp_path: Path) -> None:
    """The seam's own check, reached through the page loader."""
    page(tmp_path, good_header(id="beta") + GOOD_BODY, name="alpha")
    with pytest.raises(TemplateError):
        load_rule_set("alpha", directory=tmp_path)


@pytest.mark.parametrize("version", ["0", "-1", "nope", "1.5", ""])
def test_a_version_that_is_not_a_positive_integer_is_refused(
    tmp_path: Path, version: str
) -> None:
    """0178 Q5: the same stamp and the same check the templates carry."""
    page(tmp_path, good_header(version=version) + GOOD_BODY)
    with pytest.raises(TemplateError):
        load_rule_set("alpha", directory=tmp_path)


def test_an_unknown_front_matter_key_is_refused(tmp_path: Path) -> None:
    """The strictness a template's header does not have, and the reason the
    scanner keeps every field: a key the page does not know is refused, not
    dropped."""
    page(tmp_path, good_header(author="someone") + GOOD_BODY)
    with pytest.raises(TemplateError, match="unknown key"):
        load_rule_set("alpha", directory=tmp_path)


@pytest.mark.parametrize("language", ["python", "ST", "structured_text", ""])
def test_a_language_outside_the_five_is_refused(tmp_path: Path, language: str) -> None:
    page(tmp_path, good_header(language=language) + GOOD_BODY)
    with pytest.raises(TemplateError, match="language"):
        load_rule_set("alpha", directory=tmp_path)


def test_a_missing_language_is_refused(tmp_path: Path) -> None:
    page(tmp_path, header(id="alpha", version="1", vendor="acme", title="T") + GOOD_BODY)
    with pytest.raises(TemplateError, match="language"):
        load_rule_set("alpha", directory=tmp_path)


@pytest.mark.parametrize("vendor", ["TwinCAT", "twin-cat", "twin cat", "1st", ""])
def test_a_vendor_that_is_not_a_bare_token_is_refused(tmp_path: Path, vendor: str) -> None:
    page(tmp_path, good_header(vendor=vendor) + GOOD_BODY)
    with pytest.raises(TemplateError, match="vendor"):
        load_rule_set("alpha", directory=tmp_path)


def test_a_missing_or_empty_title_is_refused(tmp_path: Path) -> None:
    page(tmp_path, good_header(title="") + GOOD_BODY)
    with pytest.raises(TemplateError, match="title"):
        load_rule_set("alpha", directory=tmp_path)
    page(tmp_path, header(id="alpha", version="1", language="st", vendor="acme") + GOOD_BODY)
    with pytest.raises(TemplateError, match="title"):
        load_rule_set("alpha", directory=tmp_path)


@pytest.mark.parametrize(
    "body",
    [
        # the fourth section missing
        "# Identifier rules\n\nA.\n\n# Container formats\n\nB.\n\n"
        "# Idiom and naming conventions\n\nC.\n",
        # two sections swapped
        "# Identifier rules\n\nA.\n\n# Idiom and naming conventions\n\nC.\n\n"
        "# Container formats\n\nB.\n\n# Vendor quirks\n\nD.\n",
        # a section renamed
        "# Identifiers\n\nA.\n\n# Container formats\n\nB.\n\n"
        "# Idiom and naming conventions\n\nC.\n\n# Vendor quirks\n\nD.\n",
        # no sections at all
        "Just prose.\n",
    ],
)
def test_a_page_without_the_four_sections_in_order_is_refused(
    tmp_path: Path, body: str
) -> None:
    page(tmp_path, good_header() + body)
    with pytest.raises(TemplateError, match="sections"):
        load_rule_set("alpha", directory=tmp_path)


@pytest.mark.parametrize("empty", list(RULE_PAGE_SECTIONS))
def test_an_empty_section_is_refused(tmp_path: Path, empty: str) -> None:
    filled = {section: f"Text for {section}.\n" for section in RULE_PAGE_SECTIONS}
    filled[empty] = "\n"
    body = "".join(f"{section}\n\n{filled[section]}\n" for section in RULE_PAGE_SECTIONS)
    page(tmp_path, good_header() + body)
    with pytest.raises(TemplateError, match="is empty"):
        load_rule_set("alpha", directory=tmp_path)


def test_text_before_the_first_section_is_refused(tmp_path: Path) -> None:
    page(tmp_path, good_header() + "A preamble.\n\n" + GOOD_BODY)
    with pytest.raises(TemplateError, match="begins with"):
        load_rule_set("alpha", directory=tmp_path)


def test_further_sections_after_the_fourth_are_permitted(tmp_path: Path) -> None:
    page(tmp_path, good_header() + GOOD_BODY + "\n# Worked examples\n\nAn example.\n")
    assert load_rule_set("alpha", directory=tmp_path).body.rstrip().endswith("An example.")


def test_an_empty_body_is_the_seams_refusal(tmp_path: Path) -> None:
    page(tmp_path, good_header() + "\n")
    with pytest.raises(TemplateError):
        load_rule_set("alpha", directory=tmp_path)


def test_a_never_closed_fence_is_the_seams_refusal(tmp_path: Path) -> None:
    page(tmp_path, "---\nid: alpha\nversion: 1\n" + GOOD_BODY)
    with pytest.raises(TemplateError):
        load_rule_set("alpha", directory=tmp_path)


# --------------------------------------------------------------------------
# Determination 2 -- the shared scanner, and the seven templates unchanged
# --------------------------------------------------------------------------


def test_the_scanner_keeps_every_field_the_template_parser_drops() -> None:
    text = good_header() + GOOD_BODY
    fields, body = parse_front_matter(text)
    assert fields == {
        "id": "alpha",
        "version": "1",
        "language": "st",
        "vendor": "acme",
        "title": "A page",
    }
    assert body == GOOD_BODY
    template = parse_template(text)
    assert (template.id, template.version, template.body) == ("alpha", 1, GOOD_BODY)


def test_a_templates_header_stays_permissive_where_a_pages_is_strict(tmp_path: Path) -> None:
    """Determination 1's last sentence: the strictness is the rule page's,
    not the template's. The same file, with a key neither knows, loads as a
    template and is refused as a page."""
    text = good_header(author="someone") + GOOD_BODY
    page(tmp_path, text)
    assert load_template("alpha", directory=tmp_path).id == "alpha"
    with pytest.raises(TemplateError):
        load_rule_set("alpha", directory=tmp_path)


@pytest.mark.parametrize("name", TEMPLATES)
def test_the_seven_templates_parse_identically_through_the_shared_scanner(name: str) -> None:
    """E6's second half: `parse_template` is now a caller of
    `parse_front_matter`, and each template's id, version and body are what
    the scanner returns for it."""
    text = (PROMPTS_DIR / f"{name}.md").read_text(encoding="utf-8")
    fields, body = parse_front_matter(text, source=name)
    template = parse_template(text, source=name)
    assert template.id == fields["id"] == name
    assert template.version == int(fields["version"])
    assert template.body == body
    assert load_template(name) == template


@pytest.mark.parametrize(
    "text",
    ["no front matter at all\n", "---\nid: t\n", "---\nid: t\nnot a pair\n---\nbody\n"],
)
def test_the_scanner_refuses_what_it_always_refused(text: str) -> None:
    with pytest.raises(TemplateError):
        parse_front_matter(text)


# --------------------------------------------------------------------------
# 0034 decision 4 -- no self-editing path, structurally
# --------------------------------------------------------------------------


def test_the_library_creates_nothing_and_makes_no_llm_call() -> None:
    """E9's structural half: the module holds no write call and imports
    nothing from the LLM layer beyond the scanner."""
    source = Path(rule_library.__file__).read_text(encoding="utf-8")
    for forbidden in ("write_text", "write_bytes", ".open(", "provider", "LLMProvider"):
        assert forbidden not in source, forbidden
    assert "from backend.app.llm.structured import" in source
    assert "backend.app.llm.provider" not in source
