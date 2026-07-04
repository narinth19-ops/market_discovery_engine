from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.research.candidate.filters import CandidateFilter
from src.research.candidate.generator import Candidate


@dataclass(frozen=True)
class CandidateResult:
    candidate: Candidate
    trades: int
    win_rate: float
    profit_factor: float
    expectancy: float


class CandidateEvaluator:
    def __init__(self, candidate_filter: CandidateFilter | None = None) -> None:
        self.candidate_filter = candidate_filter or CandidateFilter()

    def evaluate(
        self,
        observations: pd.DataFrame,
        candidate: Candidate,
    ) -> CandidateResult:
        filtered = self.candidate_filter.apply(
            observations,
            candidate.filters,
        )

        if filtered.empty:
            return CandidateResult(
                candidate=candidate,
                trades=0,
                win_rate=0.0,
                profit_factor=0.0,
                expectancy=0.0,
            )

        if "r_multiple" not in filtered.columns:
            raise KeyError("Missing required metric column: r_multiple")

        r = filtered["r_multiple"]

        wins = r[r > 0]
        losses = r[r < 0]

        gross_profit = wins.sum()
        gross_loss = abs(losses.sum())

        profit_factor = (
            float(gross_profit / gross_loss)
            if gross_loss > 0
            else float("inf")
            if gross_profit > 0
            else 0.0
        )

        return CandidateResult(
            candidate=candidate,
            trades=int(len(filtered)),
            win_rate=float((r > 0).mean()),
            profit_factor=profit_factor,
            expectancy=float(r.mean()),
        )
