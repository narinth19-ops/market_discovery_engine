from __future__ import annotations

import pandas as pd


class CanonicalEdgeRepresentativeRegistry:
    REQUIRED_COLUMNS = {
        "family_id",
        "candidate",
        "base_candidate",
        "added_dimension",
        "added_value",
        "incremental_edge_score",
        "expansion_stability_score",
        "mean_yearly_r",
        "positive_year_ratio",
        "worst_year_r",
        "mean_profit_factor",
        "mean_trades_per_year",
    }

    OUTPUT_COLUMNS = [
        "family_id",
        "added_dimension",
        "added_value",
        "candidate",
        "base_candidate",
        "family_candidate_count",
        "representative_rank",
        "representative_score",
        "incremental_edge_score",
        "expansion_stability_score",
        "mean_yearly_r",
        "positive_year_ratio",
        "worst_year_r",
        "mean_profit_factor",
        "mean_trades_per_year",
    ]

    def build(
        self,
        source: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            source
        )

        result = source.copy()

        result["representative_score"] = (
            result["incremental_edge_score"]
            *
            result["expansion_stability_score"]
            *
            result["positive_year_ratio"]
        )

        result["family_candidate_count"] = (
            result.groupby(
                [
                    "added_dimension",
                    "added_value",
                ]
            )["candidate"]
            .transform("count")
        )

        result = result.sort_values(
            by=[
                "added_dimension",
                "added_value",
                "representative_score",
            ],
            ascending=[
                True,
                True,
                False,
            ],
            kind="stable",
        )

        result["representative_rank"] = (
            result.groupby(
                [
                    "added_dimension",
                    "added_value",
                ]
            ).cumcount()
            + 1
        )

        return result.loc[
            :,
            self.OUTPUT_COLUMNS,
        ].reset_index(
            drop=True
        )

    @staticmethod
    def _validate_columns(
        source: pd.DataFrame,
    ) -> None:
        missing = (
            CanonicalEdgeRepresentativeRegistry.REQUIRED_COLUMNS
            -
            set(source.columns)
        )

        if missing:
            raise ValueError(
                "missing required columns: "
                f"{sorted(missing)}"
            )
