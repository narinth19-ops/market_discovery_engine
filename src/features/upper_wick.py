from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class UpperWickFeature(Feature):
    @property
    def name(self) -> str:
        return "upper_wick"

    @property
    def inputs(self) -> list[str]:
        return ["open", "high", "close"]

    @property
    def outputs(self) -> list[str]:
        return ["upper_wick"]

    @property
    def description(self) -> str:
        return "Measures the distance from the candle body top to the high."

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = set(self.inputs) - set(df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        result = df.copy()

        body_top = result[["open", "close"]].max(
            axis=1,
            skipna=False,
        )

        result["upper_wick"] = (
            result["high"] - body_top
        )

        return result
