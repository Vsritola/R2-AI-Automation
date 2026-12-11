"""Identity resolution for graph nodes.

Responsibility: resolve identity across domains via an exact match, then a
normalized match, then an alias-table lookup, plus the named confidence
constants for each resolution tier.

Blueprint anchor: §6.

Wave / deliverable: W5 / S2-8.

Frozen symbols this module must consume, never redefine: the 1.0 / 0.8 / 0.6
confidence constants, and ``fold_identifier``, ``normalized_name``,
``normalize_file_path``, all frozen in ``graph/models.py`` as the single
definition (outline §6 assumption (d)); re-declaring them anywhere is a
defect.

Implemented at W5-F against decision ``0016`` Q9, which is this module's
specification: three rungs tried in order, the first yielding *exactly one*
candidate wins, and a rung yielding two or more stops the reference with
``WARN_REFERENCE_AMBIGUOUS`` rather than guessing.

The three outcomes are a discriminated ``Resolution``, never an overloaded
``None``: ``0016`` treats "no match" (silent -- unresolvable references are
the expected majority of a partial ingest) and "too many matches" (warned)
differently, so a caller must not be able to confuse them.
"""

from __future__ import annotations

import enum
from typing import Protocol, Sequence

from pydantic import BaseModel, ConfigDict, model_validator

from backend.app.graph.models import (
    CONFIDENCE_ALIAS,
    CONFIDENCE_EXACT,
    CONFIDENCE_NORMALIZED,
    Domain,
    GraphNode,
    derive_node_id,
    normalized_name,
)

# Emitted by the *builder* when a rung yields two or more candidates
# (`0016` Q9). Registered in that record, and matching `base.py`'s frozen
# `WARN_CODE_PATTERN` (`^WARN_[A-Z0-9_]+$`). Declared here because this
# module detects the condition; the builder is what reports it.
WARN_REFERENCE_AMBIGUOUS = "WARN_REFERENCE_AMBIGUOUS"


class Rung(enum.IntEnum):
    """The three rungs of §6's identity ladder, in the order they are tried.

    ``IntEnum`` because the ladder is ordered and ``0016`` Q9 forbids
    descending past an ambiguous rung -- comparing rungs is a real
    operation here, not a label lookup.
    """

    EXACT = 1
    NORMALIZED = 2
    ALIAS = 3

    @property
    def confidence(self) -> float:
        """This rung's frozen confidence constant.

        The single mapping from rung to constant. The literals live in
        ``models.py`` and are imported, never re-littered here (outline §6
        assumption (d)); ``0016`` Q9 fixes which rung names which.
        """
        return _RUNG_CONFIDENCE[self]


_RUNG_CONFIDENCE: dict[Rung, float] = {
    Rung.EXACT: CONFIDENCE_EXACT,
    Rung.NORMALIZED: CONFIDENCE_NORMALIZED,
    Rung.ALIAS: CONFIDENCE_ALIAS,
}


class Outcome(enum.StrEnum):
    """Which of ``0016`` Q9's three dispositions a resolution reached."""

    RESOLVED = "resolved"
    AMBIGUOUS = "ambiguous"
    UNRESOLVED = "unresolved"


