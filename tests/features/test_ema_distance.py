from __future__ import annotations

import pandas as pd
import pytest

from src.features.ema_distance import (
    EMADistanceFeature,
)


def test_ema_distance_feature_metadata() -> None:
    feature = EMADistanceFeature(period=3)

    assert feature.name == "ema_distance"
    assert feature.inputs == ["close"]
    assert feature.outputs == ["ema_distance_3"]


def test_ema_distance_calculates_signed_distance() -> None:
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

    result = EMADistanceFeature(period=3).transform(df)

    output = "ema_distance_3"

    assert pd.isna(result.loc[0, output])
    assert pd.isna(result.loc[1, output])

    assert result.loc[2, output] == pytest.approx(2.25)
    assert result.loc[3, output] == pytest.approx(0.625)


def test_ema_distance_is_zero_for_constant_series() -> None:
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

    result = EMADistanceFeature(period=3).transform(df)

    output = "ema_distance_3"

    assert result.loc[2, output] == pytest.approx(0.0)
    assert result.loc[3, output] == pytest.approx(0.0)


def test_ema_distance_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {
            "close": [
                10.0,
                11.0,
                12.0,
            ]
        }
    )

    EMADistanceFeature(period=3).transform(df)

    assert "ema_distance_3" not in df.columns


def test_ema_distance_preserves_index() -> None:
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

    result = EMADistanceFeature(period=3).transform(df)

    pd.testing.assert_index_equal(
        result.index,
        index,
    )


def test_ema_distance_raises_when_close_is_missing() -> None:
    df = pd.DataFrame(
        {
            "open": [10.0],
        }
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        EMADistanceFeature(period=3).transform(df)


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
def test_ema_distance_rejects_invalid_period(period) -> None:
    with pytest.raises(
        ValueError,
        match="period must be an integer greater than or equal to 2",
    ):
        EMADistanceFeature(period=period)
