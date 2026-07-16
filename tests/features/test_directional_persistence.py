from __future__ import annotations

import pandas as pd
import pytest

from src.features.directional_persistence import (
    DirectionalPersistenceFeature,
)


def test_directional_persistence_feature_metadata() -> None:
    feature = DirectionalPersistenceFeature(period=3)

    assert feature.name == "directional_persistence"
    assert feature.inputs == ["close"]
    assert feature.outputs == [
        "directional_persistence_3",
    ]


def test_directional_persistence_is_one_for_all_up_moves() -> None:
    df = pd.DataFrame({"close": [1.0, 2.0, 3.0, 4.0]})

    result = DirectionalPersistenceFeature(period=3).transform(df)

    output = "directional_persistence_3"

    assert pd.isna(result.loc[0, output])
    assert pd.isna(result.loc[1, output])
    assert result.loc[2, output] == pytest.approx(1.0)
    assert result.loc[3, output] == pytest.approx(1.0)


def test_directional_persistence_is_minus_one_for_all_down_moves() -> None:
    df = pd.DataFrame({"close": [4.0, 3.0, 2.0, 1.0]})

    result = DirectionalPersistenceFeature(period=3).transform(df)

    assert result.loc[
        2,
        "directional_persistence_3",
    ] == pytest.approx(-1.0)


def test_directional_persistence_is_zero_for_balanced_moves() -> None:
    df = pd.DataFrame({"close": [1.0, 2.0, 1.0]})

    result = DirectionalPersistenceFeature(period=3).transform(df)

    assert result.loc[
        2,
        "directional_persistence_3",
    ] == pytest.approx(0.0)


def test_directional_persistence_is_zero_for_constant_series() -> None:
    df = pd.DataFrame({"close": [5.0, 5.0, 5.0]})

    result = DirectionalPersistenceFeature(period=3).transform(df)

    assert result.loc[
        2,
        "directional_persistence_3",
    ] == pytest.approx(0.0)


def test_directional_persistence_handles_flat_transition() -> None:
    df = pd.DataFrame({"close": [1.0, 1.0, 2.0]})

    result = DirectionalPersistenceFeature(period=3).transform(df)

    assert result.loc[
        2,
        "directional_persistence_3",
    ] == pytest.approx(0.5)


def test_directional_persistence_is_missing_when_window_contains_missing_value() -> None:
    df = pd.DataFrame(
        {
            "close": [
                1.0,
                float("nan"),
                3.0,
            ]
        }
    )

    result = DirectionalPersistenceFeature(period=3).transform(df)

    assert pd.isna(
        result.loc[
            2,
            "directional_persistence_3",
        ]
    )


def test_directional_persistence_does_not_mutate_input() -> None:
    df = pd.DataFrame({"close": [1.0, 2.0, 3.0]})

    DirectionalPersistenceFeature(period=3).transform(df)

    assert "directional_persistence_3" not in df.columns


def test_directional_persistence_preserves_index() -> None:
    index = pd.date_range(
        "2026-01-01",
        periods=3,
        freq="h",
    )

    df = pd.DataFrame(
        {"close": [1.0, 2.0, 3.0]},
        index=index,
    )

    result = DirectionalPersistenceFeature(period=3).transform(df)

    pd.testing.assert_index_equal(result.index, index)


def test_directional_persistence_raises_when_close_is_missing() -> None:
    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        DirectionalPersistenceFeature(period=3).transform(
            pd.DataFrame({"open": [1.0]})
        )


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
def test_directional_persistence_rejects_invalid_period(period) -> None:
    with pytest.raises(
        ValueError,
        match="period must be an integer greater than or equal to 2",
    ):
        DirectionalPersistenceFeature(period=period)