class Resolution(BaseModel):
    """The result of running one reference down the ladder.

    A discriminated result rather than ``str | None`` (`0016` Q9): "no
    match" is silent and expected, "two or more matches" must be warned, and
    a caller that could confuse them would emit an edge the record forbids.
    The validator makes the illegal combinations unconstructable rather than
    merely undocumented.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    outcome: Outcome

    # Set if and only if `outcome is RESOLVED`.
    node_id: str | None = None

    # The rung that produced the outcome: the winning rung when RESOLVED,
    # the rung that found too many candidates when AMBIGUOUS, and None when
    # UNRESOLVED (no rung produced anything).
    rung: Rung | None = None

    # How many candidates the deciding rung found. 1 when RESOLVED, >= 2
    # when AMBIGUOUS, 0 when UNRESOLVED. `0016` Q9 requires the warning to
    # name "the reference text and the candidate count".
    candidate_count: int = 0

    @model_validator(mode="after")
    def _check_outcome_invariants(self) -> Resolution:
        """Make each outcome's shape the only one it can have."""
        if self.outcome is Outcome.RESOLVED:
            if self.node_id is None or self.rung is None:
                raise ValueError("a resolved outcome carries a node_id and a rung")
            if self.candidate_count != 1:
                raise ValueError(
                    "a resolved outcome has exactly one candidate, "
                    f"not {self.candidate_count}"
                )
        elif self.outcome is Outcome.AMBIGUOUS:
            if self.node_id is not None:
                raise ValueError(
                    "an ambiguous outcome must not name a node_id: `0016` Q9 "
                    "forbids picking the first candidate"
                )
            if self.rung is None:
                raise ValueError("an ambiguous outcome names the rung that was tried")
            if self.candidate_count < 2:
                raise ValueError(
                    "an ambiguous outcome has two or more candidates, "
                    f"not {self.candidate_count}"
                )
        else:
            if self.node_id is not None or self.rung is not None:
                raise ValueError(
                    "an unresolved outcome carries neither a node_id nor a rung"
                )
            if self.candidate_count != 0:
                raise ValueError(
                    f"an unresolved outcome has no candidates, not {self.candidate_count}"
                )
        return self

    @property
    def confidence(self) -> float | None:
        """The winning rung's confidence, or None if nothing resolved.

        `0016` Q9: "confidence is *how the match was made* per the frozen
        ladder, not *how sure we are it is right*" -- so there is no
        confidence to report unless a rung actually won.
        """
        if self.outcome is not Outcome.RESOLVED or self.rung is None:
            return None
        return self.rung.confidence

    @property
    def is_resolved(self) -> bool:
        """Whether the builder may emit an edge for this reference."""
        return self.outcome is Outcome.RESOLVED


def _resolved(node_id: str, rung: Rung) -> Resolution:
    return Resolution(
        outcome=Outcome.RESOLVED, node_id=node_id, rung=rung, candidate_count=1
    )


def _ambiguous(rung: Rung, candidate_count: int) -> Resolution:
    return Resolution(
        outcome=Outcome.AMBIGUOUS, rung=rung, candidate_count=candidate_count
    )


UNRESOLVED = Resolution(outcome=Outcome.UNRESOLVED)


class AliasLookup(Protocol):
    """Rung 3's dependency: exactly `GraphStore.lookup_by_alias`'s shape.

    A structural protocol rather than a `GraphStore` import, for two
    reasons. `0016` Q1 makes the engine a *composer* of the store's frozen
    surface, so depending on the one method actually used states that
    honestly; and it keeps this module importable without a database, so the
    rung-1/rung-2 tests need no `tmp_path` fixture. `GraphStore` satisfies
    it without being told about it.
    """

    def __call__(self, alias: str, domain: Domain) -> str | None:
        ...


def resolve_reference(
    text: str,
    domain: Domain,
    candidates: Sequence[GraphNode],
    alias_lookup: AliasLookup | None = None,
) -> Resolution:
    """Run one reference down §6's identity ladder (`0016` Q9).

    Rungs are tried in order and **the first that yields exactly one
    candidate wins**. A rung yielding two or more stops the reference: the
    result is `AMBIGUOUS`, no edge may be emitted, and the caller reports
    `WARN_REFERENCE_AMBIGUOUS`. Descending past an ambiguous rung is
    forbidden -- a 0.6 alias hit would silently override a genuine 0.8
    ambiguity.

    Args:
        text: The reference as written in source (`attrs` entry `"text"`).
        domain: The domain to resolve within. Case folding is this domain's
            policy, applied by the frozen helpers -- `plc`/`sql`/`hmi` fold,
            `app` does not.
        candidates: The node set to resolve against. The caller chooses the
            scope (`0016` Q4's `C ∪ dependents(C)`); this function never
            queries.
        alias_lookup: Rung 3's lookup, normally `store.lookup_by_alias`.
            Omitted means "do not try rung 3" -- a caller resolving against
            a hand-built node set with no store behind it.

    Returns:
        A `Resolution`. `UNRESOLVED` is silent and expected: `0016` Q10 and
        Q9 both record that unresolvable references (local variables,
        standard-library FB instances, `SUPER^` members outside the ingest
        set) are the *majority* in a partial ingest, and warning on each
        would flood `ingest_warnings` and make criteria 2/6 unfalsifiable.
    """
    for rung in (Rung.EXACT, Rung.NORMALIZED):
        matches = _candidates_for_rung(rung, text, domain, candidates)
        if len(matches) == 1:
            return _resolved(matches[0], rung)
        if len(matches) > 1:
            # Ambiguity stops this reference. No fall-through to rung 3.
            return _ambiguous(rung, len(matches))

    if alias_lookup is not None:
        # Rung 3 cannot be ambiguous: `aliases` is keyed
        # (alias_normalized, domain), so the lookup returns at most one row.
        alias_target = alias_lookup(text, domain)
        if alias_target is not None:
            return _resolved(alias_target, Rung.ALIAS)

    return UNRESOLVED


