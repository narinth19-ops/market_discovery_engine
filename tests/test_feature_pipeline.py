import pandas as pd

from src.features.base import Feature
from src.features.pipeline import FeaturePipeline


class AddOneFeature(Feature):
    @property
    def name(self):
        return "add_one"

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        out = df.copy()
        out["one"] = 1
        return out


class AddTwoFeature(Feature):
    @property
    def name(self):
        return "add_two"

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        out = df.copy()
        out["two"] = out["one"] + 1
        return out


def test_feature_pipeline_runs_features_in_order():
    df = pd.DataFrame({"close": [100, 101, 102]})

    pipeline = FeaturePipeline(
        [
            AddOneFeature(),
            AddTwoFeature(),
        ]
    )

    out = pipeline.transform(df)

    assert "one" in out.columns
    assert "two" in out.columns

    assert out.iloc[0]["one"] == 1
    assert out.iloc[0]["two"] == 2
