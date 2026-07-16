from __future__ import annotations

import pandas as pd
import pytest

from src.features.price_change import (
    PriceChangeFeature,
)


def test_price_change_feature_metadata() -> None:
    feature = PriceChangeFeature(period=3)

    assert feature.name == "price_change"
    assert feature.inputs == ["close"]
    assert feature.outputs == [
        "price_change_3",
    ]


def test_price_change_calculates_positive_change() -> None:
    df = pd.DataFrame(
        {
            "close": [
                100.0,
                101.0,
                102.0,
                105.0,
            ]
        }
    )

    result = PriceChangeFeature(period=3).transform(df)

    output = "price_change_3"

    assert pd.isna(result.loc[0, output])
    assert pd.isna(result.loc[1, output])
    assert pd.isna(result.loc[2, output])
    assert result.loc[3, output] == pytest.approx(5.0)


def test_price_change_calculates_negative_change() -> None:
    df = pd.DataFrame(
        {
            "close": [
                100.0,
                90.0,
            ]
        }
    )

    result = PriceChangeFeature(period=1).transform(df)

    assert result.loc[
        1,
        "price_change_1",
    ] == pytest.approx(-10.0)


def test_price_change_is_zero_when_price_is_unchanged() -> None:
    df = pd.DataFrame(
        {
            "close": [
                100.0,
                100.0,
            ]
        }
    )

    result = PriceChangeFeature(period=1).transform(df)

    assert result.loc[
        1,
        "price_change_1",
    ] == pytest.approx(0.0)


def test_price_change_is_missing_when_current_close_is_missing() -> None:
    df = pd.DataFrame(
        {
            "close": [
                100.0,
                float("nan"),
            ]
        }
    )

    result = PriceChangeFeature(period=1).transform(df)

    assert pd.isna(
        result.loc[
            1,
            "price_change_1",
        ]
    )


def test_price_change_is_missing_when_lagged_close_is_missing() -> None:
    df = pd.DataFrame(
        {
            "close": [
                float("nan"),
                100.0,
            ]
        }
    )

    result = PriceChangeFeature(period=1).transform(df)

    assert pd.isna(
        result.loc[
            1,
            "price_change_1",
        ]
    )


def test_price_change_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {
            "close": [
                100.0,
                105.0,
            ]
        }
    )

    PriceChangeFeature(period=1).transform(df)

    assert "price_change_1" not in df.columns


def test_price_change_preserves_index() -> None:
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "close": [
                100.0,
                105.0,
            ]
        },
        index=index,
    )

    result = PriceChangeFeature(period=1).transform(df)

    pd.testing.assert_index_equal(
        result.index,
        index,
    )


def test_price_change_raises_when_close_is_missing() -> None:
    df = pd.DataFrame(
        {
            "open": [100.0],
        }
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        PriceChangeFeature(period=1).transform(df)


@pytest.mark.parametrize(
    "period",
    [
        True,
        0,
        -1,
        1.5,
        "1",
    ],
)
def test_price_change_rejects_invalid_period(
    period,
) -> None:
    with pytest.raises(
        ValueError,
        match="period must be a positive integer",
    ):
        PriceChangeFeature(period=period)
