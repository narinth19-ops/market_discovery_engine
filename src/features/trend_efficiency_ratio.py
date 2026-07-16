from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class TrendEfficiencyRatioFeature(Feature):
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
        return "trend_efficiency_ratio"

    @property
    def inputs(self) -> list[str]:
        return ["close"]

    @property
    def outputs(self) -> list[str]:
        return [
            f"trend_efficiency_ratio_{self.period}",
        ]

    @property
    def description(self) -> str:
        return (
            "Measures absolute net close movement relative "
            f"to total close path length over {self.period} bars."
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

        close = result["close"]

        net_movement = (
            close - close.shift(self.period - 1)
        ).abs()

        path_length = (
            close.diff()
            .abs()
            .rolling(
                window=self.period - 1,
                min_periods=self.period - 1,
            )
            .sum()
        )

        efficiency = (
            net_movement
            / path_length.where(path_length > 0)
        )

        constant_window = (
            path_length.eq(0)
            & net_movement.eq(0)
        )

        result[self.outputs[0]] = (
            efficiency.where(
                ~constant_window,
                0.0,
            )
        )

        return result
