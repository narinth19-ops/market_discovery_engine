from __future__ import annotations

import pandas as pd
import pytest

from src.features.upper_wick_ratio import UpperWickRatioFeature


def test_upper_wick_ratio_feature_metadata():
    feature = UpperWickRatioFeature()

    assert feature.name == "upper_wick_ratio"
    assert feature.inputs == ["upper_wick", "candle_range"]
    assert feature.outputs == ["upper_wick_ratio"]


def test_upper_wick_ratio_feature_adds_output_column():
    df = pd.DataFrame(
        {
            "upper_wick": [2.0],
            "candle_range": [10.0],
        }
    )

    result = UpperWickRatioFeature().transform(df)

    assert "upper_wick_ratio" in result.columns


@pytest.mark.parametrize(
    ("upper_wick", "candle_range", "expected"),
    [
        (2.0, 10.0, 0.2),
        (0.0, 10.0, 0.0),
        (10.0, 10.0, 1.0),
        (12.0, 10.0, 1.2),
        (-1.0, 10.0, -0.1),
    ],
)
def test_upper_wick_ratio_feature_calculates_ratio_without_clipping(
    upper_wick: float,
    candle_range: float,
    expected: float,
):
    df = pd.DataFrame(
        {
            "upper_wick": [upper_wick],
            "candle_range": [candle_range],
        }
    )

    result = UpperWickRatioFeature().transform(df)

    assert result.loc[0, "upper_wick_ratio"] == pytest.approx(expected)


@pytest.mark.parametrize(
    ("upper_wick", "candle_range"),
    [
        (2.0, 0.0),
        (2.0, -1.0),
        (float("nan"), 10.0),
        (2.0, float("nan")),
    ],
)
def test_upper_wick_ratio_feature_is_missing_when_ratio_is_not_defined(
    upper_wick: float,
    candle_range: float,
):
    df = pd.DataFrame(
        {
            "upper_wick": [upper_wick],
            "candle_range": [candle_range],
        }
    )

    result = UpperWickRatioFeature().transform(df)

    assert pd.isna(result.loc[0, "upper_wick_ratio"])


def test_upper_wick_ratio_feature_does_not_mutate_input():
    df = pd.DataFrame(
        {
            "upper_wick": [2.0],
            "candle_range": [10.0],
        }
    )

    UpperWickRatioFeature().transform(df)

    assert "upper_wick_ratio" not in df.columns


def test_upper_wick_ratio_feature_preserves_index():
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "upper_wick": [2.0, 1.0],
            "candle_range": [10.0, 5.0],
        },
        index=index,
    )

    result = UpperWickRatioFeature().transform(df)

    pd.testing.assert_index_equal(result.index, index)


@pytest.mark.parametrize(
    "columns",
    [
        {"upper_wick": [2.0]},
        {"candle_range": [10.0]},
    ],
)
def test_upper_wick_ratio_feature_raises_when_input_is_missing(
    columns: dict[str, list[float]],
):
    df = pd.DataFrame(columns)

    with pytest.raises(ValueError, match="Missing required columns"):
        UpperWickRatioFeature().transform(df)
