from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import pandas as pd

from src.research.candidate import Candidate, CandidateEvaluator, CandidateResult


@dataclass(frozen=True)
class CandidateWalkForwardResult:
    candidate: Candidate
    yearly_results: list[CandidateResult]

    @property
    def total_trades(self) -> int:
        return sum(result.trades for result in self.yearly_results)

    @property
    def average_profit_factor(self) -> float:
        results = [
            result.profit_factor
            for result in self.yearly_results
            if result.trades > 0
        ]

        if not results:
            return 0.0

        return float(sum(results) / len(results))

    @property
    def average_expectancy(self) -> float:
        results = [
            result.expectancy
            for result in self.yearly_results
            if result.trades > 0
        ]

        if not results:
            return 0.0

        return float(sum(results) / len(results))


class CandidateWalkForward:
    """
    Evaluate one candidate across yearly observation batches.

    This adapter does not own data loading or signal generation yet.
    It only accepts yearly observations produced by the existing
    IncrementalWalkForward flow.
    """

    def __init__(self, evaluator: CandidateEvaluator | None = None) -> None:
        self.evaluator = evaluator or CandidateEvaluator()

    def evaluate(
        self,
        candidate: Candidate,
        yearly_observations: Sequence[pd.DataFrame],
    ) -> CandidateWalkForwardResult:
        yearly_results = [
            self.evaluator.evaluate(observations, candidate)
            for observations in yearly_observations
        ]

        return CandidateWalkForwardResult(
            candidate=candidate,
            yearly_results=yearly_results,
        )
