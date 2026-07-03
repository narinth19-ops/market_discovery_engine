import numpy as np

from src.statistics.bootstrap import Bootstrap


def test_bootstrap_mean():

    sample = np.random.normal(
        10,
        2,
        1000,
    )

    result = Bootstrap.mean(sample)

    assert result.lower < result.mean

    assert result.upper > result.mean
