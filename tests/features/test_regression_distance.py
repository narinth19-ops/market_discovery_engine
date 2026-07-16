from __future__ import annotations

import pandas as pd
import pytest

from src.features.regression_distance import (
    RegressionDistanceFeature,
)


def test_regression_distance_feature_metadata() -> None:
    feature = RegressionDistanceFeature(period=3)

    assert feature.name == "regression_distance"
    assert feature.inputs == ["close"]
    assert feature.outputs == [
        "regression_distance_3",
    ]


def test_regression_distance_is_zero_for_perfect_increasing_line() -> None:
    df = pd.DataFrame(
        {"close": [10.0, 12.0, 14.0, 16.0]}
    )

    result = RegressionDistanceFeature(period=3).transform(df)

    output = "regression_distance_3"

    assert pd.isna(result.loc[0, output])
    assert pd.isna(result.loc[1, output])
    assert result.loc[2, output] == pytest.approx(0.0)
    assert result.loc[3, output] == pytest.approx(0.0)


def test_regression_distance_is_zero_for_perfect_decreasing_line() -> None:
    df = pd.DataFrame(
        {"close": [16.0, 13.0, 10.0, 7.0]}
    )

    result = RegressionDistanceFeature(period=3).transform(df)

    assert result.loc[
        2,
        "regression_distance_3",
    ] == pytest.approx(0.0)


def test_regression_distance_is_zero_for_constant_series() -> None:
    df = pd.DataFrame(
        {"close": [5.0, 5.0, 5.0]}
    )

    result = RegressionDistanceFeature(period=3).transform(df)

    assert result.loc[
        2,
        "regression_distance_3",
    ] == pytest.approx(0.0)


def test_regression_distance_is_positive_above_regression_line() -> None:
    df = pd.DataFrame(
        {"close": [1.0, 2.0, 4.0]}
    )

    result = RegressionDistanceFeature(period=3).transform(df)

    assert result.loc[
        2,
        "regression_distance_3",
    ] > 0.0


def test_regression_distance_is_negative_below_regression_line() -> None:
    df = pd.DataFrame(
        {"close": [1.0, 3.0, 2.0]}
    )

    result = RegressionDistanceFeature(period=3).transform(df)

    assert result.loc[
        2,
        "regression_distance_3",
    ] < 0.0


def test_regression_distance_is_missing_for_window_with_missing_value() -> None:
    df = pd.DataFrame(
        {
            "close": [
                10.0,
                float("nan"),
                14.0,
            ]
        }
    )

    result = RegressionDistanceFeature(period=3).transform(df)

    assert pd.isna(
        result.loc[
            2,
            "regression_distance_3",
        ]
    )


def test_regression_distance_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {"close": [10.0, 11.0, 12.0]}
    )

    RegressionDistanceFeature(period=3).transform(df)

    assert "regression_distance_3" not in df.columns


def test_regression_distance_preserves_index() -> None:
    index = pd.date_range(
        "2026-01-01",
        periods=3,
        freq="h",
    )

    df = pd.DataFrame(
        {"close": [10.0, 11.0, 12.0]},
        index=index,
    )

    result = RegressionDistanceFeature(period=3).transform(df)

    pd.testing.assert_index_equal(result.index, index)


def test_regression_distance_raises_when_close_is_missing() -> None:
    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        RegressionDistanceFeature(period=3).transform(
            pd.DataFrame({"open": [10.0]})
        )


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
def test_regression_distance_rejects_invalid_period(period) -> None:
    with pytest.raises(
        ValueError,
        match="period must be an integer greater than or equal to 2",
    ):
        RegressionDistanceFeature(period=period)
