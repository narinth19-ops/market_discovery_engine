from __future__ import annotations

import pandas as pd


class RefinementFamilyHierarchy:
    REQUIRED_COLUMNS = {
        "candidate",
        "base_candidate",
        "return_gain",
        "incremental_edge_score",
        "expansion_stability_score",
        "hierarchy_classification",
    }

    OUTPUT_COLUMNS = [
        "family_id",
        "parent_pattern",
        "child_pattern",
        "added_dimension",
        "added_value",
        "hierarchy_depth",
        "return_gain",
        "incremental_edge_score",
        "expansion_stability_score",
    ]

    def build(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(df)

        records: list[dict[str, object]] = []

        for _, row in df.iterrows():
            added_dimension, added_value = (
                self._extract_added_condition(
                    row["candidate"],
                    row["base_candidate"],
                )
            )

            records.append(
                {
                    "parent_pattern": row[
                        "base_candidate"
                    ],
                    "child_pattern": row[
                        "candidate"
                    ],
                    "added_dimension": (
                        added_dimension
                    ),
                    "added_value": (
                        added_value
                    ),
                    "hierarchy_depth": 1,
                    "return_gain": row[
                        "return_gain"
                    ],
                    "incremental_edge_score": row[
                        "incremental_edge_score"
                    ],
                    "expansion_stability_score": row[
                        "expansion_stability_score"
                    ],
                }
            )

        result = pd.DataFrame.from_records(
            records
        )

        result.insert(
            0,
            "family_id",
            [
                f"FAMILY_{index:04d}"
                for index in range(
                    1,
                    len(result) + 1,
                )
            ],
        )

        return result.loc[
            :,
            self.OUTPUT_COLUMNS,
        ]

    @staticmethod
    def _extract_added_condition(
        child: str,
        parent: str,
    ) -> tuple[str, str]:
        child_components = set(
            child.split("__")
        )

        parent_components = set(
            parent.split("__")
        )

        added = (
            child_components
            -
            parent_components
        )

        if len(added) != 1:
            raise ValueError(
                "Refinement must add exactly one condition"
            )

        dimension, value = (
            added.pop().split(
                "=",
                maxsplit=1,
            )
        )

        return dimension, value

    @staticmethod
    def _validate_columns(
        df: pd.DataFrame,
    ) -> None:
        missing = (
            RefinementFamilyHierarchy.REQUIRED_COLUMNS
            -
            set(df.columns)
        )

        if missing:
            raise ValueError(
                "Missing required columns: "
                f"{sorted(missing)}"
            )
