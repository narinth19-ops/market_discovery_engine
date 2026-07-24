from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class RefinementFamilyRankingBuilder:
    REQUIRED_COLUMNS = {
        "added_dimension",
        "added_value",
        "return_gain",
        "incremental_edge_score",
        "expansion_stability_score",
    }

    OUTPUT_COLUMNS = [
        "family_rank",
        "added_dimension",
        "added_value",
        "refinement_count",
        "mean_return_gain",
        "mean_incremental_edge_score",
        "mean_stability_score",
        "family_score",
    ]

    def build(
        self,
        refinement_hierarchy: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            refinement_hierarchy
        )

        grouped = (
            refinement_hierarchy
            .groupby(
                [
                    "added_dimension",
                    "added_value",
                ],
                as_index=False,
                sort=True,
            )
            .agg(
                refinement_count=(
                    "added_dimension",
                    "count",
                ),
                mean_return_gain=(
                    "return_gain",
                    "mean",
                ),
                mean_incremental_edge_score=(
                    "incremental_edge_score",
                    "mean",
                ),
                mean_stability_score=(
                    "expansion_stability_score",
                    "mean",
                ),
            )
        )

        grouped["family_score"] = (
            grouped["mean_incremental_edge_score"]
            *
            grouped["mean_stability_score"]
            *
            grouped["refinement_count"]
            .pow(0.5)
        )

        grouped = grouped.sort_values(
            by=[
                "family_score",
                "mean_incremental_edge_score",
                "mean_stability_score",
            ],
            ascending=False,
            kind="stable",
        ).reset_index(
            drop=True
        )

        grouped.insert(
            0,
            "family_rank",
            range(
                1,
                len(grouped) + 1,
            ),
        )

        return grouped.loc[
            :,
            self.OUTPUT_COLUMNS,
        ]

    @staticmethod
    def _validate_columns(
        df: pd.DataFrame,
    ) -> None:
        missing = (
            RefinementFamilyRankingBuilder.REQUIRED_COLUMNS
            -
            set(df.columns)
        )

        if missing:
            raise ValueError(
                "Missing required columns: "
                f"{sorted(missing)}"
            )
