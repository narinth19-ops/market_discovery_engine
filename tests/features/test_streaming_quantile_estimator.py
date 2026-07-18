from __future__ import annotations

import pandas as pd
import pytest

from src.features.streaming_quantile_estimator import (
    StreamingQuantileEstimator,
)


def test_streaming_quantile_estimator_returns_boundaries():
    estimator = StreamingQuantileEstimator(
        quantiles=(0.25, 0.50, 0.75),
        sample_size=100,
        seed=42,
    )

    estimator.update(
        pd.Series(
            [
                1.0,
                2.0,
                3.0,
                4.0,
            ]
        )
    )

    result = estimator.quantiles()

    assert isinstance(result, tuple)
    assert len(result) == 3


def test_streaming_quantile_estimator_ignores_nan_values():
    estimator = StreamingQuantileEstimator(
        quantiles=(0.50,),
        sample_size=100,
        seed=42,
    )

    estimator.update(
        pd.Series(
            [
                1.0,
                float("nan"),
                3.0,
            ]
        )
    )

    assert estimator.quantiles() == (2.0,)


def test_streaming_quantile_estimator_is_deterministic():
    values = pd.Series(
        [
            float(value)
            for value in range(1, 101)
        ]
    )

    first = StreamingQuantileEstimator(
        quantiles=(0.25, 0.50, 0.75),
        sample_size=20,
        seed=42,
    )

    second = StreamingQuantileEstimator(
        quantiles=(0.25, 0.50, 0.75),
        sample_size=20,
        seed=42,
    )

    first.update(values)
    second.update(values)

    assert first.quantiles() == second.quantiles()


def test_streaming_quantile_estimator_requires_series():
    estimator = StreamingQuantileEstimator(
        quantiles=(0.50,),
        sample_size=10,
        seed=42,
    )

    with pytest.raises(
        TypeError,
        match="values must be a pandas Series",
    ):
        estimator.update(
            [
                1.0,
                2.0,
            ]
        )


def test_streaming_quantile_estimator_rejects_invalid_sample_size():
    with pytest.raises(
        ValueError,
        match="sample_size must be greater than zero",
    ):
        StreamingQuantileEstimator(
            quantiles=(0.50,),
            sample_size=0,
            seed=42,
        )


def test_streaming_quantile_estimator_rejects_empty_quantiles():
    with pytest.raises(
        ValueError,
        match="quantiles must not be empty",
    ):
        StreamingQuantileEstimator(
            quantiles=(),
            sample_size=10,
            seed=42,
        )


def test_streaming_quantile_estimator_does_not_store_all_values():
    estimator = StreamingQuantileEstimator(
        quantiles=(0.50,),
        sample_size=10,
        seed=42,
    )

    estimator.update(
        pd.Series(
            [
                float(value)
                for value in range(1000)
            ]
        )
    )

    assert len(estimator._sample) <= 10
