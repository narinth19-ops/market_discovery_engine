from __future__ import annotations

from dataclasses import FrozenInstanceError, asdict, replace
import json

import pytest

from src.research.analysis.candidate_mask_equivalence_domain import (
    CandidateMaskEquivalenceEdge,
    CandidateMaskEquivalenceGroup,
    CandidateMaskEquivalenceMember,
    CandidateMaskEquivalenceReconciliation,
    CandidateMaskEquivalenceRelationship,
    CandidateMaskEquivalenceSummary,
    CandidateRepresentative,
    CandidateRepresentativeAssignment,
    CandidateScientificUniverseIdentity,
)


def _sha(character: str) -> str:
    return "sha256:" + character * 64


def _universe() -> CandidateScientificUniverseIdentity:
    return CandidateScientificUniverseIdentity(
        universe_identity_sha256=_sha("a"),
        observation_partitions=(
            (2020, _sha("1")),
            (2021, _sha("2")),
        ),
        boundary_identity_sha256=_sha("b"),
        feature_contract_identity_sha256=_sha("c"),
        candidate_contract_identity_sha256=_sha("d"),
        source_run_ids=(_sha("3"), _sha("4")),
    )


def _edge() -> CandidateMaskEquivalenceEdge:
    return CandidateMaskEquivalenceEdge(
        edge_identity_sha256=_sha("e"),
        candidate_a="atr_regime=high",
        candidate_b="atr_regime=high__session=London",
        scientific_universe_identity_sha256=(
            _universe().universe_identity_sha256
        ),
        annual_mask_identities=(
            (2020, _sha("5")),
            (2021, _sha("6")),
        ),
        evidence_run_id=_sha("7"),
        evidence_complete=True,
    )


def _group() -> CandidateMaskEquivalenceGroup:
    return CandidateMaskEquivalenceGroup(
        group_identity_sha256=_sha("8"),
        scientific_universe_identity_sha256=(
            _universe().universe_identity_sha256
        ),
        member_candidates=(
            "atr_regime=high",
            "atr_regime=high__session=London",
        ),
        relationship_edge_identities=(
            _edge().edge_identity_sha256,
        ),
    )


def _records() -> tuple[object, ...]:
    group = _group()
    return (
        _universe(),
        _edge(),
        group,
        CandidateMaskEquivalenceMember(
            group_identity_sha256=group.group_identity_sha256,
            candidate="atr_regime=high",
            member_ordinal=0,
        ),
        CandidateMaskEquivalenceMember(
            group_identity_sha256=group.group_identity_sha256,
            candidate="atr_regime=high__session=London",
            member_ordinal=1,
        ),
        CandidateRepresentative(
            representative_identity_sha256=_sha("9"),
            group_identity_sha256=group.group_identity_sha256,
            candidate="atr_regime=high",
            predicate_count=1,
            member_count=2,
            selection_rule="fewest_predicates_then_lexicographic",
        ),
        CandidateRepresentativeAssignment(
            assignment_identity_sha256=_sha("0"),
            group_identity_sha256=group.group_identity_sha256,
            representative_identity_sha256=_sha("9"),
            representative_candidate="atr_regime=high",
            member_candidates=group.member_candidates,
            selection_rule="fewest_predicates_then_lexicographic",
            tie_break_reason="fewest_predicates",
        ),
        CandidateMaskEquivalenceRelationship(
            relationship_identity_sha256=_sha("f"),
            edge_identity_sha256=_edge().edge_identity_sha256,
            candidate_a=_edge().candidate_a,
            candidate_b=_edge().candidate_b,
            explanation="Contextual non-binding",
            implication_direction="candidate_a_to_candidate_b",
            evidence_run_ids=(_sha("3"), _sha("7")),
        ),
        CandidateMaskEquivalenceSummary(
            scientific_universe_identity_sha256=(
                _universe().universe_identity_sha256
            ),
            candidate_count=2,
            group_count=1,
            singleton_group_count=0,
            multi_member_group_count=1,
            relationship_count=1,
            representative_count=1,
        ),
        CandidateMaskEquivalenceReconciliation(
            reconciliation_identity_sha256=_sha("a"),
            scientific_universe_identity_sha256=(
                _universe().universe_identity_sha256
            ),
            expected_candidate_count=2,
            observed_candidate_count=2,
            expected_member_count=2,
            observed_member_count=2,
            group_count=1,
            representative_count=1,
            orphan_representative_assignment_count=0,
            verified_edge_count=1,
            grouped_edge_count=1,
            orphan_edge_count=0,
            relationship_count=1,
            covered_relationship_count=1,
            duplicate_member_count=0,
            missing_member_count=0,
            overlapping_member_count=0,
            orphan_relationship_count=0,
            irreversible_mapping_count=0,
            reconciled=True,
        ),
    )


def test_domain_records_are_immutable_value_objects() -> None:
    first = _group()
    second = _group()

    assert first == second
    with pytest.raises(FrozenInstanceError):
        first.member_candidates = ()  # type: ignore[misc]


def test_reconciliation_represents_complete_immutable_coverage() -> None:
    reconciliation = CandidateMaskEquivalenceReconciliation(
        reconciliation_identity_sha256=_sha("a"),
        scientific_universe_identity_sha256=(
            _universe().universe_identity_sha256
        ),
        expected_candidate_count=2,
        observed_candidate_count=2,
        expected_member_count=2,
        observed_member_count=2,
        group_count=1,
        representative_count=1,
        orphan_representative_assignment_count=0,
        verified_edge_count=1,
        grouped_edge_count=1,
        orphan_edge_count=0,
        relationship_count=1,
        covered_relationship_count=1,
        duplicate_member_count=0,
        missing_member_count=0,
        overlapping_member_count=0,
        orphan_relationship_count=0,
        irreversible_mapping_count=0,
        reconciled=True,
    )

    assert reconciliation.reconciliation_identity_sha256 == _sha("a")
    assert reconciliation.verified_edge_count == 1
    assert reconciliation.grouped_edge_count == 1
    assert reconciliation.covered_relationship_count == 1


