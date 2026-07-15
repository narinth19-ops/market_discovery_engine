from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class RollingStandardDeviationFeature(Feature):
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
        return "rolling_standard_deviation"

    @property
    def inputs(self) -> list[str]:
        return ["close"]

    @property
    def outputs(self) -> list[str]:
        return [
            f"rolling_standard_deviation_{self.window}"
        ]

    @property
    def description(self) -> str:
        return (
            "Measures the population standard deviation "
            f"of close over a {self.window}-bar rolling window."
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

        result[self.outputs[0]] = (
            result["close"]
            .rolling(self.window)
            .std(ddof=0)
        )

        return result
