from __future__ import annotations

import pandas as pd

from src.research.base import ensure_research_dataset
from src.research.dataset import ResearchDataset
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

    def run(self, data: pd.DataFrame | ResearchDataset) -> ResearchResult:
        dataset = ensure_research_dataset(data)
        frame = dataset.to_dataframe()

        if "timestamp" not in frame.columns:
            raise ValueError("timestamp column is required")

        research_data = frame.copy()
        research_data["month"] = pd.to_datetime(
            research_data["timestamp"]
        ).dt.month_name()

        return super().run(research_data)
