from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.research.analysis.contextual_relaxation_domain import (
    ContextualStudyEdge,
    ObservationPartitionIdentity,
    RelaxationAccountingRecord,
)
from src.research.analysis.contextual_support_accounting import (
    ContextualSupportAccountant,
)
from src.research.walk_forward.frozen_boundaries import (
    FrozenParentYearBoundaries,
)


EDGE_HASH = "sha256:" + "a" * 64
PARTITION_HASH = "sha256:" + "b" * 64
BOUNDARY_HASH = "sha256:" + "c" * 64
PARENT = (
    "atr_regime=high__pdl_distance_bucket=near"
    "__session=London__weekday=Monday"
)
CHILD = (
    "atr_regime=high__pdh_distance_bucket=below"
    "__pdl_distance_bucket=near__session=London"
    "__weekday=Monday"
)


def _edge() -> ContextualStudyEdge:
    return ContextualStudyEdge(
        edge_ordinal=0,
        child_candidate=CHILD,
        parent_candidate=PARENT,
        removed_property_name="pdh_distance_bucket",
        removed_property_value="below",
        edge_identity_hash=EDGE_HASH,
        relaxation_predicates=("session", "weekday"),
    )


def _observations() -> pd.DataFrame:
    timestamps = pd.to_datetime(
        [
            "2021-01-01 00:00",
            "2021-01-01 01:00",
            "2021-01-01 02:00",
            "2021-01-01 03:00",
            "2021-01-01 04:00",
            "2021-01-01 04:00",
            "2021-01-01 06:00",
        ]
    )
    return pd.DataFrame(
        {
            "timestamp": timestamps,
            "atr": [3.0] * 7,
            "range_compression_ratio_20": [1.5] * 7,
            "parkinson_volatility_20": [0.3] * 7,
            "pdl_distance_bucket": ["near"] * 7,
            "pdh_distance_bucket": [
                "below",
                "below",
                "below",
                "near",
                "below",
                "above",
                None,
            ],
            "distance_from_pdh_atr": [
                -1.0,
                -0.5,
                -0.5,
                0.5,
                -1.0,
                0.75,
                float("nan"),
            ],
            "session": [
                "london",
                "london",
                "asia",
                "asia",
                "london",
                "london",
                "london",
            ],
            "weekday": [
                "Monday",
                "Monday",
                "Monday",
                "Monday",
                "Tuesday",
                "Tuesday",
                "Tuesday",
            ],
        }
    )


def _boundaries(tmp_path: Path) -> FrozenParentYearBoundaries:
    path = tmp_path / "parent-evidence.csv"
    pd.DataFrame(
        [
            {
                "parent_candidate": PARENT,
                "test_year": 2021,
                "q1_atr": 1.0,
                "q2_atr": 2.0,
                "q1_range_compression": 0.5,
                "q2_range_compression": 1.0,
                "q1_parkinson_volatility": 0.1,
                "q2_parkinson_volatility": 0.2,
            }
        ]
    ).to_csv(path, index=False)
    return FrozenParentYearBoundaries(path)


def _partition() -> ObservationPartitionIdentity:
    return ObservationPartitionIdentity(
        test_year=2021,
        row_count=7,
        sha256=PARTITION_HASH,
    )


def _partition_for(
    observations: pd.DataFrame,
) -> ObservationPartitionIdentity:
    return ObservationPartitionIdentity(
        test_year=2021,
        row_count=len(observations),
        sha256=PARTITION_HASH,
    )


def _account(
    tmp_path: Path,
    observations: pd.DataFrame,
) -> tuple[RelaxationAccountingRecord, ...]:
    return ContextualSupportAccountant().account(
        edge=_edge(),
        observations=observations,
        partition_identity=_partition_for(observations),
        boundaries=_boundaries(tmp_path),
        boundary_identity=BOUNDARY_HASH,
    )


def _ordered_timestamp_hash(values: list[str]) -> str:
    timestamps = pd.to_datetime(pd.Series(values))
    encoded = np.ascontiguousarray(
        timestamps.astype("int64").to_numpy(),
        dtype=">i8",
    )
    return (
        "sha256:"
        + hashlib.sha256(
            encoded.tobytes(order="C")
        ).hexdigest()
    )


