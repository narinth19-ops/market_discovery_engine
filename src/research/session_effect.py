from __future__ import annotations

import pandas as pd

from src.research.base import ResearchHypothesis
from src.research.result import ResearchResult
from src.statistics.ttest import TTest
from src.statistics.effect_size import EffectSize


class SessionEffectResearch(ResearchHypothesis):
    @property
    def name(self) -> str:
        return "session_effect"

    @property
    def description(self) -> str:
        return "Compare Asia session returns against London session returns."

    def run(self, df: pd.DataFrame) -> ResearchResult:
        data = df.copy()

        if "timestamp" not in data.columns:
            raise ValueError("timestamp column is required")

        if "return" not in data.columns:
            raise ValueError("return column is required")

        data["hour"] = pd.to_datetime(data["timestamp"]).dt.hour

        asia = data.loc[
            (data["hour"] >= 0) & (data["hour"] < 8),
            "return",
        ].dropna()

        london = data.loc[
            (data["hour"] >= 8) & (data["hour"] < 16),
            "return",
        ].dropna()

        ttest = TTest.compare(asia, london)
        effect = EffectSize.cohen_d(asia, london)

        return ResearchResult(
            hypothesis=self.name,
            sample_size=len(asia) + len(london),
            statistic=ttest.statistic,
            p_value=ttest.p_value,
            significant=ttest.significant,
            notes=f"asia_n={len(asia)}, london_n={len(london)}, cohen_d={effect.cohen_d}",
        )
