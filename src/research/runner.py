from __future__ import annotations

import pandas as pd

from src.research.base import ResearchHypothesis
from src.research.result import ResearchResult


class ResearchRunner:

    def __init__(self):
        self._hypotheses: list[ResearchHypothesis] = []

    def add(
        self,
        hypothesis: ResearchHypothesis,
    ) -> None:

        self._hypotheses.append(hypothesis)

    def run(
        self,
        df: pd.DataFrame,
    ) -> list[ResearchResult]:

        results: list[ResearchResult] = []

        for hypothesis in self._hypotheses:
            results.append(
                hypothesis.run(df)
            )

        return results
