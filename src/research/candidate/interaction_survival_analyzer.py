from __future__ import annotations

import pandas as pd


class InteractionSurvivalAnalyzer:
    def summarize(
        self,
        observations: pd.DataFrame,
    ) -> pd.DataFrame:
        summary = (
            observations
            .groupby("candidate", as_index=False)
            .agg(
                years=("test_year", "nunique"),
                rows=("test_year", "size"),
                mean_r=("mean_r", "mean"),
                mean_r_std=("mean_r", "std"),
                avg_profit_factor=("profit_factor", "mean"),
                min_profit_factor=("profit_factor", "min"),
            )
        )

        summary["robustness_score"] = (
            summary["years"]
            * summary["avg_profit_factor"]
        )

        summary = (
            summary
            .sort_values(
                ["years", "rows"],
                ascending=False,
            )
            .reset_index(drop=True)
        )

        return summary
