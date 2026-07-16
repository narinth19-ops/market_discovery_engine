from __future__ import annotations

import pandas as pd
import pytest

from src.features.rolling_mean_velocity import (
    RollingMeanVelocityFeature,
)


def test_rolling_mean_velocity_feature_metadata() -> None:
    feature = RollingMeanVelocityFeature(
        window=20,
        lag=1,
    )

    assert feature.name == "rolling_mean_velocity"
    assert feature.inputs == [
        "rolling_mean_20",
    ]
    assert feature.outputs == [
        "rolling_mean_velocity_20_1",
    ]


def test_rolling_mean_velocity_calculates_positive_change() -> None:
    df = pd.DataFrame(
        {
            "rolling_mean_20": [
                10.0,
                11.0,
                13.0,
            ]
        }
    )

    result = RollingMeanVelocityFeature(
        window=20,
        lag=1,
    ).transform(df)

    output = "rolling_mean_velocity_20_1"

    assert pd.isna(result.loc[0, output])
    assert result.loc[1, output] == pytest.approx(1.0)
    assert result.loc[2, output] == pytest.approx(2.0)


def test_rolling_mean_velocity_calculates_negative_change() -> None:
    df = pd.DataFrame(
        {
            "rolling_mean_20": [
                12.0,
                10.0,
            ]
        }
    )

    result = RollingMeanVelocityFeature(
        window=20,
        lag=1,
    ).transform(df)

    assert result.loc[
        1,
        "rolling_mean_velocity_20_1",
    ] == pytest.approx(-2.0)


def test_rolling_mean_velocity_is_zero_when_mean_is_constant() -> None:
    df = pd.DataFrame(
        {
            "rolling_mean_20": [
                10.0,
                10.0,
            ]
        }
    )

    result = RollingMeanVelocityFeature(
        window=20,
        lag=1,
    ).transform(df)

    assert result.loc[
        1,
        "rolling_mean_velocity_20_1",
    ] == pytest.approx(0.0)


def test_rolling_mean_velocity_preserves_missing_values() -> None:
    df = pd.DataFrame(
        {
            "rolling_mean_20": [
                float("nan"),
                10.0,
            ]
        }
    )

    result = RollingMeanVelocityFeature(
        window=20,
        lag=1,
    ).transform(df)

    assert pd.isna(
        result.loc[
            1,
            "rolling_mean_velocity_20_1",
        ]
    )


def test_rolling_mean_velocity_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {
            "rolling_mean_20": [
                10.0,
                11.0,
            ]
        }
    )

    RollingMeanVelocityFeature(
        window=20,
        lag=1,
    ).transform(df)

    assert (
        "rolling_mean_velocity_20_1"
        not in df.columns
    )


def test_rolling_mean_velocity_preserves_index() -> None:
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "rolling_mean_20": [
                10.0,
                11.0,
            ]
        },
        index=index,
    )

    result = RollingMeanVelocityFeature(
        window=20,
        lag=1,
    ).transform(df)

    pd.testing.assert_index_equal(
        result.index,
        index,
    )


def test_rolling_mean_velocity_raises_when_input_is_missing() -> None:
    df = pd.DataFrame(
        {
            "close": [
                10.0,
            ]
        }
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        RollingMeanVelocityFeature(
            window=20,
            lag=1,
        ).transform(df)


@pytest.mark.parametrize(
    ("window", "lag"),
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
def test_rolling_mean_velocity_rejects_invalid_parameters(
    window,
    lag,
) -> None:
    with pytest.raises(ValueError):
        RollingMeanVelocityFeature(
            window=window,
            lag=lag,
        )
