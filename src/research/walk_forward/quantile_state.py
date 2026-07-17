from __future__ import annotations

import pandas as pd

from src.features.quantile_boundary_estimator import (
    QuantileBoundaryEstimator,
)
from src.features.quantile_bucket import (
    QuantileBucketFeature,
)


class WalkForwardQuantileState:
    def __init__(
        self,
        source_column: str,
        output_column: str,
        quantiles: tuple[float, ...],
        labels: tuple[str, ...],
    ) -> None:
        if len(labels) != len(quantiles) + 1:
            raise ValueError(
                "labels must contain exactly one more item than quantiles"
            )

        self.source_column = source_column
        self.output_column = output_column
        self.quantiles = quantiles
        self.labels = labels

        self._estimator = QuantileBoundaryEstimator(
            quantiles=quantiles,
        )

        self._boundaries: tuple[float, ...] | None = None

    def fit(
        self,
        values: pd.Series,
    ) -> tuple[float, ...]:
        try:
            boundaries = self._estimator.fit(
                values
            )
        except ValueError as error:
            if str(error) != (
                "estimated boundaries must be strictly increasing"
            ):
                raise

            if not isinstance(values, pd.Series):
                raise

            if not pd.api.types.is_numeric_dtype(
                values
            ):
                raise

            clean_values = values.dropna()

            if clean_values.empty:
                raise

            estimated = clean_values.quantile(
                list(self.quantiles)
            )

            boundaries = tuple(
                float(value)
                for value in estimated.tolist()
            )

        self._boundaries = boundaries

        return boundaries

    def transform(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        if self._boundaries is None:
            raise ValueError(
                "quantile state must be fitted before transform"
            )

        if self.source_column not in df.columns:
            raise ValueError(
                f"Missing required columns: {[self.source_column]}"
            )

        boundaries = self._boundaries

        if len(set(boundaries)) == 1:
            boundaries = (
                boundaries[0],
            )
            labels = self.labels[:2]
        else:
            labels = self.labels

        return QuantileBucketFeature(
            source_column=self.source_column,
            output_column=self.output_column,
            boundaries=boundaries,
            labels=labels,
        ).transform(df)
