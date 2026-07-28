from __future__ import annotations

from dataclasses import replace

import pytest

from src.research.analysis.candidate_mask_equivalence_builder import (
    CandidateMaskEquivalenceBuilder,
)
from src.research.analysis.candidate_mask_equivalence_domain import (
    CandidateMaskEquivalenceEdge,
    CandidateMaskEquivalenceRelationship,
    CandidateScientificUniverseIdentity,
)


def _sha(character: str) -> str:
    return f"sha256:{character * 64}"


def _candidate(name: str) -> str:
    return f"session={name}"


def _universe(character: str = "1") -> CandidateScientificUniverseIdentity:
    return CandidateScientificUniverseIdentity(
        universe_identity_sha256=_sha(character),
        observation_partitions=((2024, _sha("2")),),
        boundary_identity_sha256=_sha("3"),
        feature_contract_identity_sha256=_sha("4"),
        candidate_contract_identity_sha256=_sha("5"),
        source_run_ids=(_sha("6"),),
    )


def _edge(
    candidate_a: str,
    candidate_b: str,
    *,
    identity: str,
    universe: CandidateScientificUniverseIdentity | None = None,
) -> CandidateMaskEquivalenceEdge:
    return CandidateMaskEquivalenceEdge(
        edge_identity_sha256=_sha(identity),
        candidate_a=candidate_a,
        candidate_b=candidate_b,
        scientific_universe_identity_sha256=(
            universe or _universe()
        ).universe_identity_sha256,
        annual_mask_identities=((2024, _sha(identity)),),
        evidence_run_id=_sha("9"),
        evidence_complete=True,
    )


def _relationship(
    edge: CandidateMaskEquivalenceEdge,
    *,
    identity: str,
    candidate_a: str | None = None,
    candidate_b: str | None = None,
    explanation: str = "Empirical implication",
) -> CandidateMaskEquivalenceRelationship:
    return CandidateMaskEquivalenceRelationship(
        relationship_identity_sha256=_sha(identity),
        edge_identity_sha256=edge.edge_identity_sha256,
        candidate_a=candidate_a or edge.candidate_a,
        candidate_b=candidate_b or edge.candidate_b,
        explanation=explanation,
        implication_direction="not_applicable",
        evidence_run_ids=(edge.evidence_run_id,),
    )


def _build(
    candidates: tuple[str, ...],
    edges: tuple[CandidateMaskEquivalenceEdge, ...] = (),
    relationships: tuple[
        CandidateMaskEquivalenceRelationship, ...
    ] = (),
    universe: CandidateScientificUniverseIdentity | None = None,
):
    return CandidateMaskEquivalenceBuilder().build(
        candidate_population=candidates,
        scientific_universe=universe or _universe(),
        verified_edges=edges,
        relationships=relationships,
    )


def test_build_preserves_all_singletons_without_edges() -> None:
    candidates = (_candidate("C"), _candidate("A"), _candidate("B"))

    groups = _build(candidates)

    assert tuple(group.member_candidates for group in groups) == (
        (_candidate("A"),),
        (_candidate("B"),),
        (_candidate("C"),),
    )
    assert all(not group.relationship_edge_identities for group in groups)


def test_build_groups_verified_pair_and_preserves_isolate() -> None:
    a, b, c = (_candidate(name) for name in ("A", "B", "C"))
    edge = _edge(a, b, identity="a")

    groups = _build((a, b, c), (edge,), (_relationship(edge, identity="b"),))

    assert tuple(group.member_candidates for group in groups) == (
        (a, b),
        (c,),
    )
    assert groups[0].relationship_edge_identities == (
        edge.edge_identity_sha256,
    )


@pytest.mark.parametrize(
    "pairs",
    [
        (("A", "B", "a"), ("B", "C", "b")),
        (("A", "B", "a"), ("B", "C", "b"), ("A", "C", "c")),
    ],
)
def test_build_applies_transitive_connectivity(
    pairs: tuple[tuple[str, str, str], ...],
) -> None:
    candidates = tuple(_candidate(name) for name in ("A", "B", "C"))
    edges = tuple(
        _edge(_candidate(a), _candidate(b), identity=identity)
        for a, b, identity in pairs
    )
    relationships = tuple(
        _relationship(edge, identity=str(index + 1))
        for index, edge in enumerate(edges)
    )

    groups = _build(candidates, edges, relationships)

    assert len(groups) == 1
    assert groups[0].member_candidates == candidates
    assert groups[0].relationship_edge_identities == tuple(
        sorted(edge.edge_identity_sha256 for edge in edges)
    )


