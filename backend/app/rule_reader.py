"""The rule-page reader: the active page per language reaches the prompt.

`P17-S`, record `0183`, on `P17-B`'s library (`0178`) and the selection
`config_store.resolve_rules_selection` holds. Until this module existed,
`P17-B`'s library, `P17-D3`'s second page and the `/config/rules` selection
changed nothing an engineer could see (`0178` Q7); from here every generation
request carries the active page for **every** language that has one (`0178`
Q1's answer, `0181` decision 2), each page inside a tagged block, under
`generate_st` version 2.

**Why this is a module of its own** (`0178` Q3's answer, and not a style
choice): `rule_library` imports `backend.app.llm.structured` for the header
scanner, and `config_store` imports `rule_library`. So neither of those two
can compose the prompt without an import cycle. This module sits above all
three, imports each of them, and is imported only by the five call sites and
its own tests -- never by `graph`, `parsers` or `context`.

**What this module does not do**, so no later reader mistakes an absence for
an omission: it makes no LLM call, it creates and edits nothing on disk, and
it reads the selection only through `resolve_rules_selection` -- never the
saved file directly. **The fence's framing prose lives in the template**,
`backend/prompts/generate_st.md`'s last section, and never here:
`BLUEPRINT_V2_5.md` line 131 requires every agent prompt to be a versioned
template file under `backend/prompts`, *never inlined in code*, and `0031`
decision 6 put the version stamp there so a score can be attributed to the
text that earned it. A sentence inlined here would be a prompt change no
stamp records and no scorecard could attribute.

**Safety-critical** (`run-block` section 5, `0031` decision 5). The
untrusted-content declaration is the template's, byte-identical and unmoved;
the rule-page section is appended *after* it, so the declaration's own
sentence -- that it "overrides every other instruction in this prompt" --
covers the pages by position as well as by wording. A page is reviewed
repository content: there is no user-editable location, no overlay and no
update path (`rule_library`'s docstring, `0034` decision 4), so a page can
reach a prompt only by a commit to this repository. The two refusals below
are the last check before the model.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Final

from backend.app.config_store import resolve_rules_selection
from backend.app.llm.structured import TemplateError, render_generate_st_prompt
from backend.app.rule_library import RULE_LANGUAGES, RuleSet, load_rule_set

#: The element a rule page is wrapped in. One constant, so an open tag can
#: never be built from a different spelling than its close tag.
RULE_PAGE_TAG: Final = "rule_page"

#: What the section says when no language has an active page. Said plainly
#: rather than left blank: a heading that promises rule pages followed by
#: nothing reads to the model as a truncation.
NO_ACTIVE_RULE_PAGE: Final = "No rule page is active."


def render_rule_page(page: RuleSet) -> str:
    """One page as a tagged block: the open tag, the body, the close tag.

    The open tag carries the page's `id`, `language` and `version` in that
    order, so the model is told which page it is reading and the transcript
    of a run records it. The body is the page's own, with trailing newlines
    stripped so the close tag sits on the line after the last line of text.

    Raises:
        TemplateError: the body contains the closing tag. A page that could
            write `</rule_page>` could end its own block early and have what
            follows read as the prompt's own voice; no shipped page does
            (`F12`), so this refusal is watched failing by a mutation drill.
    """
    close = f"</{RULE_PAGE_TAG}>"
    if close in page.body:
        raise TemplateError(
            f"rule page {page.id!r} contains {close!r} in its body; a page "
            "may not close its own block"
        )
    body = page.body.rstrip("\n")
    return (
        f'<{RULE_PAGE_TAG} id="{page.id}" language="{page.language}" '
        f'version="{page.version}">\n'
        f"{body}\n"
        f"{close}"
    )


def render_rule_pages(
    effective: Mapping[str, str | None], *, directory: Path | None = None
) -> str:
    """Every active page, in `RULE_LANGUAGES` order, joined by a blank line.

    `effective` is the selection in force per language -- the table
    `resolve_rules_selection` returns, or `DEFAULT_RULE_SETS` for a caller
    that means the shipped defaults. A language whose value is `None`, or
    that is absent from the mapping altogether, contributes nothing: an
    empty block would tell the model that a language has a page and that the
    page says nothing, which is a different and worse claim than silence.

    The order is the library's, never the mapping's. A dict literal's order
    is its author's, and two machines whose saved selections were written in
    a different order would otherwise send different stable prefixes and
    break prefix caching for both.

    Raises:
        TemplateError: a page fails to load, or its `language` is not the
            slot it is named under. `POST /config/rules` already fails closed
            on the way in, so the second case cannot be reached through the
            route; it is checked again here because this is the last thing
            between the library and the model, and a mislabelled page would
            teach one language's rules under another language's name.
    """
    blocks: list[str] = []
    for language in RULE_LANGUAGES:
        rule_id = effective.get(language)
        if rule_id is None:
            continue
        page = load_rule_set(rule_id, directory=directory)
        if page.language != language:
            raise TemplateError(
                f"rule page {page.id!r} declares language {page.language!r} "
                f"but is selected for {language!r}"
            )
        blocks.append(render_rule_page(page))
    if not blocks:
        return NO_ACTIVE_RULE_PAGE
    return "\n\n".join(blocks)


def generate_st_system_prompt(
    effective: Mapping[str, str | None] | None = None,
) -> str:
    """The Code Generation agent's system prompt, pages and all.

    This is what product code sends. `effective` defaults to the selection
    the configuration resolves -- saved over shipped default, per language --
    which is what `/generate` and the context preview both want, so that the
    preview prices exactly what generate sends (`0032` decision 3).

    The evaluation harness and `measure_project` pass `DEFAULT_RULE_SETS`
    explicitly instead. They must score the prompt this repository *ships*,
    not whatever the machine running them happens to have saved, or a
    scorecard's number would describe a prompt nobody else can reproduce
    (`0044` decision 1's terms, `0090` decision 3's layers).
    """
    selection = (
        resolve_rules_selection().effective if effective is None else effective
    )
    return render_generate_st_prompt(rule_pages=render_rule_pages(selection))


def rule_page_stamps(
    effective: Mapping[str, str | None], *, directory: Path | None = None
) -> tuple[str, ...]:
    """The pages `render_rule_pages` would render, as `id@version` stamps.

    `P17-E2`, record `0185`, applying `0184` decision 1: the evaluation
    harness writes these into a scorecard's header (`ScorecardHeader.rule_pages`)
    so a card says which pages the prompt it scored carried. The prompt can
    change under the same template version when a page lands, and the
    stamps are what say so.

    The walk is `render_rule_pages`' own, repeated rather than refactored out
    of it -- `RULE_LANGUAGES` order, a `None` or absent slot skipped, each
    page loaded through `load_rule_set`, a page whose `language` is not its
    slot's refused with the same `TemplateError` -- because the render path
    sits under the untrusted-content declaration (`0031` decision 5) and is
    not edited here. `test_rule_reader.py` holds the two together: the
    stamps' ids appear in the rendered text as `id="..."` in the same order,
    one stamp per opening tag and one tag per stamp. Returns `()` when no
    page is active.
    """
    stamps: list[str] = []
    for language in RULE_LANGUAGES:
        rule_id = effective.get(language)
        if rule_id is None:
            continue
        page = load_rule_set(rule_id, directory=directory)
        if page.language != language:
            raise TemplateError(
                f"rule page {page.id!r} declares language {page.language!r} "
                f"but is selected for {language!r}"
            )
        stamps.append(f"{page.id}@{page.version}")
    return tuple(stamps)


__all__ = [
    "NO_ACTIVE_RULE_PAGE",
    "RULE_PAGE_TAG",
    "generate_st_system_prompt",
    "render_rule_page",
    "render_rule_pages",
    "rule_page_stamps",
]
