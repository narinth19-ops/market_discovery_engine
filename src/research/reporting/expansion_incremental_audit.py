from __future__ import annotations

import pandas as pd


class ExpansionIncrementalAudit:
    REQUIRED_COLUMNS = {
        "candidate",
        "base_candidate",
        "added_dimension",
        "added_value",
        "return_gain",
        "profit_factor_gain",
        "incremental_edge_score",
        "base_stability_score",
        "expansion_stability_score",
        "stability_gain",
        "base_count",
        "expansion_count",
    }

    OUTPUT_COLUMNS = [
        "candidate",
        "base_candidate",
        "added_dimension",
        "added_value",
        "return_gain",
        "profit_factor_gain",
        "incremental_edge_score",
        "base_stability_score",
        "expansion_stability_score",
        "stability_gain",
        "base_count",
        "expansion_count",
        "sample_ratio",
        "incremental_classification",
    ]

    def build(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            df
        )

        result = df.copy(
            deep=True
        )

        result["sample_ratio"] = (
            result["expansion_count"]
            / result["base_count"]
        )

        result[
            "incremental_classification"
        ] = result.apply(
            self._classify,
            axis=1,
        )

        return result.loc[
            :,
            self.OUTPUT_COLUMNS,
        ]

    @staticmethod
    def _classify(
        row: pd.Series,
    ) -> str:
        if (
            row["return_gain"] > 0
            and row["profit_factor_gain"] > 0
            and row["stability_gain"] > 0
        ):
            return "strong_incremental_edge"

        if (
            row["return_gain"] <= 0
            and row["stability_gain"] > 0
        ):
            return "stability_only"

        if (
            row["return_gain"] < 0
            and row["profit_factor_gain"] < 0
        ):
            return "degraded"

        return "mixed"

    @staticmethod
    def _validate_columns(
        df: pd.DataFrame,
    ) -> None:
        missing = (
            ExpansionIncrementalAudit.REQUIRED_COLUMNS
            - set(df.columns)
        )

        if missing:
            raise ValueError(
                "Missing required columns: "
                f"{sorted(missing)}"
            )
