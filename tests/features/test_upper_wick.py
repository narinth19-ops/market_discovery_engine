from __future__ import annotations

import pandas as pd
import pytest

from src.features.upper_wick import UpperWickFeature


def test_upper_wick_feature_metadata():
    feature = UpperWickFeature()

    assert feature.name == "upper_wick"
    assert feature.inputs == ["open", "high", "close"]
    assert feature.outputs == ["upper_wick"]


def test_upper_wick_feature_adds_output_column():
    df = pd.DataFrame(
        {
            "open": [100.0],
            "high": [110.0],
            "close": [105.0],
        }
    )

    result = UpperWickFeature().transform(df)

    assert "upper_wick" in result.columns


@pytest.mark.parametrize(
    ("open_price", "high", "close", "expected"),
    [
        (100.0, 110.0, 105.0, 5.0),
        (105.0, 110.0, 100.0, 5.0),
        (100.0, 110.0, 110.0, 0.0),
        (110.0, 110.0, 100.0, 0.0),
    ],
)
def test_upper_wick_feature_calculates_high_minus_body_top(
    open_price: float,
    high: float,
    close: float,
    expected: float,
):
    df = pd.DataFrame(
        {
            "open": [open_price],
            "high": [high],
            "close": [close],
        }
    )

    result = UpperWickFeature().transform(df)

    assert result.loc[0, "upper_wick"] == pytest.approx(expected)


@pytest.mark.parametrize(
    ("open_price", "high", "close"),
    [
        (float("nan"), 110.0, 105.0),
        (100.0, float("nan"), 105.0),
        (100.0, 110.0, float("nan")),
    ],
)
def test_upper_wick_feature_keeps_missing_inputs_as_missing(
    open_price: float,
    high: float,
    close: float,
):
    df = pd.DataFrame(
        {
            "open": [open_price],
            "high": [high],
            "close": [close],
        }
    )

    result = UpperWickFeature().transform(df)

    assert pd.isna(result.loc[0, "upper_wick"])


def test_upper_wick_feature_exposes_invalid_negative_wick():
    df = pd.DataFrame(
        {
            "open": [105.0],
            "high": [104.0],
            "close": [100.0],
        }
    )

    result = UpperWickFeature().transform(df)

    assert result.loc[0, "upper_wick"] == pytest.approx(-1.0)


def test_upper_wick_feature_does_not_mutate_input():
    df = pd.DataFrame(
        {
            "open": [100.0],
            "high": [110.0],
            "close": [105.0],
        }
    )

    UpperWickFeature().transform(df)

    assert "upper_wick" not in df.columns


def test_upper_wick_feature_preserves_index():
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "open": [100.0, 105.0],
            "high": [110.0, 108.0],
            "close": [105.0, 102.0],
        },
        index=index,
    )

    result = UpperWickFeature().transform(df)

    pd.testing.assert_index_equal(result.index, index)


@pytest.mark.parametrize(
    "columns",
    [
        {
            "open": [100.0],
            "high": [110.0],
        },
        {
            "open": [100.0],
            "close": [105.0],
        },
        {
            "high": [110.0],
            "close": [105.0],
        },
    ],
)
def test_upper_wick_feature_raises_when_input_is_missing(
    columns: dict[str, list[float]],
):
    df = pd.DataFrame(columns)

    with pytest.raises(ValueError, match="Missing required columns"):
        UpperWickFeature().transform(df)