def test_accounts_independent_relaxations_without_changing_baseline(
    tmp_path: Path,
) -> None:
    observations = _observations()
    original = observations.copy(deep=True)

    records = ContextualSupportAccountant().account(
        edge=_edge(),
        observations=observations,
        partition_identity=_partition(),
        boundaries=_boundaries(tmp_path),
        boundary_identity=BOUNDARY_HASH,
    )

    assert len(records) == 2
    assert all(
        isinstance(record, RelaxationAccountingRecord)
        for record in records
    )
    assert [record.predicate_name for record in records] == [
        "session",
        "weekday",
    ]
    session, weekday = records
    assert session.parent_support == 2
    assert session.child_support == 2
    assert session.parent_mask_identity_sha256.startswith("sha256:")
    assert session.child_mask_identity_sha256.startswith("sha256:")
    assert (
        session.parent_mask_identity_sha256
        == session.child_mask_identity_sha256
    )
    assert (
        session.parent_mask_identity_sha256
        == weekday.parent_mask_identity_sha256
    )
    assert (
        session.child_mask_identity_sha256
        == weekday.child_mask_identity_sha256
    )
    assert session.relaxed_support == 4
    assert session.added_support == 2
    assert session.removed_support == 0
    assert session.predicate_value == "London"
    assert session.parent_satisfaction_count == 2
    assert session.parent_violation_count == 0
    assert session.added_satisfaction_count == 1
    assert session.added_violation_count == 1
    assert weekday.parent_support == 2
    assert weekday.child_support == 2
    assert weekday.relaxed_support == 5
    assert weekday.added_support == 3
    assert weekday.removed_support == 0
    assert weekday.added_satisfaction_count == 1
    assert weekday.added_violation_count == 1
    assert weekday.null_count == 1
    assert weekday.warmup_count == 1
    assert weekday.duplicate_count == 1
    assert session.duplicate_count == 0
    assert session.partition_duplicate_identity_count == 1
    assert weekday.partition_duplicate_identity_count == 1
    pd.testing.assert_frame_equal(observations, original)


def test_accounts_boundary_states_and_support_reconciliation(
    tmp_path: Path,
) -> None:
    records = ContextualSupportAccountant().account(
        edge=_edge(),
        observations=_observations(),
        partition_identity=_partition(),
        boundaries=_boundaries(tmp_path),
        boundary_identity=BOUNDARY_HASH,
    )
    session, weekday = records

    assert session.exact_negative_half_count == 1
    assert session.exact_positive_half_count == 1
    assert session.below_count == 1
    assert session.near_count == 1
    assert session.above_count == 0
    assert weekday.below_count == 1
    assert weekday.near_count == 0
    assert weekday.above_count == 1
    for record in records:
        assert record.relaxed_support == (
            record.parent_support + record.added_support
        )
        assert record.support_delta == record.added_support
        assert record.off_parent_support == record.added_support
        assert record.support_delta_fraction == (
            record.added_support / record.relaxed_support
        )


def test_accounting_preserves_ordered_observation_identity_and_is_deterministic(
    tmp_path: Path,
) -> None:
    accountant = ContextualSupportAccountant()
    arguments = {
        "edge": _edge(),
        "observations": _observations(),
        "partition_identity": _partition(),
        "boundaries": _boundaries(tmp_path),
        "boundary_identity": BOUNDARY_HASH,
    }

    first = accountant.account(**arguments)
    second = accountant.account(**arguments)

    assert first == second
    assert all(
        record.ordered_observation_identity_sha256.startswith(
            "sha256:"
        )
        for record in first
    )
    assert first[0].ordered_observation_identity_sha256 == (
        _ordered_timestamp_hash(
            [
                "2021-01-01 02:00",
                "2021-01-01 03:00",
            ]
        )
    )
    assert first[1].ordered_observation_identity_sha256 == (
        _ordered_timestamp_hash(
            [
                "2021-01-01 04:00",
                "2021-01-01 04:00",
                "2021-01-01 06:00",
            ]
        )
    )


