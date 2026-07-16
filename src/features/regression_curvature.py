from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class RegressionCurvatureFeature(Feature):
    def __init__(
        self,
        regression_period: int = 20,
        lag: int = 1,
    ) -> None:
        if (
            isinstance(regression_period, bool)
            or not isinstance(regression_period, int)
            or regression_period < 2
            or isinstance(lag, bool)
            or not isinstance(lag, int)
            or lag < 1
        ):
            raise ValueError(
                "regression_period must be an integer "
                "greater than or equal to 2 and lag "
                "must be a positive integer"
            )

        self.regression_period = regression_period
        self.lag = lag

    @property
    def name(self) -> str:
        return "regression_curvature"

    @property
    def inputs(self) -> list[str]:
        return [
            f"linear_regression_slope_{self.regression_period}",
        ]

    @property
    def outputs(self) -> list[str]:
        return [
            "regression_curvature_"
            f"{self.regression_period}_{self.lag}",
        ]

    @property
    def description(self) -> str:
        return (
            "Measures the discrete change in linear regression "
            f"slope over {self.lag} bars for regression period "
            f"{self.regression_period}."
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

        slope = result[self.inputs[0]]

        result[self.outputs[0]] = (
            slope
            - slope.shift(self.lag)
        )

        return result
