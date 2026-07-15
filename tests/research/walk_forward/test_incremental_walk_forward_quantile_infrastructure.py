import pandas as pd

from src.research.walk_forward.incremental import (
    IncrementalWalkForward,
)


def test_process_prepared_year_does_not_mutate_input_observations():
    train = pd.DataFrame(
        {
            "atr": [
                0.5,
                1.0,
                1.5,
            ],
            "session": [
                "asia",
                "london",
                "new_york",
            ],
            "weekday": [
                "Monday",
                "Monday",
                "Monday",
            ],
            "outcome_value": [
                1.0,
                0.0,
                -1.0,
            ],
        }
    )

    test = pd.DataFrame(
        {
            "atr": [
                0.75,
                1.25,
            ],
            "session": [
                "asia",
                "london",
            ],
            "weekday": [
                "Tuesday",
                "Tuesday",
            ],
            "outcome_value": [
                1.0,
                -1.0,
            ],
        }
    )
    original = test.copy(deep=True)

    engine = IncrementalWalkForward()

    engine.process_prepared_year(
        year=2015,
        observations=train,
    )
    engine.process_prepared_year(
        year=2016,
        observations=test,
    )

    pd.testing.assert_frame_equal(
        test,
        original,
    )


def test_process_prepared_year_supports_equal_training_quantile_boundaries():
    train = pd.DataFrame(
        {
            "atr": [
                10.0,
                10.0,
            ],
            "session": [
                "asia",
                "london",
            ],
            "weekday": [
                "Monday",
                "Monday",
            ],
            "outcome_value": [
                0.5,
                0.5,
            ],
        }
    )

    test = pd.DataFrame(
        {
            "atr": [
                10.0,
                11.0,
            ],
            "session": [
                "asia",
                "london",
            ],
            "weekday": [
                "Tuesday",
                "Tuesday",
            ],
            "outcome_value": [
                1.0,
                -1.0,
            ],
        }
    )

    engine = IncrementalWalkForward()

    engine.process_prepared_year(
        year=2020,
        observations=train,
    )
    engine.process_prepared_year(
        year=2021,
        observations=test,
        candidate_filter={
            "atr_regime": "low",
        },
    )

    result = engine.finalize()

    assert len(result) == 1

    row = result.iloc[0]

    assert row["q1_atr"] == 10.0
    assert row["q2_atr"] == 10.0
    assert row["count"] == 1
    assert row["mean_r"] == 1.0
