from __future__ import annotations

import pandas as pd


class ExpansionRanker:
    REQUIRED_COLUMNS = {
        "candidate",
        "incremental_classification",
        "incremental_edge_score",
        "expansion_stability_score",
        "expansion_count",
        "sample_ratio",
    }

    OUTPUT_COLUMNS = [
        "candidate",
        "incremental_classification",
        "incremental_edge_score",
        "expansion_stability_score",
        "expansion_count",
        "sample_ratio",
        "incremental_rank_score",
    ]

    def rank_frame(
        self,
        results: pd.DataFrame,
    ) -> pd.DataFrame:
        missing = (
            self.REQUIRED_COLUMNS
            - set(results.columns)
        )

        if missing:
            raise ValueError(
                "Missing required expansion ranking columns: "
                f"{sorted(missing)}"
            )

        ranked = results.copy(
            deep=True
        )

        ranked = ranked[
            ranked["incremental_classification"]
            == "strong_incremental_edge"
        ].copy()

        if ranked.empty:
            return pd.DataFrame(
                columns=self.OUTPUT_COLUMNS
            )

        ranked["incremental_rank_score"] = (
            ranked["incremental_edge_score"]
            * ranked["expansion_stability_score"]
            * ranked["expansion_count"]
            .clip(lower=1)
            .pow(0.5)
            * ranked["sample_ratio"]
        )

        return (
            ranked.loc[
                :,
                self.OUTPUT_COLUMNS,
            ]
            .sort_values(
                by=[
                    "incremental_rank_score",
                    "incremental_edge_score",
                    "expansion_stability_score",
                ],
                ascending=False,
                kind="stable",
            )
            .reset_index(drop=True)
        )
