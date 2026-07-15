from __future__ import annotations

import pandas as pd
import pytest

from src.features.previous_day_high_sweep_distance import (
    PreviousDayHighSweepDistanceFeature,
)


def test_previous_day_high_sweep_distance_feature_metadata():
    feature = PreviousDayHighSweepDistanceFeature()

    assert feature.name == "previous_day_high_sweep_distance"
    assert feature.inputs == ["high", "previous_day_high"]
    assert feature.outputs == ["previous_day_high_sweep_distance"]


def test_previous_day_high_sweep_distance_feature_adds_output_column():
    df = pd.DataFrame(
        {
            "high": [102.0],
            "previous_day_high": [100.0],
        }
    )

    result = PreviousDayHighSweepDistanceFeature().transform(df)

    assert "previous_day_high_sweep_distance" in result.columns


def test_previous_day_high_sweep_distance_measures_penetration_above_level():
    df = pd.DataFrame(
        {
            "high": [102.5],
            "previous_day_high": [100.0],
        }
    )

    result = PreviousDayHighSweepDistanceFeature().transform(df)

    assert result.loc[
        0,
        "previous_day_high_sweep_distance",
    ] == pytest.approx(2.5)


@pytest.mark.parametrize(
    ("high", "previous_day_high"),
    [
        (100.0, 100.0),
        (99.0, 100.0),
        (95.0, 100.0),
    ],
)
def test_previous_day_high_sweep_distance_is_zero_without_penetration(
    high: float,
    previous_day_high: float,
):
    df = pd.DataFrame(
        {
            "high": [high],
            "previous_day_high": [previous_day_high],
        }
    )

    result = PreviousDayHighSweepDistanceFeature().transform(df)

    assert result.loc[
        0,
        "previous_day_high_sweep_distance",
    ] == pytest.approx(0.0)


def test_previous_day_high_sweep_distance_is_never_negative():
    df = pd.DataFrame(
        {
            "high": [98.0, 100.0, 103.0],
            "previous_day_high": [100.0, 100.0, 100.0],
        }
    )

    result = PreviousDayHighSweepDistanceFeature().transform(df)

    assert (
        result["previous_day_high_sweep_distance"].dropna() >= 0
    ).all()


@pytest.mark.parametrize(
    ("high", "previous_day_high"),
    [
        (101.0, float("nan")),
        (float("nan"), 100.0),
    ],
)
def test_previous_day_high_sweep_distance_is_missing_when_input_is_missing(
    high: float,
    previous_day_high: float,
):
    df = pd.DataFrame(
        {
            "high": [high],
            "previous_day_high": [previous_day_high],
        }
    )

    result = PreviousDayHighSweepDistanceFeature().transform(df)

    assert pd.isna(
        result.loc[0, "previous_day_high_sweep_distance"]
    )


def test_previous_day_high_sweep_distance_feature_does_not_mutate_input():
    df = pd.DataFrame(
        {
            "high": [102.0],
            "previous_day_high": [100.0],
        }
    )

    PreviousDayHighSweepDistanceFeature().transform(df)

    assert "previous_day_high_sweep_distance" not in df.columns


def test_previous_day_high_sweep_distance_feature_preserves_index():
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "high": [102.0, 99.0],
            "previous_day_high": [100.0, 100.0],
        },
        index=index,
    )

    result = PreviousDayHighSweepDistanceFeature().transform(df)

    pd.testing.assert_index_equal(result.index, index)


def test_previous_day_high_sweep_distance_feature_raises_when_input_is_missing():
    df = pd.DataFrame(
        {
            "high": [102.0],
        }
    )

    with pytest.raises(ValueError, match="Missing required columns"):
        PreviousDayHighSweepDistanceFeature().transform(df)
