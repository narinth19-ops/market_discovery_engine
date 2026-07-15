from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class PreviousDayHighRejectionFeature(Feature):
    @property
    def name(self) -> str:
        return "previous_day_high_rejection"

    @property
    def inputs(self) -> list[str]:
        return ["high", "close", "previous_day_high"]

    @property
    def outputs(self) -> list[str]:
        return ["previous_day_high_rejection"]

    @property
    def description(self) -> str:
        return (
            "Detects bars that trade above the previous day high "
            "and close back below it."
        )

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = set(self.inputs) - set(df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        result = df.copy()

        result["previous_day_high_rejection"] = (
            (result["high"] > result["previous_day_high"])
            & (result["close"] < result["previous_day_high"])
        )

        return result
