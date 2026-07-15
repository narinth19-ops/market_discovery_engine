from __future__ import annotations

import pandas as pd
import pytest

from src.features.lower_wick import LowerWickFeature


def test_lower_wick_feature_metadata():
    feature = LowerWickFeature()

    assert feature.name == "lower_wick"
    assert feature.inputs == ["open", "low", "close"]
    assert feature.outputs == ["lower_wick"]


def test_lower_wick_feature_adds_output_column():
    df = pd.DataFrame(
        {
            "open": [105.0],
            "low": [95.0],
            "close": [100.0],
        }
    )

    result = LowerWickFeature().transform(df)

    assert "lower_wick" in result.columns


@pytest.mark.parametrize(
    ("open_price", "low", "close", "expected"),
    [
        (100.0, 90.0, 95.0, 5.0),
        (95.0, 90.0, 100.0, 5.0),
        (100.0, 90.0, 90.0, 0.0),
        (90.0, 90.0, 100.0, 0.0),
    ],
)
def test_lower_wick_feature_calculates_body_bottom_minus_low(
    open_price: float,
    low: float,
    close: float,
    expected: float,
):
    df = pd.DataFrame(
        {
            "open": [open_price],
            "low": [low],
            "close": [close],
        }
    )

    result = LowerWickFeature().transform(df)

    assert result.loc[0, "lower_wick"] == pytest.approx(expected)


@pytest.mark.parametrize(
    ("open_price", "low", "close"),
    [
        (float("nan"), 90.0, 95.0),
        (100.0, float("nan"), 95.0),
        (100.0, 90.0, float("nan")),
    ],
)
def test_lower_wick_feature_keeps_missing_inputs_as_missing(
    open_price: float,
    low: float,
    close: float,
):
    df = pd.DataFrame(
        {
            "open": [open_price],
            "low": [low],
            "close": [close],
        }
    )

    result = LowerWickFeature().transform(df)

    assert pd.isna(result.loc[0, "lower_wick"])


def test_lower_wick_feature_exposes_invalid_negative_wick():
    df = pd.DataFrame(
        {
            "open": [100.0],
            "low": [101.0],
            "close": [105.0],
        }
    )

    result = LowerWickFeature().transform(df)

    assert result.loc[0, "lower_wick"] == pytest.approx(-1.0)


def test_lower_wick_feature_does_not_mutate_input():
    df = pd.DataFrame(
        {
            "open": [100.0],
            "low": [90.0],
            "close": [95.0],
        }
    )

    LowerWickFeature().transform(df)

    assert "lower_wick" not in df.columns


def test_lower_wick_feature_preserves_index():
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "open": [100.0, 105.0],
            "low": [90.0, 100.0],
            "close": [95.0, 102.0],
        },
        index=index,
    )

    result = LowerWickFeature().transform(df)

    pd.testing.assert_index_equal(result.index, index)


@pytest.mark.parametrize(
    "columns",
    [
        {
            "open": [100.0],
            "low": [90.0],
        },
        {
            "open": [100.0],
            "close": [95.0],
        },
        {
            "low": [90.0],
            "close": [95.0],
        },
    ],
)
def test_lower_wick_feature_raises_when_input_is_missing(
    columns: dict[str, list[float]],
):
    df = pd.DataFrame(columns)

    with pytest.raises(ValueError, match="Missing required columns"):
        LowerWickFeature().transform(df)
