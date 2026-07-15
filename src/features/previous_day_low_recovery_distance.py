from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class PreviousDayLowRecoveryDistanceFeature(Feature):
    @property
    def name(self) -> str:
        return "previous_day_low_recovery_distance"

    @property
    def inputs(self) -> list[str]:
        return ["close", "previous_day_low"]

    @property
    def outputs(self) -> list[str]:
        return ["previous_day_low_recovery_distance"]

    @property
    def description(self) -> str:
        return (
            "Measures non-negative close recovery "
            "above the previous day low."
        )

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = set(self.inputs) - set(df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        result = df.copy()

        distance = (
            result["close"] - result["previous_day_low"]
        )

        result["previous_day_low_recovery_distance"] = (
            distance.clip(lower=0)
        )

        return result
