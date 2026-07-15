from __future__ import annotations

import pandas as pd
import pytest

from src.features.rolling_standard_deviation import (
    RollingStandardDeviationFeature,
)


def test_rolling_standard_deviation_feature_metadata() -> None:
    feature = RollingStandardDeviationFeature(
        window=3
    )

    assert feature.name == "rolling_standard_deviation"
    assert feature.inputs == ["close"]
    assert feature.outputs == [
        "rolling_standard_deviation_3",
    ]


def test_rolling_standard_deviation_calculates_population_std() -> None:
    df = pd.DataFrame(
        {
            "close": [
                1.0,
                2.0,
                3.0,
                5.0,
            ]
        }
    )

    result = RollingStandardDeviationFeature(
        window=3
    ).transform(df)

    output = "rolling_standard_deviation_3"

    assert pd.isna(result.loc[0, output])
    assert pd.isna(result.loc[1, output])

    assert result.loc[2, output] == pytest.approx(
        pd.Series([1.0, 2.0, 3.0]).std(
            ddof=0
        )
    )

    assert result.loc[3, output] == pytest.approx(
        pd.Series([2.0, 3.0, 5.0]).std(
            ddof=0
        )
    )


def test_rolling_standard_deviation_is_zero_for_constant_window() -> None:
    df = pd.DataFrame(
        {
            "close": [
                10.0,
                10.0,
                10.0,
            ]
        }
    )

    result = RollingStandardDeviationFeature(
        window=3
    ).transform(df)

    assert result.loc[
        2,
        "rolling_standard_deviation_3",
    ] == pytest.approx(0.0)


def test_rolling_standard_deviation_is_missing_when_window_contains_missing_value() -> None:
    df = pd.DataFrame(
        {
            "close": [
                10.0,
                float("nan"),
                12.0,
            ]
        }
    )

    result = RollingStandardDeviationFeature(
        window=3
    ).transform(df)

    assert pd.isna(
        result.loc[
            2,
            "rolling_standard_deviation_3",
        ]
    )


def test_rolling_standard_deviation_does_not_mutate_input() -> None:
    df = pd.DataFrame(
        {
            "close": [
                10.0,
                11.0,
                12.0,
            ]
        }
    )

    RollingStandardDeviationFeature(
        window=3
    ).transform(df)

    assert (
        "rolling_standard_deviation_3"
        not in df.columns
    )


def test_rolling_standard_deviation_preserves_index() -> None:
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

    result = RollingStandardDeviationFeature(
        window=3
    ).transform(df)

    pd.testing.assert_index_equal(
        result.index,
        index,
    )


def test_rolling_standard_deviation_raises_when_close_is_missing() -> None:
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
        RollingStandardDeviationFeature(
            window=3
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
def test_rolling_standard_deviation_rejects_invalid_window(
    window,
) -> None:
    with pytest.raises(
        ValueError,
        match="window must be an integer greater than or equal to 2",
    ):
        RollingStandardDeviationFeature(
            window=window,
        )
