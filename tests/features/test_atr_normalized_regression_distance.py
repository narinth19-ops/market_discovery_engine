from __future__ import annotations

import pandas as pd
import pytest

from src.features.atr_normalized_regression_distance import (
    ATRNormalizedRegressionDistanceFeature,
)


def test_atr_normalized_regression_distance_feature_metadata() -> None:
    feature = ATRNormalizedRegressionDistanceFeature(
        regression_period=20,
        atr_period=14,
    )

    assert feature.name == "atr_normalized_regression_distance"
    assert feature.inputs == [
        "regression_distance_20",
        "atr_14",
    ]
    assert feature.outputs == [
        "atr_normalized_regression_distance_20_14",
    ]


def test_atr_normalized_regression_distance_calculates_signed_value() -> None:
    df = pd.DataFrame(
        {
            "regression_distance_20": [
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

    result = ATRNormalizedRegressionDistanceFeature(
        regression_period=20,
        atr_period=14,
    ).transform(df)

    output = "atr_normalized_regression_distance_20_14"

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
def test_atr_normalized_regression_distance_is_missing_when_atr_is_not_positive(
    atr,
) -> None:
    df = pd.DataFrame(
        {
            "regression_distance_20": [4.0],
            "atr_14": [atr],
        }
    )

    result = ATRNormalizedRegressionDistanceFeature(
        regression_period=20,
        atr_period=14,
    ).transform(df)

    assert pd.isna(
        result.loc[
            0,
            "atr_normalized_regression_distance_20_14",
        ]
    )


def test_atr_normalized_regression_distance_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {
            "regression_distance_20": [4.0],
            "atr_14": [2.0],
        }
    )

    ATRNormalizedRegressionDistanceFeature(
        regression_period=20,
        atr_period=14,
    ).transform(df)

    assert (
        "atr_normalized_regression_distance_20_14"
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
def test_atr_normalized_regression_distance_rejects_invalid_periods(
    regression_period,
    atr_period,
) -> None:
    with pytest.raises(ValueError):
        ATRNormalizedRegressionDistanceFeature(
            regression_period=regression_period,
            atr_period=atr_period,
        )
