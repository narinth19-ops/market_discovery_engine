from __future__ import annotations

import pandas as pd

from src.features.base import Feature
from src.features.quantile_bucket import (
    QuantileBucketFeature,
)


class ParkinsonVolatilityBucketFeature(Feature):
    def __init__(
        self,
        boundaries: tuple[float, ...],
    ) -> None:
        self._bucket_feature = QuantileBucketFeature(
            source_column="parkinson_volatility_20",
            output_column="parkinson_volatility_bucket",
            boundaries=boundaries,
            labels=(
                "Q1",
                "Q2",
                "Q3",
                "Q4",
            ),
        )

    @property
    def name(self) -> str:
        return "parkinson_volatility_bucket"

    @property
    def inputs(self) -> list[str]:
        return [
            "parkinson_volatility_20",
        ]

    @property
    def outputs(self) -> list[str]:
        return [
            "parkinson_volatility_bucket",
        ]

    @property
    def description(self) -> str:
        return (
            "Buckets Parkinson volatility using "
            "fixed quantile boundaries."
        )

    def transform(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        missing = set(self.inputs) - set(df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        return self._bucket_feature.transform(df)
