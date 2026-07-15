from __future__ import annotations

import pandas as pd
import pytest

from src.features.atr_normalized_regression_slope import (
    ATRNormalizedRegressionSlopeFeature,
)


def test_atr_normalized_regression_slope_feature_metadata() -> None:
    feature = ATRNormalizedRegressionSlopeFeature(
        regression_period=20,
        atr_period=14,
    )

    assert feature.name == "atr_normalized_regression_slope"
    assert feature.inputs == [
        "linear_regression_slope_20",
        "atr_14",
    ]
    assert feature.outputs == [
        "atr_normalized_regression_slope_20_14",
    ]


def test_atr_normalized_regression_slope_calculates_signed_value() -> None:
    df = pd.DataFrame(
        {
            "linear_regression_slope_20": [
                4.0,
                -3.0,
                0.0,
            ],
            "atr_14": [
                2.0,
                1.5,
                5.0,
            ],
        }
    )

    result = ATRNormalizedRegressionSlopeFeature(
        regression_period=20,
        atr_period=14,
    ).transform(df)

    output = "atr_normalized_regression_slope_20_14"

    assert result.loc[0, output] == pytest.approx(2.0)
    assert result.loc[1, output] == pytest.approx(-2.0)
    assert result.loc[2, output] == pytest.approx(0.0)


@pytest.mark.parametrize(
    "atr",
    [
        0.0,
        -1.0,
        float("nan"),
    ],
)
def test_atr_normalized_regression_slope_is_missing_when_atr_is_not_positive(
    atr,
) -> None:
    df = pd.DataFrame(
        {
            "linear_regression_slope_20": [4.0],
            "atr_14": [atr],
        }
    )

    result = ATRNormalizedRegressionSlopeFeature(
        regression_period=20,
        atr_period=14,
    ).transform(df)

    assert pd.isna(
        result.loc[
            0,
            "atr_normalized_regression_slope_20_14",
        ]
    )


def test_atr_normalized_regression_slope_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {
            "linear_regression_slope_20": [4.0],
            "atr_14": [2.0],
        }
    )

    ATRNormalizedRegressionSlopeFeature(
        regression_period=20,
        atr_period=14,
    ).transform(df)

    assert (
        "atr_normalized_regression_slope_20_14"
        not in df.columns
    )


@pytest.mark.parametrize(
    ("regression_period", "atr_period"),
    [
        (True, 14),
        (1, 14),
        (20, True),
        (20, 1),
    ],
)
def test_atr_normalized_regression_slope_rejects_invalid_periods(
    regression_period,
    atr_period,
) -> None:
    with pytest.raises(ValueError):
        ATRNormalizedRegressionSlopeFeature(
            regression_period=regression_period,
            atr_period=atr_period,
        )
