from __future__ import annotations

import numpy as np
import pytest

from src.features.regression_kernel import (
    fit_linear_regression,
)


def test_fit_linear_regression_returns_positive_slope() -> None:
    result = fit_linear_regression(
        np.array(
            [
                10.0,
                12.0,
                14.0,
            ],
            dtype=float,
        )
    )

    assert result.slope == pytest.approx(2.0)
    assert result.intercept == pytest.approx(10.0)
    assert result.fitted_endpoint == pytest.approx(14.0)
    assert result.endpoint_residual == pytest.approx(0.0)
    assert result.r_squared == pytest.approx(1.0)


def test_fit_linear_regression_returns_negative_slope() -> None:
    result = fit_linear_regression(
        np.array(
            [
                16.0,
                13.0,
                10.0,
            ],
            dtype=float,
        )
    )

    assert result.slope == pytest.approx(-3.0)
    assert result.intercept == pytest.approx(16.0)
    assert result.fitted_endpoint == pytest.approx(10.0)
    assert result.endpoint_residual == pytest.approx(0.0)
    assert result.r_squared == pytest.approx(1.0)


def test_fit_linear_regression_handles_constant_values() -> None:
    result = fit_linear_regression(
        np.array(
            [
                5.0,
                5.0,
                5.0,
            ],
            dtype=float,
        )
    )

    assert result.slope == pytest.approx(0.0)
    assert result.intercept == pytest.approx(5.0)
    assert result.fitted_endpoint == pytest.approx(5.0)
    assert result.endpoint_residual == pytest.approx(0.0)
    assert result.r_squared == pytest.approx(0.0)


def test_fit_linear_regression_returns_positive_endpoint_residual() -> None:
    result = fit_linear_regression(
        np.array(
            [
                1.0,
                2.0,
                4.0,
            ],
            dtype=float,
        )
    )

    assert result.endpoint_residual > 0.0
    assert 0.0 <= result.r_squared < 1.0


def test_fit_linear_regression_returns_negative_endpoint_residual() -> None:
    result = fit_linear_regression(
        np.array(
            [
                1.0,
                3.0,
                2.0,
            ],
            dtype=float,
        )
    )

    assert result.endpoint_residual < 0.0
    assert 0.0 <= result.r_squared < 1.0


@pytest.mark.parametrize(
    "values",
    [
        np.array([], dtype=float),
        np.array([1.0], dtype=float),
        np.array(
            [
                [1.0, 2.0],
                [3.0, 4.0],
            ],
            dtype=float,
        ),
    ],
)
def test_fit_linear_regression_rejects_invalid_shape(
    values: np.ndarray,
) -> None:
    with pytest.raises(
        ValueError,
        match="values must be a one-dimensional array with at least 2 values",
    ):
        fit_linear_regression(values)
