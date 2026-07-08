from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class BreakoutStrengthFeature(Feature):
    """
    Measures how far price closes beyond the previous bar's high,
    normalized by ATR.
    """

    @property
    def name(self) -> str:
        return "breakout_strength"

    @property
    def inputs(self) -> list[str]:
        return ["high", "close", "atr_14"]

    @property
    def outputs(self) -> list[str]:
        return ["breakout_strength"]

    @property
    def description(self) -> str:
        return "Breakout distance beyond previous high normalized by ATR."

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = set(self.inputs) - set(df.columns)

        if missing:
            raise ValueError(f"Missing required columns: {sorted(missing)}")

        result = df.copy()

        previous_high = result["high"].shift(1)
        atr = result["atr_14"].replace(0, pd.NA)

        result["breakout_strength"] = (
            result["close"] - previous_high
        ) / atr

        return result