def test_build_keeps_disconnected_components_separate() -> None:
    candidates = tuple(_candidate(name) for name in ("A", "B", "C", "D"))
    edge_ab = _edge(candidates[0], candidates[1], identity="a")
    edge_cd = _edge(candidates[2], candidates[3], identity="b")

    groups = _build(candidates, (edge_cd, edge_ab))

    assert tuple(group.member_candidates for group in groups) == (
        candidates[:2],
        candidates[2:],
    )


def test_build_is_input_order_independent_with_stable_identities() -> None:
    a, b, c = (_candidate(name) for name in ("A", "B", "C"))
    edge_ab = _edge(a, b, identity="a")
    edge_bc = _edge(b, c, identity="b")
    relationship_ab = _relationship(edge_ab, identity="c")
    relationship_bc = _relationship(edge_bc, identity="d")

    forward = _build(
        (a, b, c),
        (edge_ab, edge_bc),
        (relationship_ab, relationship_bc),
    )
    reverse = _build(
        (c, b, a),
        (edge_bc, edge_ab),
        (relationship_bc, relationship_ab),
    )

    assert forward == reverse
    assert not hasattr(forward[0], "representative")


@pytest.mark.parametrize(
    ("candidates", "message"),
    [
        ((_candidate("A"), _candidate("A")), "duplicate candidate"),
        (("not-canonical",), "canonical candidate"),
    ],
)
def test_build_rejects_invalid_population(
    candidates: tuple[str, ...],
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        _build(candidates)


def test_build_rejects_edge_endpoint_outside_population() -> None:
    a, b = _candidate("A"), _candidate("B")
    edge = _edge(a, b, identity="a")

    with pytest.raises(ValueError, match="outside candidate population"):
        _build((a,), (edge,))


def test_build_rejects_duplicate_unordered_edge() -> None:
    a, b = _candidate("A"), _candidate("B")
    edge = _edge(a, b, identity="a")

    with pytest.raises(ValueError, match="duplicate verified edge"):
        _build((a, b), (edge, replace(edge, edge_identity_sha256=_sha("b"))))


def test_build_rejects_edge_from_different_universe() -> None:
    a, b = _candidate("A"), _candidate("B")
    edge = _edge(a, b, identity="a", universe=_universe("7"))

    with pytest.raises(ValueError, match="scientific universe"):
        _build((a, b), (edge,))


def test_build_rejects_incomplete_edge_evidence() -> None:
    a, b = _candidate("A"), _candidate("B")
    edge = _edge(a, b, identity="a")
    object.__setattr__(edge, "evidence_complete", False)

    with pytest.raises(ValueError, match="complete evidence"):
        _build((a, b), (edge,))


def test_build_rejects_orphan_relationship() -> None:
    a, b = _candidate("A"), _candidate("B")
    edge = _edge(a, b, identity="a")
    relationship = _relationship(edge, identity="b")

    with pytest.raises(ValueError, match="orphan relationship"):
        _build((a, b), relationships=(relationship,))


def test_relationship_cannot_create_connectivity_without_edge() -> None:
    a, b = _candidate("A"), _candidate("B")
    edge = _edge(a, b, identity="a")

    with pytest.raises(ValueError, match="orphan relationship"):
        _build((a, b), relationships=(_relationship(edge, identity="b"),))


def test_build_rejects_relationship_endpoint_mismatch() -> None:
    a, b, c = (_candidate(name) for name in ("A", "B", "C"))
    edge = _edge(a, b, identity="a")
    relationship = _relationship(
        edge,
        identity="b",
        candidate_a=a,
        candidate_b=c,
    )

    with pytest.raises(ValueError, match="endpoints do not match"):
        _build((a, b, c), (edge,), (relationship,))


def test_build_accepts_multiple_descriptive_relationships_for_edge() -> None:
    a, b = _candidate("A"), _candidate("B")
    edge = _edge(a, b, identity="a")
    empirical = _relationship(edge, identity="b")
    contextual = _relationship(
        edge,
        identity="c",
        explanation="Contextual non-binding",
    )

    forward = _build(
        (a, b),
        (edge,),
        (empirical, contextual),
    )
    reverse = _build(
        (b, a),
        (edge,),
        (contextual, empirical),
    )

    assert forward == reverse
    assert forward[0].member_candidates == (a, b)
    assert forward[0].relationship_edge_identities == (
        edge.edge_identity_sha256,
    )


def test_build_rejects_duplicate_relationship_identity() -> None:
    a, b = _candidate("A"), _candidate("B")
    edge = _edge(a, b, identity="a")
    relationship = _relationship(edge, identity="b")

    with pytest.raises(ValueError, match="duplicate relationship identity"):
        _build(
            (a, b),
            (edge,),
            (relationship, relationship),
        )
