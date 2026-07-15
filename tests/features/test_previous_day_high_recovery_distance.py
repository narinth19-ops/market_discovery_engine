from __future__ import annotations

import pandas as pd
import pytest

from src.features.previous_day_high_recovery_distance import (
    PreviousDayHighRecoveryDistanceFeature,
)


def test_previous_day_high_recovery_distance_feature_metadata():
    feature = PreviousDayHighRecoveryDistanceFeature()

    assert feature.name == "previous_day_high_recovery_distance"
    assert feature.inputs == ["close", "previous_day_high"]
    assert feature.outputs == ["previous_day_high_recovery_distance"]


def test_previous_day_high_recovery_distance_feature_adds_output_column():
    df = pd.DataFrame(
        {
            "close": [99.0],
            "previous_day_high": [100.0],
        }
    )

    result = PreviousDayHighRecoveryDistanceFeature().transform(df)

    assert "previous_day_high_recovery_distance" in result.columns


def test_previous_day_high_recovery_distance_measures_close_below_level():
    df = pd.DataFrame(
        {
            "close": [97.5],
            "previous_day_high": [100.0],
        }
    )

    result = PreviousDayHighRecoveryDistanceFeature().transform(df)

    assert result.loc[
        0,
        "previous_day_high_recovery_distance",
    ] == pytest.approx(2.5)


@pytest.mark.parametrize(
    ("close", "previous_day_high"),
    [
        (100.0, 100.0),
        (101.0, 100.0),
        (105.0, 100.0),
    ],
)
def test_previous_day_high_recovery_distance_is_zero_without_close_below_level(
    close: float,
    previous_day_high: float,
):
    df = pd.DataFrame(
        {
            "close": [close],
            "previous_day_high": [previous_day_high],
        }
    )

    result = PreviousDayHighRecoveryDistanceFeature().transform(df)

    assert result.loc[
        0,
        "previous_day_high_recovery_distance",
    ] == pytest.approx(0.0)


def test_previous_day_high_recovery_distance_is_never_negative():
    df = pd.DataFrame(
        {
            "close": [102.0, 100.0, 97.0],
            "previous_day_high": [100.0, 100.0, 100.0],
        }
    )

    result = PreviousDayHighRecoveryDistanceFeature().transform(df)

    assert (
        result["previous_day_high_recovery_distance"].dropna() >= 0
    ).all()


@pytest.mark.parametrize(
    ("close", "previous_day_high"),
    [
        (99.0, float("nan")),
        (float("nan"), 100.0),
    ],
)
def test_previous_day_high_recovery_distance_is_missing_when_input_is_missing(
    close: float,
    previous_day_high: float,
):
    df = pd.DataFrame(
        {
            "close": [close],
            "previous_day_high": [previous_day_high],
        }
    )

    result = PreviousDayHighRecoveryDistanceFeature().transform(df)

    assert pd.isna(
        result.loc[0, "previous_day_high_recovery_distance"]
    )


def test_previous_day_high_recovery_distance_feature_does_not_mutate_input():
    df = pd.DataFrame(
        {
            "close": [99.0],
            "previous_day_high": [100.0],
        }
    )

    PreviousDayHighRecoveryDistanceFeature().transform(df)

    assert "previous_day_high_recovery_distance" not in df.columns


def test_previous_day_high_recovery_distance_feature_preserves_index():
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "close": [98.0, 101.0],
            "previous_day_high": [100.0, 100.0],
        },
        index=index,
    )

    result = PreviousDayHighRecoveryDistanceFeature().transform(df)

    pd.testing.assert_index_equal(result.index, index)


def test_previous_day_high_recovery_distance_feature_raises_when_input_is_missing():
    df = pd.DataFrame(
        {
            "close": [99.0],
        }
    )

    with pytest.raises(ValueError, match="Missing required columns"):
        PreviousDayHighRecoveryDistanceFeature().transform(df)
