from __future__ import annotations

import pandas as pd
import pytest

from src.features.regression_residual_volatility import (
    RegressionResidualVolatilityFeature,
)


def test_regression_residual_volatility_feature_metadata() -> None:
    feature = RegressionResidualVolatilityFeature(period=3)

    assert feature.name == "regression_residual_volatility"
    assert feature.inputs == ["close"]
    assert feature.outputs == [
        "regression_residual_volatility_3",
    ]


def test_regression_residual_volatility_is_zero_for_perfect_line() -> None:
    df = pd.DataFrame(
        {"close": [10.0, 12.0, 14.0]}
    )

    result = RegressionResidualVolatilityFeature(
        period=3
    ).transform(df)

    assert result.loc[
        2,
        "regression_residual_volatility_3",
    ] == pytest.approx(0.0)


def test_regression_residual_volatility_is_zero_for_constant_series() -> None:
    df = pd.DataFrame(
        {"close": [5.0, 5.0, 5.0]}
    )

    result = RegressionResidualVolatilityFeature(
        period=3
    ).transform(df)

    assert result.loc[
        2,
        "regression_residual_volatility_3",
    ] == pytest.approx(0.0)


def test_regression_residual_volatility_is_positive_for_noisy_series() -> None:
    df = pd.DataFrame(
        {"close": [1.0, 2.0, 4.0]}
    )

    result = RegressionResidualVolatilityFeature(
        period=3
    ).transform(df)

    assert result.loc[
        2,
        "regression_residual_volatility_3",
    ] > 0.0


def test_regression_residual_volatility_is_missing_when_window_contains_missing_value() -> None:
    df = pd.DataFrame(
        {
            "close": [
                10.0,
                float("nan"),
                14.0,
            ]
        }
    )

    result = RegressionResidualVolatilityFeature(
        period=3
    ).transform(df)

    assert pd.isna(
        result.loc[
            2,
            "regression_residual_volatility_3",
        ]
    )


def test_regression_residual_volatility_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {"close": [10.0, 11.0, 12.0]}
    )

    RegressionResidualVolatilityFeature(
        period=3
    ).transform(df)

    assert (
        "regression_residual_volatility_3"
        not in df.columns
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
def test_regression_residual_volatility_rejects_invalid_period(
    period,
) -> None:
    with pytest.raises(
        ValueError,
        match="period must be an integer greater than or equal to 2",
    ):
        RegressionResidualVolatilityFeature(
            period=period
        )
