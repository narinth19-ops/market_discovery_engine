from __future__ import annotations

from dataclasses import replace
import hashlib
import struct

import pytest

from src.research.analysis.contextual_relaxation_domain import (
    ContextualStudyEdge,
    EdgeMechanismClassification,
    ObservationPartitionIdentity,
    RelaxationAccountingRecord,
)
from src.research.analysis.contextual_study_reconciliation import (
    ContextualStudyReconciler,
    ContextualStudyReconciliationConfiguration,
)


YEARS = tuple(range(2016, 2027))
EDGE_HASH = "sha256:" + "a" * 64
ORPHAN_HASH = "sha256:" + "f" * 64
EMPTY_SET_HASH = (
    "sha256:"
    + hashlib.sha256(
        b"MDE-OBSERVATION-IDENTITY-SET\0"
        + struct.pack(">Q", 0)
    ).hexdigest()
)


def _sha(character: str) -> str:
    return "sha256:" + character * 64


def _edge(
    edge_hash: str = EDGE_HASH,
    ordinal: int = 0,
) -> ContextualStudyEdge:
    return ContextualStudyEdge(
        edge_ordinal=ordinal,
        child_candidate=f"child-{ordinal}",
        parent_candidate=f"parent-{ordinal}",
        removed_property_name="pdh_distance_bucket",
        removed_property_value="below",
        edge_identity_hash=edge_hash,
        relaxation_predicates=("session", "weekday"),
    )


def _partitions() -> tuple[ObservationPartitionIdentity, ...]:
    return tuple(
        ObservationPartitionIdentity(
            test_year=year,
            row_count=100,
            sha256=_sha(format(year - 2015, "x")),
        )
        for year in YEARS
    )


def _configuration(
    edges: tuple[ContextualStudyEdge, ...] | None = None,
) -> ContextualStudyReconciliationConfiguration:
    expected_edges = edges or (_edge(),)
    return ContextualStudyReconciliationConfiguration(
        expected_edges=expected_edges,
        expected_years=YEARS,
        partition_identities=_partitions(),
        boundary_identities=tuple(
            (
                edge.edge_identity_hash,
                year,
                _sha(format(year - 2014, "x")),
            )
            for edge in expected_edges
            for year in YEARS
        ),
    )


def _records(
    edge_hash: str = EDGE_HASH,
) -> tuple[RelaxationAccountingRecord, ...]:
    partitions = dict(
        (identity.test_year, identity)
        for identity in _partitions()
    )
    return tuple(
        RelaxationAccountingRecord(
            edge_identity_hash=edge_hash,
            test_year=year,
            relaxation_ordinal=ordinal,
            predicate_name=("session", "weekday")[ordinal],
            predicate_value=("London", "Monday")[ordinal],
            partition_identity=partitions[year],
            boundary_identity=_sha(format(year - 2014, "x")),
            parent_mask_identity_sha256=_sha("b"),
            child_mask_identity_sha256=_sha("c"),
            relaxed_mask_identity_sha256=_sha(
                "d" if ordinal == 0 else "e"
            ),
            violation_witness_identity_sha256=EMPTY_SET_HASH,
            violation_witness_identity_count=0,
            witness_overlap_count=0,
            witness_intersection_identity_sha256=EMPTY_SET_HASH,
            parent_support=10,
            child_support=10,
            relaxed_support=10,
            added_support=0,
            removed_support=0,
            parent_satisfaction_count=10,
            parent_violation_count=0,
            relaxed_satisfaction_count=10,
            relaxed_violation_count=0,
            added_satisfaction_count=0,
            added_violation_count=0,
            support_delta=0,
            support_delta_fraction=0.0,
            exact_negative_half_count=0,
            exact_positive_half_count=0,
            below_count=0,
            near_count=0,
            above_count=0,
            null_count=0,
            unresolved_count=0,
            warmup_count=0,
            duplicate_count=0,
            partition_duplicate_identity_count=0,
            off_parent_support=0,
            ordered_observation_identity_sha256=_sha("0"),
            evidence_status="Complete",
            failure_reason=None,
        )
        for year in YEARS
        for ordinal in (0, 1)
    )


def _classification(
    edge_hash: str = EDGE_HASH,
) -> EdgeMechanismClassification:
    return EdgeMechanismClassification(
        edge_identity_hash=edge_hash,
        mechanism="Data-support absence",
        expected_record_count=22,
        observed_record_count=22,
        mechanism_identified=True,
        reason=None,
    )


