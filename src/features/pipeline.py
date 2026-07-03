from __future__ import annotations

import pandas as pd

from src.features.base import Feature
from src.features.registry import create_feature


class FeaturePipeline:
    def __init__(self, features: list[Feature]):
        self.features = features

    @classmethod
    def from_names(cls, names: list[str]) -> "FeaturePipeline":
        features = [create_feature(name) for name in names]
        return cls(features)

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        out = df.copy()

        for feature in self.features:
            out = feature.transform(out)

        return out
