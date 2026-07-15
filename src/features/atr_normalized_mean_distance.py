from __future__ import annotations

import pandas as pd

from src.features.binary_feature import BinaryFeature


class ATRNormalizedMeanDistanceFeature(BinaryFeature):
    def __init__(
        self,
        mean_window: int = 20,
        atr_period: int = 14,
    ) -> None:
        if (
            isinstance(mean_window, bool)
            or not isinstance(mean_window, int)
            or mean_window < 2
            or isinstance(atr_period, bool)
            or not isinstance(atr_period, int)
            or atr_period < 2
        ):
            raise ValueError(
                "mean_window and atr_period must be integers "
                "greater than or equal to 2"
            )

        super().__init__(
            left_column=(
                f"rolling_mean_distance_{mean_window}"
            ),
            right_column=f"atr_{atr_period}",
            output_column=(
                "atr_normalized_mean_distance_"
                f"{mean_window}_{atr_period}"
            ),
        )

        self.mean_window = mean_window
        self.atr_period = atr_period

    @property
    def name(self) -> str:
        return "atr_normalized_mean_distance"

    @property
    def description(self) -> str:
        return (
            "Measures signed rolling mean distance "
            f"for window {self.mean_window} "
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
