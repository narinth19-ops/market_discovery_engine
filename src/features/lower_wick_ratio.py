from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class LowerWickRatioFeature(Feature):
    @property
    def name(self) -> str:
        return "lower_wick_ratio"

    @property
    def inputs(self) -> list[str]:
        return ["lower_wick", "candle_range"]

    @property
    def outputs(self) -> list[str]:
        return ["lower_wick_ratio"]

    @property
    def description(self) -> str:
        return "Measures lower wick as a proportion of candle range."

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = set(self.inputs) - set(df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        result = df.copy()

        valid_range = result["candle_range"].where(
            result["candle_range"] > 0
        )

        result["lower_wick_ratio"] = (
            result["lower_wick"] / valid_range
        )

        return result
