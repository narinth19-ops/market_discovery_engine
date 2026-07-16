from __future__ import annotations

import pandas as pd

from src.features.binary_feature import BinaryFeature


class ATRNormalizedRegressionDistanceFeature(BinaryFeature):
    def __init__(
        self,
        regression_period: int = 20,
        atr_period: int = 14,
    ) -> None:
        if (
            isinstance(regression_period, bool)
            or not isinstance(regression_period, int)
            or regression_period < 2
            or isinstance(atr_period, bool)
            or not isinstance(atr_period, int)
            or atr_period < 2
        ):
            raise ValueError(
                "regression_period and atr_period must be integers "
                "greater than or equal to 2"
            )

        super().__init__(
            left_column=(
                f"regression_distance_{regression_period}"
            ),
            right_column=f"atr_{atr_period}",
            output_column=(
                "atr_normalized_regression_distance_"
                f"{regression_period}_{atr_period}"
            ),
        )

        self.regression_period = regression_period
        self.atr_period = atr_period

    @property
    def name(self) -> str:
        return "atr_normalized_regression_distance"

    @property
    def description(self) -> str:
        return (
            "Measures signed regression distance "
            f"for period {self.regression_period} "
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