def _candidates_for_rung(
    rung: Rung, text: str, domain: Domain, candidates: Sequence[GraphNode]
) -> list[str]:
    """The distinct node ids `rung` matches `text` to, within `domain`.

    Ids are de-duplicated because two rows cannot share an id (`nodes.id` is
    the primary key), so the same node appearing twice in `candidates` is a
    caller artifact and must not read as ambiguity.
    """
    if rung is Rung.EXACT:
        return _exact_candidates(text, domain, candidates)
    if rung is Rung.NORMALIZED:
        return _normalized_candidates(text, domain, candidates)
    raise ValueError(f"rung {rung!r} is not resolved against a candidate set")


def _exact_candidates(
    text: str, domain: Domain, candidates: Sequence[GraphNode]
) -> list[str]:
    """Rung 1: `derive_node_id` equality -- the full qualification.

    `0016` Q9 defines this rung as id equality over "(scheme, domain, kind,
    project, file, folded qualified name)". A reference's text is a
    *qualified name*, not an id, and `qualified_name` is not a stored column
    (`nodes` has `name`, and `derive_node_id` folds the dotted member path
    into the id itself), so the id is re-derived per candidate from that
    candidate's own kind/project/file and compared. Re-deriving through the
    frozen helper -- rather than comparing names -- is what makes this rung
    the *full* qualification: two files' identically named members do not
    collide, which is exactly what `derive_node_id`'s docstring promises.

    Rung 1 cannot be ambiguous in practice (`nodes.id` is a primary key);
    the caller still handles a multi-match defensively, because a duplicated
    candidate list is a caller error, not a graph state.
    """
    matched: list[str] = []
    for candidate in candidates:
        if candidate.domain is not domain:
            continue
        derived = derive_node_id(
            kind=candidate.kind,
            domain=candidate.domain,
            project=candidate.project,
            file=candidate.file,
            qualified_name=text,
        )
        if derived == candidate.id and derived not in matched:
            matched.append(derived)
    return matched


def _normalized_candidates(
    text: str, domain: Domain, candidates: Sequence[GraphNode]
) -> list[str]:
    """Rung 2: `normalized_name` equality within the same domain.

    Case- and underscore-insensitive, in every domain, because this form
    only ever backs a 0.8 match (`models.py`'s frozen docstring). `0016` Q9:
    this rung "frequently can" be ambiguous -- `Motor_Speed` and
    `motorspeed` collide by design.

    Matching is against the trailing segment of a dotted reference as well
    as the whole text, because `nodes.name` is the member's own name while a
    reference may be written as a path: `0016` Q10 rule 1 requires
    `SUPER^.Init` to resolve "the trailing member path (`Init`)".
    """
    wanted = {normalized_name(text)}
    if "." in text:
        wanted.add(normalized_name(text.rsplit(".", 1)[-1]))

    matched: list[str] = []
    for candidate in candidates:
        if candidate.domain is not domain:
            continue
        if candidate.name_normalized in wanted and candidate.id not in matched:
            matched.append(candidate.id)
    return matched


def strip_dereference(text: str) -> str:
    """Drop ST pointer-dereference prefixes, keeping the member path.

    `0016` Q10 rule 1: "`SUPER^`/`THIS^` are pointer syntax, not
    identifiers", so `SUPER^.Init` resolves as `Init`. Implemented as a
    general strip of every `...^.` prefix segment rather than a two-name
    special case, because the rule is about the syntax, not those two words.

    Lives here rather than in `builder.py` because it is part of turning
    reference *text* into something the ladder can match, and `0016` Q10
    rule 3 is explicit that the builder adds no folding of its own.
    """
    return text.rsplit("^.", 1)[-1] if "^." in text else text
