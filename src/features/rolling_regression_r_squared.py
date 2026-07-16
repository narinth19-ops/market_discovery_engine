from __future__ import annotations

import numpy as np
import pandas as pd

from src.features.base import Feature


class RollingRegressionRSquaredFeature(Feature):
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
        return "rolling_regression_r_squared"

    @property
    def inputs(self) -> list[str]:
        return ["close"]

    @property
    def outputs(self) -> list[str]:
        return [
            f"rolling_regression_r_squared_{self.period}",
        ]

    @property
    def description(self) -> str:
        return (
            "Measures the proportion of close variance "
            f"explained by a linear regression over {self.period} bars."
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
        centered_x = x - x.mean()
        x_sum_of_squares = float(
            np.dot(
                centered_x,
                centered_x,
            )
        )

        def calculate_r_squared(
            values: np.ndarray,
        ) -> float:
            centered_y = values - values.mean()
            y_sum_of_squares = float(
                np.dot(
                    centered_y,
                    centered_y,
                )
            )

            if y_sum_of_squares == 0.0:
                return 0.0

            covariance_sum = float(
                np.dot(
                    centered_x,
                    centered_y,
                )
            )

            r_squared = (
                covariance_sum * covariance_sum
            ) / (
                x_sum_of_squares * y_sum_of_squares
            )

            return float(
                np.clip(
                    r_squared,
                    0.0,
                    1.0,
                )
            )

        result[self.outputs[0]] = (
            result["close"]
            .rolling(
                window=self.period,
                min_periods=self.period,
            )
            .apply(
                calculate_r_squared,
                raw=True,
            )
        )

        return result
