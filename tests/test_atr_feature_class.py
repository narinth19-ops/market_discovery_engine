import pandas as pd

from src.features.atr_feature import ATRFeature


def test_atr_feature_class():
    df = pd.DataFrame(
        {
            "high": [110, 112, 113],
            "low": [100, 101, 108],
            "close": [105, 110, 111],
        }
    )

    feature = ATRFeature()
    out = feature.transform(df)

    assert feature.name == "atr"
    assert "atr_14" in out.columns
