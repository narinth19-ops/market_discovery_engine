from __future__ import annotations

import pandas as pd

from src.features.base import Feature
from src.features.atr import add_atr


class ATRFeature(Feature):
    @property
    def name(self) -> str:
        return "atr"

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        return add_atr(df)
