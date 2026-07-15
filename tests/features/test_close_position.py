from __future__ import annotations

import pandas as pd
import pytest

from src.features.close_position import ClosePositionFeature


def test_close_position_feature_metadata():
    feature = ClosePositionFeature()

    assert feature.name == "close_position"
    assert feature.inputs == ["close", "low", "candle_range"]
    assert feature.outputs == ["close_position"]


def test_close_position_feature_adds_output_column():
    df = pd.DataFrame(
        {
            "close": [105.0],
            "low": [100.0],
            "candle_range": [10.0],
        }
    )

    result = ClosePositionFeature().transform(df)

    assert "close_position" in result.columns


@pytest.mark.parametrize(
    ("close", "low", "candle_range", "expected"),
    [
        (100.0, 100.0, 10.0, 0.0),
        (105.0, 100.0, 10.0, 0.5),
        (110.0, 100.0, 10.0, 1.0),
        (112.0, 100.0, 10.0, 1.2),
        (98.0, 100.0, 10.0, -0.2),
    ],
)
def test_close_position_feature_calculates_ratio_without_clipping(
    close: float,
    low: float,
    candle_range: float,
    expected: float,
):
    df = pd.DataFrame(
        {
            "close": [close],
            "low": [low],
            "candle_range": [candle_range],
        }
    )

    result = ClosePositionFeature().transform(df)

    assert result.loc[0, "close_position"] == pytest.approx(expected)


@pytest.mark.parametrize(
    ("close", "low", "candle_range"),
    [
        (105.0, 100.0, 0.0),
        (105.0, 100.0, -1.0),
        (float("nan"), 100.0, 10.0),
        (105.0, float("nan"), 10.0),
        (105.0, 100.0, float("nan")),
    ],
)
def test_close_position_feature_is_missing_when_ratio_is_not_defined(
    close: float,
    low: float,
    candle_range: float,
):
    df = pd.DataFrame(
        {
            "close": [close],
            "low": [low],
            "candle_range": [candle_range],
        }
    )

    result = ClosePositionFeature().transform(df)

    assert pd.isna(result.loc[0, "close_position"])


def test_close_position_feature_does_not_mutate_input():
    df = pd.DataFrame(
        {
            "close": [105.0],
            "low": [100.0],
            "candle_range": [10.0],
        }
    )

    ClosePositionFeature().transform(df)

    assert "close_position" not in df.columns


def test_close_position_feature_preserves_index():
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "close": [105.0, 108.0],
            "low": [100.0, 103.0],
            "candle_range": [10.0, 5.0],
        },
        index=index,
    )

    result = ClosePositionFeature().transform(df)

    pd.testing.assert_index_equal(result.index, index)


@pytest.mark.parametrize(
    "columns",
    [
        {
            "close": [105.0],
            "low": [100.0],
        },
        {
            "close": [105.0],
            "candle_range": [10.0],
        },
        {
            "low": [100.0],
            "candle_range": [10.0],
        },
    ],
)
def test_close_position_feature_raises_when_input_is_missing(
    columns: dict[str, list[float]],
):
    df = pd.DataFrame(columns)

    with pytest.raises(ValueError, match="Missing required columns"):
        ClosePositionFeature().transform(df)
