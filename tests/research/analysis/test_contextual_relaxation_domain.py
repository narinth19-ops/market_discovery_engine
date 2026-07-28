from __future__ import annotations

from dataclasses import FrozenInstanceError, asdict, replace
import json

import pytest

from src.research.analysis.contextual_relaxation_domain import (
    ContextualStudyEdge,
    EdgeMechanismClassification,
    FrozenBoundarySet,
    ObservationPartitionIdentity,
    PredicateRelaxation,
    RelaxationAccountingRecord,
    StudyReconciliation,
    ViolationWitness,
)
from src.research.provenance.canonical import (
    compute_research_run_id,
)


def _edge() -> ContextualStudyEdge:
    return ContextualStudyEdge(
        edge_ordinal=0,
        child_candidate=(
            "atr_regime=high__session=London"
            "__weekday=Monday"
        ),
        parent_candidate=(
            "atr_regime=high__session=London"
        ),
        removed_property_name="weekday",
        removed_property_value="Monday",
        edge_identity_hash="sha256:" + "a" * 64,
        relaxation_predicates=("session", "weekday"),
    )


def _partition() -> ObservationPartitionIdentity:
    return ObservationPartitionIdentity(
        test_year=2021,
        row_count=100,
        sha256="sha256:" + "b" * 64,
    )


def _accounting() -> RelaxationAccountingRecord:
    return RelaxationAccountingRecord(
        edge_identity_hash="sha256:" + "a" * 64,
        test_year=2021,
        relaxation_ordinal=0,
        predicate_name="session",
        predicate_value="London",
        partition_identity=_partition(),
        boundary_identity="sha256:" + "c" * 64,
        parent_mask_identity_sha256="sha256:" + "e" * 64,
        child_mask_identity_sha256="sha256:" + "e" * 64,
        relaxed_mask_identity_sha256="sha256:" + "f" * 64,
        violation_witness_identity_sha256=(
            "sha256:" + "1" * 64
        ),
        violation_witness_identity_count=2,
        witness_overlap_count=0,
        witness_intersection_identity_sha256=(
            "sha256:" + "2" * 64
        ),
        parent_support=10,
        child_support=10,
        relaxed_support=12,
        added_support=2,
        removed_support=0,
        parent_satisfaction_count=10,
        parent_violation_count=0,
        relaxed_satisfaction_count=10,
        relaxed_violation_count=2,
        added_satisfaction_count=0,
        added_violation_count=2,
        support_delta=2,
        support_delta_fraction=2 / 12,
        exact_negative_half_count=0,
        exact_positive_half_count=0,
        below_count=1,
        near_count=0,
        above_count=1,
        null_count=0,
        unresolved_count=0,
        warmup_count=0,
        duplicate_count=0,
        partition_duplicate_identity_count=0,
        off_parent_support=2,
        ordered_observation_identity_sha256=(
            "sha256:" + "d" * 64
        ),
        evidence_status="Complete",
        failure_reason=None,
    )


def test_contextual_domain_records_are_immutable_and_value_equal() -> None:
    first = _edge()
    second = _edge()

    assert first == second
    with pytest.raises(FrozenInstanceError):
        first.edge_ordinal = 1  # type: ignore[misc]


def test_contextual_scientific_identity_is_json_serializable_and_stable() -> None:
    identity = {
        "edge": asdict(_edge()),
        "partition": asdict(_partition()),
    }

    json.dumps(identity, allow_nan=False, sort_keys=True)

    assert compute_research_run_id(identity) == (
        compute_research_run_id(identity)
    )
    assert "path" not in identity["partition"]
    assert "timestamp" not in identity["partition"]


def test_identity_records_have_deterministic_ordering() -> None:
    later = ContextualStudyEdge(
        **{
            **asdict(_edge()),
            "edge_ordinal": 1,
            "edge_identity_hash": "sha256:" + "e" * 64,
        }
    )

    assert sorted((later, _edge())) == [_edge(), later]
    assert sorted(
        (
            ObservationPartitionIdentity(
                test_year=2022,
                row_count=10,
                sha256="sha256:" + "f" * 64,
            ),
            _partition(),
        )
    )[0] == _partition()


