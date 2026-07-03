from __future__ import annotations

import pandas as pd

from src.research.base import ResearchHypothesis
from src.research.result import ResearchResult
from src.statistics.ttest import ttest_ind


class VolatilityEffect(ResearchHypothesis):
    name = "volatility_effect"

    def run(self, df: pd.DataFrame) -> ResearchResult:
        required_columns = {"atr", "return"}
        missing = required_columns - set(df.columns)

        if missing:
            raise ValueError(f"Missing required columns: {sorted(missing)}")

        data = df.copy()
        data["future_return"] = data["return"].shift(-1)
        data = data.dropna(subset=["atr", "future_return"])

        median_atr = data["atr"].median()

        high_vol = data.loc[data["atr"] > median_atr, "future_return"]
        low_vol = data.loc[data["atr"] <= median_atr, "future_return"]

        statistic, p_value = ttest_ind(high_vol, low_vol)

        return ResearchResult(
            hypothesis=self.name,
            sample_size=len(data),
            statistic=float(statistic),
            p_value=float(p_value),
            significant=bool(p_value < 0.05),
            notes="Compare next-period returns between high-ATR and low-ATR regimes.",
        )
