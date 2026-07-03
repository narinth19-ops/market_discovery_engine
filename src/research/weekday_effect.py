from __future__ import annotations

import pandas as pd

from src.research.base import ResearchHypothesis
from src.research.result import ResearchResult
from src.statistics.ttest import TTest
from src.statistics.effect_size import EffectSize


class WeekdayEffectResearch(ResearchHypothesis):
    @property
    def name(self) -> str:
        return "weekday_effect"

    @property
    def description(self) -> str:
        return "Compare Monday returns against Friday returns."

    def run(self, df: pd.DataFrame) -> ResearchResult:
        data = df.copy()

        if "timestamp" not in data.columns:
            raise ValueError("timestamp column is required")

        if "return" not in data.columns:
            raise ValueError("return column is required")

        data["weekday"] = pd.to_datetime(data["timestamp"]).dt.day_name()

        monday = data.loc[
            data["weekday"] == "Monday",
            "return",
        ].dropna()

        friday = data.loc[
            data["weekday"] == "Friday",
            "return",
        ].dropna()

        ttest = TTest.compare(monday, friday)
        effect = EffectSize.cohen_d(monday, friday)

        return ResearchResult(
            hypothesis=self.name,
            sample_size=len(monday) + len(friday),
            statistic=ttest.statistic,
            p_value=ttest.p_value,
            significant=ttest.significant,
            notes=f"monday_n={len(monday)}, friday_n={len(friday)}, cohen_d={effect.cohen_d}",
        )
