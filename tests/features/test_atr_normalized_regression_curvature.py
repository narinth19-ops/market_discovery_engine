from __future__ import annotations

import pandas as pd
import pytest

from src.features.atr_normalized_regression_curvature import (
    ATRNormalizedRegressionCurvatureFeature,
)


def test_atr_normalized_regression_curvature_feature_metadata() -> None:
    feature = ATRNormalizedRegressionCurvatureFeature(
        regression_period=20,
        lag=1,
        atr_period=14,
    )

    assert feature.name == (
        "atr_normalized_regression_curvature"
    )
    assert feature.inputs == [
        "regression_curvature_20_1",
        "atr_14",
    ]
    assert feature.outputs == [
        "atr_normalized_regression_curvature_20_1_14",
    ]


def test_atr_normalized_regression_curvature_calculates_ratio() -> None:
    df = pd.DataFrame(
        {
            "regression_curvature_20_1": [
                2.0,
                -1.0,
                0.0,
            ],
            "atr_14": [
                4.0,
                2.0,
                1.0,
            ],
        }
    )

    result = ATRNormalizedRegressionCurvatureFeature(
        regression_period=20,
        lag=1,
        atr_period=14,
    ).transform(df)

    output = "atr_normalized_regression_curvature_20_1_14"

    assert result.loc[0, output] == pytest.approx(0.5)
    assert result.loc[1, output] == pytest.approx(-0.5)
    assert result.loc[2, output] == pytest.approx(0.0)


def test_atr_normalized_regression_curvature_returns_nan_for_non_positive_atr() -> None:
    df = pd.DataFrame(
        {
            "regression_curvature_20_1": [
                1.0,
                1.0,
                1.0,
            ],
            "atr_14": [
                0.0,
                -1.0,
                float("nan"),
            ],
        }
    )

    result = ATRNormalizedRegressionCurvatureFeature(
        regression_period=20,
        lag=1,
        atr_period=14,
    ).transform(df)

    output = "atr_normalized_regression_curvature_20_1_14"

    assert pd.isna(result.loc[0, output])
    assert pd.isna(result.loc[1, output])
    assert pd.isna(result.loc[2, output])


def test_atr_normalized_regression_curvature_preserves_missing_curvature() -> None:
    df = pd.DataFrame(
        {
            "regression_curvature_20_1": [
                float("nan"),
                2.0,
            ],
            "atr_14": [
                2.0,
                2.0,
            ],
        }
    )

    result = ATRNormalizedRegressionCurvatureFeature(
        regression_period=20,
        lag=1,
        atr_period=14,
    ).transform(df)

    output = "atr_normalized_regression_curvature_20_1_14"

    assert pd.isna(result.loc[0, output])
    assert result.loc[1, output] == pytest.approx(1.0)


def test_atr_normalized_regression_curvature_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {
            "regression_curvature_20_1": [1.0],
            "atr_14": [2.0],
        }
    )

    ATRNormalizedRegressionCurvatureFeature(
        regression_period=20,
        lag=1,
        atr_period=14,
    ).transform(df)

    assert (
        "atr_normalized_regression_curvature_20_1_14"
        not in df.columns
    )


@pytest.mark.parametrize(
    ("regression_period", "lag", "atr_period"),
    [
        (True, 1, 14),
        (1, 1, 14),
        (20, True, 14),
        (20, 0, 14),
        (20, -1, 14),
        (20, 1.5, 14),
        (20, "1", 14),
        (20, 1, True),
        (20, 1, 1),
        (20, 1, 1.5),
        (20, 1, "14"),
    ],
)
def test_atr_normalized_regression_curvature_rejects_invalid_parameters(
    regression_period,
    lag,
    atr_period,
) -> None:
    with pytest.raises(ValueError):
        ATRNormalizedRegressionCurvatureFeature(
            regression_period=regression_period,
            lag=lag,
            atr_period=atr_period,
        )
