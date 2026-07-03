from __future__ import annotations

import pandas as pd

from src.research.group_comparison import GroupComparisonResearch
from src.research.result import ResearchResult


class MonthEffectResearch(GroupComparisonResearch):
    def __init__(self):
        super().__init__(
            name="month_effect",
            group_column="month",
            value_column="return",
            group_a="January",
            group_b="August",
        )

    def run(self, df: pd.DataFrame) -> ResearchResult:
        data = df.copy()

        if "timestamp" not in data.columns:
            raise ValueError("timestamp column is required")

        data["month"] = pd.to_datetime(data["timestamp"]).dt.month_name()

        return super().run(data)
