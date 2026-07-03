from __future__ import annotations

import pandas as pd

from src.features.base import Feature
from src.features.true_range import add_true_range


class TrueRangeFeature(Feature):
    @property
    def name(self) -> str:
        return "true_range"

    @property
    def inputs(self) -> list[str]:
        return ["high", "low", "close"]

    @property
    def outputs(self) -> list[str]:
        return ["true_range"]

    @property
    def description(self) -> str:
        return "True Range."

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        return add_true_range(df)
