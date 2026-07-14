from __future__ import annotations

import math
from collections.abc import Sequence

import pandas as pd
from statsmodels.stats.power import (
    TTestPower,
)


class StatisticalPowerMethod:
    def calculate(
        self,
        outcomes: Sequence[float],
        *,
        alpha: float = 0.05,
    ) -> float:
        values = pd.Series(outcomes)

        if values.empty:
            raise ValueError(
                "outcomes cannot be empty"
            )

        if values.isna().any():
            raise ValueError(
                "outcomes contains NaN"
            )

        if not pd.api.types.is_numeric_dtype(
            values
        ):
            raise ValueError(
                "outcomes must be numeric"
            )

        values = values.astype(float)

        if not math.isfinite(
            float(values.mean())
        ):
            raise ValueError(
                "outcomes contains invalid values"
            )

        standard_deviation = float(
            values.std(ddof=1)
        )

        if (
            not math.isfinite(standard_deviation)
            or standard_deviation == 0
        ):
            raise ValueError(
                "outcomes standard deviation invalid"
            )

        effect_size = (
            float(values.mean())
            / standard_deviation
        )

        power = TTestPower().solve_power(
            effect_size=effect_size,
            nobs=len(values),
            alpha=alpha,
            alternative="larger",
        )

        power = float(power)

        if not math.isfinite(power):
            raise ValueError(
                "invalid statistical power"
            )

        return min(
            max(power, 0.0),
            1.0,
        )
