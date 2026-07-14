from __future__ import annotations

import pandas as pd
from scipy import stats


class OneSampleEdgeTest:
    def calculate(
        self,
        outcomes: pd.Series,
    ) -> float:
        if outcomes.empty:
            raise ValueError(
                "outcomes cannot be empty"
            )

        if outcomes.isna().any():
            raise ValueError(
                "outcomes contains NaN"
            )

        if not pd.api.types.is_numeric_dtype(
            outcomes
        ):
            raise ValueError(
                "outcomes must be numeric"
            )

        if not outcomes.map(
            lambda value: pd.notna(value)
        ).all():
            raise ValueError(
                "invalid outcomes"
            )

        _, p_value = stats.ttest_1samp(
            outcomes,
            popmean=0,
            alternative="greater",
        )

        return float(p_value)
