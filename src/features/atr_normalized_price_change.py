from __future__ import annotations

import pandas as pd

from src.features.binary_feature import BinaryFeature


class ATRNormalizedPriceChangeFeature(BinaryFeature):
    def __init__(
        self,
        change_period: int = 20,
        atr_period: int = 14,
    ) -> None:
        if (
            isinstance(change_period, bool)
            or not isinstance(change_period, int)
            or change_period < 1
            or isinstance(atr_period, bool)
            or not isinstance(atr_period, int)
            or atr_period < 2
        ):
            raise ValueError(
                "change_period must be a positive integer "
                "and atr_period must be an integer "
                "greater than or equal to 2"
            )

        super().__init__(
            left_column=f"price_change_{change_period}",
            right_column=f"atr_{atr_period}",
            output_column=(
                "atr_normalized_price_change_"
                f"{change_period}_{atr_period}"
            ),
        )

        self.change_period = change_period
        self.atr_period = atr_period

    @property
    def name(self) -> str:
        return "atr_normalized_price_change"

    @property
    def description(self) -> str:
        return (
            "Measures signed price change "
            f"for period {self.change_period} "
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
