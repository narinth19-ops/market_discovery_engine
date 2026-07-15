from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class LowerWickFeature(Feature):
    @property
    def name(self) -> str:
        return "lower_wick"

    @property
    def inputs(self) -> list[str]:
        return ["open", "low", "close"]

    @property
    def outputs(self) -> list[str]:
        return ["lower_wick"]

    @property
    def description(self) -> str:
        return "Measures the distance from the low to the candle body bottom."

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = set(self.inputs) - set(df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        result = df.copy()

        body_bottom = result[["open", "close"]].min(
            axis=1,
            skipna=False,
        )

        result["lower_wick"] = (
            body_bottom - result["low"]
        )

        return result
