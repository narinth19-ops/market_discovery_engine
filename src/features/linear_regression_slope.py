from __future__ import annotations

import numpy as np
import pandas as pd

from src.features.base import Feature


class LinearRegressionSlopeFeature(Feature):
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
        return "linear_regression_slope"

    @property
    def inputs(self) -> list[str]:
        return ["close"]

    @property
    def outputs(self) -> list[str]:
        return [
            f"linear_regression_slope_{self.period}",
        ]

    @property
    def description(self) -> str:
        return (
            "Measures the least-squares linear regression "
            f"slope of close over {self.period} bars."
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
        denominator = float(
            np.dot(
                centered_x,
                centered_x,
            )
        )

        result[self.outputs[0]] = (
            result["close"]
            .rolling(
                window=self.period,
                min_periods=self.period,
            )
            .apply(
                lambda values: float(
                    np.dot(
                        centered_x,
                        values,
                    )
                    / denominator
                ),
                raw=True,
            )
        )

        return result
