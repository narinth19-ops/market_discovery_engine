from __future__ import annotations

import pandas as pd


class RefinementFrontierFilter:
    EXPANSION_REQUIRED_COLUMNS = {
        "candidate",
        "base_candidate",
        "added_dimension",
        "added_value",
    }

    FRONTIER_REQUIRED_COLUMNS = {
        "root_property",
        "root_value",
        "child_property",
        "child_value",
    }

    def apply(
        self,
        *,
        expansions: pd.DataFrame,
        frontier: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            expansions,
            self.EXPANSION_REQUIRED_COLUMNS,
            "expansions",
        )

        self._validate_columns(
            frontier,
            self.FRONTIER_REQUIRED_COLUMNS,
            "frontier",
        )

        if expansions.empty:
            return expansions.copy()

        if frontier.empty:
            return expansions.iloc[0:0].copy()

        allowed = {
            (
                str(row["root_property"]),
                str(row["root_value"]),
                str(row["child_property"]),
                str(row["child_value"]),
            )
            for _, row in frontier.iterrows()
        }

        keep_mask = []

        for _, row in expansions.iterrows():
            base_components = self._parse_candidate(
                row["base_candidate"]
            )

            matches_frontier = False

            for root_property, root_value, child_property, child_value in allowed:
                if (
                    base_components.get(root_property)
                    == root_value
                    and str(row["added_dimension"])
                    == child_property
                    and str(row["added_value"])
                    == child_value
                ):
                    matches_frontier = True
                    break

            keep_mask.append(
                matches_frontier
            )

        return (
            expansions.loc[keep_mask]
            .reset_index(drop=True)
        )

    @staticmethod
    def _parse_candidate(
        candidate: object,
    ) -> dict[str, str]:
        if not isinstance(candidate, str):
            raise ValueError(
                "candidate values must be strings"
            )

        result: dict[str, str] = {}

        for component in candidate.split("__"):
            if "=" not in component:
                continue

            dimension, value = component.split(
                "=",
                1,
            )

            result[dimension] = value

        return result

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
