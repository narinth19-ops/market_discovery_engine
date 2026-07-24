from __future__ import annotations

import pandas as pd


class RefinementExpansionFrontier:
    REGISTRY_REQUIRED_COLUMNS = {
        "property",
        "property_value",
    }

    DOMINANCE_REQUIRED_COLUMNS = {
        "property_a",
        "property_value_a",
        "property_b",
        "property_value_b",
        "classification",
    }

    OUTPUT_COLUMNS = [
        "root_property",
        "root_value",
        "child_property",
        "child_value",
        "priority",
        "allowed_depth",
        "relationship",
        "reason",
    ]

    def build(
        self,
        *,
        registry: pd.DataFrame,
        dominance: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            registry,
            self.REGISTRY_REQUIRED_COLUMNS,
            "registry",
        )

        self._validate_columns(
            dominance,
            self.DOMINANCE_REQUIRED_COLUMNS,
            "dominance",
        )

        records: list[dict[str, object]] = []

        for _, row in dominance.iterrows():
            if row["classification"] != "dominates":
                continue

            records.append(
                {
                    "root_property": row[
                        "property_a"
                    ],
                    "root_value": row[
                        "property_value_a"
                    ],
                    "child_property": row[
                        "property_b"
                    ],
                    "child_value": row[
                        "property_value_b"
                    ],
                    "priority": 1,
                    "allowed_depth": 2,
                    "relationship": (
                        "validated_refinement"
                    ),
                    "reason": (
                        "dominant property "
                        "validated by primary metrics"
                    ),
                }
            )

        if not records:
            return pd.DataFrame(
                columns=self.OUTPUT_COLUMNS
            )

        result = pd.DataFrame.from_records(
            records
        )

        result = (
            result.sort_values(
                by=[
                    "priority",
                    "root_property",
                    "child_property",
                ],
                kind="stable",
            )
            .reset_index(drop=True)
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
        missing = (
            required
            -
            set(frame.columns)
        )

        if missing:
            raise ValueError(
                f"{name} missing required columns: "
                f"{sorted(missing)}"
            )
