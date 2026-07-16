from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class PriceChangeFeature(Feature):
    def __init__(
        self,
        period: int = 20,
    ) -> None:
        if (
            isinstance(period, bool)
            or not isinstance(period, int)
            or period < 1
        ):
            raise ValueError(
                "period must be a positive integer"
            )

        self.period = period

    @property
    def name(self) -> str:
        return "price_change"

    @property
    def inputs(self) -> list[str]:
        return ["close"]

    @property
    def outputs(self) -> list[str]:
        return [
            f"price_change_{self.period}",
        ]

    @property
    def description(self) -> str:
        return (
            "Measures signed close change relative "
            f"to the close {self.period} bars earlier."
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
            - result["close"].shift(self.period)
        )

        return result
