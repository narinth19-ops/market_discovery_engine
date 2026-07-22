import pandas as pd
import pytest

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
from unittest.mock import patch


def test_process_prepared_year_uses_walk_forward_quantile_state():
    train = pd.DataFrame(
        {
            "atr": [0.5, 1.0, 1.5],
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

    engine = IncrementalWalkForward()

    engine.process_prepared_year(
        year=2020,
        observations=train,
    )

    with patch(
        "src.research.walk_forward.quantile_state."
        "WalkForwardQuantileState.transform"
    ) as transform:
        transform.return_value = test.assign(
            atr_regime=[
                "low_atr",
                "mid_atr",
            ]
        )

        engine.process_prepared_year(
            year=2021,
            observations=test,
        )

        transform.assert_called_once()


def test_process_prepared_year_adds_training_only_range_compression_regime():
    train = pd.DataFrame(
        {
            "atr": [
                1.0,
                1.0,
                1.0,
            ],
            "range_compression_ratio_20": [
                0.2,
                0.5,
                0.8,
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
                0.5,
                0.5,
                0.5,
            ],
        }
    )

    test = pd.DataFrame(
        {
            "atr": [
                1.0,
                1.0,
                1.0,
            ],
            "range_compression_ratio_20": [
                0.1,
                0.5,
                0.9,
            ],
            "session": [
                "asia",
                "london",
                "new_york",
            ],
            "weekday": [
                "Tuesday",
                "Tuesday",
                "Tuesday",
            ],
            "outcome_value": [
                1.0,
                0.0,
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
            "range_compression_regime": "compressed",
        },
    )

    result = engine.finalize()

    assert len(result) == 1

    row = result.iloc[0]

    assert row["count"] == 1
    assert row["mean_r"] == 1.0
    assert row["q1_range_compression"] == pytest.approx(
        0.4
    )
    assert row["q2_range_compression"] == pytest.approx(
        0.6
    )


def test_range_compression_quantiles_use_training_years_only():
    train = pd.DataFrame(
        {
            "atr": [1.0, 1.0, 1.0],
            "range_compression_ratio_20": [
                0.2,
                0.5,
                0.8,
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
                0.5,
                0.5,
                0.5,
            ],
        }
    )

    test = pd.DataFrame(
        {
            "atr": [1.0, 1.0, 1.0],
            "range_compression_ratio_20": [
                100.0,
                200.0,
                300.0,
            ],
            "session": [
                "asia",
                "london",
                "new_york",
            ],
            "weekday": [
                "Tuesday",
                "Tuesday",
                "Tuesday",
            ],
            "outcome_value": [
                1.0,
                0.0,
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
    )

    result = engine.finalize()
    row = result.iloc[0]

    assert row[
        "q1_range_compression"
    ] == pytest.approx(0.4)

    assert row[
        "q2_range_compression"
    ] == pytest.approx(0.6)


def test_range_compression_regime_supports_equal_training_boundaries():
    train = pd.DataFrame(
        {
            "atr": [1.0, 1.0],
            "range_compression_ratio_20": [
                0.5,
                0.5,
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
            "atr": [1.0, 1.0],
            "range_compression_ratio_20": [
                0.5,
                0.6,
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
            "range_compression_regime": (
                "compressed"
            ),
        },
    )

    result = engine.finalize()
    row = result.iloc[0]

    assert row[
        "q1_range_compression"
    ] == pytest.approx(0.5)

    assert row[
        "q2_range_compression"
    ] == pytest.approx(0.5)

    assert row["count"] == 1
    assert row["mean_r"] == pytest.approx(1.0)


def test_range_compression_processing_does_not_mutate_input():
    train = pd.DataFrame(
        {
            "atr": [1.0, 1.0],
            "range_compression_ratio_20": [
                0.2,
                0.8,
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
            "atr": [1.0, 1.0],
            "range_compression_ratio_20": [
                0.1,
                0.9,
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
        year=2020,
        observations=train,
    )
    engine.process_prepared_year(
        year=2021,
        observations=test,
    )

    pd.testing.assert_frame_equal(
        test,
        original,
    )


def test_walk_forward_remains_compatible_without_range_compression_column():
    train = pd.DataFrame(
        {
            "atr": [0.5, 1.0, 1.5],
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
            "atr": [0.75, 1.25],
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
    )

    result = engine.finalize()

    assert len(result) == 1
    assert "q1_range_compression" not in result.columns
    assert "q2_range_compression" not in result.columns


def test_process_prepared_year_adds_training_only_parkinson_regime():
    train = pd.DataFrame(
        {
            "atr": [1.0, 1.0, 1.0],
            "parkinson_volatility_20": [0.2, 0.5, 0.8],
            "session": ["asia", "london", "new_york"],
            "weekday": ["Monday", "Monday", "Monday"],
            "outcome_value": [0.5, 0.5, 0.5],
        }
    )

    test = pd.DataFrame(
        {
            "atr": [1.0, 1.0, 1.0],
            "parkinson_volatility_20": [0.1, 0.5, 0.9],
            "session": ["asia", "london", "new_york"],
            "weekday": ["Tuesday", "Tuesday", "Tuesday"],
            "outcome_value": [1.0, 0.0, -1.0],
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
            "parkinson_volatility_regime": "low",
        },
    )

    result = engine.finalize()

    row = result.iloc[0]

    assert row["count"] == 1
    assert row["mean_r"] == 1.0
    assert row["q1_parkinson_volatility"] == pytest.approx(0.4)
    assert row["q2_parkinson_volatility"] == pytest.approx(0.6)


def test_transform_prepared_year_returns_walk_forward_regimes_without_summary():
    train = pd.DataFrame(
        {
            "atr": [
                0.5,
                1.0,
                1.5,
            ],
            "range_compression_ratio_20": [
                0.5,
                1.0,
                1.5,
            ],
            "parkinson_volatility_20": [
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
            ],
            "range_compression_ratio_20": [
                0.75,
            ],
            "parkinson_volatility_20": [
                0.75,
            ],
            "session": [
                "asia",
            ],
            "weekday": [
                "Tuesday",
            ],
            "outcome_value": [
                1.0,
            ],
        }
    )

    engine = IncrementalWalkForward()

    engine.process_prepared_year(
        year=2020,
        observations=train,
    )

    transformed = engine.transform_prepared_year(
        year=2021,
        observations=test,
    )

    assert "atr_regime" in transformed.columns
    assert "range_compression_regime" in transformed.columns
    assert "parkinson_volatility_regime" in transformed.columns

    assert "mean_r" not in transformed.columns

    assert len(transformed) == 1


def test_empty_training_year_does_not_enable_walk_forward_regime_filtering():
    empty = pd.DataFrame(
        {
            "atr": pd.Series(dtype=float),
            "range_compression_ratio_20": pd.Series(dtype=float),
            "parkinson_volatility_20": pd.Series(dtype=float),
            "session": pd.Series(dtype=str),
            "weekday": pd.Series(dtype=str),
            "outcome_value": pd.Series(dtype=float),
        }
    )

    engine = IncrementalWalkForward()

    engine.process_prepared_year(
        year=2015,
        observations=empty,
        candidate_filter={
            "range_compression_regime": "compressed",
            "atr_regime": "high",
        },
    )

    assert engine.train_start_year == 2015
    assert engine.train_end_year is None
    assert len(engine.train_atr_values) == 0
    assert len(engine.train_range_compression_values) == 0
    assert len(engine.train_parkinson_volatility_values) == 0

    engine.process_prepared_year(
        year=2016,
        observations=empty,
        candidate_filter={
            "range_compression_regime": "compressed",
            "atr_regime": "high",
        },
    )

    assert engine.train_end_year is None
    assert engine.rows == []
