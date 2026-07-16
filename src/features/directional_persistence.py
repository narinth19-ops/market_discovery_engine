from __future__ import annotations

import numpy as np
import pandas as pd

from src.features.base import Feature


class DirectionalPersistenceFeature(Feature):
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
        return "directional_persistence"

    @property
    def inputs(self) -> list[str]:
        return ["close"]

    @property
    def outputs(self) -> list[str]:
        return [
            f"directional_persistence_{self.period}",
        ]

    @property
    def description(self) -> str:
        return (
            "Measures the average signed direction "
            f"of close transitions over {self.period} bars."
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

        close = result["close"]

        direction = pd.Series(
            np.sign(close.diff()),
            index=close.index,
            dtype=float,
        )

        persistence = (
            direction
            .rolling(
                window=self.period - 1,
                min_periods=self.period - 1,
            )
            .mean()
        )

        complete_window = (
            close
            .rolling(
                window=self.period,
                min_periods=self.period,
            )
            .count()
            .eq(self.period)
        )

        result[self.outputs[0]] = (
            persistence.where(complete_window)
        )

        return result
