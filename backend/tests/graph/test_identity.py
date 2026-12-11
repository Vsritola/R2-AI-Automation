"""Identity resolution (W5-F, S2-8) — the suite proving `0016` Q9.

Named tests cite the `docs/decisions/0016-engine-resolution-contract.md`
question they prove, so a future reader does not have to re-derive which
determination a given assertion protects.

These tests build `GraphNode`s by hand and inject a callable for rung 3
rather than opening a database: the ladder's input contract is a node set
plus a lookup, and `test_store.py` already proves `lookup_by_alias` against
real SQLite. The cross-domain cases (`hmi`, `sql`) are hand-built for the
reason `0016` and the W5-F brief both record — no HMI or SQL parser exists
until W6-A/W6-C, and writing a synthetic one to fake an end-to-end leg is
forbidden.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from backend.app.graph.identity import (
    WARN_REFERENCE_AMBIGUOUS,
    AliasLookup,
    Outcome,
    Resolution,
    Rung,
    resolve_reference,
    strip_dereference,
)
from backend.app.graph.models import (
    CONFIDENCE_ALIAS,
    CONFIDENCE_EXACT,
    CONFIDENCE_NORMALIZED,
    Domain,
    GraphNode,
    NodeKind,
    Span,
    derive_node_id,
    fold_identifier,
)


def node(
    qualified_name: str,
    *,
    name: str | None = None,
    file: str = "plc/default.st",
    project: str = "P",
    kind: NodeKind = NodeKind.POU,
    domain: Domain = Domain.PLC,
) -> GraphNode:
    """A `GraphNode` whose `id` is genuinely derived, not invented.

    Rung 1 is `derive_node_id` equality, so a fixture with a hand-written id
    could never match it. `name` defaults to the qualified name's trailing
    segment, mirroring what `st_parser` stores for a method.
    """
    return GraphNode(
        id=derive_node_id(
            kind=kind,
            domain=domain,
            project=project,
            file=file,
            qualified_name=qualified_name,
        ),
        kind=kind,
        name=name if name is not None else qualified_name.rsplit(".", 1)[-1],
        domain=domain,
        project=project,
        file=file,
        span=Span(start_line=1, start_col=0, end_line=1, end_col=5),
        attrs={},
    )


def alias_table(mapping: dict[tuple[str, Domain], str]) -> AliasLookup:
    """A stand-in for `GraphStore.lookup_by_alias` with the frozen shape.

    Folding is applied exactly as the store applies it (`upsert_alias` keys
    on `fold_identifier(alias, domain)`), so the `app`-domain
    case-sensitivity boundary is preserved rather than assumed away.
    """
    folded = {
        (fold_identifier(alias, domain), domain): node_id
        for (alias, domain), node_id in mapping.items()
    }

    def lookup(alias: str, domain: Domain) -> str | None:
        return folded.get((fold_identifier(alias, domain), domain))

    return lookup


def ambiguous_pair() -> tuple[GraphNode, GraphNode]:
    """`0016` Q9's own collision: `Motor_Speed` vs `motorspeed`.

    The qualified names are dotted member paths while the reference is a
    bare identifier, which is exactly the real shape: `st_parser` puts bare
    reference text in `attrs` and derives node ids from the dotted path
    (`MAIN.FB_Pump.Run`). That is what makes rung 1 miss and rung 2 collide
    -- in a case-folding domain, rung 1 would otherwise catch a case-only
    variant before rung 2 ever ran.
    """
    return (
        node("FB_A.Motor_Speed", name="Motor_Speed", file="plc/a.st"),
        node("FB_B.motorspeed", name="motorspeed", file="plc/b.st"),
    )


# --- Rung 1: exact, 1.0 -----------------------------------------------------


def test_rung_1_exact_match_wins_at_full_confidence() -> None:
    """`0016` Q9 rung 1: `derive_node_id` equality, `CONFIDENCE_EXACT`."""
    target = node("MAIN.FB_Pump.Run", kind=NodeKind.METHOD)
    other = node("MAIN.FB_Valve.Open", kind=NodeKind.METHOD)

    result = resolve_reference("MAIN.FB_Pump.Run", Domain.PLC, [target, other])

    assert result.outcome is Outcome.RESOLVED
    assert result.node_id == target.id
    assert result.rung is Rung.EXACT
    assert result.confidence == CONFIDENCE_EXACT


def test_rung_1_qualification_includes_the_file() -> None:
    """Rung 1 is the *full* qualification, not a name comparison.

    `derive_node_id`'s docstring: two identically named members must not
    collide. The same qualified name in two files derives two different
    ids -- and because rung 1 re-derives per candidate, the same reference
    text matches *both*, which the ladder reports as ambiguity rather than
    silently taking one. `0016` Q9 says rung 1 "cannot be ambiguous" of a
    single `nodes` table (its id is a primary key); a candidate list
    spanning two files is the caller's scope choice, and the honest answer
    to "which `FB_Pump.Run` did you mean" is that it is ambiguous.
    """
    in_a = node("FB_Pump.Run", file="plc/a.st", kind=NodeKind.METHOD)
    in_b = node("FB_Pump.Run", file="plc/b.st", kind=NodeKind.METHOD)
    assert in_a.id != in_b.id

    scoped = resolve_reference("FB_Pump.Run", Domain.PLC, [in_a])
    assert scoped.outcome is Outcome.RESOLVED
    assert scoped.node_id == in_a.id
    assert scoped.rung is Rung.EXACT

    both = resolve_reference("FB_Pump.Run", Domain.PLC, [in_a, in_b])
    assert both.outcome is Outcome.AMBIGUOUS
    assert both.rung is Rung.EXACT
    assert both.candidate_count == 2


def test_rung_1_ignores_candidates_in_another_domain() -> None:
    """The domain is part of the qualification (`0016` Q9, rung 1)."""
    plc_node = node("Tag1", domain=Domain.PLC)
    hmi_node = node("Tag1", domain=Domain.HMI, kind=NodeKind.HMI_TAG)

    result = resolve_reference("Tag1", Domain.HMI, [plc_node, hmi_node])

    assert result.outcome is Outcome.RESOLVED
    assert result.node_id == hmi_node.id


# --- Rung 2: normalized, 0.8 ------------------------------------------------


def test_rung_2_normalized_match_when_exact_misses() -> None:
    """`0016` Q9 rung 2: case- and underscore-insensitive, 0.8.

    `normalized_name` folds case and strips underscores, so `motor_speed`
    matches a node named `MotorSpeed` -- but only after rung 1 has missed.
    """
    target = node("MotorSpeed", name="MotorSpeed")

    result = resolve_reference("motor_speed", Domain.PLC, [target])

    assert result.outcome is Outcome.RESOLVED
    assert result.node_id == target.id
    assert result.rung is Rung.NORMALIZED
    assert result.confidence == CONFIDENCE_NORMALIZED


def test_rung_2_ambiguity_emits_no_edge_and_names_the_count() -> None:
    """`0016` Q9's central ambiguity rule, with the record's own example.

    "`Motor_Speed` and `motorspeed` collide by design." Two or more
    candidates means **no edge**, a `WARN_REFERENCE_AMBIGUOUS` report, and
    no node id -- not the first candidate, not an edge to every candidate,
    and not a lowered confidence.
    """
    first, second = ambiguous_pair()

    result = resolve_reference("MotorSpeed", Domain.PLC, [first, second])

    assert result.outcome is Outcome.AMBIGUOUS
    assert result.node_id is None
    assert result.rung is Rung.NORMALIZED
    assert result.candidate_count == 2
    assert result.confidence is None
    assert not result.is_resolved


def test_rung_2_app_domain_is_case_sensitive_while_plc_folds() -> None:
    """`0016` Q10 rule 3: folding is domain policy, via the frozen helpers.

    `fold_identifier` folds `plc`/`sql`/`hmi` and deliberately does not fold
    `app`. Rung 2 is nonetheless underscore- and case-insensitive in *every*
    domain, because `normalized_name` is documented as "deliberately looser
    than the per-domain identity policy ... because this form only ever
    backs a `CONFIDENCE_NORMALIZED` match". This test pins that distinction
    so a future reader does not "fix" one into the other: the `app` node is
    reachable at rung 2 by normalized form, but its *id* (rung 1) is
    case-sensitive.
    """
    app_node = node("DoWork", name="DoWork", domain=Domain.APP, kind=NodeKind.CLASS)
    plc_node = node("DoWork", name="DoWork", domain=Domain.PLC)

    # Rung 1 in `app`: case-sensitive, so a differently-cased reference
    # cannot derive the same id.
    assert derive_node_id(
        kind=NodeKind.CLASS,
        domain=Domain.APP,
        project="P",
        file="plc/default.st",
        qualified_name="dowork",
    ) != app_node.id
    # Rung 1 in `plc`: folded, so it does.
    assert derive_node_id(
        kind=NodeKind.POU,
        domain=Domain.PLC,
        project="P",
        file="plc/default.st",
        qualified_name="dowork",
    ) == plc_node.id

    app_result = resolve_reference("dowork", Domain.APP, [app_node])
    plc_result = resolve_reference("dowork", Domain.PLC, [plc_node])

    assert app_result.rung is Rung.NORMALIZED
    assert app_result.node_id == app_node.id
    assert plc_result.rung is Rung.EXACT
    assert plc_result.node_id == plc_node.id


def test_rung_2_resolves_a_dotted_reference_by_trailing_member() -> None:
    """`0016` Q10 rule 1: resolve the trailing member of a dotted path."""
    target = node("FB_Base.Init", name="Init", kind=NodeKind.METHOD)

    result = resolve_reference(
        strip_dereference("SUPER^.Init"), Domain.PLC, [target]
    )

    assert result.outcome is Outcome.RESOLVED
    assert result.node_id == target.id


# --- Rung 3: alias, 0.6 -----------------------------------------------------


def test_rung_3_alias_match_when_both_name_rungs_miss() -> None:
    """`0016` Q9 rung 3: `lookup_by_alias`, 0.6.

    The alias text matches no node name at all, so rungs 1 and 2 miss and
    the user-maintained table is what resolves it.
    """
    target = node("FB_Pump", name="FB_Pump")
    lookup = alias_table({("Pump_Station_1", Domain.PLC): target.id})

    result = resolve_reference("Pump_Station_1", Domain.PLC, [target], lookup)

    assert result.outcome is Outcome.RESOLVED
    assert result.node_id == target.id
    assert result.rung is Rung.ALIAS
    assert result.confidence == CONFIDENCE_ALIAS


def test_rung_3_is_not_reached_when_rung_2_is_ambiguous() -> None:
    """`0016` Q9: "Descending after an ambiguous rung is forbidden."

    The brief calls this the forbidden fall-through and requires it proven
    with an alias present that *would* resolve: "a 0.6 alias hit would
    silently override a genuine 0.8 ambiguity."
    """
    first, second = ambiguous_pair()
    # An alias that would resolve cleanly if rung 3 were ever consulted.
    lookup = alias_table({("MotorSpeed", Domain.PLC): first.id})

    result = resolve_reference("MotorSpeed", Domain.PLC, [first, second], lookup)

    assert result.outcome is Outcome.AMBIGUOUS
    assert result.rung is Rung.NORMALIZED
    assert result.node_id is None


def test_rung_3_alias_folding_follows_domain_policy() -> None:
    """Rung 3 inherits the store's per-domain folding.

    `upsert_alias` keys on `fold_identifier(alias, domain)`, so a `plc`
    alias matches case-insensitively while an `app` alias does not -- the
    boundary `test_store.py::test_alias_roundtrip` proves against real
    SQLite, asserted here as the ladder sees it.
    """
    plc_target = node("PlcThing", name="PlcThing")
    app_target = node("AppThing", name="AppThing", domain=Domain.APP)
    lookup = alias_table(
        {
            ("Pump_A", Domain.PLC): plc_target.id,
            ("Thing", Domain.APP): app_target.id,
        }
    )

    assert (
        resolve_reference("pump_a", Domain.PLC, [plc_target], lookup).node_id
        == plc_target.id
    )
    assert (
        resolve_reference("PUMP_A", Domain.PLC, [plc_target], lookup).node_id
        == plc_target.id
    )
    # `app` does not fold: a differently-cased alias must not bind.
    assert (
        resolve_reference("thing", Domain.APP, [app_target], lookup).outcome
        is Outcome.UNRESOLVED
    )


def test_rung_3_is_skipped_when_no_lookup_is_supplied() -> None:
    """No store behind the resolver means rungs 1 and 2 only."""
    target = node("FB_Pump", name="FB_Pump")

    result = resolve_reference("Pump_Station_1", Domain.PLC, [target])

    assert result.outcome is Outcome.UNRESOLVED


# --- Outcomes, constants and the discriminated result -----------------------


def test_unresolved_is_distinct_from_ambiguous() -> None:
    """`0016` Q9: the two non-resolving outcomes are not interchangeable.

    "No match" is silent (the expected majority in a partial ingest); "too
    many matches" is warned. Modelling either as `None` would let a caller
    confuse them, which is why the result is discriminated.
    """
    unresolved = resolve_reference("NoSuchThing", Domain.PLC, [])
    ambiguous = resolve_reference("MotorSpeed", Domain.PLC, list(ambiguous_pair()))

    assert unresolved.outcome is Outcome.UNRESOLVED
    assert ambiguous.outcome is Outcome.AMBIGUOUS
    assert unresolved.outcome is not ambiguous.outcome
    assert unresolved.rung is None
    assert unresolved.candidate_count == 0
    assert not unresolved.is_resolved and not ambiguous.is_resolved


def test_empty_candidate_set_resolves_to_nothing() -> None:
    """An empty scope is unresolved, never an error."""
    assert resolve_reference("Anything", Domain.PLC, []).outcome is Outcome.UNRESOLVED


def test_rung_confidences_are_the_frozen_constants() -> None:
    """Outline §6 assumption (d): the 1.0/0.8/0.6 literals live in `models.py`.

    Asserted by identity against the imported constants, so a re-littered
    literal in `identity.py` would have to disagree with `models.py` to pass
    -- which it cannot.
    """
    assert Rung.EXACT.confidence == CONFIDENCE_EXACT
    assert Rung.NORMALIZED.confidence == CONFIDENCE_NORMALIZED
    assert Rung.ALIAS.confidence == CONFIDENCE_ALIAS
    assert Rung.EXACT < Rung.NORMALIZED < Rung.ALIAS


def test_identity_module_does_not_re_literal_the_constants() -> None:
    """The §6 assumption (d) defect, checked against the source text.

    The stub docstring says re-declaring the constants "anywhere is a
    defect". A grep is the only assertion that catches a *re-declaration*
    rather than a disagreement, since a wrong literal that happens to equal
    the frozen value would pass every behavioural test.
    """
    from pathlib import Path

    from backend.app.graph import identity

    source = Path(identity.__file__).read_text(encoding="utf-8")
    body = "\n".join(
        line for line in source.splitlines() if not line.lstrip().startswith("#")
    )
    for literal in ("1.0", "0.8", "0.6"):
        assert f"= {literal}" not in body, (
            f"identity.py re-literals {literal}; import the constant from "
            "models.py instead (outline §6 assumption (d))"
        )


def test_warning_code_matches_the_frozen_pattern() -> None:
    """`0016` Q9 registers `WARN_REFERENCE_AMBIGUOUS`; `base.py` binds its shape."""
    import re

    from backend.app.parsers.base import WARN_CODE_PATTERN

    assert re.match(WARN_CODE_PATTERN, WARN_REFERENCE_AMBIGUOUS)


def test_resolution_rejects_an_ambiguous_outcome_naming_a_node() -> None:
    """`0016` Q9 forbids picking a candidate; the model makes it unconstructable."""
    with pytest.raises(ValidationError):
        Resolution(
            outcome=Outcome.AMBIGUOUS,
            node_id="plc:pou:whatever",
            rung=Rung.NORMALIZED,
            candidate_count=2,
        )


def test_resolution_rejects_a_resolved_outcome_without_a_node() -> None:
    """A resolved outcome the builder could not act on is not a valid result."""
    with pytest.raises(ValidationError):
        Resolution(outcome=Outcome.RESOLVED, rung=Rung.EXACT, candidate_count=1)


def test_resolution_rejects_an_ambiguous_outcome_with_one_candidate() -> None:
    """Ambiguity means two or more, by definition."""
    with pytest.raises(ValidationError):
        Resolution(
            outcome=Outcome.AMBIGUOUS, rung=Rung.NORMALIZED, candidate_count=1
        )


def test_resolution_is_frozen() -> None:
    """A resolution is a decision already made; mutating one rewrites history."""
    result = resolve_reference("FB_Pump", Domain.PLC, [node("FB_Pump")])
    with pytest.raises(ValidationError):
        result.node_id = "something-else"  # type: ignore[misc]
