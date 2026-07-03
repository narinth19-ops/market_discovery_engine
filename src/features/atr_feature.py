from __future__ import annotations

import pandas as pd

from src.features.base import Feature
from src.features.atr import add_atr


class ATRFeature(Feature):
    def __init__(self, period: int = 14):
        self.period = period

    @property
    def name(self) -> str:
        return "atr"

    @property
    def inputs(self) -> list[str]:
        return ["high", "low", "close"]

    @property
    def outputs(self) -> list[str]:
        return [f"atr_{self.period}"]

    @property
    def description(self) -> str:
        return f"{self.period}-period Average True Range."

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        return add_atr(df, period=self.period)
