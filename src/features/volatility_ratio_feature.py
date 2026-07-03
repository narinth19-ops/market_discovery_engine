from __future__ import annotations

import pandas as pd

from src.features.binary_feature import BinaryFeature


class VolatilityRatioFeature(BinaryFeature):
    def __init__(
        self,
        fast_period: int = 14,
        slow_period: int = 100,
    ):
        super().__init__(
            left_column=f"atr_{fast_period}",
            right_column=f"atr_{slow_period}",
            output_column=f"atr_ratio_{fast_period}_{slow_period}",
        )
        self.fast_period = fast_period
        self.slow_period = slow_period

    @property
    def name(self) -> str:
        return "volatility_ratio"

    @property
    def description(self) -> str:
        return (
            f"ATR({self.fast_period}) / ATR({self.slow_period})"
        )

    def compute(
        self,
        left: pd.Series,
        right: pd.Series,
    ) -> pd.Series:
        return left / right
