from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class PreviousDayHighRecoveryDistanceBucketFeature(Feature):
    @property
    def name(self) -> str:
        return "previous_day_high_recovery_distance_bucket"

    @property
    def dependencies(self) -> list[str]:
        return [
            "previous_day_high_recovery_distance",
        ]

    @property
    def outputs(self) -> list[str]:
        return [
            "previous_day_high_recovery_distance_bucket",
        ]

    @property
    def description(self) -> str:
        return (
            "Stable bucket labels for previous day high "
            "recovery distance."
        )

    def transform(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        required = set(self.dependencies)
        missing = required - set(df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        distance = df[
            "previous_day_high_recovery_distance"
        ]

        if (distance.dropna() < 0).any():
            raise ValueError(
                "previous_day_high_recovery_distance "
                "must not contain negative values"
            )

        result = df.copy()
        output_column = (
            "previous_day_high_recovery_distance_bucket"
        )

        result[output_column] = pd.NA

        result.loc[
            distance == 0,
            output_column,
        ] = "none"

        result.loc[
            (distance > 0) & (distance <= 0.25),
            output_column,
        ] = "Q1"

        result.loc[
            (distance > 0.25) & (distance <= 0.50),
            output_column,
        ] = "Q2"

        result.loc[
            (distance > 0.50) & (distance <= 1.00),
            output_column,
        ] = "Q3"

        result.loc[
            distance > 1.00,
            output_column,
        ] = "Q4"

        return result
