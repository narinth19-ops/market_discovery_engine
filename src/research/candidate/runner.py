from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.research.candidate.builder import CandidateBuilder
from src.research.candidate.evaluator import CandidateEvaluator, CandidateResult
from src.research.candidate.ranking import CandidateRanker


@dataclass
class CandidateDiscoveryRunner:
    builder: CandidateBuilder
    evaluator: CandidateEvaluator
    ranker: CandidateRanker

    def run(
        self,
        observations: pd.DataFrame,
        include_single_dimension: bool = False,
        max_depth: int | None = None,
        min_trades: int = 0,
    ) -> list[CandidateResult]:
        candidates = self.builder.build(
            include_single_dimension=include_single_dimension,
            max_depth=max_depth,
        )

        results = [
            self.evaluator.evaluate(observations, candidate)
            for candidate in candidates
        ]

        return self.ranker.rank(results, min_trades=min_trades)
