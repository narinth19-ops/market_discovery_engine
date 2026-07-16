from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.features.rolling_regression_r_squared import (
    RollingRegressionRSquaredFeature,
)


def test_metadata() -> None:
    feature = RollingRegressionRSquaredFeature(period=3)

    assert feature.name == "rolling_regression_r_squared"
    assert feature.inputs == ["close"]
    assert feature.outputs == [
        "rolling_regression_r_squared_3",
    ]


def test_perfect_increasing_line() -> None:
    df = pd.DataFrame({"close": [1.0, 2.0, 3.0, 4.0]})

    result = RollingRegressionRSquaredFeature(
        period=3,
    ).transform(df)

    output = "rolling_regression_r_squared_3"

    assert pd.isna(result.loc[0, output])
    assert pd.isna(result.loc[1, output])
    assert result.loc[2, output] == pytest.approx(1.0)
    assert result.loc[3, output] == pytest.approx(1.0)


def test_perfect_decreasing_line() -> None:
    df = pd.DataFrame({"close": [4.0, 3.0, 2.0, 1.0]})

    result = RollingRegressionRSquaredFeature(
        period=3,
    ).transform(df)

    assert result.loc[
        2,
        "rolling_regression_r_squared_3",
    ] == pytest.approx(1.0)


def test_constant_window_returns_zero() -> None:
    df = pd.DataFrame({"close": [5.0, 5.0, 5.0]})

    result = RollingRegressionRSquaredFeature(
        period=3,
    ).transform(df)

    assert result.loc[
        2,
        "rolling_regression_r_squared_3",
    ] == pytest.approx(0.0)


def test_noisy_window_is_less_than_one() -> None:
    df = pd.DataFrame(
        {
            "close": [
                1.0,
                2.2,
                2.8,
                4.1,
            ]
        }
    )

    result = RollingRegressionRSquaredFeature(
        period=4,
    ).transform(df)

    value = result.loc[
        3,
        "rolling_regression_r_squared_4",
    ]

    assert 0.0 <= value < 1.0


def test_window_with_missing_value_returns_nan() -> None:
    df = pd.DataFrame(
        {
            "close": [
                1.0,
                np.nan,
                3.0,
            ]
        }
    )

    result = RollingRegressionRSquaredFeature(
        period=3,
    ).transform(df)

    assert pd.isna(
        result.loc[
            2,
            "rolling_regression_r_squared_3",
        ]
    )


def test_does_not_mutate_input() -> None:
    df = pd.DataFrame({"close": [1.0, 2.0, 3.0]})

    RollingRegressionRSquaredFeature(
        period=3,
    ).transform(df)

    assert (
        "rolling_regression_r_squared_3"
        not in df.columns
    )


def test_preserves_index() -> None:
    index = pd.date_range(
        "2026-01-01",
        periods=3,
        freq="h",
    )

    df = pd.DataFrame(
        {"close": [1.0, 2.0, 3.0]},
        index=index,
    )

    result = RollingRegressionRSquaredFeature(
        period=3,
    ).transform(df)

    pd.testing.assert_index_equal(
        result.index,
        index,
    )


def test_missing_close_raises() -> None:
    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        RollingRegressionRSquaredFeature(
            period=3,
        ).transform(
            pd.DataFrame({"open": [1.0]})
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
def test_invalid_period(period) -> None:
    with pytest.raises(
        ValueError,
        match="period must be an integer greater than or equal to 2",
    ):
        RollingRegressionRSquaredFeature(
            period=period,
        )
