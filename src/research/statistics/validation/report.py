from __future__ import annotations

import pandas as pd


class ValidatedEdgeReportBuilder:
    REQUIRED_RANKING_COLUMNS = {
        "candidate",
    }

    REQUIRED_VALIDATION_COLUMNS = {
        "candidate",
    }

    def build(
        self,
        ranking_results: pd.DataFrame,
        validation_results: pd.DataFrame,
    ) -> pd.DataFrame:
        missing_ranking_columns = (
            self.REQUIRED_RANKING_COLUMNS
            - set(ranking_results.columns)
        )

        if missing_ranking_columns:
            raise ValueError(
                f"Missing ranking columns: {missing_ranking_columns}"
            )

        missing_validation_columns = (
            self.REQUIRED_VALIDATION_COLUMNS
            - set(validation_results.columns)
        )

        if missing_validation_columns:
            raise ValueError(
                f"Missing validation columns: {missing_validation_columns}"
            )

        if ranking_results.empty:
            return ranking_results.copy(deep=True)

        return ranking_results.copy(deep=True).merge(
            validation_results.copy(deep=True),
            on="candidate",
            how="left",
        )
