from __future__ import annotations

import pandas as pd
import pytest

from src.research.analysis.canonical_observation_mask import (
    CanonicalObservationMaskEncoder,
)


def test_canonical_mask_encoder_is_deterministic_for_identical_ordered_masks() -> None:
    encoder = CanonicalObservationMaskEncoder()
    mask = pd.Series(
        [True, False, True],
        index=pd.RangeIndex(3),
        dtype=bool,
    )
    identity = {
        "year": 2021,
        "partition_sha256": "a" * 64,
        "partition_row_count": 3,
        "observation_identity": "timestamp-v1",
        "observation_order_sha256": "b" * 64,
        "index_identity": "range-index-v1",
        "candidate": "atr_regime=high__session=London",
        "fold_identity": "test-year:2021",
    }

    first = encoder.encode(
        mask=mask.copy(),
        identity=dict(reversed(list(identity.items()))),
    )
    second = encoder.encode(
        mask=mask.copy(),
        identity=identity,
    )

    assert first.masks_semantically_valid
    assert first.sha256 == second.sha256
    assert first.selected_count == second.selected_count == 2
    assert first.mask_length == second.mask_length == 3


def test_changed_bit_or_partition_or_order_changes_mask_sha256() -> None:
    encoder = CanonicalObservationMaskEncoder()
    identity = {
        "year": 2021,
        "partition_sha256": "a" * 64,
        "partition_row_count": 3,
        "observation_identity": "timestamp-v1",
        "observation_order_sha256": "b" * 64,
        "index_identity": "range-index-v1",
        "candidate": "atr_regime=high",
        "fold_identity": "test-year:2021",
    }
    baseline = encoder.encode(
        mask=pd.Series([True, False, True], dtype=bool),
        identity=identity,
    )

    changed_bit = encoder.encode(
        mask=pd.Series([True, True, False], dtype=bool),
        identity=identity,
    )
    changed_partition = encoder.encode(
        mask=pd.Series([True, False, True], dtype=bool),
        identity={
            **identity,
            "partition_sha256": "c" * 64,
        },
    )
    changed_order = encoder.encode(
        mask=pd.Series([True, False, True], dtype=bool),
        identity={
            **identity,
            "observation_order_sha256": "d" * 64,
        },
    )

    assert baseline.sha256 != changed_bit.sha256
    assert baseline.sha256 != changed_partition.sha256
    assert baseline.sha256 != changed_order.sha256


@pytest.mark.parametrize(
    ("mask", "message"),
    [
        (
            pd.Series([True, False], dtype=bool),
            "partition row count",
        ),
        (
            pd.Series([True, None, False], dtype=object),
            "boolean dtype",
        ),
    ],
)
def test_rejects_invalid_masks(
    mask: pd.Series,
    message: str,
) -> None:
    with pytest.raises((TypeError, ValueError), match=message):
        CanonicalObservationMaskEncoder().encode(
            mask=mask,
            identity={
                "year": 2021,
                "partition_sha256": "a" * 64,
                "partition_row_count": 3,
                "observation_identity": "timestamp-v1",
                "observation_order_sha256": "b" * 64,
                "index_identity": "range-index-v1",
                "candidate": "atr_regime=high",
                "fold_identity": "test-year:2021",
            },
        )


def test_candidate_binding_is_separate_from_mask_content_identity() -> None:
    encoder = CanonicalObservationMaskEncoder()
    identity = {
        "year": 2021,
        "partition_sha256": "a" * 64,
        "partition_row_count": 3,
        "observation_identity": "timestamp-v1",
        "observation_order_sha256": "b" * 64,
        "index_identity": "range-index-v1",
        "candidate": "atr_regime=high",
        "fold_identity": "test-year:2021",
    }
    mask = pd.Series([True, False, True], dtype=bool)

    child = encoder.encode(mask=mask, identity=identity)
    parent = encoder.encode(
        mask=mask,
        identity={
            **identity,
            "candidate": (
                "atr_regime=high__session=London"
            ),
        },
    )

    assert child.sha256 == parent.sha256
    assert (
        child.evidence_identity_sha256
        != parent.evidence_identity_sha256
    )


def test_machine_local_path_is_not_part_of_scientific_identity() -> None:
    encoder = CanonicalObservationMaskEncoder()
    identity = {
        "year": 2021,
        "partition_sha256": "a" * 64,
        "partition_row_count": 1,
        "observation_identity": "timestamp-v1",
        "observation_order_sha256": "b" * 64,
        "index_identity": "range-index-v1",
        "candidate": "atr_regime=high",
        "fold_identity": "test-year:2021",
    }
    mask = pd.Series([True], dtype=bool)

    first = encoder.encode(
        mask=mask,
        identity={**identity, "path": "/machine/a"},
    )
    second = encoder.encode(
        mask=mask,
        identity={**identity, "path": "/machine/b"},
    )

    assert first == second
