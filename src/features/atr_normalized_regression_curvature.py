from __future__ import annotations

import pandas as pd

from src.features.binary_feature import BinaryFeature


class ATRNormalizedRegressionCurvatureFeature(
    BinaryFeature
):
    def __init__(
        self,
        regression_period: int = 20,
        lag: int = 1,
        atr_period: int = 14,
    ) -> None:
        if (
            isinstance(regression_period, bool)
            or not isinstance(regression_period, int)
            or regression_period < 2
            or isinstance(lag, bool)
            or not isinstance(lag, int)
            or lag < 1
            or isinstance(atr_period, bool)
            or not isinstance(atr_period, int)
            or atr_period < 2
        ):
            raise ValueError(
                "regression_period and atr_period must be integers "
                "greater than or equal to 2 and lag must be a "
                "positive integer"
            )

        super().__init__(
            left_column=(
                "regression_curvature_"
                f"{regression_period}_{lag}"
            ),
            right_column=f"atr_{atr_period}",
            output_column=(
                "atr_normalized_regression_curvature_"
                f"{regression_period}_{lag}_{atr_period}"
            ),
        )

        self.regression_period = regression_period
        self.lag = lag
        self.atr_period = atr_period

    @property
    def name(self) -> str:
        return "atr_normalized_regression_curvature"

    @property
    def description(self) -> str:
        return (
            "Measures regression curvature "
            f"for regression period {self.regression_period} "
            f"and lag {self.lag} "
            f"in ATR({self.atr_period}) units."
        )

    def compute(
        self,
        left: pd.Series,
        right: pd.Series,
    ) -> pd.Series:
        valid_atr = right.where(
            right > 0
        )

        return left / valid_atr
