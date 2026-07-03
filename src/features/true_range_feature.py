from __future__ import annotations

import pandas as pd

from src.features.base import Feature
from src.features.true_range import add_true_range


class TrueRangeFeature(Feature):
    @property
    def name(self) -> str:
        return "true_range"

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        return add_true_range(df)
