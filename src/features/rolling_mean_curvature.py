from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class RollingMeanCurvatureFeature(Feature):
    def __init__(
        self,
        window: int = 20,
        velocity_lag: int = 1,
        curvature_lag: int = 1,
    ) -> None:
        if (
            isinstance(window, bool)
            or not isinstance(window, int)
            or window < 2
            or isinstance(velocity_lag, bool)
            or not isinstance(velocity_lag, int)
            or velocity_lag < 1
            or isinstance(curvature_lag, bool)
            or not isinstance(curvature_lag, int)
            or curvature_lag < 1
        ):
            raise ValueError(
                "window must be an integer greater than or equal "
                "to 2 and velocity_lag and curvature_lag must be "
                "positive integers"
            )

        self.window = window
        self.velocity_lag = velocity_lag
        self.curvature_lag = curvature_lag

    @property
    def name(self) -> str:
        return "rolling_mean_curvature"

    @property
    def inputs(self) -> list[str]:
        return [
            "rolling_mean_velocity_"
            f"{self.window}_{self.velocity_lag}",
        ]

    @property
    def outputs(self) -> list[str]:
        return [
            "rolling_mean_curvature_"
            f"{self.window}_"
            f"{self.velocity_lag}_"
            f"{self.curvature_lag}",
        ]

    @property
    def description(self) -> str:
        return (
            "Measures the discrete change in rolling mean "
            f"velocity for window {self.window}, velocity lag "
            f"{self.velocity_lag}, and curvature lag "
            f"{self.curvature_lag}."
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

        velocity = result[self.inputs[0]]

        result[self.outputs[0]] = (
            velocity
            - velocity.shift(self.curvature_lag)
        )

        return result
