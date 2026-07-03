from __future__ import annotations

import pandas as pd

from src.research.group_comparison import GroupComparisonResearch
from src.research.result import ResearchResult


class WeekdayEffectResearch(GroupComparisonResearch):
    def __init__(self):
        super().__init__(
            name="weekday_effect",
            group_column="weekday",
            value_column="return",
            group_a="Monday",
            group_b="Friday",
        )

    def run(self, df: pd.DataFrame) -> ResearchResult:
        data = df.copy()

        if "timestamp" not in data.columns:
            raise ValueError("timestamp column is required")

        data["weekday"] = pd.to_datetime(data["timestamp"]).dt.day_name()

        return super().run(data)
