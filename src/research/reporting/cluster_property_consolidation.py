from __future__ import annotations

import pandas as pd


class ClusterPropertyConsolidationReportBuilder:
    REQUIRED_COLUMNS = {
        "cluster_id",
        "cluster_rank",
        "cluster_representative",
        "family_id",
        "added_dimension",
        "added_value",
        "mean_yearly_r",
        "positive_year_ratio",
        "mean_profit_factor",
        "expansion_stability_score",
        "mean_posterior_lift",
        "mean_support_reliability",
    }

    OUTPUT_COLUMNS = [
        "property",
        "property_value",
        "cluster_count",
        "family_count",
        "mean_yearly_r",
        "mean_positive_year_ratio",
        "mean_profit_factor",
        "mean_expansion_stability",
        "mean_posterior_lift",
        "mean_support_reliability",
        "property_rank",
    ]

    def build(
        self,
        source: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            source
        )

        result = (
            source
            .groupby(
                [
                    "added_dimension",
                    "added_value",
                ],
                as_index=False,
                sort=True,
            )
            .agg(
                cluster_count=(
                    "cluster_id",
                    "nunique",
                ),
                family_count=(
                    "family_id",
                    "nunique",
                ),
                mean_yearly_r=(
                    "mean_yearly_r",
                    "mean",
                ),
                mean_positive_year_ratio=(
                    "positive_year_ratio",
                    "mean",
                ),
                mean_profit_factor=(
                    "mean_profit_factor",
                    "mean",
                ),
                mean_expansion_stability=(
                    "expansion_stability_score",
                    "mean",
                ),
                mean_posterior_lift=(
                    "mean_posterior_lift",
                    "mean",
                ),
                mean_support_reliability=(
                    "mean_support_reliability",
                    "mean",
                ),
            )
        )

        result = result.rename(
            columns={
                "added_dimension": "property",
                "added_value": "property_value",
            }
        )

        result = (
            result
            .sort_values(
                [
                    "cluster_count",
                    "family_count",
                    "mean_expansion_stability",
                    "mean_posterior_lift",
                    "mean_yearly_r",
                    "property",
                    "property_value",
                ],
                ascending=[
                    False,
                    False,
                    False,
                    False,
                    False,
                    True,
                    True,
                ],
                kind="stable",
            )
            .reset_index(drop=True)
        )

        result.insert(
            len(result.columns),
            "property_rank",
            range(
                1,
                len(result) + 1,
            ),
        )

        return result.loc[
            :,
            self.OUTPUT_COLUMNS,
        ]

    @staticmethod
    def _validate_columns(
        source: pd.DataFrame,
    ) -> None:
        missing = (
            ClusterPropertyConsolidationReportBuilder.REQUIRED_COLUMNS
            -
            set(source.columns)
        )

        if missing:
            raise ValueError(
                f"missing required columns: {sorted(missing)}"
            )
