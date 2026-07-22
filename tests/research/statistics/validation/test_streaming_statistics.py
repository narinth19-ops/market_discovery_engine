from __future__ import annotations

import math

import pandas as pd

from src.research.statistics.validation.streaming_statistics import (
    StreamingStatistics,
)


def test_streaming_statistics_matches_batch_metrics():
    values = pd.Series(
        [
            1.0,
            -0.5,
            2.0,
            1.5,
            -1.0,
        ]
    )

    accumulator = StreamingStatistics()

    for value in values:
        accumulator.add(value)

    assert accumulator.count == len(values)

    assert math.isclose(
        accumulator.mean(),
        float(values.mean()),
    )

    assert math.isclose(
        accumulator.standard_deviation(),
        float(values.std(ddof=1)),
    )

    assert math.isclose(
        accumulator.effect_size(),
        values.mean() / values.std(ddof=1),
    )


def test_streaming_statistics_matches_batch_p_value():
    from src.research.statistics.p_value import (
        OneSampleEdgeTest,
    )

    values = pd.Series(
        [
            1.0,
            -0.5,
            2.0,
            1.5,
            -1.0,
        ]
    )

    accumulator = StreamingStatistics()

    for value in values:
        accumulator.add(value)

    expected = OneSampleEdgeTest().calculate(
        values
    )

    assert math.isclose(
        accumulator.p_value(),
        expected,
        rel_tol=1e-12,
    )


def test_streaming_statistics_matches_batch_statistical_power():
    from src.research.statistics.statistical_power import (
        StatisticalPowerMethod,
    )

    values = pd.Series(
        [
            1.0,
            -0.5,
            2.0,
            1.5,
            -1.0,
        ]
    )

    accumulator = StreamingStatistics()

    for value in values:
        accumulator.add(value)

    expected = StatisticalPowerMethod().calculate(
        values
    )

    assert math.isclose(
        accumulator.statistical_power(),
        expected,
        rel_tol=1e-12,
    )


def test_streaming_statistics_matches_candidate_validator():
    from src.research.statistics.validation.candidate_validator import (
        CandidateStatisticalValidator,
    )

    values = pd.Series(
        [
            1.0,
            -0.5,
            2.0,
            1.5,
            -1.0,
        ]
    )

    batch = (
        CandidateStatisticalValidator()
        .validate(
            candidate="test",
            outcomes=values,
        )
    )

    accumulator = StreamingStatistics()

    for value in values:
        accumulator.add(value)

    assert accumulator.count == batch.sample_size

    assert math.isclose(
        accumulator.mean(),
        batch.mean_return,
        rel_tol=1e-12,
    )

    assert math.isclose(
        accumulator.effect_size(),
        batch.effect_size,
        rel_tol=1e-12,
    )

    assert math.isclose(
        accumulator.p_value(),
        batch.p_value,
        rel_tol=1e-12,
    )

    assert math.isclose(
        accumulator.statistical_power(),
        batch.statistical_power,
        rel_tol=1e-12,
    )


def test_effect_size_rejects_zero_standard_deviation():
    import pytest

    accumulator = StreamingStatistics()

    accumulator.add(1.0)
    accumulator.add(1.0)

    with pytest.raises(
        ValueError,
        match="statistics standard deviation invalid",
    ):
        accumulator.effect_size()


def test_effect_size_rejects_zero_standard_deviation():
    import pytest

    accumulator = StreamingStatistics()

    accumulator.add(1.0)
    accumulator.add(1.0)

    with pytest.raises(
        ValueError,
        match="statistics standard deviation invalid",
    ):
        accumulator.effect_size()
