from __future__ import annotations

import pandas as pd


class RefinementFamilyRobustness:
    HIERARCHY_REQUIRED_COLUMNS = {
        "family_id",
        "child_pattern",
        "added_dimension",
        "added_value",
    }

    WALK_FORWARD_REQUIRED_COLUMNS = {
        "candidate",
        "test_year",
        "count",
        "mean_r",
        "profit_factor",
    }

    OUTPUT_COLUMNS = [
        "family_id",
        "added_dimension",
        "added_value",
        "candidate_count",
        "years_tested",
        "first_test_year",
        "last_test_year",
        "mean_yearly_r",
        "median_yearly_r",
        "worst_year_r",
        "best_year_r",
        "positive_years",
        "positive_year_ratio",
        "mean_profit_factor",
        "profit_factor_year_ratio",
        "mean_trades_per_year",
    ]

    def build(
        self,
        *,
        hierarchy: pd.DataFrame,
        walk_forward: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            hierarchy,
            self.HIERARCHY_REQUIRED_COLUMNS,
            "hierarchy",
        )

        self._validate_columns(
            walk_forward,
            self.WALK_FORWARD_REQUIRED_COLUMNS,
            "walk forward",
        )

        mapping = hierarchy[
            [
                "family_id",
                "child_pattern",
                "added_dimension",
                "added_value",
            ]
        ].drop_duplicates()

        merged = mapping.merge(
            walk_forward,
            left_on="child_pattern",
            right_on="candidate",
            how="inner",
            validate="many_to_many",
        )

        if merged.empty:
            return pd.DataFrame(
                columns=self.OUTPUT_COLUMNS
            )

        grouped = (
            merged.groupby(
                [
                    "family_id",
                    "added_dimension",
                    "added_value",
                ],
                as_index=False,
            )
            .agg(
                candidate_count=(
                    "candidate",
                    "nunique",
                ),
                years_tested=(
                    "test_year",
                    "nunique",
                ),
                first_test_year=(
                    "test_year",
                    "min",
                ),
                last_test_year=(
                    "test_year",
                    "max",
                ),
                mean_yearly_r=(
                    "mean_r",
                    "mean",
                ),
                median_yearly_r=(
                    "mean_r",
                    "median",
                ),
                worst_year_r=(
                    "mean_r",
                    "min",
                ),
                best_year_r=(
                    "mean_r",
                    "max",
                ),
                mean_profit_factor=(
                    "profit_factor",
                    "mean",
                ),
                mean_trades_per_year=(
                    "count",
                    "mean",
                ),
            )
        )

        family_year = (
            merged.groupby(
                [
                    "family_id",
                    "added_dimension",
                    "added_value",
                    "test_year",
                ],
                as_index=False,
            )
            .agg(
                family_year_r=(
                    "mean_r",
                    "mean",
                ),
                family_year_pf=(
                    "profit_factor",
                    "mean",
                ),
            )
        )

        yearly = (
            family_year.assign(
                positive_year=(
                    family_year["family_year_r"] > 0
                ),
                positive_pf=(
                    family_year["family_year_pf"] > 1
                ),
            )
            .groupby(
                [
                    "family_id",
                    "added_dimension",
                    "added_value",
                ],
                as_index=False,
            )
            .agg(
                positive_years=(
                    "positive_year",
                    "sum",
                ),
                positive_year_ratio=(
                    "positive_year",
                    "mean",
                ),
                profit_factor_year_ratio=(
                    "positive_pf",
                    "mean",
                ),
            )
        )

        result = grouped.merge(
            yearly,
            on=[
                "family_id",
                "added_dimension",
                "added_value",
            ],
            validate="one_to_one",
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
                f"{name} missing columns: "
                f"{sorted(missing)}"
            )
