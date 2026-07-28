from __future__ import annotations

import pandas as pd
import pytest

from src.research.analysis.exact_zero_mask_identity_auditor import (
    ExactZeroAuditEdge,
    ExactZeroMaskIdentityAuditor,
)


def _mask(values: list[bool]) -> pd.Series:
    return pd.Series(values, dtype=bool)


def _identity() -> dict[str, object]:
    return {
        "year": 2021,
        "partition_sha256": "a" * 64,
        "partition_row_count": 4,
        "observation_identity": "timestamp-v1",
        "observation_order_sha256": "b" * 64,
        "index_identity": "range-index-v1",
        "fold_identity": "test-year:2021",
    }


def test_audits_one_equal_edge_year_without_inference_fields() -> None:
    record = ExactZeroMaskIdentityAuditor().compare(
        child_candidate="atr_regime=high__session=London",
        parent_candidate="atr_regime=high",
        removed_property="session",
        edge_identity_hash="sha256:" + "c" * 64,
        child_mask=_mask([True, False, True, False]),
        parent_mask=_mask([True, False, True, False]),
        partition_identity=_identity(),
    )

    assert record.masks_identical is True
    assert record.child_selected_count == 2
    assert record.parent_selected_count == 2
    assert record.child_mask_sha256 == record.parent_mask_sha256
    assert record.first_difference_position is None
    assert record.differing_position_count == 0
    assert record.evidence_status == "Completed"
    assert record.failure_reason is None
    assert "p_value" not in vars(record)
    assert "tolerance" not in vars(record)


def test_equal_counts_do_not_imply_mask_identity() -> None:
    record = ExactZeroMaskIdentityAuditor().compare(
        child_candidate="atr_regime=high__session=London",
        parent_candidate="atr_regime=high",
        removed_property="session",
        edge_identity_hash="sha256:" + "c" * 64,
        child_mask=_mask([True, False, True, False]),
        parent_mask=_mask([False, True, True, False]),
        partition_identity=_identity(),
    )

    assert record.child_selected_count == record.parent_selected_count
    assert record.masks_identical is False
    assert record.first_difference_position == 0
    assert record.differing_position_count == 2
    assert record.evidence_status == "Completed"
    assert record.failure_reason is None


def test_index_order_mismatch_fails_closed() -> None:
    child = _mask([True, False, True, False])
    parent = _mask([True, False, True, False])
    parent.index = pd.Index([1, 0, 2, 3])

    with pytest.raises(
        ValueError,
        match="index identity and ordering",
    ):
        ExactZeroMaskIdentityAuditor().compare(
            child_candidate="atr_regime=high__session=London",
            parent_candidate="atr_regime=high",
            removed_property="session",
            edge_identity_hash="sha256:" + "c" * 64,
            child_mask=child,
            parent_mask=parent,
            partition_identity=_identity(),
        )


def test_mask_length_mismatch_fails_closed() -> None:
    with pytest.raises(
        ValueError,
        match="partition row count",
    ):
        ExactZeroMaskIdentityAuditor().compare(
            child_candidate="atr_regime=high__session=London",
            parent_candidate="atr_regime=high",
            removed_property="session",
            edge_identity_hash="sha256:" + "c" * 64,
            child_mask=_mask([True, False, True, False]),
            parent_mask=_mask([True, False, True]),
            partition_identity=_identity(),
        )


def test_independent_lifecycles_keep_2015_training_only() -> None:
    class Repository:
        def iter_years(self):
            for year in range(2015, 2027):
                yield year, pd.DataFrame(
                    {
                        "timestamp": pd.to_datetime(
                            [
                                f"{year}-01-01 00:00",
                                f"{year}-01-01 01:00",
                            ]
                        ),
                        "session": ["London", "Asia"],
                        "weekday": ["Monday", "Monday"],
                        "atr": [1.0, 2.0],
                        "range_compression_ratio_20": [
                            0.5,
                            1.0,
                        ],
                        "parkinson_volatility_20": [
                            0.1,
                            0.2,
                        ],
                        "outcome_value": [0.25, -0.25],
                    }
                )

    edges = [
            ExactZeroAuditEdge(
                child_candidate=(
                    "session=London__weekday=Monday"
                ),
                child_depth=2,
                parent_candidate="session=London",
                parent_depth=1,
                removed_property="weekday",
                removed_property_value="Monday",
                edge_identity_hash=(
                    "sha256:" + "c" * 64
                ),
            ),
            ExactZeroAuditEdge(
                child_candidate=(
                    "session=Asia__weekday=Monday"
                ),
                child_depth=2,
                parent_candidate="session=Asia",
                parent_depth=1,
                removed_property="weekday",
                removed_property_value="Monday",
                edge_identity_hash=(
                    "sha256:" + "d" * 64
                ),
            ),
        ]
    auditor = ExactZeroMaskIdentityAuditor()
    inventory = {
        year: f"{year:064x}"
        for year in range(2015, 2027)
    }
    records = auditor.audit(
        edges=edges,
        repository=Repository(),  # type: ignore[arg-type]
        observation_inventory=inventory,
        edge_batch_size=1,
    )
    reversed_records = auditor.audit(
        edges=reversed(edges),
        repository=Repository(),  # type: ignore[arg-type]
        observation_inventory=inventory,
        edge_batch_size=1,
    )

    assert len(records) == 22
    assert sorted(
        {
            record.test_year
            for record in records
        }
    ) == list(range(2016, 2027))
    assert all(
        record.masks_identical
        for record in records
    )
    assert records == reversed_records
