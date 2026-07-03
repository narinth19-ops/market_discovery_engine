from __future__ import annotations

import pandas as pd

from src.features.base import Feature
from src.features.returns import add_returns


class ReturnsFeature(Feature):
    @property
    def name(self) -> str:
        return "returns"

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        return add_returns(df)
