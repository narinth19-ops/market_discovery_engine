from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class RollingMeanVelocityFeature(Feature):
    def __init__(
        self,
        window: int = 20,
        lag: int = 1,
    ) -> None:
        if (
            isinstance(window, bool)
            or not isinstance(window, int)
            or window < 2
            or isinstance(lag, bool)
            or not isinstance(lag, int)
            or lag < 1
        ):
            raise ValueError(
                "window must be an integer greater than or equal "
                "to 2 and lag must be a positive integer"
            )

        self.window = window
        self.lag = lag

    @property
    def name(self) -> str:
        return "rolling_mean_velocity"

    @property
    def inputs(self) -> list[str]:
        return [
            f"rolling_mean_{self.window}",
        ]

    @property
    def outputs(self) -> list[str]:
        return [
            "rolling_mean_velocity_"
            f"{self.window}_{self.lag}",
        ]

    @property
    def description(self) -> str:
        return (
            "Measures the discrete change in the "
            f"{self.window}-bar rolling mean "
            f"over {self.lag} bars."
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

        rolling_mean = result[self.inputs[0]]

        result[self.outputs[0]] = (
            rolling_mean
            - rolling_mean.shift(self.lag)
        )

        return result