def test_all_contextual_domain_records_serialize_without_execution_state() -> None:
    records = (
        FrozenBoundarySet(
            parent_candidate=_edge().parent_candidate,
            test_year=2021,
            q1_atr=1.0,
            q2_atr=2.0,
            q1_range_compression=0.5,
            q2_range_compression=1.5,
            q1_parkinson_volatility=0.1,
            q2_parkinson_volatility=0.2,
            boundary_identity="sha256:" + "c" * 64,
        ),
        PredicateRelaxation(
            edge_identity_hash=_edge().edge_identity_hash,
            parent_candidate=_edge().parent_candidate,
            predicate_name="session",
            predicate_value="London",
            relaxed_candidate="atr_regime=high",
            relaxation_ordinal=0,
        ),
        _accounting(),
        ViolationWitness(
            edge_identity_hash=_edge().edge_identity_hash,
            test_year=2021,
            relaxation_ordinal=0,
            predicate_name="session",
            observation_identity="2021-01-04T08:00:00",
            predicate_observed_value="asia",
            distance_state=None,
            exact_boundary=False,
        ),
        EdgeMechanismClassification(
            edge_identity_hash=_edge().edge_identity_hash,
            mechanism="Contextual non-binding",
            expected_record_count=22,
            observed_record_count=22,
            mechanism_identified=True,
            reason=None,
        ),
        StudyReconciliation(
            expected_edge_count=101,
            observed_edge_count=101,
            expected_record_count=2222,
            observed_record_count=2222,
            classified_edge_count=101,
            unresolved_edge_count=0,
            duplicate_record_count=0,
            missing_record_count=0,
            silent_loss_count=0,
            reconciled=True,
        ),
    )

    serialized = json.dumps(
        [asdict(record) for record in records],
        allow_nan=False,
        sort_keys=True,
    )

    assert "filesystem" not in serialized
    assert "temporary" not in serialized


@pytest.mark.parametrize(
    ("factory", "message"),
    (
        (
            lambda: ContextualStudyEdge(
                **{
                    **asdict(_edge()),
                    "relaxation_predicates": (
                        "weekday",
                        "session",
                    ),
                }
            ),
            "canonical order",
        ),
        (
            lambda: FrozenBoundarySet(
                parent_candidate="atr_regime=high",
                test_year=2021,
                q1_atr=2.0,
                q2_atr=1.0,
                q1_range_compression=0.5,
                q2_range_compression=1.5,
                q1_parkinson_volatility=0.1,
                q2_parkinson_volatility=0.2,
                boundary_identity="sha256:" + "c" * 64,
            ),
            "strictly increasing",
        ),
        (
            lambda: ObservationPartitionIdentity(
                test_year=2021,
                row_count=-1,
                sha256="sha256:" + "b" * 64,
            ),
            "row_count",
        ),
        (
            lambda: replace(
                _accounting(),
                removed_support=1,
            ),
            "removed_support",
        ),
        (
            lambda: replace(
                _accounting(),
                violation_witness_identity_count=1,
                witness_overlap_count=2,
            ),
            "witness_overlap_count",
        ),
        (
            lambda: EdgeMechanismClassification(
                edge_identity_hash="sha256:" + "a" * 64,
                mechanism="Unknown",  # type: ignore[arg-type]
                expected_record_count=22,
                observed_record_count=22,
                mechanism_identified=False,
                reason="invalid",
            ),
            "mechanism",
        ),
        (
            lambda: StudyReconciliation(
                expected_edge_count=101,
                observed_edge_count=100,
                expected_record_count=2222,
                observed_record_count=2200,
                classified_edge_count=100,
                unresolved_edge_count=0,
                duplicate_record_count=0,
                missing_record_count=22,
                silent_loss_count=1,
                reconciled=True,
            ),
            "reconciled",
        ),
    ),
)
def test_invalid_contextual_domain_construction_fails(
    factory,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        factory()
