"""Block `P2-C`: the prompt template, the answer shape, and the bounded retry.

Decision `0031` determines everything in this module. Three things live here
and nothing else does:

- **`PromptTemplate`** - a template read from a file under `backend/prompts`,
  carrying an `id` and a `version` in front matter.
  `BLUEPRINT_V2_4.md:116` is categorical that agent prompts are template files
  and are *never* inlined in code, so no prompt text appears in this file.
- **`GeneratedCode` / `CodeEdit`** - the shape a model's answer must arrive in
  (`0031` decision 1). Each edit maps one-to-one onto the serializer's
  `EditKey = tuple[str, BlockKind]`, so `P2-E` infers nothing.
- **`generate_structured`** - instruct, validate, and retry with the validation
  error fed back (`BLUEPRINT_V2_4.md:112`).

**Three retry mechanisms exist in this design and this module owns exactly
one** (`0031` decision 7). The loop here counts calls to
`LLMProvider.complete`, is bounded at `STRUCTURED_MAX_ATTEMPTS`, and knows
nothing about the transport retry underneath it (`provider.py:253-284`).
Nesting the two budgets multiplicatively would send six requests to a paid
endpoint for one engineer prompt. The third mechanism, context-length
shrink-and-retry (`BLUEPRINT_V2_4.md:106`, `:115`), is not built and is owned
by no block.

When this module landed nothing here was imported by a route. `/generate`
wiring arrived at `P2-D` -- which also owns feeding a rendered prompt into
`build_preview(instructions=...)` -- and today `routes/generate.py`,
`routes/context.py`, `routes/requirements.py` and `routes/verify.py` all
import from here. This paragraph claimed the opposite in the present tense
until `P15R-L` (P15D-10).
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from backend.app.llm.provider import LLMProvider
from backend.app.parsers.line_map import BlockKind

#: `backend/prompts`, the blueprint's designated home for agent prompt
#: templates (section 13 repository layout, and `BLUEPRINT_V2_4.md:116`).
PROMPTS_DIR: Final[Path] = Path(__file__).resolve().parents[2] / "prompts"

#: The one template this block ships. `BLUEPRINT_V2_4.md:116` also requires
#: that any change to it pass the evaluation harness before release; that
#: harness does not exist in the v1.0 slice, which is why the template carries
#: a version at all (`0031` decision 6).
GENERATE_ST_TEMPLATE_ID: Final = "generate_st"

#: The envelope version this release emits and accepts (`0031` decision 1).
#: The growth point: a later release adds fields, bumps this, and keeps
#: accepting the versions below.
GENERATED_CODE_SCHEMA_VERSION: Final = 1
SUPPORTED_SCHEMA_VERSIONS: Final[frozenset[int]] = frozenset({1})

#: `BLUEPRINT_V2_4.md:112` specifies "bounded auto-retry (default 2
#: attempts)". Two *retries* on top of the initial call is three calls, and
#: three is the number this constant names so no reader has to guess which of
#: the two the blueprint meant.
STRUCTURED_MAX_ATTEMPTS: Final = 3

#: Placeholders are `%%NAME%%`. `str.format` and `string.Template` were both
#: rejected on contact with real Structured Text: ST attribute pragmas use
#: braces (`{attribute 'x'}`) and ST string literals use `$` escapes (`$N`,
#: `$R`, `$'`), so ordinary source corrupts either syntax (`0031`
#: Consequences).
_PLACEHOLDER = re.compile(r"%%([A-Z][A-Z0-9_]*)%%")

#: A bare template id. `load_template` is called with module constants, never
#: with anything a user supplied; this refuses a separator outright rather
#: than establishing a path-containment policy, which is not this block's to
#: write (`run-block` section 5).
_TEMPLATE_ID = re.compile(r"^[a-z][a-z0-9_]*$")

_FRONT_MATTER_FENCE = "---"

_FENCED_BLOCK = re.compile(r"```[A-Za-z0-9_+-]*[ \t]*\r?\n(.*?)```", re.DOTALL)


class TemplateError(Exception):
    """A prompt template is missing, malformed, or rendered with wrong keys."""


class StructuredOutputError(Exception):
    """The model never answered in the required shape.

    Deliberately **not** a `ProviderError`: a model that answers three times
    in the wrong shape is not a provider failure, and `P2-D` maps the two to
    different error envelopes (`0031` decision 7).

    Carries the last validation message and the attempt count. It does not
    carry the raw reply: `BLUEPRINT_V2_4.md:112` requires that unparsed text
    is never passed downstream, and an error envelope is downstream.
    """

    def __init__(self, message: str, *, attempts: int, last_error: str) -> None:
        super().__init__(message)
        self.attempts = attempts
        self.last_error = last_error


@dataclass(frozen=True)
class PromptTemplate:
    """One prompt template file: its identity, its version, and its body."""

    id: str
    version: int
    body: str

    def render(self, **values: str) -> str:
        """Substitute every `%%NAME%%` placeholder, in a single pass.

        Substitution is single-pass and the replacement is inserted
        literally, so a value that itself contains `%%NAME%%` - or a
        backslash, or a `$` - is never rescanned or re-expanded.

        Raises:
            TemplateError: a placeholder was left unfilled, or a value was
                supplied for a placeholder the template does not have.
        """
        required = {match.group(1) for match in _PLACEHOLDER.finditer(self.body)}
        supplied = set(values)
        missing = sorted(required - supplied)
        unexpected = sorted(supplied - required)
        if missing or unexpected:
            raise TemplateError(
                f"template {self.id!r} render mismatch: "
                f"missing {missing}, unexpected {unexpected}"
            )
        return _PLACEHOLDER.sub(lambda match: values[match.group(1)], self.body)


def parse_front_matter(
    text: str, *, source: str = "<string>"
) -> tuple[dict[str, str], str]:
    """Split a file into its front-matter fields and its body.

    The front matter is a `---` fenced block of `key: value` lines, read with
    a line scanner rather than a YAML parser: `0031` decision 4 declines to
    add a dependency for a validator, and the same reasoning applies to
    adding one for a handful of keys. Blank lines inside the fence are
    skipped; a later duplicate key overwrites an earlier one; every field is
    kept, and what a caller reads from the dict is the caller's own rule.

    Factored out of `parse_template` at `P17-B` (record `0178`) so that a
    rule page under `backend/prompts/rules/` -- whose header carries three
    fields a template's does not -- is scanned by the one scanner the seven
    templates already use, rather than by a copy of it. `parse_template`
    is a caller of this function and behaves exactly as it did before.

    Raises:
        TemplateError: no front matter, an unterminated fence, or a line
            inside the fence that is not `key: value`.
    """
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if not lines or lines[0].strip() != _FRONT_MATTER_FENCE:
        raise TemplateError(
            f"{source}: expected a '{_FRONT_MATTER_FENCE}' front-matter fence "
            "on the first line"
        )

    fields: dict[str, str] = {}
    end_index: int | None = None
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == _FRONT_MATTER_FENCE:
            end_index = index
            break
        if not line.strip():
            continue
        key, separator, value = line.partition(":")
        if not separator:
            raise TemplateError(
                f"{source}: front-matter line {index + 1} is not 'key: value'"
            )
        fields[key.strip()] = value.strip()
    if end_index is None:
        raise TemplateError(f"{source}: front matter is never closed")

    body = "\n".join(lines[end_index + 1 :]).lstrip("\n")
    return fields, body


def parse_template(text: str, *, source: str = "<string>") -> PromptTemplate:
    """Parse front matter plus body into a `PromptTemplate`.

    The scanning is `parse_front_matter`'s; this function reads exactly two
    of the fields it returns -- `id` and `version` -- and ignores the rest,
    which is what keeps a template's header permissive: a key this function
    does not know is dropped, never refused.

    Raises:
        TemplateError: no front matter, an unterminated fence, a missing or
            empty `id`, or a `version` that is not a positive integer.
    """
    fields, body = parse_front_matter(text, source=source)

    template_id = fields.get("id", "")
    if not template_id:
        raise TemplateError(f"{source}: front matter has no non-empty 'id'")

    raw_version = fields.get("version", "")
    if not raw_version.isdigit() or int(raw_version) < 1:
        raise TemplateError(
            f"{source}: front-matter 'version' must be a positive integer, "
            f"got {raw_version!r}"
        )

    if not body.strip():
        raise TemplateError(f"{source}: template body is empty")
    return PromptTemplate(id=template_id, version=int(raw_version), body=body)


def load_template(template_id: str, *, directory: Path | None = None) -> PromptTemplate:
    """Read `<directory>/<template_id>.md` and parse it.

    Raises:
        TemplateError: the id is not a bare name, the file does not exist, or
            the file does not parse. A mismatch between the requested id and
            the id in the file's own front matter is also refused: a template
            that does not know its own name cannot be scored by a later
            evaluation harness (`0031` decision 6).
    """
    if not _TEMPLATE_ID.match(template_id):
        raise TemplateError(
            f"{template_id!r} is not a bare template id (lowercase letters, "
            "digits and underscores only)"
        )
    base = PROMPTS_DIR if directory is None else directory
    path = base / f"{template_id}.md"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise TemplateError(f"prompt template {path} could not be read: {exc}") from exc

    template = parse_template(text, source=str(path))
    if template.id != template_id:
        raise TemplateError(
            f"{path}: front matter declares id {template.id!r}, but the file "
            f"is named {template_id!r}"
        )
    return template


def render_generate_st_prompt(*, rule_pages: str) -> str:
    """The Code Generation agent's system prompt, rendered from disk.

    This string is the whole stable prefix of every generation request:
    `P2-D` passes it as `instructions`, `sources.py:302-306` puts it in the
    `agent_instructions` section, and `budget.py:93` makes that section the
    entire prefix. It therefore carries **no volatile content** - no
    timestamp, no run id, no counts - or prefix caching breaks for the whole
    product (`BLUEPRINT_V2_4.md:101`, `0031` Consequences). That statement
    is true of the rendered string **for a given selection**: the pages
    below change only when `/config/rules` changes, never within a run.

    `rule_pages` is the template's one placeholder, rendered by
    `rule_reader.render_rule_pages` from the active page per language
    (`P17-S`, `0183`). It is **keyword-only and has no default**: this
    function is the primitive, and a caller that has not decided which
    selection it means must fail at the type checker rather than quietly
    send the prompt with no pages in it. Product code calls
    `rule_reader.generate_st_system_prompt` instead, which decides that
    question; the prose that frames the pages lives in the template and
    never here (`BLUEPRINT_V2_5.md` section 11).
    """
    return load_template(GENERATE_ST_TEMPLATE_ID).render(RULE_PAGES=rule_pages)


class CodeEdit(BaseModel):
    """One block-scoped replacement, addressed exactly as the serializer is.

    `member_path` and `block_kind` are the two components of the serializer's
    `EditKey`; `code` replaces that whole block.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    member_path: str = Field(min_length=1)
    block_kind: BlockKind
    code: str = Field(min_length=1)
    rationale: str = Field(min_length=1)

    @field_validator("member_path", "rationale")
    @classmethod
    def _not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("must not be blank")
        return stripped

    # `0031` decision 2: checked here, as the answer arrives, so a bad reply
    # is caught while a bounded retry remains. These three are unsafe
    # whatever container the block came from. The serializer's bare `<` / `&`
    # rule is deliberately NOT checked - it applies only to a non-CDATA block
    # (`serializer_twincat.py:209-215`), `cdata_wrapped` is not knowable here,
    # and both characters are legitimate Structured Text.
    @field_validator("code")
    @classmethod
    def _writable_back_into_the_container(cls, value: str) -> str:
        if not value.isascii():
            offender = next(index for index, c in enumerate(value) if not c.isascii())
            raise ValueError(
                f"code must be pure ASCII, but {value[offender]!r} "
                f"(U+{ord(value[offender]):04X}) appears at position "
                f"{offender}; the original file's character encoding cannot "
                "be recovered when the edit is written back"
            )
        nul = value.find("\x00")
        if nul != -1:
            raise ValueError(
                f"code must not contain a NUL character (position {nul}); it "
                "is not legal XML character data"
            )
        terminator = value.find("]]>")
        if terminator != -1:
            raise ValueError(
                f"code must not contain the sequence ']]>' (position "
                f"{terminator}); it would terminate early the container "
                "section this block is stored in"
            )
        return value


