from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class LinearRegressionResult:
    slope: float
    intercept: float
    fitted_endpoint: float
    endpoint_residual: float
    r_squared: float
    residual_volatility: float


def fit_linear_regression(
    values: np.ndarray,
) -> LinearRegressionResult:
    if (
        values.ndim != 1
        or values.size < 2
    ):
        raise ValueError(
            "values must be a one-dimensional array with at least 2 values"
        )

    x = np.arange(
        values.size,
        dtype=float,
    )

    mean_x = float(x.mean())
    mean_y = float(values.mean())

    centered_x = x - mean_x
    centered_y = values - mean_y

    x_sum_of_squares = float(
        np.dot(
            centered_x,
            centered_x,
        )
    )

    y_sum_of_squares = float(
        np.dot(
            centered_y,
            centered_y,
        )
    )

    covariance_sum = float(
        np.dot(
            centered_x,
            centered_y,
        )
    )

    slope = covariance_sum / x_sum_of_squares

    intercept = (
        mean_y
        - slope * mean_x
    )

    endpoint_x = float(values.size - 1)

    fitted_endpoint = (
        intercept
        + slope * endpoint_x
    )

    endpoint_residual = float(
        values[-1]
        - fitted_endpoint
    )

    fitted_values = (
        intercept
        + slope * x
    )

    residuals = values - fitted_values

    residual_volatility = float(
        np.sqrt(
            np.mean(
                residuals * residuals
            )
        )
    )

    if y_sum_of_squares == 0.0:
        r_squared = 0.0
    else:
        r_squared = float(
            np.clip(
                (
                    covariance_sum
                    * covariance_sum
                )
                / (
                    x_sum_of_squares
                    * y_sum_of_squares
                ),
                0.0,
                1.0,
            )
        )

    return LinearRegressionResult(
        slope=float(slope),
        intercept=float(intercept),
        fitted_endpoint=float(fitted_endpoint),
        endpoint_residual=endpoint_residual,
        r_squared=r_squared,
        residual_volatility=residual_volatility,
    )
