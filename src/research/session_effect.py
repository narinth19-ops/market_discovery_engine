from __future__ import annotations

import pandas as pd

from src.market.session import assign_session
from src.research.group_comparison import GroupComparisonResearch
from src.research.result import ResearchResult


class SessionEffectResearch(GroupComparisonResearch):
    def __init__(self):
        super().__init__(
            name="session_effect",
            group_column="session",
            value_column="return",
            group_a="london",
            group_b="asia",
        )

    def run(self, df: pd.DataFrame) -> ResearchResult:
        data = assign_session(df)
        return super().run(data)
