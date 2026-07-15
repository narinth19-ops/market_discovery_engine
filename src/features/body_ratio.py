from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class BodyRatioFeature(Feature):
    @property
    def name(self) -> str:
        return "body_ratio"

    @property
    def inputs(self) -> list[str]:
        return ["body_size", "candle_range"]

    @property
    def outputs(self) -> list[str]:
        return ["body_ratio"]

    @property
    def description(self) -> str:
        return "Measures candle body size as a proportion of candle range."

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

        result["body_ratio"] = (
            result["body_size"] / valid_range
        )

        return result