@pytest.mark.parametrize(
    ("field_name", "value"),
    [
        ("reconciliation_identity_sha256", "invalid"),
        ("orphan_representative_assignment_count", -1),
        ("verified_edge_count", -1),
        ("grouped_edge_count", -1),
        ("orphan_edge_count", -1),
        ("covered_relationship_count", -1),
    ],
)
def test_reconciliation_rejects_invalid_required_fields(
    field_name: str,
    value: object,
) -> None:
    values = {
        "reconciliation_identity_sha256": _sha("a"),
        "scientific_universe_identity_sha256": _sha("1"),
        "expected_candidate_count": 2,
        "observed_candidate_count": 2,
        "expected_member_count": 2,
        "observed_member_count": 2,
        "group_count": 1,
        "representative_count": 1,
        "orphan_representative_assignment_count": 0,
        "verified_edge_count": 1,
        "grouped_edge_count": 1,
        "orphan_edge_count": 0,
        "relationship_count": 1,
        "covered_relationship_count": 1,
        "duplicate_member_count": 0,
        "missing_member_count": 0,
        "overlapping_member_count": 0,
        "orphan_relationship_count": 0,
        "irreversible_mapping_count": 0,
        "reconciled": True,
    }
    values[field_name] = value

    with pytest.raises(ValueError):
        CandidateMaskEquivalenceReconciliation(**values)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("field_name", "value"),
    [
        ("orphan_representative_assignment_count", 1),
        ("grouped_edge_count", 0),
        ("orphan_edge_count", 1),
        ("covered_relationship_count", 0),
    ],
)
def test_reconciled_state_requires_complete_coverage(
    field_name: str,
    value: int,
) -> None:
    values = {
        "reconciliation_identity_sha256": _sha("a"),
        "scientific_universe_identity_sha256": _sha("1"),
        "expected_candidate_count": 2,
        "observed_candidate_count": 2,
        "expected_member_count": 2,
        "observed_member_count": 2,
        "group_count": 1,
        "representative_count": 1,
        "orphan_representative_assignment_count": 0,
        "verified_edge_count": 1,
        "grouped_edge_count": 1,
        "orphan_edge_count": 0,
        "relationship_count": 1,
        "covered_relationship_count": 1,
        "duplicate_member_count": 0,
        "missing_member_count": 0,
        "overlapping_member_count": 0,
        "orphan_relationship_count": 0,
        "irreversible_mapping_count": 0,
        "reconciled": True,
    }
    values[field_name] = value

    with pytest.raises(ValueError, match="reconciled equivalence state"):
        CandidateMaskEquivalenceReconciliation(**values)  # type: ignore[arg-type]


def test_all_records_are_json_compatible_without_execution_state() -> None:
    serialized = json.dumps(
        [asdict(record) for record in _records()],
        allow_nan=False,
        sort_keys=True,
    )

    assert "filesystem" not in serialized
    assert "temporary" not in serialized
    assert "timestamp" not in serialized


def test_ordered_identity_records_have_deterministic_equality() -> None:
    assert tuple(_records()) == tuple(_records())
    assert sorted((_edge(), replace(_edge(), edge_identity_sha256=_sha("f"))))[0] == _edge()


@pytest.mark.parametrize(
    ("factory", "message"),
    [
        (
            lambda: replace(
                _universe(),
                observation_partitions=tuple(
                    reversed(_universe().observation_partitions)
                ),
            ),
            "chronological order",
        ),
        (
            lambda: replace(
                _universe(),
                source_run_ids=(_sha("4"), _sha("3")),
            ),
            "canonical order",
        ),
        (
            lambda: replace(
                _edge(),
                edge_identity_sha256="bad",
            ),
            "sha256",
        ),
        (
            lambda: replace(
                _edge(),
                candidate_a=_edge().candidate_b,
            ),
            "canonical order",
        ),
        (
            lambda: replace(
                _edge(),
                evidence_complete=False,
            ),
            "complete evidence",
        ),
        (
            lambda: replace(
                _group(),
                member_candidates=(
                    "atr_regime=high",
                    "atr_regime=high",
                ),
            ),
            "canonical order",
        ),
        (
            lambda: CandidateMaskEquivalenceMember(
                group_identity_sha256=_group().group_identity_sha256,
                candidate="",
                member_ordinal=0,
            ),
            "candidate",
        ),
        (
            lambda: CandidateRepresentative(
                representative_identity_sha256=_sha("9"),
                group_identity_sha256=_group().group_identity_sha256,
                candidate="atr_regime=high",
                predicate_count=1,
                member_count=2,
                selection_rule="unknown",  # type: ignore[arg-type]
            ),
            "selection rule",
        ),
        (
            lambda: CandidateRepresentativeAssignment(
                assignment_identity_sha256=_sha("0"),
                group_identity_sha256=_group().group_identity_sha256,
                representative_identity_sha256=_sha("9"),
                representative_candidate="unknown",
                member_candidates=_group().member_candidates,
                selection_rule=(
                    "fewest_predicates_then_lexicographic"
                ),
                tie_break_reason="fewest_predicates",
            ),
            "assigned member",
        ),
        (
            lambda: replace(
                _records()[-2],
                representative_count=0,
            ),
            "totals",
        ),
        (
            lambda: replace(
                _records()[-1],
                observed_member_count=1,
            ),
            "reconciled",
        ),
    ],
)
def test_invalid_domain_construction_fails_closed(
    factory,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        factory()
