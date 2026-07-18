from __future__ import annotations

import numpy as np
import pandas as pd

from src.features.base import Feature


class ParkinsonVolatilityFeature(Feature):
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
        return "parkinson_volatility"

    @property
    def inputs(self) -> list[str]:
        return [
            "high",
            "low",
        ]

    @property
    def outputs(self) -> list[str]:
        return [
            f"parkinson_volatility_{self.window}"
        ]

    @property
    def description(self) -> str:
        return (
            "Measures rolling Parkinson volatility from "
            f"high-low log ranges over a {self.window}-bar window."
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

        log_range_squared = np.square(
            np.log(
                result["high"]
                / result["low"]
            )
        )

        rolling_mean = log_range_squared.rolling(
            window=self.window,
            min_periods=self.window,
        ).mean()

        result[self.outputs[0]] = np.sqrt(
            rolling_mean
            / (4.0 * np.log(2.0))
        )

        return result
