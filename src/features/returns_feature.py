from __future__ import annotations

import pandas as pd

from src.features.base import Feature
from src.features.returns import add_returns


class ReturnsFeature(Feature):
    @property
    def name(self) -> str:
        return "returns"

    @property
    def inputs(self) -> list[str]:
        return ["close"]

    @property
    def outputs(self) -> list[str]:
        return ["return", "log_return"]

    @property
    def description(self) -> str:
        return "Simple return and logarithmic return."

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        return add_returns(df)
