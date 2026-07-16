from __future__ import annotations

import pandas as pd
import pytest

from src.features.rolling_mean import (
    RollingMeanFeature,
)


def test_rolling_mean_feature_metadata() -> None:
    feature = RollingMeanFeature(
        window=3,
    )

    assert feature.name == "rolling_mean"
    assert feature.inputs == ["close"]
    assert feature.outputs == [
        "rolling_mean_3",
    ]


def test_rolling_mean_calculates_arithmetic_mean() -> None:
    df = pd.DataFrame(
        {
            "close": [
                10.0,
                11.0,
                15.0,
                14.0,
            ]
        }
    )

    result = RollingMeanFeature(
        window=3,
    ).transform(df)

    output = "rolling_mean_3"

    assert pd.isna(result.loc[0, output])
    assert pd.isna(result.loc[1, output])
    assert result.loc[2, output] == pytest.approx(
        (10.0 + 11.0 + 15.0) / 3.0
    )
    assert result.loc[3, output] == pytest.approx(
        (11.0 + 15.0 + 14.0) / 3.0
    )


def test_rolling_mean_is_constant_for_constant_window() -> None:
    df = pd.DataFrame(
        {
            "close": [
                10.0,
                10.0,
                10.0,
            ]
        }
    )

    result = RollingMeanFeature(
        window=3,
    ).transform(df)

    assert result.loc[
        2,
        "rolling_mean_3",
    ] == pytest.approx(10.0)


def test_rolling_mean_is_missing_when_window_contains_missing_value() -> None:
    df = pd.DataFrame(
        {
            "close": [
                10.0,
                float("nan"),
                12.0,
            ]
        }
    )

    result = RollingMeanFeature(
        window=3,
    ).transform(df)

    assert pd.isna(
        result.loc[
            2,
            "rolling_mean_3",
        ]
    )


def test_rolling_mean_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {
            "close": [
                10.0,
                11.0,
                12.0,
            ]
        }
    )

    RollingMeanFeature(
        window=3,
    ).transform(df)

    assert "rolling_mean_3" not in df.columns


def test_rolling_mean_preserves_index() -> None:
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

    result = RollingMeanFeature(
        window=3,
    ).transform(df)

    pd.testing.assert_index_equal(
        result.index,
        index,
    )


def test_rolling_mean_raises_when_close_is_missing() -> None:
    df = pd.DataFrame(
        {
            "open": [
                10.0,
            ]
        }
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        RollingMeanFeature(
            window=3,
        ).transform(df)


@pytest.mark.parametrize(
    "window",
    [
        True,
        1,
        0,
        -1,
        2.5,
        "3",
    ],
)
def test_rolling_mean_rejects_invalid_window(
    window,
) -> None:
    with pytest.raises(
        ValueError,
        match="window must be an integer greater than or equal to 2",
    ):
        RollingMeanFeature(
            window=window,
        )
