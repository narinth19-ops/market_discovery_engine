import pandas as pd

from src.research.walk_forward.quantile_state import (
    WalkForwardQuantileState,
)


def test_quantile_state_fits_training_boundaries():
    state = WalkForwardQuantileState(
        source_column="value",
        output_column="value_regime",
        quantiles=(0.5,),
        labels=("low", "high"),
    )

    boundaries = state.fit(
        pd.Series(
            [1.0, 2.0, 3.0, 4.0]
        )
    )

    assert boundaries == (2.5,)


def test_quantile_state_transforms_without_mutating_input():
    state = WalkForwardQuantileState(
        source_column="value",
        output_column="value_regime",
        quantiles=(0.5,),
        labels=("low", "high"),
    )

    state.fit(
        pd.Series(
            [1.0, 2.0, 3.0, 4.0]
        )
    )

    df = pd.DataFrame(
        {
            "value": [
                1.0,
                4.0,
            ]
        }
    )

    original = df.copy(deep=True)

    result = state.transform(df)

    pd.testing.assert_frame_equal(
        df,
        original,
    )

    assert "value_regime" in result.columns


def test_quantile_state_handles_equal_boundaries():
    state = WalkForwardQuantileState(
        source_column="value",
        output_column="value_regime",
        quantiles=(0.5,),
        labels=("low", "high"),
    )

    boundaries = state.fit(
        pd.Series(
            [10.0, 10.0]
        )
    )

    assert boundaries == (10.0,)

    result = state.transform(
        pd.DataFrame(
            {
                "value": [
                    10.0,
                    11.0,
                ]
            }
        )
    )

    assert "value_regime" in result.columns


def test_quantile_state_requires_source_column():
    state = WalkForwardQuantileState(
        source_column="value",
        output_column="value_regime",
        quantiles=(0.5,),
        labels=("low", "high"),
    )

    state.fit(
        pd.Series(
            [1.0, 2.0]
        )
    )

    try:
        state.transform(
            pd.DataFrame(
                {
                    "other": [1.0]
                }
            )
        )
    except ValueError as error:
        assert "Missing required columns" in str(error)


def test_quantile_state_collapses_equal_multi_quantile_boundaries():
    state = WalkForwardQuantileState(
        source_column="value",
        output_column="value_regime",
        quantiles=(
            1 / 3,
            2 / 3,
        ),
        labels=(
            "low",
            "mid",
            "high",
        ),
    )

    boundaries = state.fit(
        pd.Series(
            [
                10.0,
                10.0,
            ]
        )
    )

    assert boundaries == (
        10.0,
        10.0,
    )

    observations = pd.DataFrame(
        {
            "value": [
                10.0,
                11.0,
            ]
        }
    )

    result = state.transform(
        observations
    )

    assert result[
        "value_regime"
    ].tolist() == [
        "low",
        "mid",
    ]
