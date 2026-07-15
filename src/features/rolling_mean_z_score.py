from __future__ import annotations

import pandas as pd

from src.features.binary_feature import BinaryFeature


class RollingMeanZScoreFeature(BinaryFeature):
    def __init__(
        self,
        window: int = 20,
    ) -> None:
        if (
            isinstance(window, bool)
            or not isinstance(window, int)
            or window < 2
        ):
            raise ValueError(
                "window must be an integer greater than or equal to 2"
            )

        super().__init__(
            left_column=(
                f"rolling_mean_distance_{window}"
            ),
            right_column=(
                f"rolling_standard_deviation_{window}"
            ),
            output_column=(
                f"rolling_mean_z_score_{window}"
            ),
        )

        self.window = window

    @property
    def name(self) -> str:
        return "rolling_mean_z_score"

    @property
    def description(self) -> str:
        return (
            "Measures signed rolling mean distance "
            f"for window {self.window} "
            "in rolling standard deviation units."
        )

    def compute(
        self,
        left: pd.Series,
        right: pd.Series,
    ) -> pd.Series:
        valid_standard_deviation = right.where(
            right > 0
        )

        return left / valid_standard_deviation
