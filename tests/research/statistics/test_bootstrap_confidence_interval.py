from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.research.statistics.bootstrap import (
    BootstrapConfidenceIntervalMethod,
)
from src.research.statistics.validation.method_pipeline import (
    StatisticalMethodPipeline,
)


def test_bootstrap_returns_confidence_interval_metrics() -> None:
    method = BootstrapConfidenceIntervalMethod(
        confidence_level=0.95,
        n_resamples=100,
        random_seed=42,
    )

    result = method.run(
        pd.Series(
            [
                -1.0,
                0.0,
                0.5,
                1.0,
            ]
        )
    )

    assert set(result) == {
        "bootstrap_ci_lower",
        "bootstrap_ci_upper",
    }
    assert (
        result["bootstrap_ci_lower"]
        <= result["bootstrap_ci_upper"]
    )


def test_bootstrap_constant_outcomes_have_constant_interval() -> None:
    method = BootstrapConfidenceIntervalMethod(
        confidence_level=0.95,
        n_resamples=100,
        random_seed=42,
    )

    result = method.run(
        pd.Series(
            [
                0.5,
                0.5,
                0.5,
                0.5,
            ]
        )
    )

    assert result == {
        "bootstrap_ci_lower": 0.5,
        "bootstrap_ci_upper": 0.5,
    }


def test_bootstrap_is_reproducible_with_same_seed() -> None:
    outcomes = pd.Series(
        [
            -1.0,
            -0.25,
            0.5,
            1.0,
        ]
    )

    first = BootstrapConfidenceIntervalMethod(
        confidence_level=0.95,
        n_resamples=200,
        random_seed=42,
    )
    second = BootstrapConfidenceIntervalMethod(
        confidence_level=0.95,
        n_resamples=200,
        random_seed=42,
    )

    assert first.run(outcomes) == second.run(outcomes)


@pytest.mark.parametrize(
    "confidence_level",
    [
        -0.1,
        0.0,
        1.0,
        1.1,
    ],
)
def test_bootstrap_rejects_invalid_confidence_level(
    confidence_level: float,
) -> None:
    with pytest.raises(
        ValueError,
        match="confidence_level must be between zero and one",
    ):
        BootstrapConfidenceIntervalMethod(
            confidence_level=confidence_level,
        )


@pytest.mark.parametrize(
    "n_resamples",
    [
        -1,
        0,
    ],
)
def test_bootstrap_rejects_invalid_resample_count(
    n_resamples: int,
) -> None:
    with pytest.raises(
        ValueError,
        match="n_resamples must be greater than zero",
    ):
        BootstrapConfidenceIntervalMethod(
            n_resamples=n_resamples,
        )


def test_bootstrap_rejects_empty_outcomes() -> None:
    method = BootstrapConfidenceIntervalMethod()

    with pytest.raises(
        ValueError,
        match="outcomes cannot be empty",
    ):
        method.run(
            pd.Series(
                dtype=float
            )
        )


@pytest.mark.parametrize(
    "invalid_value",
    [
        np.nan,
        np.inf,
        -np.inf,
    ],
)
def test_bootstrap_rejects_non_finite_outcomes(
    invalid_value: float,
) -> None:
    method = BootstrapConfidenceIntervalMethod()

    with pytest.raises(
        ValueError,
        match="outcomes must contain only finite values",
    ):
        method.run(
            pd.Series(
                [
                    0.5,
                    invalid_value,
                ]
            )
        )


def test_bootstrap_is_stateless_after_running() -> None:
    method = BootstrapConfidenceIntervalMethod(
        confidence_level=0.95,
        n_resamples=100,
        random_seed=42,
    )

    state_before = vars(method).copy()

    method.run(
        pd.Series(
            [
                -1.0,
                0.0,
                1.0,
            ]
        )
    )

    assert vars(method) == state_before


def test_bootstrap_is_compatible_with_statistical_method_pipeline() -> None:
    pipeline = StatisticalMethodPipeline(
        methods=(
            BootstrapConfidenceIntervalMethod(
                confidence_level=0.95,
                n_resamples=100,
                random_seed=42,
            ),
        )
    )

    result = pipeline.run(
        pd.Series(
            [
                0.5,
                0.5,
                0.5,
            ]
        )
    )

    assert result == {
        "bootstrap_ci_lower": 0.5,
        "bootstrap_ci_upper": 0.5,
    }
