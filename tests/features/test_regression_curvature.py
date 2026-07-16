from __future__ import annotations

import pandas as pd
import pytest

from src.features.regression_curvature import (
    RegressionCurvatureFeature,
)


def test_regression_curvature_feature_metadata() -> None:
    feature = RegressionCurvatureFeature(
        regression_period=20,
        lag=1,
    )

    assert feature.name == "regression_curvature"
    assert feature.inputs == [
        "linear_regression_slope_20",
    ]
    assert feature.outputs == [
        "regression_curvature_20_1",
    ]


def test_regression_curvature_calculates_positive_change() -> None:
    df = pd.DataFrame(
        {
            "linear_regression_slope_20": [
                1.0,
                2.0,
                4.0,
            ]
        }
    )

    result = RegressionCurvatureFeature(
        regression_period=20,
        lag=1,
    ).transform(df)

    output = "regression_curvature_20_1"

    assert pd.isna(result.loc[0, output])
    assert result.loc[1, output] == pytest.approx(1.0)
    assert result.loc[2, output] == pytest.approx(2.0)


def test_regression_curvature_calculates_negative_change() -> None:
    df = pd.DataFrame(
        {
            "linear_regression_slope_20": [
                3.0,
                2.0,
            ]
        }
    )

    result = RegressionCurvatureFeature(
        regression_period=20,
        lag=1,
    ).transform(df)

    assert result.loc[
        1,
        "regression_curvature_20_1",
    ] == pytest.approx(-1.0)


def test_regression_curvature_is_zero_when_slope_is_constant() -> None:
    df = pd.DataFrame(
        {
            "linear_regression_slope_20": [
                2.0,
                2.0,
            ]
        }
    )

    result = RegressionCurvatureFeature(
        regression_period=20,
        lag=1,
    ).transform(df)

    assert result.loc[
        1,
        "regression_curvature_20_1",
    ] == pytest.approx(0.0)


def test_regression_curvature_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {
            "linear_regression_slope_20": [1.0, 2.0],
        }
    )

    RegressionCurvatureFeature(
        regression_period=20,
        lag=1,
    ).transform(df)

    assert "regression_curvature_20_1" not in df.columns


@pytest.mark.parametrize(
    ("regression_period", "lag"),
    [
        (True, 1),
        (1, 1),
        (20, True),
        (20, 0),
        (20, -1),
        (20, 1.5),
        (20, "1"),
    ],
)
def test_regression_curvature_rejects_invalid_parameters(
    regression_period,
    lag,
) -> None:
    with pytest.raises(ValueError):
        RegressionCurvatureFeature(
            regression_period=regression_period,
            lag=lag,
        )
