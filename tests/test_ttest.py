import numpy as np

from src.statistics.ttest import TTest


def test_ttest_compare():

    a = np.random.normal(0, 1, 500)

    b = np.random.normal(2, 1, 500)

    result = TTest.compare(a, b)

    assert result.p_value < 0.05

    assert result.significant
