import pandas as pd
import pytest

from src.research.statistics.statistical_power import (
    StatisticalPowerMethod,
)


def test_statistical_power_returns_value_between_zero_and_one():

    outcomes = pd.Series(
        [
            0.2,
            0.3,
            0.1,
            0.4,
            0.5,
        ]
    )

    result = StatisticalPowerMethod().calculate(
        outcomes
    )

    assert 0.0 <= result <= 1.0


def test_statistical_power_rejects_empty_input():

    with pytest.raises(ValueError):
        StatisticalPowerMethod().calculate(
            pd.Series(dtype=float)
        )