class GeneratedCode(BaseModel):
    """One complete answer from the Code Generation agent (`0031` decision 1).

    Unknown keys are rejected rather than ignored: a validator that silently
    drops a field the model thought it was sending is how a reply that looks
    correct produces a wrong edit. `alternatives` is a reserved top-level key
    for a future version and is not accepted at version 1.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: int
    summary: str = Field(min_length=1)
    edits: tuple[CodeEdit, ...] = Field(min_length=1)
    warnings: tuple[str, ...] = ()

    @field_validator("schema_version")
    @classmethod
    def _known_version(cls, value: int) -> int:
        if value not in SUPPORTED_SCHEMA_VERSIONS:
            raise ValueError(
                f"schema_version must be one of "
                f"{sorted(SUPPORTED_SCHEMA_VERSIONS)}, got {value}"
            )
        return value

    @field_validator("summary")
    @classmethod
    def _summary_not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("must not be blank")
        return stripped


def _json_candidates(reply: str) -> Iterator[str]:
    """Every substring of a reply that might be the JSON object, best first."""
    stripped = reply.strip()
    if stripped:
        yield stripped
    for match in _FENCED_BLOCK.finditer(reply):
        candidate = match.group(1).strip()
        if candidate:
            yield candidate
    start = reply.find("{")
    end = reply.rfind("}")
    if start != -1 and end > start:
        yield reply[start : end + 1]


def extract_json_object(reply: str) -> dict[str, object]:
    """Dig the single JSON object out of a model reply.

    Accepts the object alone, the object inside a Markdown code fence (models
    do this constantly whatever they are told), and the object surrounded by
    prose.

    Raises:
        ValueError: no candidate parsed as a JSON *object*. The message is
            written to be fed back to the model, because that is where it goes.
    """
    first_error: str | None = None
    for candidate in _json_candidates(reply):
        try:
            parsed: object = json.loads(candidate)
        except ValueError as exc:
            if first_error is None:
                first_error = str(exc)
            continue
        if isinstance(parsed, dict):
            return parsed
        if first_error is None:
            first_error = (
                f"the reply parsed as {type(parsed).__name__}, not as a JSON object"
            )
    if first_error is not None:
        raise ValueError(
            f"no JSON object could be read from the reply: {first_error}. "
            "Return one JSON object and nothing else."
        )
    raise ValueError(
        "the reply contains no JSON at all. Return one JSON object and "
        "nothing else."
    )


def parse_generated_code(reply: str) -> GeneratedCode:
    """Extract and validate one answer.

    Raises:
        ValueError: the reply carried no JSON object.
        ValidationError: it carried one, of the wrong shape.
    """
    return GeneratedCode.model_validate(extract_json_object(reply))


def format_validation_error(error: Exception) -> str:
    """Render a validation failure as the text fed back to the model.

    `BLUEPRINT_V2_4.md:112` requires the validation error itself be fed back,
    so this is deliberately the model's problem statement and not a log line:
    one `field: message` per line, no traceback, no object dump.
    """
    if isinstance(error, ValidationError):
        return "\n".join(
            f"{'.'.join(str(part) for part in item['loc']) or '<root>'}: "
            f"{item['msg']}"
            for item in error.errors()
        )
    return str(error)


def build_retry_prompt(original_prompt: str, validation_error: str) -> str:
    """The prompt for a retry, carrying the previous failure verbatim.

    Built from the **original** prompt every time, never from the previous
    retry prompt, so three attempts do not nest two failure reports inside
    each other.
    """
    return (
        f"{original_prompt}\n\n"
        "Your previous reply was rejected because it did not match the "
        "required shape. The validation error was:\n\n"
        f"{validation_error}\n\n"
        "Correct exactly that and reply again with one JSON object and "
        "nothing else. Do not apologise and do not explain outside the "
        "object."
    )


async def generate_structured(
    provider: LLMProvider,
    prompt: str,
    *,
    system: str,
    max_attempts: int = STRUCTURED_MAX_ATTEMPTS,
) -> GeneratedCode:
    """Ask, validate, and retry with the validation error fed back.

    Calls `provider.complete` at most `max_attempts` times - one initial call
    plus the bounded retries of `BLUEPRINT_V2_4.md:112`. This budget is
    **not** nested inside the provider's own transport retry and never
    multiplies with it (`0031` decision 7).

    A `ProviderError` is not caught: an endpoint that is down is a different
    failure from a model that answers badly, and `P2-D` maps them separately.

    Raises:
        ValueError: `max_attempts` is below 1.
        StructuredOutputError: every attempt failed validation. No object is
            returned and no unparsed text is carried out.
    """
    if max_attempts < 1:
        raise ValueError(f"max_attempts must be at least 1, got {max_attempts}")

    attempt_prompt = prompt
    last_error = ""
    for _ in range(max_attempts):
        reply = await provider.complete(attempt_prompt, system=system)
        try:
            return parse_generated_code(reply)
        except (ValidationError, ValueError) as exc:
            last_error = format_validation_error(exc)
            attempt_prompt = build_retry_prompt(prompt, last_error)

    raise StructuredOutputError(
        f"the model did not return a valid answer in {max_attempts} attempts; "
        f"last validation error: {last_error}",
        attempts=max_attempts,
        last_error=last_error,
    )


__all__ = [
    "GENERATED_CODE_SCHEMA_VERSION",
    "GENERATE_ST_TEMPLATE_ID",
    "PROMPTS_DIR",
    "STRUCTURED_MAX_ATTEMPTS",
    "SUPPORTED_SCHEMA_VERSIONS",
    "CodeEdit",
    "GeneratedCode",
    "PromptTemplate",
    "StructuredOutputError",
    "TemplateError",
    "build_retry_prompt",
    "extract_json_object",
    "format_validation_error",
    "generate_structured",
    "load_template",
    "parse_generated_code",
    "parse_template",
    "render_generate_st_prompt",
]