def _reconcile(
    *,
    configuration=None,
    edges=None,
    records=None,
    classifications=None,
):
    return ContextualStudyReconciler(
        configuration or _configuration()
    ).reconcile(
        edges=edges or (_edge(),),
        records=records or _records(),
        classifications=classifications or (_classification(),),
    )


def test_reconciles_complete_study_without_mutating_inputs() -> None:
    edges = (_edge(),)
    records = _records()
    classifications = (_classification(),)
    snapshots = (tuple(edges), tuple(records), tuple(classifications))

    result = _reconcile(
        edges=edges,
        records=records,
        classifications=classifications,
    )

    assert result.reconciled
    assert result.expected_edge_count == 1
    assert result.observed_edge_count == 1
    assert result.expected_record_count == 22
    assert result.observed_record_count == 22
    assert result.classified_edge_count == 1
    assert result.unresolved_edge_count == 0
    assert result.duplicate_record_count == 0
    assert result.missing_record_count == 0
    assert result.silent_loss_count == 0
    assert snapshots == (edges, records, classifications)


@pytest.mark.parametrize(
    "case",
    [
        "missing_edge",
        "duplicate_edge",
        "missing_accounting",
        "missing_classifier",
        "orphan_accounting",
        "orphan_classifier",
        "duplicate_accounting",
        "duplicate_classifier",
        "taxonomy_totals",
        "baseline_identity",
        "witness_identity",
        "witness_set_identity",
        "partition_identity",
        "boundary_identity",
    ],
)
def test_reconciliation_fails_closed_for_study_inconsistency(
    case: str,
) -> None:
    edge = _edge()
    second = _edge(_sha("9"), 1)
    configuration = _configuration(
        (edge, second) if case == "missing_edge" else (edge,)
    )
    edges = (edge,)
    records = _records()
    classifications = (_classification(),)

    if case == "duplicate_edge":
        edges = (edge, edge)
    elif case == "missing_accounting":
        records = records[:-1]
    elif case == "missing_classifier":
        classifications = ()
    elif case == "orphan_accounting":
        records = records + (_records(ORPHAN_HASH)[0],)
    elif case == "orphan_classifier":
        classifications += (_classification(ORPHAN_HASH),)
    elif case == "duplicate_accounting":
        records = records + (records[0],)
    elif case == "duplicate_classifier":
        classifications += (classifications[0],)
    elif case == "taxonomy_totals":
        classifications = (
            replace(
                classifications[0],
                observed_record_count=21,
            ),
        )
    elif case == "baseline_identity":
        records = tuple(
            replace(row, parent_mask_identity_sha256=_sha("9"))
            if index == 1
            else row
            for index, row in enumerate(records)
        )
    elif case == "witness_identity":
        records = tuple(
            replace(
                row,
                witness_intersection_identity_sha256=_sha("9"),
            )
            if index == 1
            else row
            for index, row in enumerate(records)
        )
    elif case == "witness_set_identity":
        records = tuple(
            replace(
                row,
                violation_witness_identity_sha256=_sha("9"),
            )
            if index == 0
            else row
            for index, row in enumerate(records)
        )
    elif case == "partition_identity":
        records = tuple(
            replace(
                row,
                partition_identity=ObservationPartitionIdentity(
                    test_year=row.test_year,
                    row_count=100,
                    sha256=_sha("9"),
                ),
            )
            if index == 0
            else row
            for index, row in enumerate(records)
        )
    elif case == "boundary_identity":
        records = tuple(
            replace(row, boundary_identity=_sha("9"))
            if index == 0
            else row
            for index, row in enumerate(records)
        )

    result = ContextualStudyReconciler(configuration).reconcile(
        edges=edges,
        records=records,
        classifications=classifications,
    )

    assert not result.reconciled
    assert (
        result.duplicate_record_count
        + result.missing_record_count
        + result.silent_loss_count
        > 0
    )


def test_reconciliation_is_input_order_invariant_and_repeatable() -> None:
    expected = _reconcile()

    reordered = _reconcile(
        records=tuple(reversed(_records())),
    )
    repeated = _reconcile()

    assert reordered == expected
    assert repeated == expected
