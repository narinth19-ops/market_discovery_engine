from __future__ import annotations

import pandas as pd

from src.features.streaming_quantile_estimator import (
    StreamingQuantileEstimator,
)
from src.research.artifacts.boundary_builder import (
    FeatureBoundaryBuilder,
)


def test_feature_boundary_builder_builds_artifact():

    estimator = StreamingQuantileEstimator(
        quantiles=(0.25, 0.50, 0.75),
        sample_size=100,
        seed=42,
    )

    builder = FeatureBoundaryBuilder(
        estimator=estimator,
        feature_name="parkinson_volatility_20",
        feature_column="parkinson_volatility_20",
    )

    builder.update(
        pd.DataFrame(
            {
                "parkinson_volatility_20": [
                    1.0,
                    2.0,
                    3.0,
                    4.0,
                ]
            }
        )
    )

    artifact = builder.build(
        training_years=(2015, 2024),
    )

    assert artifact.feature_name == (
        "parkinson_volatility_20"
    )

    assert artifact.training_years == (
        2015,
        2024,
    )

    assert len(
        artifact.boundaries
    ) == 3


def test_feature_boundary_builder_ignores_other_columns():

    estimator = StreamingQuantileEstimator(
        quantiles=(0.50,),
        sample_size=10,
        seed=42,
    )

    builder = FeatureBoundaryBuilder(
        estimator=estimator,
        feature_name="test",
        feature_column="value",
    )

    builder.update(
        pd.DataFrame(
            {
                "value": [1.0, 2.0, 3.0],
                "other": [100, 200, 300],
            }
        )
    )

    artifact = builder.build(
        training_years=(2024,),
    )

    assert artifact.boundaries == (
        2.0,
    )
