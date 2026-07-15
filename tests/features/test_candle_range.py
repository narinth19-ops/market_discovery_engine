from __future__ import annotations

import pandas as pd
import pytest

from src.features.candle_range import CandleRangeFeature


def test_candle_range_feature_metadata():
    feature = CandleRangeFeature()

    assert feature.name == "candle_range"
    assert feature.inputs == ["high", "low"]
    assert feature.outputs == ["candle_range"]


def test_candle_range_feature_adds_output_column():
    df = pd.DataFrame(
        {
            "high": [105.0],
            "low": [100.0],
        }
    )

    result = CandleRangeFeature().transform(df)

    assert "candle_range" in result.columns


def test_candle_range_feature_calculates_high_minus_low():
    df = pd.DataFrame(
        {
            "high": [105.5, 110.0],
            "low": [100.0, 107.5],
        }
    )

    result = CandleRangeFeature().transform(df)

    assert result.loc[0, "candle_range"] == pytest.approx(5.5)
    assert result.loc[1, "candle_range"] == pytest.approx(2.5)


def test_candle_range_feature_supports_zero_range_bar():
    df = pd.DataFrame(
        {
            "high": [100.0],
            "low": [100.0],
        }
    )

    result = CandleRangeFeature().transform(df)

    assert result.loc[0, "candle_range"] == pytest.approx(0.0)


@pytest.mark.parametrize(
    ("high", "low"),
    [
        (float("nan"), 100.0),
        (105.0, float("nan")),
    ],
)
def test_candle_range_feature_keeps_missing_inputs_as_missing(
    high: float,
    low: float,
):
    df = pd.DataFrame(
        {
            "high": [high],
            "low": [low],
        }
    )

    result = CandleRangeFeature().transform(df)

    assert pd.isna(result.loc[0, "candle_range"])


def test_candle_range_feature_exposes_invalid_negative_range():
    df = pd.DataFrame(
        {
            "high": [99.0],
            "low": [100.0],
        }
    )

    result = CandleRangeFeature().transform(df)

    assert result.loc[0, "candle_range"] == pytest.approx(-1.0)


def test_candle_range_feature_does_not_mutate_input():
    df = pd.DataFrame(
        {
            "high": [105.0],
            "low": [100.0],
        }
    )

    CandleRangeFeature().transform(df)

    assert "candle_range" not in df.columns


def test_candle_range_feature_preserves_index():
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "high": [105.0, 107.0],
            "low": [100.0, 103.0],
        },
        index=index,
    )

    result = CandleRangeFeature().transform(df)

    pd.testing.assert_index_equal(result.index, index)


@pytest.mark.parametrize(
    "columns",
    [
        {"high": [105.0]},
        {"low": [100.0]},
    ],
)
def test_candle_range_feature_raises_when_input_is_missing(
    columns: dict[str, list[float]],
):
    df = pd.DataFrame(columns)

    with pytest.raises(ValueError, match="Missing required columns"):
        CandleRangeFeature().transform(df)
