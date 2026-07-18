from __future__ import annotations

import pandas as pd

from src.features.streaming_quantile_estimator import (
    StreamingQuantileEstimator,
)
from src.research.artifacts.boundary_store import (
    FeatureBoundaryArtifact,
)


class FeatureBoundaryBuilder:
    def __init__(
        self,
        estimator: StreamingQuantileEstimator,
        feature_name: str,
        feature_column: str,
    ) -> None:
        self.estimator = estimator
        self.feature_name = feature_name
        self.feature_column = feature_column

    def update(
        self,
        frame: pd.DataFrame,
    ) -> None:
        if self.feature_column not in frame.columns:
            raise KeyError(
                self.feature_column
            )

        self.estimator.update(
            frame[self.feature_column]
        )

    def build(
        self,
        training_years: tuple[int, ...],
    ) -> FeatureBoundaryArtifact:
        return FeatureBoundaryArtifact(
            feature_name=self.feature_name,
            quantiles=self.estimator.configured_quantiles,
            boundaries=self.estimator.quantiles(),
            training_years=training_years,
        )
