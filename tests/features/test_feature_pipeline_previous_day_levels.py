from __future__ import annotations

import pandas as pd

from src.features.pipeline import FeaturePipeline


def test_feature_pipeline_runs_previous_day_levels():
    df = pd.DataFrame(
        {
            "high": [10.0, 12.0, 11.0],
            "low": [8.0, 9.0, 7.0],
            "close": [9.0, 11.0, 10.0],
            "atr_14": [1.0, 1.0, 1.0],
        },
        index=pd.to_datetime(
            [
                "2024-01-01 00:00",
                "2024-01-01 01:00",
                "2024-01-02 00:00",
            ]
        ),
    )

    pipeline = FeaturePipeline.from_names(["previous_day_levels"])

    result = pipeline.transform(df)

    assert "previous_day_high" in result.columns
    assert "previous_day_low" in result.columns
    assert "distance_from_pdh_atr" in result.columns
    assert "distance_from_pdl_atr" in result.columns
    assert "pdh_distance_bucket" in result.columns
    assert "pdl_distance_bucket" in result.columns
