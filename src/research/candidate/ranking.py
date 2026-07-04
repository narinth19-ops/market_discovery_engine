from __future__ import annotations

from typing import Sequence

from src.research.candidate.evaluator import CandidateResult


class CandidateRanker:
    def rank(
        self,
        results: Sequence[CandidateResult],
        min_trades: int = 0,
    ) -> list[CandidateResult]:
        eligible = [
            result
            for result in results
            if result.trades >= min_trades
        ]

        return sorted(
            eligible,
            key=lambda result: (
                result.profit_factor,
                result.expectancy,
                result.win_rate,
                result.trades,
            ),
            reverse=True,
        )
