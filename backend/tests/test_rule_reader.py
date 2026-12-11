"""Block `P17-S`: the rule-page reader -- every active page reaches the prompt.

The reader is the first consumer of the rule library `P17-B` built and of the
selection `/config/rules` saves. Until this block, changing the selection
changed nothing an engineer could see (`0178` Q7); from here every generation
request carries the active page for each language that has one, each page
inside a tagged block, under `generate_st` version 2.

**Every contract pinned here is restated by hand** rather than read back out
of the module under test -- `test_structured_output.py:3-7`'s posture, and the
right one for a surface the untrusted-content declaration sits above
(`0031` decision 5).

Nothing here makes a network call, spawns a process or needs a credential.
The disk reads are the shipped template, the shipped pages, and pages this
module writes into `tmp_path`.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from backend.app.llm.structured import (
    GENERATE_ST_TEMPLATE_ID,
    TemplateError,
    load_template,
    render_generate_st_prompt,
)
from backend.app.rule_library import (
    DEFAULT_RULE_SETS,
    RULE_LANGUAGES,
    list_rule_sets,
    load_rule_set,
)
from backend.app.rule_reader import (
    NO_ACTIVE_RULE_PAGE,
    RULE_PAGE_TAG,
    generate_st_system_prompt,
    render_rule_page,
    render_rule_pages,
)

REPO_ROOT = Path(__file__).resolve().parents[2]

#: A body with the four sections in order, each non-empty -- the least a page
#: can be and still load (`rule_library.RULE_PAGE_SECTIONS`).
MINIMAL_BODY = (
    "# Identifier rules\n"
    "\n"
    "An identifier is matched without regard to case.\n"
    "\n"
    "# Container formats\n"
    "\n"
    "One unit per file.\n"
    "\n"
    "# Idiom and naming conventions\n"
    "\n"
    "A boolean carries a leading b.\n"
    "\n"
    "# Vendor quirks\n"
    "\n"
    "A trailing semicolon is accepted.\n"
)


def write_page(
    directory: Path,
    rule_id: str,
    *,
    language: str = "st",
    version: int = 1,
    vendor: str = "acme",
    title: str = "A page written by a test",
    body: str = MINIMAL_BODY,
) -> Path:
    """Write one loadable rule page and return its path."""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{rule_id}.md"
    path.write_text(
        f"---\n"
        f"id: {rule_id}\n"
        f"version: {version}\n"
        f"language: {language}\n"
        f"vendor: {vendor}\n"
        f"title: {title}\n"
        f"---\n"
        f"{body}",
        encoding="utf-8",
    )
    return path


# --------------------------------------------------------------------------
# The fence -- fixed in the brief so no session decides it in flight
# --------------------------------------------------------------------------


def test_the_fence_is_exactly_the_open_tag_the_body_and_the_close_tag(
    tmp_path: Path,
) -> None:
    """The exact bytes, restated by hand.

    Three attributes in this order, the body with its trailing newlines
    stripped, the close tag on a line of its own and no trailing newline
    after it. A reader who changes any of it changes what the model is shown
    inside a block the declaration ranks below, so it is asserted whole
    rather than by substring.
    """
    write_page(tmp_path, "demo_vendor", language="quickscript", version=3)
    page = load_rule_set("demo_vendor", directory=tmp_path)

    assert render_rule_page(page) == (
        '<rule_page id="demo_vendor" language="quickscript" version="3">\n'
        "# Identifier rules\n"
        "\n"
        "An identifier is matched without regard to case.\n"
        "\n"
        "# Container formats\n"
        "\n"
        "One unit per file.\n"
        "\n"
        "# Idiom and naming conventions\n"
        "\n"
        "A boolean carries a leading b.\n"
        "\n"
        "# Vendor quirks\n"
        "\n"
        "A trailing semicolon is accepted.\n"
        "</rule_page>"
    )


def test_the_tag_name_is_the_one_constant_both_tags_are_built_from() -> None:
    """One spelling, so an open tag can never outlive its close tag."""
    assert RULE_PAGE_TAG == "rule_page"


def test_the_body_keeps_its_own_hash_headings_inside_the_fence(
    tmp_path: Path,
) -> None:
    """A page's own `# ` headings are why a heading alone would not do.

    `0178` Q2 declined *"heading only, no tags"* for exactly this: the page
    outranks any heading the template could put above it, and there is no
    closing mark to pin. The tags are what give the block an end.
    """
    write_page(tmp_path, "demo_vendor")
    block = render_rule_page(load_rule_set("demo_vendor", directory=tmp_path))

    assert "# Identifier rules" in block
    assert block.splitlines()[0].startswith(f"<{RULE_PAGE_TAG} ")
    assert block.splitlines()[-1] == f"</{RULE_PAGE_TAG}>"


# --------------------------------------------------------------------------
# The selection walked -- order, gaps, and the empty case
# --------------------------------------------------------------------------


def test_the_pages_are_rendered_in_the_five_token_order(tmp_path: Path) -> None:
    """`RULE_LANGUAGES` order, not the mapping's insertion order.

    A dict literal's order is the author's; the rendered prompt's must be the
    library's, or two machines with the same saved selection could send
    different stable prefixes and prefix caching would break for both.
    """
    write_page(tmp_path, "page_csharp", language="csharp")
    write_page(tmp_path, "page_st", language="st")
    write_page(tmp_path, "page_cpp", language="cpp")

    rendered = render_rule_pages(
        {"csharp": "page_csharp", "cpp": "page_cpp", "st": "page_st"},
        directory=tmp_path,
    )

    assert [
        line for line in rendered.splitlines() if line.startswith(f"<{RULE_PAGE_TAG} ")
    ] == [
        '<rule_page id="page_st" language="st" version="1">',
        '<rule_page id="page_cpp" language="cpp" version="1">',
        '<rule_page id="page_csharp" language="csharp" version="1">',
    ]


def test_two_blocks_are_joined_by_exactly_one_blank_line(tmp_path: Path) -> None:
    write_page(tmp_path, "page_st", language="st")
    write_page(tmp_path, "page_sql", language="sql")

    rendered = render_rule_pages(
        {"st": "page_st", "sql": "page_sql"}, directory=tmp_path
    )

    assert f"</{RULE_PAGE_TAG}>\n\n<{RULE_PAGE_TAG} " in rendered
    assert f"</{RULE_PAGE_TAG}>\n\n\n" not in rendered


def test_a_language_with_no_page_is_skipped_not_rendered_empty(
    tmp_path: Path,
) -> None:
    """A `None` slot contributes nothing at all -- not an empty fence.

    An empty block would tell the model a language has a page and that the
    page says nothing, which is a different and worse claim than silence.
    """
    write_page(tmp_path, "page_st", language="st")

    rendered = render_rule_pages(
        {"st": "page_st", "quickscript": None, "sql": None},
        directory=tmp_path,
    )

    assert rendered.count(f"<{RULE_PAGE_TAG} ") == 1
    assert "page_st" in rendered


def test_a_language_absent_from_the_mapping_is_skipped(tmp_path: Path) -> None:
    """`DEFAULT_RULE_SETS` carries five keys, all of them, since `P17-G2`, and
    is passed whole.

    The harness and the measuring tool pass it as the effective table, so a
    missing key must read as `unset` rather than raise; the shipped map has
    no missing key any more, and the one-key mapping below keeps the case.
    """
    write_page(tmp_path, "page_st", language="st")

    rendered = render_rule_pages({"st": "page_st"}, directory=tmp_path)

    assert rendered.count(f"<{RULE_PAGE_TAG} ") == 1


def test_no_active_page_renders_the_one_line(tmp_path: Path) -> None:
    """Said plainly rather than left blank.

    A blank section under a heading that promises rule pages reads as a
    truncation; one sentence says the state is deliberate.
    """
    assert NO_ACTIVE_RULE_PAGE == "No rule page is active."
    assert render_rule_pages({}, directory=tmp_path) == NO_ACTIVE_RULE_PAGE
    assert (
        render_rule_pages(dict.fromkeys(RULE_LANGUAGES), directory=tmp_path)
        == NO_ACTIVE_RULE_PAGE
    )


# --------------------------------------------------------------------------
# The two refusals -- the last check before the model
# --------------------------------------------------------------------------


def test_a_page_whose_language_is_not_its_slot_s_is_refused(tmp_path: Path) -> None:
    """The store already fails closed on the way in; this checks again.

    `POST /config/rules` refuses a page whose `language` is not the key it
    was saved under, so this cannot be reached through the route. It is
    checked here because the reader is the last thing between the library and
    the model, and a mislabelled page would teach the model one language's
    rules under another language's name.
    """
    write_page(tmp_path, "page_sql", language="sql")

    with pytest.raises(TemplateError, match="language"):
        render_rule_pages({"st": "page_sql"}, directory=tmp_path)


def test_a_body_holding_the_close_tag_is_refused(tmp_path: Path) -> None:
    """A page may not end its own block early.

    No shipped page contains the string (`F12`), so this refusal is watched
    failing by a mutation drill rather than by the tree. It is the structural
    half of the fence's promise: the model sees one block per page, and its
    end is where the reader put it.
    """
    write_page(
        tmp_path,
        "page_st",
        body=MINIMAL_BODY + f"\nA page that says </{RULE_PAGE_TAG}> mid-body.\n",
    )

    with pytest.raises(TemplateError, match=RULE_PAGE_TAG):
        render_rule_pages({"st": "page_st"}, directory=tmp_path)


# --------------------------------------------------------------------------
# The shipped library, and the prompt the product actually sends
# --------------------------------------------------------------------------


def test_every_page_on_disk_renders_inside_a_fence_carrying_its_own_stamp() -> None:
    """The library, not a hard-coded pair: a page added later is covered.

    Two claims at once: each page's own id, language and version reach its
    open tag, and the shipped selection renders them in `RULE_LANGUAGES`
    order. The second is what a reversed walk breaks.
    """
    pages = list_rule_sets()
    assert pages, "the shipped library is not empty"

    for page in pages:
        block = render_rule_page(page)
        assert block.startswith(
            f'<{RULE_PAGE_TAG} id="{page.id}" language="{page.language}" '
            f'version="{page.version}">\n'
        ), page.id
        assert block.endswith(f"\n</{RULE_PAGE_TAG}>"), page.id

    by_id = {page.id: page for page in pages}
    rendered = render_rule_pages(DEFAULT_RULE_SETS)
    order = [
        by_id[DEFAULT_RULE_SETS[language]].id
        for language in RULE_LANGUAGES
        if language in DEFAULT_RULE_SETS
    ]
    positions = [rendered.index(f'id="{rule_id}"') for rule_id in order]
    assert positions == sorted(positions), order


def test_the_product_prompt_is_the_template_rendered_with_every_default_page() -> None:
    """The whole seam, end to end, with the test data dir empty.

    `conftest.py` points the data dir at a fresh temporary directory, so the
    resolved selection is the shipped default and this is deterministic on
    every machine (`F10`). Five pages from `P17-G2`: the `csharp_twincat` page
    is the third to land after the reader (`sql_mysql`, `P17-E2`, was the
    first; `cpp_twincat`, `P17-F2`, the second) and fills the default map, so
    this is the pin that grows with every page.
    """
    system = generate_st_system_prompt()

    assert system == render_generate_st_prompt(
        rule_pages=render_rule_pages(DEFAULT_RULE_SETS)
    )
    assert '<rule_page id="st_twincat" language="st" version="1">' in system
    assert (
        '<rule_page id="quickscript_wonderware" language="quickscript" version="1">'
        in system
    )
    assert '<rule_page id="sql_mysql" language="sql" version="1">' in system
    assert '<rule_page id="cpp_twincat" language="cpp" version="1">' in system
    assert '<rule_page id="csharp_twincat" language="csharp" version="1">' in system
    assert f"</{RULE_PAGE_TAG}>" in system


def test_the_declaration_comes_before_the_first_open_tag() -> None:
    """`0031` decision 5, asserted by position and not only by presence.

    The untrusted-content rule "overrides every other instruction in this
    prompt"; a page that arrived above it would be shown to the model before
    the rule that ranks it. The pages are the template's last section, so the
    declaration precedes every one of them.
    """
    system = generate_st_system_prompt()

    assert "# The untrusted-content rule" in system
    assert system.index("# The untrusted-content rule") < system.index(
        f"<{RULE_PAGE_TAG} "
    )
    assert system.index("# Rule pages") < system.index(f"<{RULE_PAGE_TAG} ")


def test_no_placeholder_survives_in_the_product_prompt() -> None:
    """Every `%%NAME%%` is filled, so nothing reaches the model unsubstituted."""
    assert "%%" not in generate_st_system_prompt()


def test_two_calls_are_byte_identical() -> None:
    """The prompt is the whole stable cache prefix (`budget.py:93`).

    Anything volatile in it -- a timestamp, a count, a dict ordering that
    varies -- destroys prefix caching for the entire product.
    """
    first = generate_st_system_prompt()
    second = generate_st_system_prompt()
    assert first.encode("utf-8") == second.encode("utf-8")


def test_the_template_the_prompt_is_built_from_is_at_version_two() -> None:
    """The version the harness gate now binds (`0031` decision 6)."""
    assert load_template(GENERATE_ST_TEMPLATE_ID).version == 2


# --------------------------------------------------------------------------
# The stamps -- the card says which pages it scored (P17-E2, 0184 decision 1)
#
# The helper is imported inside each test rather than at the top of the
# module, so that the pins above collect and answer on their own while the
# helper is absent: each moved pin is watched failing by itself (Method 3),
# and a missing helper is four red tests, not one module that never ran.
# --------------------------------------------------------------------------


def test_the_stamps_are_the_rendered_tags_in_order_with_the_shipped_defaults() -> None:
    """`rule_page_stamps` and `render_rule_pages` make the same walk.

    The stamps' ids appear in the rendered text as `id="..."` in the same
    order, one stamp per opening tag and one tag per stamp. Restated by hand:
    the five shipped defaults, in `RULE_LANGUAGES` order -- `csharp_twincat@1`
    last, because the stamps follow the language order, not the id order
    (sorted by id, `csharp_twincat` is second).
    """
    from backend.app.rule_reader import rule_page_stamps

    stamps = rule_page_stamps(DEFAULT_RULE_SETS)
    assert stamps == (
        "st_twincat@1",
        "quickscript_wonderware@1",
        "sql_mysql@1",
        "cpp_twincat@1",
        "csharp_twincat@1",
    )

    rendered = render_rule_pages(DEFAULT_RULE_SETS)
    assert rendered.count(f"<{RULE_PAGE_TAG} ") == len(stamps)
    positions = []
    for stamp in stamps:
        rule_id, version = stamp.split("@")
        assert rendered.count(f'id="{rule_id}"') == 1, stamp
        assert f'id="{rule_id}" language="' in rendered, stamp
        assert f'" version="{version}">' in rendered, stamp
        positions.append(rendered.index(f'id="{rule_id}"'))
    assert positions == sorted(positions)


def test_the_stamps_follow_the_walk_on_a_two_language_library(tmp_path: Path) -> None:
    """The library's order, never the mapping's; a `None` or absent slot skipped."""
    from backend.app.rule_reader import rule_page_stamps

    write_page(tmp_path, "page_st", language="st", version=3)
    write_page(tmp_path, "page_sql", language="sql", version=2)
    effective = {"sql": "page_sql", "quickscript": None, "st": "page_st"}

    stamps = rule_page_stamps(effective, directory=tmp_path)
    assert stamps == ("page_st@3", "page_sql@2")

    rendered = render_rule_pages(effective, directory=tmp_path)
    assert rendered.count(f"<{RULE_PAGE_TAG} ") == 2
    assert rendered.index('id="page_st"') < rendered.index('id="page_sql"')


def test_no_active_page_stamps_nothing(tmp_path: Path) -> None:
    from backend.app.rule_reader import rule_page_stamps

    assert rule_page_stamps({}, directory=tmp_path) == ()
    assert rule_page_stamps(dict.fromkeys(RULE_LANGUAGES), directory=tmp_path) == ()


def test_the_stamps_refuse_a_page_whose_language_is_not_its_slot_s(
    tmp_path: Path,
) -> None:
    """The same refusal as the render path, so a card can never be stamped
    with a page the prompt would have refused to carry."""
    from backend.app.rule_reader import rule_page_stamps

    write_page(tmp_path, "page_sql", language="sql")

    with pytest.raises(TemplateError, match="language"):
        rule_page_stamps({"st": "page_sql"}, directory=tmp_path)


# --------------------------------------------------------------------------
# A saved selection reaches the model
# --------------------------------------------------------------------------


def test_a_saved_selection_changes_what_the_model_is_shown(tmp_path: Path) -> None:
    """The whole point of the row, pinned where it can actually be seen.

    **The shipped library holds one page per language**, so no saved value
    can change the shipped prompt today -- every legal selection resolves to
    the same five pages. The claim is therefore pinned one level down, at
    `render_rule_pages`, with a `tmp_path` library holding two pages for one
    language. When a second page for a language ships, this is the test that
    already says what must happen.
    """
    write_page(tmp_path, "house_style", language="st", title="The house style")
    write_page(tmp_path, "vendor_style", language="st", title="The vendor style")

    saved = render_rule_pages({"st": "house_style"}, directory=tmp_path)
    other = render_rule_pages({"st": "vendor_style"}, directory=tmp_path)

    assert saved != other
    assert 'id="house_style"' in saved and 'id="vendor_style"' not in saved
    assert 'id="vendor_style"' in other and 'id="house_style"' not in other


# --------------------------------------------------------------------------
# The harness scores the shipped default, never the machine's saved file
# --------------------------------------------------------------------------


def test_the_harness_renders_the_shipped_defaults_not_the_saved_selection() -> None:
    """Structural, on `test_rule_library.py`'s precedent for the same problem.

    The shipped library makes the difference unobservable -- a saved
    selection resolves to the same five pages -- so a behavioural pin would
    pass with the argument removed. The source text is therefore the pin: the
    harness scores the prompt this repository ships, not whatever the
    operator's machine has saved, or a card's number would describe a prompt
    nobody else can reproduce.
    """
    source = (REPO_ROOT / "backend" / "eval" / "runner.py").read_text(
        encoding="utf-8"
    )
    assert "generate_st_system_prompt(effective=DEFAULT_RULE_SETS)" in source
    assert "render_generate_st_prompt()" not in source
