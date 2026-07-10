import pandas as pd

from src.research.walk_forward.incremental import IncrementalWalkForward
import pytest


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
