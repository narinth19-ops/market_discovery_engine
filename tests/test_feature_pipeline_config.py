import pandas as pd

from src.features.pipeline import FeaturePipeline


def test_pipeline_from_config():
    df = pd.DataFrame(
        {
            "high": [110, 112, 113, 114, 116, 118, 119, 121, 122, 124, 126, 127, 129, 130, 132],
            "low": [100, 101, 108, 109, 111, 113, 114, 116, 117, 119, 121, 122, 124, 125, 127],
            "close": [105, 110, 111, 113, 115, 117, 118, 120, 121, 123, 125, 126, 128, 129, 131],
        },
        index=pd.date_range(
            "2024-01-01",
            periods=15,
            freq="h",
        ),
    )

    pipeline = FeaturePipeline.from_config("configs/features.yaml")

    out = pipeline.transform(df)

    assert "return" in out.columns
    assert "log_return" in out.columns
    assert "true_range" in out.columns
    assert "atr_14" in out.columns
    assert "breakout_strength" in out.columns
    assert "breakout_strength_bucket" in out.columns
