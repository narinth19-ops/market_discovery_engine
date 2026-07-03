import pandas as pd

from src.features.base import Feature


class DummyFeature(Feature):
    @property
    def name(self):
        return "dummy"

    def transform(self, df):
        df = df.copy()
        df["dummy"] = 1
        return df


def test_feature_base():
    df = pd.DataFrame({"a": [1, 2, 3]})

    feature = DummyFeature()

    out = feature.transform(df)

    assert "dummy" in out.columns
    assert feature.name == "dummy"
