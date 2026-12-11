"""The anchor resolver: a quotation in, a span out, and a refusal in between.

Pure. Nothing here opens a file, reads an environment variable or makes a call,
so every rule below is testable with a string and no store -- the same split
`backend/app/requirements/models.py` draws and `backend/app/context/` before it.

**This is the only place coordinates are produced anywhere in this block**, and
the same two functions serve both sides of the measurement: the verifier's
quotations and `PlantedDefect.anchor`. If the resolver is wrong, both move
together and the match rule still means something (`0096` decision 1).

**No line map is involved, and that is not an oversight.** The line map
(`backend/app/parsers/line_map.py`) exists to translate *extracted* Structured
Text coordinates into *container* coordinates. Here the search runs against the
container text directly, so what comes out is already container coordinates --
`BLUEPRINT_V2_5.md` section 5's *"original source-file coordinates"*. That is
what keeps this module pure and `backend/app/parsers/**` untouched.
"""

from collections.abc import Sequence
from dataclasses import dataclass

from backend.app.graph.models import Span


class QuoteResolutionError(Exception):
    """A quotation could not be turned into exactly one span.

    Caught by the adapter's retry loop and fed back to the model, because the
    model is the only thing that can fix it: it re-quotes. Deliberately not a
    `ProviderError` and not a `ValidationError` -- the reply was well formed
    and said something that does not correspond to the code.
    """


class QuoteNotFoundError(QuoteResolutionError):
    """The quoted text does not occur in the produced code at all."""


class QuoteAmbiguousError(QuoteResolutionError):
    """The quoted text occurs more than once, so it locates nothing.

    Carries the count so the retry message can say *"appears 3 times; extend
    it until it is unique"* rather than only that it failed.
    """

    def __init__(self, message: str, *, count: int) -> None:
        super().__init__(message)
        self.count = count


class SpanMismatchError(Exception):
    """The text at a computed span is not the text that was quoted.

    **Not** a `QuoteResolutionError`, and deliberately outside the retry loop:
    this cannot be fixed by re-quoting, because it means the resolver itself
    produced a span that does not address what it found. A hard failure rather
    than a warning (exit criterion E3) -- the emitted `snippet` is re-read from
    the produced bytes at the computed span, so if it ever disagreed with the
    quotation the report would be carrying evidence that points somewhere else.
    """


@dataclass(frozen=True)
class ContainerText:
    """One produced container: its stored path, and the text that was written.

    `text` is the **produced** text -- the rewrapped bytes
    `apply_generated_code` already proved lossless -- decoded and normalised by
    `normalise_source` below. Not the `.st` file, and not the original corpus
    container: `0092` decision 3 turns on that distinction, because a substring
    unique inside a four-line `.st` file can easily occur twice inside the full
    XML container.
    """

    file: str
    text: str


def normalise_source(text: str) -> str:
    """Collapse CRLF and lone CR to LF.

    Applied once, where a container's produced bytes are decoded, and then
    used for **both** the text the model is shown and the text the resolver
    searches -- so the two can never be different strings.

    The corpus is checked out with `-text` and the containers `P13-D`'s
    fixtures produce carry CRLF (measured: 43 CR and 43 LF in
    `FB_AlarmManager.TcPOU`). A model shown CRLF text quotes it back with LF,
    which would make every multi-line quotation fail to resolve for a reason
    that has nothing to do with whether the model read the code correctly.

    This does **not** loosen the check the block rests on. The refusal is
    *"found exactly once"*, and normalising the search domain does not make a
    fabricated quotation resolve -- it only stops a real one failing on a line
    terminator. It also makes the coordinates more nearly what
    `BLUEPRINT_V2_5.md` section 5 asks for: a carriage return is a line
    terminator, not a column of source.
    """
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _line_col(text: str, index: int) -> tuple[int, int]:
    """The 1-based line and 0-based column of `index` in `text`."""
    line = text.count("\n", 0, index) + 1
    column = index - (text.rfind("\n", 0, index) + 1)
    return line, column


def resolve_quote(container_text: str, quote: str) -> Span:
    """Locate `quote` in `container_text` and return the span it occupies.

    Raises:
        ValueError: `quote` is empty. Refused before counting, because an
            empty string occurs at every position and would resolve to an
            ambiguity rather than to the caller mistake it is.
        QuoteNotFoundError: it does not occur.
        QuoteAmbiguousError: it occurs more than once.

    Coordinates, fixed here so nobody has to guess: lines are **1-based** and
    columns **0-based**, which is `Span`'s own field constraint
    (`backend/app/graph/models.py`, `ge=1` and `ge=0`). `end_col` is
    **exclusive**, following the half-open `[start, end)` convention
    `LineMapBlock`'s byte range already states.

    The match is exact and case-sensitive. Neither is negotiable: a
    case-insensitive or find-first resolver would let a claim that points at
    the wrong code resolve anyway, which is the whole failure `0096`
    decision 1 rejected option A2 to avoid.
    """
    if not quote:
        raise ValueError("a quotation must not be empty")

    count = container_text.count(quote)
    if count == 0:
        raise QuoteNotFoundError(
            f"the quoted text does not appear in the code: {quote!r}. Quote "
            "the code exactly as it is written, character for character, "
            "copying from what you were shown."
        )
    if count > 1:
        raise QuoteAmbiguousError(
            f"the quoted text appears {count} times, so it does not identify "
            f"one place: {quote!r}. Extend the quotation with the lines "
            "around it until it appears exactly once.",
            count=count,
        )

    start = container_text.index(quote)
    start_line, start_col = _line_col(container_text, start)
    end_line, end_col = _line_col(container_text, start + len(quote))
    return Span(
        start_line=start_line,
        start_col=start_col,
        end_line=end_line,
        end_col=end_col,
    )


