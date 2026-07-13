from __future__ import annotations

import pandas as pd

from src.research.candidate.interaction_survival_analyzer import (
    InteractionSurvivalAnalyzer,
)


class InteractionSurvivalReport:
    def __init__(
        self,
        analyzer: InteractionSurvivalAnalyzer,
    ) -> None:
        self._analyzer = analyzer

    def build(
        self,
        observations: pd.DataFrame,
    ) -> pd.DataFrame:
        return self._analyzer.summarize(observations)
