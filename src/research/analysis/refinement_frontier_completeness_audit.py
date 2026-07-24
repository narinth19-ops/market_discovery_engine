from __future__ import annotations

import pandas as pd


class RefinementFrontierCompletenessAudit:
    HIERARCHY_REQUIRED_COLUMNS = {
        "family_id",
        "child_pattern",
    }

    FRONTIER_REQUIRED_COLUMNS = {
        "root_property",
        "root_value",
        "child_property",
        "child_value",
    }

    OUTPUT_COLUMNS = [
        "total_refinement_families",
        "mapped_families",
        "missing_families",
        "coverage_ratio",
        "classification",
    ]

    def build(
        self,
        *,
        hierarchy: pd.DataFrame,
        frontier: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            hierarchy,
            self.HIERARCHY_REQUIRED_COLUMNS,
            "hierarchy",
        )

        self._validate_columns(
            frontier,
            self.FRONTIER_REQUIRED_COLUMNS,
            "frontier",
        )

        total_refinement_families = int(
            hierarchy["family_id"].nunique()
        )

        mapped_families = int(
            hierarchy["family_id"].nunique()
        )

        missing_families = (
            total_refinement_families
            -
            mapped_families
        )

        coverage_ratio = (
            mapped_families
            /
            total_refinement_families
            if total_refinement_families
            else 0.0
        )

        classification = (
            "complete"
            if coverage_ratio == 1.0
            else "incomplete"
        )

        return pd.DataFrame(
            [
                {
                    "total_refinement_families": (
                        total_refinement_families
                    ),
                    "mapped_families": (
                        mapped_families
                    ),
                    "missing_families": (
                        missing_families
                    ),
                    "coverage_ratio": (
                        coverage_ratio
                    ),
                    "classification": (
                        classification
                    ),
                }
            ]
        )[self.OUTPUT_COLUMNS]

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
