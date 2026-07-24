from __future__ import annotations

import pandas as pd


class CanonicalEdgeMapSummary:
    RESEARCH_REQUIRED_COLUMNS = {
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

    OVERLAP_REQUIRED_COLUMNS = {
        "family_id",
        "matched_cluster_id",
        "matched_cluster_representative",
        "jaccard_similarity",
        "overlap_classification",
    }

    VALIDATED_CLUSTER_REQUIRED_COLUMNS = {
        "cluster_id",
        "cluster_rank",
        "cluster_representative",
        "cluster_size",
    }

    CLUSTER_RESEARCH_REQUIRED_COLUMNS = {
        "cluster_id",
        "mean_posterior_confidence",
        "mean_posterior_lift",
        "mean_support_reliability",
        "mean_pattern_score",
    }

    OUTPUT_COLUMNS = [
        "family_id",
        "cluster_id",
        "cluster_representative",
        "cluster_rank",
        "cluster_size",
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
        "jaccard_similarity",
        "overlap_classification",
        "mean_posterior_confidence",
        "mean_posterior_lift",
        "mean_support_reliability",
        "mean_pattern_score",
    ]

    def build(
        self,
        research: pd.DataFrame,
        overlap: pd.DataFrame,
        validated_clusters: pd.DataFrame,
        cluster_research: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            research,
            self.RESEARCH_REQUIRED_COLUMNS,
            "research",
        )

        self._validate_columns(
            overlap,
            self.OVERLAP_REQUIRED_COLUMNS,
            "overlap",
        )

        validated_clusters = (
            validated_clusters
            .rename(
                columns={
                    "canonical_rank": "cluster_rank",
                }
            )
            .sort_values(
                by=[
                    "cluster_id",
                    "cluster_rank",
                ],
                kind="stable",
            )
            .drop_duplicates(
                subset=["cluster_id"],
                keep="first",
            )
            .reset_index(
                drop=True
            )
        )

        self._validate_columns(
            validated_clusters,
            self.VALIDATED_CLUSTER_REQUIRED_COLUMNS,
            "validated_clusters",
        )

        self._validate_columns(
            cluster_research,
            self.CLUSTER_RESEARCH_REQUIRED_COLUMNS,
            "cluster_research",
        )

        result = research.merge(
            overlap[
                [
                    "family_id",
                    "matched_cluster_id",
                    "matched_cluster_representative",
                    "jaccard_similarity",
                    "overlap_classification",
                ]
            ],
            on="family_id",
            how="left",
            validate="one_to_one",
        )

        result = result.merge(
            validated_clusters,
            left_on="matched_cluster_id",
            right_on="cluster_id",
            how="left",
            validate="many_to_one",
            suffixes=(
                "",
                "_validated",
            ),
        )

        result = result.merge(
            cluster_research[
                [
                    "cluster_id",
                    "mean_posterior_confidence",
                    "mean_posterior_lift",
                    "mean_support_reliability",
                    "mean_pattern_score",
                ]
            ],
            on="cluster_id",
            how="left",
            validate="many_to_one",
        )

        return result.loc[
            :,
            self.OUTPUT_COLUMNS,
        ]

    @staticmethod
    def _validate_columns(
        frame: pd.DataFrame,
        required: set[str],
        name: str,
    ) -> None:
        missing = required - set(frame.columns)

        if missing:
            raise ValueError(
                f"{name} missing columns: {sorted(missing)}"
            )
