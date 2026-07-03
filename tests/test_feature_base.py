import pandas as pd

from src.features.base import Feature


class DummyFeature(Feature):

    def transform(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:

        out = df.copy()
        out["dummy"] = 1
        return out


def test_feature_transform():

    df = pd.DataFrame({"x": [1, 2, 3]})

    feature = DummyFeature()

    out = feature.transform(df)

    assert "dummy" in out.columns
