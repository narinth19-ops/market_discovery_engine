from __future__ import annotations

import pandas as pd
import pytest

from src.features.rolling_mean_z_score import (
    RollingMeanZScoreFeature,
)


def test_rolling_mean_z_score_feature_metadata() -> None:
    feature = RollingMeanZScoreFeature(window=20)

    assert feature.name == "rolling_mean_z_score"

    assert feature.inputs == [
        "rolling_mean_distance_20",
        "rolling_standard_deviation_20",
    ]

    assert feature.outputs == [
        "rolling_mean_z_score_20",
    ]


def test_rolling_mean_z_score_calculates_signed_z_score() -> None:
    df = pd.DataFrame(
        {
            "rolling_mean_distance_20": [
                4.0,
                -3.0,
                0.0,
            ],
            "rolling_standard_deviation_20": [
                2.0,
                1.5,
                5.0,
            ],
        }
    )

    result = RollingMeanZScoreFeature(
        window=20
    ).transform(df)

    output = "rolling_mean_z_score_20"

    assert result.loc[0, output] == pytest.approx(2.0)
    assert result.loc[1, output] == pytest.approx(-2.0)
    assert result.loc[2, output] == pytest.approx(0.0)


@pytest.mark.parametrize(
    "std",
    [
        0.0,
        -1.0,
        float("nan"),
    ],
)
def test_rolling_mean_z_score_is_missing_when_std_is_not_positive(
    std,
) -> None:
    df = pd.DataFrame(
        {
            "rolling_mean_distance_20": [4.0],
            "rolling_standard_deviation_20": [std],
        }
    )

    result = RollingMeanZScoreFeature(
        window=20
    ).transform(df)

    assert pd.isna(
        result.loc[
            0,
            "rolling_mean_z_score_20",
        ]
    )


def test_rolling_mean_z_score_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {
            "rolling_mean_distance_20": [4.0],
            "rolling_standard_deviation_20": [2.0],
        }
    )

    RollingMeanZScoreFeature(
        window=20
    ).transform(df)

    assert (
        "rolling_mean_z_score_20"
        not in df.columns
    )


def test_rolling_mean_z_score_preserves_index() -> None:
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "rolling_mean_distance_20": [4.0, -2.0],
            "rolling_standard_deviation_20": [2.0, 1.0],
        },
        index=index,
    )

    result = RollingMeanZScoreFeature(
        window=20
    ).transform(df)

    pd.testing.assert_index_equal(
        result.index,
        index,
    )


def test_rolling_mean_z_score_raises_when_input_is_missing() -> None:
    df = pd.DataFrame(
        {
            "rolling_mean_distance_20": [4.0],
        }
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        RollingMeanZScoreFeature(
            window=20
        ).transform(df)


@pytest.mark.parametrize(
    "window",
    [
        True,
        1,
        0,
        -1,
        2.5,
        "20",
    ],
)
def test_rolling_mean_z_score_rejects_invalid_window(
    window,
) -> None:
    with pytest.raises(
        ValueError,
        match="window must be an integer greater than or equal to 2",
    ):
        RollingMeanZScoreFeature(
            window=window,
        )
