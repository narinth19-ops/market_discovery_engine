from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from src.features.parkinson_volatility import (
    ParkinsonVolatilityFeature,
)


def test_parkinson_volatility_feature_metadata() -> None:
    feature = ParkinsonVolatilityFeature(
        window=3,
    )

    assert feature.name == "parkinson_volatility"
    assert feature.inputs == [
        "high",
        "low",
    ]
    assert feature.outputs == [
        "parkinson_volatility_3",
    ]
    assert "Parkinson volatility" in feature.description
    assert "3-bar" in feature.description


def test_parkinson_volatility_calculates_correctly() -> None:
    frame = pd.DataFrame(
        {
            "high": [
                2.0,
                4.0,
                8.0,
            ],
            "low": [
                1.0,
                2.0,
                4.0,
            ],
        }
    )

    result = ParkinsonVolatilityFeature(
        window=3,
    ).transform(frame)

    expected = np.sqrt(
        (np.log(2.0) ** 2)
        / (4.0 * np.log(2.0))
    )

    assert np.isnan(
        result.loc[
            0,
            "parkinson_volatility_3",
        ]
    )
    assert np.isnan(
        result.loc[
            1,
            "parkinson_volatility_3",
        ]
    )
    assert result.loc[
        2,
        "parkinson_volatility_3",
    ] == pytest.approx(expected)


def test_parkinson_volatility_uses_rolling_mean_of_squared_log_ranges() -> None:
    frame = pd.DataFrame(
        {
            "high": [
                2.0,
                6.0,
                12.0,
            ],
            "low": [
                1.0,
                2.0,
                3.0,
            ],
        }
    )

    result = ParkinsonVolatilityFeature(
        window=3,
    ).transform(frame)

    squared_log_ranges = np.square(
        np.log(
            frame["high"]
            / frame["low"]
        )
    )

    expected = np.sqrt(
        squared_log_ranges.mean()
        / (4.0 * np.log(2.0))
    )

    assert result.loc[
        2,
        "parkinson_volatility_3",
    ] == pytest.approx(expected)


def test_parkinson_volatility_is_zero_when_high_equals_low() -> None:
    frame = pd.DataFrame(
        {
            "high": [
                10.0,
                10.0,
                10.0,
            ],
            "low": [
                10.0,
                10.0,
                10.0,
            ],
        }
    )

    result = ParkinsonVolatilityFeature(
        window=3,
    ).transform(frame)

    assert result.loc[
        2,
        "parkinson_volatility_3",
    ] == pytest.approx(0.0)


def test_parkinson_volatility_is_missing_during_warmup() -> None:
    frame = pd.DataFrame(
        {
            "high": [
                2.0,
                3.0,
                4.0,
                5.0,
            ],
            "low": [
                1.0,
                1.5,
                2.0,
                2.5,
            ],
        }
    )

    result = ParkinsonVolatilityFeature(
        window=3,
    ).transform(frame)

    output = "parkinson_volatility_3"

    assert result[output].iloc[:2].isna().all()
    assert result[output].iloc[2:].notna().all()


def test_parkinson_volatility_is_missing_when_window_contains_missing_value() -> None:
    frame = pd.DataFrame(
        {
            "high": [
                2.0,
                np.nan,
                4.0,
                5.0,
            ],
            "low": [
                1.0,
                2.0,
                2.0,
                2.5,
            ],
        }
    )

    result = ParkinsonVolatilityFeature(
        window=3,
    ).transform(frame)

    output = "parkinson_volatility_3"

    assert result[output].isna().all()


def test_parkinson_volatility_does_not_mutate_input() -> None:
    frame = pd.DataFrame(
        {
            "high": [
                2.0,
                3.0,
                4.0,
            ],
            "low": [
                1.0,
                1.5,
                2.0,
            ],
        }
    )
    original = frame.copy(
        deep=True,
    )

    ParkinsonVolatilityFeature(
        window=2,
    ).transform(frame)

    assert_frame_equal(
        frame,
        original,
    )


def test_parkinson_volatility_preserves_index() -> None:
    index = pd.Index(
        [
            10,
            20,
            30,
        ],
        name="row_id",
    )
    frame = pd.DataFrame(
        {
            "high": [
                2.0,
                3.0,
                4.0,
            ],
            "low": [
                1.0,
                1.5,
                2.0,
            ],
        },
        index=index,
    )

    result = ParkinsonVolatilityFeature(
        window=2,
    ).transform(frame)

    assert result.index.equals(index)


@pytest.mark.parametrize(
    "missing_column",
    [
        "high",
        "low",
    ],
)
def test_parkinson_volatility_requires_input_columns(
    missing_column: str,
) -> None:
    frame = pd.DataFrame(
        {
            "high": [
                2.0,
                3.0,
            ],
            "low": [
                1.0,
                1.5,
            ],
        }
    ).drop(
        columns=missing_column,
    )

    feature = ParkinsonVolatilityFeature()

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        feature.transform(frame)


@pytest.mark.parametrize(
    "window",
    [
        True,
        False,
        0,
        1,
        -1,
        2.5,
        "20",
        None,
    ],
)
def test_parkinson_volatility_rejects_invalid_window(
    window: object,
) -> None:
    with pytest.raises(
        ValueError,
        match=(
            "window must be an integer "
            "greater than or equal to 2"
        ),
    ):
        ParkinsonVolatilityFeature(
            window=window,  # type: ignore[arg-type]
        )
