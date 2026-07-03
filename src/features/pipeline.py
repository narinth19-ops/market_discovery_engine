from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class FeaturePipeline:
    def __init__(self, features: list[Feature]):
        self.features = features

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        out = df.copy()

        for feature in self.features:
            out = feature.transform(out)

        return out
