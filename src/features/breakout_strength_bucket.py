from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class BreakoutStrengthBucketFeature(Feature):
    """
    Buckets breakout strength into stable ATR-based groups.
    """

    @property
    def name(self) -> str:
        return "breakout_strength_bucket"

    @property
    def inputs(self) -> list[str]:
        return ["breakout_strength"]

    @property
    def outputs(self) -> list[str]:
        return ["breakout_strength_bucket"]

    @property
    def description(self) -> str:
        return "Stable bucket labels for breakout strength normalized by ATR."

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = set(self.inputs) - set(df.columns)

        if missing:
            raise ValueError(f"Missing required columns: {sorted(missing)}")

        result = df.copy()

        strength = result["breakout_strength"]

        result["breakout_strength_bucket"] = pd.NA

        result.loc[strength <= 0, "breakout_strength_bucket"] = "none"
        result.loc[(strength > 0) & (strength <= 0.25), "breakout_strength_bucket"] = "Q1"
        result.loc[(strength > 0.25) & (strength <= 0.50), "breakout_strength_bucket"] = "Q2"
        result.loc[(strength > 0.50) & (strength <= 1.00), "breakout_strength_bucket"] = "Q3"
        result.loc[strength > 1.00, "breakout_strength_bucket"] = "Q4"

        return result
