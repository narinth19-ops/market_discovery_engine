from __future__ import annotations

import pandas as pd
import pytest

from src.features.trend_efficiency_ratio import (
    TrendEfficiencyRatioFeature,
)


def test_trend_efficiency_ratio_feature_metadata() -> None:
    feature = TrendEfficiencyRatioFeature(period=3)

    assert feature.name == "trend_efficiency_ratio"
    assert feature.inputs == ["close"]
    assert feature.outputs == [
        "trend_efficiency_ratio_3",
    ]


def test_trend_efficiency_ratio_is_one_for_monotonic_increase() -> None:
    df = pd.DataFrame(
        {
            "close": [10.0, 11.0, 12.0, 13.0],
        }
    )

    result = TrendEfficiencyRatioFeature(period=3).transform(df)

    output = "trend_efficiency_ratio_3"

    assert pd.isna(result.loc[0, output])
    assert pd.isna(result.loc[1, output])
    assert result.loc[2, output] == pytest.approx(1.0)
    assert result.loc[3, output] == pytest.approx(1.0)


def test_trend_efficiency_ratio_is_one_for_monotonic_decrease() -> None:
    df = pd.DataFrame(
        {
            "close": [13.0, 12.0, 11.0, 10.0],
        }
    )

    result = TrendEfficiencyRatioFeature(period=3).transform(df)

    output = "trend_efficiency_ratio_3"

    assert result.loc[2, output] == pytest.approx(1.0)
    assert result.loc[3, output] == pytest.approx(1.0)


def test_trend_efficiency_ratio_is_less_than_one_for_zigzag() -> None:
    df = pd.DataFrame(
        {
            "close": [10.0, 12.0, 10.0],
        }
    )

    result = TrendEfficiencyRatioFeature(period=3).transform(df)

    assert result.loc[
        2,
        "trend_efficiency_ratio_3",
    ] == pytest.approx(0.0)


def test_trend_efficiency_ratio_is_zero_for_constant_series() -> None:
    df = pd.DataFrame(
        {
            "close": [10.0, 10.0, 10.0],
        }
    )

    result = TrendEfficiencyRatioFeature(period=3).transform(df)

    assert result.loc[
        2,
        "trend_efficiency_ratio_3",
    ] == pytest.approx(0.0)


def test_trend_efficiency_ratio_is_missing_when_window_contains_missing_value() -> None:
    df = pd.DataFrame(
        {
            "close": [
                10.0,
                float("nan"),
                12.0,
            ]
        }
    )

    result = TrendEfficiencyRatioFeature(period=3).transform(df)

    assert pd.isna(
        result.loc[
            2,
            "trend_efficiency_ratio_3",
        ]
    )


def test_trend_efficiency_ratio_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {
            "close": [10.0, 11.0, 12.0],
        }
    )

    TrendEfficiencyRatioFeature(period=3).transform(df)

    assert "trend_efficiency_ratio_3" not in df.columns


def test_trend_efficiency_ratio_preserves_index() -> None:
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
            "2026-01-02 12:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "close": [10.0, 11.0, 12.0],
        },
        index=index,
    )

    result = TrendEfficiencyRatioFeature(period=3).transform(df)

    pd.testing.assert_index_equal(
        result.index,
        index,
    )


def test_trend_efficiency_ratio_raises_when_close_is_missing() -> None:
    df = pd.DataFrame(
        {
            "open": [10.0],
        }
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        TrendEfficiencyRatioFeature(period=3).transform(df)


@pytest.mark.parametrize(
    "period",
    [
        True,
        1,
        0,
        -1,
        2.5,
        "3",
    ],
)
def test_trend_efficiency_ratio_rejects_invalid_period(
    period,
) -> None:
    with pytest.raises(
        ValueError,
        match="period must be an integer greater than or equal to 2",
    ):
        TrendEfficiencyRatioFeature(period=period)
