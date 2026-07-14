from __future__ import annotations

import pandas as pd

from src.research.statistics.benjamini_hochberg import (
    BenjaminiHochbergCorrection,
)


class BatchFDRValidator:
    REQUIRED_COLUMNS = {
        "candidate",
        "p_value",
    }

    def validate(
        self,
        results: pd.DataFrame,
        *,
        alpha: float = 0.05,
    ) -> pd.DataFrame:
        missing_columns = (
            self.REQUIRED_COLUMNS
            - set(results.columns)
        )

        if missing_columns:
            raise ValueError(
                f"Missing required columns: {missing_columns}"
            )

        correction = BenjaminiHochbergCorrection()

        return correction.correct(
            results.copy(deep=True),
            p_value_column="p_value",
            alpha=alpha,
        )
