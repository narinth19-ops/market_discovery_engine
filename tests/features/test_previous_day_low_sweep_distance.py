from __future__ import annotations

import pandas as pd
import pytest

from src.features.previous_day_low_sweep_distance import (
    PreviousDayLowSweepDistanceFeature,
)


def test_previous_day_low_sweep_distance_feature_metadata():
    feature = PreviousDayLowSweepDistanceFeature()

    assert feature.name == "previous_day_low_sweep_distance"
    assert feature.inputs == ["low", "previous_day_low"]
    assert feature.outputs == ["previous_day_low_sweep_distance"]


def test_previous_day_low_sweep_distance_feature_adds_output_column():
    df = pd.DataFrame(
        {
            "low": [98.0],
            "previous_day_low": [100.0],
        }
    )

    result = PreviousDayLowSweepDistanceFeature().transform(df)

    assert "previous_day_low_sweep_distance" in result.columns


def test_previous_day_low_sweep_distance_measures_penetration_below_level():
    df = pd.DataFrame(
        {
            "low": [97.5],
            "previous_day_low": [100.0],
        }
    )

    result = PreviousDayLowSweepDistanceFeature().transform(df)

    assert result.loc[
        0,
        "previous_day_low_sweep_distance",
    ] == pytest.approx(2.5)


@pytest.mark.parametrize(
    ("low", "previous_day_low"),
    [
        (100.0, 100.0),
        (101.0, 100.0),
        (105.0, 100.0),
    ],
)
def test_previous_day_low_sweep_distance_is_zero_without_penetration(
    low: float,
    previous_day_low: float,
):
    df = pd.DataFrame(
        {
            "low": [low],
            "previous_day_low": [previous_day_low],
        }
    )

    result = PreviousDayLowSweepDistanceFeature().transform(df)

    assert result.loc[
        0,
        "previous_day_low_sweep_distance",
    ] == pytest.approx(0.0)


def test_previous_day_low_sweep_distance_is_never_negative():
    df = pd.DataFrame(
        {
            "low": [102.0, 100.0, 97.0],
            "previous_day_low": [100.0, 100.0, 100.0],
        }
    )

    result = PreviousDayLowSweepDistanceFeature().transform(df)

    assert (
        result["previous_day_low_sweep_distance"].dropna() >= 0
    ).all()


@pytest.mark.parametrize(
    ("low", "previous_day_low"),
    [
        (99.0, float("nan")),
        (float("nan"), 100.0),
    ],
)
def test_previous_day_low_sweep_distance_is_missing_when_input_is_missing(
    low: float,
    previous_day_low: float,
):
    df = pd.DataFrame(
        {
            "low": [low],
            "previous_day_low": [previous_day_low],
        }
    )

    result = PreviousDayLowSweepDistanceFeature().transform(df)

    assert pd.isna(
        result.loc[0, "previous_day_low_sweep_distance"]
    )


def test_previous_day_low_sweep_distance_feature_does_not_mutate_input():
    df = pd.DataFrame(
        {
            "low": [98.0],
            "previous_day_low": [100.0],
        }
    )

    PreviousDayLowSweepDistanceFeature().transform(df)

    assert "previous_day_low_sweep_distance" not in df.columns


def test_previous_day_low_sweep_distance_feature_preserves_index():
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "low": [98.0, 101.0],
            "previous_day_low": [100.0, 100.0],
        },
        index=index,
    )

    result = PreviousDayLowSweepDistanceFeature().transform(df)

    pd.testing.assert_index_equal(result.index, index)


def test_previous_day_low_sweep_distance_feature_raises_when_input_is_missing():
    df = pd.DataFrame(
        {
            "low": [98.0],
        }
    )

    with pytest.raises(ValueError, match="Missing required columns"):
        PreviousDayLowSweepDistanceFeature().transform(df)
