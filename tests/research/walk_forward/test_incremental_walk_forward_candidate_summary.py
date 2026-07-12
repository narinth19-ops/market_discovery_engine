

def test_process_year_emits_one_summary_for_filtered_candidate() -> None:
    import pandas as pd

    from src.research.walk_forward.incremental import (
        IncrementalWalkForward,
    )

    train = pd.DataFrame(
        {
            "timestamp": [
                "2015-01-05 01:00:00",
                "2015-01-05 14:00:00",
            ],
            "outcome_value": [
                1.0,
                -1.0,
            ],
            "outcome_metadata": [
                {"atr": 0.5},
                {"atr": 1.0},
            ],
        }
    )

    test = pd.DataFrame(
        {
            "timestamp": [
                "2016-02-02 10:00:00",
                "2016-02-03 15:00:00",
            ],
            "outcome_value": [
                1.0,
                -1.0,
            ],
            "outcome_metadata": [
                {"atr": 0.7},
                {"atr": 1.2},
            ],
        }
    )

    engine = IncrementalWalkForward()

    engine.process_year(
        year=2015,
        observations=train,
    )
    engine.process_year(
        year=2016,
        observations=test,
    )

    result = engine.finalize()

    assert len(result) == 1

    row = result.iloc[0]

    assert row["train_start_year"] == 2015
    assert row["train_end_year"] == 2015
    assert row["test_year"] == 2016
    assert row["count"] == 2
    assert row["mean_r"] == 0.0


def test_process_year_applies_multi_dimension_candidate_filter() -> None:
    import pandas as pd

    from src.research.walk_forward.incremental import (
        IncrementalWalkForward,
    )

    train = pd.DataFrame(
        {
            "timestamp": [
                "2015-01-05 01:00:00",
                "2015-01-05 10:00:00",
                "2015-01-05 15:00:00",
            ],
            "outcome_value": [
                1.0,
                0.0,
                -1.0,
            ],
            "outcome_metadata": [
                {"atr": 0.5},
                {"atr": 1.0},
                {"atr": 1.5},
            ],
        }
    )

    test = pd.DataFrame(
        {
            "timestamp": [
                "2016-02-01 10:00:00",
                "2016-02-01 15:00:00",
                "2016-02-02 10:00:00",
            ],
            "outcome_value": [
                1.0,
                -1.0,
                0.5,
            ],
            "outcome_metadata": [
                {"atr": 1.4},
                {"atr": 1.4},
                {"atr": 1.4},
            ],
        }
    )

    engine = IncrementalWalkForward()

    engine.process_year(
        year=2015,
        observations=train,
    )
    engine.process_year(
        year=2016,
        observations=test,
        candidate_filter={
            "session": "London",
            "weekday": "Monday",
            "atr_regime": "high",
        },
    )

    result = engine.finalize()

    assert len(result) == 1

    row = result.iloc[0]

    assert row["count"] == 1
    assert row["mean_r"] == 1.0
