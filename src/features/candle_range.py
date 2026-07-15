from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class CandleRangeFeature(Feature):
    @property
    def name(self) -> str:
        return "candle_range"

    @property
    def inputs(self) -> list[str]:
        return ["high", "low"]

    @property
    def outputs(self) -> list[str]:
        return ["candle_range"]

    @property
    def description(self) -> str:
        return "Measures the current candle high-to-low price range."

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = set(self.inputs) - set(df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        result = df.copy()

        result["candle_range"] = (
            result["high"] - result["low"]
        )

        return result
