import pandas as pd

from src.features.true_range_feature import TrueRangeFeature


def test_true_range_feature_class():
    df = pd.DataFrame(
        {
            "high": [110, 112],
            "low": [100, 101],
            "close": [105, 110],
        }
    )

    feature = TrueRangeFeature()
    out = feature.transform(df)

    assert feature.name == "true_range"
    assert "true_range" in out.columns
    assert out.iloc[0]["true_range"] == 10
