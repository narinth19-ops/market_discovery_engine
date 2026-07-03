import numpy as np

from src.statistics.confidence import Confidence


def test_confidence_interval():

    sample = np.random.normal(
        100,
        10,
        1000,
    )

    ci = Confidence.mean(sample)

    assert ci.lower < ci.mean

    assert ci.upper > ci.mean
