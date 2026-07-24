from __future__ import annotations

import pandas as pd


class RefinementPropertyRegistry:
    REQUIRED_COLUMNS = {
        "family_id",
        "added_dimension",
        "added_value",
        "family_score",
        "mean_yearly_r",
        "positive_year_ratio",
        "mean_profit_factor",
        "worst_year_r",
    }

    OUTPUT_COLUMNS = [
        "property",
        "property_value",
        "family_count",
        "mean_family_score",
        "max_family_score",
        "min_family_score",
        "mean_yearly_r",
        "mean_positive_year_ratio",
        "mean_profit_factor",
        "worst_family_year_r",
        "property_rank",
    ]

    def build(
        self,
        source: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            source
        )

        grouped = (
            source
            .groupby(
                [
                    "added_dimension",
                    "added_value",
                ],
                as_index=False,
                sort=True,
            )
            .agg(
                family_count=(
                    "family_id",
                    "nunique",
                ),
                mean_family_score=(
                    "family_score",
                    "mean",
                ),
                max_family_score=(
                    "family_score",
                    "max",
                ),
                min_family_score=(
                    "family_score",
                    "min",
                ),
                mean_yearly_r=(
                    "mean_yearly_r",
                    "mean",
                ),
                mean_positive_year_ratio=(
                    "positive_year_ratio",
                    "mean",
                ),
                mean_profit_factor=(
                    "mean_profit_factor",
                    "mean",
                ),
                worst_family_year_r=(
                    "worst_year_r",
                    "min",
                ),
            )
        )

        grouped = grouped.rename(
            columns={
                "added_dimension": "property",
                "added_value": "property_value",
            }
        )

        grouped = (
            grouped
            .sort_values(
                by=[
                    "mean_family_score",
                    "property",
                    "property_value",
                ],
                ascending=[
                    False,
                    True,
                    True,
                ],
                kind="stable",
            )
            .reset_index(drop=True)
        )

        grouped.insert(
            len(grouped.columns),
            "property_rank",
            range(
                1,
                len(grouped) + 1,
            ),
        )

        return grouped.loc[
            :,
            self.OUTPUT_COLUMNS,
        ]

    @staticmethod
    def _validate_columns(
        source: pd.DataFrame,
    ) -> None:
        missing = (
            RefinementPropertyRegistry.REQUIRED_COLUMNS
            -
            set(source.columns)
        )

        if missing:
            raise ValueError(
                "missing required columns: "
                f"{sorted(missing)}"
            )