def test_equal_support_with_changed_baseline_membership_changes_identities(
    tmp_path: Path,
) -> None:
    original = _observations()
    changed = original.copy()
    changed.loc[0, "session"] = "asia"
    changed.loc[2, "session"] = "london"

    original_record = _account(tmp_path, original)[0]
    changed_record = _account(tmp_path, changed)[0]

    assert original_record.parent_support == (
        changed_record.parent_support
    )
    assert original_record.child_support == (
        changed_record.child_support
    )
    assert original_record.parent_mask_identity_sha256 != (
        changed_record.parent_mask_identity_sha256
    )
    assert original_record.child_mask_identity_sha256 != (
        changed_record.child_mask_identity_sha256
    )


def test_mask_and_witness_set_identities_are_input_order_invariant(
    tmp_path: Path,
) -> None:
    observations = _observations()
    shuffled = observations.sample(
        frac=1.0,
        random_state=7,
    )

    original = _account(tmp_path, observations)
    reordered = _account(tmp_path, shuffled)

    for first, second in zip(
        original,
        reordered,
        strict=True,
    ):
        assert first.parent_mask_identity_sha256 == (
            second.parent_mask_identity_sha256
        )
        assert first.child_mask_identity_sha256 == (
            second.child_mask_identity_sha256
        )
        assert first.relaxed_mask_identity_sha256 == (
            second.relaxed_mask_identity_sha256
        )
        assert first.violation_witness_identity_sha256 == (
            second.violation_witness_identity_sha256
        )
        assert first.witness_intersection_identity_sha256 == (
            second.witness_intersection_identity_sha256
        )


def test_records_exact_empty_and_disjoint_witness_evidence(
    tmp_path: Path,
) -> None:
    disjoint = _account(tmp_path, _observations())

    assert [record.violation_witness_identity_count for record in disjoint] == [
        1,
        1,
    ]
    assert all(
        record.witness_overlap_count == 0
        for record in disjoint
    )
    assert (
        disjoint[0].witness_intersection_identity_sha256
        == disjoint[1].witness_intersection_identity_sha256
    )

    no_violations = _observations()
    no_violations.loc[
        no_violations["pdh_distance_bucket"].notna(),
        "pdh_distance_bucket",
    ] = "below"
    empty = _account(tmp_path, no_violations)

    assert [record.violation_witness_identity_count for record in empty] == [
        0,
        0,
    ]
    assert (
        empty[0].violation_witness_identity_sha256
        == empty[1].violation_witness_identity_sha256
    )
    assert all(
        record.witness_overlap_count == 0
        for record in empty
    )


def test_records_exact_partial_and_identical_witness_overlap(
    tmp_path: Path,
) -> None:
    partial = _observations()
    shared_timestamp = pd.Timestamp("2021-01-01 08:00")
    extra = pd.DataFrame(
        [
            {
                **partial.iloc[3].to_dict(),
                "timestamp": shared_timestamp,
            },
            {
                **partial.iloc[5].to_dict(),
                "timestamp": shared_timestamp,
            },
        ]
    )
    partial = pd.concat([partial, extra], ignore_index=True)
    partial_records = _account(tmp_path, partial)

    assert [
        record.violation_witness_identity_count
        for record in partial_records
    ] == [2, 2]
    assert all(
        record.witness_overlap_count == 1
        for record in partial_records
    )
    assert partial_records[0].duplicate_count == 0
    assert all(
        record.partition_duplicate_identity_count == 2
        for record in partial_records
    )

    identical = _observations()
    identical.loc[3, "timestamp"] = identical.loc[5, "timestamp"]
    identical_records = _account(tmp_path, identical)

    assert [
        record.violation_witness_identity_count
        for record in identical_records
    ] == [1, 1]
    assert all(
        record.witness_overlap_count == 1
        for record in identical_records
    )
    assert (
        identical_records[0].violation_witness_identity_sha256
        == identical_records[1].violation_witness_identity_sha256
    )


def test_accounting_rejects_partition_identity_mismatch(
    tmp_path: Path,
) -> None:
    mismatched = ObservationPartitionIdentity(
        test_year=2021,
        row_count=8,
        sha256=PARTITION_HASH,
    )

    with pytest.raises(
        ValueError,
        match="partition row_count",
    ):
        ContextualSupportAccountant().account(
            edge=_edge(),
            observations=_observations(),
            partition_identity=mismatched,
            boundaries=_boundaries(tmp_path),
            boundary_identity=BOUNDARY_HASH,
        )
