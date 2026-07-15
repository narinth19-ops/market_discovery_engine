from __future__ import annotations

import pandas as pd
import pytest

from src.features.linear_regression_slope import (
    LinearRegressionSlopeFeature,
)


def test_linear_regression_slope_feature_metadata() -> None:
    feature = LinearRegressionSlopeFeature(period=3)

    assert feature.name == "linear_regression_slope"
    assert feature.inputs == ["close"]
    assert feature.outputs == [
        "linear_regression_slope_3",
    ]


def test_linear_regression_slope_calculates_positive_slope() -> None:
    df = pd.DataFrame(
        {
            "close": [
                10.0,
                12.0,
                14.0,
                16.0,
            ]
        }
    )

    result = LinearRegressionSlopeFeature(
        period=3,
    ).transform(df)

    output = "linear_regression_slope_3"

    assert pd.isna(result.loc[0, output])
    assert pd.isna(result.loc[1, output])
    assert result.loc[2, output] == pytest.approx(2.0)
    assert result.loc[3, output] == pytest.approx(2.0)


def test_linear_regression_slope_calculates_negative_slope() -> None:
    df = pd.DataFrame(
        {
            "close": [
                16.0,
                13.0,
                10.0,
                7.0,
            ]
        }
    )

    result = LinearRegressionSlopeFeature(
        period=3,
    ).transform(df)

    output = "linear_regression_slope_3"

    assert result.loc[2, output] == pytest.approx(-3.0)
    assert result.loc[3, output] == pytest.approx(-3.0)


def test_linear_regression_slope_is_zero_for_constant_series() -> None:
    df = pd.DataFrame(
        {
            "close": [
                10.0,
                10.0,
                10.0,
                10.0,
            ]
        }
    )

    result = LinearRegressionSlopeFeature(
        period=3,
    ).transform(df)

    output = "linear_regression_slope_3"

    assert result.loc[2, output] == pytest.approx(0.0)
    assert result.loc[3, output] == pytest.approx(0.0)


def test_linear_regression_slope_is_missing_for_window_with_missing_value() -> None:
    df = pd.DataFrame(
        {
            "close": [
                10.0,
                float("nan"),
                14.0,
                16.0,
                18.0,
            ]
        }
    )

    result = LinearRegressionSlopeFeature(
        period=3,
    ).transform(df)

    output = "linear_regression_slope_3"

    assert pd.isna(result.loc[2, output])
    assert pd.isna(result.loc[3, output])
    assert result.loc[4, output] == pytest.approx(2.0)


def test_linear_regression_slope_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {
            "close": [
                10.0,
                11.0,
                12.0,
            ]
        }
    )

    LinearRegressionSlopeFeature(
        period=3,
    ).transform(df)

    assert "linear_regression_slope_3" not in df.columns


def test_linear_regression_slope_preserves_index() -> None:
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
            "2026-01-02 12:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "close": [
                10.0,
                11.0,
                12.0,
            ]
        },
        index=index,
    )

    result = LinearRegressionSlopeFeature(
        period=3,
    ).transform(df)

    pd.testing.assert_index_equal(
        result.index,
        index,
    )


def test_linear_regression_slope_raises_when_close_is_missing() -> None:
    df = pd.DataFrame(
        {
            "open": [10.0],
        }
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        LinearRegressionSlopeFeature(
            period=3,
        ).transform(df)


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
def test_linear_regression_slope_rejects_invalid_period(
    period,
) -> None:
    with pytest.raises(
        ValueError,
        match="period must be an integer greater than or equal to 2",
    ):
        LinearRegressionSlopeFeature(
            period=period,
        )
