import pandas as pd
import pytest

from src.research.statistics.p_value import (
    OneSampleEdgeTest,
)


def test_positive_edge_returns_low_p_value() -> None:
    outcomes = pd.Series(
        [
            0.5,
            0.8,
            0.2,
            1.0,
            0.4,
        ]
    )

    test = OneSampleEdgeTest()

    p_value = test.calculate(outcomes)

    assert 0 <= p_value <= 1
    assert p_value < 0.05


def test_negative_edge_returns_high_p_value() -> None:
    outcomes = pd.Series(
        [
            -0.5,
            -0.8,
            -0.2,
            -1.0,
            -0.4,
        ]
    )

    test = OneSampleEdgeTest()

    p_value = test.calculate(outcomes)

    assert p_value > 0.95


def test_calculation_does_not_modify_input() -> None:
    outcomes = pd.Series(
        [
            0.1,
            0.2,
            0.3,
        ]
    )

    original = outcomes.copy(deep=True)

    test = OneSampleEdgeTest()

    test.calculate(outcomes)

    pd.testing.assert_series_equal(
        outcomes,
        original,
    )


def test_empty_series_is_rejected() -> None:
    outcomes = pd.Series(
        dtype=float
    )

    test = OneSampleEdgeTest()

    with pytest.raises(ValueError):
        test.calculate(outcomes)


def test_nan_values_are_rejected() -> None:
    outcomes = pd.Series(
        [
            0.1,
            None,
            0.2,
        ]
    )

    test = OneSampleEdgeTest()

    with pytest.raises(ValueError):
        test.calculate(outcomes)


def test_non_numeric_values_are_rejected() -> None:
    outcomes = pd.Series(
        [
            "profit",
            "loss",
        ]
    )

    test = OneSampleEdgeTest()

    with pytest.raises(ValueError):
        test.calculate(outcomes)
