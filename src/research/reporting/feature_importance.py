from __future__ import annotations

import numpy as np
import pandas as pd


class FeatureImportanceReport:
    REQUIRED_COLUMNS = {
        "feature",
        "value",
        "count",
        "valid_profit_factor_count",
        "valid_mean_r_count",
        "avg_profit_factor",
        "avg_mean_r",
    }

    OUTPUT_COLUMNS = [
        "feature",
        "value_count",
        "total_candidate_count",
        "valid_profit_factor_count",
        "valid_mean_r_count",
        "profit_factor_coverage",
        "mean_r_coverage",
        "avg_profit_factor",
        "best_profit_factor",
        "avg_mean_r",
        "best_mean_r",
    ]

    def build(
        self,
        feature_summary: pd.DataFrame,
    ) -> pd.DataFrame:
        missing = self.REQUIRED_COLUMNS - set(feature_summary.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        if feature_summary.empty:
            return pd.DataFrame(columns=self.OUTPUT_COLUMNS)

        rows: list[dict[str, object]] = []

        for feature, group in feature_summary.groupby(
            "feature",
            sort=False,
        ):
            total_candidate_count = int(group["count"].sum())
            valid_pf_count = int(
                group["valid_profit_factor_count"].sum()
            )
            valid_mean_r_count = int(
                group["valid_mean_r_count"].sum()
            )

            weighted_pf_sum = (
                group["avg_profit_factor"]
                * group["valid_profit_factor_count"]
            ).sum(min_count=1)

            weighted_mean_r_sum = (
                group["avg_mean_r"]
                * group["valid_mean_r_count"]
            ).sum(min_count=1)

            avg_profit_factor = (
                weighted_pf_sum / valid_pf_count
                if valid_pf_count > 0
                else np.nan
            )

            avg_mean_r = (
                weighted_mean_r_sum / valid_mean_r_count
                if valid_mean_r_count > 0
                else np.nan
            )

            rows.append(
                {
                    "feature": feature,
                    "value_count": int(group["value"].nunique()),
                    "total_candidate_count": total_candidate_count,
                    "valid_profit_factor_count": valid_pf_count,
                    "valid_mean_r_count": valid_mean_r_count,
                    "profit_factor_coverage": (
                        valid_pf_count / total_candidate_count
                        if total_candidate_count > 0
                        else 0.0
                    ),
                    "mean_r_coverage": (
                        valid_mean_r_count / total_candidate_count
                        if total_candidate_count > 0
                        else 0.0
                    ),
                    "avg_profit_factor": avg_profit_factor,
                    "best_profit_factor": (
                        group["avg_profit_factor"].max()
                        if valid_pf_count > 0
                        else np.nan
                    ),
                    "avg_mean_r": avg_mean_r,
                    "best_mean_r": (
                        group["avg_mean_r"].max()
                        if valid_mean_r_count > 0
                        else np.nan
                    ),
                }
            )

        result = pd.DataFrame(rows, columns=self.OUTPUT_COLUMNS)

        return result.sort_values(
            [
                "profit_factor_coverage",
                "avg_profit_factor",
                "avg_mean_r",
            ],
            ascending=[False, False, False],
            na_position="last",
        ).reset_index(drop=True)
