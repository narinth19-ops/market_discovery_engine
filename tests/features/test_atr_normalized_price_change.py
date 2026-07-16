from __future__ import annotations

import pandas as pd
import pytest

from src.features.atr_normalized_price_change import (
    ATRNormalizedPriceChangeFeature,
)


def test_atr_normalized_price_change_feature_metadata() -> None:
    feature = ATRNormalizedPriceChangeFeature(
        change_period=20,
        atr_period=14,
    )

    assert feature.name == "atr_normalized_price_change"
    assert feature.inputs == [
        "price_change_20",
        "atr_14",
    ]
    assert feature.outputs == [
        "atr_normalized_price_change_20_14",
    ]


def test_atr_normalized_price_change_calculates_signed_value() -> None:
    df = pd.DataFrame(
        {
            "price_change_20": [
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

    result = ATRNormalizedPriceChangeFeature(
        change_period=20,
        atr_period=14,
    ).transform(df)

    output = "atr_normalized_price_change_20_14"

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
def test_atr_normalized_price_change_is_missing_when_atr_is_not_positive(
    atr,
) -> None:
    df = pd.DataFrame(
        {
            "price_change_20": [4.0],
            "atr_14": [atr],
        }
    )

    result = ATRNormalizedPriceChangeFeature(
        change_period=20,
        atr_period=14,
    ).transform(df)

    assert pd.isna(
        result.loc[
            0,
            "atr_normalized_price_change_20_14",
        ]
    )


def test_atr_normalized_price_change_is_missing_when_price_change_is_missing() -> None:
    df = pd.DataFrame(
        {
            "price_change_20": [float("nan")],
            "atr_14": [2.0],
        }
    )

    result = ATRNormalizedPriceChangeFeature(
        change_period=20,
        atr_period=14,
    ).transform(df)

    assert pd.isna(
        result.loc[
            0,
            "atr_normalized_price_change_20_14",
        ]
    )


def test_atr_normalized_price_change_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {
            "price_change_20": [4.0],
            "atr_14": [2.0],
        }
    )

    ATRNormalizedPriceChangeFeature(
        change_period=20,
        atr_period=14,
    ).transform(df)

    assert (
        "atr_normalized_price_change_20_14"
        not in df.columns
    )


def test_atr_normalized_price_change_preserves_index() -> None:
    index = pd.to_datetime(
        [
            "2026-01-02 10:00:00",
            "2026-01-02 11:00:00",
        ]
    )

    df = pd.DataFrame(
        {
            "price_change_20": [4.0, -2.0],
            "atr_14": [2.0, 1.0],
        },
        index=index,
    )

    result = ATRNormalizedPriceChangeFeature(
        change_period=20,
        atr_period=14,
    ).transform(df)

    pd.testing.assert_index_equal(
        result.index,
        index,
    )


@pytest.mark.parametrize(
    "columns",
    [
        {"price_change_20": [4.0]},
        {"atr_14": [2.0]},
    ],
)
def test_atr_normalized_price_change_raises_when_input_is_missing(
    columns,
) -> None:
    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        ATRNormalizedPriceChangeFeature(
            change_period=20,
            atr_period=14,
        ).transform(pd.DataFrame(columns))


@pytest.mark.parametrize(
    ("change_period", "atr_period"),
    [
        (True, 14),
        (0, 14),
        (-1, 14),
        (1.5, 14),
        ("20", 14),
        (20, True),
        (20, 1),
        (20, 0),
        (20, -1),
        (20, 2.5),
        (20, "14"),
    ],
)
def test_atr_normalized_price_change_rejects_invalid_periods(
    change_period,
    atr_period,
) -> None:
    with pytest.raises(ValueError):
        ATRNormalizedPriceChangeFeature(
            change_period=change_period,
            atr_period=atr_period,
        )
