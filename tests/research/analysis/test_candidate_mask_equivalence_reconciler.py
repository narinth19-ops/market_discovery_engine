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
from src.research.analysis.candidate_mask_equivalence_policy import (
    CandidateMaskEquivalencePolicy,
)
from src.research.analysis.candidate_mask_equivalence_reconciler import (
    CandidateMaskEquivalenceReconciler,
)
from src.research.provenance.canonical import compute_research_run_id


def _sha(character: str) -> str:
    return f"sha256:{character * 64}"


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
    identity: str = "7",
) -> CandidateMaskEquivalenceEdge:
    return CandidateMaskEquivalenceEdge(
        edge_identity_sha256=_sha(identity),
        candidate_a=candidate_a,
        candidate_b=candidate_b,
        scientific_universe_identity_sha256=(
            _universe().universe_identity_sha256
        ),
        annual_mask_identities=((2024, _sha("8")),),
        evidence_run_id=_sha("9"),
        evidence_complete=True,
    )


def _relationship(
    edge: CandidateMaskEquivalenceEdge,
) -> CandidateMaskEquivalenceRelationship:
    return CandidateMaskEquivalenceRelationship(
        relationship_identity_sha256=_sha("a"),
        edge_identity_sha256=edge.edge_identity_sha256,
        candidate_a=edge.candidate_a,
        candidate_b=edge.candidate_b,
        explanation="Empirical implication",
        implication_direction="not_applicable",
        evidence_run_ids=(edge.evidence_run_id,),
    )


def _package(
    candidates: tuple[str, ...] = (
        "session=London",
        "session=London__weekday=Monday",
        "weekday=Tuesday",
    ),
):
    edge = _edge(candidates[0], candidates[1])
    relationship = _relationship(edge)
    groups = CandidateMaskEquivalenceBuilder().build(
        candidate_population=candidates,
        scientific_universe=_universe(),
        verified_edges=(edge,),
        relationships=(relationship,),
    )
    assignments = CandidateMaskEquivalencePolicy().assign(groups)
    return candidates, groups, assignments, (edge,), (relationship,)


def _reconcile(
    *,
    candidates=None,
    universe=None,
    groups=None,
    assignments=None,
    edges=None,
    relationships=None,
):
    package = _package()
    return CandidateMaskEquivalenceReconciler().reconcile(
        candidate_population=candidates or package[0],
        scientific_universe=universe or _universe(),
        groups=groups or package[1],
        representative_assignments=assignments or package[2],
        verified_edges=edges if edges is not None else package[3],
        relationships=(
            relationships if relationships is not None else package[4]
        ),
    )


def test_reconciles_complete_equivalence_package() -> None:
    result = _reconcile()

    assert result.reconciled is True
    assert result.expected_candidate_count == 3
    assert result.observed_candidate_count == 3
    assert result.group_count == 2
    assert result.representative_count == 2
    assert result.verified_edge_count == result.grouped_edge_count == 1
    assert result.relationship_count == result.covered_relationship_count == 1


def test_reconciles_singleton_only_population() -> None:
    candidates = ("session=London", "weekday=Monday")
    groups = CandidateMaskEquivalenceBuilder().build(
        candidate_population=candidates,
        scientific_universe=_universe(),
        verified_edges=(),
        relationships=(),
    )
    assignments = CandidateMaskEquivalencePolicy().assign(groups)

    result = _reconcile(
        candidates=candidates,
        groups=groups,
        assignments=assignments,
        edges=(),
        relationships=(),
    )

    assert result.group_count == 2
    assert result.verified_edge_count == 0
    assert result.relationship_count == 0


def test_reconciliation_identity_is_deterministic_and_input_order_independent() -> None:
    package = _package()
    reconciler = CandidateMaskEquivalenceReconciler()

    first = reconciler.reconcile(
        candidate_population=package[0],
        scientific_universe=_universe(),
        groups=package[1],
        representative_assignments=package[2],
        verified_edges=package[3],
        relationships=package[4],
    )
    second = reconciler.reconcile(
        candidate_population=tuple(reversed(package[0])),
        scientific_universe=_universe(),
        groups=tuple(reversed(package[1])),
        representative_assignments=tuple(reversed(package[2])),
        verified_edges=package[3],
        relationships=package[4],
    )

    assert first == second


def test_rejects_duplicate_population_candidate() -> None:
    package = _package()

    with pytest.raises(ValueError, match="duplicate candidate population"):
        _reconcile(candidates=package[0] + (package[0][0],))


def test_rejects_missing_candidate_coverage() -> None:
    package = _package()

    with pytest.raises(ValueError, match="population coverage"):
        _reconcile(groups=package[1][:-1], assignments=package[2][:-1])


def test_rejects_overlapping_groups() -> None:
    package = _package()
    members = (package[0][0],)
    group_identity = compute_research_run_id(
        {
            "contract_version": 1,
            "scientific_universe_identity_sha256": (
                _universe().universe_identity_sha256
            ),
            "member_candidates": list(members),
            "relationship_edge_identities": [],
        }
    )
    overlapping = replace(
        package[1][1],
        group_identity_sha256=group_identity,
        member_candidates=members,
    )

    with pytest.raises(ValueError, match="overlapping groups"):
        _reconcile(groups=(package[1][0], overlapping))


def test_rejects_orphan_edge() -> None:
    candidates = ("session=London", "weekday=Monday")
    groups = CandidateMaskEquivalenceBuilder().build(
        candidate_population=candidates,
        scientific_universe=_universe(),
        verified_edges=(),
        relationships=(),
    )
    assignments = CandidateMaskEquivalencePolicy().assign(groups)

    with pytest.raises(ValueError, match="orphan verified edge"):
        _reconcile(
            candidates=candidates,
            groups=groups,
            assignments=assignments,
            edges=(_edge(*candidates),),
            relationships=(),
        )


def test_rejects_orphan_relationship() -> None:
    package = _package()
    orphan = replace(
        package[4][0],
        edge_identity_sha256=_sha("b"),
    )

    with pytest.raises(ValueError, match="orphan relationship"):
        _reconcile(relationships=(orphan,))


def test_rejects_orphan_representative_assignment() -> None:
    package = _package()
    orphan = replace(
        package[2][0],
        group_identity_sha256=_sha("b"),
    )

    with pytest.raises(ValueError, match="orphan representative"):
        _reconcile(assignments=(orphan,) + package[2][1:])


def test_rejects_cross_group_relationship() -> None:
    package = _package()
    cross_group = replace(
        package[4][0],
        candidate_b=package[0][2],
    )

    with pytest.raises(ValueError, match="cross-group relationship"):
        _reconcile(relationships=(cross_group,))


def test_rejects_universe_mismatch() -> None:
    package = _package()
    mismatched = replace(
        package[1][0],
        scientific_universe_identity_sha256=_sha("b"),
    )

    with pytest.raises(ValueError, match="scientific universe"):
        _reconcile(groups=(mismatched,) + package[1][1:])


def test_rejects_deterministic_group_identity_mismatch() -> None:
    package = _package()
    malformed = replace(
        package[1][0],
        group_identity_sha256=_sha("b"),
    )

    with pytest.raises(ValueError, match="group identity mismatch"):
        _reconcile(groups=(malformed,) + package[1][1:])
