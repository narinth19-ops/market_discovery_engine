from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class PreviousDayHighSweepDistanceFeature(Feature):
    @property
    def name(self) -> str:
        return "previous_day_high_sweep_distance"

    @property
    def inputs(self) -> list[str]:
        return ["high", "previous_day_high"]

    @property
    def outputs(self) -> list[str]:
        return ["previous_day_high_sweep_distance"]

    @property
    def description(self) -> str:
        return (
            "Measures non-negative price penetration "
            "above the previous day high."
        )

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = set(self.inputs) - set(df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        result = df.copy()

        distance = (
            result["high"] - result["previous_day_high"]
        )

        result["previous_day_high_sweep_distance"] = (
            distance.clip(lower=0)
        )

        return result
