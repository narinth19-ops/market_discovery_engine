from __future__ import annotations

import pandas as pd
import pytest

from src.features.previous_day_high_recovery_distance_bucket import (
    PreviousDayHighRecoveryDistanceBucketFeature,
)


def test_previous_day_high_recovery_distance_bucket_feature_metadata() -> None:
    feature = PreviousDayHighRecoveryDistanceBucketFeature()

    assert feature.name == (
        "previous_day_high_recovery_distance_bucket"
    )
    assert feature.dependencies == [
        "previous_day_high_recovery_distance"
    ]
    assert feature.outputs == [
        "previous_day_high_recovery_distance_bucket"
    ]


def test_previous_day_high_recovery_distance_bucket_assigns_expected_buckets() -> None:
    df = pd.DataFrame(
        {
            "previous_day_high_recovery_distance": [
                0.0,
                0.10,
                0.25,
                0.40,
                0.50,
                0.75,
                1.00,
                1.25,
            ]
        }
    )

    result = (
        PreviousDayHighRecoveryDistanceBucketFeature()
        .transform(df)
    )

    assert result[
        "previous_day_high_recovery_distance_bucket"
    ].tolist() == [
        "none",
        "Q1",
        "Q1",
        "Q2",
        "Q2",
        "Q3",
        "Q3",
        "Q4",
    ]


def test_previous_day_high_recovery_distance_bucket_preserves_missing_values() -> None:
    df = pd.DataFrame(
        {
            "previous_day_high_recovery_distance": [
                float("nan"),
                0.0,
            ]
        }
    )

    result = (
        PreviousDayHighRecoveryDistanceBucketFeature()
        .transform(df)
    )

    assert pd.isna(
        result.loc[
            0,
            "previous_day_high_recovery_distance_bucket",
        ]
    )
    assert (
        result.loc[
            1,
            "previous_day_high_recovery_distance_bucket",
        ]
        == "none"
    )


def test_previous_day_high_recovery_distance_bucket_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {
            "previous_day_high_recovery_distance": [
                0.5,
            ]
        }
    )

    PreviousDayHighRecoveryDistanceBucketFeature().transform(df)

    assert (
        "previous_day_high_recovery_distance_bucket"
        not in df.columns
    )


def test_previous_day_high_recovery_distance_bucket_preserves_index() -> None:
    index = pd.to_datetime(
        [
            "2024-01-01 10:00:00",
            "2024-01-01 11:00:00",
        ]
    )
    df = pd.DataFrame(
        {
            "previous_day_high_recovery_distance": [
                0.25,
                1.25,
            ]
        },
        index=index,
    )

    result = (
        PreviousDayHighRecoveryDistanceBucketFeature()
        .transform(df)
    )

    assert result.index.equals(index)


def test_previous_day_high_recovery_distance_bucket_rejects_negative_values() -> None:
    df = pd.DataFrame(
        {
            "previous_day_high_recovery_distance": [
                -0.01,
            ]
        }
    )

    with pytest.raises(
        ValueError,
        match="must not contain negative values",
    ):
        PreviousDayHighRecoveryDistanceBucketFeature().transform(
            df
        )


def test_previous_day_high_recovery_distance_bucket_requires_dependency() -> None:
    df = pd.DataFrame(
        {
            "close": [
                2000.0,
            ]
        }
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        PreviousDayHighRecoveryDistanceBucketFeature().transform(
            df
        )


def test_previous_day_high_recovery_distance_bucket_is_registered() -> None:
    from src.features.registry import FEATURE_REGISTRY

    assert (
        FEATURE_REGISTRY[
            "previous_day_high_recovery_distance_bucket"
        ]
        is PreviousDayHighRecoveryDistanceBucketFeature
    )
