from __future__ import annotations

import pandas as pd


class QuantileBoundaryEstimator:
    def __init__(
        self,
        quantiles: tuple[float, ...],
    ) -> None:
        if not quantiles:
            raise ValueError("quantiles must not be empty")

        if any(
            quantile <= 0 or quantile >= 1
            for quantile in quantiles
        ):
            raise ValueError(
                "quantiles must be between zero and one"
            )

        if any(
            left >= right
            for left, right in zip(
                quantiles,
                quantiles[1:],
            )
        ):
            raise ValueError(
                "quantiles must be strictly increasing"
            )

        self.quantiles = quantiles

    def fit(
        self,
        values: pd.Series,
    ) -> tuple[float, ...]:
        if not isinstance(values, pd.Series):
            raise TypeError(
                "values must be a pandas Series"
            )

        if not pd.api.types.is_numeric_dtype(values):
            raise TypeError(
                "values must be numeric"
            )

        clean_values = values.dropna()

        if clean_values.empty:
            raise ValueError(
                "values must contain at least one non-null value"
            )

        estimated = clean_values.quantile(
            list(self.quantiles)
        )

        boundaries = tuple(
            float(value)
            for value in estimated.tolist()
        )

        if any(
            left >= right
            for left, right in zip(
                boundaries,
                boundaries[1:],
            )
        ):
            raise ValueError(
                "estimated boundaries must be strictly increasing"
            )

        return boundaries
