from __future__ import annotations

import numpy as np
import pandas as pd


class ClusterRobustnessRanker:
    REQUIRED_COLUMNS = {
        "cluster_id",
        "cluster_representative",
        "family_id",
        "mean_yearly_r",
        "positive_year_ratio",
        "worst_year_r",
        "expansion_stability_score",
        "mean_posterior_confidence",
        "mean_posterior_lift",
        "mean_support_reliability",
        "jaccard_similarity",
        "mean_profit_factor",
    }

    OUTPUT_COLUMNS = [
        "cluster_rank",
        "cluster_id",
        "cluster_representative",
        "cluster_score",
        "temporal_score",
        "evidence_score",
        "support_score",
        "independence_score",
        "effect_score",
        "family_count",
        "mean_yearly_r",
        "positive_year_ratio",
        "worst_year_r",
        "mean_profit_factor",
    ]

    def rank(
        self,
        source: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(source)

        frame = (
            source
            .groupby(
                [
                    "cluster_id",
                    "cluster_representative",
                ],
                as_index=False,
            )
            .agg(
                family_count=(
                    "family_id",
                    "nunique",
                ),
                mean_yearly_r=(
                    "mean_yearly_r",
                    "mean",
                ),
                positive_year_ratio=(
                    "positive_year_ratio",
                    "mean",
                ),
                worst_year_r=(
                    "worst_year_r",
                    "mean",
                ),
                expansion_stability_score=(
                    "expansion_stability_score",
                    "mean",
                ),
                mean_posterior_confidence=(
                    "mean_posterior_confidence",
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
                jaccard_similarity=(
                    "jaccard_similarity",
                    "mean",
                ),
                mean_profit_factor=(
                    "mean_profit_factor",
                    "mean",
                ),
            )
        )

        frame["temporal_score"] = (
            frame["positive_year_ratio"]
            *
            frame["expansion_stability_score"]
            *
            (
                1
                /
                (
                    1
                    +
                    frame["worst_year_r"].abs()
                )
            )
        )

        frame["evidence_score"] = (
            frame["mean_posterior_confidence"]
            *
            frame["mean_posterior_lift"]
            *
            frame["mean_support_reliability"]
        )

        frame["support_score"] = np.log1p(
            frame["family_count"]
        )

        frame["independence_score"] = (
            1
            -
            frame["jaccard_similarity"]
        )

        frame["effect_score"] = (
            frame["mean_yearly_r"]
            *
            frame["mean_profit_factor"]
        )

        frame["cluster_score"] = (
            0.35 * frame["temporal_score"]
            +
            0.25 * frame["evidence_score"]
            +
            0.15 * frame["support_score"]
            +
            0.15 * frame["independence_score"]
            +
            0.10 * frame["effect_score"]
        )

        frame = (
            frame.sort_values(
                [
                    "cluster_score",
                    "cluster_id",
                ],
                ascending=[
                    False,
                    True,
                ],
                kind="stable",
            )
            .reset_index(drop=True)
        )

        frame.insert(
            0,
            "cluster_rank",
            range(
                1,
                len(frame) + 1,
            ),
        )

        return frame.loc[
            :,
            self.OUTPUT_COLUMNS,
        ]

    @staticmethod
    def _validate_columns(
        frame: pd.DataFrame,
    ) -> None:
        missing = (
            ClusterRobustnessRanker.REQUIRED_COLUMNS
            -
            set(frame.columns)
        )

        if missing:
            raise ValueError(
                f"missing required columns: {sorted(missing)}"
            )
