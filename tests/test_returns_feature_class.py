import pandas as pd

from src.features.returns_feature import ReturnsFeature


def test_returns_feature_class():
    df = pd.DataFrame(
        {
            "close": [100, 110, 121]
        }
    )

    feature = ReturnsFeature()

    out = feature.transform(df)

    assert "return" in out.columns
    assert "log_return" in out.columns
