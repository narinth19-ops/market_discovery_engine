from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class ClosePositionFeature(Feature):
    @property
    def name(self) -> str:
        return "close_position"

    @property
    def inputs(self) -> list[str]:
        return ["close", "low", "candle_range"]

    @property
    def outputs(self) -> list[str]:
        return ["close_position"]

    @property
    def description(self) -> str:
        return "Measures the close position within the candle range."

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

        result["close_position"] = (
            result["close"] - result["low"]
        ) / valid_range

        return result
