from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class PreviousDayLowRejectionFeature(Feature):
    @property
    def name(self) -> str:
        return "previous_day_low_rejection"

    @property
    def inputs(self) -> list[str]:
        return ["low", "close", "previous_day_low"]

    @property
    def outputs(self) -> list[str]:
        return ["previous_day_low_rejection"]

    @property
    def description(self) -> str:
        return (
            "Detects bars that trade below the previous day low "
            "and close back above it."
        )

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = set(self.inputs) - set(df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        result = df.copy()

        result["previous_day_low_rejection"] = (
            (result["low"] < result["previous_day_low"])
            & (result["close"] > result["previous_day_low"])
        )

        return result
