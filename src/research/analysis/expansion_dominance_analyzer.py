from __future__ import annotations

import pandas as pd


class ExpansionDominanceAnalyzer:
    REQUIRED_COLUMNS = {
        "candidate",
        "base_candidate",
        "return_gain",
        "incremental_edge_score",
        "expansion_stability_score",
    }

    OUTPUT_COLUMNS = [
        "candidate",
        "base_candidate",
        "return_gain",
        "incremental_edge_score",
        "expansion_stability_score",
        "classification",
    ]

    def analyze(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(df)

        result = df.copy(
            deep=True
        )

        result["classification"] = (
            "canonical_child"
        )

        result.loc[
            (
                (result["return_gain"] <= 0)
                | (result["incremental_edge_score"] <= 0)
            ),
            "classification",
        ] = "dominated_by_parent"

        self._mark_sibling_dominance(
            result
        )

        return result.loc[
            :,
            self.OUTPUT_COLUMNS,
        ]

    def _mark_sibling_dominance(
        self,
        df: pd.DataFrame,
    ) -> None:
        for base_candidate, group in (
            df.groupby("base_candidate")
        ):
            if len(group) <= 1:
                continue

            best_score = (
                group["incremental_edge_score"]
                .max()
            )

            dominated = (
                group["incremental_edge_score"]
                < best_score
            )

            df.loc[
                group.index[dominated],
                "classification",
            ] = "dominated_by_sibling"

    @staticmethod
    def _validate_columns(
        df: pd.DataFrame,
    ) -> None:
        missing = (
            ExpansionDominanceAnalyzer.REQUIRED_COLUMNS
            - set(df.columns)
        )

        if missing:
            raise ValueError(
                "Missing required columns: "
                f"{sorted(missing)}"
            )
