from __future__ import annotations

import pandas as pd

from src.features.base import Feature
from src.features.regression_kernel import (
    fit_linear_regression,
)


class RegressionResidualVolatilityFeature(Feature):
    def __init__(
        self,
        period: int = 20,
    ) -> None:
        if (
            isinstance(period, bool)
            or not isinstance(period, int)
            or period < 2
        ):
            raise ValueError(
                "period must be an integer greater than or equal to 2"
            )

        self.period = period

    @property
    def name(self) -> str:
        return "regression_residual_volatility"

    @property
    def inputs(self) -> list[str]:
        return ["close"]

    @property
    def outputs(self) -> list[str]:
        return [
            f"regression_residual_volatility_{self.period}",
        ]

    @property
    def description(self) -> str:
        return (
            "Measures the population standard deviation "
            "of residuals around the least-squares regression "
            f"line over {self.period} bars."
        )

    def transform(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        missing = set(self.inputs) - set(df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        result = df.copy()

        result[self.outputs[0]] = (
            result["close"]
            .rolling(
                window=self.period,
                min_periods=self.period,
            )
            .apply(
                lambda values: fit_linear_regression(
                    values
                ).residual_volatility,
                raw=True,
            )
        )

        return result
