from __future__ import annotations

import pandas as pd
import pytest

from src.features.rolling_mean_curvature import (
    RollingMeanCurvatureFeature,
)


def test_rolling_mean_curvature_feature_metadata() -> None:
    feature = RollingMeanCurvatureFeature(
        window=20,
        velocity_lag=1,
        curvature_lag=1,
    )

    assert feature.name == "rolling_mean_curvature"
    assert feature.inputs == [
        "rolling_mean_velocity_20_1",
    ]
    assert feature.outputs == [
        "rolling_mean_curvature_20_1_1",
    ]


def test_rolling_mean_curvature_calculates_positive_change() -> None:
    df = pd.DataFrame(
        {
            "rolling_mean_velocity_20_1": [
                1.0,
                2.0,
                4.0,
            ]
        }
    )

    result = RollingMeanCurvatureFeature(
        window=20,
        velocity_lag=1,
        curvature_lag=1,
    ).transform(df)

    output = "rolling_mean_curvature_20_1_1"

    assert pd.isna(result.loc[0, output])
    assert result.loc[1, output] == pytest.approx(1.0)
    assert result.loc[2, output] == pytest.approx(2.0)


def test_rolling_mean_curvature_calculates_negative_change() -> None:
    df = pd.DataFrame(
        {
            "rolling_mean_velocity_20_1": [
                3.0,
                1.0,
            ]
        }
    )

    result = RollingMeanCurvatureFeature(
        window=20,
        velocity_lag=1,
        curvature_lag=1,
    ).transform(df)

    assert result.loc[
        1,
        "rolling_mean_curvature_20_1_1",
    ] == pytest.approx(-2.0)


def test_rolling_mean_curvature_is_zero_when_velocity_is_constant() -> None:
    df = pd.DataFrame(
        {
            "rolling_mean_velocity_20_1": [
                2.0,
                2.0,
            ]
        }
    )

    result = RollingMeanCurvatureFeature(
        window=20,
        velocity_lag=1,
        curvature_lag=1,
    ).transform(df)

    assert result.loc[
        1,
        "rolling_mean_curvature_20_1_1",
    ] == pytest.approx(0.0)


def test_rolling_mean_curvature_preserves_missing_values() -> None:
    df = pd.DataFrame(
        {
            "rolling_mean_velocity_20_1": [
                float("nan"),
                1.0,
            ]
        }
    )

    result = RollingMeanCurvatureFeature(
        window=20,
        velocity_lag=1,
        curvature_lag=1,
    ).transform(df)

    assert pd.isna(
        result.loc[
            1,
            "rolling_mean_curvature_20_1_1",
        ]
    )


def test_rolling_mean_curvature_respects_curvature_lag() -> None:
    df = pd.DataFrame(
        {
            "rolling_mean_velocity_20_1": [
                1.0,
                2.0,
                4.0,
            ]
        }
    )

    result = RollingMeanCurvatureFeature(
        window=20,
        velocity_lag=1,
        curvature_lag=2,
    ).transform(df)

    output = "rolling_mean_curvature_20_1_2"

    assert pd.isna(result.loc[0, output])
    assert pd.isna(result.loc[1, output])
    assert result.loc[2, output] == pytest.approx(3.0)


def test_rolling_mean_curvature_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {
            "rolling_mean_velocity_20_1": [
                1.0,
                2.0,
            ]
        }
    )

    RollingMeanCurvatureFeature(
        window=20,
        velocity_lag=1,
        curvature_lag=1,
    ).transform(df)

    assert (
        "rolling_mean_curvature_20_1_1"
        not in df.columns
    )


def test_rolling_mean_curvature_preserves_index() -> None:
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "rolling_mean_velocity_20_1": [
                1.0,
                2.0,
            ]
        },
        index=index,
    )

    result = RollingMeanCurvatureFeature(
        window=20,
        velocity_lag=1,
        curvature_lag=1,
    ).transform(df)

    pd.testing.assert_index_equal(
        result.index,
        index,
    )


def test_rolling_mean_curvature_raises_when_input_is_missing() -> None:
    df = pd.DataFrame(
        {
            "rolling_mean_20": [
                1.0,
            ]
        }
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        RollingMeanCurvatureFeature(
            window=20,
            velocity_lag=1,
            curvature_lag=1,
        ).transform(df)


@pytest.mark.parametrize(
    ("window", "velocity_lag", "curvature_lag"),
    [
        (True, 1, 1),
        (1, 1, 1),
        (20, True, 1),
        (20, 0, 1),
        (20, -1, 1),
        (20, 1.5, 1),
        (20, "1", 1),
        (20, 1, True),
        (20, 1, 0),
        (20, 1, -1),
        (20, 1, 1.5),
        (20, 1, "1"),
    ],
)
def test_rolling_mean_curvature_rejects_invalid_parameters(
    window,
    velocity_lag,
    curvature_lag,
) -> None:
    with pytest.raises(ValueError):
        RollingMeanCurvatureFeature(
            window=window,
            velocity_lag=velocity_lag,
            curvature_lag=curvature_lag,
        )
