from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class EMADistanceFeature(Feature):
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
        return "ema_distance"

    @property
    def inputs(self) -> list[str]:
        return ["close"]

    @property
    def outputs(self) -> list[str]:
        return [
            f"ema_distance_{self.period}",
        ]

    @property
    def description(self) -> str:
        return (
            "Measures signed close distance from "
            f"the {self.period}-bar exponential moving average."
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

        ema = (
            result["close"]
            .ewm(
                span=self.period,
                adjust=False,
                min_periods=self.period,
            )
            .mean()
        )

        result[self.outputs[0]] = (
            result["close"] - ema
        )

        return result
