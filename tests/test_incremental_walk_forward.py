from array import array

import pandas as pd
import pytest

from src.research.walk_forward.incremental import (
    IncrementalWalkForward,
)


def test_finalize_returns_dataframe():
    engine = IncrementalWalkForward()

    result = engine.finalize()

    assert isinstance(result, pd.DataFrame)


def test_process_year_uses_first_year_as_training_only():
    engine = IncrementalWalkForward()

    observations = pd.DataFrame(
        {
            "timestamp": ["2015-01-05 03:00:00"],
            "outcome_value": [1.0],
            "outcome_metadata": ["{'atr': 0.3}"],
        }
    )

    engine.process_year(2015, observations)

    result = engine.finalize()

    assert result.empty


def test_process_year_generates_walk_forward_rows_after_training_year():
    engine = IncrementalWalkForward()

    train = pd.DataFrame(
        {
            "timestamp": [
                "2015-01-05 03:00:00",
                "2015-01-12 03:00:00",
                "2015-01-19 03:00:00",
            ],
            "outcome_value": [1.0, -1.0, 1.0],
            "outcome_metadata": [
                "{'atr': 0.1}",
                "{'atr': 0.3}",
                "{'atr': 0.6}",
            ],
        }
    )

    test = pd.DataFrame(
        {
            "timestamp": [
                "2016-01-04 03:00:00",
                "2016-01-11 03:00:00",
                "2016-01-18 03:00:00",
            ],
            "outcome_value": [1.0, -1.0, 1.0],
            "outcome_metadata": [
                "{'atr': 0.2}",
                "{'atr': 0.4}",
                "{'atr': 0.8}",
            ],
        }
    )

    engine.process_year(2015, train)
    engine.process_year(2016, test)

    result = engine.finalize()

    assert len(result) == 1

    row = result.iloc[0]

    assert row["train_start_year"] == 2015
    assert row["train_end_year"] == 2015
    assert row["test_year"] == 2016
    assert row["count"] == 3
    assert row["mean_r"] == pytest.approx(1 / 3)
    assert "candidate" not in result.columns
    assert set(result["test_year"]) == {2016}


def test_training_atr_values_use_contiguous_double_buffer():
    engine = IncrementalWalkForward()

    observations = pd.DataFrame(
        {
            "timestamp": [
                "2015-01-05 03:00:00",
                "2015-01-12 03:00:00",
                "2015-01-19 03:00:00",
            ],
            "outcome_value": [
                1.0,
                -1.0,
                1.0,
            ],
            "outcome_metadata": [
                "{'atr': 0.1}",
                "{'atr': 0.3}",
                "{'atr': 0.6}",
            ],
        }
    )

    engine.process_year(
        2015,
        observations,
    )

    assert isinstance(
        engine.train_atr_values,
        array,
    )
    assert engine.train_atr_values.typecode == "d"
    assert list(engine.train_atr_values) == pytest.approx(
        [
            0.1,
            0.3,
            0.6,
        ]
    )
def test_prepare_observations_reuses_prepared_cache_columns():
    observations = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2020-01-06 01:00:00",
                    "2020-01-06 09:00:00",
                ]
            ),
            "outcome_value": [
                1.0,
                -1.0,
            ],
            "atr": [
                0.25,
                0.50,
            ],
            "session": [
                "cached_asia",
                "cached_london",
            ],
            "weekday": [
                "cached_monday",
                "cached_monday",
            ],
        }
    )

    prepared = IncrementalWalkForward.prepare_observations(
        observations
    )

    assert prepared["atr"].tolist() == [
        0.25,
        0.50,
    ]
    assert prepared["session"].tolist() == [
        "cached_asia",
        "cached_london",
    ]
    assert prepared["weekday"].tolist() == [
        "cached_monday",
        "cached_monday",
    ]
    assert "entry_time" not in prepared.columns
