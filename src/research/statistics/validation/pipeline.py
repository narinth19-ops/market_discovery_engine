from __future__ import annotations

import pandas as pd

from src.research.statistics.validation.result import (
    StatisticalValidationResult,
)


class StatisticalValidationPipeline:
    REQUIRED_COLUMNS = {
        "candidate",
        "mean_r",
    }

    def validate(
        self,
        results: pd.DataFrame,
    ) -> StatisticalValidationResult:
        missing_columns = (
            self.REQUIRED_COLUMNS
            - set(results.columns)
        )

        if missing_columns:
            raise ValueError(
                f"Missing required columns: {missing_columns}"
            )

        return StatisticalValidationResult(
            frame=results.copy(deep=True),
            methods_applied=(),
        )