def text_at(container_text: str, span: Span) -> str:
    """The text `span` addresses, re-read from `container_text`.

    The inverse of `resolve_quote`, and the reason it exists is exit criterion
    **E3**: the `snippet` a report carries is re-read here rather than echoed
    from the reply, so a span that does not address what was quoted is a
    detected failure instead of an unnoticed one.

    Raises:
        SpanMismatchError: the span runs past the end of the text, or names a
            column past the end of its line.
    """
    lines = container_text.split("\n")
    if span.start_line > len(lines) or span.end_line > len(lines):
        raise SpanMismatchError(
            f"span lines {span.start_line}-{span.end_line} run past the "
            f"{len(lines)} line(s) of the produced container text"
        )

    if span.start_line == span.end_line:
        line = lines[span.start_line - 1]
        if span.end_col > len(line):
            raise SpanMismatchError(
                f"span end column {span.end_col} runs past the "
                f"{len(line)} character(s) of line {span.end_line}"
            )
        return line[span.start_col : span.end_col]

    first = lines[span.start_line - 1][span.start_col :]
    middle = lines[span.start_line : span.end_line - 1]
    last_line = lines[span.end_line - 1]
    if span.end_col > len(last_line):
        raise SpanMismatchError(
            f"span end column {span.end_col} runs past the "
            f"{len(last_line)} character(s) of line {span.end_line}"
        )
    return "\n".join([first, *middle, last_line[: span.end_col]])


@dataclass(frozen=True)
class LocatedQuote:
    """One quotation, resolved to a file, a span, and the text at that span."""

    file: str
    span: Span

    #: Re-read from the container text at `span`, never echoed from the reply.
    snippet: str


def locate_quote(
    containers: Sequence[ContainerText], quote: str
) -> LocatedQuote:
    """`resolve_quote` across every produced container at once.

    The counting is done over the **whole set**, not per container, because
    *"exactly once"* has to mean once in the code the answer produced. A
    quotation occurring once in each of two containers identifies nothing, and
    a per-container search would happily return the first of them.

    Raises:
        ValueError: `quote` is empty, or `containers` is empty.
        QuoteNotFoundError: it occurs in none of them.
        QuoteAmbiguousError: it occurs more than once in total.
        SpanMismatchError: the computed span does not re-read as the quote.
            Never expected; asserted rather than assumed (exit criterion E3).
    """
    if not containers:
        raise ValueError("no produced container text to search")
    if not quote:
        raise ValueError("a quotation must not be empty")

    total = sum(container.text.count(quote) for container in containers)
    if total == 0:
        raise QuoteNotFoundError(
            f"the quoted text does not appear in any of the "
            f"{len(containers)} produced container(s): {quote!r}. Quote the "
            "code exactly as it is written, character for character, copying "
            "from what you were shown."
        )
    if total > 1:
        raise QuoteAmbiguousError(
            f"the quoted text appears {total} times across the produced "
            f"code, so it does not identify one place: {quote!r}. Extend the "
            "quotation with the lines around it until it appears exactly "
            "once.",
            count=total,
        )

    container = next(item for item in containers if quote in item.text)
    span = resolve_quote(container.text, quote)
    snippet = text_at(container.text, span)
    if snippet != quote:
        raise SpanMismatchError(
            f"the span computed for a quotation in {container.file!r} reads "
            f"back as {snippet!r}, not as the quoted {quote!r}"
        )
    return LocatedQuote(file=container.file, span=span, snippet=snippet)


def spans_overlap(left: Span, right: Span) -> bool:
    """Whether two spans in the same file share at least one character.

    Half-open on both sides, matching `resolve_quote`'s exclusive `end_col`:
    two spans that merely touch -- one ending exactly where the other begins
    -- do **not** overlap.

    This is the match rule's comparison (`0096` decision 8). Overlap rather
    than equality, because a correct verifier will quote a wider or narrower
    region than the ground-truth anchor and both are right; overlap rather
    than same-container, because a claim anywhere in an edited file would
    otherwise let a verifier score by flagging the container instead of the
    defect.
    """
    left_start = (left.start_line, left.start_col)
    left_end = (left.end_line, left.end_col)
    right_start = (right.start_line, right.start_col)
    right_end = (right.end_line, right.end_col)
    return left_start < right_end and right_start < left_end


__all__ = [
    "ContainerText",
    "LocatedQuote",
    "QuoteAmbiguousError",
    "QuoteNotFoundError",
    "QuoteResolutionError",
    "SpanMismatchError",
    "locate_quote",
    "normalise_source",
    "resolve_quote",
    "spans_overlap",
    "text_at",
]
