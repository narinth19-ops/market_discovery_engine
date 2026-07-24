from __future__ import annotations

import pandas as pd


class ExpansionCanonicalAudit:
    OUTPUT_COLUMNS = [
        "candidate",
        "base_candidate",
        "return_gain",
        "stability_gain",
        "incremental_edge_score",
        "classification",
    ]

    REQUIRED_COLUMNS = {
        "candidate",
        "base_candidate",
        "return_gain",
        "stability_gain",
        "incremental_edge_score",
    }

    def audit(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(df)

        result = df.copy(
            deep=True
        )

        result["classification"] = (
            result.apply(
                self._classify,
                axis=1,
            )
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
            and row["stability_gain"] > 0
            and row["incremental_edge_score"] > 0
        ):
            return "canonical_incremental"

        if (
            row["return_gain"] <= 0
            and row["stability_gain"] > 0
        ):
            return "stability_only"

        if (
            row["return_gain"] < 0
            and row["stability_gain"] < 0
        ):
            return "dominated"

        return "mixed"

    @staticmethod
    def _validate_columns(
        df: pd.DataFrame,
    ) -> None:
        missing = (
            ExpansionCanonicalAudit.REQUIRED_COLUMNS
            - set(df.columns)
        )

        if missing:
            raise ValueError(
                "Missing required columns: "
                f"{sorted(missing)}"
            )
