from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class RateOfChangeFeature(Feature):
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
        return "rate_of_change"

    @property
    def inputs(self) -> list[str]:
        return ["close"]

    @property
    def outputs(self) -> list[str]:
        return [
            f"rate_of_change_{self.period}",
        ]

    @property
    def description(self) -> str:
        return (
            "Measures proportional close change relative "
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

        lagged_close = result["close"].shift(
            self.period
        )
        valid_lagged_close = lagged_close.where(
            lagged_close != 0
        )

        result[self.outputs[0]] = (
            result["close"] / valid_lagged_close
        ) - 1.0

        return result
