from __future__ import annotations

import pandas as pd
import pytest

from src.features.rate_of_change import (
    RateOfChangeFeature,
)


def test_rate_of_change_feature_metadata() -> None:
    feature = RateOfChangeFeature(period=3)

    assert feature.name == "rate_of_change"
    assert feature.inputs == ["close"]
    assert feature.outputs == [
        "rate_of_change_3",
    ]


def test_rate_of_change_calculates_positive_change() -> None:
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

    result = RateOfChangeFeature(
        period=3,
    ).transform(df)

    output = "rate_of_change_3"

    assert pd.isna(result.loc[0, output])
    assert pd.isna(result.loc[1, output])
    assert pd.isna(result.loc[2, output])
    assert result.loc[3, output] == pytest.approx(0.05)


def test_rate_of_change_calculates_negative_change() -> None:
    df = pd.DataFrame(
        {
            "close": [
                100.0,
                90.0,
            ]
        }
    )

    result = RateOfChangeFeature(
        period=1,
    ).transform(df)

    assert result.loc[
        1,
        "rate_of_change_1",
    ] == pytest.approx(-0.10)


def test_rate_of_change_is_zero_when_price_is_unchanged() -> None:
    df = pd.DataFrame(
        {
            "close": [
                100.0,
                100.0,
            ]
        }
    )

    result = RateOfChangeFeature(
        period=1,
    ).transform(df)

    assert result.loc[
        1,
        "rate_of_change_1",
    ] == pytest.approx(0.0)


def test_rate_of_change_is_missing_when_lagged_close_is_zero() -> None:
    df = pd.DataFrame(
        {
            "close": [
                0.0,
                10.0,
            ]
        }
    )

    result = RateOfChangeFeature(
        period=1,
    ).transform(df)

    assert pd.isna(
        result.loc[
            1,
            "rate_of_change_1",
        ]
    )


def test_rate_of_change_is_missing_when_current_close_is_missing() -> None:
    df = pd.DataFrame(
        {
            "close": [
                100.0,
                float("nan"),
            ]
        }
    )

    result = RateOfChangeFeature(
        period=1,
    ).transform(df)

    assert pd.isna(
        result.loc[
            1,
            "rate_of_change_1",
        ]
    )


def test_rate_of_change_is_missing_when_lagged_close_is_missing() -> None:
    df = pd.DataFrame(
        {
            "close": [
                float("nan"),
                100.0,
            ]
        }
    )

    result = RateOfChangeFeature(
        period=1,
    ).transform(df)

    assert pd.isna(
        result.loc[
            1,
            "rate_of_change_1",
        ]
    )


def test_rate_of_change_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {
            "close": [
                100.0,
                105.0,
            ]
        }
    )

    RateOfChangeFeature(
        period=1,
    ).transform(df)

    assert "rate_of_change_1" not in df.columns


def test_rate_of_change_preserves_index() -> None:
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

    result = RateOfChangeFeature(
        period=1,
    ).transform(df)

    pd.testing.assert_index_equal(
        result.index,
        index,
    )


def test_rate_of_change_raises_when_close_is_missing() -> None:
    df = pd.DataFrame(
        {
            "open": [100.0],
        }
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        RateOfChangeFeature(
            period=1,
        ).transform(df)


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
def test_rate_of_change_rejects_invalid_period(
    period,
) -> None:
    with pytest.raises(
        ValueError,
        match="period must be a positive integer",
    ):
        RateOfChangeFeature(
            period=period,
        )
