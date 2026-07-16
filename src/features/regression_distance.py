from __future__ import annotations

import numpy as np
import pandas as pd

from src.features.base import Feature


class RegressionDistanceFeature(Feature):
    def __init__(
        self,
        period: int = 20,
    ) -> None:
        if (
            isinstance(period, bool)
            or not isinstance(period, int)
            or period < 2
        ):
            raise ValueError(
                "period must be an integer greater than or equal to 2"
            )

        self.period = period

    @property
    def name(self) -> str:
        return "regression_distance"

    @property
    def inputs(self) -> list[str]:
        return ["close"]

    @property
    def outputs(self) -> list[str]:
        return [
            f"regression_distance_{self.period}",
        ]

    @property
    def description(self) -> str:
        return (
            "Measures signed close distance from "
            f"the fitted regression endpoint over {self.period} bars."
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

        x = np.arange(
            self.period,
            dtype=float,
        )
        mean_x = float(x.mean())
        centered_x = x - mean_x
        denominator = float(
            np.dot(
                centered_x,
                centered_x,
            )
        )
        endpoint_x = float(self.period - 1)

        def calculate_distance(
            values: np.ndarray,
        ) -> float:
            mean_y = float(values.mean())

            slope = float(
                np.dot(
                    centered_x,
                    values,
                )
                / denominator
            )

            intercept = (
                mean_y
                - slope * mean_x
            )

            fitted_endpoint = (
                intercept
                + slope * endpoint_x
            )

            return float(
                values[-1]
                - fitted_endpoint
            )

        result[self.outputs[0]] = (
            result["close"]
            .rolling(
                window=self.period,
                min_periods=self.period,
            )
            .apply(
                calculate_distance,
                raw=True,
            )
        )

        return result
