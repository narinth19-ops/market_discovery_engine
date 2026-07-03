import pandas as pd

from src.features.pipeline import FeaturePipeline


def test_pipeline_from_names():
    df = pd.DataFrame(
        {
            "high": [110, 112, 113],
            "low": [100, 101, 108],
            "close": [105, 110, 111],
        }
    )

    pipeline = FeaturePipeline.from_names(
        [
            "returns",
            "true_range",
            "atr",
        ]
    )

    out = pipeline.transform(df)

    assert "return" in out.columns
    assert "log_return" in out.columns
    assert "true_range" in out.columns
    assert "atr_14" in out.columns
