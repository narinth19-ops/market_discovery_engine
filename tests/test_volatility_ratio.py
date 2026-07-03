import pandas as pd

from src.features.volatility_ratio import volatility_ratio


def test_volatility_ratio():
    atr_fast = pd.Series([1.0, 2.0, 3.0])
    atr_slow = pd.Series([2.0, 2.0, 1.5])

    result = volatility_ratio(atr_fast, atr_slow)

    expected = pd.Series([0.5, 1.0, 2.0])

    pd.testing.assert_series_equal(result, expected)
