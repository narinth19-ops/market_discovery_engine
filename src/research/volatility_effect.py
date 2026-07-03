from __future__ import annotations

import pandas as pd

from src.research.base import ResearchHypothesis, ensure_research_dataset
from src.research.dataset import ResearchDataset
from src.research.result import ResearchResult
from src.statistics.ttest import ttest_ind


class VolatilityEffect(ResearchHypothesis):
    name = "volatility_effect"

    def run(self, data: pd.DataFrame | ResearchDataset) -> ResearchResult:
        dataset = ensure_research_dataset(data)
        frame = dataset.to_dataframe()

        required_columns = {"atr", "return"}
        missing = required_columns - set(frame.columns)

        if missing:
            raise ValueError(f"Missing required columns: {sorted(missing)}")

        research_data = frame.copy()
        research_data["future_return"] = research_data["return"].shift(-1)
        research_data = research_data.dropna(subset=["atr", "future_return"])

        median_atr = research_data["atr"].median()

        high_vol = research_data.loc[
            research_data["atr"] > median_atr,
            "future_return",
        ]
        low_vol = research_data.loc[
            research_data["atr"] <= median_atr,
            "future_return",
        ]

        statistic, p_value = ttest_ind(high_vol, low_vol)

        return ResearchResult(
            hypothesis=self.name,
            sample_size=len(research_data),
            statistic=float(statistic),
            p_value=float(p_value),
            significant=bool(p_value < 0.05),
            notes="Compare next-period returns between high-ATR and low-ATR regimes.",
        )
