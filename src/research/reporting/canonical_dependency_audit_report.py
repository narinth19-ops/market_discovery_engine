from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class CanonicalDependencyAuditReportBuilder:

    OUTPUT_COLUMNS = [
        "dependency_rank",
        "property_a",
        "property_value_a",
        "property_b",
        "property_value_b",
        "relationship",
        "cluster_support",
        "family_support",
        "interaction_ratio",
        "mean_robustness",
        "mean_yearly_r",
        "mean_positive_year_ratio",
        "mean_profit_factor",
        "dependency_score",
        "classification",
    ]

    DEPENDENCY_REQUIRED_COLUMNS = {
        "property_a",
        "property_value_a",
        "property_b",
        "property_value_b",
        "relationship",
        "interaction_ratio",
        "mean_robustness",
    }

    PROPERTY_REQUIRED_COLUMNS = {
        "property",
        "property_value",
        "cluster_count",
        "family_count",
        "mean_yearly_r",
        "mean_positive_year_ratio",
        "mean_profit_factor",
    }

    def build(
        self,
        *,
        dependency: pd.DataFrame,
        properties: pd.DataFrame,
    ) -> pd.DataFrame:

        self._validate_columns(
            dependency,
            self.DEPENDENCY_REQUIRED_COLUMNS,
            "dependency",
        )

        self._validate_columns(
            properties,
            self.PROPERTY_REQUIRED_COLUMNS,
            "properties",
        )

        property_lookup = {
            (
                row["property"],
                row["property_value"],
            ): row
            for _, row in properties.iterrows()
        }

        records = []

        for _, row in dependency.iterrows():

            left = property_lookup.get(
                (
                    row["property_a"],
                    row["property_value_a"],
                )
            )

            right = property_lookup.get(
                (
                    row["property_b"],
                    row["property_value_b"],
                )
            )

            supports = [
                item
                for item in (
                    left,
                    right,
                )
                if item is not None
            ]

            cluster_support = sum(
                int(item["cluster_count"])
                for item in supports
            )

            family_support = sum(
                int(item["family_count"])
                for item in supports
            )

            mean_yearly_r = (
                sum(
                    float(item["mean_yearly_r"])
                    for item in supports
                )
                / len(supports)
                if supports
                else 0.0
            )

            mean_positive_year_ratio = (
                sum(
                    float(item["mean_positive_year_ratio"])
                    for item in supports
                )
                / len(supports)
                if supports
                else 0.0
            )

            mean_profit_factor = (
                sum(
                    float(item["mean_profit_factor"])
                    for item in supports
                )
                / len(supports)
                if supports
                else 0.0
            )

            classification = (
                self._classification(
                    row["relationship"]
                )
            )

            dependency_score = (
                float(row["mean_robustness"])
                *
                0.5
                +
                float(row["interaction_ratio"])
                *
                50.0
                +
                min(
                    family_support,
                    20,
                )
                *
                0.5
            )

            records.append(
                {
                    "property_a": row["property_a"],
                    "property_value_a": row["property_value_a"],
                    "property_b": row["property_b"],
                    "property_value_b": row["property_value_b"],
                    "relationship": row["relationship"],
                    "cluster_support": cluster_support,
                    "family_support": family_support,
                    "interaction_ratio": row["interaction_ratio"],
                    "mean_robustness": row["mean_robustness"],
                    "mean_yearly_r": mean_yearly_r,
                    "mean_positive_year_ratio": (
                        mean_positive_year_ratio
                    ),
                    "mean_profit_factor": mean_profit_factor,
                    "dependency_score": dependency_score,
                    "classification": classification,
                }
            )

        result = pd.DataFrame.from_records(
            records
        )

        if result.empty:
            return pd.DataFrame(
                columns=self.OUTPUT_COLUMNS
            )

        result = result.sort_values(
            by=[
                "dependency_score",
                "mean_robustness",
            ],
            ascending=False,
            kind="stable",
        ).reset_index(
            drop=True
        )

        result.insert(
            0,
            "dependency_rank",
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
    def _classification(
        relationship: str,
    ) -> str:

        mapping = {
            "STRUCTURAL_COMBINATION": (
                "CORE_COMBINATION"
            ),
            "LOCATION_PAIR": (
                "STRUCTURAL_LOCATION"
            ),
            "AMPLIFIER": (
                "SUPPORTING_CONTEXT"
            ),
        }

        return mapping.get(
            relationship,
            "UNCLASSIFIED",
        )

    @staticmethod
    def _validate_columns(
        frame: pd.DataFrame,
        required: set[str],
        name: str,
    ) -> None:

        missing = required - set(
            frame.columns
        )

        if missing:
            raise ValueError(
                f"{name} missing columns: "
                f"{sorted(missing)}"
            )
