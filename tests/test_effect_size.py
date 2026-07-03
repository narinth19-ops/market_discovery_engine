import numpy as np

from src.statistics.effect_size import EffectSize


def test_cohen_d():

    a = np.random.normal(
        10,
        1,
        1000,
    )

    b = np.random.normal(
        12,
        1,
        1000,
    )

    result = EffectSize.cohen_d(a, b)

    assert abs(result.cohen_d) > 1
