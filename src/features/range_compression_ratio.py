from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class RangeCompressionRatioFeature(Feature):
    def __init__(
        self,
        window: int = 20,
    ) -> None:
        if (
            isinstance(window, bool)
            or not isinstance(window, int)
            or window < 2
        ):
            raise ValueError(
                "window must be an integer greater than or equal to 2"
            )

        self.window = window

    @property
    def name(self) -> str:
        return "range_compression_ratio"

    @property
    def inputs(self) -> list[str]:
        return [
            "high",
            "low",
        ]

    @property
    def outputs(self) -> list[str]:
        return [
            f"range_compression_ratio_{self.window}",
        ]

    @property
    def description(self) -> str:
        return (
            "Measures current candle range relative to "
            f"the {self.window}-bar average range."
        )

    def transform(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        missing = set(self.inputs) - set(df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        result = df.copy()

        candle_range = (
            result["high"]
            - result["low"]
        )

        rolling_range = (
            candle_range
            .rolling(self.window)
            .mean()
        )

        ratio = (
            candle_range
            / rolling_range
        )

        result[self.outputs[0]] = (
            ratio
            .replace(
                [float("inf"), float("-inf")],
                pd.NA,
            )
        )

        return result
