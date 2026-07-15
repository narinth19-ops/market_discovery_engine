from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class BodySizeFeature(Feature):
    @property
    def name(self) -> str:
        return "body_size"

    @property
    def inputs(self) -> list[str]:
        return ["open", "close"]

    @property
    def outputs(self) -> list[str]:
        return ["body_size"]

    @property
    def description(self) -> str:
        return "Measures the absolute open-to-close candle body size."

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = set(self.inputs) - set(df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        result = df.copy()

        result["body_size"] = (
            result["close"] - result["open"]
        ).abs()

        return result
